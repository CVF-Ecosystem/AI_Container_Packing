"""Review the actual app's old response handling while a second tab saves a newer Job."""

import asyncio
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from playwright.async_api import async_playwright, expect


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PYTHON = ROOT / ".cvf/runtime/m1-native/venv/Scripts/python.exe"
RUNNER = """
import sys
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path('app').resolve()))
import container_app
container_app.STORE=Path(sys.argv[1])
with ThreadingHTTPServer(('127.0.0.1',0),container_app.Handler) as service:
    print(f'http://127.0.0.1:{service.server_port}/',flush=True)
    service.serve_forever()
"""


async def run_ui(url, source):
    job_file = json.loads(source.read_bytes())
    ready, allow = asyncio.Event(), asyncio.Event()
    pending = {}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="msedge", headless=True, args=["--disable-background-networking"])
        pages = await browser.new_context(viewport={"width": 390, "height": 844})
        a, b = await pages.new_page(), await pages.new_page()
        asynchronous_errors = []
        for tab in (a, b):
            tab.on("pageerror", lambda error: asynchronous_errors.append(str(error)))
        async def held(route):
            response = await route.fetch()
            pending["response"] = await response.json()
            ready.set()
            try:
                await asyncio.wait_for(allow.wait(), 14)
                await route.fulfill(response=response)
            finally:
                allow.set()

        await a.route("**/solve", held)
        for tab in (a,b):
            await tab.goto(url,wait_until="networkidle")
        await a.locator("#jobFile").set_input_files(str(source))
        await expect(a.locator("#status")).to_contain_text("Đã chọn Job",timeout=10000)
        first = a.locator("#cargoRows > .cargo-row").first
        await expect(first).to_contain_text("dữ liệu giả lập")
        await a.locator("#solve").click()
        await asyncio.wait_for(ready.wait(), 22)
        response = pending["response"]
        assert response["ok"], response
        try:
            await b.locator("#readActiveJob").click()
            await expect(b.locator("#status")).to_contain_text("Đã mở Job phiên bản")
            before = await b.request.get(url+"job/active")
            old_identity = (await before.json())["expected"]
            await b.locator("#payload").fill("1001")
            async with b.expect_download() as saved:
                await b.locator("#saveJob").click()
            newer = json.loads((await (await saved.value).path()).read_bytes())
            assert (newer["job_id"], newer["job_revision"]) == (old_identity["job_id"], old_identity["job_revision"]+1)
            assert newer["job_hash"] != old_identity["job_hash"]
        finally:
            allow.set()
        await expect(a.locator("#status")).to_contain_text("Job mới đang được dùng.",timeout=12000)
        await expect(a.locator("#status")).not_to_contain_text("Đã xếp")
        view = a.frame_locator("#viewer")
        await expect(view.locator("#run-id")).to_have_text(response["run_id"])
        await expect(view.locator("#dataLabel")).to_have_text("Có dữ liệu giả lập")
        await view.locator(".box-item").first.click()
        await expect(view.locator("#detail")).to_contain_text("Nguồn kích thước")
        await expect(view.locator("#detail")).to_contain_text("Giả lập")
        async with a.expect_download() as exact:
            await view.locator("#json").click()
        raw = (await (await exact.value).path()).read_bytes()
        frozen = json.loads(raw)
        assert {k:frozen["job"][k] for k in old_identity} == old_identity
        assert frozen["job"]["cargo_types"][0]["measurement_source"] == job_file["cargo_types"][0]["measurement_source"]
        assert frozen["plan"]["placements"][0]["body_size_mm"] == [472,310,262]
        await a.locator("#planFile").set_input_files({"name":"archived.json","mimeType":"application/json","buffer":raw})
        await expect(a.locator("#status")).to_contain_text("Đã mở lại phương án đã lưu")
        await expect(a.frame_locator("#viewer").locator("#run-id")).to_have_text(response["run_id"])
        recent = b.locator("#cargoRows > .cargo-row").first
        await recent.locator('[data-field="sku"]').fill("MANUAL-SKU")
        async with b.expect_download() as manual:
            await b.locator("#saveJob").click()
        source_after = json.loads((await (await manual.value).path()).read_bytes())["cargo_types"][0]["measurement_source"]
        assert source_after["kind"]=="DECLARED" and source_after["sample_count"]==0
        before_file_picker = await (await b.request.get(url+"job/active")).body()
        await b.locator("#cargoXlsxFile").set_input_files([])
        assert await (await b.request.get(url+"job/active")).body()==before_file_picker
        assert await recent.locator('[data-field="sku"]').input_value()=="MANUAL-SKU"
        old = await b.request.get(url+response["view"].lstrip("/").replace("view/","snapshot/"))
        assert await old.body()==raw
        assert not asynchronous_errors, asynchronous_errors
        await browser.close()
    return {"run_id":response["run_id"],"old_job":old_identity,
            "peer_job_revision":newer["job_revision"],"peer_job_hash":newer["job_hash"],
            "snapshot_sha256":hashlib.sha256(raw).hexdigest(),"source_preserved":"SYNTHETIC",
            "source_after_user_edit":"DECLARED","after_peer_commit":"ARCHIVED","reopen_source_unchanged":True,
            "selected_uid_displays_synthetic_source":True,"empty_file_picker_unchanged":True}


def main():
    runs = ROOT / ".cvf/runtime/windows-packaging"
    store = Path(tempfile.mkdtemp(prefix="Hai tab ứng dụng ",dir=runs))
    env = {k:v for k,v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "LOCALAPPDATA", "USERPROFILE"
    }}
    env["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
    with subprocess.Popen([str(PYTHON),"-B","-c",RUNNER,str(store)], cwd=ROOT, env=env,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as process:
        try:
            url = process.stdout.readline().strip()
            assert url.startswith("http://127.0.0.1:"), url
            source = HERE / "datamock-profile-job.json"
            print(json.dumps(asyncio.run(run_ui(url,source)),indent=2),flush=True)
        finally:
            process.terminate()
            process.wait(timeout=5)


if __name__=="__main__":
    main()
