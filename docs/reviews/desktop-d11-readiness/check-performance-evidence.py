"""Check the frozen benchmark thresholds and exact package, run and Excel identities."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


base, final = read("d7-100"), read("d11-100")
for key in ("run", "plan_hash", "job_hash", "fixture_sha256", "probe_uid",
            "checked_workbook_rows_sha256", "above_floor", "placed", "total"):
    assert base[key] == final[key], key
assert sha256((HERE / "benchmark-100.cllot").read_bytes()).hexdigest() == final["fixture_sha256"]
assert read("build")["app_sha256"] == final["app_sha256"]
assert read("d7-before") == read("d7-after")
assert final["solve_s"] <= 15 and final["inspect_s"] <= 4
assert (final["total"], final["placed"], final["above_floor"]) == (100, 99, 84)
for mode, metrics_name in (("orbit", "d11-performance"), ("flat", "d11-flat-performance")):
    metrics = read(metrics_name)
    raster = read("d11-" + mode + "-raster")
    assert metrics["app_sha256"] == raster["app"] == final["app_sha256"]
    assert metrics["run"] == raster["run"] == final["run"]
    assert metrics["view_ready_s"] <= 5 and metrics["selection_ms"] <= 750 and metrics["yaw_ack_ms"] <= 750
    assert metrics["selected"].startswith(final["probe_uid"])
    assert metrics["dense_max_colored_samples"] > 0 and metrics["dense_distinct_transitions"] >= 2
    assert metrics["dense_sample_s"] <= 2 and len(set(metrics["playback_states"])) >= 3
    assert raster["distinct_transitions"] >= 2 and raster["max_colored_pixels"] > 0
camera = read("d11-camera")
assert camera["app_sha256"] == final["app_sha256"] and camera["run"] == final["run"]
assert abs(camera["yaw_after"] - camera["yaw_before"]) > 10
assert camera["selected"].startswith(final["probe_uid"]) and "X/Y" in camera["projection"]
print("PASS exact installed identity, 100 workbook rows, backend and window timing, native movement, orbit and 2D")
