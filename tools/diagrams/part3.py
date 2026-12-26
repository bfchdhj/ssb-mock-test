"""Cytology, Genetics, Ecology, Biochemistry, Embryology."""
from random import Random

from kit import *

rnd = Random(7)
blob = lambda cx, cy, r, n=14, j=.06, ry=None: [pt(cx, cy, r * (1 + rnd.uniform(-j, j)), 360 * i / n, (ry or r) * (1 + rnd.uniform(-j, j))) for i in range(n)]


def mito(cx, cy, k=1, rot=0):
    g = E(0, 0, 34, 17, "#f6b48f", sw=2) + E(0, 0, 29, 12.5, "#fde3d2", sw=1.3)
    g += "".join(P(f"M{-22 + i * 9} {(-1) ** i * -10}L{-20 + i * 9} {(-1) ** i * 5}", s="#c9653a", sw=3, x='stroke-linecap="round"') for i in range(6))
    return G(g, cx, cy, k, rot)


# ── animal cell ──
cell = blob(210, 200, 196, 16, .03, 186)
art = [P(spline(cell), "#fdf2dc", sw=3.2), E(196, 196, 70, 66, "#cdbcf0", sw=2.6), E(196, 196, 64, 60, "#e4daf8", s="#7a5fc0", sw=1.4), E(208, 186, 20, fill="#7a5fc0", sw=1.8)]
art += [P(spline(blob(196 + a, 196 + b, 12, 7, .5), False), s="#9b86d6", sw=2.4) for a, b in ((-34, -16), (-22, 30), (24, 34), (-6, -40), (40, 6))]
art += [E(*pt(196, 196, 67, a, 63), 3.6, fill="#fff", sw=1.2) for a in range(10, 360, 30)]
for k in range(3):
    d = spline([pt(196, 196, 88 + k * 17, a, 84 + k * 16) for a in range(120, 251, 13)], False)
    art += [P(d, s=INK, sw=9, x='stroke-linecap="round"'), P(d, s="#a8cdf4", sw=6, x='stroke-linecap="round"')]
    art += [E(*pt(196, 196, 88 + k * 17 + s * 6.5, a, 84 + k * 16 + s * 6.5), 2.3, fill=RED, s="none") for a in range(122, 250, 8) for s in (-1, 1)]
for k in range(3):
    d = spline([(160 + k * 7 + i * 13, 318 + k * 15 + (7 if i % 2 else -5)) for i in range(7)], False)
    art += [P(d, s=INK, sw=9, x='stroke-linecap="round"'), P(d, s="#dcecfb", sw=6, x='stroke-linecap="round"')]
for k in range(5):
    d = f"M{292 + k * 9} {216 + k * 5}Q{330 + k * 5} {238 + k * 3} {318 + k * 9} {284 - k * 3}"
    art += [P(d, s=INK, sw=8, x='stroke-linecap="round"'), P(d, s="#ffd666", sw=5, x='stroke-linecap="round"')]
art += [E(X, y, 5, fill="#ffd666", sw=1.4) for X, y in ((352, 214), (364, 228), (290, 206), (366, 290), (322, 300))]
art += [mito(290, 96, 1, 35), mito(118, 70, .95, -28), mito(268, 338, .9, 14), mito(352, 168, .8, 70), *(E(X, y, 13, fill="#e98b84", sw=1.8) + "".join(E(X + a, y + b, 2, fill="#7d2f3a", s="none") for a, b in ((-4, -3), (4, 2), (-2, 5), (4, -5))) for X, y in ((328, 124), (96, 330))),
        E(232, 74, 9, fill="#a9cf8a", sw=1.7), E(70, 128, 9, fill="#a9cf8a", sw=1.7), R(218, 100, 24, 9, "#f0c36a", 2, sw=1.6, rot=12), R(247, 90, 9, 24, "#f0c36a", 2, sw=1.6, rot=12), *(E(rnd.uniform(140, 290), rnd.uniform(32, 60), 2.2, fill=RED, s="none") for _ in range(16))]
add("Cytology", "animal-cell", "Animal cell under the electron microscope",
    "A eukaryotic cell. It has a true nucleus and many organelles with membranes.",
    420, 400, art, [
        ("Peroxisome", "Has catalase and oxidase enzymes. It breaks down hydrogen peroxide.", 70, 128),
        ("Rough ER", "Endoplasmic reticulum with ribosomes. It makes proteins that are sent out or put in membranes.", 74, 214),
        ("Nuclear envelope", "Two membranes with pores round the nucleus.", 131, 214),
        ("Chromatin", "DNA with histone proteins. It becomes chromosomes in cell division.", 170, 226),
        ("Smooth ER", "Has no ribosomes. It makes lipids and steroids and removes poisons.", 176, 332),
        ("Lysosome", "A bag of digestive enzymes, called the suicide bag of the cell.", 96, 330),
        ("Free ribosomes", "Small particles of RNA and protein without a membrane. They make proteins.", 200, 44, "L"),
        ("Centrioles", "Two short rods at right angles, near the nucleus. They form the spindle poles.", 250, 102),
        ("Mitochondrion", "The power house of the cell. It makes ATP by aerobic respiration.", 304, 104),
        ("Nucleolus", "A dense round body in the nucleus. It makes ribosomal RNA.", 214, 184),
        ("Golgi body", "A pile of flat sacs. It changes, packs and sends out proteins, and makes lysosomes.", 330, 246),
        ("Secretory vesicle", "A small bubble that carries material from the Golgi body to the cell membrane.", 366, 290),
        ("Plasma membrane", "The thin living boundary. It controls what enters and leaves.", 396, 226),
        ("Cytoplasm", "The jelly in which the organelles lie.", 336, 322),
    ])

# ── bacterium ──
art = []
for X in range(110, 340, 22):
    art += [L(X, 74, X - 4, 48, "#7c6a48", 1.8), L(X, 206, X + 4, 232, "#7c6a48", 1.8)]
art += [P("M352 140C380 110 392 170 414 140C430 118 440 160 458 144", s="#7c6a48", sw=4), R(66, 62, 298, 156, "#fbe3c0", 78, sw=2), R(80, 76, 270, 128, "#c5a3dc", 64, sw=2.2), R(91, 87, 248, 106, "#fdf6e6", 53, s="#c9653a", sw=3)]
art += [P(spline([(150, 132), (180, 108), (206, 140), (232, 112), (262, 128), (244, 158), (214, 150), (196, 172), (168, 154), (182, 134), (222, 128), (250, 146), (206, 162), (160, 150)]), s="#3f6fd1", sw=3.2), E(292, 164, 13, 9, sw=3, s="#3f6fd1"),
        *(E(rnd.uniform(108, 322), y, 2.8, fill=RED, s="none") for y in list(range(98, 112, 2)) * 2 + list(range(174, 188, 2)) * 3), P("M284 88C276 112 306 116 296 96C290 108 312 108 306 88", "#fdf6e6", s="#c9653a", sw=2.4)]
add("Cytology", "prokaryotic-cell", "Prokaryotic cell (bacterium)",
    "A small simple cell, about 1 to 5 micrometres long. It has no true nucleus and no organelles with membranes.",
    460, 250, art, [
        ("Pili", "Short stiff threads for holding on to surfaces and for passing DNA to another cell.", 127, 58),
        ("Capsule", "A slimy outer coat. It protects the cell from drying and from white blood cells.", 72, 130),
        ("Cell wall", "Made of peptidoglycan (murein). It gives shape and strength.", 85, 158),
        ("Plasma membrane", "Lies inside the wall. It controls entry and exit, and respiration takes place on it.", 100, 172),
        ("Nucleoid", "The region with one circular DNA molecule. There is no nuclear membrane.", 176, 122, "L"),
        ("Mesosome", "An infolding of the membrane in older books. It is now thought to be an effect of fixing the cell.", 298, 104),
        ("Flagellum", "A long thread made of flagellin. It rotates and moves the cell.", 440, 134),
        ("Plasmid", "A small extra ring of DNA. It often has genes for drug resistance.", 304, 164),
        ("Ribosomes", "70S type (50S + 30S). They make proteins.", 262, 182),
    ])

# ── mitochondrion ──
inner = [(52, 130), (60, 92), (92, 72), (104, 74), (106, 170), (122, 172), (124, 66), (158, 58), (162, 158), (178, 160), (180, 54), (220, 52), (224, 160), (240, 160), (242, 54), (280, 60), (284, 166), (300, 166), (302, 68), (330, 78), (356, 104), (364, 134), (354, 172), (330, 198), (330, 104), (314, 104), (314, 206), (270, 216), (268, 104), (256, 104), (254, 220), (210, 222), (208, 100), (194, 100), (192, 222), (150, 214), (148, 104), (136, 104), (134, 208), (98, 196), (64, 168)]
art = [E(208, 136, 190, 112, "#f0a27c", sw=3), P(spline(inner, True, .1), "#fdeedd", s=INK, sw=2.6)]
art += [E(X + s * 6, y, 2.8, fill=RED, s="none") for X, ys in ((114, range(88, 168, 14)), (170, range(76, 156, 14)), (232, range(76, 156, 14)), (292, range(88, 160, 14))) for y in ys for s in (0,)][:0]
for xx, (a, b) in ((101, (86, 160)), (127, (84, 160)), (157, (80, 150)), (183, (76, 150)), (219, (76, 150)), (245, (76, 150)), (279, (84, 156)), (305, (84, 156))):
    s = -1 if xx in (101, 157, 219, 279) else 1
    art += [L(xx, y, xx + s * 4, y, INK, 1.2) + E(xx + s * 6, y, 2.8, fill=RED, s="none") for y in range(a, b, 13)]
art += [E(82, 124, 13, 9, s=DEEP, sw=2.6), *(E(X, y, 3, fill="#7a5fc0", s="none") for X, y in ((78, 150), (88, 158), (346, 128), (350, 150), (342, 170), (74, 100), (202, 190), (262, 196)))]
add("Cytology", "mitochondrion", "Mitochondrion (cut open)",
    "The power house of the cell. It has two membranes, its own DNA and its own 70S-type ribosomes.",
    416, 262, art, [
        ("Outer membrane", "Smooth, with porin proteins that let small molecules pass.", 44, 78),
        ("Mitochondrial DNA", "A small circular DNA. The mitochondrion makes some of its own proteins.", 82, 128),
        ("Matrix", "The inner fluid with enzymes. The Krebs cycle takes place here.", 82, 178),
        ("Crista", "A fold of the inner membrane. Folds give more surface for making ATP.", 170, 120, "L"),
        ("Inner membrane", "Folded and very selective. It carries the electron transport chain.", 330, 78),
        ("F1 particles (oxysomes)", "Small knobs on the inner membrane, facing the matrix. They are ATP synthase and make ATP.", 311, 110),
        ("Ribosomes", "Make some of the proteins of the mitochondrion.", 346, 128),
        ("Intermembrane space", "The narrow space between the two membranes. Protons collect here.", 372, 176),
    ])

# ── plasma membrane ──
art = [R(0, 0, 440, 86, "#e8f3fd", s="none"), R(0, 214, 440, 72, "#fdf2dc", s="none")]
skip = [(70, 34), (212, 40), (356, 26)]
for i in range(27):
    X = 9 + i * 16.4
    if any(abs(X - a) < b for a, b in skip):
        continue
    art += [L(X - 3, 104, X - 4, 142, "#c79a3a", 1.8), L(X + 3, 104, X + 4, 142, "#c79a3a", 1.8), L(X - 3, 196, X - 4, 158, "#c79a3a", 1.8), L(X + 3, 196, X + 4, 158, "#c79a3a", 1.8), E(X, 98, 7.4, fill="#8fb4ec", sw=1.6), E(X, 202, 7.4, fill="#8fb4ec", sw=1.6)]
art += [P("M42 104C38 78 100 78 98 104L96 196C100 222 40 222 44 196Z", "#e98b84"), P("M182 100C176 76 206 72 204 98L202 200C206 226 178 226 182 200Z", "#a9cf8a"), P("M242 100C248 76 218 72 220 98L222 200C218 226 246 226 242 200Z", "#a9cf8a"),
        P("M334 108C326 80 384 78 380 106C376 130 382 150 378 196C384 222 330 222 336 196C342 160 332 130 334 108Z", "#cdbcf0"), E(292, 216, 24, 14, "#f6a15b"), ARR(212, 44, 212, 240, DEEP, 2.4),
        P("M356 84L356 62M356 62L342 44M356 62L372 42", s="#4f8a48", sw=2.4), *(E(X, y, 6, fill="#7fc46f", sw=1.4) for X, y in ((356, 62), (342, 44), (372, 42), (334, 30), (380, 28))),
        P("M136 98L136 78L124 62M136 78L148 60", s="#4f8a48", sw=2.4), *(E(X, y, 5, fill="#ffd666", sw=1.4) for X, y in ((136, 78), (124, 62), (148, 60))), *(P(f"M{X} 112l8 6v10l-8 6l-8 -6v-10Z", "#ffd666", sw=1.5) for X in (124, 272)),
        cap(44, 18, "Outside", 13), cap(40, 280, "Inside", 13)]
add("Cytology", "plasma-membrane", "Plasma membrane: fluid mosaic model",
    "Proposed by Singer and Nicolson in 1972. Proteins float in a double layer of phospholipids like icebergs in a sea.",
    440, 286, art, [
        ("Integral protein", "Goes right through the membrane and cannot be removed easily.", 60, 150),
        ("Glycolipid", "A lipid with a sugar chain. It helps cells to know each other.", 130, 70),
        ("Phospholipid heads", "Hydrophilic (water-loving) heads face the water on both sides.", 25, 202),
        ("Fatty acid tails", "Hydrophobic (water-fearing) tails face inwards, away from water.", 160, 150, "L"),
        ("Glycoprotein", "A protein with a sugar chain. It works as a receptor and marker.", 356, 74),
        ("Channel protein", "Has a water-filled pore through which ions pass.", 230, 140),
        ("Cholesterol", "Lies between the lipids of animal cells and keeps the membrane steady.", 272, 124),
        ("Peripheral protein", "Lies on the surface and can be removed easily.", 300, 218),
    ])

# ── division ──
def chrom(X, y, col, k=1, rot=0, single=False):
    if single:
        return G(P("M-7 -14Q0 0 -7 14", s=INK, sw=6.5, x='stroke-linecap="round"') + P("M-7 -14Q0 0 -7 14", s=col, sw=4, x='stroke-linecap="round"'), X, y, k, rot)
    return G(P("M-7 -14Q0 0 -7 14M7 -14Q0 0 7 14", s=INK, sw=6.5, x='stroke-linecap="round"') + P("M-7 -14Q0 0 -7 14M7 -14Q0 0 7 14", s=col, sw=4, x='stroke-linecap="round"') + E(0, 0, 2.4, fill=INK, s="none"), X, y, k, rot)


A_, B_ = RED, DEEP
spin = lambda X, y, w, h=44, n=5: "".join(P(f"M{X - w} {y}Q{X} {y - h + i * h * 2 / (n - 1):.0f} {X + w} {y}", s="#b9bdd6", sw=1.3) for i in range(n)) + E(X - w, y, 3.5, fill=YEL, sw=1.2) + E(X + w, y, 3.5, fill=YEL, sw=1.2)
cl = lambda X, y, rx=62, ry=52: E(X, y, rx, ry, "#fdf2dc", sw=2.4)
art = [cl(76, 74), E(76, 74, 34, fill="#e4daf8", s="#7a5fc0"), P(spline(blob(76, 74, 20, 11, .5), False), s="#8a72c6", sw=2.2), E(86, 66, 6, fill="#7a5fc0", sw=1),
       cl(230, 74), E(230, 74, 38, s="#7a5fc0", sw=1.6, x='stroke-dasharray="6 5"'), chrom(214, 62, A_, .8, 20), chrom(246, 64, B_, .8, -30), chrom(218, 92, B_, .55, 70), chrom(246, 92, A_, .55, 10),
       cl(384, 74), spin(384, 74, 52), chrom(384, 42, A_, .75, 90), chrom(384, 62, B_, .75, 90), chrom(384, 84, A_, .5, 90), chrom(384, 104, B_, .5, 90),
       cl(76, 254, 68), spin(76, 254, 58)]
art[-2 - 0:] = [cl(76, 254, 68), spin(76, 254, 58)]
for s in (-1, 1):
    for y, col, k in ((230, A_, .75), (246, B_, .75), (262, A_, .5), (278, B_, .5)):
        art.append(G(P("M8 -13Q-8 0 8 13", s=INK, sw=6.5, x='stroke-linecap="round"') + P("M8 -13Q-8 0 8 13", s=col, sw=4, x='stroke-linecap="round"'), 76 + s * 30, y, k * .8, 0 if s < 0 else 180))
art += [P("M168 254C168 214 212 202 230 238C248 202 292 214 292 254C292 294 248 306 230 270C212 306 168 294 168 254Z", "#fdf2dc", sw=2.4)]
for s in (-1, 1):
    art += [E(230 + s * 33, 254, 21, fill="#e4daf8", s="#7a5fc0", sw=1.8), P(spline(blob(230 + s * 33, 254, 11, 8, .5), False), s="#8a72c6", sw=2)]
    art += [E(384 + s * 36, 254, 35, 42, "#fdf2dc", sw=2.4), E(384 + s * 36, 254, 18, fill="#e4daf8", s="#7a5fc0", sw=1.8), P(spline(blob(384 + s * 36, 254, 10, 8, .5), False), s="#8a72c6", sw=2)]
art += [ARR(142, 74, 164, 74), ARR(296, 74, 318, 74), P("M396 128C396 160 330 164 230 164C130 164 76 166 76 184", s=INK, x='stroke-dasharray="6 5"'), ARR(76, 180, 76, 198), ARR(146, 254, 164, 254), ARR(296, 254, 312, 254)]
art += [cap(X, y, t, 15) for X, y, t in ((76, 146, "Interphase"), (230, 146, "Prophase"), (334, 146, "Metaphase"), (76, 328, "Anaphase"), (230, 328, "Telophase"), (384, 328, "Cytokinesis"))]
add("Cytology", "mitosis", "Mitosis",
    "Equal division of body cells. One cell gives two daughter cells with the same number of chromosomes (here 2n = 4).",
    460, 338, art, [
        ("Interphase", "The resting-looking stage (G1, S, G2). DNA is copied in the S phase.", 20, 24, "I"),
        ("Prophase", "Chromosomes become short and thick, each with two chromatids. The nuclear membrane and nucleolus disappear and the spindle forms.", 174, 24, "I"),
        ("Metaphase", "Chromosomes lie in one line at the equator. This is the best stage for counting them.", 328, 24, "I"),
        ("Anaphase", "Centromeres split and the chromatids move to opposite poles. It is the shortest stage.", 20, 204, "I"),
        ("Telophase", "Chromosomes become thin again and a nuclear membrane forms round each set.", 174, 204, "I"),
        ("Cytokinesis", "The cytoplasm divides. In animal cells a furrow cuts in from outside.", 326, 204, "I"),
    ])

art = []
c2 = lambda X, y, r=44: E(X, y, r, fill="#fdf2dc", sw=2.4)


def mixed(X, y, main, tip, k, rot=0):
    return G(P("M-7 -14Q0 0 -7 14M7 -14Q0 0 7 14", s=INK, sw=6.5, x='stroke-linecap="round"') + P("M-7 -14Q0 0 -7 14M7 -14Q0 0 7 14", s=main, sw=4, x='stroke-linecap="round"') + P("M4 7L7 14", s=tip, sw=4.2, x='stroke-linecap="round"') + E(0, 0, 2.4, fill=INK, s="none"), X, y, k, rot)


art += [c2(80, 62, 50), chrom(66, 52, A_, 1), chrom(92, 52, B_, 1), P("M72 62L86 72M86 62L72 72", s=INK, sw=2), chrom(66, 88, A_, .5), chrom(92, 88, B_, .5),
        c2(230, 62, 50), spin(230, 62, 42), mixed(220, 46, A_, B_, .8, 0), mixed(242, 46, B_, A_, .8, 180), chrom(221, 84, A_, .5), chrom(240, 84, B_, .5),
        c2(380, 62, 50), spin(380, 62, 42), mixed(358, 50, A_, B_, .8), mixed(402, 50, B_, A_, .8, 180), chrom(360, 80, A_, .5), chrom(400, 80, B_, .5),
        ARR(134, 62, 174, 62), ARR(284, 62, 324, 62), P("M398 114C398 142 330 146 230 146", s=INK, x='stroke-dasharray="6 5"'), ARR(230, 146, 146, 166), ARR(230, 146, 314, 166)]
for X, a, b in ((130, A_, B_), (330, B_, A_)):
    art += [c2(X, 208, 40), spin(X, 208, 32, 34), mixed(X, 196, a, b, .75, 0 if a == A_ else 180), chrom(X, 224, a, .5), ARR(X - 14, 252, X - 42, 278), ARR(X + 14, 252, X + 42, 278)]
for X, a, b in ((70, A_, None), (184, A_, B_), (276, B_, None), (390, B_, A_)):
    art += [c2(X, 316, 32), chrom(X, 308, a, .75, 0, True), chrom(X + 6, 328, a, .5, 0, True)] + ([G(P("M-9 7L-7 14", s=b, sw=4.2, x='stroke-linecap="round"'), X, 308, .75)] if b else [])
art += [cap(80, 130, "Prophase I", 14), cap(230, 130, "Metaphase I", 14), cap(336, 130, "Anaphase I", 14), cap(230, 206, "Meiosis II", 14), cap(230, 366, "Four haploid cells (n)", 14)]
add("Cytology", "meiosis", "Meiosis",
    "Reduction division in the sex organs. One diploid cell gives four haploid cells that differ from each other (here 2n = 4).",
    460, 374, art, [
        ("Prophase I", "Homologous chromosomes pair (synapsis) and exchange parts (crossing over, in pachytene). Its stages are leptotene, zygotene, pachytene, diplotene and diakinesis.", 24, 18, "I"),
        ("Metaphase I", "The homologous pairs lie at the equator.", 174, 18, "I"),
        ("Anaphase I", "Whole chromosomes of each pair move apart. The chromosome number becomes half.", 442, 18, "I"),
        ("Second division", "Each of the two cells divides as in mitosis: the chromatids separate.", 84, 178, "I"),
        ("Four haploid cells", "They become gametes. Crossing over and free sorting make them different.", 30, 290, "I"),
    ])

# ── Genetics ──
def pea(X, y, col, wr=False, r=15):
    if not wr:
        return E(X, y, r, fill=col, sw=1.8)
    return P(spline([pt(X, y, r * (1 if i % 2 else .82), i * 360 / 14) for i in range(14)]), col, sw=1.8) + P(f"M{X - 6} {y - 4}q5 4 10 0M{X - 5} {y + 5}q5 -4 9 1", s=INK, sw=1.2)


tall = lambda X, y, h: P(f"M{X} {y}C{X - 5} {y - h * .4} {X + 5} {y - h * .7} {X} {y - h}", s="#4f8a48", sw=4) + "".join(E(X + s * 11, y - h * f, 10, 5.5, "#8fcf7e", sw=1.4, rot=-s * 25) for f in ([.25, .5, .75, .95] if h > 50 else [.4, .85]) for s in (-1, 1))
art = [tall(110, 78, 66), T(110, 98, "TT", 17), T(230, 62, "×", 28), tall(350, 78, 28), T(350, 98, "tt", 17), cap(40, 30, "Parents", 13),
       ARR(110, 104, 200, 136), ARR(350, 104, 260, 136), tall(230, 204, 62), T(230, 224, "Tt", 17)]
gx, gy, z = 150, 262, 70
art += [T(gx + z * .5, gy - 6, "T", 17, RED), T(gx + z * 1.5, gy - 6, "t", 17, DEEP), T(gx - 14, gy + z * .5 + 5, "T", 17, RED), T(gx - 14, gy + z * 1.5 + 5, "t", 17, DEEP)]
for i, g in enumerate(("TT", "Tt", "Tt", "tt")):
    X, y = gx + (i % 2) * z, gy + (i // 2) * z
    art += [R(X, y, z, z, "#e6f5df" if i < 3 else "#fff3c9", sw=1.8), tall(X + 24, y + 62, 46 if i < 3 else 20), T(X + 54, y + 20, g, 15)]
add("Genetics", "monohybrid-cross", "Monohybrid cross: tall and dwarf pea",
    "Mendel followed one character at a time in the garden pea. T = tall (dominant), t = dwarf (recessive).",
    460, 410, art, [
        ("Parents (P)", "A pure tall plant (TT) is crossed with a pure dwarf plant (tt).", 230, 24, "I"),
        ("F1 generation", "All plants are tall (Tt). Only the dominant character shows: the law of dominance.", 176, 176, "I"),
        ("Gametes of F1", "Each gamete gets only one of the two factors, T or t: the law of segregation (purity of gametes).", 120, 256, "I"),
        ("F2 generation", "Selfing of F1 gives 3 tall : 1 dwarf (phenotype) and 1 TT : 2 Tt : 1 tt (genotype).", 312, 296, "I"),
        ("Dwarf plant (tt)", "The recessive character comes back when both factors are recessive.", 312, 368, "I"),
    ], "Test cross: Tt × tt gives 1 tall : 1 dwarf.")

art = [pea(130, 34, YEL, r=18), T(130, 74, "RRYY", 15), T(230, 42, "×", 26), pea(330, 34, "#7fc46f", True, 18), T(330, 74, "rryy", 15), ARR(140, 82, 212, 106), ARR(320, 82, 248, 106), pea(230, 118, YEL, r=18), T(230, 156, "RrYy", 15)]
gm = ["RY", "Ry", "rY", "ry"]
z, gx, gy = 74, 110, 194
for i, g in enumerate(gm):
    art += [T(gx + z * (i + .5), gy - 7, g, 15, RED), T(gx - 18, gy + z * .72 * (i + .5) + 5, g, 15, DEEP)]
for i in range(4):
    for j in range(4):
        a, b = gm[i], gm[j]
        gt = "".join(sorted(a[0] + b[0])) + "".join(sorted(a[1] + b[1]))
        rr, yy = gt[:2] == "rr", gt[2:] == "yy"
        X, y = gx + j * z, gy + i * z * .72
        art += [R(X, y, z, z * .72, {(0, 0): "#fff8df", (1, 0): "#ffe9b0", (0, 1): "#e6f5df", (1, 1): "#cfe3f7"}[(rr, yy)], sw=1.5), pea(X + z / 2, y + 19, "#7fc46f" if yy else YEL, rr, 11), T(X + z / 2, y + 46, gt, 13)]
add("Genetics", "dihybrid-cross", "Dihybrid cross: seed shape and seed colour",
    "R = round, r = wrinkled, Y = yellow, y = green. Two characters are followed together.",
    460, 412, art, [
        ("Parents (P)", "Pure round yellow (RRYY) crossed with pure wrinkled green (rryy).", 90, 34, "I"),
        ("F1 generation", "All seeds are round and yellow (RrYy).", 270, 118, "I"),
        ("Four kinds of gametes", "RY, Ry, rY and ry are formed in equal numbers: the law of independent assortment.", 60, 178, "I"),
        ("F2 ratio 9 : 3 : 3 : 1", "9 round yellow, 3 round green, 3 wrinkled yellow and 1 wrinkled green, out of 16.", 432, 220, "I"),
        ("Double recessive (rryy)", "Only 1 of 16 is wrinkled and green.", 432, 380, "I"),
    ])

# ── Ecology ──
fish = lambda X, y, k=1, col="#8fb4ec", fl=1: G(P("M-26 0C-14 -14 10 -14 22 -2L36 -13L33 0L36 13L22 2C10 14 -14 14 -26 0Z", col, sw=1.8) + E(-15, -3, 2.2, fill=INK, s="none") + P("M-6 -11L4 -20L10 -10", col, sw=1.6) + P("M-7 -7Q-3 0 -7 7", sw=1.4), X, y, k if fl > 0 else k, 0) if fl > 0 else f'<g transform="translate({X} {y}) scale({-k} {k})">' + P("M-26 0C-14 -14 10 -14 22 -2L36 -13L33 0L36 13L22 2C10 14 -14 14 -26 0Z", col, sw=1.8) + E(-15, -3, 2.2, fill=INK, s="none") + P("M-6 -11L4 -20L10 -10", col, sw=1.6) + P("M-7 -7Q-3 0 -7 7", sw=1.4) + "</g>"
sun = lambda X, y, r=20: star(X, y, r + 13, 12, 0, "#f0a92b", r + 4, 3) + E(X, y, r, fill=YEL)
reed = lambda X, y, h: P(f"M{X} {y}Q{X - 4} {y - h / 2} {X} {y - h}", s="#4f8a48", sw=4) + E(X, y - h - 8, 4.5, 13, "#8a5a2b", sw=1.4) + P(f"M{X} {y}Q{X + 18} {y - h * .5} {X + 14} {y - h * .85}", s="#5fa85a", sw=3)
bact = lambda X, y: "".join(R(X + a, y + b, 11, 5, "#cdbcf0", 2.5, sw=1.2, rot=r_) for a, b, r_ in ((0, 0, 20), (15, 4, -30), (4, 11, 60), (20, 13, 10)))
art = [R(0, 0, 460, 90, "#e8f4fd", s="none"), sun(400, 40), P("M0 74L44 92L60 118C90 250 160 286 240 286C340 286 400 230 420 116L434 92L460 76L460 330L0 330Z", "#d9b98a", sw=2.2), P("M56 104C88 250 160 282 240 282C340 282 398 226 420 104Z", "#bfe0f7", sw=2.2),
       P("M56 104H420", s=DEEP, sw=2.4), reed(42, 100, 62), reed(66, 132, 78), reed(26, 86, 44), *(P(f"M{X} {y}Q{X - 10} {y - 26} {X} {y - 48}Q{X + 10} {y - 66} {X} {y - 84}", s="#4f8a48", sw=4) for X, y in ((140, 262), (158, 270), (126, 250))),
       *(E(X, 103, 17, 5, "#7fc46f", sw=1.6) for X in (118, 150)), E(134, 92, 7, 6, "#f7b8d0", sw=1.4),
       *(E(200 + (i * 37) % 170, 118 + (i * 23) % 26, 2.4, fill="#4f8a48", s="none") for i in range(22)), *(G(E(0, 0, 5, 7, "#f6a15b", sw=1.3) + L(-3, 6, -6, 13, sw=1.1) + L(3, 6, 6, 13, sw=1.1) + L(0, -7, -7, -12, sw=1.1) + L(0, -7, 7, -12, sw=1.1), X, y) for X, y in ((216, 160), (240, 172), (262, 156))),
       fish(320, 168, .7, "#a9cf8a"), fish(292, 214, 1.35, "#7f9bb8"), bact(210, 262), bact(258, 264),
       P("M352 66C364 40 392 60 384 76L390 100M376 80L374 102M352 66L330 70L350 73", s=INK, sw=2.6)][:-1] + [G(P("M0 40C-14 30 -14 10 2 6C10 4 10 -6 6 -14C2 -24 14 -28 16 -20L34 -14L17 -13C18 -2 16 6 20 14C24 28 14 40 0 40Z", "#fff", sw=2) + L(2, 40, 0, 62, INK, 2.4) + L(10, 39, 10, 62, INK, 2.4) + E(12, -20, 1.8, fill=INK, s="none"), 356, 62, 1)]
add("Ecology", "pond-ecosystem", "Pond ecosystem",
    "An ecosystem is made of living things (biotic part) and their non-living surroundings (abiotic part). A pond is a complete small ecosystem.",
    460, 330, art, [
        ("Rooted plants", "Producers of the shore, such as Typha, Hydrilla and lotus.", 66, 86),
        ("Dissolved substances", "Water, oxygen, carbon dioxide and salts. These are abiotic parts.", 182, 206, "L"),
        ("Mud", "Holds nutrients and dead matter.", 60, 290),
        ("Sunlight", "The source of energy. Light and temperature are abiotic parts.", 398, 40),
        ("Phytoplankton", "Tiny floating algae, the main producers. They make food by photosynthesis.", 330, 128),
        ("Top consumer", "Birds such as heron and kingfisher that eat fish.", 366, 92),
        ("Secondary consumer", "Small fish that eat zooplankton.", 322, 168),
        ("Zooplankton", "Tiny animals such as Daphnia and Cyclops. They eat phytoplankton (primary consumers).", 240, 172, "R"),
        ("Tertiary consumer", "Large fish that eat smaller fish.", 306, 214),
        ("Decomposers", "Bacteria and fungi of the bottom. They break dead matter and return salts to the water.", 270, 270),
    ])

grass = lambda X, y: "".join(P(f"M{X + i * 7} {y}Q{X + i * 7 + (i - 2) * 2} {y - 20} {X + i * 7 + (i - 2) * 5} {y - 36 - (i % 2) * 8}", s="#4f8a48", sw=3.4) for i in range(5))
hop = P("M-26 8C-20 -6 10 -10 28 2L26 10C8 14 -14 14 -26 8Z", "#a9cf8a", sw=1.8) + P("M0 6L12 -16L24 14", s=INK, sw=2.4) + L(-14, 11, -18, 20, sw=2) + L(-6, 12, -6, 21, sw=2) + E(-20, 3, 2, fill=INK, s="none") + P("M-24 0L-36 -10", s=INK, sw=1.6)
frog = P("M-26 14C-28 -4 -12 -18 4 -14C20 -10 28 4 26 16C10 20 -12 20 -26 14Z", "#7fc46f", sw=2) + E(-12, -14, 6, fill="#d9efcd", sw=1.6) + E(-12, -14, 2.2, fill=INK, s="none") + P("M8 16C20 4 32 10 30 20L14 21M-14 16L-22 24", "#7fc46f", sw=1.8) + P("M-25 4Q-14 8 -6 2", sw=1.5)
snake = P("M-34 14C-20 2 -10 26 4 14C18 2 22 26 36 12C44 2 36 -12 26 -10", s=INK, sw=11, x='stroke-linecap="round"') + P("M-34 14C-20 2 -10 26 4 14C18 2 22 26 36 12C44 2 36 -12 26 -10", s="#c9a24a", sw=7.5, x='stroke-linecap="round"') + E(24, -11, 1.8, fill=INK, s="none") + P("M18 -9L8 -9M10 -9l-4 -3M10 -9l-4 3", s=RED, sw=1.4)
hawk = P("M-4 -20C-40 -34 -52 -10 -58 0C-40 -6 -24 -2 -10 6L-6 24L6 24L10 6C24 -2 40 -6 58 0C52 -10 40 -34 4 -20L0 -28Z", "#b98a5a", sw=2) + E(0, -24, 7, fill="#d9b98a", sw=1.6) + P("M-3 -30L0 -37L3 -30Z", YEL, sw=1.2)
rabbit = P("M-24 16C-30 -4 -8 -12 8 -4C12 -14 26 -12 26 -2C26 6 18 8 14 8C20 18 10 20 0 20L-16 20Z", "#e5d6c3", sw=2) + P("M14 -10C10 -30 16 -34 20 -12M20 -10C22 -30 30 -30 25 -8", "#e5d6c3", sw=1.6) + E(20, -3, 1.8, fill=INK, s="none") + E(-25, 8, 5, fill="#fff", sw=1.4)
mouse = P("M-20 12C-20 -6 4 -12 18 4L26 10L14 14L-14 14Z", "#c9c4bd", sw=1.9) + E(8, -4, 5, fill="#f3c9cf", sw=1.4) + E(16, 5, 1.6, fill=INK, s="none") + P("M-19 10C-34 14 -34 0 -42 4", sw=1.8)
fox = P("M-28 16C-30 -4 -8 -6 10 -6L16 -20L22 -10L32 -4L20 4L18 18L12 18L10 8L-12 8L-14 18L-20 18L-22 10Z", "#e98f4a", sw=2) + P("M-26 6C-44 0 -46 18 -36 20C-30 18 -28 14 -26 10Z", "#e98f4a", sw=1.8) + E(22, -5, 1.7, fill=INK, s="none")
art = [grass(24, 86), G(hop, 128, 66), G(frog, 222, 62), G(snake, 316, 60, .9), G(hawk, 414, 62, .72), *(ARR(a, 62, b, 62, RED) for a, b in ((64, 90), (164, 190), (254, 278), (356, 372)))]
art += [cap(X, 116, t, 14) for X, t in ((40, "Grass"), (128, "Insect"), (222, "Frog"), (316, "Snake"), (414, "Hawk"))]
art += [ARR(X, 124, 212 + i * 8, 166, "#8a72c6", 1.8) for i, X in enumerate((40, 128, 222, 316, 414))] + [bact(196, 172), bact(232, 172), cap(228, 216, "Bacteria and fungi", 14)]
add("Ecology", "food-chain", "Grassland food chain",
    "Food energy passes from one living thing to the next. The arrows point to the eater.",
    460, 224, art, [
        ("Producer", "Green plants make food from sunlight. First trophic level (T1).", 40, 16, "I"),
        ("Primary consumer", "A herbivore that eats plants. Second trophic level (T2).", 128, 16, "I"),
        ("Secondary consumer", "A carnivore that eats herbivores. Third trophic level (T3).", 222, 16, "I"),
        ("Tertiary consumer", "Eats the secondary consumer. Fourth trophic level (T4).", 316, 16, "I"),
        ("Top carnivore", "Not eaten by other animals of the chain.", 414, 16, "I"),
        ("Decomposers", "Bacteria and fungi act on all dead bodies and waste and return minerals to the soil.", 170, 190, "I"),
    ], "Grazing chains start from green plants. Detritus chains start from dead matter.")

N = {"g": (230, 392), "r": (80, 282), "m": (230, 278), "h": (380, 282), "x": (70, 150), "s": (230, 150), "f": (380, 158), "e": (230, 30)}
art = [grass(170, 420), grass(214, 420), grass(258, 420)]
for a, b in ("gr", "gm", "gh", "rx", "rs", "ms", "mf", "hf", "hm", "fs", "xe", "se", "re", "fe", "me")[:0] or [("g", "r"), ("g", "m"), ("g", "h"), ("r", "x"), ("m", "x"), ("m", "s"), ("h", "f"), ("f", "s"), ("s", "e"), ("r", "e"), ("h", "m")]:
    (x1, y1), (x2, y2) = N[a], N[b]
    d = ((x2 - x1)**2 + (y2 - y1)**2)**.5
    p, q = 44 / d, 1 - 46 / d
    art.append(ARR(x1 + (x2 - x1) * p, y1 + (y2 - y1) * p, x1 + (x2 - x1) * q, y1 + (y2 - y1) * q, RED, 2.2))
art += [G(rabbit, *N["r"]), G(mouse, *N["m"]), G(hop, *N["h"]), G(fox, *N["x"]), G(snake, *N["s"], .85), G(frog, *N["f"]), G(hawk, *N["e"], .75)]
add("Ecology", "food-web", "Food web",
    "Many food chains join and form a web. If one kind of food is lost, the animals can eat another, so a web makes the ecosystem stable.",
    460, 436, art, [
        ("Grass", "The producer. Many animals feed on it.", 150, 404, "I"),
        ("Rabbit", "A herbivore, eaten by fox and hawk.", 34, 308, "I"),
        ("Mouse", "Eats grain and insects. It is eaten by fox and snake.", 276, 302, "I"),
        ("Grasshopper", "A herbivorous insect.", 432, 282, "I"),
        ("Fox", "A carnivore that eats rabbits and mice.", 24, 122, "I"),
        ("Snake", "Eats mice and frogs.", 284, 134, "I"),
        ("Frog", "Eats insects.", 432, 148, "I"),
        ("Hawk", "The top carnivore of this web.", 290, 28, "I"),
    ])

lv = [("Producers", "10,000 J", "#8fcf7e"), ("Primary consumers", "1,000 J", "#ffd666"), ("Secondary consumers", "100 J", "#f6a15b"), ("Top consumers", "10 J", "#e98b84")]
art = []
for i, (n, e, c) in enumerate(lv):
    y0, y1 = 300 - i * 70, 300 - (i + 1) * 70 + 5
    a, b = 200 - i * 48, 200 - (i + 1) * 48 + 4
    art += [P(f"M{230 - a} {y0}L{230 + a} {y0}L{230 + b} {y1}L{230 - b} {y1}Z", c, sw=2.2), T(230, (y0 + y1) / 2 + 8, e, 17 if i < 3 else 14)]
    art.append(ARR(230 + (a + b) / 2 + 6, (y0 + y1) / 2, 230 + (a + b) / 2 + 44, (y0 + y1) / 2 - 18, RED, 2.2))
add("Ecology", "energy-pyramid", "Pyramid of energy and the 10% law",
    "Only about 10% of the energy of one level passes to the next (Lindeman, 1942). The rest is lost, mostly as heat.",
    470, 312, art, [
        ("Producers", "Green plants (first trophic level, T1). They hold the most energy.", 62, 276),
        ("Primary consumers", "Herbivores (T2).", 112, 206),
        ("Secondary consumers", "Carnivores that eat herbivores (T3).", 160, 136),
        ("Top consumers", "The last level (T4). They get the least energy, so they are few and chains are short.", 208, 66),
        ("Heat loss", "Energy used in respiration leaves as heat and cannot be used again. Energy flow is one-way.", 350, 166),
    ], "The pyramid of energy is always upright. The pyramid of numbers of a tree and the pyramid of biomass of a pond can be inverted.")

art = [R(0, 60, 400, 80, "#bfe6f7", s="none"), R(0, 140, 400, 60, "#86bfe6", s="none"), R(0, 200, 400, 100, "#4f86bf", s="none"), P("M0 60H400", s=DEEP, sw=2.6), P("M0 140H400M0 200H400", s="#fff", sw=2, x='stroke-dasharray="7 6"'), sun(52, 26, 13),
       *(ARR(X, 52, X + 26, y, "#f0a92b", 3) for X, y in ((80, 170), (110, 160), (140, 150))), P("M340 60L338 132C334 158 240 170 226 200L220 300", s=RED, sw=3.6), P("M210 60V300H380", s=INK, sw=0),
       T(342, 52, "25°C", 14, RED), T(254, 290, "4–5°C", 14, "#fff"), R(0, 60, 400, 240, sw=2.4)]
add("Ecology", "lake-light-temperature", "Light and temperature in a deep lake (summer)",
    "Light and temperature are the two main physical factors. Both fall with depth, and the water forms three layers.",
    400, 304, art, [
        ("Light", "Becomes weaker with depth. Red light is absorbed first; blue goes deepest.", 98, 110),
        ("Lighted (photic) zone", "The upper water with enough light for photosynthesis. Algae live here.", 40, 126),
        ("Dark (aphotic) zone", "No photosynthesis. Animals and bacteria live on food that sinks from above.", 40, 260),
        ("Epilimnion", "The warm, light top layer, mixed by wind.", 372, 90),
        ("Thermocline", "The middle layer (metalimnion), where temperature falls quickly, by at least 1°C for each metre.", 372, 170),
        ("Hypolimnion", "The cold, heavy bottom layer.", 372, 246),
        ("Temperature curve", "Shows how the temperature changes with depth.", 339, 118),
    ])

# ── Biochemistry ──
atom = lambda X, y, t, c, r=17: E(X, y, r, fill=c, sw=1.8) + T(X, y + 5, t, 14)
HC, CC, NC, OC, RC = "#f1f2f8", "#c9cbd6", "#a8cdf4", "#f4a9a2", "#b9e0a8"


def bond(a, b, dbl=False, c=INK):
    if not dbl:
        return L(*a, *b, c, 2.6)
    d = ((b[0] - a[0])**2 + (b[1] - a[1])**2)**.5
    ox, oy = -(b[1] - a[1]) / d * 3, (b[0] - a[0]) / d * 3
    return L(a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy, c, 2.4) + L(a[0] - ox, a[1] - oy, b[0] - ox, b[1] - oy, c, 2.4)


art = [bond((60, 90), (120, 90)), bond((120, 90), (180, 90)), bond((120, 90), (120, 36)), bond((120, 90), (120, 146)), bond((180, 90), (222, 52), True), bond((180, 90), (222, 128)),
       R(30, 66, 58, 48, "#dcecfb", 14, sw=1.8), T(59, 96, "NH₂", 17), atom(120, 90, "C", CC), atom(120, 36, "H", HC), R(94, 132, 52, 34, RC, 14, sw=1.8), T(120, 155, "R", 17), atom(180, 90, "C", CC), atom(222, 50, "O", OC), R(204, 114, 46, 32, OC, 14, sw=1.8), T(227, 136, "OH", 15)]
y = 290
xs_ = [26, 78, 130, 182, 234, 286, 338, 396]
art += [ARR(130, 184, 130, 212), *(bond((xs_[i], y), (xs_[i + 1], y), c=RED if i == 2 else INK) for i in range(7)), R(118, y - 26, 76, 52, "#fff1f0", 12, RED, 2, x='stroke-dasharray="6 4"'), bond((130, y), (130, y - 48), True), bond((286, y), (286, y - 48), True) if 0 else "",
        L(130, y, 182, y, RED, 4)]
for X, t, c in ((26, "H₂N", NC), (78, "C", CC), (130, "C", CC), (182, "N", NC), (234, "C", CC), (286, "C", CC)):
    art.append(atom(X, y, t, c, 19 if len(t) > 1 else 17))
art += [bond((286, y), (286, y - 48), True), atom(286, y, "C", CC), atom(338, y, "OH", OC, 18), atom(130, y - 50, "O", OC), atom(286, y - 50, "O", OC), bond((78, y), (78, y + 46)), bond((234, y), (234, y + 46)), bond((182, y), (182, y + 46)), atom(78, y, "C", CC), atom(234, y, "C", CC), atom(182, y, "N", NC), atom(78, y + 48, "R₁", RC), atom(234, y + 48, "R₂", RC), atom(182, y + 48, "H", HC, 15)]
art = [a for a in art if a]
art = [x_.replace(f'x1="338.0" y1="{y}.0" x2="396.0"', f'x1="338.0" y1="{y}.0" x2="338.0"') for x_ in art]
add("Biochemistry and Molecular Biology", "amino-acid", "Amino acid and peptide bond",
    "Proteins are chains of amino acids. Twenty kinds of amino acids are used in proteins.",
    364, 362, art, [
        ("Amino group (-NH2)", "The basic group.", 34, 90),
        ("R group (side chain)", "Different in each amino acid. In glycine it is only hydrogen.", 100, 150),
        ("Alpha carbon", "The central carbon. It is joined to four groups.", 112, 82),
        ("Hydrogen", "One hydrogen atom on the alpha carbon.", 128, 28, "R"),
        ("Carboxyl group (-COOH)", "The acidic group.", 226, 94),
        ("Peptide bond (-CO-NH-)", "Joins the carboxyl group of one amino acid with the amino group of the next. One water molecule is removed.", 160, 264, "R"),
        ("Dipeptide", "Two amino acids joined by one peptide bond.", 300, 306),
    ])

helix = "".join(P(f"M{0 + i * 15} 26C{4 + i * 15} -8 {18 + i * 15} -8 {15 + i * 15} 26", s=INK, sw=9) + P(f"M{0 + i * 15} 26C{4 + i * 15} -8 {18 + i * 15} -8 {15 + i * 15} 26", s=c, sw=6) for i, c in enumerate([RED] * 6))
aa = [RED, YEL, DEEP, LEAF, ORG, "#8a72c6"]
chain = lambda X, y, n: P(f"M{X} {y}H{X + (n - 1) * 26}", s=INK, sw=3) + "".join(E(X + i * 26, y, 10, fill=aa[(i * 7 + i // 3) % 6], sw=1.6) for i in range(n))
glob = P("M10 60C-10 30 10 4 36 10C60 -6 96 6 92 32C110 50 92 82 66 78C46 92 18 86 10 60Z", "#f4d3f0", sw=2) + P("M20 58C16 30 44 18 52 40C60 62 34 70 40 52M58 26C80 16 88 44 70 50C58 56 64 72 78 62", s="#b0479f", sw=6, x='stroke-linecap="round"')
art = [chain(60, 34, 14), G(helix, 60, 96, 1.15), *(G(P("M0 0L60 0L60 -7L78 6L60 19L60 12L0 12Z", DEEP, sw=1.8), 262, y_ + (0), 1.3) if k % 2 == 0 else G(P("M78 0L18 0L18 -7L0 6L18 19L18 12L78 12Z", DEEP, sw=1.8), 262, y_, 1.3) for k, y_ in enumerate((84, 112, 140))),
       G(glob, 166, 206, 1.15), *(G(glob.replace("#f4d3f0", c), X, y_, .72) for X, y_, c in ((150, 352, "#f7b8b2"), (222, 352, "#a8cdf4"), (150, 410, "#a8cdf4"), (222, 410, "#f7b8b2"))), *(E(X, y_, 6, fill="#7d1f1f", sw=1.2) for X, y_ in ((190, 384), (262, 384), (190, 440), (262, 440))),
       ARR(230, 50, 230, 72), ARR(230, 172, 230, 198), ARR(230, 316, 230, 344)]
add("Biochemistry and Molecular Biology", "protein-structure", "Four levels of protein structure",
    "The order of amino acids decides how the chain folds, and the shape decides the work of the protein.",
    460, 484, art, [
        ("Primary structure", "The order of amino acids in the chain, held by peptide bonds.", 24, 34, "I"),
        ("Secondary: alpha helix", "The chain is coiled like a spring and held by hydrogen bonds. Example: keratin of hair.", 34, 112, "I"),
        ("Secondary: beta sheet", "Stretched chains lie side by side, held by hydrogen bonds. Example: silk fibroin.", 392, 112, "I"),
        ("Tertiary structure", "The whole chain folds into a three-dimensional shape. Example: myoglobin.", 140, 250, "I"),
        ("Quaternary structure", "Two or more chains work together. Example: haemoglobin, with two alpha and two beta chains.", 126, 410, "I"),
    ])


def gluc(X, y, k=1):
    p_ = [(-52, 0), (-26, 30), (26, 30), (52, 0), (28, -28), (-24, -28)]
    s_ = P("M" + "L".join(f"{a} {b}" for a, b in p_) + "Z", "#fff6d8", sw=2.6) + P("M-52 0L-26 30L26 30L52 0", s=INK, sw=5, x='stroke-linejoin="round"')
    s_ += E(28, -28, 11, fill=OC, sw=1.6) + T(28, -23, "O", 13)
    return s_


art = [G(gluc(0, 0) + L(-24, -28, -24, -56) + T(-24, -62, "CH₂OH", 14) + L(-52, 0, -52, 24) + T(-60, 38, "HO", 14) + L(-26, 30, -26, 6) + T(-26, 2, "OH", 13) + L(26, 30, 26, 54) + T(28, 69, "OH", 14) + L(52, 0, 52, 24) + T(60, 38, "OH", 14), 200, 78),
       G(gluc(0, 0) + L(-24, -28, -24, -48) + T(-24, -54, "CH₂OH", 13), 106, 250), G(gluc(0, 0) + L(-24, -28, -24, -48) + T(-24, -54, "CH₂OH", 13), 294, 250), P("M158 250L158 276L200 284L242 276L242 250", s=RED, sw=3), E(200, 283, 13, fill=OC, sw=1.8), T(200, 288, "O", 14),
       T(158, 240, "1", 13, RED), T(242, 240, "4", 13, RED), cap(200, 176, "α-D-Glucose", 14), cap(200, 332, "Maltose = glucose + glucose", 14)]
add("Biochemistry and Molecular Biology", "glucose", "Glucose ring and glycosidic bond",
    "Glucose (C6H12O6) is a six-carbon simple sugar (monosaccharide). In water it forms a ring.",
    400, 340, art, [
        ("Carbon 1", "The carbon with the free reducing group. If its -OH is below the ring it is alpha, and if above it is beta.", 252, 78),
        ("Ring oxygen", "Joins carbon 1 and carbon 5 and closes the ring.", 236, 46),
        ("Carbon 6", "Lies outside the ring as -CH2OH.", 160, 12, "L"),
        ("Glycosidic bond", "Joins two sugars with the loss of one water molecule. In maltose it is alpha 1→4.", 200, 294, "R"),
        ("Disaccharide", "Two simple sugars joined. Maltose = glucose + glucose; sucrose = glucose + fructose; lactose = glucose + galactose.", 70, 262),
    ], "Starch and glycogen are long chains of alpha glucose. Cellulose is a chain of beta glucose.")

zig = lambda X, y, n, kink=None: P(f"M{X} {y}" + "".join(f"l13 {(-1) ** i * 11}" for i in range(n)), s="#c79a3a", sw=3.4) if kink is None else P(f"M{X} {y}" + "".join(f"l13 {(-1) ** i * 11}" for i in range(kink)) + "".join(f"l11 {14 if i % 2 == 0 else 3}" for i in range(n - kink)), s="#c79a3a", sw=3.4)
art = [R(20, 20, 34, 140, "#cfe8bd", 10), *(L(54, y_, 84, y_, INK, 3) + R(66, y_ - 11, 34, 22, OC, 8, sw=1.6) + T(83, y_ + 5, "O–C", 11) for y_ in (42, 90, 138)), zig(100, 46, 12), zig(100, 94, 12), zig(100, 142, 12, 6), cap(150, 196, "Triglyceride (fat)", 14),
       E(320, 62, 26, fill="#8fb4ec"), T(320, 67, "P", 17), R(300, 88, 40, 18, "#cfe8bd", 6), G(P("M0 0" + "".join(f"l{(-1) ** i * 9} 12" for i in range(8)), s="#c79a3a", sw=3.4), 310, 106), G(P("M0 0" + "".join(f"l{(-1) ** i * 9} 12" for i in range(4)) + "l14 9l3 13l13 9", s="#c79a3a", sw=3.4), 330, 106), cap(330, 226, "Phospholipid", 14)]
add("Biochemistry and Molecular Biology", "lipids", "Fat and phospholipid",
    "Lipids do not dissolve in water. They store energy, form membranes and keep the body warm.",
    400, 236, art, [
        ("Glycerol", "An alcohol with three carbons. It is the backbone of the fat.", 30, 90),
        ("Ester bond", "Joins glycerol with a fatty acid. One water molecule is lost for each bond.", 72, 138),
        ("Saturated fatty acid", "Has no double bonds, so the chain is straight. Fats such as ghee are solid.", 186, 50, "L"),
        ("Unsaturated fatty acid", "Has one or more double bonds, so the chain is bent. Oils are liquid.", 220, 166, "L"),
        ("Phosphate head", "Loves water (hydrophilic).", 338, 50),
        ("Two fatty acid tails", "Hate water (hydrophobic). This is why phospholipids form a double layer in membranes.", 330, 160),
    ])

enz = lambda X, y, c="#a9cf8a": P(f"M{X - 62} {y}C{X - 64} {y - 40} {X - 46} {y - 44} {X - 34} {y - 40}L{X - 34} {y - 14}L{X - 12} {y - 14}L{X} {y - 2}L{X + 12} {y - 14}L{X + 34} {y - 14}L{X + 34} {y - 40}C{X + 46} {y - 44} {X + 64} {y - 40} {X + 62} {y}C{X + 60} {y + 44} {X - 60} {y + 44} {X - 62} {y}Z", c, sw=2.4)
sub = lambda X, y, s_=0: P(f"M{X - 32 - s_} {y - 42}L{X - s_} {y - 42}L{X - s_} {y - 4}L{X - 11 - s_} {y - 16}L{X - 32 - s_} {y - 16}Z", "#f6a15b") + P(f"M{X + 32 + s_} {y - 42}L{X + s_} {y - 42}L{X + s_} {y - 4}L{X + 11 + s_} {y - 16}L{X + 32 + s_} {y - 16}Z", "#f6a15b" if not s_ else "#ffd666")
art = [enz(74, 112), sub(74, 62), ARR(74, 62, 74, 88, RED, 2), ARR(146, 112, 164, 112), enz(230, 112), sub(230, 112), ARR(300, 112, 316, 112), enz(386, 112), sub(386, 50, 8), T(76, 128, "E", 18), T(230, 128, "E", 18), T(386, 128, "E", 18), cap(74, 172, "E + S", 15), cap(230, 172, "ES", 15), cap(386, 172, "E + P", 15)]
add("Biochemistry and Molecular Biology", "enzyme", "How an enzyme works (lock and key)",
    "Enzymes are biological catalysts. They lower the activation energy and are not used up. Emil Fischer gave the lock and key model in 1894.",
    460, 182, art, [
        ("Substrate (S)", "The substance on which the enzyme acts.", 56, 34),
        ("Active site", "The pocket of the enzyme where the substrate fits.", 44, 100),
        ("Enzyme (E)", "Usually a protein. It works best at a certain temperature and pH.", 40, 134),
        ("ES complex", "Enzyme and substrate joined for a very short time.", 206, 84, "L"),
        ("Products (P)", "New substances. They leave the active site.", 410, 22),
        ("Free enzyme", "It is unchanged and can work again.", 420, 134),
    ], "Km is the substrate concentration at half of the maximum speed (Vmax). A low Km means a strong attraction for the substrate.")

art = []
import math
back, front = [], []
for s_ in (0, 1):
    pts_ = [(110 + 62 * math.sin(math.pi * (y_ / 92) + s_ * math.pi), y_ + 10) for y_ in range(0, 386, 4)]
    (front if s_ else back).append(pts_)
cols = [("A", "T", RED, DEEP), ("G", "C", LEAF, YEL), ("C", "G", YEL, LEAF), ("T", "A", DEEP, RED)]
for i, y_ in enumerate(round(4 + 18.4 * j, 1) for j in range(21)):
    x1 = 110 + 62 * math.sin(math.pi * y_ / 92)
    x2 = 220 - x1
    if abs(x1 - x2) > 26:
        a, b, c1_, c2_ = cols[(i * 3) % 4]
        art += [L(x1, y_ + 10, 110, y_ + 10, c1_, 5), L(110, y_ + 10, x2, y_ + 10, c2_, 5)]
for pts_ in (back[0], front[0]):
    d = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts_)
    art += [P(d, s=INK, sw=11, x='stroke-linejoin="round"'), P(d, s="#cdbcf0" if pts_ is back[0] else "#f6a15b", sw=7, x='stroke-linejoin="round"')]
for k, (a, b, c1_, c2_, n) in enumerate((("A", "T", RED, DEEP, 2), ("G", "C", LEAF, "#c79a1a", 3), ("T", "A", DEEP, RED, 2))):
    y_ = 92 + k * 100
    for s_, X, t, c in ((1, 262, a, c1_), (-1, 438, b, c2_)):
        art += [E(X, y_ - 26, 10, fill=YEL, sw=1.6), T(X, y_ - 21, "P", 11), P(f"M{X} {y_ - 14}L{X + 14} {y_ - 2}L{X + 9} {y_ + 16}L{X - 9} {y_ + 16}L{X - 14} {y_ - 2}Z", "#cdbcf0" if s_ > 0 else "#f6a15b", sw=1.8)]
        art += [R(X + 14 if s_ > 0 else X - 14 - 50, y_ - 9, 50, 24, c, 6, sw=1.6), T(X + s_ * 39, y_ + 9, t, 15, "#fff")]
        if k < 2:
            art.append(L(X - s_ * 9, y_ + 16, X, y_ + 64, INK, 2.4))
    art += [L(330, y_ - 4 + j * (14 / (n - 1)) - 0, 370, y_ - 4 + j * (14 / (n - 1)), INK, 2, 'stroke-dasharray="4 5"') for j in range(n)]
art += [ARR(240, 296, 240, 56, INK, 2) if 0 else "", T(262, 46, "5′", 15), T(262, 326, "3′", 15), T(438, 46, "3′", 15), T(438, 326, "5′", 15), L(190, 10, 190, 194, INK, 1.4), L(184, 10, 196, 10, INK, 1.4), L(184, 194, 196, 194, INK, 1.4)]
add("Biochemistry and Molecular Biology", "dna", "DNA: the double helix",
    "Watson and Crick gave this model of B-DNA in 1953. The ladder on the right shows a flat piece of it.",
    460, 400, art, [
        ("Sugar-phosphate strand", "The backbone of each chain, on the outside.", 50, 56),
        ("Base pairs", "The rungs of the ladder, on the inside. They are 0.34 nm apart.", 90, 115),
        ("One full turn", "3.4 nm long, with 10 base pairs. The helix is right-handed and 2 nm wide.", 190, 160, "L"),
        ("Second strand", "The two strands run in opposite directions (antiparallel).", 66, 300),
        ("Phosphate", "Joins the sugars of the chain (phosphodiester bond).", 446, 66),
        ("Deoxyribose sugar", "A five-carbon sugar without oxygen on carbon 2.", 446, 96),
        ("A = T pair", "Adenine pairs with thymine by two hydrogen bonds.", 392, 84),
        ("G ≡ C pair", "Guanine pairs with cytosine by three hydrogen bonds.", 392, 200),
        ("Hydrogen bonds", "Weak bonds that hold the two strands together.", 350, 303),
        ("3′ and 5′ ends", "One strand runs 5′→3′ and the other 3′→5′.", 438, 330),
    ], "Chargaff's rule: A = T and G = C, so purines = pyrimidines.")

def stem(X, y, dx, dy, n, w=26, cols_=(DEEP, ORG)):
    o = ""
    L_ = (dx * dx + dy * dy)**.5
    px, py = -dy / L_ * w / 2, dx / L_ * w / 2
    for i in range(n):
        cx_, cy_ = X + dx * i, y + dy * i
        o += L(cx_ + px, cy_ + py, cx_, cy_, cols_[0], 5) + L(cx_, cy_, cx_ - px, cy_ - py, cols_[1], 5)
    return o


d = "M213 46L213 112C205 118 196 126 192 136L142 136C132 122 104 122 98 146C94 170 126 180 142 164L192 164C196 176 206 184 213 190L213 252C190 262 188 296 206 306L246 306C264 296 262 262 239 252L239 200C250 214 268 206 262 192C258 182 256 170 262 164L306 164C320 180 352 172 350 148C348 122 316 122 306 136L262 136C256 124 246 116 239 110L239 22"
art = [stem(226, 48, 0, 11, 6), stem(148, 150, 11, 0, 4), stem(304, 150, -11, 0, 5), stem(226, 194, 0, 11, 5), P(d, s=INK, sw=8, x='stroke-linejoin="round" stroke-linecap="round"'), P(d, s="#a9cf8a", sw=5, x='stroke-linejoin="round" stroke-linecap="round"'),
       E(239, 8, 15, fill=YEL), T(239, 13, "aa", 13), *(E(210 + i * 16, 307, 7.5, fill=RED, sw=1.6) for i in range(3)), *(T(210 + i * 16, 330, t, 14) for i, t in enumerate("CAU")),
       P("M60 366H400", s=INK, sw=9), P("M60 366H400", s="#8fb4ec", sw=6), *(L(210 + i * 16, 362, 210 + i * 16, 346, RED, 4) for i in range(3)), *(T(210 + i * 16, 388, t, 14) for i, t in enumerate("GUA")), T(46, 371, "3′", 14), T(414, 371, "5′", 14), T(202, 50, "5′", 12, anchor="end"), T(252, 34, "3′", 12, anchor="start")]
add("Biochemistry and Molecular Biology", "trna", "Transfer RNA (tRNA)",
    "tRNA is the smallest RNA. It brings amino acids to the ribosome. Its flat shape looks like a clover leaf (Holley, 1965).",
    460, 396, art, [
        ("D loop", "Helps the enzyme that loads the amino acid to know the tRNA.", 104, 138),
        ("Codon", "Three bases of mRNA that stand for one amino acid. Read from its 5′ end, this one is AUG, the start codon (methionine).", 214, 354, "L"),
        ("mRNA", "Messenger RNA. It carries the message of DNA to the ribosome.", 90, 366),
        ("Amino acid", "Joined to the 3′ end (CCA end).", 248, 6, "R"),
        ("Acceptor arm", "The stem that carries the amino acid.", 234, 76),
        ("TψC loop", "Binds the tRNA to the ribosome.", 346, 138),
        ("Variable arm", "Differs in size in different tRNAs.", 260, 202),
        ("Anticodon loop", "Has three bases (anticodon) that pair with the codon of mRNA.", 252, 304),
    ], "Types of RNA: rRNA is the most abundant (about 80%), tRNA about 15% and mRNA about 5%. RNA has ribose and uracil, and one strand.")

# ── Embryology ──
art = [E(170, 62, 40, 56, "#dcecfb", sw=2.6), P("M170 26C196 26 204 56 200 78C196 104 184 112 170 112C156 112 144 104 140 78C136 56 144 26 170 26Z", "#7a8fd6", sw=2), P("M134 48C138 10 156 6 170 6C184 6 202 10 206 48C190 30 150 30 134 48Z", "#f6a15b", sw=2.2),
       R(158, 118, 24, 16, "#e4daf8", 6), E(170, 126, 4, fill=INK), P("M160 134L160 226L180 226L180 134Z", "#f7d9c9", sw=2.2), *(E(170 + s_ * 11, 142 + i * 12, 7, 5, "#e0574d", sw=1.4) for i in range(7) for s_ in (-1, 1)), L(170, 134, 170, 236, INK, 2), R(156, 224, 28, 7, "#8a72c6", 3, sw=1.6),
       P("M164 231C160 290 184 330 166 388L174 388C192 330 170 290 176 231Z", "#dcecfb", sw=2.2), P("M170 388C176 410 162 424 172 448", s=INK, sw=2.4)]
add("Embryology", "sperm", "Human sperm",
    "A small, moving male gamete. It has a head, a neck, a middle piece and a tail.",
    340, 456, art, [
        ("Acrosome", "A cap formed from the Golgi body. Its enzymes, such as hyaluronidase, help the sperm to enter the egg.", 146, 24),
        ("Head", "The oval front part with nucleus and acrosome.", 133, 78),
        ("Neck", "The short part behind the head that holds the centrioles.", 160, 124),
        ("Middle piece", "The power house of the sperm.", 154, 190),
        ("Tail", "Lashes and moves the sperm.", 168, 320, "L"),
        ("Nucleus", "Holds the haploid set of chromosomes (23 in man).", 186, 66),
        ("Centriole", "The proximal centriole helps in the first division of the egg. The distal one forms the axial filament.", 172, 126, "R"),
        ("Mitochondria", "Arranged in a spiral (nebenkern). They give ATP for swimming.", 184, 166),
        ("Ring centriole (annulus)", "Marks the end of the middle piece.", 182, 228),
        ("Axial filament", "The core of microtubules (9+2) that runs through the tail.", 172, 236, "R"),
        ("End piece", "The thin naked tip of the tail.", 170, 428, "R"),
    ])

art = [*(E(*pt(200, 196, 172 + (i % 2) * 12, i * 7.5), 9, 13, "#fbdfe8", sw=1.4, rot=i * 7.5 + 90) + E(*pt(200, 196, 172 + (i % 2) * 12, i * 7.5), 3, fill="#c06a86", s="none") for i in range(48)),
       E(200, 196, 158, fill="#d9efcd", sw=2.4), E(200, 196, 138, fill="#fff", sw=2), E(200, 196, 129, fill="#fdeecb", sw=2.6), *(E(*pt(200, 196, 118, a), 3.6, fill="#c79a3a", sw=1) for a in range(0, 360, 12)), *(E(200 + rnd.uniform(-85, 85), 196 + rnd.uniform(-85, 85), 3, fill="#eacb86", s="none") for _ in range(60)),
       E(222, 180, 42, fill="#cdbcf0", sw=2.4), E(232, 170, 12, fill="#7a5fc0"), E(200, 58 + 3.5, 13, 8, "#cdbcf0", sw=1.8), E(200, 61, 4, fill="#7a5fc0", s="none")]
add("Embryology", "ovum", "Human ovum (egg)",
    "The largest human cell, about 0.1 mm wide. It cannot move and is almost without yolk (alecithal).",
    400, 392, art, [
        ("Corona radiata", "The outer layer of follicle cells, joined by hyaluronic acid.", 46, 108),
        ("Zona pellucida", "A thick clear coat of glycoprotein. It lets only the right sperm in and later blocks other sperms.", 53, 180),
        ("Perivitelline space", "The narrow space between the zona and the egg membrane.", 72, 230),
        ("Cytoplasm (ooplasm)", "Holds food and organelles for the early embryo.", 130, 240),
        ("First polar body", "A very small cell cut off in the first division of meiosis.", 206, 60),
        ("Nucleolus", "A dark body in the nucleus.", 236, 168),
        ("Nucleus", "Also called the germinal vesicle. It has the haploid set of chromosomes after meiosis.", 250, 196),
        ("Vitelline membrane", "The cell membrane of the egg (plasma membrane).", 327, 218),
        ("Cortical granules", "Small bags below the membrane. After one sperm enters they burst and stop other sperms (slow block to polyspermy).", 301, 257),
    ])

cc = lambda X, y, r, t, c="#dcecfb", ry=None: E(X, y, r, ry, c, sw=2) + T(X, y + 5, t, 13)
art = [T(110, 14, "Spermatogenesis", 15), T(350, 14, "Oogenesis", 15), L(230, 24, 230, 430, "#c6cbe6", 1.6, 'stroke-dasharray="6 6"')]
P1 = "#dcecfb"
Q1 = "#fbdfe8"
art += [cc(110, 50, 20, "2n", P1), cc(350, 50, 20, "2n", Q1), ARR(110, 74, 110, 98), ARR(350, 74, 350, 98), cc(110, 126, 25, "2n", P1), cc(350, 126, 29, "2n", Q1), ARR(98, 154, 74, 184), ARR(122, 154, 146, 184), cc(62, 208, 21, "n", P1), cc(158, 208, 21, "n", P1), ARR(350, 158, 350, 182), ARR(376, 146, 408, 178), cc(350, 212, 28, "n", Q1), cc(420, 192, 9, "", Q1),
        *(ARR(X, 232, X2, 262) for X, X2 in ((54, 34), (70, 84), (150, 136), (166, 186))), *(cc(X, 280, 16, "n", P1) for X in (32, 84, 136, 188)), ARR(350, 244, 350, 270), ARR(374, 232, 408, 264), cc(350, 304, 32, "n", Q1), cc(420, 278, 9, "", Q1), *(ARR(X, 300, X, 330) for X in (32, 84, 136, 188)),
        *(G(E(0, 0, 9, 13, "#7a8fd6", sw=1.8) + P("M0 13C8 28 -8 38 2 58", s=INK, sw=2.2), X, 350) for X in (32, 84, 136, 188))]
add("Embryology", "gametogenesis", "Formation of sperms and eggs",
    "Both start from diploid (2n) germ cells and end with haploid (n) gametes after meiosis.",
    460, 432, art, [
        ("Spermatogonium", "A diploid stem cell in the wall of the seminiferous tubule. It multiplies by mitosis.", 76, 40, "I"),
        ("Primary spermatocyte", "Grows and enters the first division of meiosis.", 70, 118, "I"),
        ("Secondary spermatocytes", "Two haploid cells formed by meiosis I.", 26, 196, "I"),
        ("Spermatids", "Four round haploid cells formed by meiosis II.", 110, 254, "I"),
        ("Four sperms", "Spermatids change into sperms. This change is called spermiogenesis.", 110, 424, "I"),
        ("Oogonium", "A diploid germ cell of the ovary. In women it multiplies only before birth.", 316, 40, "I"),
        ("Primary oocyte", "Grows much and stores food. It waits in prophase I.", 308, 118, "I"),
        ("Secondary oocyte", "Formed by meiosis I. It waits in metaphase II until a sperm enters.", 308, 208, "I"),
        ("Polar bodies", "Very small cells that die. They remove the extra chromosomes.", 446, 192, "I"),
        ("One ovum", "Only one large functional egg is formed from each oogonium.", 302, 300, "I"),
    ])

EGGa, EGGv = "#7a6a58", "#f7ecc2"
def egg(X, y, r=36, frac=.52):
    return E(X, y, r, fill=EGGv, sw=2.2) + P(f"M{X - r} {y + r * (frac - .5)}A{r} {r} 0 0 1 {X + r} {y + r * (frac - .5)}Q{X} {y + r * (frac - .5) + 9} {X - r} {y + r * (frac - .5)}Z", EGGa, sw=1.6)


XY = [(60, 60), (174, 60), (288, 60), (402, 60), (402, 196), (288, 196), (174, 196), (60, 196)]
art = [egg(*XY[0]), P("M84 74Q92 66 95 56", s="#cfd3df", sw=6), egg(*XY[1]), L(174, 24, 174, 96, INK, 2.4), egg(*XY[2]), L(288, 24, 288, 96, INK, 2.4), P("M252 50Q288 60 324 50", s=INK, sw=2.4),
       *(E(402 + a, 60 + b, r, fill=c, sw=1.6) for a, b, r, c in [(-20, -20, 12, EGGa), (0, -26, 12, EGGa), (20, -18, 12, EGGa), (-28, -2, 11, EGGa), (27, 1, 11, EGGa), (-8, -8, 12, EGGa), (10, -6, 12, EGGa), (-22, 16, 14, EGGv), (0, 12, 13, EGGv), (22, 18, 14, EGGv), (-9, 28, 14, EGGv), (12, 29, 13, EGGv)]),
       E(402, 196, 37, fill=EGGv, sw=2.2), P("M365 196A37 37 0 0 1 439 196L428 196C428 172 376 172 376 196Z", EGGa, sw=1.6), P("M376 198C376 170 428 170 428 198Z", "#fff", sw=1.8),
       E(288, 196, 37, fill=EGGa, sw=2.2), E(288, 214, 13, 11, EGGv, sw=2.2), P("M271 206Q288 194 305 206", s=INK, sw=2.4),
       E(174, 196, 28, 40, EGGa, sw=2.2), P("M166 160C160 180 164 210 170 234M182 160C188 180 184 210 178 234", s=INK, sw=2.2), P("M166 160C160 180 164 210 170 234L178 234C184 210 188 180 182 160Z", "#a8957f", sw=1.4),
       P("M30 190C30 170 62 166 72 182C90 184 104 176 112 190C104 206 90 204 74 202C62 216 32 212 30 190Z", EGGa, sw=2.2), E(42, 186, 3, fill="#fff", sw=1.2), P("M54 200l-4 12M60 202l0 12", s="#c06a86", sw=2),
       *(ARR(XY[i][0] + 42, 60, XY[i + 1][0] - 42, 60) for i in range(3)), ARR(402, 122, 402, 150), ARR(358, 196, 332, 196), ARR(244, 196, 208, 196), ARR(138, 196, 118, 196)]
fro = P("M-26 14C-28 -4 -12 -18 4 -14C20 -10 28 4 26 16C10 20 -12 20 -26 14Z", "#7fc46f", sw=2) + E(-12, -14, 6, fill="#d9efcd", sw=1.6) + E(-12, -14, 2.2, fill=INK, s="none") + P("M8 16C20 4 32 10 30 20L14 21M-14 16L-22 24", "#7fc46f", sw=1.8)
art += [ARR(60, 240, 60, 268), G(P("M-34 0C-34 -20 0 -20 8 -8C30 -14 48 -12 60 2C44 12 28 10 8 10C-2 20 -34 18 -34 0Z", "#8a9a6a", sw=2.2) + E(-22, -4, 3, fill=INK) + P("M6 8L14 22L6 28", s=INK, sw=2.6), 60, 304), ARR(136, 306, 170, 306), G(fro, 222, 306, 1.25)]
art += [cap(X, y_, t, 13) for X, y_, t in ((60, 118, "Fertilized egg"), (174, 118, "2 cells"), (288, 118, "8 cells"), (360, 118, "Morula"), (402, 254, "Blastula"), (288, 254, "Gastrula"), (174, 256, "Neurula"), (102, 238, "Tail bud"), (66, 350, "Tadpole"), (222, 350, "Frog"))]
add("Embryology", "frog-development", "Development of the frog",
    "The egg has much yolk at the lower (vegetal) pole, so cleavage is complete but unequal (holoblastic unequal).",
    460, 358, art, [
        ("Fertilized egg", "The dark upper half is the animal pole and the pale lower half is the vegetal pole. The grey crescent appears opposite the point where the sperm entered.", 18, 24, "I"),
        ("2-cell stage", "The first cleavage is vertical and passes through both poles.", 134, 24, "I"),
        ("8-cell stage", "The third cleavage is horizontal, above the equator. It gives 4 small micromeres and 4 large megameres.", 248, 24, "I"),
        ("Morula", "A solid ball of cells like a mulberry.", 444, 24, "I"),
        ("Blastula", "A hollow ball. Its cavity, the blastocoel, lies in the upper half.", 446, 164, "I"),
        ("Gastrula", "Cells move inwards and form ectoderm, mesoderm and endoderm. The yolk plug fills the blastopore.", 326, 164, "I"),
        ("Neurula", "The neural plate folds into the neural tube, which becomes the brain and spinal cord.", 214, 164, "I"),
        ("Tail bud stage", "Head, tail and external gills begin to show. The embryo then hatches.", 22, 164, "I"),
        ("Tadpole", "Swims with its tail, breathes with gills and eats plants.", 14, 276, "I"),
        ("Adult frog", "In metamorphosis the tail and gills go, and legs and lungs form. The hormone thyroxine controls this.", 282, 284, "I"),
    ])

art = [E(200, 180, 164, fill="#8fb4ec", sw=2.8), E(200, 180, 146, fill="#f7b8b2", sw=1.8), P("M200 48C290 48 330 120 330 180C330 214 322 246 304 266C290 238 262 232 240 246C150 300 70 250 70 180C70 108 110 48 200 48Z", "#fbeebb", sw=2),
       P("M300 258C318 226 322 190 316 158C300 86 236 62 188 70C130 82 112 118 126 150C140 176 190 168 224 178C262 190 284 222 300 258Z", "#fff", sw=2.2), P("M96 150C78 190 84 232 120 254C104 220 100 184 112 158C108 150 100 144 96 150Z", "#dcecfb", sw=1.8),
       *(E(X, y_, r, fill="#f3dc8e", sw=1.2) for X, y_, r in ((180, 212, 13), (210, 226, 13), (150, 206, 12), (166, 236, 13), (196, 250, 12), (140, 232, 11), (236, 218, 12), (120, 200, 9))),
       P("M296 250C314 262 326 276 326 286L300 312C286 306 272 288 268 272C270 254 284 246 296 250Z", "#f3dc8e", sw=2.2), P("M200 40C268 42 316 86 326 148", s="#d9665c", sw=7, x='stroke-linecap="round"')]
add("Embryology", "frog-gastrula", "Frog gastrula (cut lengthwise)",
    "In gastrulation the single layer of the blastula becomes three germ layers. All organs come from these layers.",
    400, 350, art, [
        ("Ectoderm", "The outer layer. It forms the skin epidermis, brain, spinal cord and nerves.", 44, 132),
        ("Blastocoel", "The old cavity. It becomes small and disappears.", 96, 190),
        ("Mesoderm", "The middle layer. It forms muscles, bones, heart, blood and kidneys.", 86, 272),
        ("Endoderm (yolk cells)", "The inner layer. It forms the lining of the gut, liver, pancreas and lungs.", 164, 236),
        ("Notochord cells", "Part of the roof of the archenteron. They make the ectoderm above form the nervous system (induction).", 298, 88),
        ("Archenteron", "The new cavity, which becomes the gut.", 232, 120),
        ("Dorsal lip of blastopore", "Cells roll in here. It is Spemann's primary organizer.", 312, 250),
        ("Yolk plug", "Pale yolk cells that fill the blastopore.", 304, 292),
        ("Ventral lip of blastopore", "The lower edge of the blastopore.", 276, 316),
    ])
