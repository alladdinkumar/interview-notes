"""Builds a small repository with a defect in one commit, and lets git find it with a test."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ENV = dict(os.environ, GIT_AUTHOR_NAME="Demo", GIT_AUTHOR_EMAIL="demo@example.com", GIT_COMMITTER_NAME="Demo",
           GIT_COMMITTER_EMAIL="demo@example.com", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def git(folder, *args):
    p = subprocess.run(["git", *args], cwd=folder, env=ENV, capture_output=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    return p.stdout.strip()


# @@ bisect
def find_bad_commit(folder, good, bad, test):
    """The test command returns 0 for good, 1 to 124 for bad, and 125 for 'cannot tell, skip'."""
    git(folder, "bisect", "start", bad, good)
    output = git(folder, "bisect", "run", *test)
    guilty = git(folder, "show", "--no-patch", "--format=%s", "refs/bisect/bad")
    git(folder, "bisect", "reset")                      # back to where we were
    return guilty, output.count("running")
# @@ end


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        git(folder, "init", "-q", "-b", "main")
        for n in range(1, 33):
            operator = "+" if n < 21 else "-"           # commit 21 brings the defect
            Path(folder, "add.py").write_text(f"def add(a, b):\n    return a {operator} b\n# version {n}\n")
            git(folder, "add", "add.py")
            git(folder, "commit", "-qm", f"commit {n}")
        test = [sys.executable, "-B", "-c", "import sys; sys.path.insert(0, '.'); from add import add; sys.exit(add(2, 2) != 4)"]
        guilty, runs = find_bad_commit(folder, "HEAD~31", "HEAD", test)
        assert guilty == "commit 21", guilty
        assert runs <= 6, runs                          # 32 commits, about log2(32) = 5 runs
