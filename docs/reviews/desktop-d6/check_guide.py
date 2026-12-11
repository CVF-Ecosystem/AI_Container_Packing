"""Render the exact offline guide at desktop and narrow widths and on A4."""

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

import fitz
from playwright.sync_api import sync_playwright


def verify(guide, scratch):
    edge = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft/Edge/Application/msedge.exe"
    source = guide.read_bytes()
    with tempfile.TemporaryDirectory(dir=scratch) as profile, sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            profile, executable_path=edge, offline=True, headless=True,
            args=["--disable-background-networking", "--disable-component-update"],
        )
        try:
            page = context.new_page()
            requests = []
            page.on("request", lambda request: requests.append(request.url))
            page.goto(guide.as_uri())
            headings = page.locator("h1,h2").all_text_contents()
            assert len(headings) == 6
            for width in (360, 1280):
                page.set_viewport_size({"width": width, "height": 800})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            blob = page.pdf(prefer_css_page_size=True)
            with fitz.open(stream=blob, filetype="pdf") as document:
                assert len(document) == 1
                paper = document[0].rect
                assert abs(paper.width - 595) < 2 and abs(paper.height - 842) < 2
                text = " ".join(document[0].get_text().split())
                for heading in [*headings, "phương án chằng buộc."]:
                    assert heading in text, heading
            assert requests == [guide.as_uri()], requests
        finally:
            context.close()
    return {"guide_sha256": hashlib.sha256(source).hexdigest(), "a4_pages": 1,
            "headings": headings, "widths_without_horizontal_scroll": [360, 1280],
            "network_requests": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("guide", type=Path)
    parser.add_argument("--result", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    result = verify(args.guide.resolve(), here.parents[2] / ".cvf/runtime")
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.result:
        args.result.write_text(content, encoding="utf-8")
    else:
        print(json.dumps(result))
