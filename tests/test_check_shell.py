import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from check_code import compare_output, with_markers  # noqa: E402


def test_marker_comes_after_the_code_that_is_checked():
    script, expected = with_markers("echo a\n# = a\necho b\n# = b\n# = c\n")
    lines = script.split("\n")[1:]
    assert lines[:4] == ["echo a", "echo '@@checked'", "echo b", "echo '@@checked'"]
    assert expected == [["a"], ["b", "c"]]


def test_spaces_and_star():
    assert compare_output("   3 pen\n@@checked\n", [["3 pen"]]) == ""
    assert compare_output("total 0.123\n@@checked\n", [["total *"]]) == ""


def test_differences_are_found():
    assert "expected ['b']" in compare_output("a\n@@checked\n", [["b"]])
    assert "expected ['a']" in compare_output("a\nextra\n@@checked\n", [["a"]])
    assert "ended early" in compare_output("a\n@@checked\n", [["a"], ["b"]])
