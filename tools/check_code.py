"""Compile and run every code file that sits beside the notes. Exit 1 if any fails.

A file says in its first lines when it is special:
    check: linux    run only on Linux (it uses Linux system calls)
    check: c++23    compiled as C++23 instead of C++20
    check: syntax   needs a browser, server or package, so only its syntax is checked
    check: none     a fragment that is not a program
    check: bash     a .sh file that can be run by itself. Lines "# = text" are its expected output (* fits anything)
    check: node     a .js or .ts file that Node.js can run by itself

A Go program is run, and "x_test.go" is tested together with "x.go" (on Linux with the race detector).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TS_TO_JS = ("const m = require('node:module'), t = require('node:fs').readFileSync(0, 'utf8');"
            "process.stdout.write(m.stripTypeScriptTypes(t, {mode: 'transform'}))")
WARN = ["-Wall", "-Wextra", "-O1", "-pthread"]


def compiler(name):
    return next((str(p) for p in ROOT.glob(f".tools/gcc/**/bin/{name}.exe")), None) or shutil.which(os.environ.get({"g++": "CXX", "gcc": "CC"}[name], name))


def go_tool():
    return next((str(p) for p in ROOT.glob(".tools/go/go/bin/go.exe")), None) or shutil.which("go")


def run_go(path):
    tested = path.with_name(path.stem + "_test.go")
    if "package main" not in path.read_text(encoding="utf-8") and tested.is_file():
        return "tested by their own test file", ""
    go = go_tool()
    if not go:                                              # on GitHub that must not pass unnoticed
        return ("FAILED" if os.environ.get("CI") else "Go missing"), "Go is not installed"
    env = dict(os.environ, GOTOOLCHAIN="local", GOPROXY="off")
    if (ROOT / ".tools/go").is_dir():
        env["GOCACHE"] = str(ROOT / ".tools/go-cache")
    args = [go, "run", path.name]
    if path.stem.endswith("_test"):
        args = [go, "test", *(["-race"] if sys.platform == "linux" else []), path.name.replace("_test.go", ".go"), path.name]
    code, out = run(args, cwd=path.parent, timeout=240, env=env)
    return ("ran", "") if code == 0 else ("FAILED", out)


def run(args, cwd=None, timeout=60, env=None, text_in=None):
    p = subprocess.run(args, cwd=cwd, input=text_in, encoding="utf-8", capture_output=True, errors="replace", timeout=timeout, env=env)
    return p.returncode, (p.stdout + p.stderr).strip()


def with_markers(text):
    """Puts a marker into the script after each piece that has expected output below it."""
    script, expected, block = ["PATH=/usr/bin:$PATH; export LC_ALL=C"], [], []
    for line in text.split("\n") + [""]:
        if line.startswith("# = "):
            block.append(" ".join(line[4:].split()))
            continue
        if block:
            script.append("echo '@@checked'")
            expected.append(block)
            block = []
        script.append(line)
    return "\n".join(script), expected


def compare_output(output, expected):
    """Says what is wrong, or nothing. "*" in an expected line fits anything."""
    pieces = [[" ".join(line.split()) for line in p.strip().split("\n")] for p in output.split("@@checked\n")]
    if len(pieces) <= len(expected):
        return f"the script ended early, after {len(pieces) - 1} of {len(expected)} checks"
    for got, want in zip(pieces, expected):
        fits = len(got) == len(want) and all(re.fullmatch(re.escape(w).replace(r"\*", ".*"), g) for g, w in zip(got, want))
        if not fits:
            return f"got {got}, expected {want}"
    return ""


def run_shell(path):
    script, expected = with_markers(path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "example.sh"
        file.write_text(script, encoding="utf-8", newline="\n")
        p = subprocess.run([shutil.which("bash") or "bash", file.as_posix()], capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    problem = compare_output(p.stdout, expected) or (f"exit code {p.returncode}" if p.returncode else "") or ("" if expected else "checks nothing")
    return ("FAILED", problem + "\n" + p.stderr.strip()) if problem else ("ran", "")


def check(path):
    head = "\n".join(path.read_text(encoding="utf-8").split("\n")[:12])
    m = re.search(r"check:\s*(syntax|none|linux|node|bash|c\+\+23)", head)
    kind = m.group(1) if m else "run"
    if kind == "none":
        return "skipped", ""
    if path.suffix in (".js", ".ts"):                       # most need k6 or a browser, so only those marked "run" are run
        node = shutil.which("node") or "node"
        if kind == "node":
            code, out = run([node, path.name], cwd=path.parent)
            return ("ran", "") if code == 0 else ("FAILED", out)
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".ts":
            code, text = run([node, "--no-warnings", "-e", TS_TO_JS], text_in=text)
            if code:
                return "FAILED", text
        code, out = run([node, "--no-warnings", "--check", "--input-type=module", "-"], text_in=text)
        return ("syntax", "") if code == 0 else ("FAILED", out)
    if path.suffix == ".go":
        return run_go(path)
    if path.suffix == ".sh":
        if kind == "bash" or (kind == "linux" and sys.platform == "linux"):
            return run_shell(path)
        code, out = run([shutil.which("bash") or "bash", "-n"], text_in=path.read_text(encoding="utf-8"))
        return ("syntax", "") if code == 0 else ("FAILED", out)
    if path.suffix == ".py":
        if kind == "syntax":
            try:
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
                return "syntax", ""
            except SyntaxError as e:
                return "FAILED", str(e)
        if kind == "linux" and sys.platform == "win32":
            return "linux only", ""
        code, out = run([sys.executable, path.name], cwd=path.parent)
        return ("ran", "") if code == 0 else ("FAILED", out)
    cpp = path.suffix == ".cpp"
    if kind == "linux" and sys.platform == "win32":
        return "linux only", ""
    cc = compiler("g++" if cpp else "gcc")
    env = dict(os.environ, PATH=str(Path(cc).parent) + os.pathsep + os.environ["PATH"])
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "a.exe"
        std = ("-std=c++23" if kind == "c++23" else "-std=c++20") if cpp else ("-std=gnu11" if kind == "linux" else "-std=c11")
        code, out = run([cc, std, *WARN, *(["-fsyntax-only"] if kind == "syntax" else ["-o", str(exe)]), str(path), *([] if cpp else ["-lm"])], timeout=120, env=env)
        if code or "warning:" in out:
            return "FAILED", out
        if kind == "syntax":
            return "syntax", ""
        code, out = run([str(exe)], cwd=tmp, env=env)
        return ("ran", "") if code == 0 else ("FAILED", f"exit {code}: {out}")


def main():
    only = sys.argv[1:]
    files = [p for p in sorted(ROOT.rglob("*")) if p.suffix in (".c", ".cpp", ".py", ".js", ".ts", ".sh", ".go") and not {".venv", ".tools", ".claude", "tools", "tests", "site", "build", ".remember"} & set(p.relative_to(ROOT).parts)]
    files = [p for p in files if not only or any(o in p.relative_to(ROOT).as_posix() for o in only)]
    tally, bad = {}, []
    with ThreadPoolExecutor(max(2, min(6, (os.cpu_count() or 4) // 2))) as pool:
        for path, (state, out) in zip(files, pool.map(check, files)):
            tally[state] = tally.get(state, 0) + 1
            if state == "FAILED":
                bad.append(f"--- {path.relative_to(ROOT).as_posix()}\n{out[:1800]}")
    print("\n".join(bad))
    print(f"{len(files)} files: " + ", ".join(f"{n} {s}" for s, n in sorted(tally.items())))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
