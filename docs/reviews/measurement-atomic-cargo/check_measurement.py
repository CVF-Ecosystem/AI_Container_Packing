"""Recreate a synthetic measurement selection and exercise it through the production solver."""
import copy
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "app"))
import container_app as app
from measurement_profile import canonical, select
from select_measurements import apply_profile
from hashlib import sha256


def example():
    raw = json.loads((ROOT / "reference/handoff-v4.3.1/templates/raw_measurement_observations.json").read_bytes())
    raw.update(record_status="COMPLETE", record_id="DATAMOCK-CARTON-01", record_revision=1, evidence_kind="SYNTHETIC",
               sku="MOCK-01", lot="A", packing_spec_reference="Carton dữ liệu giả lập đóng nắp.")
    raw["measurement_context"] = dict.fromkeys(raw["measurement_context"], "DataMock")
    raw["measurement_context"]["normalization_rule"] = "EXACT_INTEGER_MM"
    values = ([470,310,260], [472,308,262], [471,309,261], [999,999,999])
    raw["observations"] = [
        {"observation_id": str(i+1), "sample_id": "MOCK-001", "sample_label": "Carton mẫu 1",
         "observed_at": f"2026-12-11T08:0{i}:00+07:00", "observed_size": dims,
         "observed_unit": "mm", "normalized_mm": dims, "state_exception": "Carton đang mở" if i == 3 else None}
        for i, dims in enumerate(values)
    ]
    request = {"selected_observation_ids": ["2","3","1"],
               "excluded_observations_with_reasons": [{"observation_id": "4", "reason": "Mẫu đang mở nắp."}],
               "selection_reason": "Giữ các quan sát DataMock ở cùng trạng thái.",
               "prepared_by": "Local QA", "prepared_at": "2026-12-11T09:00:00+07:00"}
    return raw, request


def check():
    raw, request = example()
    digest = sha256(canonical(raw)).hexdigest()
    selection = select(raw, digest, request)
    assert selection["selected_outer_mm"] == [472, 310, 262]
    assert (selection["sample_count"], selection["selected_observation_count"]) == (1, 3)
    assert selection["last_selected_observation_at"] == "2026-12-11T01:02:00Z"
    assert selection["raw_sources"][0]["sha256"] == digest
    for changed, expected in (
        (dict(observed_unit="cm"), "unit"),
        (dict(observed_size=[470.5,310,260]), "fraction"),
        (dict(lot="OTHER"), "lot"),
        (dict(state_exception="Không cùng trạng thái"), "state"),
    ):
        invalid = copy.deepcopy(raw)
        invalid["observations"][0].update(changed)
        try:
            select(invalid, digest, request)
        except ValueError:
            print("PASS rejected", expected)
        else:
            raise AssertionError(expected)
    raw["observations"].reverse()
    request["selected_observation_ids"].reverse()
    assert select(raw, digest, request) == selection
    base_row = {"sku":"MOCK-01","lot":"A","quantity":1,"length_mm":450,"width_mm":300,"height_mm":250,
                "mass_kg":"10.000","max_above_kg":"0.000"}
    for mode in ("NOMINAL", "CONSERVATIVE"):
        row = dict(base_row, dimension_mode=mode)
        if mode == "CONSERVATIVE":
            row["physical_bulge_faces_mm"] = [1,1,0,0,0,0]
        try:
            apply_profile(app.preset_job("20DC", "1000.000", [row]), selection, "CT-001")
        except ValueError:
            print("PASS retains separately declared nominal dimensions", mode)
        else:
            raise AssertionError(mode)
    job = app.preset_job("20DC","1000.000",[base_row])
    revised = apply_profile(job, selection, "CT-001")
    assert revised["job_hash"] != job["job_hash"]
    assert revised["cargo_types"][0]["measurement_source"]["kind"] == "SYNTHETIC"
    assert job["cargo_types"][0]["measured_outer_mm"] == [450,300,250]
    result = app.run_job(revised)
    assert result["ok"] and result["bundle"]["plan"]["placements"][0]["body_size_mm"] == [472,310,262]
    assert all(row["status"] == "PASS" for row in result["bundle"]["plan"]["checks"] if row["required"])
    print("PASS 3 observations / 1 physical carton, maxima 472 × 310 × 262, exact native Job")


if __name__ == "__main__":
    check()
