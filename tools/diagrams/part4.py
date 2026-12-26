"""Immunology, Economic Zoology, Physiology, Endocrinology."""
from random import Random

from kit import *

rnd = Random(3)
blob = lambda cx, cy, r, n=14, j=.06, ry=None: [pt(cx, cy, r * (1 + rnd.uniform(-j, j)), 360 * i / n, (ry or r) * (1 + rnd.uniform(-j, j))) for i in range(n)]
tube = lambda d, w, f, s=INK: P(d, s=s, sw=w + 4, x='stroke-linecap="round" stroke-linejoin="round"') + P(d, s=f, sw=w, x='stroke-linecap="round" stroke-linejoin="round"')

# ── Immunology ──
def arm(sx):
    b = R(4, -66, 22, 60, "#8fb4ec", 6) + R(4, -132, 22, 62, "#f6a15b", 6) + R(-24, -66, 22, 60, "#b9e0a8", 6) + R(-24, -132, 22, 62, "#ffd666", 6) + L(-3, -20, 5, -20, RED, 4) + P("M-22 -138L0 -152L24 -138L12 -170L-12 -170Z", "#cdbcf0", sw=2)
    return f'<g transform="translate({180 + sx * 14} 180) rotate({sx * 44}) scale({-sx} 1)">{b}</g>'


art = [arm(-1), arm(1), R(156, 192, 22, 64, "#8fb4ec", 6), R(182, 192, 22, 64, "#8fb4ec", 6), R(156, 260, 22, 64, "#8fb4ec", 6), R(182, 260, 22, 64, "#8fb4ec", 6), P("M166 184L166 194M194 184L194 194", s=INK, sw=5), L(168, 184, 192, 184, RED, 4), L(168, 190, 192, 190, RED, 4),
       *(E(X, y, 5, fill="#7fc46f", sw=1.4) for X, y in ((150, 218), (144, 228), (150, 238), (210, 218), (216, 228), (210, 238)))]
add("Immunology", "antibody", "Antibody (immunoglobulin G)",
    "Antibodies are Y-shaped proteins (gamma globulins) made by plasma cells, which come from B lymphocytes. Each has 4 chains: two heavy and two light (H2L2).",
    360, 336, art, [
        ("Antigen", "The foreign substance that joins the antibody.", 70, 58),
        ("Antigen-binding site", "The paratope, at the tip of each arm. It fits one epitope of the antigen like a key in a lock. IgG has two sites.", 84, 88),
        ("Variable region", "The first part of both chains (orange and yellow). It differs in each antibody and decides what is bound.", 92, 112),
        ("Light chain", "The shorter, outer chain. It is of two types: kappa and lambda.", 126, 152),
        ("Carbohydrate", "Sugar chains joined to the heavy chains. So antibodies are glycoproteins.", 144, 228),
        ("Fc region", "The stem. It binds to cells and starts the complement system. It decides the class of the antibody.", 160, 300),
        ("Fab region", "The arm that binds antigen.", 262, 100),
        ("Heavy chain", "The longer chain. It runs from the arm down to the stem.", 222, 140),
        ("Disulphide bonds", "S-S bonds (red) that join the chains.", 188, 187),
        ("Hinge region", "A flexible part. The arms can open and close here.", 196, 182),
        ("Constant region", "Almost the same in all antibodies of one class.", 194, 284),
    ])

Y = lambda X, y, k=1, rot=0, c="#3f6fd1": G(P("M0 26L0 2L-15 -17M0 2L15 -17", s=INK, sw=9, x='stroke-linecap="round" stroke-linejoin="round"') + P("M0 26L0 2L-15 -17M0 2L15 -17", s=c, sw=5.5, x='stroke-linecap="round" stroke-linejoin="round"'), X, y, k, rot)
art = [Y(76, 70, 1.3, 0, "#3f6fd1"), G(Y(0, 0, 1, 90, "#5fa85a"), 200, 70), G(Y(0, 0, 1, -90, "#5fa85a"), 264, 70), E(232, 70, 6, fill=RED), *(Y(*map(round, pt(390, 70, 30, a)), .72, a + 90, "#e98f4a") for a in range(-90, 270, 72)), E(390, 70, 9, fill=RED),
       Y(150, 214, 1.3, 0, "#8a72c6"), Y(310, 214, 1.3, 0, "#c79a1a")]
art += [cap(76, 140, "IgG", 17), cap(232, 140, "IgA", 17), cap(390, 140, "IgM", 17), cap(150, 280, "IgE", 17), cap(310, 280, "IgD", 17)]
add("Immunology", "antibody-classes", "Five classes of antibodies",
    "The class depends on the type of heavy chain: gamma, alpha, mu, epsilon and delta.",
    460, 290, art, [
        ("IgG", "The most abundant (about 75-80%). It is the only class that crosses the placenta. It gives long protection.", 30, 40, "I"),
        ("IgA", "Found in tears, saliva and mother's first milk (colostrum). In secretions two units are joined by a J chain.", 168, 30, "I"),
        ("IgM", "The largest: five units joined. It is the first to be formed after an infection.", 328, 30, "I"),
        ("IgE", "Very little in blood. It joins mast cells and causes allergy, and it acts against worms.", 104, 184, "I"),
        ("IgD", "Found on the surface of B lymphocytes as a receptor.", 264, 184, "I"),
    ])

ag = lambda X, y, r=11, c="#e98b84": E(X, y, r, fill=c, sw=1.8)
bac = lambda X, y, k=1, c="#cfe8bd": G(R(-24, -12, 48, 24, c, 12, sw=2), X, y, k)
art = [*(ag(X, y, 6) for X, y in ((40, 40), (76, 30), (110, 44), (58, 76), (94, 80), (128, 76))), *(Y(X, y, .5, r_) for X, y, r_ in ((58, 38, 80), (93, 40, -70), (76, 62, 10), (112, 64, 160), (50, 58, 200))), P("M22 100Q80 116 146 100", s="#b9bdd6", sw=2, x='stroke-dasharray="4 5"'),
       *(ag(X, y, 15, "#f7b8b2") for X, y in ((282, 38), (340, 34), (312, 80), (372, 78), (400, 40))), *(Y(X, y, .55, r_) for X, y, r_ in ((311, 34, 90), (296, 60, -30), (328, 58, 30), (343, 82, 90), (358, 56, -30), (372, 36, 90), (388, 60, 20))),
       star(82, 214, 26, 10, 0, RED, 15, 3), ag(82, 214, 17), *(Y(*map(round, pt(82, 214, 40, a)), .55, a - 90) for a in (0, 72, 144, 216, 288)),
       P(spline([(300, 180), (340, 168), (372, 186), (376, 200), (350, 204), (346, 222), (372, 232), (376, 246), (340, 268), (296, 256), (280, 218)]), "#e4daf8", sw=2.4), E(312, 224, 17, fill="#8a72c6"), bac(402, 216, .85), Y(366, 208, .4, 90), Y(366, 226, .4, 90),
       bac(180, 352, 1.5), *(E(X, y, 5, 7, "#fff", RED, 2.4) for X, y in ((164, 336), (184, 334), (204, 338))), *(ARR(X, 330, X + dx, 306, DEEP, 2) for X, dx in ((164, -6), (184, 0), (204, 6))), Y(150, 380, .5, 30), Y(206, 382, .5, -20)]
art += [cap(84, 132, "Precipitation", 15), cap(340, 132, "Agglutination", 15), cap(82, 286, "Neutralization", 15), cap(340, 296, "Opsonization", 15), cap(180, 418, "Complement lysis", 15)]
add("Immunology", "antigen-antibody-reaction", "Antigen-antibody reactions",
    "An antibody joins its own antigen by weak bonds: hydrogen bonds, ionic bonds, van der Waals forces and hydrophobic forces.",
    460, 428, art, [
        ("Precipitation", "Dissolved antigen and antibody form a net, become insoluble and settle down.", 18, 18, "I"),
        ("Agglutination", "Antigens on cells are joined into clumps. It is used for blood grouping and the Widal test.", 250, 18, "I"),
        ("Neutralization", "Antibodies cover a virus or toxin, so it cannot harm the cells.", 18, 170, "I"),
        ("Opsonization", "Antibodies coat the germ, and phagocytes then eat it easily.", 262, 170, "I"),
        ("Complement lysis", "The complex starts the complement proteins, which make holes in the germ, and it bursts.", 110, 330, "I"),
    ])

# ── Economic zoology ──
def bee(X, y, k, ab, wd, eye, wing, basket=False, col="#f0b429"):
    b = "".join(P(f"M{s * 8} {yy}L{s * 26} {yy + dy}L{s * 34} {yy + dy + 12}", s=INK, sw=2.4) for s in (-1, 1) for yy, dy in ((-6, -10), (4, 4), (12, 16)))
    if basket:
        b += "".join(E(s * 28, 34, 5.5, 8, "#ffd666", sw=1.5) for s in (-1, 1))
    b += "".join(E(s * 32, 16, wing, 10, "#e8f3fd", sw=1.6, rot=s * 38, x='fill-opacity=".85"') + E(s * 24, 26, wing * .66, 7, "#e8f3fd", sw=1.4, rot=s * 56, x='fill-opacity=".85"') for s in (-1, 1))
    b += E(0, 20 + ab / 2, wd, ab / 2 + 4, col, sw=2.2) + "".join(P(f"M{-wd * w_:.0f} {20 + ab * f:.0f}Q0 {26 + ab * f:.0f} {wd * w_:.0f} {20 + ab * f:.0f}", s="#6b4210", sw=5) for f, w_ in ((.28, .86), (.5, .97), (.72, .84)))
    b += E(0, 4, 14, 14, "#b87a24", sw=2) + E(0, -18, 11, 9, "#8a5a1c", sw=2) + "".join(E(s * 8, -19, eye, eye * 1.4, INK, sw=1) for s in (-1, 1)) + P("M-4 -26L-14 -40M4 -26L14 -40", s=INK, sw=2)
    return G(b, X, y, k)


art = [bee(80, 72, 1.12, 78, 14, 3.4, 22), bee(230, 78, .98, 44, 13, 3.6, 26, True), bee(380, 74, 1.12, 48, 18, 6.4, 32)]
hexs = ""
for i, (X, t) in enumerate(((90, "e"), (172, "l"), (254, "p"), (336, "a"))):
    hexs += P("M" + "L".join(f"{pt(X, 268, 42, a)[0]:.0f} {pt(X, 268, 42, a)[1]:.0f}" for a in range(30, 390, 60)) + "Z", "#ffe08a", sw=2.6)
art += ['<g transform="translate(0 24)">', hexs, E(90, 272, 5, 14, "#fff", sw=1.8, rot=20), P("M190 256C166 240 148 262 158 282C168 298 192 292 192 278C190 268 176 272 176 278", s=INK, sw=15, x='stroke-linecap="round"'), P("M190 256C166 240 148 262 158 282C168 298 192 292 192 278C190 268 176 272 176 278", s="#fff", sw=11, x='stroke-linecap="round"'),
        E(254, 270, 11, 25, "#fdf2dc", sw=2), E(254, 246, 9, fill="#fdf2dc", sw=2), L(246, 266, 262, 266), L(245, 276, 263, 276), bee(336, 262, .55, 40, 12, 3.4, 24), cap(90, 332, "Egg", 14), cap(172, 332, "Larva", 14), cap(254, 332, "Pupa", 14), cap(336, 332, "Adult", 14), "</g>", cap(80, 206, "Queen", 16), cap(230, 206, "Worker", 16), cap(380, 206, "Drone", 16)]
add("Economic Zoology", "honey-bee", "Honey bee: three castes and life stages",
    "Apiculture is the rearing of honey bees for honey and wax. Apis cerana indica is the common hive bee of India.",
    460, 366, art, [
        ("Queen", "One in a hive. She is the only fertile female and lays all the eggs. She is fed on royal jelly and develops in about 16 days.", 24, 24, "I"),
        ("Worker", "A sterile female. Workers build the comb, collect nectar and pollen (in the pollen basket), nurse the young and guard the hive. About 21 days.", 174, 24, "I"),
        ("Drone", "The male. It has large eyes and no sting. It grows from an unfertilized egg (n = 16). About 24 days.", 318, 24, "I"),
        ("Egg", "Hatches after 3 days. A fertilized egg gives a female.", 90, 240, "I"),
        ("Larva", "A white legless grub. All get royal jelly for the first days; only a future queen gets it all the time.", 172, 240, "I"),
        ("Pupa", "Rests in the closed cell and changes into the adult.", 254, 240, "I"),
        ("Adult", "Cuts the wax lid and comes out.", 336, 240, "I"),
    ])

leaf = lambda X, y, k=1, rot=0: G(P("M-52 0C-30 -34 26 -34 54 0C26 32 -30 32 -52 0Z", "#8fcf7e", sw=2.2) + P("M-62 0L50 0M-20 0L-4 -18M-20 0L-4 18M8 0L22 -14M8 0L22 14", s="#4f8a48", sw=1.8), X, y, k, rot)
cat = "".join(E(-46 + i * 11.5, 0 - 3 * sin(i * .8), 9.5, 11, "#f4f1e4", sw=1.8) for i in range(9)) + E(-56, -1, 8, fill="#d9c3a0", sw=1.8) + "".join(L(-44 + i * 11.5, 10, -45 + i * 11.5, 16, INK, 2) for i in (0, 1, 2, 4, 5, 6)) + P("M44 -10L52 -22", s=INK, sw=3) + E(-59, -3, 1.6, fill=INK, s="none")
moth = P("M-4 -10C-30 -40 -66 -36 -70 -22C-66 0 -36 10 -6 4Z", "#fbf5e4", sw=2) + P("M4 -10C30 -40 66 -36 70 -22C66 0 36 10 6 4Z", "#fbf5e4", sw=2) + P("M-6 2C-34 8 -44 22 -34 34C-20 38 -8 22 -4 10ZM6 2C34 8 44 22 34 34C20 38 8 22 4 10Z", "#f3ead0", sw=1.8) + E(0, 8, 10, 25, "#efe3c2", sw=2) + "".join(L(-9, y, 9, y, "#b9a67a", 1.6) for y in (8, 16, 24)) + E(0, -20, 8, fill="#efe3c2", sw=1.8) + P("M-3 -27C-10 -38 -18 -38 -22 -34M3 -27C10 -38 18 -38 22 -34", s="#8a6a3a", sw=3)
coc = E(0, 0, 25, 40, "#fdf3cf", sw=2.2) + "".join(P(f"M{-22 + i * 3} {-22 + i * 11}Q0 {-32 + i * 13} {22 - i * 3} {-18 + i * 11}", s="#e3c766", sw=1.4) for i in range(5)) + P("M-15 -8C-15 -28 15 -28 15 -8L13 14C8 32 -8 32 -13 14Z", "#b9773a", sw=2) + "".join(P(f"M-14 {y}Q0 {y + 5} 14 {y}", s=INK, sw=1.4) for y in (0, 9, 18))
art = [G(moth, 230, 62), leaf(384, 148), *(E(384 + a, 148 + b, 4, 3.4, "#fff8d8", sw=1.3) for a, b in ((-18, -6), (-6, -10), (6, -4), (-10, 5), (4, 8), (18, -8), (17, 5), (-24, 5))), leaf(236, 282, 1.05), G(cat, 236, 264, 1.05), G(coc, 72, 164),
       ARR(302, 72, 366, 106), ARR(384, 184, 312, 258), ARR(160, 270, 104, 214), ARR(84, 116, 150, 74),
       P(spline([(196, 180), (214, 166), (238, 174), (256, 162), (270, 178), (254, 190), (232, 184), (212, 192)]), s="#d9b22a", sw=2.4), ARR(108, 166, 184, 176, "#b98a1a", 2), cap(230, 122, "Silk moth", 15), cap(424, 200, "Eggs", 15), cap(236, 338, "Larva (silkworm)", 15), cap(52, 228, "Cocoon", 14), cap(232, 212, "Raw silk", 13)]
add("Economic Zoology", "silk-moth", "Mulberry silk moth: life cycle",
    "Sericulture is the rearing of silk moths. Bombyx mori gives mulberry silk. Its life cycle has complete metamorphosis.",
    460, 348, art, [
        ("Silk moth", "A cream-white moth that lives only a few days and does not feed. The female lays 300-500 eggs and dies.", 146, 28, "I"),
        ("Eggs (seed)", "Laid on mulberry leaves. They hatch in about 10-12 days.", 444, 118, "I"),
        ("Larva", "The caterpillar eats mulberry leaves day and night. It moults four times and grows for about 25-30 days.", 316, 294, "I"),
        ("Cocoon", "The larva spins a case of one long silk thread, 1,000 m or more, from its salivary (silk) glands.", 26, 126, "I"),
        ("Pupa (chrysalis)", "Rests in the cocoon for 10-15 days and changes into the moth.", 112, 134, "I"),
        ("Raw silk", "Cocoons are put in hot water to kill the pupa and loosen the gum (sericin). The thread (fibroin) is then reeled.", 286, 176, "I"),
    ], "Other silks: tasar (Antheraea mylitta), muga (Antheraea assamensis) and eri (Philosamia ricini, fed on castor).")

def carp(X, y, k, col, mouth="t", deep=1.0):
    h = 24 * deep
    b = P(f"M-52 {4 if mouth != 'b' else 8}C-36 {-h} 6 {-h - 2} 38 -4L62 -22L56 0L62 22L38 5C8 {h} -34 {h - 2} -52 {4 if mouth != 'b' else 8}Z", col, sw=2.2) + P(f"M-14 {-h + 3}L6 {-h - 14}L20 {-h + 9}Z", col, sw=1.8) + P(f"M-12 {h - 5}L0 {h + 8}L6 {h - 8}Z", col, sw=1.6)
    b += E(-36, -4, 3.6, fill="#fff", sw=1.4) + E(-36, -4, 1.6, fill=INK, s="none") + P(f"M-26 {-h * .55:.0f}Q-18 2 -26 {h * .6:.0f}", s=INK, sw=1.8) + "".join(P(f"M{-10 + i * 12} -6q5 6 0 12", s=INK, sw=1, x='opacity=".45"') for i in range(4))
    return G(b, X, y, k)


art = [R(0, 30, 460, 300, "#cfe9f8", s="none"), R(0, 126, 460, 100, "#aed8f0", s="none"), R(0, 226, 460, 104, "#8fc4e4", s="none"), P("M0 306Q120 292 230 306T460 302V340H0Z", "#b99263", sw=2), P("M0 30H460", s=DEEP, sw=3), P("M0 126H460M0 226H460", s="#fff", sw=1.8, x='stroke-dasharray="8 7"'),
       carp(120, 78, 1.05, "#c9cfe0", "t", 1.25), carp(330, 78, .9, "#eef1f7", "t", 1.05), carp(140, 176, 1.05, "#ee9a6a", "m"), carp(344, 178, .95, "#a9cf8a", "m", .85), *(P(f"M{X} 304Q{X - 10} 280 {X} 256Q{X + 8} 240 {X} 224", s="#4f8a48", sw=4) for X in (424, 440)),
       carp(112, 272, 1, "#d9d3c2", "b", .9), carp(262, 272, .9, "#d9a24a", "b", 1.15), G(P("M-34 4C-24 -14 6 -14 18 -4C32 0 38 12 36 20C28 12 14 12 0 12C-14 14 -28 14 -34 4Z", "#8fb4ec", sw=2) + P("M-34 2L-52 -10M-32 4L-54 2M-20 12L-34 26L-48 22M-12 13L-16 26M-4 13L-6 26M4 12L6 24M30 16L42 26", s=INK, sw=2) + E(-28, -1, 2, fill=INK, s="none"), 372, 282, .95),
       cap(162, 118, "Catla", 14), cap(372, 118, "Silver carp", 14), cap(182, 218, "Rohu", 14), cap(384, 218, "Grass carp", 14), cap(70, 326, "Mrigal", 14), cap(236, 328, "Common carp", 14), cap(376, 326, "Prawn", 14)]
add("Economic Zoology", "carp-culture", "Composite fish culture: who feeds where",
    "In composite culture (polyculture) fishes with different food are grown in one pond. No food is wasted and they do not compete.",
    460, 340, art, [
        ("Catla (Catla catla)", "Surface feeder. Its mouth is turned upwards and it eats zooplankton. The fastest growing Indian major carp.", 34, 56, "I"),
        ("Silver carp", "Hypophthalmichthys molitrix, an exotic surface feeder that eats phytoplankton.", 256, 56, "I"),
        ("Rohu (Labeo rohita)", "Column feeder of the middle water. It eats plant matter and algae.", 54, 152, "I"),
        ("Grass carp", "Ctenopharyngodon idella, an exotic fish that eats water weeds.", 268, 152, "I"),
        ("Mrigal", "Cirrhinus mrigala, a bottom feeder. It eats dead and decaying matter.", 34, 250, "I"),
        ("Common carp", "Cyprinus carpio, an exotic bottom feeder that eats almost everything.", 196, 246, "I"),
        ("Giant fresh water prawn", "Macrobrachium rosenbergii, grown at the bottom. Penaeus monodon (tiger prawn) is grown in brackish water, such as near Chilika.", 336, 250, "I"),
    ], "Catla, rohu and mrigal are the three Indian major carps.")

# ── Physiology ──
sk = "#fbe3d2"
art = [P("M88 40C86 -6 200 -12 216 40C220 64 212 78 204 92C196 106 184 112 182 128C184 144 250 146 268 176L280 470H40L52 176C70 146 124 144 126 128C124 116 108 110 100 96C90 80 88 60 88 40Z", sk, s="#d9a48c", sw=2),
       P("M112 66C124 58 160 58 170 70C164 84 124 84 112 66Z", "#c96b54", sw=2), P("M122 74C134 66 152 68 162 76L150 80L128 80Z", ROSE, sw=1.4), E(186, 70, 12, 15, "#f0c36a", sw=1.8), E(142, 96, 13, 7, "#f0c36a", sw=1.8),
       tube("M168 72C178 90 164 104 160 124L160 216", 11, "#f3a6b4"),
       P("M160 212C176 198 212 196 220 226C226 258 194 280 158 276C148 272 146 262 154 258C176 254 176 236 160 222Z", "#ee8fa0", sw=2.4),
       tube("M154 268C126 262 116 280 118 300C120 322 140 324 158 318", 12, "#f6b48a"), P("M136 296C160 276 200 292 226 280C232 290 214 304 190 302C168 304 146 312 138 306Z", "#ffd666", sw=2),
       P("M60 216C84 186 168 196 176 216C160 236 128 244 110 262C84 274 56 262 60 216Z", "#a5523c", sw=2.4), P("M104 258C96 264 96 282 106 284C116 282 116 266 112 256Z", "#7fae5e", sw=2),
       tube("M92 420L92 336C92 322 104 322 118 326C150 338 186 336 214 322C232 316 234 326 232 340L230 404C230 424 206 420 180 420C166 420 160 428 160 444", 19, "#d99a7a"), tube("M92 422L92 430", 21, "#d99a7a"), P("M90 440C86 450 94 458 88 464", s=INK, sw=7, x='stroke-linecap="round"'), P("M90 440C86 450 94 458 88 464", s="#d99a7a", sw=4, x='stroke-linecap="round"'),
       tube("M158 318C188 330 204 340 188 350C160 360 122 338 118 354C116 370 196 356 200 370C200 386 120 370 120 386C122 400 190 386 188 398C176 410 130 400 108 412", 9, "#f6b48a"), tube("M160 440L160 452", 15, "#b9795c"), E(160, 464, 7, 5, "#7d2f3a", sw=1.6)]
add("Physiology", "digestive-system", "Human digestive system",
    "The food canal is about 8-10 metres long. Food is broken into simple substances, absorbed and the rest is thrown out.",
    320, 474, art, [
        ("Mouth (buccal cavity)", "Teeth chew the food. Saliva with ptyalin (salivary amylase) changes starch into maltose.", 116, 66),
        ("Liver", "The largest gland. It makes bile, which breaks fat into small drops (emulsification).", 76, 226),
        ("Gall bladder", "Stores bile.", 102, 272),
        ("Duodenum", "The first C-shaped part of the small intestine. Bile and pancreatic juice enter here.", 118, 302),
        ("Ascending colon", "Part of the large intestine, which absorbs water.", 88, 380),
        ("Caecum", "A pouch at the start of the large intestine.", 86, 424),
        ("Appendix", "A small worm-like tube. It is a vestigial organ.", 88, 458),
        ("Salivary glands", "Three pairs: parotid (the largest), submandibular and sublingual.", 190, 68),
        ("Oesophagus", "The food pipe. It pushes food down by waves (peristalsis).", 162, 170, "R"),
        ("Stomach", "Makes gastric juice: hydrochloric acid and pepsin, which digests protein.", 204, 236),
        ("Pancreas", "Its juice has trypsin, amylase and lipase.", 214, 290),
        ("Transverse colon", "The part of the colon that crosses the belly.", 200, 328),
        ("Small intestine", "Jejunum and ileum. Digestion ends here, and villi absorb the food.", 184, 372),
        ("Descending colon", "Carries waste downwards.", 234, 380),
        ("Rectum", "Stores faeces for some time.", 164, 440, "R"),
        ("Anus", "Faeces leave the body here.", 164, 465, "R"),
    ])

art = [P("M160 134C120 118 70 180 56 262C48 312 56 342 74 344C104 330 140 326 160 318C172 280 172 170 160 134Z", "#f7b8c4", sw=2.6), P("M210 134C250 118 300 180 314 262C322 312 314 342 296 344C276 334 254 330 226 326C216 300 236 286 214 264C200 230 200 170 210 134Z", "#f7b8c4", sw=2.6),
       P("M68 226C100 216 140 226 168 212M56 288C96 262 140 258 168 268", s="#a8475a", sw=2.2), P("M204 226C236 226 276 262 316 292", s="#a8475a", sw=2.2),
       P("M36 366C90 338 140 338 186 344C240 336 290 340 336 366", s=INK, sw=11, x='stroke-linecap="round"'), P("M36 366C90 338 140 338 186 344C240 336 290 340 336 366", s="#d9665c", sw=7, x='stroke-linecap="round"')]
br = "M185 128L185 160M185 158C170 168 150 180 134 196M185 158C200 168 222 182 236 198"
art += [tube("M185 60L185 150", 18, "#dcecfb"), tube("M185 150C172 164 152 176 136 194M185 150C198 164 220 178 236 196", 12, "#dcecfb"), *(tube(d, 5, "#dcecfb") for d in ("M136 194C118 204 104 216 92 236", "M136 194C134 220 122 250 104 286", "M140 200C146 230 140 270 138 300", "M236 196C252 206 268 222 280 246", "M236 196C240 224 252 256 276 300", "M232 200C228 220 230 236 236 252")),
        *(L(177, y, 193, y, "#7f9bb8", 3) for y in range(72, 146, 9)), P("M170 28L200 28L206 60L164 60Z", "#f0c36a", sw=2.4), P("M176 14C184 2 198 8 194 28L176 28Z", "#ee8fa0", sw=2),
        *(E(X, y, 6, fill="#fbdfe8", s="#a8475a", sw=1.5) for X, y in ((86, 242), (80, 250), (90, 252), (98, 292), (106, 296), (95, 300), (284, 252), (292, 256), (284, 262), (280, 306), (288, 308), (278, 314)))]
add("Physiology", "lungs", "Human respiratory organs",
    "Air path: nose → pharynx → larynx → trachea → bronchi → bronchioles → alveoli. Left and right are those of the body, so the right lung is on your left.",
    370, 380, art, [
        ("Larynx", "The voice box. It holds the vocal cords.", 172, 44),
        ("Right lung (3 lobes)", "Larger than the left lung.", 92, 196),
        ("Alveoli", "Tiny thin air sacs with capillaries round them. Oxygen passes into blood and carbon dioxide comes out.", 82, 246),
        ("Bronchiole", "A fine branch without cartilage rings.", 112, 270),
        ("Diaphragm", "A muscle sheet below the lungs. When it contracts it becomes flat and we breathe in.", 80, 350),
        ("Epiglottis", "A flap that closes the windpipe when we swallow.", 192, 18),
        ("Trachea", "The wind pipe, kept open by C-shaped rings of cartilage.", 191, 100),
        ("Bronchus", "One main branch goes to each lung.", 216, 178),
        ("Left lung (2 lobes)", "Has a cardiac notch, a hollow for the heart.", 290, 216),
        ("Pleura", "A double membrane round each lung. The fluid between its layers lowers friction.", 316, 290),
    ], "Tidal volume is about 500 ml and vital capacity about 4,000-4,600 ml.")

bl, rd = "#8fb4ec", "#ee8b84"
art = [tube("M104 20L104 118", 26, bl), tube("M104 262L104 356", 24, bl),
       P("M84 118C108 92 150 104 162 128C176 108 214 100 246 106C290 110 306 146 298 184C322 236 286 318 214 352C150 340 86 292 80 226C66 190 66 142 84 118Z", "#d9776c", sw=3),
       P("M90 134C112 112 146 122 156 142L158 196C140 206 112 208 90 200C78 178 78 152 90 134Z", bl, sw=2), P("M206 134C236 116 280 126 284 152C288 172 284 188 278 194C254 206 226 204 208 194Z", rd, sw=2),
       P("M94 214C116 220 146 218 160 210C168 250 176 290 196 330C150 316 100 276 94 214Z", bl, sw=2), P("M212 210C232 218 256 218 272 210C284 246 262 290 220 322C204 290 200 250 212 210Z", rd, sw=2),
       tube("M176 214C172 170 160 130 176 96C188 74 158 58 128 62M176 96C196 70 226 78 252 86", 20, bl), tube("M206 208C200 150 192 90 206 52C222 14 278 22 282 66L282 90", 22, rd), *(tube(f"M{270 + i * 4} {142 + i * 24}L{334} {134 + i * 28}", 11, rd) for i in (0, 1)), tube("M88 158L36 150", 11, rd) if 0 else "",
       *(tube(f"M{X} 22L{X + dx} -2", 8, rd) for X, dx in ((222, -8), (242, -2), (262, 6))),
       P("M96 208L122 232M158 206L132 234M96 208Q110 216 122 232M158 206Q148 218 132 234", s="#fff6d8", sw=5), P("M122 232L128 270M132 234L140 276", s="#fff6d8", sw=2), P("M212 206L236 232M272 206L246 234", s="#fff6d8", sw=5), P("M236 232L236 272M246 234L248 268", s="#fff6d8", sw=2), P("M120 290L130 266L146 284ZM224 292L236 268L254 272Z", "#d9776c", sw=1.6),
       E(98, 132, 6, fill=YEL), E(154, 192, 6, fill=YEL), P("M160 198C180 226 190 280 204 326", s="#f0a92b", sw=2.6, x='stroke-dasharray="6 4"')]
add("Physiology", "heart", "Human heart (cut open, front view)",
    "The heart has four chambers and beats about 72 times a minute. Blue has less oxygen and red is rich in oxygen. Left and right are those of the body.",
    360, 366, art, [
        ("Superior vena cava", "Brings blood poor in oxygen from the upper body.", 100, 40),
        ("SA node", "The pacemaker, in the right auricle. It starts each heart beat.", 98, 132),
        ("Right auricle", "Receives blood from the venae cavae.", 96, 176),
        ("Tricuspid valve", "Three flaps between the right auricle and right ventricle. It stops back-flow.", 108, 218),
        ("Right ventricle", "Pumps blood to the lungs.", 116, 254),
        ("Papillary muscles", "Hold the valve flaps through the tendon cords (chordae tendineae).", 130, 282, "L"),
        ("Inferior vena cava", "Brings blood poor in oxygen from the lower body.", 100, 340),
        ("Aorta", "The largest artery. It carries blood rich in oxygen to the body.", 272, 40),
        ("Pulmonary artery", "Carries blood poor in oxygen to the lungs. It is the only artery of its kind.", 238, 82),
        ("Pulmonary veins", "Four veins bring blood rich in oxygen from the lungs.", 324, 136),
        ("Left auricle", "Receives blood from the lungs.", 256, 172),
        ("Bicuspid (mitral) valve", "Two flaps between the left auricle and left ventricle.", 262, 216),
        ("AV node", "Passes the beat to the ventricles through the bundle of His.", 156, 192, "R"),
        ("Left ventricle", "Has the thickest wall, because it pumps blood to the whole body.", 250, 256),
        ("Septum", "The wall between right and left sides.", 194, 296, "R"),
    ])

art = [P("M170 24C96 8 34 70 34 180C34 290 96 352 170 336C216 326 224 276 206 246C196 226 196 134 206 114C224 84 216 34 170 24Z", "#e9a08c", sw=3), P("M168 34C104 22 46 78 46 180C46 282 104 338 168 326C206 318 212 276 196 250C184 226 184 134 196 110C212 84 206 42 168 34Z", "#f6cdb8", sw=1.6)]
for a in (118, 146, 180, 214, 242):
    X, y = pt(170, 180, 88, a, 108)
    art.append(G(P("M-30 -30Q0 -40 30 -30L7 24Q0 32 -7 24Z", "#c9584e", sw=2) + "".join(L(i * 8, -30, i * 2.2, 18, "#f0b3a6", 1.5) for i in range(-2, 3)), round(X), round(y), 1, a + 90))
    X2, y2 = pt(174, 180, 44, a, 66)
    art.append(tube(f"M{X2:.0f} {y2:.0f}L178 {180 + (y2 - 180) * .45:.0f}", 9, "#ffe9a8"))
art += [P("M170 128C196 120 214 140 226 164C240 170 240 196 228 202C214 214 200 240 172 232C160 200 160 160 170 128Z", "#ffe9a8", sw=2.2), tube("M226 188C250 210 250 270 250 344", 13, "#ffe9a8"), tube("M300 138L214 150", 12, rd), tube("M300 170L222 172", 14, bl)]
add("Physiology", "kidney", "Kidney (cut lengthwise)",
    "Two bean-shaped kidneys lie at the back of the belly. The right one is a little lower. Each has about 10 lakh nephrons.",
    310, 356, art, [
        ("Capsule", "The tough outer covering.", 40, 130),
        ("Cortex", "The outer layer. It has the Malpighian bodies and the coiled tubules.", 60, 246),
        ("Medullary pyramid", "A cone of the medulla with loops of Henle and collecting ducts.", 100, 284),
        ("Column of Bertini", "Cortex that goes in between two pyramids.", 84, 216),
        ("Renal papilla", "The tip of a pyramid. Urine drops from it into the calyx.", 112, 180),
        ("Renal artery", "Brings blood to be filtered.", 280, 140),
        ("Renal vein", "Takes away cleaned blood.", 280, 171),
        ("Renal pelvis", "A funnel that collects urine.", 204, 186),
        ("Calyx", "A cup that receives urine from a papilla.", 164, 220, "R"),
        ("Ureter", "Carries urine to the bladder.", 250, 300),
        ("Hilum", "The hollow on the inner side where vessels and ureter pass.", 206, 246),
    ])

art = [R(0, 0, 400, 176, "#fdf0e6", s="none"), R(0, 176, 400, 234, "#fbe0d2", s="none"), P("M0 176H400", s="#d9a48c", sw=1.8, x='stroke-dasharray="8 6"'), T(30, 168, "Cortex", 13, "#8a5a44", 500), T(34, 196, "Medulla", 13, "#8a5a44", 500),
       tube("M334 60C326 120 334 260 334 400", 17, "#ffe9a8"),
       tube("M118 76C140 76 144 40 164 44C186 50 160 86 178 92C200 96 196 56 216 62C234 70 210 104 220 124C226 142 196 142 196 166L196 340C196 372 236 372 236 340L236 196", 11, "#f6c48e"), tube("M236 200L236 130C236 108 256 116 262 98C268 78 286 82 284 102C282 122 306 124 308 104C310 92 320 90 330 92", 11, "#cfe8bd"),
       E(86, 78, 36, fill="#fff6e6", sw=5), E(86, 78, 36, fill="#fff6e6", s="#f6c48e", sw=2.4), tube("M14 40C34 34 52 46 62 60", 8, rd), tube("M16 128C34 128 52 110 62 98", 5, rd),
       *(P(d, s="#c9382e", sw=4) for d in ("M62 60C84 50 104 58 100 72C96 84 74 76 74 88C76 100 104 98 104 86", "M62 60C58 76 70 72 82 66C96 60 108 74 92 80C76 84 66 94 80 102C94 104 98 92 90 88", "M62 98C74 104 92 106 100 98")),
       P("M16 128C-6 150 40 150 90 152C150 156 160 150 172 182L172 330C172 392 260 392 260 330L260 214C262 180 290 160 296 140", s="#c9382e", sw=2.6), ARR(196, 236, 196, 270, INK, 2), ARR(236, 290, 236, 256, INK, 2), ARR(334, 300, 334, 340, INK, 2)]
add("Physiology", "nephron", "Nephron: the unit of the kidney",
    "Urine is formed in three steps: filtration under pressure, reabsorption and secretion.",
    400, 410, art, [
        ("Afferent arteriole", "The wide vessel that brings blood.", 30, 38),
        ("Glomerulus", "A knot of capillaries. Blood is filtered here under high pressure (ultrafiltration).", 86, 74),
        ("Bowman's capsule", "A double-walled cup round the glomerulus. The two together form the Malpighian body.", 60, 104),
        ("Efferent arteriole", "The narrow vessel that takes blood away.", 24, 128),
        ("Peritubular capillaries", "Vessels round the tubule (vasa recta round the loop). They take back useful substances.", 172, 220, "L"),
        ("Descending limb", "Part of the loop of Henle. Water leaves here.", 190, 300, "L"),
        ("Proximal tubule", "The first coiled part. All glucose and amino acids and about 65-70% of water and salts are taken back.", 216, 64, "R"),
        ("Distal tubule", "The second coiled part. Aldosterone acts here to take back sodium.", 284, 104),
        ("Collecting duct", "ADH (vasopressin) acts here to take back water. Many nephrons open into it.", 338, 180),
        ("Ascending limb", "Salts leave here, but water cannot pass.", 240, 240),
        ("Loop of Henle", "The U-shaped tube in the medulla. It helps to make concentrated urine.", 226, 364, "R"),
    ])

art = [P("M70 216C30 196 20 130 54 84C96 24 210 6 290 44C358 74 382 140 356 196C340 216 312 214 296 204C268 190 252 190 236 196L150 214C120 232 92 230 70 216Z", "#f7b8c4", sw=3)]
art += [P(d, s="#c9708a", sw=2.4, x='stroke-linecap="round"') for d in ("M54 120C80 112 84 92 76 74", "M96 48C104 72 92 88 112 102", "M150 28C146 54 166 62 160 88", "M210 24C204 48 222 60 212 84", "M262 36C250 58 270 72 258 94", "M310 62C292 78 304 98 288 112", "M348 108C326 112 324 130 308 134", "M356 164C334 160 326 172 312 168", "M40 164C62 158 74 170 90 162")]
art += [P("M112 168C108 120 160 104 214 108C264 112 288 136 276 164C268 172 260 166 262 156C262 134 236 126 206 126C168 124 136 136 134 166C130 176 114 178 112 168Z", "#fff6d8", sw=2.2), E(202, 162, 34, 20, "#cdbcf0", sw=2.2), P("M160 176C172 184 186 184 196 184L186 204C172 208 156 196 150 188Z", "#a9cf8a", sw=2), P("M164 200L160 216", s=INK, sw=6), E(157, 224, 12, 10, "#f6a15b", sw=2.2), E(246, 166, 7, 5.5, RED, sw=1.6),
        P("M214 182C232 176 248 180 252 190C250 206 246 214 240 222L204 216C200 204 204 190 214 182Z", "#8fcf7e", sw=2.2), P("M200 214C178 226 178 262 204 272L238 266C246 250 246 232 242 222Z", "#8fb4ec", sw=2.4), P("M206 272L240 266C250 290 252 316 254 330L224 334C220 310 214 290 206 272Z", "#ffd666", sw=2.4), P("M224 334L254 330L262 384L236 386Z", "#f3ead0", sw=2.2),
        P("M256 208C300 190 362 206 366 244C364 290 306 304 266 280C256 262 252 236 256 208Z", "#f0b48a", sw=2.6), *(P(d, s="#b5663c", sw=2.2) for d in ("M262 246C290 240 320 220 344 218M290 238C312 246 336 244 360 248M276 246C296 264 320 276 336 280M308 226L304 206M320 246L336 260",)), P("M246 222C254 236 256 256 252 272C246 262 244 240 246 222Z", "#fff", sw=1.8)]
add("Physiology", "brain", "Human brain (cut in the middle)",
    "The brain has three parts: fore brain (cerebrum, thalamus, hypothalamus), mid brain and hind brain (cerebellum, pons, medulla). The face is on the left.",
    400, 390, art, [
        ("Cerebrum", "The largest part. It is the seat of memory, intelligence, will and senses.", 60, 96),
        ("Corpus callosum", "A thick band of nerve fibres that joins the two halves. It is found only in placental mammals.", 124, 140),
        ("Thalamus", "Passes sense messages to the cerebrum.", 184, 160, "L"),
        ("Hypothalamus", "Controls hunger, thirst, body temperature and the pituitary.", 164, 188),
        ("Pituitary", "The master endocrine gland.", 152, 226),
        ("Pons", "A bridge between parts of the brain. It helps to control breathing.", 192, 246, "L"),
        ("Medulla oblongata", "Controls heart beat, breathing, vomiting and swallowing.", 226, 306, "L"),
        ("Pineal body", "Makes the hormone melatonin, which controls the daily rhythm.", 246, 166),
        ("Mid brain", "Has centres for sight and hearing reflexes (corpora quadrigemina).", 236, 198),
        ("Fourth ventricle", "A cavity filled with cerebrospinal fluid.", 250, 246),
        ("Cerebellum", "Controls balance and exact movements of muscles.", 330, 256),
        ("Spinal cord", "Continues from the medulla. It is the centre of reflex actions.", 250, 366),
    ])

# ── Endocrinology ──
art = [P("M70 20C120 4 250 4 300 20C296 60 250 76 218 88L160 88C120 76 78 60 70 20Z", "#a9cf8a", sw=2.6), P("M168 86L212 86L206 160L176 160Z", "#f6c48e", sw=2.4), P("M176 150C120 150 60 180 64 240C70 300 130 312 172 290C180 250 180 190 176 150Z", "#f7a1ae", sw=2.6), P("M178 152C190 196 190 250 176 292C186 298 194 292 198 286C206 240 204 190 196 156Z", "#cdbcf0", sw=2.2), P("M198 152C260 144 312 184 306 240C300 296 240 312 196 290C208 240 208 190 198 152Z", "#ffe08a", sw=2.6),
       *(E(X, y, r, fill=c, sw=1.1) for X, y, r, c in [(76 + (i * 41) % 92, 192 + (i * 29) % 98, 5, [ROSE, "#c9584e", "#fff"][i % 3]) for i in range(26)] if (X - 122)**2 / 52**2 + (y - 232)**2 / 62**2 < 1),
       *(P(f"M{180 + i * 9} 60C{182 + i * 6} 110 {190 + i * 5} 150 {216 + i * 20} {206 + (i % 2) * 34}", s="#4f6fae", sw=2.2) + E(180 + i * 9, 56, 5, fill="#4f6fae", sw=1.2) + E(216 + i * 20, 208 + (i % 2) * 34, 4.5, fill="#4f6fae", s="none") for i in range(4)), E(120, 44, 6, fill=RED, sw=1.3), E(140, 50, 6, fill=RED, sw=1.3), P("M122 48C140 80 168 96 172 130C172 160 150 170 130 180", s=RED, sw=2.6, x='stroke-dasharray="5 4"')]
add("Endocrinology", "pituitary", "Pituitary gland (hypophysis)",
    "A pea-sized gland below the hypothalamus, in the sella turcica of the skull. It is called the master gland.",
    370, 316, art, [
        ("Hypothalamus", "Makes releasing hormones that control the front lobe, and also makes ADH and oxytocin.", 92, 34),
        ("Portal blood vessels", "Carry the releasing hormones from the hypothalamus to the front lobe.", 152, 88),
        ("Anterior lobe", "Makes GH (growth), TSH (thyroid), ACTH (adrenal cortex), FSH and LH (sex organs) and prolactin (milk).", 78, 240),
        ("Infundibulum (stalk)", "Joins the gland to the hypothalamus.", 208, 122),
        ("Nerve fibres", "Come from the hypothalamus and carry ADH and oxytocin to the hind lobe.", 236, 206),
        ("Intermediate lobe", "Makes MSH, which acts on pigment cells. It is very small in man.", 200, 262, "R"),
        ("Posterior lobe", "Stores and releases ADH (vasopressin, saves water in the kidney) and oxytocin (birth and milk let-down).", 280, 270),
    ], "Too much GH in childhood gives gigantism and in adults acromegaly. Too little in childhood gives dwarfism. Lack of ADH gives diabetes insipidus.")

art = [P("M130 20L200 20L212 70L188 100L142 100L118 70Z", "#dcecfb", sw=2.6), P("M165 34L165 84", s="#7f9bb8", sw=2), tube("M165 104L165 296", 38, "#dcecfb"), *(P(f"M146 {y}Q165 {y + 8} 184 {y}", s="#7f9bb8", sw=5) for y in range(214, 300, 18)),
       P("M118 84C86 92 72 140 80 190C86 222 116 224 134 206C150 204 180 204 196 206C214 224 244 222 250 190C258 140 244 92 212 84C200 100 200 140 194 168C180 176 150 176 136 168C130 140 130 100 118 84Z", "#e98b84", sw=2.8), *(E(X, y, 8, 10, "#ffd666", sw=1.8, x='stroke-dasharray="3 2"') for X, y in ((96, 120), (92, 184), (234, 120), (238, 184))),
       E(344, 178, 70, fill="#fff", sw=2.4), L(250, 158, 276, 166, INK, 1.6), E(344, 170, 46, fill="#fbe3a8", sw=2)]
art += [E(*pt(344, 170, 46, a), 9.5, fill="#f7a1ae", sw=1.5) for a in range(0, 360, 26)] + [E(*pt(344, 170, 46, a), 3, fill="#7d2f3a", s="none") for a in range(0, 360, 26)] + [E(X, y, 8, fill="#cdbcf0", sw=1.5) for X, y in ((312, 228), (330, 235), (378, 228))]
add("Endocrinology", "thyroid", "Thyroid and parathyroid glands",
    "The thyroid is the largest endocrine gland. It lies in the neck on the trachea. The circle shows one follicle magnified.",
    420, 306, art, [
        ("Larynx", "The voice box, just above the thyroid.", 128, 44),
        ("Parathyroid glands", "Four small glands on the back of the thyroid. Parathormone raises blood calcium; lack of it causes tetany.", 96, 120),
        ("Thyroid lobe", "Two lobes, one on each side of the trachea.", 84, 156),
        ("Isthmus", "The narrow bridge that joins the lobes.", 158, 190),
        ("Trachea", "The wind pipe.", 150, 270),
        ("Follicle cells", "Take up iodine and make thyroxine (T4) and T3, which control the rate of metabolism.", 384, 146),
        ("Colloid", "A jelly in the follicle that stores the hormones as thyroglobulin.", 350, 172),
        ("C cells (parafollicular)", "Make calcitonin, which lowers blood calcium.", 380, 228),
    ], "Lack of iodine gives simple goitre. Low thyroxine gives cretinism in children and myxoedema (Gull's disease) in adults. Too much gives Graves' disease.")

art = [P("M96 126C40 130 24 220 50 288C70 336 130 330 134 290C138 262 122 246 126 222C130 200 152 188 150 160C146 134 124 122 96 126Z", "#c96b54", sw=2.6), P("M52 148C48 96 84 60 118 74C146 88 156 112 148 134C120 110 84 116 52 148Z", "#ffd666", sw=2.6),
       L(148, 96, 210, 30, INK, 1.6), L(146, 128, 210, 306, INK, 1.6), R(210, 20, 170, 296, "#fff", 10, sw=2.4)]
for y, h_, c in ((22, 14, "#b99263"), (36, 42, "#ffe9b0"), (78, 96, "#ffd666"), (174, 46, "#f6b48a"), (220, 94, "#d98a9a")):
    art.append(R(212, y, 166, h_, c, 0 if 22 < y < 220 else 7, s="none", sw=0))
art += [*(E(228 + i * 23, 57, 9, fill="#fff6d8", sw=1.4) for i in range(7)), *(R(219 + i * 23, 84 + j * 22, 18, 18, "#ffe9a8", 4, sw=1.3) for i in range(7) for j in range(4)), *(P(f"M218 {182 + j * 14}" + "l12 6l12 -6" * 6, s="#a8582c", sw=2) for j in range(3)), *(E(234 + (i % 5) * 31 + (i // 5 % 2) * 10, 238 + (i // 5) * 28, 10, 8, "#a94a66", sw=1.4) for i in range(14)), R(210, 20, 170, 296, r=10, sw=2.6)]
add("Endocrinology", "adrenal", "Adrenal (suprarenal) gland",
    "One gland sits like a cap on each kidney. It has an outer cortex and an inner medulla. The box shows its layers magnified.",
    390, 330, art, [
        ("Adrenal gland", "Yellowish and triangular in shape.", 92, 88),
        ("Kidney", "The adrenal gland rests on its upper end.", 62, 250),
        ("Capsule", "The thin outer covering.", 366, 29),
        ("Zona glomerulosa", "Outer layer of the cortex. It makes aldosterone, which saves sodium.", 368, 58),
        ("Zona fasciculata", "The thick middle layer. It makes cortisol, which controls sugar metabolism and helps in stress.", 366, 126),
        ("Zona reticularis", "The inner layer of the cortex. It makes a small amount of sex hormones.", 362, 198),
        ("Medulla", "Makes adrenaline (epinephrine) and nor-adrenaline, the hormones of fight or flight.", 366, 262),
    ], "Too little cortex hormone gives Addison's disease; too much cortisol gives Cushing's syndrome.")

art = [tube("M96 40C40 40 34 90 36 140C38 200 60 214 118 208", 30, "#f6b48a"), P("M66 92C96 70 130 82 160 92C210 104 262 78 316 60C330 60 334 76 322 86C276 122 222 138 170 136C140 138 118 150 104 172C84 184 58 166 58 136Z", "#ffe08a", sw=2.6), P("M62 140C100 126 150 118 190 114C240 108 280 92 312 74", s="#c99a1a", sw=4), *(L(110 + i * 28, 124 - i * 4, 104 + i * 28, 104 - i * 4, "#c99a1a", 2) for i in range(7)), tube("M112 6C110 40 90 80 62 134", 7, "#a9cf8a"),
       E(262, 232, 78, fill="#fff", sw=2.4), L(232, 116, 226, 162, INK, 1.6), E(262, 232, 72, fill="#fff3c4", s="none"), *(E(*pt(262, 232, 60, a), 11, fill="#ffd97a", sw=1.3) for a in range(0, 360, 24)), E(262, 232, 44, fill="#fdeef3", sw=1.8)]
isl = [(262, 232), (280, 226), (246, 222), (256, 250), (276, 246), (244, 240), (266, 212)]
art += [E(X, y, 8.5, fill="#8fb4ec", sw=1.3) for X, y in isl] + [E(*pt(262, 232, 35, a), 7.5, fill=RED if i not in (2, 6) else "#8fcf7e", sw=1.3) for i, a in enumerate(range(0, 360, 40))]
add("Endocrinology", "pancreas", "Pancreas",
    "A mixed gland: it makes digestive juice (exocrine) and hormones (endocrine). The circle shows an islet magnified.",
    370, 316, art, [
        ("Bile duct", "Brings bile. It joins the pancreatic duct and opens into the duodenum.", 106, 42),
        ("Head of pancreas", "Lies in the curve of the duodenum.", 84, 112),
        ("Duodenum", "The first part of the small intestine.", 34, 160),
        ("Acinar cells", "Make pancreatic juice with trypsin, amylase and lipase.", 206, 252, "L"),
        ("Tail of pancreas", "The narrow end near the spleen.", 316, 68),
        ("Pancreatic duct", "Also called the duct of Wirsung. It carries the juice to the duodenum.", 240, 106),
        ("Alpha cells (red)", "Make glucagon, which raises blood sugar.", 297, 233),
        ("Beta cells (blue)", "The most common cells of the islet. They make insulin, which lowers blood sugar.", 278, 247),
        ("Delta cells (green)", "Make somatostatin, which slows the release of the other two.", *map(round, pt(262, 232, 35, 80)), "R"),
        ("Islet of Langerhans", "A group of hormone cells among the acini.", *map(round, pt(262, 232, 44, 60)), "R"),
    ], "Lack of insulin gives diabetes mellitus: sugar in blood and urine becomes high.")
