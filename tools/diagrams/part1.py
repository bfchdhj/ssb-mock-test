"""Protozoa to Nemathelminthes."""
from kit import *

# ── Paramecium ──
BODY = [(150, 18), (192, 40), (210, 95), (208, 160), (218, 230), (224, 300), (208, 375), (160, 436), (118, 392), (92, 320),
        (86, 250), (92, 180), (90, 110), (108, 45)]


def shrink(pts, d):
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    hx, hy = max(abs(p[0] - cx) for p in pts), max(abs(p[1] - cy) for p in pts)
    return [(cx + (X - cx) * (hx - d) / hx, cy + (y - cy) * (hy - d) / hy) for X, y in pts]


def cv(cx, cy):
    return "".join(E(*pt(cx, cy, 21, a), 9, 2.6, SKY, DEEP, 1.4, rot=a) for a in range(0, 360, 45)) + E(cx, cy, 13, fill=SKY, s=DEEP)


art = [hairs(BODY, 6.5, 11), P(spline(BODY), SAND, sw=3), P(spline(shrink(BODY, 11)), "#fdf4e1", s="#b99b62", sw=1.3)]
for X, y, nx, ny in along(BODY, 15):
    art.append(L(X - 3.5 * nx, y - 3.5 * ny, X - 10 * nx, y - 10 * ny, "#9a6b2f", 2.6))
art += [P("M95 90C112 120 128 160 136 214C140 236 132 244 120 236C104 210 90 170 90 130Z", "#f2c98c", sw=1.8),
        P("M124 232C126 256 142 262 146 284C140 292 130 288 126 274C120 258 112 248 112 236Z", "#e9b36d", sw=1.8),
        cv(156, 74), cv(160, 372),
        P("M170 196C200 196 204 262 180 276C158 286 146 268 160 252C172 238 152 230 152 214C152 202 160 196 170 196Z", PUR, sw=2),
        E(154, 238, 7, fill="#7a5fc0")]
for X, y, r in ((142, 306, 9), (184, 306, 10), (196, 160, 9), (168, 134, 8), (118, 318, 8), (190, 340, 7)):
    art += [E(X, y, r, fill="#d9efcd", sw=1.6), E(X - 2, y, 2, fill=LEAF, s="none"), E(X + 3, y + 2, 2, fill=LEAF, s="none")]
art += [P("M100 336L120 326L118 346Z", "#d79a55", sw=1.5)]
add("Protozoa", "paramecium", "Paramecium: structure",
    "Paramecium caudatum is a one-celled, slipper-shaped animal of fresh water. The front end is blunt and the hind end is pointed.",
    300, 450, art, [
        ("Cilia", "Tiny hair-like threads all over the body. They beat like oars and move the animal, and they also sweep food in.", 82, 60),
        ("Pellicle", "The thin, firm but flexible outer covering. It keeps the slipper shape.", 91, 140),
        ("Oral groove", "A shallow groove on one side that leads food towards the mouth.", 112, 170),
        ("Cytostome", "The cell mouth. Food enters the cell here.", 122, 236),
        ("Cytopharynx", "A short tube (gullet) after the mouth. A food vacuole forms at its end.", 134, 270),
        ("Food vacuole", "A small bubble with food inside. Food is digested in it while it moves round the cell (cyclosis).", 118, 318),
        ("Cytopyge", "The cell anus. Undigested food is thrown out at this fixed point.", 108, 337),
        ("Trichocysts", "Small rods under the pellicle. They shoot out threads for defence and for holding on.", 200, 66),
        ("Contractile vacuole", "Collects extra water and pumps it out (osmoregulation). There are two, one near each end.", 158, 74, "R"),
        ("Micronucleus", "The small nucleus. It controls heredity and reproduction (conjugation).", 155, 238, "R"),
        ("Macronucleus", "The large kidney-shaped nucleus. It controls the daily work of the cell, such as feeding and growth.", 182, 262),
        ("Ectoplasm", "The clear, firm outer layer of cytoplasm. It holds the trichocysts.", 213, 330),
        ("Radiating canals", "Narrow canals round the contractile vacuole. They collect water and pour it into the vacuole.", 176, 383),
        ("Endoplasm", "The inner, granular cytoplasm. It holds the nuclei and food vacuoles.", 168, 172),
    ])


def slip(cx, cy, sc=.4, fill=SAND):
    q = [(cx + (X - 155) * sc, cy + (y - 227) * sc) for X, y in BODY]
    return hairs(q, 6, 5, sw=1) + P(spline(q), fill, sw=2)


ma = lambda X, y, a=9, b=15, r=0: E(X, y, a, b, PUR, rot=r)
mi = lambda X, y, r=4: E(X, y, r, fill="#7a5fc0", sw=1.2)
art = [slip(70, 110, .46), ma(74, 110), mi(60, 110),
       ARR(114, 110, 138, 110), slip(184, 110, .46), ma(190, 110, 8, 32), P("M172 84C168 100 168 122 172 138", s="#7a5fc0"), mi(172, 82), mi(172, 140),
       ARR(228, 110, 252, 110)]
W = [(300, 14), (322, 34), (326, 74), (312, 110), (326, 146), (322, 186), (302, 208), (280, 184), (274, 146), (288, 110), (274, 74), (280, 34)]
art += [hairs(W, 6, 5, sw=1), P(spline(W), SAND), ma(304, 70, 8, 20), ma(304, 152, 8, 20), P("M304 90L302 132", s="#8a72c6", sw=3), mi(289, 62), mi(289, 160),
        ARR(342, 110, 366, 110), slip(404, 56, .27), slip(404, 166, .27), ma(408, 56, 7, 11), mi(396, 56), ma(408, 166, 7, 11), mi(396, 166)]
for i, c in enumerate(("Parent cell", "Nuclei divide", "Pinching", "Daughters")):
    art.append(cap((70, 184, 302, 404)[i], 246, c, 15))
add("Protozoa", "paramecium-fission", "Paramecium: transverse binary fission",
    "This is asexual reproduction. One Paramecium divides across its middle and gives two equal daughters.",
    460, 256, art, [
        ("Parent Paramecium", "The animal stops feeding and gets ready to divide.", 70, 30, "I"),
        ("Micronucleus divides", "It divides by mitosis, with a spindle inside the nucleus, so both daughters get the same chromosomes.", 160, 30, "I"),
        ("Macronucleus divides", "It becomes long and simply pinches into two. This is amitosis: no spindle is formed.", 206, 30, "I"),
        ("Constriction", "A groove forms round the middle, at right angles to the long axis, and grows deeper.", 338, 88, "I"),
        ("Daughter cells", "Two small Paramecia. Each makes the missing organelles and grows to full size.", 440, 110, "I"),
    ])

art = []
XY = [(80, 74), (230, 74), (380, 74), (80, 260), (230, 260), (380, 260)]
for i, (X, y) in enumerate(XY):
    if i < 5:
        art += [slip(X - 21, y, .3), G(slip(0, 0, .3), X + 21, y, "-1 1")]
    else:
        art += [slip(X, y, .3)]
X, y = XY[0]
art += [ma(X - 22, y - 8, 7, 14), ma(X + 22, y - 8, 7, 14), mi(X - 20, y + 20), mi(X + 20, y + 20)]
X, y = XY[1]
for s in (-1, 1):
    art += [mi(X + s * a, y + b, 3.6) for a, b in ((16, -28), (26, -28), (16, -14), (26, -14))] + [E(X + s * 22, y + 18, 7, 10, "#efe8fb", "#a795d6", 1.5, x='stroke-dasharray="3 3"')]
X, y = XY[2]
for s in (-1, 1):
    art += [E(X + s * 14, y - 6, 4.5, fill=ORG, sw=1.2), E(X + s * 28, y - 6, 4.5, fill="#7a5fc0", sw=1.2)] + [E(X + s * a, y + 24, 2.5, fill="none", s="#a795d6", sw=1.3) for a in (14, 22, 30)]
X, y = XY[3]
for s in (-1, 1):
    art += [E(X + s * 28, y - 8, 4.5, fill="#7a5fc0", sw=1.2)]
art += [E(X - 8, y - 14, 4.5, fill=ORG, sw=1.2), E(X + 8, y + 4, 4.5, fill=ORG, sw=1.2), ARR(X - 2, y - 14, X + 18, y - 14, RED, 2), ARR(X + 2, y + 4, X - 18, y + 4, RED, 2)]
X, y = XY[4]
art += [E(X - 24, y, 6.5, fill=RED, sw=1.4), E(X + 24, y, 6.5, fill=RED, sw=1.4)]
X, y = XY[5]
art += [E(X + a, y + b, 5, 6, PUR, sw=1.3) for a, b in ((-6, -24), (7, -24), (-6, -8), (7, -8))] + [mi(X, y + 12, 4)] + [E(X + a, y + 28, 2.6, s="#a795d6", sw=1.3) for a in (-8, 0, 8)]
art += [ARR(130, 74, 176, 74), ARR(280, 74, 326, 74),]
for k, c in enumerate(("Pairing", "Meiosis", "Pronuclei", "Exchange", "Fusion", "8 nuclei")):
    art.append(cap(XY[k][0], XY[k][1] + 82, c, 15))
art += [P("M424 92C452 130 452 164 420 172L60 172C44 172 44 180 46 192", s=INK, x='stroke-dasharray="5 5"'), ARR(46, 184, 47, 196), ARR(130, 260, 176, 260), ARR(284, 260, 340, 260)]
add("Protozoa", "paramecium-conjugation", "Paramecium: conjugation",
    "This is the sexual process. Two animals of different mating types join for some hours, exchange nuclear material and separate.",
    460, 350, art, [
        ("Two conjugants pair", "They join by their oral surfaces, and a bridge of cytoplasm forms between them.", 80, 10, "I"),
        ("Meiosis of micronucleus", "The micronucleus divides by meiosis and gives four haploid nuclei. The macronucleus breaks up and disappears.", 230, 10, "I"),
        ("Two pronuclei form", "Three of the four nuclei die. The last one divides into a stationary (female) and a migratory (male) pronucleus.", 380, 10, "I"),
        ("Exchange", "Each migratory pronucleus (orange) crosses into the partner.", 80, 196, "I"),
        ("Zygote nucleus", "The two pronuclei fuse and form a diploid zygote nucleus (synkaryon). The partners now separate and are called ex-conjugants.", 230, 196, "I"),
        ("Eight nuclei", "The zygote nucleus divides three times and gives 8 nuclei: 4 become macronuclei, 3 die and 1 stays as the micronucleus. Two cell divisions then give 4 small Paramecia from each ex-conjugant.", 380, 196, "I"),
    ])

# ── Sycon ──
OUT = [(132, 60), (96, 130), (72, 220), (76, 310), (112, 390), (150, 436), (190, 436), (228, 390), (264, 310), (268, 220), (244, 130), (208, 60)]
art = [P("M132 60C100 120 72 170 70 250C68 330 110 400 150 440L190 440C230 400 272 330 270 250C268 170 240 120 208 60Z", "#f3d3a2", sw=2.5),
       P("M146 60C140 130 134 190 134 250C134 320 146 370 170 400C194 370 206 320 206 250C206 190 200 130 194 60Z", SKY, sw=2)]
import math
for i in range(8):
    y = 128 + i * 31
    ox = 100 * math.sin(math.pi * min(1, (y - 20) / 440)) ** .8
    ix = 36 if y < 300 else 36 - (y - 300) * .16
    for s in (-1, 1):
        a, b = 170 + s * (ix - 1), 170 + s * (ox - 10)
        art.append(P(f"M{a:.0f} {y - 4}L{a + s * 6:.0f} {y - 7}L{b - s * 6:.0f} {y - 7}Q{b:.0f} {y} {b - s * 6:.0f} {y + 7}L{a + s * 6:.0f} {y + 7}L{a:.0f} {y + 4}", "#fff", sw=1.5))
        n = int(abs(b - a) // 8)
        for j in range(1, n):
            art += [E(a + s * (4 + j * 8), y - 5, 2.6, fill=RED, s="none"), E(a + s * (4 + j * 8), y + 5, 2.6, fill=RED, s="none")]
        if i < 7:
            yy = y + 15.5
            o2 = 100 * math.sin(math.pi * min(1, (yy - 20) / 440)) ** .8
            art.append(P(f"M{170 + s * (o2 + 1):.0f} {yy - 3}L{170 + s * (ix + 12):.0f} {yy - 4}Q{170 + s * (ix + 8):.0f} {yy} {170 + s * (ix + 12):.0f} {yy + 4}L{170 + s * (o2 + 1):.0f} {yy + 3}", BLUE, s=DEEP, sw=1.3))
            art.append(L(170 + s * (o2 + 3), yy + 9, 170 + s * (o2 + 16), yy + 2, "#7c6a48", 1.6))
art += [L(130 + i * 10, 60, 124 + i * 11.5, 26, "#7c6a48", 2) for i in range(9)] + [E(170, 60, 38, 8, "#e9c48b"), E(170, 60, 24, 5, SKY, sw=1.6)]
art += [ARR(170, 330, 170, 250, DEEP), ARR(170, 200, 170, 110, DEEP), ARR(170, 50, 170, 8, DEEP), ARR(34, 252, 66, 252, DEEP), ARR(306, 252, 274, 252, DEEP), R(146, 436, 48, 10, "#b99b62", 4)]
add("Porifera", "sycon", "Sycon: canal system (cut lengthwise)",
    "Sycon is a small marine sponge. Water enters through many small pores and leaves through one large opening. This is the syconoid canal system.",
    340, 456, art, [
        ("Oscular fringe", "Long needle-like spicules round the osculum. They keep small animals out.", 134, 38),
        ("Osculum", "The large opening at the top. Water leaves the body here.", 160, 60, "L"),
        ("Dermal ostia", "Tiny pores on the outer surface. Water enters through them.", 82, 175),
        ("Incurrent canal", "Carries water inwards from the ostia. It is lined with flat cells and ends blindly.", 96, 206),
        ("Radial canal", "A pocket of the body wall lined with collar cells. Feeding takes place here.", 104, 283),
        ("Holdfast", "The base by which the sponge is fixed to a rock or shell.", 152, 441),
        ("Spongocoel", "The central cavity. It collects water from all radial canals.", 178, 160),
        ("Choanocytes", "Collar cells with a flagellum (red dots). They make the water current and catch food.", 236, 257),
        ("Internal ostium", "The opening through which a radial canal pours water into the spongocoel.", 206, 221),
        ("Prosopyles", "Very small pores between an incurrent canal and a radial canal.", 238, 243.5),
        ("Spicules", "Needles of calcium carbonate that form the skeleton.", 270, 338),
        ("Water current", "Ostia → incurrent canal → prosopyle → radial canal → internal ostium → spongocoel → osculum.", 290, 252),
    ])

# ── Aurelia ──
c = 200
art = []
for i in range(120):
    a = i * 3
    if a % 45 not in (0, 3, 42):
        art.append(L(*pt(c, c, 168, a), *pt(c, c, 186 + (i % 3) * 3, a + 2), "#c06a86", 1.5))
pts = []
for i in range(8):
    b = i * 45
    pts += [pt(c, c, 160, b), pt(c, c, 172, b + 10.5), pt(c, c, 173, b + 22.5), pt(c, c, 172, b + 34.5)]
art.append(P(spline(pts), "#fbdfe8", sw=2.5))
art.append(E(c, c, 150, s="#d58aa5", sw=2.2))
for i in range(16):
    a = i * 22.5
    art.append(L(*pt(c, c, 74, a), *pt(c, c, 150, a), "#d58aa5", 1.8))
    if i % 2 == 0:
        for k in (-7, 7):
            art.append(P(f"M{pt(c, c, 100, a)[0]:.0f} {pt(c, c, 100, a)[1]:.0f}Q{pt(c, c, 124, a + k)[0]:.0f} {pt(c, c, 124, a + k)[1]:.0f} {pt(c, c, 150, a + k)[0]:.0f} {pt(c, c, 150, a + k)[1]:.0f}", s="#d58aa5", sw=1.5))
for a in (45, 135, 225, 315):
    X, y = pt(c, c, 56, a)
    art.append(G(P("M-20 14C-34 -26 34 -26 20 14", s="#8c3a78", sw=11, x='stroke-linecap="round"') + P("M-20 14C-34 -26 34 -26 20 14", s="#e08cc4", sw=7, x='stroke-linecap="round"') + E(0, 8, 6, fill="#fff", sw=1.4), round(X), round(y), 1, a + 90))
for a in (0, 90, 180, 270):
    art.append(G(P("M12 -12C50 -20 80 -14 124 0C80 14 50 20 12 12Z", "#fff4d6", sw=2) + P("M14 0L118 0", s="#c79a3a", sw=1.6) + "".join(L(30 + k * 10, -14 + k * .9, 32 + k * 10, -20 + k, "#c79a3a", 1.4) + L(30 + k * 10, 14 - k * .9, 32 + k * 10, 20 - k, "#c79a3a", 1.4) for k in range(9)), c, c, 1, a))
art.append(R(c - 13, c - 13, 26, 26, "#7a2f55", 5))
for i in range(8):
    X, y = pt(c, c, 163, i * 45)
    art.append(E(X, y, 5, fill=ORG, sw=1.6))
add("Coelenterata", "aurelia", "Aurelia (jelly fish): view from below",
    "Aurelia aurita is the common jelly fish. The body is an umbrella of jelly with four-part (tetramerous) radial symmetry.",
    400, 400, art, [
        ("Umbrella", "The saucer-shaped body. It opens and closes to swim.", 74, 108),
        ("Mouth", "A square opening in the centre. It serves as both mouth and anus.", 194, 194, "L"),
        ("Oral arms", "Four long folded arms round the mouth. They carry stinging cells and pass food to the mouth.", 100, 200),
        ("Gonads", "Four horse-shoe shaped sex organs. The sexes are separate.", 156, 250, "L"),
        ("Tentacles", "Many short threads on the margin, with stinging cells.", 88, 344),
        ("Rhopalium", "One of 8 sense organs in the marginal notches. It has a statocyst for balance and eye spots for light. The 8 lie at the ends of the branched canals.", *map(round, pt(c, c, 163, 315))),
        ("Marginal notch", "A small cut in the margin where a rhopalium lies, between two marginal lappets.", *map(round, pt(c, c, 160, 0))),
        ("Radial canals", "Canals that carry food from the stomach to the margin. There are 16: 8 branched and 8 unbranched.", *map(round, pt(c, c, 128, 22.5))),
        ("Circular canal", "The ring canal at the margin. It joins all the radial canals.", *map(round, pt(c, c, 150, 35))),
        ("Subgenital pit", "A small pit below each gonad on the under surface.", 243, 243),
    ])

flow = lambda pts, s=INK: "".join(ARR(*p, s) for p in pts)
jelly = lambda X, y, k=1: G(P("M-44 6C-44 -44 44 -44 44 6Q33 14 22 6Q11 14 0 6Q-11 14 -22 6Q-33 14 -44 6Z", "#fbdfe8") + "".join(L(-40 + i * 8, 8, -42 + i * 8.4, 22, "#c06a86", 1.4) for i in range(11)) + P("M-10 8C-14 24 -6 34 -12 48M0 8C2 26 -4 36 2 50M10 8C14 24 6 34 14 48", s="#c79a3a", sw=3) + E(-14, -10, 7, 5, "#e08cc4", sw=1.4) + E(14, -10, 7, 5, "#e08cc4", sw=1.4), X, y, k)
polyp = lambda k=0: P("M-10 40C-14 10 -20 -4 -18 -14L18 -14C20 -4 14 10 10 40Z", "#fde7c4") + "".join(L(-16 + i * 6.4, -14, -26 + i * 10.4, -38, "#c79a3a", 2) for i in range(6)) + R(-16, 38, 32, 6, "#b99b62", 3)
strob = "".join(P(f"M{-22 + i} {-30 + i * 14}Q0 {-20 + i * 14} {22 - i} {-30 + i * 14}L{16 - i} {-22 + i * 14}Q0 {-14 + i * 14} {-16 + i} {-22 + i * 14}Z", "#fbdfe8", sw=1.8) for i in range(5)) + P("M-9 38L-7 48L7 48L9 38Z", "#fde7c4") + R(-16, 48, 32, 6, "#b99b62", 3)
eph = "".join(P("M-7 -10L-9 -30L-3 -38L0 -31L3 -38L9 -30L7 -10Z", "#fbdfe8", sw=1.6, x=f'transform="rotate({a})"') for a in range(0, 360, 45)) + E(0, 0, 14, fill="#f6b9cd") + R(-4, -4, 8, 8, "#7a2f55", 1)
pla = [(0, -26), (13, -12), (14, 8), (0, 24), (-14, 8), (-13, -12)]
art = [jelly(230, 58, 1.05), E(400, 130, 20, fill="#fde7c4"), E(400, 130, 7, fill=ORG), G(hairs(pla, 5, 6, sw=1.2) + P(spline(pla), "#fde7c4") + P(spline([(X * .55, y * .6) for X, y in pla]), "#f6c48e", sw=1.3), 386, 268, 1, 20),
       G(polyp(), 230, 330), G(strob, 76, 262), G(eph, 70, 122, .95),
       flow([(290, 60, 374, 106), (404, 160, 396, 232), (356, 292, 270, 330), (190, 334, 110, 304), (72, 214, 70, 170), (112, 98, 172, 68)]),
       cap(230, 134, "Medusa (adult)", 15), cap(400, 98, "Zygote", 15), cap(386, 324, "Planula", 15), cap(230, 396, "Scyphistoma", 15), cap(66, 342, "Strobila", 15), cap(48, 80, "Ephyra", 15)]
add("Coelenterata", "aurelia-life-cycle", "Aurelia: life cycle",
    "The life cycle has a free-swimming medusa and a small fixed polyp stage (scyphistoma). The medusa reproduces sexually and the polyp asexually.",
    460, 404, art, [
        ("Medusa", "The adult jelly fish, male or female. It makes eggs or sperms.", 296, 24, "I"),
        ("Zygote", "Formed when a sperm joins an egg. It develops in the folds of the oral arms of the mother.", 436, 130, "I"),
        ("Planula", "A small ciliated larva. It swims for some time and then fixes itself to a rock.", 428, 268, "I"),
        ("Scyphistoma", "A small polyp with tentacles, also called hydratuba. It feeds and forms buds.", 280, 368, "I"),
        ("Strobila", "The polyp divides across into a pile of discs. This is called strobilation.", 118, 254, "I"),
        ("Ephyra", "A young eight-armed jelly fish set free from the strobila. It grows into the medusa.", 18, 122, "I"),
    ])

# ── Fasciola ──
LEAF_ = [(130, 14), (150, 36), (170, 62), (214, 100), (232, 170), (222, 260), (190, 360), (130, 462), (70, 360), (38, 260), (28, 170), (46, 100), (90, 62), (110, 36)]
base = [P(spline(LEAF_), "#f6cfae", sw=2.6)]
suck = E(130, 24, 9, fill="#fff"), E(130, 86, 14, fill="#fff", sw=2.4), E(130, 86, 6, fill="#d98a6a", sw=1.4)
gut = []
for s in (-1, 1):
    gut.append(P(f"M130 54C{130 + s * 14} 62 {130 + s * 24} 80 {130 + s * 24} 110C{130 + s * 24} 220 {130 + s * 16} 340 {130 + s * 6} 420", s="#5c8a4a", sw=5))
    for i in range(11):
        y = 106 + i * 28
        w_ = (92 if i < 6 else 92 - (i - 5) * 13) * (.72 if i == 0 else 1)
        X = 130 + s * (24 - i * 1.4)
        gut.append(P(f"M{X:.0f} {y}C{X + s * w_ * .3:.0f} {y + 2} {X + s * w_ * .5:.0f} {y + 10} {130 + s * w_:.0f} {y + 12}M{X + s * w_ * .35:.0f} {y + 5}L{X + s * w_ * .55:.0f} {y - 6}", s="#5c8a4a", sw=3.2, x='stroke-linecap="round"'))
art = base + gut + [L(130, 34, 130, 54, "#5c8a4a", 5), E(130, 42, 6, 8, "#c96b54"), *suck, E(130, 112, 4, fill=RED, sw=1.2), P("M130 160L130 456", s=DEEP, sw=2.4), E(130, 459, 4, fill=DEEP, sw=1.2)]
add("Platyhelminthes", "fasciola", "Fasciola (liver fluke): outside and food canal",
    "Fasciola hepatica is a flat, leaf-like parasite of the bile ducts of sheep and cattle. The food canal has a mouth but no anus.",
    260, 474, art, [
        ("Mouth and oral sucker", "The sucker at the front holds on to the host. The mouth lies in its centre.", 124, 24),
        ("Pharynx", "A muscular bulb that sucks in blood and bile.", 128, 43, "L"),
        ("Intestinal caeca", "Two main branches of the intestine with many side branches. They end blindly and carry food to all parts.", 74, 172),
        ("Body wall (tegument)", "The outer covering, with small spines. It protects the fluke from the digestive juices of the host.", 40, 262),
        ("Head cone", "The pointed front part of the body.", 162, 56),
        ("Ventral sucker", "Also called the acetabulum. It is larger and is used only for holding on.", 140, 88),
        ("Gonopore", "The common opening of the male and female organs. In life it lies just in front of the ventral sucker.", 130, 112, "R"),
        ("Excretory canal", "The main canal that collects waste from the flame cells.", 130, 300, "R"),
        ("Excretory pore", "The opening at the hind end. Waste leaves here.", 133, 459, "R"),
    ])

vit = "".join(E(130 + s * (72 + 12 * math.sin(i * 2.1)) * min(1, (420 - (120 + i * 13)) / 170 + .25), 120 + i * 13, 5.5, 4, "#e3b341", "#8a6412", 1.1) for s in (-1, 1) for i in range(23))
test = "".join(P(f"M130 {y}C{130 + s * 14} {y - 8} {130 + s * 24} {y + 6} {130 + s * 44} {y - 6}M{130 + s * 20} {y}L{130 + s * 34} {y + 14}M{130 + s * 10} {y - 2}L{130 + s * 20} {y - 16}", s="#7fa6d8", sw=5, x='stroke-linecap="round"') for y in (262, 330) for s in (-1, 1))
art = base + [vit, test, P("M126 262C112 220 118 170 126 112M134 330C152 260 146 170 134 112", s=DEEP, sw=2.2),
              P("M132 208C168 200 176 186 150 180C104 174 96 160 128 152C162 146 160 134 134 130L130 112", s="#c9862e", sw=9, x='stroke-linecap="round"'), P("M132 208C168 200 176 186 150 180C104 174 96 160 128 152C162 146 160 134 134 130L130 112", s="#ffe0a3", sw=5),
              P("M132 212L156 218M156 218L176 208M156 218L178 222M156 218L172 234", s=RED, sw=6, x='stroke-linecap="round"'), E(130, 212, 9, fill="#f3a6b4"),
              P(f"M58 216L122 214M202 216L138 214", s="#8a6412", sw=2), *suck, E(130, 112, 4.5, fill=RED, sw=1.3), E(130, 104, 9, 12, "none", DEEP, 1.6)]
add("Platyhelminthes", "fasciola-reproduction", "Fasciola: reproductive organs",
    "Fasciola is hermaphrodite: each animal has both male and female organs. They are drawn as seen through the body from the upper side.",
    260, 474, art, [
        ("Common genital atrium", "The small chamber where male and female ducts open.", 128, 112, "L"),
        ("Uterus", "A coiled tube filled with eggs. It opens at the genital atrium.", 108, 164),
        ("Vitelline glands", "Many small yellow glands at the sides. They make yolk and the egg shell material.", 58, 250),
        ("Testes", "Two much-branched organs, one behind the other. They make sperms.", 92, 326),
        ("Cirrus sac", "Holds the cirrus (the copulating organ) and the seminal vesicle.", 138, 104),
        ("Vasa deferentia", "Two thin ducts that carry sperms from the testes forwards.", 147, 240),
        ("Mehlis' gland", "A round gland (shell gland) where the egg gets its shell.", 136, 212),
        ("Ovary", "A single branched organ on the right side of the fluke. It makes eggs.", 176, 222),
        ("Vitelline duct", "Carries yolk from the vitelline glands to the middle.", 192, 216),
    ])

snail = lambda k=1: P("M-46 26C-40 14 -20 16 0 16L30 18C44 20 52 26 44 30L-40 30Z", "#d9c3a0") + P("M-26 16C-34 -24 24 -34 30 0C34 22 -4 26 -8 6C-10 -8 12 -10 12 2", "#c99a5b", sw=2.4) + L(38, 18, 48, 6) + L(32, 17, 40, 4)
eg = E(0, 0, 20, 28, "#f7e3a1") + P("M-13 -21Q0 -14 13 -21", sw=2.4) + E(0, 4, 8, fill="#e0b64a", sw=1.3)
mir_ = [(0, -30), (12, -20), (14, 0), (7, 28), (-7, 28), (-14, 0), (-12, -20)]
mir = hairs(mir_, 5, 7, sw=1.2) + P(spline(mir_), "#d8ecc9") + E(-4, -12, 3, fill=INK, s="none") + E(4, -12, 3, fill=INK, s="none") + E(0, 10, 4, fill=LEAF, s="none")
spo = P(spline([(0, -30), (15, -14), (12, 12), (2, 32), (-14, 14), (-13, -14)]), "#e7e2f7") + E(0, -10, 6, fill=PUR, sw=1.3) + E(3, 10, 5, fill=PUR, sw=1.3) + E(-6, 2, 4, fill=PUR, sw=1.3)
red = P("M0 -36C10 -36 11 -26 10 -14L18 -6L10 0L10 16L18 26L8 24C6 38 -6 38 -8 24L-18 26L-10 16L-10 0L-18 -6L-10 -14C-11 -26 -10 -36 0 -36Z", "#f3d3a2") + E(0, -28, 5, fill="#c96b54", sw=1.3) + E(0, -4, 6, fill=PUR, sw=1.3) + E(0, 14, 6, fill=PUR, sw=1.3)
cer = P("M0 12C10 22 -10 34 0 46C6 54 -4 60 0 68", s=INK, sw=5) + P("M0 -26C18 -22 18 12 0 14C-18 12 -18 -22 0 -26Z", "#f6cfae") + E(0, -19, 4, fill="#fff", sw=1.4) + E(0, -2, 5, fill="#fff", sw=1.4) + P("M-4 -13L-9 6M4 -13L9 6", s="#5c8a4a", sw=2)
met = L(-34, 34, 24, -40, LEAF, 5) + L(-10, 36, 6, -44, LEAF, 4) + E(2, 0, 17, fill="#fff3c4", sw=3) + E(2, 0, 11, fill="#f6cfae", sw=1.4)
adu = G("".join([P(spline(LEAF_), "#f6cfae", sw=6), P("M130 54L130 400M130 160L70 190M130 160L190 190M130 250L66 280M130 250L196 280", s="#5c8a4a", sw=9)]), -36, -62, .27)
art = [G(adu, 70, 80, .92), G(eg, 215, 72), G(mir, 350, 72), G(snail(), 380, 206, 1.15), G(spo, 262, 206, .95), G(red, 160, 206), G(cer, 62, 200, .95), G(met, 80, 336), G(snail(), 380, 206, .001),
       flow([(118, 70, 182, 70), (248, 70, 318, 70), (362, 116, 372, 152), (326, 206, 294, 206), (238, 206, 190, 206), (130, 206, 92, 206), (62, 282, 70, 300)]),
       P("M150 336L240 336", s=INK, sw=2.5, x='stroke-dasharray="6 5"'), ARR(236, 336, 254, 336)]
sheep = P("M-52 0C-62 -34 -16 -46 6 -36C32 -44 48 -20 40 2C34 22 -40 26 -52 0Z", "#fff") + P("M36 -20C52 -34 68 -22 66 -8C62 4 46 4 38 -4Z", "#c9b8a0") + E(54, -16, 2.2, fill=INK, s="none") + "".join(L(X, 14, X, 40, INK, 4) for X in (-34, -20, 14, 28))
art += [G(sheep, 316, 330), P("M330 372C330 412 14 420 10 384L10 130C10 112 16 106 26 98", s=INK, x='stroke-dasharray="6 5"', sw=2), ARR(24, 104, 34, 92),
        *(cap(X, y, t, 14) for X, y, t in ((70, 14, "Adult fluke"), (215, 14, "Egg"), (350, 14, "Miracidium"), (400, 264, "Snail"), (262, 264, "Sporocyst"), (160, 264, "Redia"), (112, 250, "Cercaria"), (84, 388, "Metacercaria"), (316, 282, "Sheep")))]
add("Platyhelminthes", "fasciola-life-cycle", "Fasciola: life cycle",
    "Two hosts are needed: sheep or cattle (final host) and a fresh water snail, Lymnaea (intermediate host).",
    460, 412, art, [
        ("Adult", "Lives in the bile ducts of the sheep and lays thousands of eggs.", 118, 38, "I"),
        ("Egg", "Has a lid (operculum). It leaves the sheep with the dung and hatches in water.", 246, 40, "I"),
        ("Miracidium", "A ciliated larva with eye spots. It swims and bores into a snail within about a day.", 392, 48, "I"),
        ("Snail (Lymnaea)", "The intermediate host. The next three stages develop in it.", 440, 176, "I"),
        ("Sporocyst", "A simple sac in the snail. Its germ cells form rediae.", 288, 172, "I"),
        ("Redia", "Has a mouth, pharynx and short gut. It forms more rediae or cercariae.", 188, 172, "I"),
        ("Cercaria", "Has a tail and two suckers. It leaves the snail and swims to water plants.", 92, 172, "I"),
        ("Metacercaria", "The cercaria loses its tail and makes a cyst on grass. This is the infective stage for sheep.", 118, 312, "I"),
        ("Sheep", "Eats grass with cysts. The young flukes pass through the gut wall and liver to the bile ducts (liver rot).", 396, 304, "I"),
    ])

# ── Ascaris ──
def worm(pts, w, fill="#f4c9b4"):
    d = spline(pts, False)
    return P(d, s=INK, sw=w + 4, x='stroke-linecap="round"') + P(d, s=fill, sw=w, x='stroke-linecap="round"') + P(d, s="#e2a68c", sw=1.6)


fem = [(100, 24), (86, 100), (98, 190), (84, 290), (96, 380), (90, 440)]
mal = [(232, 60), (244, 130), (230, 210), (244, 290), (234, 360), (252, 392), (276, 380), (272, 356)]
art = [worm(fem, 24), worm(mal, 17, "#f0bda5"), E(100, 14, 5, fill="#d98a6a", sw=1.4), E(94, 13, 4, fill="#d98a6a", sw=1.3), E(106, 13, 4, fill="#d98a6a", sw=1.3), E(232, 50, 5, fill="#d98a6a", sw=1.4), E(227, 49, 3.5, fill="#d98a6a", sw=1.3), E(237, 49, 3.5, fill="#d98a6a", sw=1.3),
       E(95, 42, 3, fill=INK), E(97, 160, 5, 4, RED), L(83, 160, 110, 160, INK, 1.2), E(90, 428, 3.5, fill=INK), E(236, 76, 2.8, fill=INK),
       P("M272 360L262 344M275 360L272 342", s="#8a5a12", sw=3), E(270, 364, 3.5, fill=INK), cap(96, 470, "Female", 16), cap(250, 430, "Male", 16)]
add("Nemathelminthes", "ascaris", "Ascaris: female and male",
    "Ascaris lumbricoides is the common round worm of the human small intestine. The female is longer (20-40 cm) and straight; the male is shorter (15-30 cm) with a curved tail.",
    330, 480, art, [
        ("Mouth with three lips", "One dorsal lip and two ventral lips guard the mouth.", 96, 14),
        ("Excretory pore", "A tiny opening on the lower side, just behind the mouth.", 95, 42),
        ("Lateral line", "One of four lines along the body (two lateral, one dorsal, one ventral). It marks a thick cord of the body wall.", 86, 100),
        ("Vulva", "The female genital opening, about one third of the length from the front.", 94, 160),
        ("Cuticle", "The tough, smooth outer covering. It resists the digestive juice of man.", 78, 292),
        ("Anus (female)", "A slit near the hind end. In the female only faeces leave here.", 88, 428),
        ("Male worm", "Smaller and thinner than the female.", 250, 130),
        ("Curved tail", "The hind end of the male is curved like a hook. It holds the female in mating.", 262, 396),
        ("Penial setae", "Two equal needle-like spicules that come out of the cloaca. They open the vulva in mating.", 272, 344),
        ("Cloacal aperture", "The common opening of the gut and the genital duct in the male.", 272, 365),
    ])

c = 200
art = [E(c, c, 180, fill="#e9c48b", sw=3), E(c, c, 168, fill="#f9dfb6", sw=1.4), E(c, c, 158, fill="#fdf6e6", sw=1.4)]
for i in range(72):
    a = i * 5
    if min(abs((a - q + 180) % 360 - 180) for q in (0, 90, 180, 270)) > 7:
        X, y = pt(c, c, 157, a)
        x2, y2 = pt(c, c, 128 + (i % 3) * 5, a)
        art.append(P(f"M{pt(c, c, 157, a - 2)[0]:.1f} {pt(c, c, 157, a - 2)[1]:.1f}L{x2:.1f} {y2:.1f}L{pt(c, c, 157, a + 2)[0]:.1f} {pt(c, c, 157, a + 2)[1]:.1f}Z", ROSE, sw=1.1))
for a in (0, 180):
    art += [G(P("M160 -12Q140 -16 134 0Q140 16 160 12Z", "#f9dfb6", sw=1.6) + E(145, 0, 4.5, fill="#fff", sw=1.6), c, c, 1, a)]
for a in (90, 270):
    art += [G(P("M160 -9Q146 -10 142 0Q146 10 160 9Z", "#f9dfb6", sw=1.6) + E(150, 0, 5, fill=YEL, sw=1.6), c, c, 1, a)]
art += [E(c, 170, 60, 26, "#cfe8bd", sw=2.4), E(c, 170, 44, 12, "#fff", sw=1.6)] + [L(*pt(c, 170, 58, a, 25), *pt(c, 170, 46, a, 13), "#4f8a48", 1.1) for a in range(0, 360, 10)]
for X in (150, 254):
    art += [E(X, 254, 36, fill="#f7d9e6", sw=2.4)] + [E(X + r * cos(t), 254 + r * sin(t), 5, 6, "#f3c14d", "#8a6412", 1.1) for r, n in ((0, 1), (13, 6), (26, 12)) for t in [2 * pi * k / n for k in range(n)]]
for X, y in ((112, 220), (92, 180), (120, 134), (166, 122), (236, 122), (282, 136), (306, 184), (290, 224)):
    art += [E(X, y, 11, fill="#fbe3ea", sw=1.6), star(X, y, 10, 10, 0, "#c06a86", 3, 1), E(X, y, 3, fill="#c06a86", s="none")]
for X, y in ((202, 292), (200, 216), (98, 254), (304, 258)):
    art += [E(X, y, 12, fill="#fdeef3", sw=1.6), E(X, y, 6, fill="#fff", s="#c06a86", sw=1.4)]
add("Nemathelminthes", "ascaris-section", "Ascaris: female cut across (T.S.)",
    "The body cavity is a pseudocoel: it lies between the gut and the muscles and has no lining of its own.",
    400, 400, art, [
        ("Cuticle", "The thick, non-living outer layer. It protects the worm from digestive juice.", 60, 90),
        ("Epidermis", "A thin layer below the cuticle without cell walls (syncytium). It makes the cuticle.", 46, 140),
        ("Lateral cord", "A thick part of the epidermis on each side. It holds the excretory canal.", 55, 200),
        ("Ovary", "Thin coiled tubes cut many times. Egg cells form in them.", 112, 220),
        ("Uterus", "Two wide tubes full of eggs.", 140, 262),
        ("Ventral nerve cord", "The main nerve, on the lower side.", 200, 350, "L"),
        ("Dorsal nerve cord", "A nerve along the upper side.", 200, 50, "R"),
        ("Longitudinal muscles", "One layer of long muscle cells. There are no circular muscles, so the worm bends only from side to side.", 312, 108),
        ("Intestine", "A flat tube with a wall one cell thick. It absorbs digested food of the host.", 246, 160),
        ("Pseudocoel", "The fluid-filled body cavity.", 316, 222),
        ("Oviduct", "The tube between the ovary and the uterus.", 304, 258),
    ])
