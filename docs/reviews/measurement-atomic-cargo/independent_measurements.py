"""Exercise source-bound measurement selection through the real companion entry point."""

from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(value).hexdigest()


def observations():
    meta = {
        "artifact_kind": "RAW_MEASUREMENT_OBSERVATIONS",
        "support_record_version": "1.0.0",
        "record_status": "COMPLETE",
        "record_id": "SYNTHETIC-MVP-REVIEW",
        "record_revision": 7,
        "evidence_kind": "SYNTHETIC",
        "sku": "QA-BOX",
        "lot": "LOT-0001",
        "packing_spec_reference": "Independent test carton fixture",
        "measurement_context": {
            "cargo_filled_state": "Filled",
            "closure_state": "Closed",
            "stacking_or_load_state": "Free standing",
            "sample_selection_method": "Synthetic three repeat observations",
            "axis_reference": "Same marked XYZ",
            "instrument_and_resolution": "Synthetic exact millimetres",
            "outer_dimension_method": "Outer",
            "compression_or_handling_during_measurement": "None",
            "normalization_rule": "EXACT_INTEGER_MM",
            "operator": "Reviewer synthetic fixture",
            "source_reference": "Local independent sample, no field observation",
        },
        "unresolved_data_issues": [],
    }
    meta["observations"] = [
        dict(observation_id=key, sample_id="CARTON-01", sample_label="One physical carton",
             observed_unit="mm", observed_size=edges, normalized_mm=list(edges), observed_at=instant,
             state_exception=exception)
        for key, edges, instant, exception in (
            ("R1", [470, 310, 260], "2026-12-11T01:04:00Z", None),
            ("R2", [472, 308, 262], "2026-12-11T08:02:00+07:00", None),
            ("R3", [471, 309, 261], "2026-12-11T03:32:00+03:00", None),
            ("R4", [999, 999, 999], "2026-12-11T01:09:00Z", "Open after the last reading"),
        )
    ]
    request = dict(selected_observation_ids=["R3", "R1", "R2"],
                   excluded_observations_with_reasons=[dict(observation_id="R4", reason="Opened carton")],
                   selection_reason="Compare repeats in the one declared condition",
                   prepared_by="Independent local QA", prepared_at="2026-12-11T10:00:00+07:00")
    return meta, request


def environment():
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "LOCALAPPDATA", "USERPROFILE",
    }}
    env["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def invoke(python, work, args, expected=0):
    result = subprocess.run([str(python), "-B", *args], cwd=work, env=environment(), timeout=15, capture_output=True)
    assert result.returncode == expected, (args, result.returncode, result.stderr.decode("utf-8", "replace"))
    return result


def base_jobs(install, python, output):
    code = """
import sys
from pathlib import Path
sys.path.insert(0,str(Path('app').resolve()))
from container_app import preset_job,canonical
out=Path(sys.argv[1])
row={'sku':'QA-BOX','lot':'LOT-0001','quantity':1,'length_mm':454,'width_mm':302,'height_mm':252,
     'mass_kg':'7.500','max_above_kg':'0.000'}
for name,value in [('measured',row),('nominal',dict(row,dimension_mode='NOMINAL')),
    ('conservative',dict(row,dimension_mode='CONSERVATIVE',physical_bulge_faces_mm=[1,2,3,4,5,6]))]:
    (out/(name+'.json')).write_bytes(canonical(preset_job('20DC','1000.000',[value])))
"""
    invoke(python, install, ["-c", code, str(output)])


def verify(install, python, output):
    base_jobs(install, python, output)
    raw, request = observations()
    originals = output / "originals"
    originals.mkdir()
    raw_file = originals / "raw.json"
    request_file = originals / "selection-request.json"
    raw_file.write_bytes(canonical(raw))
    request_file.write_bytes(canonical(request))
    primary = output / "selection"
    primary.mkdir()
    base_job = output / "measured.json"
    root_bytes = base_job.read_bytes()

    def apply(destination, source=raw_file, options=request_file, base=base_job, status=0):
        return invoke(python, install, ["app/select_measurements.py", str(source), str(options), str(base),
                                        "CT-001", str(destination)], expected=status)

    apply(primary)
    selected = next(primary.glob("OBSERVED-MAX-*.json"))
    updated = next(primary.glob("Job-*.json"))
    selected_bytes, updated_bytes = selected.read_bytes(), updated.read_bytes()
    profile = json.loads(selected_bytes)
    job = json.loads(updated_bytes)
    assert profile["selected_outer_mm"] == [472, 310, 262]
    assert (profile["sample_count"], profile["selected_observation_count"]) == (1, 3)
    assert profile["last_selected_observation_at"] == "2026-12-11T01:04:00Z"
    assert profile["selected_observation_ids"] == ["R1", "R2", "R3"]
    assert profile["excluded_observations_with_reasons"] == request["excluded_observations_with_reasons"]
    raw_hash = digest(raw_file.read_bytes())
    assert profile["raw_sources"] == [{"record_id": raw["record_id"], "record_revision": 7, "sha256": raw_hash}]
    selection_core = {k: v for k, v in profile.items() if k not in {"record_id", "profile_revision",
                                                                   "canonical_mapping_preview"}}
    selection_hash = digest(canonical(selection_core))
    cargo = job["cargo_types"][0]
    assert cargo["measured_outer_mm"] == [472, 310, 262]
    assert cargo["profile_revision"] == "OBSERVED-MAX-" + selection_hash
    assert cargo["measurement_source"] == dict(kind="SYNTHETIC", reference="selection-sha256:" + selection_hash,
                                               sample_count=1, measured_at="2026-12-11T01:04:00Z")
    assert job["job_hash"] != json.loads(root_bytes)["job_hash"]
    apply(primary)
    assert selected.read_bytes() == selected_bytes and updated.read_bytes() == updated_bytes
    assert raw_file.read_bytes() == canonical(raw) and base_job.read_bytes() == root_bytes

    other = output / "reordered-selection"
    other.mkdir()
    alternate_raw = deepcopy(raw)
    alternate_raw["observations"].reverse()
    alternate_file = originals / "raw-reordered.json"
    alternate_file.write_bytes(canonical(alternate_raw))
    apply(other, source=alternate_file)
    reordered = json.loads(next(other.glob("OBSERVED-MAX-*.json")).read_bytes())
    assert reordered["selected_outer_mm"] == profile["selected_outer_mm"]
    assert reordered["sample_count"] == profile["sample_count"]
    assert reordered["raw_sources"][0]["sha256"] == digest(alternate_file.read_bytes())

    vectors = [
        ("unit", "observed_unit", "cm"), ("fraction", "observed_size", [470, 310, 260.5]),
        ("boolean", "observed_size", [470, True, 260]), ("zero", "observed_size", [0, 310, 260]),
        ("too_large", "observed_size", [100001, 310, 260]), ("normalized", "normalized_mm", [470, 309, 260]),
        ("different_lot", "lot", "ELSE"), ("different_sku", "sku", "ELSE"), ("different_axes", "axis_reference", "REV"),
        ("different_state", "state_exception", "Open"), ("timezone_missing", "observed_at", "2026-12-11T01:04:00"),
        ("missing_sample", "sample_id", ""), ("duplicate_observation", "observation_id", "R2"),
    ]
    rejected_destination = output / "no-output-on-rejected-input"
    rejected_destination.mkdir()
    rejected_file = originals / "rejected.json"
    rejected_codes = {}
    for name, key, value in vectors:
        invalid = deepcopy(raw)
        invalid["observations"][0][key] = value
        rejected_file.write_bytes(canonical(invalid))
        rejected_codes[name] = apply(rejected_destination, source=rejected_file, status=2).returncode
    for name, fields in [
        ("invalid_record_status", {"record_status": "INVALID"}),
        ("empty_template", {"record_status": "EMPTY_TEMPLATE"}),
        ("unresolved_null", {"unresolved_data_issues": None}),
        ("unresolved_issue", {"unresolved_data_issues": ["Recheck"]}),
    ]:
        rejected_file.write_bytes(canonical(raw | fields))
        rejected_codes[name] = apply(rejected_destination, source=rejected_file, status=2).returncode
    rejected_file.write_bytes(raw_file.read_bytes()[:-1] + b',"notes":NaN}')
    rejected_codes["nonfinite_json"] = apply(rejected_destination, source=rejected_file, status=2).returncode
    rejected_file.write_bytes(b" " * 200001)
    rejected_codes["input_size"] = apply(rejected_destination, source=rejected_file, status=2).returncode
    for name in ("nominal", "conservative"):
        rejected_codes[name] = apply(rejected_destination, base=output / (name + ".json"), status=2).returncode
    assert not list(rejected_destination.iterdir())

    return {
        "python": str(python), "input": str(raw_file), "raw_sha256": raw_hash,
        "profile": str(selected), "profile_file_sha256": digest(selected_bytes), "selection_hash": selection_hash,
        "selected_outer_mm": profile["selected_outer_mm"], "physical_sample_count": profile["sample_count"],
        "observation_count": profile["selected_observation_count"], "latest_utc": profile["last_selected_observation_at"],
        "output_job": str(updated), "job_hash": job["job_hash"], "repeat_immutable": True,
        "reordered_dimensions_unchanged": True, "rejected": rejected_codes,
    }


if __name__ == "__main__":
    install = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
    python = install / "runtime/python/python.exe" if install != ROOT else sys.executable
    output_root = ROOT / ".cvf/runtime/windows-packaging"
    output_root.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="Hồ sơ đo độc lập ", dir=output_root))
    print(json.dumps(verify(install, python, output), indent=2))
