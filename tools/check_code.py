"""Compile and run every code file that sits beside the notes. Exit 1 if any fails.

A file says in its first lines when it is special:
    check: linux    run only on Linux (it uses Linux system calls)
    check: syntax   needs a browser, server or package, so only its syntax is checked
    check: none     a fragment that is not a program
    check: node     a .js or .ts file that Node.js can run by itself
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


def run(args, cwd=None, timeout=60, env=None, text_in=None):
    p = subprocess.run(args, cwd=cwd, input=text_in, encoding="utf-8", capture_output=True, errors="replace", timeout=timeout, env=env)
    return p.returncode, (p.stdout + p.stderr).strip()


def check(path):
    head = "\n".join(path.read_text(encoding="utf-8").split("\n")[:12])
    m = re.search(r"check:\s*(syntax|none|linux|node)", head)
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
    if path.suffix == ".sh":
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
        std = "-std=c++20" if cpp else ("-std=gnu11" if kind == "linux" else "-std=c11")
        code, out = run([cc, std, *WARN, *(["-fsyntax-only"] if kind == "syntax" else ["-o", str(exe)]), str(path), *([] if cpp else ["-lm"])], timeout=120, env=env)
        if code or "warning:" in out:
            return "FAILED", out
        if kind == "syntax":
            return "syntax", ""
        code, out = run([str(exe)], cwd=tmp, env=env)
        return ("ran", "") if code == 0 else ("FAILED", f"exit {code}: {out}")


def main():
    only = sys.argv[1:]
    files = [p for p in sorted(ROOT.rglob("*")) if p.suffix in (".c", ".cpp", ".py", ".js", ".ts", ".sh") and not {".venv", ".tools", "tools", "tests", "site", "build", ".remember"} & set(p.relative_to(ROOT).parts)]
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
