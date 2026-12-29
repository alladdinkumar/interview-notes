"""Check that every topic is complete. Exit 1 and list the problems if not.

Only numbered topic folders in the planned sections are held to the full shape. Notes added by
hand can be any length and any form.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

PARTS = ["Keywords to say", "30-second answer", "Learn", "Interview questions", "Traps", "Lead angle"]
MIN_QUESTIONS = 1


def check(root):
    root, problems = Path(root), []
    notes, sections = build.find_notes(root)
    topics = {t["topic"] for t in json.loads(build.read(root / "_data/jd-priority.json"))["topics"]}
    for n in notes:
        if not build.planned(n, sections):
            continue
        where = "/".join(n.folder) + "/" + n.path.name
        for target in re.findall(r"(?<!!)\[[^\]]*\]\((?!https?:|mailto:|#)([^)\s]+)\)", re.sub(r"(?s)```.*?```|`[^`\n]*`", "", n.body)):
            if not (n.path.parent / target.split("#")[0]).exists():
                problems.append(f"{where}: link to {target} goes nowhere")
        parts = dict(build.split_h2(n.body))
        problems += [f"{where}: missing part '{p}'" for p in PARTS if not parts.get(p, "").strip()]
        if build.priority(n) not in build.PRIORITY:
            problems.append(f"{where}: priority must be 1, 2 or 3")
        if not n.meta.get("title"):
            problems.append(f"{where}: no title")
        problems += [f"{where}: unknown job topic '{x}'" for x in map(str.strip, n.meta.get("jd", "").split(",")) if x and topics and x not in topics]
        questions = build.split_questions(parts.get("Interview questions", ""))[1]
        if len(questions) < MIN_QUESTIONS:
            problems.append(f"{where}: no questions")
        problems += [f"{where}: no answer to '{q}'" for q, a in questions if not a.strip()]
        if re.search(r"\b(TODO|TBD|FIXME|XXX)\b", re.sub(r"(?s)```.*?```|`[^`\n]*`", "", n.body)):
            problems.append(f"{where}: unfinished text (TODO)")
    return problems


if __name__ == "__main__":
    found = check(build.HERE)
    print("\n".join(found) or "All topics are complete.")
    sys.exit(bool(found))
