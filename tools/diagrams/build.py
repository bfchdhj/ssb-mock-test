"""Writes frontend/src/diagrams.json. With --preview DIR it also draws each diagram as a picture."""
import json
import subprocess
import sys
from html import escape
from pathlib import Path

import kit
import part1, part2, part3, part4, part5, part6  # noqa: F401,E401  (each file adds its diagrams)

GAP = 34


def spread(targets, height):
    """Label heights: near the part, at least GAP apart, inside the picture."""
    ys = []
    for t in targets:
        ys.append(max(t, ys[-1] + GAP if ys else 16))
    over = ys[-1] - (height - 16) if ys else 0
    if over > 0:
        ys[-1] -= over
        for i in range(len(ys) - 2, -1, -1):
            ys[i] = min(ys[i], ys[i + 1] - GAP)
    return ys


for d in kit.ALL:
    for side in "LR":
        ps = sorted((p for p in d["parts"] if p["side"] == side), key=lambda p: p["y"])
        for p, y in zip(ps, spread([p["y"] for p in ps], d["h"])):
            p["ly"] = round(y)
        assert not ps or ps[0]["ly"] >= 0, (d["id"], side, "too many labels", len(ps))
    order = {"L": 0, "I": 0, "R": 1}
    d["parts"].sort(key=lambda p: (order[p["side"]], p["ly"]) if p["side"] != "I" else (0, 0))

ids = [d["id"] for d in kit.ALL]
assert len(ids) == len(set(ids))
for d in kit.ALL:
    names = [p["name"] for p in d["parts"]]
    assert len(names) == len(set(names)), (d["id"], names)

root = Path(__file__).resolve().parents[2]
(root / "frontend/src/diagrams.json").write_text(json.dumps(kit.ALL, ensure_ascii=True, indent=0), encoding="utf-8")
print(len(kit.ALL), "diagrams,", sum(len(d["parts"]) for d in kit.ALL), "parts")

if "--preview" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--preview") + 1])
    out.mkdir(exist_ok=True)
    only = sys.argv[sys.argv.index("--preview") + 2:]
    for d in kit.ALL:
        if only and d["id"] not in only:
            continue
        w, h, s = d["w"], d["h"], d["art"]
        for i, p in enumerate(d["parts"], 1):
            X, y = p["x"], p["y"]
            if p["side"] == "I":
                s += f'<circle cx="{X}" cy="{y}" r="12" fill="#14143a"/><text x="{X}" y="{y + 5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{i}</text>'
                continue
            cx = -18 if p["side"] == "L" else w + 18
            tx, an = (cx - 18, "end") if p["side"] == "L" else (cx + 18, "start")
            s += (f'<line x1="{cx}" y1="{p["ly"]}" x2="{X}" y2="{y}" stroke="#14143a" stroke-width="1.3"/><circle cx="{X}" cy="{y}" r="3.5" fill="#14143a" stroke="#fff"/>'
                  f'<circle cx="{cx}" cy="{p["ly"]}" r="12" fill="#14143a"/><text x="{cx}" y="{p["ly"] + 5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{i}</text>'
                  f'<text x="{tx}" y="{p["ly"] + 5}" font-size="16" fill="#14143a" text-anchor="{an}">{escape(p["name"])}</text>')
        m = 215 if any(p["side"] != "I" for p in d["parts"]) else 20
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m} -34 {w + 2 * m} {h + 48}" width="{w + 2 * m}" font-family="DejaVu Sans Condensed">'
               f'<rect x="{-m}" y="-34" width="{w + 2 * m}" height="{h + 48}" fill="#fff"/><text x="{w / 2}" y="-14" font-size="17" font-weight="700" text-anchor="middle">{d["id"]}</text>{s}</svg>')
        f = out / f'{d["id"]}.svg'
        f.write_text(svg)
        subprocess.run(["rsvg-convert", str(f), "-o", str(f.with_suffix(".png"))], check=True)
