"""Exercise the local UI in Edge; launch a new application for each reopen test."""
import csv
import hashlib
import io
import json
import os
from contextlib import contextmanager
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PYTHON = ROOT / ".cvf/runtime/m1-native/venv/Scripts/python.exe"
JOB = ROOT / "reference/handoff-v4.3.1/examples/job_stacked_positive.json"


@contextmanager
def app():
    with subprocess.Popen([str(PYTHON), "-B", "app/container_app.py", "--no-browser"],
                          stdout=subprocess.PIPE, text=True, cwd=ROOT,
                          env=dict(os.environ, PYTHONUNBUFFERED="1")) as proc:
        try:
            url = proc.stdout.readline().strip()
            assert url.startswith("http://127.0.0.1:")
            yield url
        finally:
            proc.terminate()


def verify(browser, label, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    with app() as url:
        page.goto(url)
        page.locator("#jobFile").set_input_files(str(JOB))
        page.wait_for_function("document.querySelector('#case').value==='upload'")
        page.screenshot(path=OUT / (label + "-open.png"), full_page=True)
        page.click("#solve")
        viewer = page.frame_locator("#viewer")
        viewer.locator("#count").wait_for()
        assert "5/5" in page.locator("#status").inner_text()
        assert "5 / 5" in viewer.locator("#count").inner_text()
        viewer.get_by_role("button", name="STACK-B-001").click()
        assert "12 kg" in viewer.locator("#detail").inner_text()
        page.evaluate("scrollTo(0,0)")
        page.screenshot(path=OUT / (label + "-loaded.png"), full_page=True)
        viewer.locator("#reset").click()
        viewer.locator("#next").click()
        assert "1 / 5" in viewer.locator("#count").inner_text()
        viewer.locator("#play").click()
        page.wait_for_timeout(300)
        viewer.locator("#play").click()
        viewer.locator("#prev").click()
        downloaded = {}
        for fmt in ("json", "csv"):
            with page.expect_download() as download:
                viewer.locator("#" + fmt).click()
            downloaded[fmt] = download.value.path().read_bytes()
        bundle = json.loads(downloaded["json"])
        plan = bundle["plan"]
        assert bundle["job"] == json.loads(JOB.read_bytes())
        assert plan["source"]["run_id"] == bundle["run"]["run_id"]
        assert not plan["unplaced"] and len(plan["placements"]) == 5
        assert len(plan["checks"]) == 11 and all(r["status"] == "PASS" for r in plan["checks"])
        rows = list(csv.DictReader(io.StringIO(downloaded["csv"].decode("utf-8-sig"))))
        assert len(rows) == 5
        for row, placement in zip(rows, plan["placements"]):
            assert row["UID"] == placement["uid"] and row["Huong"] == placement["orientation"]
            assert [int(row[k]) for k in ("X_mm", "Y_mm", "Z_mm")] == placement["body_origin_mm"]
            assert row["Run_ID"] == bundle["run"]["run_id"] and row["Plan_hash"] == plan["plan_hash"]
        if label == "desktop":
            (OUT / "export.json").write_bytes(downloaded["json"])
            (OUT / "export.csv").write_bytes(downloaded["csv"])
        page.select_option("#case", "negative")
        assert page.locator("#viewer").is_hidden()
        with page.expect_response(lambda rsp: rsp.url.endswith("/solve")) as response:
            page.click("#solve")
        negative = response.value.json()
        assert negative["ok"] is False and len(negative["outside"]) == 5
        assert negative["job_hash"] != bundle["job"]["job_hash"]
        assert page.locator("#viewer").is_hidden()
        assert "50.000 kg" in page.locator("#status").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    with app() as url:
        page.goto(url)
        def upload(data):
            page.locator("#planFile").set_input_files({"name": "plan.json", "mimeType": "application/json", "buffer": data})
        upload(downloaded["json"])
        viewer = page.frame_locator("#viewer")
        viewer.locator("#count").wait_for()
        assert viewer.locator("#run-id").inner_text() == bundle["run"]["run_id"]
        bundle["plan"]["placements"][0]["body_origin_mm"][0] += 1
        upload(json.dumps(bundle).encode())
        page.wait_for_function("document.querySelector('#status').textContent.includes('không khớp')")
        assert page.locator("#viewer").is_hidden() and not errors
    page.close()
    return {"viewport": label, "run_id": bundle["run"]["run_id"], "negative": negative,
            "json_sha256": hashlib.sha256(downloaded["json"]).hexdigest(), "passed": True}


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        results = [verify(browser, "desktop", 1440, 960), verify(browser, "phone", 390, 844)]
        assert results[0]["run_id"] != results[1]["run_id"]
        browser.close()
    (OUT / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
