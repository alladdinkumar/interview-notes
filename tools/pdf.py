"""Print the notes to PDF with the installed Chrome or Edge.

Each notes.md gets a notes.pdf beside it. _data/pdf-manifest.json remembers what each PDF was made
from, so only the ones whose Markdown changed are printed again, here or on GitHub.
"""
import asyncio
import json
import shutil
from html import escape
from pathlib import Path

from playwright.async_api import async_playwright

import build

AT_ONCE = 4


def _load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


async def _print(jobs):
    async with async_playwright() as p:
        browser = None
        for channel in ("chrome", "msedge", None):
            try:
                browser = await p.chromium.launch(channel=channel) if channel else await p.chromium.launch()
                break
            except Exception as e:
                last = e
        if not browser:
            raise SystemExit(f"No Chrome or Edge to print with: {last}")
        queue = asyncio.Queue()
        for job in jobs:
            queue.put_nowait(job)

        async def worker():
            page = await browser.new_page()
            while not queue.empty():
                doc, html_file, target = queue.get_nowait()
                await page.goto(html_file.as_uri(), wait_until="load")
                broken = await page.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src)")
                if broken:
                    raise SystemExit(f"{doc.title}: picture did not load: {broken}")
                await page.evaluate("document.fonts.ready.then(() => 1)")
                target.parent.mkdir(parents=True, exist_ok=True)
                foot = f'<div style="font:8px sans-serif;color:#5A6677;width:100%;padding:0 14mm;display:flex;justify-content:space-between"><span>{escape(doc.title)}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
                await page.pdf(path=str(target), format="A4", print_background=True, display_header_footer=True, header_template="<span></span>", footer_template=foot,
                               margin={"top": "14mm", "bottom": "15mm", "left": "14mm", "right": "14mm"}, outline=not doc.beside, tagged=not doc.beside)

        await asyncio.gather(*(worker() for _ in range(min(AT_ONCE, len(jobs)))))
        await browser.close()


def make(root, docs, everything=False):
    root, site = Path(root), Path(root) / "site"
    saved, local = root / "_data/pdf-manifest.json", site / "pdf/.manifest.json"
    old, old_local = _load(saved), _load(local)
    new, new_local, jobs = {}, {}, []
    work = root / "build/print"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    for i, doc in enumerate(docs):
        mark = build.fingerprint(root, doc)
        target = root / doc.beside if doc.beside else site / doc.pdf
        known = old.get(doc.beside) if doc.beside else old_local.get(doc.pdf)
        (new if doc.beside else new_local)[doc.beside or doc.pdf] = mark
        if everything or known != mark or not target.is_file():
            f = work / f"{i}.html"
            f.write_text(doc.html, encoding="utf-8")
            jobs.append((doc, f, target))
    if jobs:
        asyncio.run(_print(jobs))
    for gone in set(old) - set(new):
        (root / gone).unlink(missing_ok=True)
    wanted = {site / d.pdf for d in docs}
    for f in (site / "pdf").rglob("*.pdf"):
        if f not in wanted:
            f.unlink()
    for doc in docs:
        if doc.beside:
            (site / doc.pdf).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / doc.beside, site / doc.pdf)
    saved.write_text(json.dumps(new, indent=0, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_text(json.dumps(new_local), encoding="utf-8")
    print(f"{len(jobs)} PDFs made, {len(docs) - len(jobs)} already up to date")
