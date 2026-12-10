"""Verify viewer arithmetic and source handling with local snapshots and finite fixtures."""
import copy
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT / "reference/handoff-v4.3.1"
sys.path.insert(0, str(REFERENCE / "qa"))
from check_handoff import digest, validate_plan


def read(path):
    return json.loads(path.read_bytes())


def rebind(bundle):
    job, run, plan = (bundle[k] for k in ("job", "run", "plan"))
    job["job_hash"] = digest(job, "Job")
    run["job_ref"]["job_hash"] = job["job_hash"]
    plan["source"]["job_hash"] = job["job_hash"]
    plan["plan_hash"] = digest(plan, "Plan")
    return bundle


def rounding_fixture(template, interior, body, payload, mass):
    bundle = copy.deepcopy(template)
    job, plan = bundle["job"], bundle["plan"]
    first = plan["placements"][0]
    unit = next(u for u in job["cargo_units"] if u["uid"] == first["uid"])
    cargo_type = next(t for t in job["cargo_types"] if t["cargo_type_id"] == unit["cargo_type_id"])
    job["container"]["interior_mm"] = interior
    job["container"]["payload_kg"] = payload
    job["cargo_units"] = [unit]
    job["cargo_types"] = [cargo_type]
    job["goal"]["target_uids"] = [unit["uid"]]
    cargo_type["gross_mass_kg"] = mass
    first["body_size_mm"] = body
    first["body_origin_mm"] = [0, 0, 0]
    plan["placements"] = [first]
    plan["unplaced"] = []
    return rebind(bundle)


def cases():
    prefix = ROOT / "docs/reviews"
    for path, expected in (
        ("m1-integration/export.json", ("36%", "34,64%", "5 / 5")),
        ("iso-presets/20DC.json", ("5,4%", "1,16%", "5 / 5")),
        ("cargo-csv/desktop-export.json", ("3,3%", "0,45%", "3 / 3")),
        ("cargo-xlsx/desktop-export.json", ("3,3%", "0,45%", "3 / 3")),
    ):
        yield path, read(prefix / path), expected, {}

    partial = {key: read(REFERENCE / "examples" / (key + "_partial.json"))
               for key in ("job", "run", "plan")}
    partial["format"] = "cvf.carton-preview@1"
    assert validate_plan(partial["job"], partial["plan"])["I02"] == "PASS"
    yield "reference partial", partial, ("18,67%", "10,33%", "3 / 4"), {"placedDetail": "1"}

    subset = copy.deepcopy(partial)
    subset["job"]["goal"]["target_uids"].remove("B-002")
    rebind(subset)
    assert validate_plan(subset["job"], subset["plan"])["I02"] == "PASS"
    yield "optional unit outside target", subset, ("18,67%", "10,33%", "3 / 3"), {}

    zero = copy.deepcopy(partial)
    zero["plan"]["placements"] = []
    zero["plan"]["unplaced"] = [{"uid": u["uid"]} for u in zero["job"]["cargo_units"]]
    for unit in zero["job"]["cargo_units"]:
        unit["required"] = False
    yield "zero placement display", rebind(zero), ("0%", "0%", "0 / 4"), {"placedDetail": "4"}

    full = rounding_fixture(partial, [100, 100, 100], [100, 100, 100], "1000.000", "1000.000")
    yield "exact full", full, ("100%", "100%", "1 / 1"), {"payloadRemaining": "0", "volumeRemaining": "0"}

    near_zero = rounding_fixture(partial, [5867, 2330, 2350], [1, 1, 1], "1000.000", "0.001")
    yield "positive near zero", near_zero, ("< 0,01%", "< 0,01%", "1 / 1"), {"volumeUsed": "< 0,000001"}

    near_full = rounding_fixture(partial, [100001, 1, 1], [100000, 1, 1], "1000.000", "999.999")
    yield "below exact full", near_full, ("< 100%", "< 100%", "1 / 1"), {"volumeRemaining": "< 0,000001"}

    for name, field, value, diagnostic in (
        ("zero payload", "payload_kg", "0.000", "payload_kg"),
        ("missing payload", "payload_kg", None, "payload_kg"),
        ("zero dimension", "interior_mm", [5867, 0, 2350], "interior_mm"),
        ("missing dimensions", "interior_mm", None, "interior_mm"),
    ):
        invalid = copy.deepcopy(partial)
        if value is None:
            del invalid["job"]["container"][field]
        else:
            invalid["job"]["container"][field] = value
        mass_failed = field == "payload_kg"
        expected = (("", "10,33%", "") if mass_failed else ("18,67%", "", ""))
        yield name, invalid, expected, {"massError" if mass_failed else "volumeError": diagnostic}

    zero_mass = copy.deepcopy(partial)
    zero_mass["job"]["cargo_types"][0]["gross_mass_kg"] = "0.000"
    yield "invalid placed mass", zero_mass, ("", "10,33%", ""), {"massError": "gross_mass_kg"}

    bad_run = copy.deepcopy(partial)
    bad_run["run"]["run_id"] = "DIFFERENT-RUN"
    yield "different Run source", bad_run, ("", "", ""), {"massError": "Job"}

    duplicate = copy.deepcopy(partial)
    duplicate["plan"]["placements"].append(duplicate["plan"]["placements"][0])
    yield "duplicate placement", duplicate, ("", "", ""), {"massError": "kiện"}

    missing_unit = copy.deepcopy(partial)
    missing_unit["plan"]["unplaced"] = []
    yield "missing unit record", missing_unit, ("", "", ""), {"massError": "kiện"}

    wrong_policy = copy.deepcopy(partial)
    wrong_policy["plan"]["validation_policy_version"] = "other-policy"
    yield "wrong validation policy", wrong_policy, ("", "", ""), {"massError": "kiểm tra"}

    wrong_hash = copy.deepcopy(partial)
    wrong_hash["plan"]["plan_hash"] = "invalid-plan-hash"
    yield "malformed Plan hash", wrong_hash, ("", "", ""), {"massError": "định danh phương án"}


def rendered(page, element_id):
    node = page.locator("#" + element_id)
    return node.text_content() if node.count() else ""


def main():
    template = (ROOT / "preview/viewer.html").read_text(encoding="utf-8")
    marker = '<script id="source" type="application/json">'
    start = template.index(marker) + len(marker)
    end = template.index("</script>", start)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        for name, bundle, expected, extra in cases():
            page = browser.new_page(viewport={"width": 390, "height": 844})
            source = json.dumps(bundle, ensure_ascii=False).replace("<", "\\u003c")
            page.set_content(template[:start] + source + template[end:])
            observed = tuple(rendered(page, key) for key in ("payloadPercent", "volumePercent", "placedTotal"))
            assert observed == expected, (name, observed, expected)
            for key, text in extra.items():
                assert text in rendered(page, key), (name, key, rendered(page, key), text)
            print("PASS", name)
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
