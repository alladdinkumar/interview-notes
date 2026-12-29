"""Refresh the topic table in PROGRESS.md from the notes that really exist and pass the checker."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import lint  # noqa: E402

START, END = "<!-- topics:start -->", "<!-- topics:end -->"


def table(root):
    notes, sections = build.find_notes(root)
    bad = {p.split(":")[0] for p in lint.check(root)}
    rows, topics, questions, planned = [], 0, 0, 0
    for name, info in sections.items():
        done = [n for n in notes if n.folder[0] == name and build.planned(n, sections) and "/".join(n.folder) + "/notes.md" not in bad]
        asked = sum(len(build.split_questions(b)[1]) for n in done for h, b in build.split_h2(n.body) if h == "Interview questions")
        want = info["planned"]
        rows.append(f"| {'x' if len(done) >= want else ' '} | {name} | {len(done)} of {want} | {asked} |")
        topics, questions, planned = topics + len(done), questions + (0 if info.get("kind") == "coding" and name != "Python-Coding" else asked), planned + want
    head = f"**{topics} of {planned} topics finished, {questions} questions answered** (coding questions counted once).\n\n| Done | Folder | Topics | Questions |\n|:-:|---|---|---|\n"
    return head + "\n".join(rows)


if __name__ == "__main__":
    f = build.HERE / "PROGRESS.md"
    text = f.read_text(encoding="utf-8")
    new = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: f"{START}\n{table(build.HERE)}\n{END}", text, flags=re.S)
    f.write_text(new, encoding="utf-8", newline="\n")
    print(table(build.HERE).split("\n")[0])
