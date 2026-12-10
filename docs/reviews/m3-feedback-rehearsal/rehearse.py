"""Run the review-to-revision workflow in Edge and Excel on the frozen Windows package."""
import argparse
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
import uuid

from openpyxl import load_workbook
from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "measurement-atomic-cargo"))
import check_portable
from check_portable import RUNTIME, ZIP, digest, extract, launch

ARCHIVE = "9e572536a037eb8cd2c8b667a8bb61d27aeb6d762d7ed3c8159507452bf40a85"
REQUIRED_UID = "CT-001-001"


def cargo_row(page, index):
    return page.locator("#cargoRows > .cargo-row").nth(index)


def fill_row(page, index, values):
    for field, value in values.items():
        cargo_row(page, index).locator(f'[data-field="{field}"]').fill(str(value))


def download(page, parent, selector):
    with page.expect_download() as action:
        parent.locator(selector).click()
    return action.value.path().read_bytes()


def verify_exports(bundle, csv_bytes, xlsx_bytes):
    plan = bundle["plan"]
    placed = {p["uid"]: p for p in plan["placements"]}
    outside = {p["uid"] for p in plan["unplaced"]}
    csv_rows = list(csv.DictReader(StringIO(csv_bytes.decode("utf-8-sig"))))
    assert len(csv_rows) == len(placed) + len(outside)
    assert {r["UID"] for r in csv_rows} == placed.keys() | outside
    for line in csv_rows:
        uid = line["UID"]
        coords = tuple(line[key] for key in ("X_mm", "Y_mm", "Z_mm"))
        assert line["Plan_hash"] == plan["plan_hash"]
        if uid in placed:
            assert tuple(map(int, coords)) == tuple(placed[uid]["body_origin_mm"])
        else:
            assert coords == ("", "", "")
    book = load_workbook(BytesIO(xlsx_bytes), read_only=True)
    try:
        sheet = book["Review_hien_truong"]
        assert sheet["A2"].value == bundle["run"]["run_id"]
        rows = list(sheet.iter_rows(min_row=4, values_only=True))
        assert len(rows) == len(csv_rows) and {r[0] for r in rows} == placed.keys() | outside
        for row in rows:
            uid = row[0]
            if uid in placed:
                assert row[10:13] == tuple(placed[uid]["body_size_mm"])
                assert row[13:16] == tuple(placed[uid]["body_origin_mm"])
            else:
                assert row[13:16] == (None, None, None)
    finally:
        book.close()


def solve(page, filename, output, expected_width):
    with page.expect_response(lambda response: response.url.endswith("/solve"), timeout=30000) as action:
        page.locator("#solve").click()
    response = action.value.json()
    assert response["ok"] and response["units"] == 3 and response["target_units"] == 4, response
    assert response["mass_kg"] == "34.000"
    viewer = page.frame_locator("#viewer")
    viewer.locator("#planXlsx").wait_for()
    raw = download(page, viewer, "#json")
    csv_bytes = download(page, viewer, "#csv")
    xlsx = download(page, viewer, "#planXlsx")
    (output / f"{filename}.json").write_bytes(raw)
    (output / f"{filename}.xlsx").write_bytes(xlsx)
    (output / f"{filename}.csv").write_bytes(csv_bytes)
    bundle = json.loads(raw)
    verify_exports(bundle, csv_bytes, xlsx)
    assert {u["uid"] for u in bundle["job"]["cargo_units"] if u["required"]} == {REQUIRED_UID}
    plan = bundle["plan"]
    placement = next(item for item in plan["placements"] if item["uid"] == REQUIRED_UID)
    assert placement["body_size_mm"][1] == expected_width
    checks = [check for check in plan["checks"] if check["required"]]
    assert len(checks) == 11 and all(check["status"] == "PASS" for check in checks)
    attempts = bundle["search_attempts"]
    chosen = bundle["selected_search_attempt"]
    assert attempts[chosen-1]["options"] == bundle["solver_options"]
    return dict(placed=len(plan["placements"]), left_out=[x["uid"] for x in plan["unplaced"]],
                required_width_mm=expected_width, job_id=bundle["job"]["job_id"],
                job_revision=bundle["job"]["job_revision"], job_hash=bundle["job"]["job_hash"],
                run_id=bundle["run"]["run_id"], plan_hash=plan["plan_hash"],
                snapshot_sha256=digest(raw), required_checks_passed=len(checks), selected_search_attempt=chosen,
                attempts=[dict(objective=a["options"]["objective"], seconds=a["seconds"],
                               budget_seconds=a["options"]["time_limit_s"],
                               required_bonus=a["options"].get("priority", {}).get("required_bonus"))
                          for a in attempts])


def annotate(output):
    args = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "excel_feedback.ps1"),
            "-Workbook", str(output / "before.xlsx"), "-ReviewCopy", str(output / "feedback.xlsx")]
    return json.loads(subprocess.check_output(args, encoding="utf-8", timeout=50))


def open_archive(page, path):
    page.locator("#planFile").set_input_files(str(path))
    viewer = page.frame_locator("#viewer")
    viewer.locator("#planXlsx").wait_for()
    return download(page, viewer, "#json")


def test(output, archive_path, expected_archive):
    archive = digest(archive_path.read_bytes())
    assert archive == expected_archive
    check_portable.ZIP = archive_path
    installed = RUNTIME / ("Pilot phản hồi " + uuid.uuid4().hex[:8])
    extract(installed)
    output.mkdir(parents=True, exist_ok=False)
    startup, restart = {}, {}
    errors, blocked = [], []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True, args=["--disable-background-networking"])
        with launch(installed, startup) as port:
            page = browser.new_page(viewport={"width": 1440, "height": 960})
            prepare_page(page, port, errors, blocked)
            page.locator("#case").select_option("20DC")
            page.locator("#payload").fill("34")
            page.locator("#cargoMode").select_option("custom")
            page.locator("#goalMode").select_option("BEST_FEASIBLE_PARTIAL")
            fill_row(page, 0, {"sku": "MOCK-REQ", "lot": "DATAMOCK-M3", "quantity": 1, "length_mm": 450,
                               "width_mm": 300, "height_mm": 220, "mass_kg": 14, "max_above_kg": 0})
            cargo_row(page, 0).locator(".requiredCargo").check()
            page.locator("#addCargoRow").click()
            fill_row(page, 1, {"sku": "MOCK-OPT", "lot": "DATAMOCK-M3", "quantity": 3, "length_mm": 650,
                               "width_mm": 350, "height_mm": 260, "mass_kg": 10, "max_above_kg": 0})
            (output / "job-input.json").write_bytes(download(page, page, "#saveJob"))
            first = solve(page, "before", output, 300)
            original_report = (output / "before.xlsx").read_bytes()
            feedback = annotate(output)
            assert feedback["uid"] == REQUIRED_UID and feedback["run_id"] == first["run_id"]
            assert (output / "before.xlsx").read_bytes() == original_report
            field_change = re.search(r"width_mm ([0-9]+) -> ([0-9]+)$", feedback["observation"])
            assert field_change and int(field_change[1]) == first["required_width_mm"], feedback
            width_mm = int(field_change[2])
            fill_row(page, 0, {"width_mm": width_mm})
            assert page.locator("#viewer").is_hidden()
            second = solve(page, "after", output, width_mm)
            assert first["job_id"] == second["job_id"] and second["job_revision"] == first["job_revision"] + 1
            assert first["job_hash"] != second["job_hash"] and first["plan_hash"] != second["plan_hash"]
            assert first["selected_search_attempt"] == len(first["attempts"]) == 1
            assert second["selected_search_attempt"] == len(second["attempts"]) == 2
            assert first["attempts"][0]["required_bonus"] is None and second["attempts"][0]["required_bonus"] is None
            assert second["attempts"][1]["required_bonus"] and second["attempts"][1]["budget_seconds"] < 15
            page.close()
        with launch(installed, restart) as port:
            legacy = HERE.parent / "required-candidate-repair/original-width300.json"
            prior = legacy.read_bytes()
            retained_path = installed / "app/local-runs" / (digest(prior) + ".json")
            with retained_path.open("xb") as snapshot_file:
                snapshot_file.write(prior)
            legacy_page = browser.new_page()
            prepare_page(legacy_page, port, errors, blocked)
            assert open_archive(legacy_page, legacy) == prior
            legacy_page.close()
            for label, width, height in (("desktop", 1440, 960), ("phone", 390, 844)):
                for name in ("before", "after"):
                    page = browser.new_page(viewport={"width":width, "height":height})
                    prepare_page(page, port, errors, blocked)
                    path = output / f"{name}.json"
                    assert open_archive(page, path) == path.read_bytes()
                    page.frame_locator("#viewer").get_by_role("button", name=REQUIRED_UID).click()
                    page.screenshot(path=output / f"{label}-{name}.png", full_page=True)
                    page.close()
        browser.close()
    assert not errors and not blocked, (errors, blocked)
    result = {
        "dataset": "DataMock", "field_status": "NOT_RUN", "archive_sha256": archive,
        "isolated_installation": installed.relative_to(ROOT).as_posix(),
        "excel_review": feedback, "original_excel_export_sha256": digest(original_report),
        "feedback_copy_sha256": digest((output / "feedback.xlsx").read_bytes()),
        "before": first, "after": second, "exact_reopen_after_restart": ["before.json", "after.json"],
        "tested_viewports": ["desktop", "phone_simulated"], "csv_xlsx_alignment": "PASS",
        "original_release_snapshot_reopened_identical": digest(prior),
        "listeners_closed": all(run.get("port_closed_after_stop") for run in (startup, restart)),
        "non_loopback_browser_requests": blocked
    }
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: 3/4 in both runs, required width 300 -> {width_mm}, exact reopen after restart")


def prepare_page(page, port, errors, blocked):
    url = f"http://127.0.0.1:{port}/"

    def limit_to_loopback(route):
        if route.request.url.startswith(url):
            route.continue_()
        else:
            blocked.append(route.request.url)
            route.abort()

    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("**/*", limit_to_loopback)
    page.goto(url, wait_until="networkidle")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path, default=ZIP)
    parser.add_argument("--archive-sha256", default=ARCHIVE)
    args = parser.parse_args()
    test(args.output.resolve(), args.archive.resolve(), args.archive_sha256)
