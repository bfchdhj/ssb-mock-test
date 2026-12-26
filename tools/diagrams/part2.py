"""Annelida to Chordata."""
from math import atan2, degrees, exp
from kit import *

# ── Leech ──
hw = lambda y: 15 + 37 * min(1, ((y - 30) / 290)) ** .8 if y < 320 else 52 - 24 * ((y - 320) / 100) ** 1.6
side = [(120 - hw(y), y) for y in range(420, 29, -30)]
other = [(120 + hw(y), y) for y in range(30, 421, 30)]
body = P(spline(side + [(120, 22)] + other + [(120, 426)]), "#8fa86a", sw=2.6)
rings = "".join(P(f"M{120 - hw(y) + 1:.1f} {y}Q120 {y + 5} {120 + hw(y) - 1:.1f} {y}", s="#5f7543", sw=1.2) for y in range(52, 416, 7))
seg = lambda k: 46 + (k - 1) * 14.2
art = [E(120, 440, 36, 30, "#a9bf84", sw=2.6), E(120, 440, 22, 17, "#c9d8ab", sw=1.6), body, rings,
       E(120, 34, 22, 20, "#c9d8ab", sw=2.4), E(120, 36, 12, 11, "#7d2f3a", sw=1.6), star(120, 36, 9, 3, 0, "#fff", 0, 2, -90),
       E(120, 178, 4.5, fill=RED), E(120, 199, 4.5, fill=DEEP)]
art += [E(120 + s * hw(y) * .5, y, 2.4, fill=INK, s="none") for s in (-1, 1) for y in range(122, 412, 17)]
add("Annelida", "leech", "Leech: view from below",
    "Hirudinaria granulosa is the common Indian cattle leech. It sucks blood and has 33 segments, each marked with several rings.",
    240, 474, art, [
        ("Mouth", "A three-rayed opening inside the front sucker. Three jaws make a Y-shaped cut.", 114, 38),
        ("Annuli", "Rings on the skin. They are only outside marks; a middle segment has five.", 76, 220),
        ("Nephridiopores", "17 pairs of small openings through which the nephridia throw out waste, from segment 6 to 22.", 94, 292),
        ("Posterior sucker", "The large round hind sucker. It is used for holding on and for moving, not for feeding.", 88, 450),
        ("Anterior sucker", "The oval front sucker, used for holding on and for feeding.", 138, 28),
        ("Male genital pore", "One opening in the middle line of segment 10.", 120, 178, "R"),
        ("Female genital pore", "One opening in the middle line of segment 11, just behind the male pore.", 120, 199, "R"),
        ("Clitellar region", "Segments 9 to 11. In the breeding season its skin makes the cocoon for the eggs.", 156, 188),
    ], "The five pairs of eyes and the anus are on the upper side, so they are not seen here.")

art = [E(120, 440, 36, 30, "#a9bf84", sw=2.4), P(spline(side + [(120, 22)] + other + [(120, 426)]), "#e4ecd2", sw=2.4)]
crop = ""
for i in range(10):
    y = 110 + i * 21
    w_ = min(hw(y) - 7, 16 + i * 3)
    if i < 9:
        crop += P(f"M112 {y - 8}L{120 - w_:.0f} {y - 2}Q{116 - w_:.0f} {y + 6} {120 - w_ + 6:.0f} {y + 8}L112 {y + 8}L128 {y + 8}L{120 + w_ - 6:.0f} {y + 8}Q{124 + w_:.0f} {y + 6} {120 + w_:.0f} {y - 2}L128 {y - 8}Z", "#d9665c", sw=1.6)
    else:
        crop += P(f"M110 {y - 8}C80 {y - 4} 76 {y + 30} 82 {y + 96}C84 {y + 108} 98 {y + 106} 98 {y + 94}C98 {y + 40} 100 {y + 14} 112 {y + 8}L128 {y + 8}C140 {y + 14} 142 {y + 40} 142 {y + 94}C142 {y + 106} 156 {y + 108} 158 {y + 96}C164 {y + 30} 160 {y - 4} 130 {y - 8}Z", "#d9665c", sw=1.8)
art += [R(114, 84, 12, 24, "#e9a59b"), crop, *(R(112, 111 + i * 21, 16, 12, "#d9665c", s="none") for i in range(9)), P("M110 52C104 62 106 78 114 86L126 86C134 78 136 62 130 52Z", "#c97b9a"), E(120, 38, 12, 11, "#fff"),
        *(G(P("M-5 6Q0 -9 5 6Z", "#7d2f3a", sw=1.3), *map(round, pt(120, 40, 6, a)), 1, a + 90) for a in (-90, 30, 150)),
        P("M120 306C108 306 106 326 120 330C134 326 132 306 120 306Z", "#e7b34f"), P("M116 330L114 384L126 384L124 330Z", "#8fb7e0", sw=1.8), "".join(L(115, y, 125, y + 3, sw=1) for y in range(336, 382, 6)),
        P("M112 384L114 408L126 408L128 384Z", "#a98ad6", sw=1.8), E(120, 412, 4, fill=INK)]
add("Annelida", "leech-gut", "Leech: food canal",
    "The food canal is a straight tube. Most of it is a very large crop, so one meal of blood lasts for many months.",
    240, 474, art, [
        ("Mouth", "The opening in the front sucker.", 112, 34),
        ("Pharynx", "A muscular sucking tube. Salivary glands open here and add hirudin, which stops blood from clotting.", 112, 68),
        ("Crop", "A thin-walled store for blood, with 10 chambers.", 114, 180),
        ("Last crop caeca", "The last pair is very long and reaches back beside the stomach and intestine.", 90, 360),
        ("Jaws", "Three toothed jaws that cut the skin in a Y shape.", 125, 43),
        ("Oesophagus", "A short narrow tube between pharynx and crop.", 122, 97),
        ("Crop caeca", "Side pockets of the crop. There is one pair for each chamber.", 148, 215),
        ("Stomach", "A small round part. Blood passes into it slowly, drop by drop, and is digested.", 126, 318),
        ("Intestine", "Absorbs the digested food.", 121, 358, "R"),
        ("Rectum", "Stores waste for a short time.", 122, 396),
        ("Anus", "Opens on the upper side, just in front of the hind sucker.", 121, 412, "R"),
    ])

# ── Prawn ──
def teeth(a, b, c, e, n, h):
    o = ""
    for i in range(n):
        q = []
        for t in ((i + .3) / n * .92, (i + .95) / n * .92):
            u = 1 - t
            q.append([u**3 * a[m] + 3 * u * u * t * b[m] + 3 * u * t * t * c[m] + t**3 * e[m] for m in (0, 1)])
        o += P(f"M{q[0][0]:.1f} {q[0][1]:.1f}L{q[1][0] - 2:.1f} {q[1][1] + h:.1f}L{q[1][0]:.1f} {q[1][1]:.1f}", "#ef9a70", sw=1.3)
    return o


SG = "M-19 -40C-4 -50 14 -48 21 -38L21 16C20 40 -6 46 -15 30C-22 10 -24 -20 -19 -40Z"
sgs = [(252, 128, 2, 1), (285, 126, 6, 1), (318, 132, 14, .95), (349, 146, 27, .86), (374, 168, 42, .76), (392, 194, 56, .68)]
lim = lambda d, w=6, f="#f4b48a": P(d, s=INK, sw=w + 3, x='stroke-linecap="round" stroke-linejoin="round"') + P(d, s=f, sw=w, x='stroke-linecap="round" stroke-linejoin="round"')
art = [P("M112 146C80 120 40 132 6 112", s="#b5533c", sw=2), P("M112 148C76 134 40 150 4 138", s="#b5533c", sw=2), P("M116 158C60 164 20 210 8 292", s="#b5533c", sw=2.4)]
for i, (X, y, rot, k) in enumerate(sgs[:5]):
    art.append(G(P("M-4 26C-14 44 -14 62 -6 72C4 66 6 44 4 28Z", "#f7cdb0", sw=1.6) + P("M4 28C0 46 2 62 10 68C18 58 16 40 10 28Z", "#f3b891", sw=1.6), X, y, k, rot + 6))
art += [lim("M206 178L214 228L188 262L176 290", 5), lim("M190 180L192 232L160 262L146 288", 5), lim("M174 178L170 230L134 256L118 280", 5),
        lim("M156 174L138 214L88 226L44 208", 8, "#ef9a70"), P("M44 200C30 196 14 200 6 210C18 208 26 210 36 212C24 214 16 218 12 226C24 228 40 222 48 214Z", "#ef9a70"),
        lim("M144 170L122 194L92 190", 4), P("M92 186L74 184L82 189L76 195L92 194Z", "#f4b48a", sw=1.4), P("M132 166C122 176 118 184 108 182", s=INK, sw=4)]
tail = G(P("M-4 0C-34 10 -44 44 -34 66C-14 62 0 30 2 6Z", "#f3a77c", sw=1.8) + P("M4 0C34 10 44 44 34 66C14 62 0 30 -2 6Z", "#f3a77c", sw=1.8) + P("M-9 -4L0 66L9 -4Z", "#f7cdb0", sw=2), 397, 202, .95, -45)
art += [tail] + [G(P(SG, "#f8c39c", sw=2.2), *sgs[i][:2], sgs[i][3], sgs[i][2]) for i in (5, 4, 3, 2, 0, 1)]
art += [P("M100 152C86 144 70 152 60 164C78 170 94 168 108 160Z", "#f3b891", sw=1.6), P("M114 128C120 96 150 84 236 86C252 108 252 152 236 176C190 188 140 180 118 162C108 150 108 140 114 128Z", "#f6b184", sw=2.6),
        P("M124 108C96 100 66 84 34 60C54 92 80 112 112 126Z", "#ef9a70", sw=2.2), teeth((124, 108), (96, 100), (66, 84), (34, 60), 9, -8), teeth((112, 126), (80, 112), (54, 92), (34, 60), 5, 8),
        P("M150 172C164 150 190 142 234 146", s="#c9764a", sw=1.6), L(116, 134, 102, 136, INK, 5), E(97, 137, 7.5, fill="#222244")]
add("Arthropoda", "prawn", "Prawn (Palaemon): side view",
    "The body has two parts: the cephalothorax in front and the abdomen behind. There are 19 pairs of jointed appendages.",
    460, 300, art, [
        ("Rostrum", "A saw-like beak in front of the shield. It protects the eyes and head.", 60, 82),
        ("Compound eye", "Placed on a movable stalk. It is made of many small units called ommatidia.", 96, 137),
        ("Antennule", "The first feeler. It is used for touch and smell, and its base holds the statocyst for balance.", 34, 126),
        ("Antenna", "The second feeler, very long. It feels the surroundings; the green gland opens at its base.", 30, 210),
        ("Second chelate leg", "The larger leg with a pincer (chela). It is used to catch food and to fight.", 62, 214),
        ("Walking legs", "The last three pairs of thoracic legs. They end in a simple claw.", 146, 286),
        ("Carapace", "The hard shield over the cephalothorax. It covers the gills at the sides.", 196, 110, "L"),
        ("Abdomen", "Six movable segments. Bending it quickly makes the prawn dart backwards.", 330, 110),
        ("Pleuron", "The side flap of each segment. In Palaemon the second one overlaps the first and the third.", 288, 152),
        ("Pleopods", "Five pairs of swimming legs under the abdomen. The female carries her eggs on them.", 322, 194),
        ("Telson", "The pointed end piece. The anus opens below it.", 424, 229),
        ("Uropods", "The last pair of appendages. With the telson they form the tail fan used for sudden backward movement.", 440, 213),
    ])

# ── Pila ──
shell = [E(196, 40, 15, 12, "#d9b27a", sw=2), E(190, 62, 34, 22, "#d2a66a", sw=2.2), E(178, 98, 66, 42, "#c99a5b", sw=2.4), P(spline([(70, 150), (120, 108), (190, 104), (252, 134), (282, 200), (268, 280), (212, 324), (130, 312), (70, 256), (54, 200)]), "#bd8a4a", sw=2.6)]
shell += [P(f"M{150 - i * 22} {112 + i * 9 + i * i}C{128 - i * 18} {170 + i * 8} {130 - i * 14} {240 + i * 6} {160 - i * 10} {312 - i * 7}", s="#96682e", sw=1.3) for i in range(5)]
shell += [P(spline([(190, 142), (240, 150), (268, 204), (254, 272), (208, 312), (170, 280), (164, 214)]), "#f7e2c0", sw=2.4), P(spline([(200, 158), (236, 164), (254, 208), (242, 264), (208, 294), (182, 268), (178, 214)]), "#6d4722", sw=1.6),
          P("M150 262C142 272 144 288 156 294C152 282 154 272 160 266Z", "#4a2e14", sw=1.4)]
oper = E(340, 262, 30, 48, "#b08a5c", sw=2.4, rot=8) + "".join(E(334 + i * -2, 266, 30 - 6 * i - 4, 48 - 9 * i - 6, s="#7d5c33", sw=1.3, rot=8) for i in range(4))
add("Mollusca", "pila-shell", "Pila (apple snail): shell",
    "Pila globosa lives in ponds and paddy fields. The shell is one piece, coiled to the right (dextral).",
    380, 340, [*shell, oper], [
        ("Spire", "All the whorls above the last one.", 150, 84),
        ("Suture", "The line where two whorls meet.", 116, 113),
        ("Body whorl", "The last and largest whorl. It holds most of the body.", 84, 180),
        ("Lines of growth", "Fine lines that show how the shell grew.", 82, 236),
        ("Umbilicus", "The opening of the hollow central pillar (columella).", 150, 280),
        ("Inner lip", "The edge of the mouth near the central pillar.", 172, 250),
        ("Apex", "The top. It is the oldest part of the shell.", 200, 34),
        ("Penultimate whorl", "The whorl just before the last one.", 232, 92),
        ("Aperture", "The mouth of the shell. Head and foot come out here.", 226, 196),
        ("Outer lip", "The free outer edge of the mouth.", 263, 236),
        ("Operculum", "A lid carried on the foot. It closes the mouth when the animal draws in.", 350, 280),
    ])

art = [P("M60 250C40 268 30 284 40 290C140 300 300 300 392 286C404 276 372 252 330 244L120 236Z", "#cdb58c", sw=2.6),
       P("M150 240C110 236 84 214 70 196C54 186 44 196 48 212C58 236 84 252 130 258Z", "#dcc7a2", sw=2.4),
       P("M52 198C40 184 30 176 18 178M58 192C52 176 46 164 36 160", s="#8a6a3a", sw=4, x='stroke-linecap="round"'),
       P("M92 206C76 168 52 130 20 104M104 212C98 170 84 130 62 92", s="#8a6a3a", sw=4, x='stroke-linecap="round"'), L(100, 214, 106, 196, "#8a6a3a", 7), E(107, 193, 6, fill="#222244"),
       P("M148 214C118 180 116 120 138 56C146 50 156 54 156 62C146 120 154 170 184 204Z", "#e9d8b8", sw=2.4), E(147, 57, 9, 5, "#8a6a3a", sw=1.6, rot=15),
       P(spline([(140, 210), (170, 140), (240, 108), (320, 130), (356, 190), (330, 240), (240, 250), (170, 244)]), "#bd8a4a", sw=2.6), E(330, 134, 40, 30, "#c99a5b", sw=2.2, rot=30), E(354, 116, 21, 16, "#d2a66a", sw=2, rot=30), E(368, 104, 9, 7, "#d9b27a", sw=1.8, rot=30),
       *(P(f"M{180 + i * 34} {134 - i * 8 + i * i * 4}C{166 + i * 34} 170 {168 + i * 34} 214 {186 + i * 32} 246", s="#96682e", sw=1.3) for i in range(5)),
       E(352, 254, 34, 12, "#b08a5c", sw=2.2, rot=12)]
add("Mollusca", "pila", "Pila: animal out of its shell mouth",
    "Pila can breathe in water with its gill and in air with its lung (pulmonary sac), so it is called amphibious.",
    410, 304, art, [
        ("Long tentacles", "The second pair of feelers, very long and movable.", 40, 122),
        ("Labial palps", "The first, shorter pair of feelers near the mouth.", 28, 176),
        ("Snout", "The front of the head with the mouth. Inside is the radula, a toothed ribbon that scrapes food.", 60, 212),
        ("Eye", "Placed on a short stalk (ommatophore) behind the tentacle.", 107, 193),
        ("Foot", "A broad flat muscle. The snail creeps on it.", 140, 280),
        ("Respiratory siphon", "A tube made by the left nuchal lobe. It is pushed out to take air from the surface.", 150, 96, "R"),
        ("Shell", "Protects the soft body.", 300, 170),
        ("Operculum", "The lid on the back of the foot.", 362, 256),
    ])

art = [P("M40 60C40 20 340 20 340 60L350 250C340 330 270 346 190 346C110 346 40 330 30 250Z", "#f7e6c8", sw=2.6),
       P("M52 90C54 70 130 70 146 92C154 150 150 240 132 292C100 306 58 292 48 250Z", "#cfe3f7", sw=2.2), P("M126 200C140 206 140 224 126 230", s=DEEP, sw=4),
       P("M168 62C160 140 160 230 176 316", s="#b99b62", sw=8, x='stroke-linecap="round"'), P("M168 62C160 140 160 230 176 316", s="#e9d3a6", sw=4, x='stroke-linecap="round"'),
       E(100, 48, 22, 9, "#e9a24b", sw=2, rot=6), L(80, 46, 120, 50, INK, 1.6), *(L(84 + i * 6, 41 + i * .6, 83 + i * 6, 55 + i * .6, INK, 1.1) for i in range(6)),
       P("M236 92C252 90 262 96 262 110L254 304C252 316 240 316 238 304Z", "#f0a3b0", sw=2.2), *(L(238, 106 + i * 8, 259 - i * .3, 102 + i * 8, "#a8475a", 1.3) for i in range(25)),
       P("M290 330L292 92C292 80 308 80 308 92L308 326Z", "#b99263", sw=2.2), E(300, 88, 8, 6, "#5c3a18", sw=1.6),
       P("M322 300L320 124C320 114 334 114 334 124L336 290Z", "#cdbcf0", sw=2), E(327, 120, 6, 5, "#6a4fb0", sw=1.4)]
add("Mollusca", "pila-mantle", "Pila: organs of the mantle cavity",
    "A simple plan of the mantle cavity, opened from above. A ridge divides it into a left lung side and a right gill side.",
    380, 356, art, [
        ("Osphradium", "A leaf-like sense organ. It tests the water that enters.", 92, 48),
        ("Pulmonary sac", "The lung. Pila breathes air with it on land or in stale water.", 84, 170),
        ("Pulmonary aperture", "The opening of the lung into the mantle cavity.", 137, 214),
        ("Mantle", "The fold of skin that covers the cavity and makes the shell.", 48, 296),
        ("Ctenidium", "The gill, made of a row of triangular plates. It takes oxygen from water.", 252, 180),
        ("Anus", "The end of the rectum. Faeces leave here.", 300, 88),
        ("Rectum", "The last part of the intestine.", 300, 230),
        ("Genital opening", "The opening of the genital duct, close to the anus.", 328, 121),
        ("Epitaenia", "The ridge that divides the cavity into two chambers.", 168, 268, "R"),
    ])

# ── Starfish ──
def stpts(r1, r2, c=200, rot=-90, wid=11):
    o = []
    for i in range(5):
        a = rot + i * 72
        o += [pt(c, c, r2, a - 36), pt(c, c, r1 * .62, a - 15), pt(c, c, r1 * .95, a - wid * .55), pt(c, c, r1, a), pt(c, c, r1 * .95, a + wid * .55), pt(c, c, r1 * .62, a + 15)]
    return o


ST = stpts(190, 62)
spn = "".join(L(X, y, X + 7 * nx, y + 7 * ny, "#a85a2a", 2.4) for X, y, nx, ny in along(ST, 9))
arms = ""
for i in range(5):
    g = P("M34 -13L160 -7Q174 0 160 7L34 13Z", "#fbe3c4", sw=1.6) + L(34, 0, 164, 0, "#b5784a", 1.3)
    g += "".join(E(40 + k * 8.2, s * (3.6 + (k % 2) * 3.4) * (1 - k * .02), 2.7, fill="#fff", s="#b5533c", sw=1.2) for k in range(15) for s in (-1, 1)) + E(178, 0, 3.6, fill=RED, sw=1.2)
    arms += G(g, 200, 200, 1, -90 + i * 72)
art = [spn, P(spline(ST), "#ee9a5d", sw=2.6), arms, E(200, 200, 30, fill="#fbe3c4", sw=2), E(200, 200, 11, fill="#6d2f22", sw=2), *(P("M22 0L34 -6L34 6Z", "#a85a2a", sw=1.2, x=f'transform="translate(200 200) rotate({-54 + i * 72})"') for i in range(5))]
add("Echinodermata", "starfish-oral", "Starfish (Asterias): lower side",
    "Asterias lives only in the sea. The lower (oral) side has the mouth and faces the ground.",
    400, 384, art, [
        ("Arm (ray)", "There are five arms round a central disc: pentamerous radial symmetry.", 70, 179),
        ("Ambulacral groove", "A groove along the middle of each arm. It holds the tube feet.", 124, 175),
        ("Mouth", "In the centre of the disc. The stomach can be pushed out through it to digest a mussel.", 196, 200, "L"),
        ("Oral spines", "Small groups of spines at the corners of the mouth. They protect it.", *map(round, pt(200, 200, 30, 162))),
        ("Terminal tentacle", "A small feeler at the tip of the arm with a red eye spot below it that senses light.", 200, 22, "R"),
        ("Tube feet", "Soft tubes with suckers in four rows. They serve for walking, holding, catching food and breathing.", *map(round, pt(200, 200, 100, -20))),
        ("Marginal spines", "Short stiff spines along the edges.", *map(round, pt(200, 200, 150, 45))),
        ("Peristome", "The soft membrane round the mouth.", 216, 214),
    ])

from random import Random
rnd = Random(4)
dots = ""
for i in range(5):
    a = -90 + i * 72
    for k in range(34):
        rr = rnd.uniform(20, 172)
        off = rnd.uniform(-1, 1) * (30 * (1 - rr / 200) + 6)
        X, y = 200 + rr * cos(radians(a)) - off * sin(radians(a)), 200 + rr * sin(radians(a)) + off * cos(radians(a))
        dots += E(X, y, 3.2, fill="#fbe3c4", s="#a85a2a", sw=1.2) if k % 3 else E(X, y, 1.8, fill="#7d2f22", s="none")
mx, my = pt(200, 200, 42, -54)
art = [spn, P(spline(ST), "#ee9a5d", sw=2.6), dots, E(200, 200, 26, fill="#f3ad78", s="none"), E(mx, my, 11, fill="#fff", sw=2), star(mx, my, 10, 9, 0, INK, 2, 1.2), E(194, 206, 4.5, fill="#4a1d14", sw=1.4)]
add("Echinodermata", "starfish-aboral", "Starfish: upper side",
    "The upper (aboral) side is convex and darker. It has the anus and the madreporite.",
    400, 384, art, [
        ("Central disc", "The middle part from which the arms arise.", 176, 196),
        ("Anus", "A very small opening near the centre.", 194, 206, "L"),
        ("Spines", "Short blunt calcareous spines in irregular rows.", *map(round, pt(200, 200, 120, 126))),
        ("Madreporite", "A round grooved plate between two arms. Sea water enters the water vascular system here.", round(mx), round(my)),
        ("Papulae", "Thin skin gills (dermal branchiae) between the spines. They serve for breathing and excretion.", *map(round, pt(200, 200, 105, -18))),
        ("Pedicellariae", "Tiny two-bladed pincers. They keep the skin clean and protect it.", *map(round, pt(200, 200, 105, 54))),
        ("Interradius", "The space between two arms.", *map(round, pt(200, 200, 64, 18))),
    ])

art = [P(spline(ST), "#fdf0e2", s="#d9b08c", sw=2)]
for i in range(5):
    g = L(38, 0, 166, 0, DEEP, 6)
    for k in range(9):
        X = 56 + k * 12.5
        q = 1 - k * .045
        for s in (-1, 1):
            g += L(X, 0, X, s * 12 * q, DEEP, 2.2) + E(X, s * 17 * q, 4.6 * q + .6, 5.4 * q + .6, SKY, DEEP, 1.4)
    art.append(G(g, 200, 200, 1, -90 + i * 72))
art += [E(200, 200, 38, s=DEEP, sw=7)]
for i in range(5):
    for o in ((-9, 9) if i else (9,)):
        X, y = pt(200, 200, 30, -54 + i * 72 + o)
        art.append(E(X, y, 5, fill="#8fd0c0", sw=1.4))
sx, sy = pt(200, 200, 38, -54)
ex, ey = pt(200, 200, 78, -54)
art += [L(sx, sy, ex, ey, INK, 10), L(sx, sy, ex, ey, "#f0c36a", 6), E(ex, ey, 12, fill="#fff"), star(ex, ey, 10, 9, 0, INK, 2, 1.2),
        ARR(ex + 48, ey - 34, ex + 16, ey - 12, DEEP)]
add("Echinodermata", "starfish-water-vascular", "Starfish: water vascular system",
    "This system of water-filled canals is found only in echinoderms. It works the tube feet by water pressure.",
    400, 384, art, [
        ("Radial canal", "One canal runs along each arm from the ring canal.", *map(round, pt(200, 200, 110, 198))),
        ("Ring canal", "A canal round the mouth. It joins all five radial canals.", *map(round, pt(200, 200, 38, 160))),
        ("Tiedemann's bodies", "Nine small glands on the ring canal. They make the amoeboid cells of the fluid.", *map(round, pt(200, 200, 30, 135)), "L"),
        ("Madreporite", "The sieve plate where sea water enters.", round(ex), round(ey)),
        ("Stone canal", "An S-shaped tube with hard calcareous walls. It leads from the madreporite to the ring canal.", *map(round, pt(200, 200, 58, -54))),
        ("Lateral canals", "Short side canals, each going to one tube foot. A valve stops back-flow.", *map(round, (200 + 81 * cos(radians(-18)) + 7 * sin(radians(18)), 200 + 81 * sin(radians(-18)) + 7 * cos(radians(18))))),
        ("Ampulla and tube foot", "When the bulb (ampulla) contracts, water is pushed into the foot, which becomes longer. The sucker then holds the ground.", *map(round, (200 + 93.5 * cos(radians(54)) - 15 * sin(radians(54)), 200 + 93.5 * sin(radians(54)) + 15 * cos(radians(54)))), "R"),
    ], "Path of water: madreporite → stone canal → ring canal → radial canal → lateral canal → tube foot.")

# ── Chordata ──
rows = [(0, "Phylum Chordata", "notochord, hollow nerve cord, gill slits", YEL), (1, "Urochordata", "Herdmania", SKY), (1, "Cephalochordata", "Branchiostoma", SKY), (1, "Vertebrata", "backbone", YEL),
        (2, "Agnatha (Cyclostomata)", "Petromyzon, Myxine", "#cfe8bd"), (2, "Gnathostomata", "with jaws", YEL), (3, "Chondrichthyes", "Scoliodon", BLUE), (3, "Osteichthyes", "Labeo, Catla", BLUE), (3, "Amphibia", "frog, toad", "#cfe8bd"),
        (3, "Reptilia", "lizard, cobra", "#cfe8bd"), (3, "Aves", "pigeon", ORG), (3, "Mammalia", "man, rat, bat", ORG)]
art, parts = [], []
txt = ["At some stage of life all have a notochord, a dorsal hollow nerve cord, gill slits in the pharynx and a tail behind the anus.",
       "Sea squirts. The notochord is present only in the tail of the larva. The body has a test (tunic).",
       "Lancelets. The notochord runs the whole length up to the tip of the head and stays for life.",
       "The notochord is replaced by a backbone. They have a skull and a brain.",
       "No jaws and no paired fins. The mouth is a round sucker. Example: lamprey.",
       "Vertebrates with jaws and usually paired fins or limbs.",
       "Fishes with a skeleton of cartilage, placoid scales and gill slits without a cover.",
       "Fishes with a bony skeleton, gills covered by an operculum and usually an air bladder.",
       "Moist skin without scales, three-chambered heart, larva in water. Skull with two occipital condyles.",
       "Dry skin with horny scales, eggs with shell laid on land. Skull with one occipital condyle.",
       "Feathers, wings, hollow (pneumatic) bones and four-chambered heart. Warm-blooded.",
       "Hair and milk glands, four-chambered heart. Warm-blooded. Most give birth to young ones."]
last = {}
for i, (lv, n, ex_, f) in enumerate(rows):
    X, y = 16 + lv * 34, 14 + i * 42
    if lv:
        py = last[lv - 1]
        art.append(P(f"M{16 + (lv - 1) * 34 + 16} {py + 32}V{y + 16}H{X}", s="#8b90b5", sw=2))
    last[lv] = y
    art.append(R(X, y, 440 - X, 32, f, 9, sw=1.8) + f'<text class="nm" x="{X + 34}" y="{y + 21}" font-size="15" font-weight="700" fill="{INK}">{n}</text>' + f'<text x="432" y="{y + 21}" font-size="12.5" fill="{INK}" text-anchor="end">{ex_ if lv else ""}</text>')
    parts.append((n, txt[i], X + 17, y + 16, "I"))
add("Chordata", "chordata-classification", "Chordata: outline classification",
    "Learn the groups in this order. Animals without a backbone (Urochordata and Cephalochordata) are the protochordates.",
    450, 520, art, parts, "Older books also place Hemichordata (Balanoglossus) in Chordata. It is now a separate phylum of non-chordates.")

top = lambda X: 100 - 46 * (max(0, 1 - ((X - 215) / 205) ** 2)) ** .55
bot = lambda X: 100 + 50 * (max(0, 1 - ((X - 215) / 205) ** 2)) ** .55
xs = [14, 40, 80, 130, 190, 250, 310, 360, 400, 416]
o = [(X, top(X)) for X in xs] + [(X, bot(X)) for X in reversed(xs)]
art = [P("M396 74C420 40 448 72 456 98C446 126 420 150 396 124Z", "#dcecfb", sw=1.8), P(spline(o), "#fbe9dc", sw=2.4)]
art += [P(f"M{X} {top(X) + 3:.0f}L{X + 15} {(top(X) + 92) / 2 + 8:.0f}L{X} {104 if X > 230 else 98}", s="#d9a48c", sw=1.4) for X in range(56, 398, 17)]
art += [P("M22 100C20 116 30 132 52 136L60 112C46 112 36 108 22 100Z", "#f7d3c0", sw=2), *(L(26 + i * 6, 110 + i * 5, 14 + i * 7, 122 + i * 6, "#b5533c", 1.8) for i in range(6)),
        P("M62 112C120 104 200 106 252 112L252 128C200 140 120 140 62 132Z", "#f6b7a6", sw=1.8), *(P(f"M{70 + i * 9} 110L{66 + i * 9} 134", s="#a8475a", sw=2.2) for i in range(20)),
        P("M252 114C300 108 350 104 392 116L392 122C350 118 300 122 252 126Z", "#a9cf8a", sw=1.8), P("M176 134C190 146 214 142 232 128", "#7fae5e", sw=1.6),
        P("M24 96C120 82 320 84 440 98C320 104 120 102 24 96Z", ORG, sw=1.8), P("M36 90C130 74 310 76 412 92", s=DEEP, sw=4, x='stroke-linecap="round"'), E(36, 90, 4.5, fill=DEEP, sw=1.3),
        E(286, 143, 6, 4, "#fff", sw=1.8), E(392, 121, 4, fill=INK)]
add("Chordata", "branchiostoma", "Branchiostoma (Amphioxus): the chordate plan",
    "This small sea animal shows all the chief chordate characters as an adult.",
    460, 170, art, [
        ("Dorsal nerve cord", "A hollow nerve tube along the back, above the notochord. A chief chordate character.", 150, 80),
        ("Notochord", "A stiff elastic rod that supports the body. Here it reaches the front tip of the head.", 60, 94),
        ("Oral hood and cirri", "A hood round the mouth with stiff threads that keep out sand.", 30, 124),
        ("Pharyngeal gill slits", "Many slits in the wall of the pharynx. Water passes through them and food is filtered.", 118, 126),
        ("Atriopore", "The opening through which water leaves the atrium.", 286, 143, "L"),
        ("Myotomes", "V-shaped muscle blocks. They bend the body in swimming.", 330, 74),
        ("Caudal fin", "The fin on the tail.", 444, 84),
        ("Anus", "Opens on the lower side, well in front of the tail tip.", 392, 121),
        ("Post-anal tail", "The part of the body behind the anus.", 412, 108),
        ("Intestine", "Digests and absorbs the food.", 320, 118),
    ])

w1 = [(150, 116), (146, 170), (156, 230), (146, 290), (158, 350), (150, 410), (154, 452)]
d = spline(w1, False)
art = [P(d, s=INK, sw=40, x='stroke-linecap="round"'), P(d, s="#f3d08d", sw=35, x='stroke-linecap="round"'), *(P(f"M{118 + (i % 2) * 2} {140 + i * 12}Q100 {146 + i * 12} 126 {152 + i * 12}M{180 - (i % 2) * 2} {140 + i * 12}Q200 {146 + i * 12} 174 {152 + i * 12}", "#f0bf70", sw=1.6) for i in range(8)),
        P(d, s="#c98f3c", sw=2), *(E(146 + s * 9, 144 + i * 8, 2.3, fill=INK, s="none") for i in range(12) for s in (-1, 1)), *(E(153, 256 + i * 9, 11, 4, "#a9cf8a", sw=1.2) for i in range(10)),
        P("M118 92C116 106 118 120 124 124L176 124C182 120 184 106 182 92Z", "#e98f5a", sw=2.4), P("M150 12C176 26 184 62 164 92L136 92C116 62 124 26 150 12Z", "#f6c48e", sw=2.4), P("M138 92Q150 100 162 92", s="#6d2f22", sw=5), E(154, 466, 5, fill=INK)]
add("Chordata", "balanoglossus", "Balanoglossus (acorn worm)",
    "A soft burrowing sea animal of the group Hemichordata. It has gill slits, but its 'notochord' (stomochord) is not a true one.",
    300, 480, art, [
        ("Proboscis", "The front cone. It is used for digging in the sand.", 132, 50),
        ("Collar", "A short thick ring behind the proboscis.", 122, 108),
        ("Genital wings", "Side folds of the trunk that hold the gonads.", 112, 176),
        ("Trunk", "The long main part of the body.", 142, 390),
        ("Mouth", "Lies on the lower side, between proboscis and collar.", 156, 96),
        ("Gill pores", "Openings of the gill slits in two rows. They show the link with chordates.", 156, 176),
        ("Hepatic region", "The part with small liver sacs (caeca).", 164, 292),
        ("Anus", "At the hind end of the trunk.", 154, 466, "R"),
    ])

art = [P(spline([(108, 300), (70, 220), (76, 130), (92, 70), (96, 28), (128, 22), (138, 60), (156, 92), (190, 88), (220, 60), (246, 76), (238, 116), (232, 180), (228, 250), (194, 300)]), "#f6c0c8", sw=2.8),
       P(spline([(118, 284), (90, 220), (96, 140), (108, 80), (124, 76), (150, 112), (196, 110), (216, 140), (212, 220), (188, 284)]), "#fde6ea", s="#c06a86", sw=1.6), P("M108 90C106 160 104 220 124 262L160 258C156 200 146 140 126 88Z", "#fff6d8", sw=1.6),
       *(L(108 + i * 1, 110 + i * 12, 134 + i * 1.8, 106 + i * 12, "#c79a3a", 1.4) for i in range(13)), P("M160 256C190 260 200 230 186 200C176 176 190 150 214 118", s="#7fae5e", sw=7), E(176, 236, 13, 9, RED, sw=1.6),
       E(112, 24, 18, 8, "#7d2f3a", sw=2.2, rot=-10), E(234, 66, 17, 8, "#7d2f3a", sw=2.2, rot=30), P("M100 296C96 320 110 336 150 338C192 336 206 320 200 296Z", "#b99b62", sw=2.4), ARR(92, -6, 108, 14, DEEP), ARR(246, 54, 270, 34, DEEP)]
add("Chordata", "herdmania", "Herdmania (sea squirt)",
    "The adult is fixed to a rock or shell and does not look like a chordate. Only its tadpole larva has a notochord, in the tail (Urochordata).",
    300, 344, art, [
        ("Branchial siphon", "The higher opening (mouth). Water enters here.", 104, 26),
        ("Test (tunic)", "The thick outer covering, made of tunicin, which is like cellulose.", 78, 160),
        ("Pharynx", "A large sac with many gill slits (stigmata). It filters food and takes oxygen.", 118, 190),
        ("Foot", "The base that fixes the animal.", 118, 326),
        ("Atrial siphon", "The second opening. Water, waste and sex cells leave here.", 236, 64),
        ("Mantle", "The muscular body wall under the test. When it contracts, water squirts out.", 214, 180),
        ("Heart", "A simple tube. It changes the direction in which it pumps blood.", 180, 238),
        ("Intestine", "Digests the food; it opens into the atrium.", 196, 158),
    ])

lam = [(20, 92), (36, 70), (70, 60), (140, 56), (230, 60), (330, 66), (410, 78), (440, 92), (410, 104), (330, 112), (230, 118), (140, 122), (70, 120), (38, 116)]
art = [P("M236 62C250 32 280 34 294 64ZM310 66C340 20 420 40 452 92C430 132 390 130 330 112Z", "#a9bfd6", sw=2), P(spline(lam), "#b9a98a", sw=2.6), E(26, 98, 15, 23, "#7d2f3a", sw=2.4, rot=24), *(E(*pt(26, 98, 9, a, 15), 2, fill=YEL, sw=.8) for a in range(0, 360, 45)),
        E(74, 78, 7, fill="#fff"), E(74, 78, 3, fill=INK), E(58, 60, 4, 3, INK), *(E(96 + i * 15, 90, 4, 6, INK) for i in range(7)), E(306, 112, 4, fill=INK)]
add("Chordata", "petromyzon", "Petromyzon (lamprey)",
    "A cyclostome: a vertebrate without jaws. It sticks to fishes and sucks their blood.",
    460, 150, art, [
        ("Single nostril", "One median nostril on the top of the head.", 58, 60),
        ("Eye", "Well developed in the adult.", 74, 78),
        ("Buccal funnel", "The round sucking mouth with horny teeth. There are no jaws.", 24, 104),
        ("Gill slits", "Seven pairs of round openings.", 126, 92),
        ("Dorsal fins", "Fins only in the middle line. There are no paired fins.", 268, 44),
        ("Caudal fin", "The tail fin.", 440, 76),
        ("Smooth skin", "The skin is slimy and has no scales.", 330, 88),
        ("Cloacal region", "The anus and the urinogenital opening lie here.", 306, 112),
    ])

sh = [(12, 92), (40, 76), (90, 62), (150, 56), (220, 62), (300, 78), (366, 90), (392, 94), (366, 108), (300, 118), (220, 132), (150, 138), (96, 130), (60, 116), (30, 104)]
art = [P("M160 60C172 36 184 18 206 10C202 32 206 48 220 64Z", "#7f9bb8"), P("M306 82C314 68 322 62 334 60C330 72 334 80 342 88Z", "#7f9bb8"), P("M372 90C400 66 424 38 446 12C446 44 430 76 412 96C424 110 432 124 434 142C412 134 392 120 372 104Z", "#7f9bb8"),
        P("M302 116C310 130 320 138 334 140C328 128 330 118 336 110Z", "#7f9bb8"), P(spline(sh), "#a9bfd6", sw=2.6), P("M16 96C60 112 100 122 150 126C220 122 300 112 366 104C300 118 220 132 150 138C96 134 50 118 16 96Z", "#eef4fa", s="none", sw=0), P(spline(sh), sw=2.6),
        P("M136 120C150 150 172 172 200 180C196 154 184 132 172 118Z", "#7f9bb8"), P("M244 124C252 140 264 148 280 150C276 138 274 128 270 120Z", "#7f9bb8"), E(68, 84, 6, fill="#fff"), E(68, 84, 2.6, fill=INK), E(34, 98, 3.4, 2.4, INK), P("M44 108Q62 116 74 112", s=INK, sw=2.6),
        *(P(f"M{108 + i * 9} 84Q{104 + i * 9} 98 {108 + i * 9} 112", s=INK, sw=2.4) for i in range(5)), P("M160 88C230 88 310 94 372 97", s="#56708c", sw=1.8, x='stroke-dasharray="7 4"')]
add("Chordata", "scoliodon", "Scoliodon (dog fish)",
    "A small shark of the Indian seas. Its skeleton is made of cartilage (Chondrichthyes, Elasmobranchii) and it gives birth to young ones.",
    460, 190, art, [
        ("Eye", "Large, with a nictitating membrane that protects it.", 68, 84),
        ("Nostril", "Used only for smell, not for breathing.", 34, 98),
        ("Mouth", "A curved slit on the lower side of the head.", 58, 113),
        ("Gill slits", "Five pairs, without a cover (operculum).", 117, 104),
        ("Pectoral fin", "The front paired fin. It helps in steering.", 174, 156),
        ("First dorsal fin", "A large fin on the back that keeps the body steady.", 188, 34, "R"),
        ("Second dorsal fin", "A smaller fin nearer the tail.", 326, 68),
        ("Heterocercal tail", "The two lobes are unequal: the backbone bends into one lobe. It drives the fish forward.", 432, 40),
        ("Lateral line", "A row of sense organs that feel movements of the water.", 300, 93),
        ("Pelvic fin", "The hind paired fin. In the male it carries a clasper for mating.", 264, 138),
        ("Anal fin", "A single fin behind the cloaca.", 318, 128),
    ])

vane = [(150, 16), (190, 60), (206, 130), (204, 220), (186, 290), (160, 316), (140, 316), (108, 290), (94, 220), (92, 130), (110, 60)]
art = [P(spline(vane), "#cfe0f3", sw=2.2)]
for i in range(27):
    y = 44 + i * 10
    w_ = 54 * sin(min(1, (y - 6) / 330) * pi) ** .6
    art += [L(150, y + 14, 150 - w_, y - 10, "#5e7fa8", 1.4), L(150, y + 14, 150 + w_, y - 10, "#5e7fa8", 1.4)]
art += [*(P(f"M150 {y}Q{150 + s * 26} {y - 4} {150 + s * 36} {y + 14}", s="#8fa9c8", sw=1.8) for y in (324, 334, 344) for s in (-1, 1)), P("M147 24L144 330L146 440Q150 452 154 440L156 330L153 24Z", "#f7efd9", sw=1.8), E(150, 440, 3, fill=INK), E(150, 344, 3, 4, INK),
        E(296, 176, 74, fill="#fff", sw=2.4), L(256, 236, 256, 116, "#5e7fa8", 7), L(312, 244, 312, 108, "#5e7fa8", 7), *(L(256, 140 + i * 17, 306, 122 + i * 17, "#d17a3a", 2.4) + L(312, 124 + i * 17, 266, 144 + i * 17, "#4f8a48", 2.4) + E(300, 124 + i * 17, 2.4, fill="#d17a3a", s="none") for i in range(6)), L(204, 176, 222, 176, INK, 1.6)]
add("Chordata", "feather", "Quill feather of a bird",
    "Feathers are found only in birds. They help in flight and keep the body warm. The circle shows a small part magnified.",
    380, 456, art, [
        ("Rachis", "The solid upper part of the shaft. It carries the barbs.", 148, 90, "L"),
        ("Vane", "The flat blade on both sides of the rachis.", 100, 150),
        ("Barbs", "Thin parallel side branches of the rachis.", 116, 224),
        ("After-shaft", "A small tuft at the base of the vane.", 122, 336),
        ("Calamus (quill)", "The hollow lower part of the shaft, fixed in the skin.", 147, 390, "L"),
        ("Inferior umbilicus", "The opening at the base. Blood entered here in the growing feather.", 150, 440, "L"),
        ("Barbules", "Fine side branches of the barbs.", 280, 148),
        ("Hooklets (barbicels)", "Tiny hooks that join neighbouring barbules, so the vane stays firm.", 300, 192),
        ("Superior umbilicus", "A small opening where the quill meets the rachis.", 150, 344, "R"),
    ])

def hbox(X, y, t, a, v, cols, sep):
    s_ = ""
    if a == 1:
        s_ += R(X - 30, y - 46, 60, 40, cols[0], 14)
    else:
        s_ += R(X - 46, y - 46, 44, 40, cols[0], 12) + R(X + 2, y - 46, 44, 40, cols[1], 12)
    if v == 1:
        s_ += P(f"M{X - 44} {y}L{X + 44} {y}C{X + 44} {y + 44} {X + 14} {y + 64} {X} {y + 68}C{X - 14} {y + 64} {X - 44} {y + 44} {X - 44} {y}Z", cols[2], sw=2.4)
    else:
        s_ += P(f"M{X} {y}L{X - 46} {y}C{X - 46} {y + 44} {X - 14} {y + 64} {X} {y + 68}Z", cols[2], sw=2.4) + P(f"M{X} {y}L{X + 46} {y}C{X + 46} {y + 44} {X + 14} {y + 64} {X} {y + 68}Z", cols[3], sw=2.4)
    if sep:
        s_ += L(X, y + 68, X, y + 34, INK, 4)
    return s_ + ARR(X - (18 if a > 1 else 0), y - 12, X - (18 if a > 1 else 0), y + 14, INK, 2) + (ARR(X + 18, y - 12, X + 18, y + 14, INK, 2) if a > 1 else "") + cap(X, y + 92, t, 15)


B_, R_, M_ = "#8fb4ec", "#ee8b84", "#c79bcf"
art = [hbox(80, 64, "Fish", 1, 1, [B_, B_, B_, B_], 0), hbox(230, 64, "Amphibian", 2, 1, [B_, R_, M_, M_], 0), hbox(380, 64, "Reptile", 2, 1, [B_, R_, M_, M_], 1), hbox(155, 250, "Crocodile", 2, 2, [B_, R_, B_, R_], 0), hbox(310, 250, "Bird, mammal", 2, 2, [B_, R_, B_, R_], 0),
       R(40, 366, 18, 18, B_, 4, sw=1.5), T(64, 380, "less oxygen", 13, w=500, anchor="start"), R(174, 366, 18, 18, R_, 4, sw=1.5), T(198, 380, "rich in oxygen", 13, w=500, anchor="start"), R(324, 366, 18, 18, M_, 4, sw=1.5), T(348, 380, "mixed", 13, w=500, anchor="start")]
add("Chordata", "vertebrate-hearts", "Hearts of vertebrates",
    "Upper boxes are auricles and lower ones are ventricles. More complete division keeps rich and poor blood apart.",
    460, 392, art, [
        ("Fish: 2 chambers", "One auricle and one ventricle. Blood passes through the heart once in each round (single circulation).", 30, 18, "I"),
        ("Amphibian: 3 chambers", "Two auricles and one ventricle, where the blood gets partly mixed.", 170, 18, "I"),
        ("Reptile: 3 chambers", "Two auricles and one ventricle that is partly divided.", 320, 18, "I"),
        ("Crocodile: 4 chambers", "The only reptiles with a completely divided ventricle.", 95, 204, "I"),
        ("Bird and mammal", "Four chambers and complete double circulation. The aortic arch is the right one in birds and the left one in mammals.", 250, 204, "I"),
    ])
