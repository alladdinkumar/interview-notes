"""Make an editable draw.io file from a few lines of text.

    python tools/new_diagram.py HLD/05-rate-limiter/design.drawio < description.txt
    python tools/new_diagram.py --many descriptions.txt        several, each after "=== path/to/name.drawio"

Description, one item per line. Positions are column,row on a grid, and may be fractions.

    client: user "Mobile and web" 0,1
    api: service "API servers" 2,1
    db: store "Orders DB" 4,1 1.2x1
    zone: group "Private network" 1.7,0.4 3x2
    client -> api : HTTPS          solid arrow          api ..> queue : async     dashed arrow
    Car: class "Car" 0,0 1.3x1.4 | - plate: string | -- | + park(): bool
    Car --|> Vehicle  inherits     Lot *--> Floor  owns     Lot o--> Gate  uses, does not own     A ..|> I  implements

Arrows leave and arrive on the nearest sides. To choose, add the two sides after the arrow line's names:
    api -> queue [bt] : event      from the bottom of api to the top of queue (l r t b)

An existing file is never replaced without --force, because it may have been edited by hand.
Kinds: user service store cache queue lb external note group class box start decision text
"""
import html
import re
import sys
from pathlib import Path

CELL_W, CELL_H, BOX_W, BOX_H = 190, 120, 140, 64
BASE = "whiteSpace=wrap;html=1;fontSize=13;fontFamily=Helvetica;"
KINDS = {
    "user": ("ellipse;fillColor=#DAE8FC;strokeColor=#6C8EBF;", 130, 60),
    "service": ("rounded=1;fillColor=#D5E8D4;strokeColor=#82B366;", BOX_W, BOX_H),
    "box": ("rounded=0;fillColor=#FFFFFF;strokeColor=#333333;", BOX_W, BOX_H),
    "store": ("shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=11;fillColor=#FFF2CC;strokeColor=#D6B656;", 130, 80),
    "cache": ("shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=11;fillColor=#F8CECC;strokeColor=#B85450;", 130, 80),
    "queue": ("shape=process;size=0.08;fillColor=#E1D5E7;strokeColor=#9673A6;", BOX_W, 56),
    "lb": ("shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size=14;fillColor=#DAE8FC;strokeColor=#6C8EBF;", BOX_W, 60),
    "external": ("rounded=1;dashed=1;fillColor=#F5F5F5;strokeColor=#666666;", BOX_W, BOX_H),
    "note": ("shape=note;size=12;align=left;spacingLeft=8;fillColor=#FFFFCC;strokeColor=#B3B300;fontSize=12;", 160, 74),
    "start": ("ellipse;fillColor=#333333;fontColor=#FFFFFF;strokeColor=#333333;", 90, 44),
    "decision": ("rhombus;fillColor=#FFE6CC;strokeColor=#D79B00;", 150, 86),
    "text": ("text;align=left;verticalAlign=top;strokeColor=none;fillColor=none;", 170, 40),
    "group": ("rounded=0;dashed=1;verticalAlign=top;align=left;spacingLeft=8;fontStyle=1;fillColor=none;strokeColor=#7A8794;fontColor=#44505F;", CELL_W, CELL_H),
    "class": ("align=left;verticalAlign=top;spacing=0;overflow=fill;fillColor=#FFFFFF;strokeColor=#1F3A5F;", 190, 110),
}
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;fontSize=12;fontFamily=Helvetica;labelBackgroundColor=#FFFFFF;strokeColor=#333333;"
ARROWS = {
    "->": "endArrow=block;endFill=1;", "..>": "endArrow=open;dashed=1;", "<->": "startArrow=block;startFill=1;endArrow=block;endFill=1;", "--": "endArrow=none;",
    "--|>": "endArrow=block;endFill=0;endSize=13;", "..|>": "endArrow=block;endFill=0;endSize=13;dashed=1;",
    "*-->": "startArrow=diamondThin;startFill=1;startSize=15;endArrow=open;", "o-->": "startArrow=diamondThin;startFill=0;startSize=15;endArrow=open;",
}
NODE = re.compile(r'^([\w-]+):\s*(\w+)\s+"([^"]*)"\s+(-?[\d.]+),(-?[\d.]+)(?:\s+([\d.]+)x([\d.]+))?\s*(?:\|(.*))?$')
LINK = re.compile(r"^([\w-]+)\s+(--\|>|\.\.\|>|\*-->|o-->|<->|\.\.>|->|--)\s+([\w-]+)(?:\s+\[([lrtb])([lrtb])\])?(?:\s*:\s*(.*))?$")
SIDES = {"l": (0, 0.5), "r": (1, 0.5), "t": (0.5, 0), "b": (0.5, 1)}


def sides(a, b):
    """Which side an arrow leaves box a from and enters box b by, for boxes given as x, y, width, height."""
    (ax, ay, aw, ah), (bx, by, bw, bh) = a, b
    if ax < bx + bw and bx < ax + aw:                                    # one above the other
        return ("b", "t") if ay < by else ("t", "b")
    return ("r", "l") if ax < bx else ("l", "r")


def class_label(name, members):
    parts, rows = [f'<p style="margin:4px;text-align:center"><b>{html.escape(name)}</b></p><hr size="1"/>'], []
    for m in members:
        if m == "--":
            parts.append("".join(rows) + '<hr size="1"/>')
            rows = []
        elif m:
            rows.append(f'<p style="margin:1px 6px">{html.escape(m)}</p>')
    return "".join(parts) + "".join(rows)


def to_xml(text, name="Page-1"):
    cells, seen, rect = [], {}, {}
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    nodes = [(l, NODE.match(l)) for l in lines]
    for line, m in sorted(((l, m) for l, m in nodes if m), key=lambda x: x[1].group(2) != "group"):   # groups go behind
        key, kind, label, col, row, w, h, members = m.groups()
        if kind not in KINDS:
            raise ValueError(f"unknown kind '{kind}' in: {line}")
        if key in seen:
            raise ValueError(f"'{key}' is defined twice")
        style, bw, bh = KINDS[kind]
        width, height = (float(w) * CELL_W if w else bw), (float(h) * CELL_H if h else bh)
        x, y = 40 + float(col) * CELL_W, 40 + float(row) * CELL_H
        if kind not in ("group", "class", "text"):                     # centred in the grid cell
            x, y = x + (CELL_W - width) / 2, y + (CELL_H - height) / 2
        value = class_label(label, [p.strip() for p in members.split("|")]) if kind == "class" and members else html.escape(label).replace("\\n", "<br>")
        seen[key], rect[key] = f"n{len(seen) + 2}", (x, y, width, height)
        cells.append(f'<mxCell id="{seen[key]}" value="{html.escape(value)}" style="{style}{BASE}" vertex="1" parent="1"><mxGeometry x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" as="geometry"/></mxCell>')
    for i, line in enumerate(l for l, m in nodes if not m):
        m = LINK.match(line)
        if not m:
            raise ValueError(f"not understood: {line}")
        a, arrow, b, out, into, label = m.groups()
        for end in (a, b):
            if end not in seen:
                raise ValueError(f"'{end}' is not defined: {line}")
        out, into = (out, into) if out else sides(rect[a], rect[b])
        (ox, oy), (ix, iy) = SIDES[out], SIDES[into]
        ports = f"exitX={ox};exitY={oy};exitDx=0;exitDy=0;entryX={ix};entryY={iy};entryDx=0;entryDy=0;"
        cells.append(f'<mxCell id="e{i}" value="{html.escape(html.escape(label or ""))}" style="{EDGE}{ports}{ARROWS[arrow]}" edge="1" parent="1" source="{seen[a]}" target="{seen[b]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    return (f'<mxfile host="app.diagrams.net"><diagram name="{html.escape(name)}"><mxGraphModel dx="1000" dy="700" grid="1" gridSize="10" guides="1" page="0" math="0" shadow="0"><root>'
            f'<mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>\n')


def write(path, text, force):
    path = Path(path)
    if path.exists() and not force:
        return f"kept {path} (already there, use --force to replace it)"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_xml(text, path.stem), encoding="utf-8", newline="\n")
    return f"wrote {path}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    if "--many" in sys.argv:
        blocks = re.split(r"(?m)^===\s*(.+\.drawio)\s*$", Path(args[0]).read_text(encoding="utf-8"))[1:]
        for path, text in zip(blocks[::2], blocks[1::2]):
            try:
                print(write(path, text, force))
            except ValueError as e:
                sys.exit(f"{path}: {e}")
    else:
        print(write(args[0], sys.stdin.read(), force))


if __name__ == "__main__":
    main()
