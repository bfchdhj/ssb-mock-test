"""Verified question bank: builds fresh multiple-choice questions from checked facts.

The facts are plain text in app/bank/*.txt, so more can be added without touching the code:

    @Unit|Topic|E, M or H|forward question with {x}|reverse question with {y}   (reverse may be empty)
    x|y            one row per fact
    !wrong         extra wrong answer for the forward question; a second "!" line is for the reverse one
    #Unit|Topic|what the statements are about
    + a true statement
    - a false statement ~ why it is false
    =Unit|Topic|E, M or H|question|correct answer|wrong|wrong|wrong|explanation

Every answer comes from a fact written in these files, never from the language model.
A "concept" is one fact. The same concept can be asked in several forms, so a repeat after
some days looks different.
"""
import random
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Callable

BANK_DIR = Path(__file__).resolve().parent / "bank"
LETTERS = "ABCD"


@dataclass(frozen=True)
class Concept:
    key: str
    unit: str
    topic: str
    levels: str  # difficulty levels it can be asked at, for example "EM"
    build: Callable[[random.Random, str], tuple]  # -> (level, question, correct, wrong list, explanation)

    def make(self, rng: random.Random, level: str = "") -> dict:
        got, text, correct, wrong, why = self.build(rng, level)
        options = [correct, *wrong]
        if set(options) == set(BOTH):
            options = list(BOTH)  # this kind of question always lists its options in the same order
        else:
            rng.shuffle(options)
        return {"concept": self.key, "subject": self.unit, "topic": self.topic, "difficulty": got, "text": _cap(text),
                "options": [_cap(o) for o in options], "correct_option": LETTERS[options.index(correct)],
                "explanation": _cap(why)}


def _cap(s: str) -> str:
    first = s.split(" ", 1)[0]
    # keep names such as mRNA, pH and tRNA as they are
    return s if any(c.isupper() for c in first[1:]) else s[:1].upper() + s[1:]


def _dot(s: str) -> str:
    return s if s.endswith((".", "?", "!")) else s + "."


# --------------------------------------------------------------------- facts in a table

def _table(unit, topic, level, forward, reverse, rows, extra) -> list[Concept]:
    values = {y for _, y in rows}
    fwd_extra = extra[:1] if reverse else extra
    rev_extra = extra[1:2] if reverse else []
    # pairs read well only when both sides make sense without the question around them
    pairs = len(values) >= 4 and reverse and min(len(x) for x, _ in rows) > 3 and "/" not in forward

    def others(rng, wanted, pool, n=3):
        return rng.sample(sorted({p for p in pool if p != wanted}), n)

    def concept(x, y):
        ask_reverse = bool(reverse) and [b for _, b in rows].count(y) == 1 and \
            len({a for a, b in rows if b != y}) + len(rev_extra) >= 3
        fact = _dot(f"{_cap(forward.format(x=x).rstrip(':').rstrip())} {y}")
        recall = "M" if level == "H" else "E"  # naming a fact directly is a step easier than working back to it

        worked = "H" if level == "H" else "M"

        def build(rng, want):
            kinds = ["forward"] * 3 + (["reverse"] * 2 if ask_reverse else []) + (["pair", "odd"] if pairs else [])
            if want == "H" and pairs:
                kinds = ["pair", "odd"]
            elif want == recall:
                kinds = ["forward"]
            elif want and ask_reverse:
                kinds = ["reverse"]
            kind = rng.choice(kinds)
            if kind == "forward":
                return recall, forward.format(x=x), y, others(rng, y, [*values, *fwd_extra]), fact
            if kind == "reverse":
                return worked, reverse.format(y=y), x, \
                    others(rng, x, [a for a, b in rows if b != y] + rev_extra), fact
            rest = [r for r in rows if r[1] != y]
            rng.shuffle(rest)
            about = topic.split(":")[0]
            if kind == "pair":
                picked, wrong = rest[:3], []
                for i, (a, b) in enumerate(picked):  # give each item the partner of another one
                    choices = [d for _, d in picked + [(x, y)] if d != b]
                    wrong.append(f"{a} - {rng.choice(choices)}")
                right = "; ".join(f"{a} - {b}" for a, b in picked)
                return "H", f"{about}: which of the following is correctly matched?", f"{x} - {y}", wrong, \
                    f"{x} - {y}. The correct partners of the others are: {right}."
            partner = rng.choice(rest)[1]
            shown = [r for r in rest if r[1] != partner][:3]
            if len(shown) < 3:
                shown = rest[:3]
            return "H", f"{about}: which of the following is NOT correctly matched?", f"{x} - {partner}", \
                [f"{a} - {b}" for a, b in shown], f"The correct match is {x} - {y}."

        levels = recall + (worked if ask_reverse else "") + ("H" if pairs and worked != "H" else "")
        return Concept(f"{forward}|{x}", unit, topic, levels, build)

    if len(values) + len(fwd_extra) < 4:
        raise ValueError(f"Not enough different answers: {forward}")
    return [concept(x, y) for x, y in rows]


# ------------------------------------------------------------- true and false statements

BOTH = ["Both statements are correct", "Only Statement I is correct", "Only Statement II is correct",
        "Both statements are incorrect"]


def _statements(unit, topic, about, true, false) -> list[Concept]:
    fix = dict(false)
    wrong_ones = list(fix)
    if len(true) < 3 or len(wrong_ones) < 3:
        raise ValueError(f"Too few statements: {about}")

    def verdict(name, s):
        return f"{name} is correct." if s in true else f"{name} is incorrect: {fix[s]}"

    def concept(s, is_true):
        def build(rng, want):
            if want == "H":
                other = rng.choice([t for t in [*true, *wrong_ones] if t != s])
                pair = [s, other]
                rng.shuffle(pair)
                ok = [p in true for p in pair]
                answer = BOTH[0 if all(ok) else 1 if ok[0] else 2 if ok[1] else 3]
                return "H", f"Consider these statements about {about}.\nStatement I: {_dot(pair[0])}\n" \
                    f"Statement II: {_dot(pair[1])}\nChoose the correct option:", answer, \
                    [b for b in BOTH if b != answer], f"{verdict('Statement I', pair[0])} {verdict('Statement II', pair[1])}"
            if is_true:
                bad = rng.sample(wrong_ones, 3)
                return "M", f"Which of the following statements about {about} is correct?", s, bad, \
                    f"{_dot(s)} The others are wrong. " + " ".join(f'"{b}": {fix[b]}' for b in bad)
            return "M", f"Which of the following statements about {about} is INCORRECT?", s, rng.sample(true, 3), \
                f"The wrong statement is: {_dot(s)} {fix[s]}"

        return Concept(f"{about}|{s}", unit, topic, "MH", build)

    return [*(concept(s, True) for s in true), *(concept(s, False) for s in wrong_ones)]


def _single(unit, topic, level, text, correct, wrong, why) -> Concept:
    return Concept(text, unit, topic, level, lambda rng, want: (level, text, correct, list(wrong), why))


# ---------------------------------------------------------------- questions with numbers

BIO, GEN = "Biochemistry and Molecular Biology", "Mendel's laws of inheritance"
DNA = "DNA and RNA"
PEA = [("round seeds", "wrinkled seeds"), ("yellow seeds", "green seeds"), ("violet flowers", "white flowers"),
       ("inflated pods", "constricted pods"), ("green pods", "yellow pods"), ("axial flowers", "terminal flowers"),
       ("tall stem", "dwarf stem")]
GERM = {
    "ectoderm": ["brain", "epidermis of the skin", "lens of the eye", "spinal cord", "enamel of teeth", "hair"],
    "mesoderm": ["heart", "kidney", "skeletal muscle", "blood", "notochord", "dermis of the skin"],
    "endoderm": ["liver", "pancreas", "lining of the lungs", "thyroid gland", "lining of the intestine"],
}


def _near(rng, right, *candidates):
    """Three different wrong numbers, the usual mistakes first."""
    out = []
    for c in candidates:
        if c != right and c > 0 and c not in out:
            out.append(c)
    step = 1
    while len(out) < 3:
        c = right + step * max(1, round(abs(right) * 0.25))
        if c not in out and c != right:
            out.append(c)
        step += 1
    return out[:3]


def _n(v) -> str:
    return f"{v:,.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"{v:,}"


def _numeric() -> list[Concept]:
    found = []

    def add(unit, topic, key, level):
        def wrap(fn):
            def build(rng, want):
                text, right, wrong, why = fn(rng)
                show = (lambda v: v) if isinstance(right, str) else _n
                unit_text = ""
                if isinstance(right, tuple):
                    right, unit_text = right
                    show = lambda v: f"{_n(v)} {unit_text}"  # noqa: E731
                if not isinstance(right, str):
                    wrong = _near(rng, right, *wrong)
                return level, text, show(right), [show(w) for w in wrong], why
            found.append(Concept(f"calc:{key}", unit, topic, level, build))
            return fn
        return wrap

    @add("Genetics", GEN, "gametes", "M")
    def _(rng):
        n = rng.randint(2, 4)
        genes = "".join(rng.choice([a + a.lower(), a + a, a.lower() * 2]) if i >= n else a + a.lower()
                        for i, a in enumerate("ABCDE"))
        return (f"How many types of gametes are formed by an individual of genotype {genes} (genes assort independently)?",
                2 ** n, [2 * n, 2 ** 5, 3 ** n, n], f"Only {n} gene pairs are heterozygous, so the number is 2^{n} = {2 ** n}.")

    @add("Genetics", GEN, "f2-count", "M")
    def _(rng):
        total = rng.choice([400, 800, 1200, 1600, 2000])
        want, part, what = rng.choice([("dwarf", 1, "recessive"), ("tall", 3, "dominant")])
        return (f"A pure tall pea plant is crossed with a dwarf one and the F1 is selfed. Out of {total} F2 plants, "
                f"how many are expected to be {want}?", total * part // 4,
                [total * (4 - part) // 4, total // 2, total // 16], f"The F2 ratio is 3 tall : 1 dwarf, so {part}/4 of {total} show the {what} character.")

    @add("Genetics", GEN, "f2-double-recessive", "H")
    def _(rng):
        total = rng.choice([160, 320, 480, 800, 1600])
        kind, part = rng.choice([("wrinkled and green (both recessive)", 1), ("round and yellow (both dominant)", 9),
                                 ("round and green", 3)])
        return (f"In a dihybrid cross of round yellow and wrinkled green peas, how many of {total} F2 seeds are expected to be {kind}?",
                total * part // 16, [total * 3 // 16, total * 9 // 16, total // 16, total // 4],
                f"The F2 ratio is 9 : 3 : 3 : 1, so {part}/16 of {total} = {total * part // 16}.")

    @add("Genetics", GEN, "test-cross-count", "M")
    def _(rng):
        total = rng.choice([80, 120, 200, 240, 400])
        return (f"A heterozygous tall pea plant (Tt) is test crossed. Out of {total} offspring, how many are expected to be dwarf?",
                total // 2, [total // 4, total * 3 // 4, total], "Tt x tt gives tall and dwarf in the ratio 1 : 1.")

    @add("Genetics", GEN, "pea-dominant", "E")
    def _(rng):
        pick = rng.sample(PEA, 4)
        return ("Which of these is a DOMINANT character in Mendel's pea plants?", pick[0][0], [p[1] for p in pick[1:]],
                f"{_cap(pick[0][0])} are dominant over {pick[0][1]}." if not pick[0][0].endswith("stem") else "Tall is dominant over dwarf.")

    @add("Genetics", GEN, "pea-recessive", "E")
    def _(rng):
        pick = rng.sample(PEA, 4)
        return ("Which of these is a RECESSIVE character in Mendel's pea plants?", pick[0][1], [p[0] for p in pick[1:]],
                f"{_cap(pick[0][1])} are recessive to {pick[0][0]}." if not pick[0][0].endswith("stem") else "Dwarf is recessive to tall.")

    @add("Genetics", GEN, "f2-genotypes", "H")
    def _(rng):
        n = rng.randint(2, 3)
        name = {2: "dihybrid", 3: "trihybrid"}[n]
        return (f"How many different genotypes are possible in the F2 generation of a {name} cross?", 3 ** n,
                [2 ** n, 4 ** n, 2 * n], f"Each gene gives 3 genotypes, so {n} genes give 3^{n} = {3 ** n}.")

    @add("Ecology", "Food chain, food web and trophic levels", "ten-percent", "M")
    def _(rng):
        start = rng.choice([10000, 20000, 40000, 50000, 80000])
        level, name = rng.choice([(1, "primary consumers"), (2, "secondary consumers"), (3, "tertiary consumers")])
        right = start // 10 ** level
        return (f"If the producers of a food chain hold {_n(start)} J of energy, about how much is available to the {name}?",
                (right, "J"), [right * 10, max(1, right // 10), start // 2], f"About 10 per cent passes on at each step: {_n(start)} J becomes {_n(right)} J after {level} step{'s' if level > 1 else ''}.")

    @add("Ecology", "Food chain, food web and trophic levels", "npp", "M")
    def _(rng):
        g, r = rng.choice([800, 1000, 1200, 1500]), rng.choice([200, 300, 400])
        return (f"The gross primary productivity of a grassland is {_n(g)} units and the respiration of its plants is {r} units. Its net primary productivity is:",
                (g - r, "units"), [g + r, g, r], "Net primary productivity = gross primary productivity - respiration.")

    @add(BIO, DNA, "chargaff", "M")
    def _(rng):
        a = rng.choice([15, 18, 20, 22, 28, 30, 32])
        return (f"A double-stranded DNA contains {a} per cent adenine. Its cytosine content is:", (50 - a, "per cent"),
                [a, 100 - 2 * a, 50 + a], f"A = T = {a}%, so G + C = {100 - 2 * a}% and C = {50 - a}% (Chargaff's rule).")

    @add(BIO, DNA, "dna-length", "H")
    def _(rng):
        bp = rng.choice([100, 200, 500, 1000, 2000])
        return (f"The length of a B-DNA molecule with {_n(bp)} base pairs is about:", (round(bp * 0.34, 1), "nm"),
                [round(bp * 3.4, 1), round(bp * 0.034, 2), round(bp * 0.68, 1)], f"Neighbouring base pairs are 0.34 nm apart: {bp} x 0.34 = {_n(round(bp * 0.34, 1))} nm.")

    @add(BIO, DNA, "amino-acids-from-mrna", "M")
    def _(rng):
        aa = rng.choice([50, 80, 100, 120, 150, 200])
        nt = (aa + 1) * 3
        return (f"The coding region of an mRNA, from the start codon to the stop codon (both included), has {nt} nucleotides. "
                "How many amino acids will the new polypeptide have?", aa, [aa + 1, nt, nt // 2],
                f"{nt} / 3 = {aa + 1} codons; the stop codon does not code for an amino acid, so {aa} remain.")

    @add(BIO, "Proteins", "peptide-bonds", "E")
    def _(rng):
        n = rng.choice([10, 21, 30, 51, 100, 124])
        return (f"How many peptide bonds are present in a single linear polypeptide of {n} amino acids?", n - 1, [n, n + 1, n // 2],
                f"A linear chain of n amino acids has n - 1 peptide bonds: {n} - 1 = {n - 1}.")

    @add(BIO, "Proteins", "possible-peptides", "H")
    def _(rng):
        n = rng.choice([5, 10, 50, 200])
        return (f"Using the 20 common amino acids, how many different sequences are possible for a chain of {n} amino acids?",
                f"20^{n}", [f"{n}^20", f"20 x {n}", f"2^{n}"], f"Each of the {n} positions can hold any of 20 amino acids, giving 20^{n}.")

    @add(BIO, DNA, "hydrogen-bonds", "H")
    def _(rng):
        at, gc = rng.choice([4, 6, 10, 12]), rng.choice([3, 5, 8, 10])
        return (f"How many hydrogen bonds hold together a DNA fragment with {at} A-T pairs and {gc} G-C pairs?", 2 * at + 3 * gc,
                [3 * at + 2 * gc, 2 * (at + gc), 3 * (at + gc)], f"A-T has 2 and G-C has 3 hydrogen bonds: 2 x {at} + 3 x {gc} = {2 * at + 3 * gc}.")

    @add(BIO, "Enzymes", "km", "H")
    def _(rng):
        vmax, km = rng.choice([40, 60, 80, 100]), rng.choice([2, 4, 5, 8])
        return (f"An enzyme has a Vmax of {vmax} units. It works at {vmax // 2} units when the substrate concentration is {km} mM. Its Km is:",
                (km, "mM"), [km * 2, km / 2, vmax // 2], "Km is the substrate concentration at which the velocity is half of Vmax.")

    @add(BIO, DNA, "transcript", "H")
    def _(rng):
        dna = "".join(rng.choice("ATGC") for _ in range(3)) + rng.choice(["AT", "TA", "GA"])
        rna = dna.translate(str.maketrans("ATGC", "UACG"))
        wrong = [dna.replace("T", "U"), dna.translate(str.maketrans("ATGC", "TACG")), rna.translate(str.maketrans("GC", "CG"))]
        wrong = [w for w in dict.fromkeys(wrong) if w != rna]
        while len(wrong) < 3:
            w = "".join(rng.choice("AUGC") for _ in range(5))
            if w != rna and w not in wrong:
                wrong.append(w)
        return (f"The template strand of DNA reads 3'-{dna}-5'. The mRNA made from it is:", f"5'-{rna}-3'",
                [f"5'-{w}-3'" for w in wrong[:3]], "In mRNA, A pairs with T, U with A, G with C and C with G of the template.")

    @add("Cytology", "Cell division", "meiosis-chromosomes", "M")
    def _(rng):
        n2, animal = rng.choice([(46, "man"), (26, "frog"), (8, "fruit fly"), (14, "garden pea"), (20, "maize")])
        what, right, why = rng.choice([
            ("bivalents at metaphase I", n2 // 2, "each bivalent is a pair of homologous chromosomes"),
            ("chromosomes in each gamete", n2 // 2, "meiosis halves the chromosome number"),
            ("chromatids at metaphase of mitosis", n2 * 2, "each chromosome has two chromatids at metaphase")])
        return (f"The diploid chromosome number of the {animal} is {n2}. The number of {what} is:".replace("the man", "man").replace("the maize", "maize"), right,
                [n2, n2 * 2, n2 // 2, n2 * 4], f"2n = {n2}, and {why}, so the answer is {right}.")

    @add("Cytology", "Cell division", "mitosis-count", "M")
    def _(rng):
        k = rng.randint(3, 7)
        return (f"How many cells are formed from one cell after {k} rounds of mitosis?", 2 ** k, [2 * k, 2 ** (k - 1), 2 ** (k + 1)],
                f"Each round doubles the number: 2^{k} = {2 ** k}.")

    @add("Embryology", "Gametes and fertilization", "sperm-count", "M")
    def _(rng):
        n = rng.choice([20, 25, 50, 75, 100, 200])
        cell, times = rng.choice([("primary spermatocytes", 4), ("secondary spermatocytes", 2), ("spermatids", 1)])
        return (f"How many sperms are formed from {n} {cell}?", n * times, [n * 4, n * 2, n, n * 8],
                f"Each of these cells gives {times} sperm{'s' if times > 1 else ''}, so {n} x {times} = {n * times}.")

    @add("Embryology", "Gametes and fertilization", "ova-count", "E")
    def _(rng):
        n = rng.choice([10, 20, 25, 50, 100])
        return (f"How many functional ova are formed from {n} primary oocytes?", n, [n * 4, n * 2, n // 2],
                "One primary oocyte gives only one ovum; the other cells are polar bodies.")

    @add("Embryology", "Cleavage and development of frog", "cleavage-count", "E")
    def _(rng):
        k = rng.choice([3, 4, 5, 6])
        word = {3: "third", 4: "fourth", 5: "fifth", 6: "sixth"}[k]
        return (f"How many blastomeres are present after the {word} cleavage of a frog's egg, if all cells divide together?", 2 ** k,
                [2 * k, 2 ** (k - 1), 2 ** (k + 1)], f"The number doubles at each cleavage: 2^{k} = {2 ** k}.")

    for layer, organs in GERM.items():
        @add("Embryology", "Cleavage and development of frog", f"germ-{layer}", "M")
        def _(rng, layer=layer, organs=organs):
            other = [o for name, group in GERM.items() if name != layer for o in group]
            organ = rng.choice(organs)
            return (f"Which of the following is derived from the {layer}?", organ, rng.sample(other, 3),
                    f"{_cap(organ)} develops from the {layer}." if not organ.endswith("s") else f"{_cap(organ)} forms from the {layer}.")

    @add("Physiology", "Heart and blood", "cardiac-output", "M")
    def _(rng):
        sv, hr = rng.choice([60, 70, 75, 80]), rng.choice([60, 70, 72, 80])
        return (f"If the stroke volume is {sv} ml and the heart rate is {hr} per minute, the cardiac output is:", (sv * hr, "ml per minute"),
                [sv + hr, sv * hr // 2, sv * hr * 2], f"Cardiac output = stroke volume x heart rate = {sv} x {hr} = {_n(sv * hr)} ml per minute.")

    @add("Physiology", "Respiration", "vital-capacity", "M")
    def _(rng):
        tv, irv, erv, rv = 500, rng.choice([2500, 2800, 3000]), rng.choice([1000, 1100]), 1200
        if rng.random() < 0.5:
            return (f"Tidal volume = {tv} ml, inspiratory reserve = {irv} ml, expiratory reserve = {erv} ml and residual volume = {rv} ml. The vital capacity is:",
                    (tv + irv + erv, "ml"), [tv + irv + erv + rv, tv + irv, erv + rv], "Vital capacity = tidal volume + inspiratory reserve + expiratory reserve. Residual volume is left out.")
        vc = tv + irv + erv
        return (f"If the vital capacity is {_n(vc)} ml and the residual volume is {_n(rv)} ml, the total lung capacity is:", (vc + rv, "ml"),
                [vc - rv, vc, vc + tv], "Total lung capacity = vital capacity + residual volume.")

    @add("Physiology", "Respiration", "minute-volume", "E")
    def _(rng):
        tv, rate = rng.choice([400, 450, 500]), rng.choice([12, 14, 15, 16, 18])
        return (f"A person breathes {rate} times a minute with a tidal volume of {tv} ml. The air breathed per minute is:", (tv * rate, "ml"),
                [tv + rate, tv * rate * 2, tv * rate // 2], f"Minute volume = tidal volume x rate = {tv} x {rate} = {_n(tv * rate)} ml.")

    return found


# --------------------------------------------------------------------------- loading

def _parse(text: str) -> list[Concept]:
    concepts, head, rows, extra, true, false = [], None, [], [], [], []

    def close():
        nonlocal head, rows, extra, true, false
        if head and head[0] == "@":
            concepts.extend(_table(*head[1], rows, extra))
        elif head:
            concepts.extend(_statements(*head[1], true, false))
        head, rows, extra, true, false = None, [], [], [], []

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        kind, rest = line[0], line[1:]
        if kind in "@#":
            close()
            head = (kind, rest.split("|"))
        elif kind == "=":
            close()
            unit, topic, level, question, right, a, b, c, why = rest.split("|")
            concepts.append(_single(unit, topic, level, question, right, (a, b, c), why))
        elif kind == "!":
            extra.append(rest)
        elif kind == "+":
            true.append(rest.strip())
        elif kind == "-":
            statement, why = rest.split(" ~ ")
            false.append((statement.strip(), why.strip()))
        else:
            x, y = line.split("|")
            rows.append((x, y))
    close()
    return concepts


@lru_cache(maxsize=1)
def load() -> tuple[Concept, ...]:
    concepts = [c for f in sorted(BANK_DIR.glob("*.txt")) for c in _parse(f.read_text(encoding="utf-8"))] + _numeric()
    keys = [c.key for c in concepts]
    if len(keys) != len(set(keys)):
        raise ValueError(f"Repeated facts in the bank: {[k for k in set(keys) if keys.count(k) > 1]}")
    return tuple(concepts)


# ------------------------------------------------------------------------- daily test

# Questions per chapter in a 100-question test. It follows the last SSB Lab Assistant Zoology
# paper, with at least two questions from every chapter so that nothing in the syllabus is left out.
BLUEPRINT = {
    "Protozoa": 2, "Porifera": 2, "Coelenterata": 2, "Platyhelminthes": 2, "Nemathelminthes": 2, "Annelida": 2,
    "Arthropoda": 2, "Mollusca": 2, "Echinodermata": 2, "Chordata": 10, "Cytology": 8, "Genetics": 4, "Ecology": 7,
    "Biochemistry and Molecular Biology": 16, "Embryology": 7, "Immunology": 7, "Economic Zoology": 9, "Physiology": 9,
    "Endocrinology": 5,
}
# How many questions each topic had in the five past papers that were analysed (Lab Assistant 2024, PGT 2023,
# Lecturers 2021, 2018 and 2016). Topics asked more often get more of their chapter's questions.
TOPIC_WEIGHT = {
    "Protochordates and cyclostomes": 11, "Fishes": 9, "Amphibia and Reptilia": 11, "Aves and Mammalia": 15,
    "Cell types and organelles": 30, "Cell division": 14,
    "Ecosystem and its components": 13, "Food chain, food web and trophic levels": 3, "Light and temperature": 5,
    "Proteins": 19, "Carbohydrates": 12, "Lipids": 4, "Enzymes": 8, "DNA and RNA": 23,
    "Gametes and fertilization": 11, "Cleavage and development of frog": 18,
    "Antigens and antibodies": 31, "Antigen-antibody reaction": 2,
    "Fish and prawn culture": 12, "Apiculture": 6, "Sericulture": 4,
    "Digestion": 6, "Respiration": 9, "Heart and blood": 12, "Kidney": 5, "Brain": 10,
    "Pituitary": 6, "Adrenal": 5, "Thyroid": 3, "Pancreas": 1, "Hormones: general": 8,
}
LEAST_WEIGHT = 5  # so that topics asked rarely in the past are still practised
LEVEL_MIX = {"E": 0.30, "M": 0.45, "H": 0.25}
MIN_ANSWERED = 4  # fewer questions than this say little about a chapter


def plan_counts(mastery: dict[str, tuple[int, float]] | None = None) -> dict[str, int]:
    """Questions per chapter: the blueprint, moved a little towards the weak chapters.

    mastery: chapter -> (questions seen, per cent correct)
    """
    counts = dict(BLUEPRINT)
    known = {u: m for u, (n, m) in (mastery or {}).items() if u in counts and n >= MIN_ANSWERED}
    weak = sorted((u for u in known if known[u] < 60), key=lambda u: (known[u], -BLUEPRINT[u]))[:6]
    for u in weak:
        extra = 2 if known[u] < 40 else 1
        donors = sorted((d for d in counts if d not in weak and counts[d] >= 5 and counts[d] > BLUEPRINT[d] - 3),
                        key=lambda d: (-known.get(d, 60), -counts[d]))
        for d in donors[:extra]:
            counts[d] -= 1
            counts[u] += 1
    return counts


def compose(rng: random.Random, counts: dict[str, int], seen: dict[str, int], retry: set[str] = frozenset(),
            recent_texts: set[str] = frozenset()) -> list[dict]:
    """Pick and write the questions.

    seen: concept -> how many tests ago it was last asked (1 = the latest test)
    retry: concepts answered wrongly before; a few of them come back in a new form
    """
    by_unit: dict[str, list[Concept]] = {}
    for c in load():
        by_unit.setdefault(c.unit, []).append(c)

    total = sum(counts.values())
    left = {k: round(v * total) for k, v in LEVEL_MIX.items()}
    questions = []
    for unit, wanted in counts.items():
        pool = by_unit[unit][:]
        rng.shuffle(pool)
        # wrong answers from earlier tests (not the last one) first, then facts never asked, then the oldest
        due = [c for c in pool if c.key in retry and seen.get(c.key, 0) >= 2][: max(1, wanted // 4)]
        fresh = [c for c in pool if c.key not in seen and c not in due]
        old = sorted((c for c in pool if c.key in seen and c not in due), key=lambda c: -seen[c.key])
        chosen, topics = due[:wanted], {}
        for group in (fresh, old):
            while group and len(chosen) < wanted:  # spread the questions over the topics of the chapter
                if group is fresh:
                    group.sort(key=lambda c: (topics.get(c.topic, 0) + 1) / max(LEAST_WEIGHT, TOPIC_WEIGHT.get(c.topic, 0)))
                c = group.pop(0)
                topics[c.topic] = topics.get(c.topic, 0) + 1
                chosen.append(c)
        for c in chosen:
            options = [lv for lv in c.levels if left.get(lv, 0) > 0] or list(c.levels)
            level = max(options, key=lambda lv: (left.get(lv, 0) / LEVEL_MIX[lv], rng.random()))
            q = c.make(rng, level)
            for _ in range(8):  # the same fact, but never the same question again
                if q["text"] + q["options"][LETTERS.index(q["correct_option"])] not in recent_texts:
                    break
                q = c.make(rng, "")
            left[q["difficulty"]] = left.get(q["difficulty"], 0) - 1
            questions.append(q)
    return questions
