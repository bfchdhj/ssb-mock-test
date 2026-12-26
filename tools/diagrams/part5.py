"""Botany."""
from random import Random

import kit
from kit import *

kit.SUBJECT = "Botany"
rnd = Random(11)
blob = lambda cx, cy, r, n=12, j=.06, ry=None: [pt(cx, cy, r * (1 + rnd.uniform(-j, j)), 360 * i / n, (ry or r) * (1 + rnd.uniform(-j, j))) for i in range(n)]
tube = lambda d, w, f, s=INK: P(d, s=s, sw=w + 4, x='stroke-linecap="round" stroke-linejoin="round"') + P(d, s=f, sw=w, x='stroke-linecap="round" stroke-linejoin="round"')
chl = lambda X, y, k=1, r=0: G(E(0, 0, 25, 13, "#7fc46f", sw=1.8) + "".join(R(X_, -5, 8, 10, "#3f8a3a", 1.5, sw=.8) for X_ in (-16, -4, 8)), X, y, k, r)
UC, UA, UM, UR, UP = "Plant cell", "Plant anatomy", "Flower and seed", "Reproduction", "Photosynthesis"

art = [R(10, 10, 400, 340, "#cfe8bd", 26, sw=3), R(24, 24, 372, 312, "#f3faec", 20, s=LEAF, sw=2.4), P(spline([(150, 84), (270, 70), (352, 110), (362, 200), (330, 282), (220, 296), (130, 270), (112, 180)]), "#d6ebfa", s=DEEP, sw=2.2),
       E(76, 96, 38, 34, "#cdbcf0", sw=2.4), E(84, 90, 11, fill="#7a5fc0"), *(chl(X, y, 1, r) for X, y, r in ((190, 48, 4), (300, 44, -6), (56, 206, 84), (374, 250, 88), (250, 316, 2), (150, 314, -5))),
       G(E(0, 0, 21, 11, "#f6b48f", sw=1.8) + P("M-13 -5L-10 4M-5 6L-3 -5M4 -6L6 5M12 5L13 -4", s="#c9653a", sw=2.4), 84, 262, 1, 20), G(E(0, 0, 21, 11, "#f6b48f", sw=1.8) + P("M-13 -5L-10 4M-5 6L-3 -5M4 -6L6 5M12 5L13 -4", s="#c9653a", sw=2.4), 368, 78, 1, 60),
       *(P(f"M{52 + k * 3} {142 + k * 9}Q86 {152 + k * 9} {116 - k * 3} {138 + k * 9}", s="#4f8fd0", sw=4) for k in range(3)), *(P(f"M{52 + k * 7} {300 + k * 7}Q80 {288 + k * 7} {108 - k * 5} {302 + k * 7}", s="#e0a92b", sw=4) for k in range(3)),
       *(R(X, y, w, h, "#f3faec", 0, s=LEAF, sw=1.4) for X, y, w, h in ((8, 140, 18, 9), (8, 230, 18, 9), (394, 160, 18, 9), (230, 8, 9, 18), (230, 334, 9, 18)))]
add(UC, "plant-cell", "Plant cell", "A plant cell differs from an animal cell in three things: a cell wall, plastids and one large vacuole.", 420, 360, art, [
    ("Nucleus", "Holds DNA and controls the work of the cell. The vacuole pushes it to one side.", 60, 104),
    ("Endoplasmic reticulum", "A network of membranes that makes and carries proteins and lipids.", 62, 156),
    ("Plasmodesma", "A fine thread of cytoplasm through the wall. It joins neighbouring cells.", 16, 234),
    ("Mitochondrion", "Makes ATP by respiration.", 78, 262),
    ("Golgi body", "Called dictyosome in plants. It packs materials and helps to form the cell plate.", 72, 304),
    ("Cell wall", "A strong outer wall made mainly of cellulose. It gives shape and protects.", 404, 50),
    ("Tonoplast", "The membrane round the vacuole.", 352, 112),
    ("Large vacuole", "Filled with cell sap (water, salts, sugars, pigments). It keeps the cell firm (turgid).", 290, 180),
    ("Plasma membrane", "A living membrane inside the wall. It controls what enters and leaves.", 396, 206),
    ("Chloroplast", "A green plastid with chlorophyll. Food is made here by photosynthesis.", 374, 262),
    ("Cytoplasm", "The living jelly in which the organelles lie.", 340, 318),
])

gran = lambda X, y, n: "".join(R(X, y - i * 9, 44, 8, "#4f9a48", 4, sw=1.4) for i in range(n))
art = [E(230, 130, 216, 112, "#b9e0a8", sw=3), E(230, 130, 203, 100, "#eef8e6", s=LEAF, sw=2.2), P("M96 118H150M190 100H250M294 126H340M120 168H196M250 172H300M190 128Q240 140 300 120", s="#4f9a48", sw=4), gran(74, 136, 5), gran(148, 122, 5), gran(250, 130, 6), gran(338, 146, 5), gran(120, 190, 4), gran(196, 200, 4), gran(296, 196, 4),
       E(368, 96, 14, 8, "#fff", sw=1.6), E(214, 62, 13, 8, sw=2.4, s=DEEP), *(E(X, y, 2.6, fill=RED, s="none") for X, y in ((170, 60), (300, 62), (62, 170), (400, 150), (262, 214), (330, 214), (110, 76), (380, 180)))]
add(UC, "chloroplast", "Chloroplast (cut open)", "The kitchen of the plant cell. It has its own DNA and 70S ribosomes, so it can make some of its own proteins.", 460, 260, art, [
    ("Outer membrane", "Smooth and freely permeable to small molecules.", 34, 82),
    ("Granum", "A pile of thylakoids, like a pile of coins. The light reaction takes place here.", 82, 122),
    ("Thylakoid", "One flat sac. Its membrane holds chlorophyll.", 124, 188),
    ("Stroma", "The clear fluid. The dark reaction (Calvin cycle) takes place here with the enzyme RuBisCO.", 100, 206),
    ("DNA", "A small circular DNA.", 226, 62, "R"),
    ("Starch grain", "Stores the sugar that has been made.", 376, 94),
    ("Inner membrane", "Controls what passes in and out.", 426, 104),
    ("Ribosomes", "70S type. They make proteins.", 400, 150),
    ("Stroma lamella", "A membrane that joins two grana.", 280, 172, "R"),
])

# leaf
art = [R(0, 20, 440, 330, "#f4faee", s="none", sw=0), P("M0 26H440", s="#c9a24a", sw=7)]
for i in range(9):
    art.append(R(i * 49, 30, 49, 30, "#e6f5df", 6, sw=1.8))
for i in range(15):
    X = i * 29.4 + 1
    art.append(R(X, 62, 26, 84, "#a5d595", 11, sw=1.8) + "".join(E(X + (7 if j % 2 else 19), 76 + j * 11.5, 4.2, 5.2, "#3f8a3a", sw=.8) for j in range(6)))
for X, y, r in ((30, 178, 24), (84, 206, 24), (30, 244, 22), (92, 262, 22), (136, 174, 22), (320, 176, 23), (372, 204, 25), (418, 172, 21), (418, 244, 22), (366, 262, 22), (314, 254, 19), (144, 270, 17)):
    art.append(P(spline(blob(X, y, r, 9, .14)), "#c3e3b5", sw=1.8) + "".join(E(*pt(X, y, r * .62, a), 4.2, 3.4, "#3f8a3a", sw=.8) for a in range(20, 380, 72)))
art += [E(226, 206, 56, 52, "#fdf0d2", sw=2.2), *(E(X, y, r, fill="#f3a49c", sw=1.6) for X, y, r in ((204, 186, 9), (226, 178, 11), (248, 186, 9), (214, 203, 7), (238, 203, 7), (226, 194, 5))), *(E(X, y, 5.5, fill="#8fb4ec", sw=1.4) for X, y in ((204, 224), (216, 230), (228, 232), (240, 229), (250, 222), (211, 239), (223, 242), (236, 240)))]
for i in range(9):
    if i not in (5,):
        art.append(R(i * 49, 290, 49 if i != 4 else 40, 28, "#e6f5df", 6, sw=1.8))
art += [P("M236 304C240 288 258 286 262 294C258 302 258 312 262 318C252 324 238 318 236 304Z", "#8fcf7e", sw=1.8), P("M294 304C290 288 272 286 268 294C272 302 272 312 268 318C278 324 292 318 294 304Z", "#8fcf7e", sw=1.8), P("M0 322H252M280 322H440", s="#c9a24a", sw=4), ARR(265, 346, 265, 290, DEEP, 2)]
add(UA, "leaf-section", "Dicot leaf cut across", "A dorsiventral leaf: the upper side is different from the lower side. Between them lies the green tissue, the mesophyll.", 440, 350, art, [
    ("Cuticle", "A waxy layer. It reduces loss of water.", 24, 26),
    ("Upper epidermis", "One layer of colourless cells without chloroplasts. It protects and lets light pass.", 24, 46),
    ("Palisade tissue", "Long, close cells with many chloroplasts. Most of the food is made here.", 16, 112),
    ("Spongy tissue", "Loose, round cells below the palisade. Gases move easily between them.", 24, 192),
    ("Air space", "Lets carbon dioxide, oxygen and water vapour move inside the leaf.", 62, 232),
    ("Lower epidermis", "The lower skin. It has most of the stomata.", 20, 304),
    ("Xylem", "Lies on the upper side of the vein. It brings water and minerals.", 248, 186),
    ("Phloem", "Lies on the lower side of the vein. It carries away food.", 250, 222),
    ("Bundle sheath", "A layer of cells round the vein.", 278, 226),
    ("Guard cell", "Two guard cells open and close the stoma.", 288, 304),
    ("Stoma", "A pore for exchange of gases and for transpiration.", 266, 328, "R"),
])

art = []
for d in ((10, 20, 110, 60), (130, 8, 120, 56), (268, 24, 110, 64), (6, 240, 116, 62), (134, 262, 116, 54), (266, 238, 112, 62)):
    X, y, w, h = d
    art.append(P(spline([(X, y + h / 2), (X + 12, y), (X + w / 2, y + 5), (X + w - 12, y - 2), (X + w, y + h / 2), (X + w - 14, y + h), (X + w / 2, y + h - 5), (X + 12, y + h + 2)]), "#f1f8ea", sw=2) + E(X + w * .3, y + h * .5, 7, fill="#cdbcf0", sw=1.4))
art += [P("M24 160C30 92 120 74 190 76C260 74 352 92 358 160C352 226 262 246 190 244C120 246 30 226 24 160Z", "#d9efcd", sw=2.2), P("M190 82C120 82 78 110 78 160C78 210 120 238 190 238C168 214 166 190 174 160C166 130 168 106 190 82Z", "#8fcf7e", sw=2.6), P("M190 82C260 82 302 110 302 160C302 210 260 238 190 238C212 214 214 190 206 160C214 130 212 106 190 82Z", "#8fcf7e", sw=2.6),
        P("M190 88C172 110 170 134 178 160C170 188 172 210 190 232C208 210 210 188 202 160C210 134 208 110 190 88Z", "#fff", s=INK, sw=4), *(E(X, y, 7, 5, "#3f8a3a", sw=1) for X, y in ((110, 130), (132, 112), (104, 178), (128, 206), (150, 120), (150, 200), (270, 130), (248, 112), (276, 178), (252, 206), (230, 122), (230, 200))), E(124, 158, 12, fill="#cdbcf0", sw=1.8), E(256, 158, 12, fill="#cdbcf0", sw=1.8)]
add(UA, "stoma", "Stoma (surface view)", "Stomata open when the guard cells take in potassium ions and water and become turgid. They close when water is lost.", 384, 320, art, [
    ("Subsidiary cell", "A neighbour cell that helps the guard cells.", 42, 172),
    ("Guard cell", "Kidney-shaped in dicots and dumb-bell shaped in grasses.", 94, 146),
    ("Chloroplast", "Guard cells have chloroplasts; other epidermal cells do not.", 128, 206),
    ("Epidermal cell", "An ordinary cell of the leaf skin.", 60, 276),
    ("Thin outer wall", "It stretches when the cell swells, and so the pore opens.", 294, 130),
    ("Nucleus", "Each guard cell has one nucleus.", 258, 158),
    ("Stomatal pore", "The opening for gases and water vapour.", 192, 176, "R"),
    ("Thick inner wall", "It bends instead of stretching.", 204, 196, "R"),
])

ring = lambda c, r, n, size, f, sw=1.3, ry=None: "".join(E(*pt(c, c, r, 360 * i / n), size, ry or size, f, sw=sw, rot=360 * i / n) for i in range(n))
c = 200
art = [*(P("M" + " ".join(f"{v:.0f}" for v in pt(c, c, 172, a)) + "Q" + " ".join(f"{v:.0f}" for v in (*pt(c, c, 188, a + 3), *pt(c, c, 198, a - 2))), s=INK, sw=5, x='stroke-linecap="round"') for a in range(8, 360, 24)), E(c, c, 176, fill="#f0d9b0", sw=2), ring(c, 170, 56, 9.5, "#f7e6c8", 1.3), E(c, c, 160, fill="#fdf4e1", sw=1)]
for r, n, s_ in ((149, 44, 9.8), (128, 38, 9.8), (107, 32, 9.6)):
    art.append(ring(c, r, n, s_, "#fffaf0", 1.2))
art += [E(c, c, 95, fill="#fde7c4", sw=1), ring(c, 88, 38, 7, "#ffd97a", 1.6), ring(c, 74, 34, 6, "#fff", 1.2), E(c, c, 67, fill="#fbf3e2", s="none", sw=0)]
for a in (45, 135, 225, 315):
    art += [E(*pt(c, c, 12 + k * 14, a), 11 - k * 1.7, fill="#f3a49c", sw=1.6) for k in range(4)] + [E(*pt(c, c, 50 + dr, a + 45 + da), 5, fill="#8fb4ec", sw=1.3) for dr, da in ((0, -11), (0, 0), (0, 11), (9, -6), (9, 6))]
add(UA, "dicot-root", "Dicot root cut across", "In a root the xylem and phloem lie on separate radii (radial bundles). Dicot roots have 2 to 6 xylem groups.", 400, 400, art, [
    ("Root hair", "A long outgrowth of an epidermal cell. It takes in water and minerals.", *map(round, pt(c, c, 190, 200))),
    ("Epiblema", "The outermost layer, without a cuticle.", *map(round, pt(c, c, 170, 180))),
    ("Cortex", "Many layers of thin-walled cells that store food.", *map(round, pt(c, c, 128, 158))),
    ("Endodermis", "The innermost layer of the cortex. Its Casparian strips make water pass through the cells.", *map(round, pt(c, c, 88, 0))),
    ("Pericycle", "The layer just inside. Side roots grow from it.", *map(round, pt(c, c, 74, -32))),
    ("Xylem", "Carries water upwards. The small first vessels lie outside (exarch).", *map(round, pt(c, c, 40, 45))),
    ("Phloem", "Carries food. It lies between the arms of the xylem.", *map(round, pt(c, c, 54, 90)), "R"),
])


def vb(X, y, k, rot):
    return G(P("M-20 -30Q0 -48 20 -30L16 -20Q0 -30 -16 -20Z", "#c9b8a0", sw=1.6) + P("M-17 -18Q0 -28 17 -18L15 -4Q0 -8 -15 -4Z", "#8fb4ec", sw=1.6) + R(-15, -4, 30, 6, "#8fcf7e", 2, sw=1.3) + P("M-15 2H15L9 34Q0 40 -9 34Z", "#f7c4bd", sw=1.6) + "".join(E(a, b, r, fill="#ee8b84", sw=1.2) for a, b, r in ((-7, 9, 4.4), (4, 10, 4.4), (-3, 19, 3.6), (5, 21, 3.4), (0, 29, 2.8))), X, y, k, rot)


art = [*(P("M" + " ".join(f"{v:.0f}" for v in pt(c, c, 180, a)) + "L" + " ".join(f"{v:.0f}" for v in pt(c, c, 196, a)), s=INK, sw=3, x='stroke-linecap="round"') for a in range(10, 360, 30)), E(c, c, 180, fill="#dff0d4", sw=2.6), ring(c, 175, 72, 6.4, "#eef8e6", 1.2), ring(c, 161, 58, 7.5, "#a5d595", 1.4), ring(c, 146, 40, 8.6, "#f1f8ea", 1.1), ring(c, 129, 40, 7.4, "#fff3c4", 1.4), E(c, c, 121, fill="#fffdf6", sw=1)]
art += [E(X, y, 11, fill="#fffaf0", s="#cbbf9d", sw=1.2) for X, y in [(200 + i * 21 + (j % 2) * 10, 200 + j * 19) for i in range(-3, 4) for j in range(-3, 4)] if (X - 200)**2 + (y - 200)**2 < 56**2]
art += [vb(*pt(c, c, 88, a), 1, a + 90) for a in range(0, 360, 45)]
add(UA, "dicot-stem", "Young dicot stem cut across", "In a dicot stem the vascular bundles stand in a ring. They are open: a strip of cambium lets the stem grow thicker.", 400, 400, art, [
    ("Hair (trichome)", "A many-celled hair that reduces loss of water.", *map(round, pt(c, c, 192, 190))),
    ("Epidermis", "The outer layer with a cuticle.", *map(round, pt(c, c, 175, 215))),
    ("Hypodermis", "Collenchyma cells below the epidermis. They make the young stem strong but flexible.", *map(round, pt(c, c, 161, 160))),
    ("Cortex", "Thin-walled cells that store food.", *map(round, pt(c, c, 146, 180))),
    ("Endodermis", "The innermost layer of the cortex. It has starch grains, so it is called the starch sheath.", *map(round, pt(c, c, 129, 202))),
    ("Bundle cap", "Hard fibres (sclerenchyma) that protect the bundle.", *map(round, pt(c, c, 125, -45))),
    ("Phloem", "Lies on the outer side. It carries food.", *map(round, pt(c, c, 100, -5))),
    ("Cambium", "A strip of dividing cells between phloem and xylem.", *map(round, pt(c, c, 89, 8))),
    ("Xylem", "Lies on the inner side. It carries water. The first vessels are inside (endarch).", *map(round, pt(c, c, 74, 45))),
    ("Medullary ray", "Thin-walled cells between two bundles.", *map(round, pt(c, c, 88, 68)), "R"),
    ("Pith", "The central part. It stores food.", 206, 206, "R"),
])

mb = E(0, 0, 21, 27, "#dcc7a2", sw=1.8) + E(0, 0, 16, 22, "#fdf4e1", sw=1.1) + E(0, -11, 9, 7, "#8fb4ec", sw=1.3) + E(-7, 2, 5.5, fill="#ee8b84", sw=1.3) + E(7, 2, 5.5, fill="#ee8b84", sw=1.3) + E(0, 9, 3, fill="#ee8b84", sw=1) + E(0, 16, 4.4, fill="#fff", sw=1)
art = [E(170, 190, 164, fill="#f6fbf0", sw=2.6), "".join(E(*pt(170, 190, 159, a), 6, fill="#eef8e6", sw=1.2) for a in range(0, 360, 5)), "".join(E(*pt(170, 190, 146, a), 6.4, fill="#c9b8a0", sw=1.4) for a in range(0, 360, 6))]
for r, n, k in ((122, 20, .5), (92, 12, .66), (58, 7, .7), (22, 3, .62)):
    art += [G(mb, *(round(v) for v in pt(170, 190, r, 360 * i / n + r)), k, 360 * i / n + r + 90) for i in range(n)]
art += [L(196, 150, 356, 82, INK, 1.4), L(196, 232, 356, 298, INK, 1.4), E(400, 190, 116, fill="#fff", sw=2.6), G(mb, 400, 190, 3.6)]
add(UA, "monocot-stem", "Monocot stem cut across (maize)", "The vascular bundles are scattered and closed (without cambium), so the stem does not grow thicker. The circle shows one bundle magnified.", 520, 384, art, [
    ("Epidermis", "The outer layer with a thick cuticle.", 14, 162),
    ("Hypodermis", "Hard sclerenchyma cells. They make the stem strong.", 28, 224),
    ("Vascular bundle", "Smaller and more crowded near the outside.", 58, 130),
    ("Ground tissue", "Thin-walled cells. There is no separate cortex or pith.", 120, 300),
    ("Phloem", "On the outer side of the bundle.", 412, 146),
    ("Bundle sheath", "A ring of hard cells round the bundle.", 470, 180),
    ("Metaxylem", "Two large vessels. With the small ones they form a Y.", 426, 200),
    ("Protoxylem", "The first small vessel, on the inner side.", 402, 224),
    ("Water cavity", "A space formed where the first xylem breaks down.", 404, 250),
])

pet = "M196 262C130 250 60 190 60 110C62 84 88 80 104 96C150 140 186 200 200 256Z"
sep = "M194 276C150 286 100 272 74 236C110 236 160 244 196 264Z"
mir = lambda d, f, s_=INK: P(d, f, s_) + G(P(d, f, s_), 420, 0, "-1 1")
sta = lambda x1, y1, X, y, r: P(f"M{x1} 266Q{(x1 + X) / 2} {(y + 300) / 2 - 30} {X} {y + 14}", s=INK, sw=6) + P(f"M{x1} 266Q{(x1 + X) / 2} {(y + 300) / 2 - 30} {X} {y + 14}", s="#e9d8b8", sw=3.4) + G(E(-6, 0, 7, 15, YEL, sw=1.6) + E(6, 0, 7, 15, YEL, sw=1.6), X, y, 1, r)
art = [mir(pet, "#f7b8d0"), mir(sep, "#8fcf7e"), P("M198 300L198 392L222 392L222 300Z", "#a5d595", sw=2.2), P("M178 270Q210 258 242 270L230 306Q210 318 190 306Z", "#b9e0a8", sw=2.2), sta(190, 268, 134, 116, -18), sta(196, 266, 166, 96, -8), sta(230, 268, 286, 116, 18), sta(224, 266, 254, 96, 8),
       P("M184 268C172 240 180 208 204 194L204 92L216 92L216 194C240 208 248 240 236 268Z", "#cfe8bd", sw=2.4), P("M196 262C188 240 192 222 210 214C228 222 232 240 224 262Z", "#fff", sw=1.6), E(203, 246, 6, 9, "#f6c48e", sw=1.4), E(217, 246, 6, 9, "#f6c48e", sw=1.4), E(210, 229, 6, 8, "#f6c48e", sw=1.4), E(210, 84, 20, 12, "#e9a24b", sw=2)]
add(UM, "flower", "Flower cut lengthwise", "A complete flower has four whorls on the thalamus: calyx, corolla, androecium and gynoecium.", 420, 400, art, [
    ("Petal (corolla)", "Coloured leaves that attract insects.", 74, 122),
    ("Anther", "Makes pollen grains, the male part.", 130, 110),
    ("Filament", "The stalk of the stamen. Stamens together form the androecium.", 150, 196),
    ("Sepal (calyx)", "Green outer leaves that protect the bud.", 96, 246),
    ("Thalamus", "The swollen tip of the stalk on which all whorls stand.", 192, 298),
    ("Stigma", "The sticky tip that receives pollen grains.", 224, 82),
    ("Style", "The tube that joins stigma and ovary. The pollen tube grows through it.", 213, 146),
    ("Ovary", "The lower part of the carpel (gynoecium). It becomes the fruit.", 238, 230),
    ("Ovule", "Becomes the seed after fertilization.", 220, 248),
    ("Pedicel", "The stalk of the flower.", 220, 360),
])

art = [P("M160 28C230 28 282 90 282 190C282 280 236 346 172 352C166 344 154 344 148 352C84 346 38 280 38 190C38 90 90 28 160 28Z", "#e9d8b8", sw=2.6), P("M160 44C218 44 262 100 262 190C262 270 226 326 170 338L160 352L150 338C94 326 58 270 58 190C58 100 102 44 160 44Z", "#f7ecd6", sw=2), P("M160 62C206 62 242 110 242 190C242 262 210 306 160 322C110 306 78 262 78 190C78 110 114 62 160 62Z", "#fff7e6", sw=1.6),
       P("M160 86C196 90 216 130 214 190C212 246 194 288 160 296C126 288 108 246 106 190C104 130 124 90 160 86Z", "#dcecfb", sw=2.4), P("M130 28L120 0H200L190 28Z", "#d9c3a0", sw=2.2), *(E(X, y, 15, fill="#cfe8bd", sw=1.8) + E(X, y, 5, fill=LEAF, s="none") for X, y in ((138, 116), (182, 116), (160, 104))), E(160, 176, 12, fill=ORG, sw=1.8), E(160, 200, 12, fill=ORG, sw=1.8),
       E(160, 246, 15, 20, "#ee8b84", sw=2), E(160, 252, 6, fill="#7d2f3a", s="none"), E(134, 262, 12, 18, "#cdbcf0", sw=1.8, rot=12), E(186, 262, 12, 18, "#cdbcf0", sw=1.8, rot=-12), P("M154 338L160 352L166 338", s=INK, sw=2)]
add(UR, "ovule", "Ovule and embryo sac", "The ripe embryo sac has 7 cells and 8 nuclei. In double fertilization one male nucleus joins the egg and the other joins the two polar nuclei.", 320, 368, art, [
    ("Funicle", "The stalk that joins the ovule to the ovary wall.", 130, 12),
    ("Chalaza", "The base of the ovule, opposite the micropyle.", 130, 54),
    ("Outer and inner coat", "Two integuments. They become the seed coat.", 48, 176),
    ("Nucellus", "The tissue that feeds the embryo sac.", 92, 224),
    ("Synergids", "Two helper cells beside the egg. They guide the pollen tube.", 130, 264),
    ("Micropyle", "A small pore through which the pollen tube usually enters.", 156, 348),
    ("Antipodal cells", "Three cells at the chalaza end. They soon die.", 188, 116),
    ("Embryo sac", "The female gametophyte.", 206, 152),
    ("Polar nuclei", "Two nuclei in the centre. With one male nucleus they form the endosperm (3n).", 170, 188),
    ("Egg cell", "Joins one male nucleus and forms the zygote (2n), which becomes the embryo.", 168, 244),
])

art = [P("M196 26C110 8 26 66 26 176C26 288 110 346 190 326C176 296 170 262 186 224C196 200 196 160 186 130C176 100 180 58 196 26Z", "#c98f5a", sw=2.8), P("M184 42C112 30 44 82 44 176C44 270 112 324 174 312C162 280 158 250 172 214C182 188 180 158 170 128C160 98 168 66 184 42Z", "#f7e6c0", sw=2.2),
       P("M170 128C196 128 222 140 240 166C246 178 238 190 226 188C206 184 192 190 172 214C182 188 180 158 170 128Z", "#fff3d6", sw=2.2), P("M178 142C160 120 130 112 108 124C120 140 138 142 150 146C132 150 120 160 118 174C140 178 160 168 176 160Z", "#a5d595", sw=2.2), E(180, 246, 7, 17, "#7d4a24", sw=1.8, rot=8)]
add(UM, "bean-seed", "Dicot seed (gram or bean), opened", "The food is stored in two thick seed leaves. There is no endosperm in the ripe seed (exalbuminous).", 270, 344, art, [
    ("Seed coat", "Two layers, testa and tegmen. They protect the seed.", 34, 144),
    ("Cotyledon", "A thick seed leaf full of food. A dicot seed has two; one is removed here.", 76, 220),
    ("Plumule", "The young shoot.", 128, 132),
    ("Epicotyl", "The part of the axis above the seed leaves.", 172, 146, "R"),
    ("Radicle", "The young root. It comes out first.", 230, 170),
    ("Hypocotyl", "The part of the axis below the seed leaves.", 198, 172),
    ("Hilum", "The scar where the seed was joined to the fruit.", 181, 248, "R"),
])

art = [P("M150 16C230 16 282 76 280 168C276 260 214 330 150 350C86 330 24 260 20 168C18 76 70 16 150 16Z", "#d9a94a", sw=2.8), P("M150 30C222 30 266 84 264 168C260 250 206 312 150 332C94 312 40 250 36 168C34 84 78 30 150 30Z", "#f0c36a", sw=1.6), P("M150 42C212 42 252 90 250 168C246 244 200 298 150 318C100 298 54 244 50 168C48 90 88 42 150 42Z", "#fff6d8", sw=1.6),
       P("M126 122C176 122 206 170 200 236C196 276 174 300 150 316C120 306 96 286 84 262C112 244 126 190 126 122Z", "#cfe8bd", sw=2.4), P("M112 152C130 150 142 170 140 206L120 208C108 190 104 168 112 152Z", "#8fcf7e", sw=2), P("M118 166C128 170 134 188 132 206L122 206C116 192 114 178 118 166Z", "#5fa85a", sw=1.5), R(118, 206, 24, 26, "#e6f5df", 3, sw=1.8), P("M116 232H144C152 262 148 292 134 306C118 292 110 262 116 232Z", "#f7d9c9", sw=2), P("M122 234H138C142 254 140 274 132 288C124 274 120 254 122 234Z", "#e9a59b", sw=1.5)]
add(UM, "maize-seed", "Maize grain cut lengthwise", "A monocot grain. It is a one-seeded fruit (caryopsis) and most of its food is in the endosperm.", 300, 360, art, [
    ("Coleoptile", "A sheath that covers the young shoot.", 110, 160),
    ("Plumule", "The young shoot.", 126, 186),
    ("Radicle", "The young root.", 130, 254),
    ("Coleorhiza", "A sheath that covers the young root.", 118, 276),
    ("Fruit wall and seed coat", "Joined together into one skin.", 268, 104),
    ("Aleurone layer", "Living cells rich in protein. They make enzymes when the grain sprouts.", 256, 150),
    ("Endosperm", "The store of starch, with three sets of chromosomes (3n).", 200, 96),
    ("Scutellum", "The single, shield-shaped seed leaf. It passes food to the embryo.", 182, 212),
])

art = [R(10, 60, 440, 220, "#dff0d4", 60, sw=3), sun(60, 24, 14) if "sun" in globals() else star(60, 26, 28, 12, 0, "#f0a92b", 18, 3) + E(60, 26, 15, fill=YEL), ARR(76, 44, 108, 98, "#f0a92b", 4),
       *(R(74, 176 - i * 15, 104, 13, "#4f9a48", 6, sw=1.6) for i in range(5)), E(336, 160, 56, fill="#fff", s="#4f8a48", sw=3), ARR(388, 138, 392, 156, "#4f8a48", 3), ARR(284, 184, 279, 166, "#4f8a48", 3), T(336, 156, "Calvin", 16), T(336, 176, "cycle", 16),
       ARR(188, 126, 270, 126, RED, 3), T(228, 116, "ATP, NADPH", 14), ARR(270, 200, 188, 200, "#8a72c6", 3), T(230, 220, "ADP, NADP", 14), ARR(100, 316, 112, 200, DEEP, 3), T(96, 334, "Water (H₂O)", 15), ARR(156, 200, 176, 316, DEEP, 3), T(200, 334, "Oxygen (O₂)", 15), ARR(330, 36, 334, 96, "#6b6f8e", 3), T(330, 26, "Carbon dioxide (CO₂)", 15), ARR(340, 222, 346, 316, "#c98a1a", 3), T(356, 334, "Glucose", 15)]
add(UP, "photosynthesis", "Photosynthesis", "6CO₂ + 12H₂O → C₆H₁₂O₆ + 6O₂ + 6H₂O, in light and with chlorophyll.", 460, 344, art, [
    ("Light", "Chlorophyll takes in mostly blue and red light and reflects green.", 104, 28, "I"),
    ("Light reaction", "In the grana. Light splits water (photolysis) and gives ATP, NADPH and oxygen.", 54, 140, "I"),
    ("ATP and NADPH", "Carry energy and hydrogen to the dark reaction.", 230, 144, "I"),
    ("Dark reaction", "The Calvin cycle in the stroma. It does not need light directly. RuBisCO fixes carbon dioxide to RuBP.", 416, 160, "I"),
    ("Oxygen", "Comes from water, not from carbon dioxide. It leaves through the stomata.", 196, 296, "I"),
    ("Glucose", "The sugar made by the plant. It is stored as starch.", 372, 296, "I"),
])
