"""Turn the Markdown notes into a website and PDFs.

    python tools/build.py                pages, plus the PDFs whose Markdown changed
    python tools/build.py --no-pdf       pages only
    python tools/build.py --all-pdf      pages, and every PDF again

Any folder that is not private becomes a section and any .md in it becomes a page, so a folder
added by hand or from a phone needs no setup. A note may use these lines of its own:

    {{code: file.py}}  {{code: file.py#region}}   source kept in a real file beside the note
    {{diagram: name}}                             name.svg, with name.drawio to edit
    {{solution: id}}  {{language-notes}}          only in _techniques, shared by the coding folders
"""
import argparse
import hashlib
import html as H
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote, unquote

import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_for_filename

HERE = Path(__file__).resolve().parent.parent
PRIVATE = {"data", "docs", "tools", "tests", "web", "site", "build", "node_modules", "__pycache__"}
ROOT_FILES = {"README.md", "PLAN.md", "PROGRESS.md", "CLAUDE.md"}
CODE_EXT = {".c", ".go", ".h", ".cpp", ".hpp", ".py", ".java", ".js", ".ts", ".sh", ".sql", ".yml", ".yaml", ".json", ".jmx", ".txt", ".groovy", ".tf", ".feature", ".robot", ".xml"}
PRIORITY = {1: "Learn first", 2: "Learn next", 3: "If time allows"}


class NoteError(Exception):
    """A note asks for something that is not there. The message says which note and what."""


@dataclass
class Note:
    path: Path                      # the .md file
    folder: tuple                   # folder names from the root
    slug: str                       # address, without leading or trailing slash
    title: str
    meta: dict
    body: str                       # Markdown without front matter, language notes already joined
    code_dir: Path = None
    language: str = None
    html: str = ""
    print_html: str = ""
    toc: list = field(default_factory=list)
    files: list = field(default_factory=list)       # pictures beside the note
    summary: str = ""
    strict: bool = True             # stop the build on a mistake, or show it on the page


@dataclass
class PdfDoc:
    pdf: str                        # path inside site/
    title: str
    html: str
    beside: str = None              # path in the repository, next to the .md it is made from


def slugify(name):
    s = name.strip().lower().replace("+", "p").replace("#", "sharp")
    s = "".join(c if c.isalnum() or c in "-_" or ord(c) > 127 else "-" for c in s)
    return re.sub(r"-{2,}", "-", s).strip("-") or "note"


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    return meta, text[m.end():]


def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")


# ---------------------------------------------------------------- Markdown

class _SafeLinks(Treeprocessor):
    def run(self, root):
        for el in root.iter():
            for attr in ("href", "src"):
                if el.get(attr) and not safe_link(el.get(attr)):
                    el.set(attr, "#")
            if el.tag == "a" and re.match(r"https?:", el.get("href", "")):
                el.set("rel", "noopener noreferrer")


class _TextOnlyHtml(Extension):
    """Raw HTML in a note is shown as text. Notes can come from any device, so none of it may run."""

    def extendMarkdown(self, md):
        md.preprocessors.deregister("html_block")
        md.inlinePatterns.deregister("html")
        md.treeprocessors.register(_SafeLinks(md), "safe_links", 0)


def render(md_text):
    md = markdown.Markdown(extensions=["tables", "fenced_code", "codehilite", "sane_lists", "toc", _TextOnlyHtml()],
                           extension_configs={"codehilite": {"guess_lang": False, "css_class": "code"},
                                              "toc": {"slugify": lambda v, sep: slugify(v)}})
    return md.convert(md_text), md.toc_tokens


REGION = re.compile(r"^\s*(?://|#|--|/\*|')\s*@@\s*([\w.-]+).*$")


def regions(text):
    """Split a source file on its '@@ name' comment lines."""
    out, name = {}, None
    for line in text.split("\n"):
        m = REGION.match(line)
        if m:
            name = None if m.group(1) == "end" else m.group(1)
            if name:
                out[name] = []
        elif name:
            out[name].append(line)
    return {k: "\n".join(v).strip("\n") for k, v in out.items()}


def code_status(text, suffix):
    if re.search(r"check:\s*(node|bash)", text[:400]):
        return "Run and tested"
    if suffix == ".sh" and re.search(r"check:\s*linux", text[:400]):
        return "Run and tested on Linux"
    if suffix == ".sql" and "checked: sqlite" in text[:400]:     # by SQL-Databases/run_sql.py
        return "Run and tested on SQLite"
    if suffix not in (".c", ".cpp", ".py", ".go"):                  # only these are run by tools/check_code.py
        return "Syntax checked" if suffix in (".js", ".ts", ".sh") else ""
    head = "\n".join(text.split("\n")[:12])
    m = re.search(r"check:\s*(syntax|none|linux)", head)
    return {"syntax": "Syntax checked", "none": "", "linux": "Run and tested on Linux"}.get(m.group(1)) if m else "Run and tested"


def code_block(source, filename, status):
    try:
        lexer = get_lexer_for_filename(filename, stripnl=False)
    except Exception:
        lexer = TextLexer()
    if filename.endswith(".go"):                            # Go uses tabs, a browser shows them eight wide
        source = source.expandtabs(4)
    body = highlight(source.rstrip() + "\n", lexer, HtmlFormatter(cssclass="code"))
    label = f'<figcaption><span>{H.escape(filename)}</span>{f"<em>{status}</em>" if status else ""}</figcaption>'
    return f'<figure class="source{" long" if body.count(chr(10)) > 38 else ""}">{label}{body}</figure>'


DIRECTIVE = re.compile(r"^\{\{(code|diagram|solution|language-notes)(?::\s*(.+?))?\s*\}\}\s*$")


def safe_link(url):
    """False if the link has a scheme other than http, https or mailto, however many times it was encoded."""
    while True:
        # Browsers drop spaces and control characters before reading the scheme, so do the same.
        url = re.sub(r"[\x00-\x20\x7f-\x9f]+", "", url)
        scheme = re.match(r"([^/?#]*?):", url)
        if scheme and scheme.group(1).lower() not in ("http", "https", "mailto"):
            return False
        decoded = H.unescape(url)
        if decoded == url:
            return True
        url = decoded


def beside(note, name):
    """A file in the note's own folder, or None. A note may not reach files anywhere else."""
    path = (note.code_dir / name).resolve()
    return path if path.is_relative_to(note.code_dir.resolve()) and path.is_file() else None


def expand(note, text):
    """Replace directives with placeholders, returning the text and the HTML for each placeholder."""
    blocks, out, fence = [], [], None

    def put(html):
        blocks.append(html)
        out.extend(["", f"XBLOCKX{len(blocks) - 1}X", ""])

    def problem(message):
        if note.strict:
            raise NoteError(message)
        put(f'<p class="missing">{H.escape(message)}</p>')

    for line in text.split("\n"):
        f = re.match(r"^\s*(`{3,}|~{3,})", line)
        if f:
            fence = None if fence and line.strip().startswith(fence) else fence or f.group(1)
        m = None if fence else DIRECTIVE.match(line)
        if not m:
            out.append(line)
            continue
        kind, arg = m.group(1), (m.group(2) or "").strip()
        where = "/".join(note.folder) + "/" + note.path.name
        if kind == "code":
            filename, _, region = arg.partition("#")
            path = beside(note, filename)
            if not path or path.suffix not in CODE_EXT:
                problem(f"{where}: no source file {filename}")
                continue
            source = read(path)
            if region:
                found = regions(source)
                if region not in found:
                    problem(f"{where}: {filename} has no part named {region}")
                    continue
                put(code_block(found[region], path.name, code_status(source, path.suffix)))
            else:
                put(code_block("\n".join(l for l in source.split("\n") if not REGION.match(l) and "check:" not in l), path.name, code_status(source, path.suffix)))
        elif kind == "diagram":
            svg, drawio = beside(note, f"{arg}.svg"), beside(note, f"{arg}.drawio")
            if not svg:
                problem(f"{where}: no picture {arg}.svg")
                continue
            put(f'<figure class="diagram"><img src="@@ASSET@@{quote(svg.name)}" alt="{H.escape(arg.replace("-", " "))} diagram">'
                + (f'<figcaption><a href="@@ASSET@@{quote(drawio.name)}" download>Edit in draw.io</a></figcaption>' if drawio else "") + "</figure>")
        elif kind == "solution":
            found = None
            for src in sorted(note.code_dir.glob("*")):
                if src.suffix in (".c", ".cpp", ".py"):
                    source = read(src)
                    if arg in regions(source):
                        found = code_block(regions(source)[arg], src.name, code_status(source, src.suffix))
                        break
            put(found or f'<p class="missing">Not solved in {H.escape(note.language or "this language")} here. The other coding folders have it.</p>')
    return "\n".join(out), blocks


def fill(html, blocks):
    return re.sub(r"<p>XBLOCKX(\d+)X</p>", lambda m: blocks[int(m.group(1))], html)


def chips(md_text):
    words = [re.sub(r"^[-*]\s+", "", w.strip()) for w in re.split(r"·|\n", md_text) if w.strip(" -*")]
    words = [re.sub(r"^\*\*([^*]+)\*\*$", r"\1", w) for w in words]     # all bold is the same as not bold
    return '<ul class="chips">' + "".join(f"<li>{re.sub(r'^<p>|</p>$', '', render(w)[0])}</li>" for w in words) + "</ul>"


PICTURES = (".png", ".jpg", ".jpeg", ".gif", ".webp")


def pictures(note, html):
    """Show a picture that lies beside the note. Name any other in words, so that one bad link cannot stop the site."""
    def show(m):
        src, alt = (H.unescape((re.search(rf' {a}="([^"]*)"', m.group(0)) or ["", ""])[1]) for a in ("src", "alt"))
        path = beside(note, unquote(src))
        if path and path.suffix.lower() in PICTURES:
            note.files.append(path)
            return f'<span class="diagram"><img src="@@ASSET@@{quote(path.relative_to(note.code_dir.resolve()).as_posix())}" alt="{H.escape(alt)}"></span>'
        if note.strict:
            raise NoteError(f"{'/'.join(note.folder)}/{note.path.name}: no picture {src} beside the note")
        return f'<span class="missing">Picture not shown: {H.escape(src)}</span>'
    return re.sub(r"<img\b(?![^>]*@@ASSET@@)[^>]*>", show, html)


def render_note(note):
    """Screen HTML hides answers until tapped. Print HTML shows them all."""
    text, blocks = expand(note, note.body)
    parts = split_h2(text)
    screen, paper = [], []
    for head, body in parts:
        low = head.lower()
        if low == "keywords to say":
            piece = f'<section class="keywords"><h2 id="keywords-to-say">{H.escape(head)}</h2>{chips(body)}</section>'
            screen.append(piece), paper.append(piece)
        elif low == "30-second answer":
            piece = f'<section class="quick"><h2 id="30-second-answer">{H.escape(head)}</h2>{render(body)[0]}</section>'
            screen.append(piece), paper.append(piece)
        elif low.startswith("interview questions"):
            hid = slugify(head)
            intro, qs = split_questions(body)
            opening = f'<section class="questions"><h2 id="{hid}">{H.escape(head)}</h2>' + render(intro)[0]
            s, p = [opening], [opening]
            for i, (q, a) in enumerate(qs, 1):
                qh, ah = re.sub(r"^<p>|</p>$", "", render(q)[0]), render(a)[0]
                s.append(f'<details class="qa" id="q{i}"><summary>{qh}</summary><div class="answer">{ah}</div></details>')
                p.append(f'<div class="qa"><h3 class="q">{i}. {qh}</h3><div class="answer">{ah}</div></div>')
            screen.append("".join(s) + "</section>"), paper.append("".join(p) + "</section>")
        else:
            src = (f"## {head}\n" if head else "") + body
            out, tokens = render(src)
            cls = "traps" if low == "traps" else "lead" if low == "lead angle" else ""
            piece = f'<section class="{cls}">{out}</section>' if cls else out
            screen.append(piece), paper.append(piece)
        if head:
            note.toc.append((slugify(head), head))
    note.html = fill(pictures(note, "\n".join(screen)), blocks)
    note.print_html = fill(pictures(note, "\n".join(paper)), blocks)


def _split(text, marker):
    """Split on a heading marker, ignoring lines inside code fences."""
    parts, head, buf, fence = [], "", [], None
    for line in text.split("\n"):
        f = re.match(r"^\s*(`{3,}|~{3,})", line)
        if f:
            fence = None if fence and line.strip().startswith(fence) else fence or f.group(1)
        if not fence and line.startswith(marker + " "):
            parts.append((head, "\n".join(buf)))
            head, buf = line[len(marker) + 1:].strip(), []
        else:
            buf.append(line)
    parts.append((head, "\n".join(buf)))
    return parts


def split_h2(text):
    parts = _split(text, "##")
    return [p for p in parts if p[0] or p[1].strip()]


def split_questions(text):
    parts = _split(text, "###")
    return parts[0][1], parts[1:]


# ---------------------------------------------------------------- Finding notes

def find_notes(root):
    sections = {s["folder"]: s for s in json.loads(read(root / "_data/sections.json"))}
    notes, used = [], set()
    for path in sorted(root.rglob("*.md"), key=lambda p: [x.lower() for x in p.relative_to(root).parts]):
        rel = path.relative_to(root)
        folder = rel.parts[:-1]
        if not folder or folder[0].lower() in PRIVATE or any(p.startswith((".", "_")) for p in rel.parts) or path.name.endswith(".local.md"):
            continue
        meta, body = front_matter(read(path))
        info = sections.get(folder[0], {})
        language = info.get("language")
        main = path.stem.lower() in ("notes", "readme")
        if info.get("kind") == "coding" and main and len(folder) == 2:
            shared = root / "_techniques" / (re.sub(r"^\d+-", "", folder[1]) + ".md")
            if shared.is_file():
                smeta, sbody = front_matter(read(shared))
                meta = {**smeta, **meta}
                body = re.sub(r"(?m)^\{\{language-notes\}\}\s*$", lambda _: body.strip(), sbody)
        h1 = re.match(r"\s*#\s+(.+)\n?", body)
        if h1:
            body = body[h1.end():]
        nice = re.sub(r"^\d+-", "", folder[-1] if main else path.stem).replace("-", " ").strip()
        title = meta.get("title") or (h1 and h1.group(1).strip()) or nice[:1].upper() + nice[1:]
        slug = "/".join(slugify(p) for p in (folder if main else (*folder, path.stem)))
        base, n = slug, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        notes.append(Note(path, folder, slug, title, meta, body, path.parent, language))
    return notes, sections


# ---------------------------------------------------------------- Pages

def up(slug):
    return "../" * (slug.count("/") + 1) if slug else ""


def shell(title, slug, nav, main, *, extra=""):
    r = up(slug)
    main = re.sub(r' style="text-align: (left|right|center);"', r' align="\1"', main)    # inline styles are blocked
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(title)}</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; connect-src https://api.github.com; manifest-src 'self'; form-action 'none'; base-uri 'none'">
<meta name="theme-color" content="#1F3A5F"><link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/site.css"><link rel="stylesheet" href="{r}assets/code.css"></head>
<body data-root="{r}">
<header class="band"><a class="home" href="{r}index.html">Interview Notes</a>
<div class="search"><input id="search" type="search" placeholder="Search notes and questions" aria-label="Search notes and questions" autocomplete="off"><ul id="results" hidden></ul></div>
<a class="add" href="{r}add/index.html">Add a note</a></header>
<div class="layout">{nav}<main>{main}</main></div>
{extra}<script src="{r}assets/config.js"></script><script src="{r}search-index.js"></script><script src="{r}assets/site.js"></script></body></html>
"""


def side_nav(notes, sections, current, order):
    r, here = up(current.slug if current else ""), current.folder[0] if current else None
    items = []
    for name in order:
        own = [n for n in notes if n.folder[0] == name]
        label = sections.get(name, {}).get("title", name)
        if name != here:
            items.append(f'<li><a href="{r}{quote(slugify(name))}/index.html">{H.escape(label)}</a></li>')
            continue
        links = "".join(f'<li class="d{min(len(n.folder), 4)}"><a href="{r}{quote(n.slug)}/index.html"{" aria-current=page" if n is current else ""}>{H.escape(n.title)}</a></li>' for n in own)
        items.append(f'<li class="open"><a href="{r}{quote(slugify(name))}/index.html">{H.escape(label)}</a><ol>{links}</ol></li>')
    return f'<nav class="side" aria-label="Folders"><details open><summary>Folders</summary><ul>{"".join(items)}</ul></details></nav>'


def asked_for(note, jd):
    """The topics from the job descriptions that this note serves, the main one first."""
    return [n for n in (x.strip() for x in note.meta.get("jd", "").split(",")) if n in jd]


def demand(note, jd):
    names = asked_for(note, jd)
    return jd[names[0]]["percent"] if names else None


def study_first(topic, notes, jd):
    """Notes from the topic's own folder first, then those that name it early. No title twice."""
    hits = [n for n in notes if topic["topic"] in asked_for(n, jd)]
    hits.sort(key=lambda n: (n.folder[0] != topic.get("section"), asked_for(n, jd).index(topic["topic"]), priority(n) or 9))
    seen = set()
    return [n for n in hits if not (n.title in seen or seen.add(n.title))]


def priority(note):
    try:
        return int(note.meta.get("priority", 0))
    except ValueError:
        return 0


def badge(note):
    p = priority(note)
    return f'<span class="p p{p}">{PRIORITY[p]}</span>' if p in PRIORITY else ""


def note_page(note, notes, sections, order, jd):
    r = up(note.slug)
    pct = demand(note, jd)
    pdf = f"{r}{quote(pdf_path(note))}"
    source = "/".join(note.folder) + "/" + note.path.name
    meta = badge(note) + (f'<span class="ask">Asked for in {pct}% of target roles</span>' if pct else "")
    toc = "".join(f'<li><a href="#{H.escape(i)}">{H.escape(t)}</a></li>' for i, t in note.toc)
    siblings = [n for n in notes if n.folder[0] == note.folder[0]]
    i = siblings.index(note)
    prev, nxt = siblings[i - 1] if i else None, siblings[i + 1] if i + 1 < len(siblings) else None
    pager = "".join(f'<a class="{c}" href="{r}{quote(n.slug)}/index.html"><small>{l}</small>{H.escape(n.title)}</a>' for n, c, l in ((prev, "prev", "Previous"), (nxt, "next", "Next")) if n)
    section_title = sections.get(note.folder[0], {}).get("title", note.folder[0])
    main = f"""<article data-id="{H.escape(note.slug)}"><p class="where"><a href="{r}{quote(slugify(note.folder[0]))}/index.html">{H.escape(section_title)}</a></p>
<h1>{H.escape(note.title)}</h1><p class="meta">{meta}</p>
<div class="tools"><a class="button" href="{pdf}">Open PDF</a><button type="button" id="toggle" hidden>Show all answers</button>
<a class="button quiet" href="{r}add/index.html?edit={quote(source)}">Edit</a>
<label class="know">How well do I know this? <select id="know"><option value="">Not started</option><option value="1">Learning</option><option value="2">Nearly there</option><option value="3">Interview ready</option></select></label></div>
{f'<ul class="toc">{toc}</ul>' if len(note.toc) > 2 else ""}
{note.html.replace("@@ASSET@@", "")}</article><div class="pager">{pager}</div>"""
    return shell(f"{note.title} | {section_title}", note.slug, side_nav(notes, sections, note, order), main)


def section_page(name, notes, sections, order, jd):
    info = sections.get(name, {})
    own = [n for n in notes if n.folder[0] == name]
    slug = slugify(name)
    rows = []
    for n in own:
        pct = demand(n, jd)
        rows.append(f'<li data-id="{H.escape(n.slug)}"><a href="../{quote(n.slug)}/index.html"><b>{H.escape(n.title)}</b><span>{H.escape(n.summary)}</span></a>'
                    f'<div>{badge(n)}{f"<span class=ask>{pct}% of roles</span>" if pct else ""}</div></li>')
    fake = Note(None, (name,), slug, name, {}, "")
    main = (f'<h1>{H.escape(info.get("title", name))}</h1><p class="lede">{H.escape(info.get("blurb", ""))}</p>'
            f'<div class="tools"><a class="button" href="../pdf/{quote(slug)}.pdf">Open all of this as one PDF</a>'
            f'<a class="button quiet" href="../add/index.html?folder={quote(name)}">Add a note here</a></div><ul class="topics">{"".join(rows)}</ul>')
    return shell(info.get("title", name), slug, side_nav(notes, sections, fake, order), main)


def home_page(notes, sections, order, jd, roles):
    groups = {}
    for name in order:
        groups.setdefault(sections.get(name, {}).get("group", "My folders"), []).append(name)
    cards = []
    for group, names in groups.items():
        cells = []
        for name in names:
            info = sections.get(name, {})
            own = [n for n in notes if n.folder[0] == name]
            cells.append(f'<li><a href="{quote(slugify(name))}/index.html"><b>{H.escape(info.get("title", name))}</b><span>{H.escape(info.get("blurb", ""))}</span>'
                         f'<small data-section="{H.escape(slugify(name))}" data-total="{len(own)}">{len(own)} {"topic" if len(own) == 1 else "topics"}</small></a></li>')
        cards.append(f"<h2>{H.escape(group)}</h2><ul class=cards>{''.join(cells)}</ul>")
    board = []
    for t in jd.values():
        hits = study_first(t, notes, jd)
        if not hits or t["percent"] < 10:
            continue
        links = " ".join(f'<a href="{quote(n.slug)}/index.html">{H.escape(n.title)}</a>' for n in hits[:4])
        own = [n for n in hits if n.folder[0] == t.get("section")]
        if len(own) > 4:
            links += f' <a href="{quote(slugify(t["section"]))}/index.html"><b>All of {H.escape(sections.get(t["section"], {}).get("title", t["section"]))}</b></a>'
        board.append(f'<tr><th scope="row">{H.escape(t["topic"])}</th><td class="bar"><meter min="0" max="100" value="{t["percent"]}"></meter> {t["percent"]}%</td><td>{links}</td></tr>')
    table = (f'<h2 id="demand">What the roles ask for</h2><p>Counted across {roles} saved QA, SDET and test lead job descriptions. Start at the top.</p>'
             f'<div class="scroll"><table class="demand"><thead><tr><th>Topic</th><th>Roles</th><th>Study</th></tr></thead><tbody>{"".join(board)}</tbody></table></div>') if board else ""
    main = ('<h1>Interview notes for a QA lead in performance testing</h1><p class="lede">Read the 30-second answer aloud, open the questions one at a time, then read the detail you missed. Short of time? <a href="#demand">Start with what the roles ask for</a>.</p>'
            + "".join(cards) + table)
    return shell("Interview Notes", "", "", main)


def add_page():
    main = """<h1>Add or edit a note</h1><p class="lede">Works from any device. The note is saved to GitHub, and its page and PDF follow a few minutes later.</p>
<noscript><p>This page needs JavaScript. You can also add files on GitHub.</p></noscript>
<form id="note-form">
<label>Folder <input id="folder" list="folders" placeholder="Networking/11-my-topic" autocomplete="off" required></label><datalist id="folders"></datalist>
<p class="hint">Pick a folder, or type a new one. Use / to put one folder inside another.</p>
<label>Note name <input id="name" placeholder="questions I was asked" autocomplete="off" required></label>
<div id="existing" hidden></div>
<label>Note <textarea id="text" rows="16" placeholder="Write in Markdown: ## heading, - bullet, **bold**"></textarea></label>
<div class="tools"><button type="submit" id="save">Save note</button><button type="button" id="preview-button" class="quiet">Preview</button><a id="on-github" class="button quiet" href="https://github.com" target="_blank" rel="noopener">Use GitHub's editor instead</a></div>
<p id="status" role="status"></p></form>
<section id="preview" hidden></section>
<details id="setup"><summary>Set up this device</summary>
<ol><li>On GitHub open <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">New fine-grained token</a>.</li>
<li>Under Repository access choose <b>Only select repositories</b> and pick <b id="repo-name">this repository</b>.</li>
<li>Set an expiry of 90 days or less. A lost token then stops working by itself.</li>
<li>Under Permissions, Repository permissions, set <b>Contents</b> to <b>Read and write</b>.</li>
<li>Create it, copy it and paste it here. It is kept in this browser and sent only to GitHub.</li></ol>
<label>Token <input id="token" type="password" autocomplete="off"></label>
<label class="check"><input id="remember" type="checkbox" checked> Remember on this device (untick to forget it when this tab closes)</label>
<div class="tools"><button type="button" id="save-token">Save on this device</button><button type="button" id="forget-token" class="quiet">Remove from this device</button></div>
<p class="hint">On a shared computer untick Remember, or use GitHub's editor.</p></details>"""
    return shell("Add a note", "add", "", main, extra='<script src="../assets/notes-api.js"></script><script src="../assets/add.js" defer></script>')


# ---------------------------------------------------------------- PDF documents

def pdf_path(note):
    return f"pdf/{note.slug}.pdf"


def print_doc(title, subtitle, articles, css):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{H.escape(title)}</title><style>{css}</style></head>'
            f'<body class="print"><header class="cover"><p>{H.escape(subtitle)}</p><h1>{H.escape(title)}</h1></header>{articles}</body></html>')


def print_css(root):
    web = root / "web" if (root / "web").is_dir() else HERE / "web"
    css = read(web / "print.css") if (web / "print.css").is_file() else ""
    return css + HtmlFormatter(style="friendly", cssclass="code").get_style_defs(".code")


def asset_uri(note, html):
    return html.replace("@@ASSET@@", note.code_dir.resolve().as_uri() + "/")


# ---------------------------------------------------------------- Build

def planned(note, sections):
    """One of the site's own topics, as opposed to a note the reader added."""
    return note.folder[0] in sections and len(note.folder) == 2 and bool(re.match(r"\d\d-", note.folder[1])) and note.path.name == "notes.md"


def build_site(root, out=None, strict=True):
    root = Path(root)
    out = Path(out) if out else root / "site"
    keep = out / "pdf"
    if out.exists():
        for p in out.iterdir():
            if p != keep:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(exist_ok=True)
    notes, sections = find_notes(root)
    data = json.loads(read(root / "_data/jd-priority.json"))
    jd = {t["topic"]: t for t in data["topics"]}
    for n in notes:
        n.strict = strict and planned(n, sections)
        render_note(n)
        quick = dict(split_h2(n.body)).get("30-second answer") or n.body
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", render(re.sub(r"(?m)^\{\{.*\}\}$", "", quick))[0]))
        plain = re.sub(r"\s+([.,;:?!)])", r"\1", plain)
        n.summary = re.split(r"(?<=[.?!])\s", H.unescape(plain).strip())[0][:200]
    present = {n.folder[0] for n in notes}
    order = [s for s in sections if s in present] + sorted(present - set(sections), key=str.lower)

    def write(rel, text):
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")

    for n in notes:
        write(f"{n.slug}/index.html", note_page(n, notes, sections, order, jd))
        for name in re.findall(r"\{\{diagram:\s*(.+?)\s*\}\}", n.body):
            for ext in (".svg", ".drawio"):
                src = beside(n, name + ext)
                if src:
                    shutil.copy2(src, out / n.slug / src.name)
        for src in n.files:
            copy = out / n.slug / src.relative_to(n.code_dir.resolve())
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, copy)
    for name in order:
        write(f"{slugify(name)}/index.html", section_page(name, notes, sections, order, jd))
    write("index.html", home_page(notes, sections, order, jd, data["roles"]))
    write("add/index.html", add_page())
    write(".nojekyll", "")
    index = [{"t": n.title, "s": sections.get(n.folder[0], {}).get("title", n.folder[0]), "u": quote(n.slug) + "/index.html",
              "q": [q for head, body in split_h2(n.body) if head.lower().startswith("interview questions") for q, _ in split_questions(body)[1]],
              "k": dict(split_h2(n.body)).get("Keywords to say", "").strip().replace("\n", " ")} for n in notes]
    write("search-index.js", "window.NOTES_INDEX=" + json.dumps(index, ensure_ascii=False).replace("<", "\\u003c") + ";\n")
    web = root / "web" if (root / "web").is_dir() else HERE / "web"
    if web.is_dir():
        shutil.copytree(web, out / "assets", dirs_exist_ok=True)
    light = HtmlFormatter(style="friendly", cssclass="code").get_style_defs(".code")
    dark = HtmlFormatter(style="github-dark", cssclass="code").get_style_defs(".code")
    write("assets/code.css", light + "\n@media (prefers-color-scheme: dark){\n" + dark + "\n}\n")

    css, docs = print_css(root), []
    for n in notes:
        sec = sections.get(n.folder[0], {}).get("title", n.folder[0])
        docs.append(PdfDoc(pdf_path(n), n.title, print_doc(n.title, sec, f"<article>{asset_uri(n, n.print_html)}</article>", css),
                           n.path.relative_to(root).with_suffix(".pdf").as_posix()))
    for name in order:
        own = [n for n in notes if n.folder[0] == name]
        info = sections.get(name, {})
        listing = "<ol class=contents>" + "".join(f"<li>{H.escape(n.title)}</li>" for n in own) + "</ol>"
        body = listing + "".join(f'<article class="chapter"><h1>{H.escape(n.title)}</h1>{asset_uri(n, n.print_html)}</article>' for n in own)
        docs.append(PdfDoc(f"pdf/{slugify(name)}.pdf", info.get("title", name), print_doc(info.get("title", name), "Interview notes", body, css)))
    return docs


def fingerprint(root, doc):
    """Same on every machine: the page content, without this machine's folder paths."""
    text = doc.html.replace(Path(root).resolve().as_uri(), "")
    for src in re.findall(r'<img src="(/[^"]+)"', text):
        file = Path(root) / unquote(src).lstrip("/")
        text += hashlib.sha256(read(file).encode() if file.suffix == ".svg" else file.read_bytes()).hexdigest()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--all-pdf", action="store_true")
    ap.add_argument("--lenient", action="store_true", help="show mistakes on the page and carry on")
    args = ap.parse_args()
    try:
        docs = build_site(HERE, strict=not args.lenient)
    except NoteError as e:
        sys.exit(f"Build stopped: {e}")
    print(f"{sum(1 for d in docs if d.beside)} notes built")
    if not args.no_pdf:
        import pdf
        pdf.make(HERE, docs, everything=args.all_pdf)


if __name__ == "__main__":
    main()
