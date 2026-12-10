"""Local one-container packing interface for the M1 five-carton case."""
import argparse
import copy
import hashlib
import json
import re
import subprocess
import sys
import uuid
import webbrowser
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "probes"))
import m1_native_probe as native
sys.path.insert(0, str(native.REFERENCE / "qa"))
import check_handoff as checks

RUNTIME = ROOT / ".cvf/runtime/m1-native"
STORE = ROOT / "app/local-runs"
VIEWER = ROOT / "preview/viewer.html"
FIXTURE = native.job_input()


def run_job(job):
    # The bounded M1 encoder supports the verified inventory and a changed payload.
    original = copy.deepcopy(FIXTURE)
    payload = job["container"]["payload_kg"]
    if not isinstance(payload, str) or not re.fullmatch(r"[0-9]{1,6}\.[0-9]{3}", payload) or Decimal(payload) <= 0:
        raise ValueError("Tải cho phép phải là số kg dương với ba chữ số thập phân.")
    original["container"]["payload_kg"] = payload
    if canonical(job) != canonical(FIXTURE) and (Decimal(payload) >= Decimal("54") or job["job_revision"] != FIXTURE["job_revision"] + 1):
        raise ValueError("Chỉ hỗ trợ Job 5 kiện đã kiểm và bản thử giảm tải dưới 54 kg.")
    if type(job["job_revision"]) is not int or job["job_revision"] < 1:
        raise ValueError("Phiên bản Job không hợp lệ.")
    original["job_revision"] = job["job_revision"]
    original["job_hash"] = checks.digest(original, "Job")
    if canonical(original) != canonical(job):
        raise ValueError("M1 hỗ trợ Job mẫu 5 kiện và thay đổi tải cho phép. Dữ liệu hoặc hash không khớp.")
    types = {t["cargo_type_id"]: t for t in job["cargo_types"]}
    mass = sum(Decimal(types[u["cargo_type_id"]]["gross_mass_kg"]) for u in job["cargo_units"])
    if mass > Decimal(payload):
        return {"ok": False, "job_id": job["job_id"], "job_revision": job["job_revision"], "job_hash": job["job_hash"], "reason": f"Tổng {mass:g} kg vượt tải cho phép {payload} kg. Chưa thể đóng đủ đơn hàng vào một container.", "outside": [u["uid"] for u in job["cargo_units"]]}
    identity = native.artifact(RUNTIME / "wheelhouse" / native.WHEEL)
    raw = {"artifact": identity}
    options = native.solver_input(job, "Knapsack")
    native.run_native(options, identity, raw)
    candidate = native.normalize(job, raw, "PACK-" + uuid.uuid4().hex)
    plan = candidate["plan"]
    if plan["source"]["job_hash"] != job["job_hash"] or len(plan["checks"]) != len(job["policy"]["required_checks"]):
        raise ValueError("Kết quả thiếu nguồn hoặc thiếu phép kiểm.")
    if plan["plan_validation"] != "VALIDATED_DECLARED_CHECKS" or plan["unplaced"]:
        return {"ok": False, "reason": "Bộ giải chưa tìm được phương án đóng đủ đạt kiểm tra.", "outside": [u["uid"] for u in plan["unplaced"]]}
    return {"ok": True, "bundle": {"format": "packing-m1", "job": job, "run": candidate["run"], "plan": plan, "s02_per_uid": candidate["s02_per_uid"], "solver_options": options, "native_certificate": raw["certificate_csv"], "native_result": raw["native_result"]}}


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Trường JSON bị trùng: " + key)
        result[key] = value
    return result


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def snapshot(bundle):
    return STORE / (hashlib.sha256(canonical(bundle)).hexdigest() + ".json")


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime="application/json", status=200):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def parse_request(self):
        if not super().parse_request():
            return False
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            self.send_error(403)
            return False
        return True

    def do_GET(self):
        if self.path == "/":
            self.send(Path(__file__).with_name("index.html").read_bytes(), "text/html")
        elif self.path == "/job":
            self.send(FIXTURE)
        elif re.fullmatch(r"/view/[0-9a-f]{64}", self.path):
            path = STORE / (self.path.split("/")[-1] + ".json")
            if not path.is_file():
                return self.send({"error": "Không tìm thấy lần chạy."}, status=404)
            try:
                bundle = json.loads(path.read_bytes(), object_pairs_hook=unique_fields)
                if snapshot(bundle) != path:
                    raise ValueError("hash mismatch")
            except (OSError, ValueError, RecursionError):
                return self.send({"error": "Stored snapshot integrity check failed."}, status=409)
            page = VIEWER.read_text(encoding="utf-8")
            marker = '<script id="source" type="application/json">'
            start = page.index(marker) + len(marker)
            end = page.index("</script>", start)
            page = page[:start] + canonical(bundle).decode().replace("<", "\\u003c") + page[end:]
            page = page.replace("let time=0, playing=false", "let time=placements.length, playing=false").replace("Phương án 5 carton", "5 carton trong một container")
            page = page.replace("Giới hạn mẫu 150 kg", f'Tải cho phép {Decimal(bundle["job"]["container"]["payload_kg"]):g} kg')
            page = page.replace("JSON.stringify(source,null,2)", "document.getElementById('source').textContent")
            self.send(page.encode(), "text/html")
        else:
            self.send({}, status=404)

    def do_POST(self):
        if self.headers.get("Origin") != "http://127.0.0.1:" + str(self.server.server_port):
            return self.send({}, status=403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 200000:
                raise ValueError("Tệp vượt giới hạn.")
            obj = json.loads(self.rfile.read(size), object_pairs_hook=unique_fields)
            if self.path == "/reopen":
                if not isinstance(obj, dict):
                    raise ValueError("Tệp phương án không hợp lệ.")
                path = snapshot(obj)
                if not path.is_file() or json.loads(path.read_bytes()) != obj:
                    raise ValueError("Tệp không khớp lần chạy đã lưu trên máy.")
                return self.send({"view": "/view/" + path.stem})
            if self.path != "/solve":
                return self.send({}, status=404)
            job = json.loads(obj["jobText"], object_pairs_hook=unique_fields) if "jobText" in obj else obj["job"]
            if not isinstance(job, dict):
                raise ValueError("Chọn tệp Job hợp lệ.")
            override = obj.get("payload")
            if override is not None:
                if canonical(job) != canonical(FIXTURE):
                    raise ValueError("Chỉ sửa tải trực tiếp trên Job mẫu.")
                job["container"]["payload_kg"] = override
                job["job_revision"] += 1
                job["job_hash"] = checks.digest(job, "Job")
            child = subprocess.run([sys.executable, "-B", __file__, "--worker"], input=canonical(job), capture_output=True, timeout=22)
            if child.returncode:
                raise ValueError("Lỗi bộ giải hoặc môi trường cục bộ.")
            result = json.loads(child.stdout)
            if not result.get("ok") and "job_hash" in result:
                STORE.mkdir(parents=True, exist_ok=True)
                (STORE / ("failure-" + uuid.uuid4().hex + ".json")).write_bytes(canonical({"job":job,"outcome":result}))
            if "error" in result:
                raise ValueError(result["error"])
            if result["ok"]:
                bundle = result.pop("bundle")
                STORE.mkdir(parents=True, exist_ok=True)
                path = snapshot(bundle)
                tmp = path.with_suffix(".tmp")
                tmp.write_bytes(canonical(bundle))
                tmp.replace(path)
                result["view"] = "/view/" + path.stem
                result["units"] = len(bundle["plan"]["placements"])
            self.send(result)
        except (ValueError, TypeError, KeyError, OSError, subprocess.TimeoutExpired, RecursionError) as exc:
            self.send({"error": str(exc)}, status=400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.worker:
        try:
            result = run_job(json.load(sys.stdin.buffer))
        except Exception as exc:
            result = {"error": str(exc)}
        sys.stdout.buffer.write(canonical(result))
    else:
        with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            print(url, flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
