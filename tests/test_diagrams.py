import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import new_diagram as nd  # noqa: E402

SPEC = 'zone: group "Net" 0,0 3x1\na: user "A & B" 0,0\nb: store "DB <x>" 2,0\na -> b : R/W <fast>\n'


def test_makes_valid_drawio_with_boxes_and_arrows():
    root = ET.fromstring(nd.to_xml(SPEC))
    cells = root.findall(".//mxCell")
    assert [c.get("value") for c in cells if c.get("vertex")] == ["Net", "A &amp; B", "DB &lt;x&gt;"]
    edge = next(c for c in cells if c.get("edge"))
    ids = {c.get("id") for c in cells}
    assert edge.get("source") in ids and edge.get("target") in ids


def test_class_boxes_list_members():
    xml = nd.to_xml('C: class "Car" 0,0 | - plate: string | -- | + park(): bool\nV: class "Vehicle" 0,2 | + go()\nC --|> V')
    assert "plate: string" in xml and "park(): bool" in xml and "endFill=0" in xml


@pytest.mark.parametrize("bad", ['a: nope "x" 0,0', 'a: box "x" 0,0\na -> b', "hello", 'a: box "x" 0,0\na: box "y" 1,0'])
def test_mistakes_are_named(bad):
    with pytest.raises(ValueError):
        nd.to_xml(bad)


def test_a_drawing_edited_by_hand_is_kept(tmp_path):
    f = tmp_path / "d.drawio"
    f.write_text("mine")
    nd.write(f, SPEC, force=False)
    assert f.read_text() == "mine"


def test_arrows_leave_from_the_side_facing_the_other_box():
    box = (0, 0, 10, 10)
    assert nd.sides(box, (50, 0, 10, 10)) == ("r", "l") and nd.sides((50, 0, 10, 10), box) == ("l", "r")
    assert nd.sides(box, (2, 50, 10, 10)) == ("b", "t") and nd.sides((2, 50, 10, 10), box) == ("t", "b")
    assert "exitX=0.5;exitY=1" in nd.to_xml('a: box "a" 0,0\nb: box "b" 3,0\na -> b [bt] : x')
