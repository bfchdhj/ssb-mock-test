"""Counts the past papers and writes frontend/src/analysis.json.   python tools/analysis/build.py questions.json"""
import json
import sys
from pathlib import Path

from notes import CONCEPTS, LOW, OUTSIDE_REPEATS, OUTSIDE_RISK, REPEATED, ROUNDS
from topics import OUTSIDE, ROWS

ROOT = Path(__file__).resolve().parents[2]
KEYS = dict(S="LEC16", E="LEC18", L="LEC21", P="PGT23", A="LAB24")
PAPERS = [
    dict(id="S", year=2016, name="Lecturer 2016", post="Lecturers, Non-Govt. Aided Colleges", questions=100, marks=100, each=1, wrong=0.25, key="Worked out, not official"),
    dict(id="E", year=2018, name="Lecturer 2018", post="Lecturers, Non-Govt. Aided Colleges", questions=165, marks=165, each=1, wrong=0.25, key="Worked out, not official"),
    dict(id="L", year=2021, name="Lecturer 2021", post="Lecturers, Non-Govt. Aided Colleges", questions=100, marks=150, each=1.5, wrong=0.5, key="Worked out, not official"),
    dict(id="P", year=2023, name="PGT 2023", post="Post Graduate Teachers, Higher Secondary Schools", questions=100, marks=150, each=1.5, wrong=0.5, key="Official"),
    dict(id="A", year=2024, name="Lab Assistant 2024", post="Lab. Asst.-cum-Storekeeper (your exam)", questions=100, marks=150, each=1.5, wrong=0.5, key="Provisional key of the Board"),
]
EACH = {p["id"]: p["each"] for p in PAPERS}
ORDER = "SELPA"
data = json.loads(Path(sys.argv[1]).read_text())
assert all(len(data[KEYS[p["id"]]]) == p["questions"] and p["questions"] * p["each"] == p["marks"] for p in PAPERS)


def quest(code):
    r = data[KEYS[code[0]]][int(code[1:]) - 1]
    return dict(p=code[0], n=int(code[1:]), q=r["q"], a=r["o"]["ABCD".index(r["k"])])


def refs(codes):
    return sorted((dict(p=c[0], n=int(c[1:])) for c in codes.split()), key=lambda x: (-ORDER.index(x["p"]), x["n"]))


inside_other = 0
topics, used = [], set()
for line in ROWS.strip().split("\n"):
    chapter, name, named, codes = [x.strip() for x in line.split("|")]
    codes = codes.split()
    used |= set(codes)
    by = {p: sum(c[0] == p for c in codes) for p in ORDER}
    inside_other += len(codes) - by["A"]
    topics.append(dict(chapter=chapter, name=name, named=named == "y", by=by, total=len(codes), papers=sum(1 for v in by.values() if v),
                       marks=sum(EACH[c[0]] for c in codes), list=[quest(c) for c in sorted(codes, key=lambda c: (-ORDER.index(c[0]), int(c[1:])))]))
for t in topics:
    own = t["by"]["A"]
    t["score"] = t["marks"] + own * 1.5  # marks in all papers; those of the candidate's own exam count twice
    t["priority"] = "HIGH" if t["named"] and t["papers"] >= 4 and t["score"] >= 14 else "LOW" if t["score"] < 8 else "MEDIUM"
    est = 0.6 * own + 0.4 * 100 * (t["total"] - own) / inside_other
    t["expected"] = round(est, 1)
    level = "Very high" if est >= 3.5 else "High" if est >= 2 else "Moderate" if est >= 1 else "Low"
    t["importance"] = "Moderate" if not t["named"] and level in ("Very high", "High") else level
    if t["priority"] == "LOW":
        t["do"], t["risk"] = LOW[t["name"]]
topics.sort(key=lambda t: (["HIGH", "MEDIUM", "LOW"].index(t["priority"]), -t["score"], -t["total"], t["name"]))
names = [t["name"] for t in topics]
assert {t["name"] for t in topics if t["priority"] == "LOW"} == set(LOW), {t["name"] for t in topics if t["priority"] == "LOW"} ^ set(LOW)
plan = [n for r in ROUNDS for b in r[4] for n in b[2]]
assert sorted(plan) == sorted(names), (set(plan) ^ set(names), [n for n in plan if plan.count(n) > 1])
pr = {t["name"]: t["priority"] for t in topics}
assert {n for b in ROUNDS[0][4] for n in b[2]} == {n for n in names if pr[n] == "HIGH"}

outside = []
for name, codes in OUTSIDE.items():
    codes = codes.split()
    used |= set(codes)
    outside.append(dict(name=name, by={p: sum(c[0] == p for c in codes) for p in ORDER}, total=len(codes)))
outside.sort(key=lambda o: -o["total"])
assert len(used) == 565 == sum(t["total"] for t in topics) + sum(o["total"] for o in outside)

rep = [dict(q=q, a=a, refs=refs(c)) for q, a, c in REPEATED]
con = [dict(q=q, a=a, refs=refs(c)) for q, a, c in CONCEPTS]
for x in rep + con:
    x["times"], x["papers"] = len(x["refs"]), len({r["p"] for r in x["refs"]})
    x["own"] = any(r["p"] == "A" for r in x["refs"])
    assert x["papers"] >= 2 or x["q"] in (), x["q"]
rep.sort(key=lambda x: (-x["papers"], -x["own"]))
con.sort(key=lambda x: (-x["papers"], -x["times"], -x["own"]))
out = dict(papers=PAPERS, topics=topics, outside=outside, outsideRisk=OUTSIDE_RISK, repeated=rep, concepts=con,
           outsideRepeats=[dict(q=q, refs=refs(c)) for q, c in OUTSIDE_REPEATS],
           rounds=[dict(name=a, days=b, title=c, text=d, blocks=[dict(days=x, title=y, topics=z) for x, y, z in e]) for a, b, c, d, e in ROUNDS])
(ROOT / "frontend/src/analysis.json").write_text(json.dumps(out, ensure_ascii=True, indent=0), encoding="utf-8")
for t in topics:
    print(f'{t["priority"]:6} {t["score"]:5} est {t["expected"]:4} {t["importance"]:9} n{t["total"]:3} p{t["papers"]} {"" if t["named"] else "*"}{t["name"]}')
print(len(rep), len(con), [(x["q"], x["papers"], x["times"]) for x in con[:10]])
