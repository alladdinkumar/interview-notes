import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_code  # noqa: E402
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


needs_go = pytest.mark.skipif(check_code.go_tool() is None, reason="Go is not installed")


@needs_go
def test_a_go_program_that_stops_with_an_error_is_reported(tmp_path):
    good, bad = tmp_path / "good.go", tmp_path / "bad.go"
    good.write_text("package main\n\nfunc main() {}\n", encoding="utf-8")
    bad.write_text('package main\n\nfunc main() { panic("wrong sum") }\n', encoding="utf-8")
    assert check_code.check(good) == ("ran", "")
    state, why = check_code.check(bad)
    assert state == "FAILED" and "wrong sum" in why


def test_missing_go_is_an_error_on_github_only(tmp_path, monkeypatch):
    file = tmp_path / "x.go"
    file.write_text("package main\n\nfunc main() {}\n", encoding="utf-8")
    monkeypatch.setattr(check_code, "go_tool", lambda: None)
    monkeypatch.setenv("CI", "true")
    assert check_code.check(file)[0] == "FAILED"
    monkeypatch.delenv("CI")
    assert check_code.check(file)[0] == "Go missing"
