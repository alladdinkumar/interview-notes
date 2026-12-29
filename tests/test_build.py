import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build  # noqa: E402
import lint  # noqa: E402

GOOD = """---
title: Waits
priority: 1
---
## Keywords to say
implicit wait · explicit wait

## 30-second answer
Wait for a condition, never for a time.

## Learn
Text.

## Interview questions
### Why not sleep?
It is slow and still flaky.

## Traps
- Mixing both.

## Lead angle
Ban it in review.
"""


def make(root, files):
    for name, text in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    data = root / "_data"
    data.mkdir(exist_ok=True)
    if not (data / "sections.json").exists():
        (data / "sections.json").write_text(json.dumps(
            [{"folder": "Selenium", "title": "Selenium", "group": "A", "blurb": "b"},
             {"folder": "C++-Coding", "title": "C++ Coding", "group": "A", "blurb": "b", "kind": "coding", "language": "C++"}]),
            encoding="utf-8")
    if not (data / "jd-priority.json").exists():
        (data / "jd-priority.json").write_text('{"roles": 2, "topics": []}', encoding="utf-8")
    return root


def page(root, rel):
    return (root / "site" / rel).read_text(encoding="utf-8")


@pytest.mark.parametrize("name,slug", [
    ("C++-Coding", "cpp-coding"), ("LLD-C++", "lld-cpp"), ("C#", "csharp"),
    ("My notes & ideas", "my-notes-ideas"), ("नोट", "नोट"), ("???", "note"),
])
def test_folder_names_become_safe_addresses(name, slug):
    assert build.slugify(name) == slug


def test_topic_page_has_title_keywords_and_hidden_answers(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD})
    build.build_site(tmp_path)
    html = page(tmp_path, "selenium/01-waits/index.html")
    assert "<h1>Waits</h1>" in html
    assert '<li>implicit wait</li>' in html
    assert "<details class=\"qa\"" in html and "Why not sleep?" in html


def test_aligned_table_columns_work_under_the_strict_page_policy(tmp_path):
    table = "| Run | ms |\n|---|--:|\n| a | 12 |\n"
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace("Text.", table)})
    build.build_site(tmp_path)
    html = page(tmp_path, "selenium/01-waits/index.html")
    assert "style=" not in html                       # the policy blocks inline styles
    assert '<td align="right">12</td>' in html


ASKED = json.dumps({"roles": 10, "topics": [
    {"topic": "CI/CD", "section": "CI-CD-Cloud", "roles": 8, "percent": 80},
    {"topic": "SQL / databases", "section": "SQL-Databases", "roles": 3, "percent": 34}]})


def tagged(title, jd):
    return GOOD.replace("title: Waits", f"title: {title}\njd: {jd}")


def test_priority_board_names_the_main_notes_first_and_no_title_twice(tmp_path):
    make(tmp_path, {"_data/jd-priority.json": ASKED,
                    "API-Testing/01-a/notes.md": tagged("Databases in API tests", "SQL / databases"),
                    "Python-Coding/01-t/notes.md": tagged("Coding tasks", "SQL / databases"),
                    "Selenium/01-t/notes.md": tagged("Coding tasks", "SQL / databases"),
                    "SQL-Databases/01-x/notes.md": tagged("Pipelines", "CI/CD, SQL / databases"),
                    "SQL-Databases/02-j/notes.md": tagged("Joins", "SQL / databases, CI/CD")})
    build.build_site(tmp_path)
    row = page(tmp_path, "index.html").split('scope="row">SQL / databases<')[1].split("</tr>")[0]
    assert row.index(">Joins<") < row.index(">Pipelines<") < row.index(">Databases in API tests<")
    assert row.count(">Coding tasks<") == 1


def test_a_note_shows_the_demand_for_its_main_topic(tmp_path):
    make(tmp_path, {"_data/jd-priority.json": ASKED, "SQL-Databases/02-j/notes.md": tagged("Joins", "SQL / databases, CI/CD")})
    build.build_site(tmp_path)
    assert "Asked for in 34% of target roles" in page(tmp_path, "sql-databases/02-j/index.html")


def test_summary_has_no_gap_before_punctuation(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace("Wait for a condition, never", "Wait for a **condition**, never")})
    build.build_site(tmp_path)
    assert "Wait for a condition, never" in page(tmp_path, "selenium/index.html")


def test_print_version_shows_every_answer(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD})
    docs = build.build_site(tmp_path)
    doc = next(d for d in docs if d.pdf == "pdf/selenium/01-waits.pdf")
    assert "<details" not in doc.html
    assert "It is slow and still flaky." in doc.html


def test_a_folder_added_by_hand_is_published_without_any_setup(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD,
                    "Selenium/01-waits/my mistakes.md": "I forgot **expected conditions**.",
                    "Brand New/deep/idea.md": "# My idea\ntext"})
    build.build_site(tmp_path)
    assert "expected conditions" in page(tmp_path, "selenium/01-waits/my-mistakes/index.html")
    assert "<h1>My idea</h1>" in page(tmp_path, "brand-new/deep/idea/index.html")
    assert "Brand New" in page(tmp_path, "index.html")


def test_html_and_script_in_a_note_is_shown_as_text(tmp_path):
    make(tmp_path, {"Selenium/x.md": "hi <script>alert(1)</script> <img src=x onerror=alert(1)>\n\n<div onclick=a()>z</div>\n\n[go](javascript:alert(1))"})
    build.build_site(tmp_path)
    html = page(tmp_path, "selenium/x/index.html")
    body = html.split("<article", 1)[1].split("</article>", 1)[0]
    assert "<script" not in body and "<img" not in body and "<div onclick" not in body
    assert "javascript:" not in body
    assert "&lt;script&gt;" in body


def test_code_is_pulled_from_the_real_file(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace("Text.", "{{code: a.py#one}}"),
                    "Selenium/01-waits/a.py": "import os\n# @@ one\ndef one():\n    return 1\n# @@ two\ndef two(): pass\n"})
    build.build_site(tmp_path)
    html = page(tmp_path, "selenium/01-waits/index.html")
    assert "one" in html and "import os" not in html and "two" not in html


def test_missing_code_region_stops_the_build(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace("Text.", "{{code: a.py#nope}}"),
                    "Selenium/01-waits/a.py": "x = 1\n"})
    with pytest.raises(build.NoteError, match="nope"):
        build.build_site(tmp_path)


def test_directives_inside_a_code_fence_are_left_alone(tmp_path):
    make(tmp_path, {"Selenium/x.md": "```yaml\nrun: {{code: a.py}}\n```"})
    build.build_site(tmp_path)
    assert "a.py" in page(tmp_path, "selenium/x/index.html")


def test_coding_folder_joins_technique_language_notes_and_solutions(tmp_path):
    shared = GOOD.replace("title: Waits", "title: Stack").replace(
        "Text.", "Idea.\n\n{{language-notes}}\n\n### Valid parentheses (LC 20)\nPush, then match.\n\n{{solution: valid-parentheses}}\n\n### Other\n{{solution: missing-one}}")
    make(tmp_path, {"_techniques/stack.md": shared,
                    "C++-Coding/05-stack/notes.md": "### In C++\nUse `std::stack`.",
                    "C++-Coding/05-stack/solutions.cpp": "// @@ valid-parentheses\nbool ok(){return true;}\n// @@ end\nint main(){}\n"})
    build.build_site(tmp_path)
    html = page(tmp_path, "cpp-coding/05-stack/index.html")
    assert "std::stack" in html and "Push, then match." in html and "ok" in html
    assert "main" not in html.split("<article", 1)[1].split("</article>", 1)[0]
    assert "Not solved in C++" in html


def test_same_address_from_two_names_does_not_overwrite(tmp_path):
    make(tmp_path, {"Selenium/a b.md": "first", "Selenium/a-b.md": "second"})
    build.build_site(tmp_path)
    pages = [p.read_text(encoding="utf-8") for p in (tmp_path / "site/selenium").glob("a-b*/index.html")]
    assert len(pages) == 2


def test_tilde_and_private_folders_are_not_published(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD, "Data/secret.md": "secret", "docs/x.md": "x",
                    ".hidden/y.md": "y", "PLAN.md": "plan"})
    build.build_site(tmp_path)
    assert not list((tmp_path / "site").rglob("*secret*"))
    assert "secret" not in page(tmp_path, "search-index.js")


def test_lint_accepts_a_complete_topic(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD})
    assert lint.check(tmp_path) == []


@pytest.mark.parametrize("old,new,expect", [
    ("## Traps\n- Mixing both.\n", "", "Traps"),
    ("It is slow and still flaky.\n", "", "no answer"),
    ("Text.", "[x](../99-none/notes.md)", "99-none"),
    ("priority: 1", "priority: 9", "priority"),
    ("Text.", "TODO write this", "TODO"),
])
def test_lint_reports_incomplete_topics(tmp_path, old, new, expect):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace(old, new)})
    assert any(expect in p for p in lint.check(tmp_path))


def test_lint_ignores_notes_the_reader_adds(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD, "Selenium/01-waits/mine.md": "short", "Mine/notes.md": "hello"})
    assert lint.check(tmp_path) == []


def test_a_mistake_in_a_note_added_by_hand_never_stops_the_site(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD, "Mine/a.md": "{{code: gone.py}}\n\n{{diagram: gone}}\n\nstill here [x](nowhere.md)"})
    build.build_site(tmp_path)
    html = page(tmp_path, "mine/a/index.html")
    assert "still here" in html and "no source file gone.py" in html
    assert lint.check(tmp_path) == []


def test_lenient_build_shows_the_mistake_on_the_page(tmp_path):
    make(tmp_path, {"Selenium/01-waits/notes.md": GOOD.replace("Text.", "{{code: gone.py}}")})
    build.build_site(tmp_path, strict=False)
    assert "no source file gone.py" in page(tmp_path, "selenium/01-waits/index.html")


def test_fingerprint_does_not_depend_on_where_the_folder_is(tmp_path):
    marks = []
    for name in ("one", "two"):
        root = make(tmp_path / name, {"Selenium/01-waits/notes.md": GOOD.replace("Text.", "{{diagram: d}}"),
                                      "Selenium/01-waits/d.svg": "<svg xmlns='http://www.w3.org/2000/svg'/>"})
        marks.append([build.fingerprint(root, d) for d in build.build_site(root)])
    assert marks[0] == marks[1]


def test_fingerprint_changes_with_the_picture(tmp_path):
    files = {"Selenium/01-waits/notes.md": GOOD.replace("Text.", "{{diagram: d}}"), "Selenium/01-waits/d.svg": "<svg>1</svg>"}
    make(tmp_path, files)
    before = build.fingerprint(tmp_path, build.build_site(tmp_path)[0])
    (tmp_path / "Selenium/01-waits/d.svg").write_text("<svg>2</svg>", encoding="utf-8")
    assert build.fingerprint(tmp_path, build.build_site(tmp_path)[0]) != before


@pytest.mark.parametrize("link", ["javascript:alert(1)", "java&#10;script:alert(1)", "java&Tab;script:alert(1)", "JaVaScRiPt:alert(1)", "&#106;avascript:alert(1)",
                                  "&amp;#106;avascript:alert(1)", "&amp;amp;#106;avascript:alert(1)", "&amp;amp;amp;amp;#106;avascript:alert(1)", "javascript&colon;alert(1)", "javascript&amp;amp;colon;alert(1)", "java&amp;#10;script:alert(1)", "data:text/html,x", "vbscript:x", " javascript:alert(1)"])
def test_no_link_can_run_code(tmp_path, link):
    make(tmp_path, {"Selenium/x.md": f"[go]({link})\n\n[go2](<{link}>)\n\n[r]\n\n[r]: {link}"})
    build.build_site(tmp_path)
    import html as h
    import re
    body = page(tmp_path, "selenium/x/index.html").split("<article", 1)[1].split("</article>", 1)[0]
    for url in re.findall(r'href="([^"]*)"', body):
        for _ in range(6):                                  # what a browser would read, and every deeper layer
            assert not re.match(r"(javascript|data|vbscript):", re.sub(r"[\x00-\x20]", "", url), re.I), url
            url = h.unescape(url)


def test_ordinary_links_still_work(tmp_path):
    make(tmp_path, {"Selenium/x.md": "[a](https://example.com/a?b=1&c=2#d) [m](mailto:a@b.c) [r](../01-waits/notes.md) [h](#part) [q](https://example.com/?a=1&copy=2)"})
    build.build_site(tmp_path)
    html = page(tmp_path, "selenium/x/index.html")
    for want in ('href="https://example.com/a?b=1&amp;c=2#d"', 'href="mailto:a@b.c"', 'href="../01-waits/notes.md"', 'href="#part"', "copy=2"):
        assert want in html


def test_a_note_cannot_show_files_from_other_folders(tmp_path):
    make(tmp_path, {"Mine/a.md": "{{code: ../_data/jd-priority.json}}\n\n{{diagram: ../../x}}", "Mine/ok.md": "y"})
    build.build_site(tmp_path)
    html = page(tmp_path, "mine/a/index.html")
    assert "no source file" in html and "roles" not in html.split("<article", 1)[1].split("</article>", 1)[0]


def test_keywords_keep_bold_words_inside_them():
    out = build.chips("order **per partition** · **table tests**, `t.Run`\n- **whole**\n* starred")
    assert "**" not in out
    assert "order <strong>per partition</strong></li>" in out and "<li><strong>table tests</strong>, " in out
    assert "<li>whole</li>" in out and "<li>starred</li>" in out


def test_go_code_is_indented_by_four_columns():
    out = build.code_block("func f() {\n\treturn\n}\n", "x.go", "")
    assert "\t" not in out and re.search(r"\n(<span[^>]*>)?    ", out)


DOT = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cfc0f01f0005000201a5f645400000000049454e44ae426082")


def test_a_picture_beside_a_note_is_shown_and_printed(tmp_path):
    make(tmp_path, {"My-Notes/a.md": "# A\n\nLook: ![my shot](my%20shot.png)\n"})
    (tmp_path / "My-Notes/my shot.png").write_bytes(DOT)
    doc = next(d for d in build.build_site(tmp_path) if d.beside)
    assert '<img src="my%20shot.png" alt="my shot">' in page(tmp_path, "my-notes/a/index.html")
    assert (tmp_path / "site/my-notes/a/my shot.png").read_bytes() == DOT
    assert (tmp_path / "My-Notes").resolve().as_uri() + "/my%20shot.png" in doc.html
    before = build.fingerprint(tmp_path, doc)
    (tmp_path / "My-Notes/my shot.png").write_bytes(DOT + b"x")
    assert build.fingerprint(tmp_path, doc) != before


@pytest.mark.parametrize("link", ["gone.png", "https://example.com/x.png", "../Selenium/other.png", "notes.svg"])
def test_a_picture_that_cannot_be_shown_is_named_and_never_stops_the_site(tmp_path, link):
    make(tmp_path, {"My-Notes/a.md": f"# A\n\n![shot]({link})\n", "Selenium/other.png": "x", "My-Notes/notes.svg": "<svg/>"})
    doc = next(d for d in build.build_site(tmp_path) if d.beside)
    for html in (page(tmp_path, "my-notes/a/index.html"), doc.html):
        assert f'<span class="missing">Picture not shown: {link}</span>' in html
        assert "<img" not in html.split("<main>")[-1]
