"""The printed page itself. Skipped where there is no browser or no PDF reader."""
import sys
from pathlib import Path

import pytest

pymupdf = pytest.importorskip("pymupdf")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def test_code_symbols_are_printed_as_typed_and_long_code_fills_the_page():
    pdf = ROOT / "QA-Lead/04-framework-design/notes.pdf"
    if not pdf.is_file():
        pytest.skip("not built")
    doc = pymupdf.open(pdf)
    shapes = {}
    for page in doc:
        for run in page.get_texttrace():
            for letter in run["chars"] if "JetBrains" in run["font"] else ():
                if chr(letter[0]) in "<=>!-":               # joined symbols such as <= are drawn with other shapes
                    shapes.setdefault((run["font"], chr(letter[0])), set()).add(letter[1])
    assert len(shapes) >= 4 and all(len(v) == 1 for v in shapes.values()), shapes
    for p in list(doc)[:-1]:                                # no page that is mostly empty
        assert max(b[3] for b in p.get_text("blocks") if b[3] < p.rect.height - 45) > p.rect.height * .45, p.number + 1
