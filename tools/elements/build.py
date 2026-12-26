"""Writes frontend/src/elements.json (needs: pip install mendeleev)."""
import json
import re
from pathlib import Path

from facts import FACTS
from mendeleev.fetch import fetch_table

facts = dict(l.split("|", 1) for l in FACTS.strip().split("\n"))
SPELL = {"Aluminum": "Aluminium", "Cesium": "Caesium", "Sulfur": "Sulphur"}
CORE = {"He": "1s2", "Ne": "[He] 2s2 2p6", "Ar": "[Ne] 3s2 3p6", "Kr": "[Ar] 3d10 4s2 4p6", "Xe": "[Kr] 4d10 5s2 5p6", "Rn": "[Xe] 4f14 5d10 6s2 6p6"}
UNSTABLE = {43, 61, *range(84, 90), *range(93, 119)}


def category(z):
    for name, zs in (("Alkali metal", (3, 11, 19, 37, 55, 87)), ("Alkaline earth metal", (4, 12, 20, 38, 56, 88)), ("Lanthanide", range(57, 72)), ("Actinide", range(89, 104)),
                     ("Noble gas", (2, 10, 18, 36, 54, 86)), ("Halogen", (9, 17, 35, 53, 85)), ("Other non-metal", (1, 6, 7, 8, 15, 16, 34)), ("Metalloid", (5, 14, 32, 33, 51, 52)),
                     ("Other metal", (13, 31, 49, 50, 81, 82, 83, 84)), ("Not well known", range(109, 119))):
        if z in zs:
            return name
    return "Transition metal"


def shells(conf):
    while m := re.match(r"\[(\w+)\]", conf):
        conf = CORE[m[1]] + conf[m.end():]
    n = {}
    for shell, _, k in re.findall(r"(\d)([spdf])(\d*)", conf):
        n[int(shell)] = n.get(int(shell), 0) + int(k or 1)
    return [n[i] for i in sorted(n)]


out = []
for r in fetch_table("elements").itertuples():
    z = r.atomic_number
    conf = re.sub(r"(\d[spdf])(\d*)", lambda m: m[1] + (m[2] or "1"), r.electronic_configuration)
    sh = shells(conf)
    assert sum(sh) == z, (z, conf, sh)
    # Rows and columns as in the usual long form: La-Lu and Ac-Lr stand below the table.
    f = 57 <= z <= 71 or 89 <= z <= 103
    row = (9 if z < 80 else 10) if f else int(r.period)
    col = (z - 57 + 4 if z < 80 else z - 89 + 4) if f else int(r.group_id)
    mass = f"[{round(r.atomic_weight)}]" if z in UNSTABLE else f"{r.atomic_weight:.3f}".rstrip("0").rstrip(".")
    state = "Gas" if z in (1, 2, 7, 8, 9, 10, 17, 18, 36, 54, 86) else "Liquid" if z in (35, 80) else "Solid" if z <= 103 else "Not known"
    out.append(dict(z=z, sym=r.symbol, name=SPELL.get(r.name, r.name), mass=mass, cat=category(z), group=3 if z in (57, 89) else None if f else int(r.group_id), period=int(r.period), block=r.block,
                    row=row, col=col, conf=conf, shells=sh, state=state, en=None if r.en_pauling != r.en_pauling else round(r.en_pauling, 2), fact=facts.pop(r.symbol)))
assert not facts and [e["z"] for e in out] == list(range(1, 119)) and len({(e["row"], e["col"]) for e in out}) == 118
(Path(__file__).resolve().parents[2] / "frontend/src/elements.json").write_text(json.dumps(out, ensure_ascii=True, indent=0))
for e in out:
    print(e["z"], e["sym"], e["name"], e["mass"], e["group"], e["period"], e["block"], e["conf"], e["en"], e["cat"][:9], e["state"][:3], sep=" | ")
