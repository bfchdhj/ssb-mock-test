"""Chemistry."""
import kit
from kit import *

kit.SUBJECT = "Chemistry"
A, B_, M, L_ = "Atomic structure", "Chemical bonding", "Matter and solutions", "Laboratory"
el = lambda X, y, r=7: E(X, y, r, fill="#3f6fd1", sw=1.4) + L(X - r * .5, y, X + r * .5, y, "#fff", 1.8)
arr = ARR
c = 200
nuc = "".join(E(c + a, c + b, 10, fill=f, sw=1.4) + (T(c + a, c + b + 5, "+", 14, "#fff") if f == RED else "") for a, b, f in ((-16, -14, RED), (3, -20, "#c9cbd6"), (18, -8, RED), (-22, 4, "#c9cbd6"), (20, 11, "#c9cbd6"), (-14, 20, RED), (6, 22, "#c9cbd6"), (-4, -4, RED), (8, 5, RED), (-6, 9, "#c9cbd6"), (12, 26, RED), (-24, -10, "#c9cbd6")))
art = [E(c, c, 160, s="#a9b0cf", sw=2, x='stroke-dasharray="7 6"'), E(c, c, 92, s="#a9b0cf", sw=2, x='stroke-dasharray="7 6"'), E(c, c, 40, fill="#fff3c4", sw=2), nuc, *(el(*pt(c, c, 92, a), 9) for a in (30, 210)), *(el(*pt(c, c, 160, a), 9) for a in (-45, 45, 135, 225))]
add(A, "carbon-atom", "Structure of an atom (carbon)", "Carbon has atomic number 6 and mass number 12: 6 protons, 6 neutrons and 6 electrons (2, 4).", 400, 380, art, [
    ("Nucleus", "The small, heavy centre. Almost all the mass of the atom is here. Discovered by Rutherford (1911).", 166, 182),
    ("Neutron", "Has no charge. Mass about 1 u. Discovered by Chadwick (1932).", 178, 204),
    ("Second shell (L)", "Holds up to 8 electrons. In carbon it has 4, the valence electrons.", *map(round, pt(c, c, 160, 172))),
    ("Electron", "Charge -1. Mass about 1/1837 of a proton. Discovered by J. J. Thomson (1897).", *map(round, pt(c, c, 160, -45))),
    ("Proton", "Charge +1, mass about 1 u. The number of protons is the atomic number.", 218, 192),
    ("First shell (K)", "Holds up to 2 electrons.", *map(round, pt(c, c, 92, 0))),
], "The largest number of electrons in shell n is 2n²: K 2, L 8, M 18, N 32.")

lobe = lambda f, r: P("M0 0C-26 -22 -22 -62 0 -62C22 -62 26 -22 0 0Z", f, sw=2, x=f'transform="rotate({r})"')
ax = L(-62, 0, 62, 0, "#8b90b5", 1.4) + L(0, -72, 0, 72, "#8b90b5", 1.4)
art = [G(ax + E(0, 0, 42, fill="#a8cdf4", sw=2, x='fill-opacity=".85"'), 76, 80), G(ax + lobe("#f6a15b", 0) + lobe("#ffd9b0", 180), 230, 80), G(ax + lobe("#f6a15b", 90) + lobe("#ffd9b0", 270), 384, 80), G(ax + "".join(lobe(["#8fcf7e", "#d9efcd"][i % 2], 45 + 90 * i) for i in range(4)), 150, 264), G(ax + lobe("#8fcf7e", 0) + lobe("#8fcf7e", 180) + E(0, 0, 36, 10, "#d9efcd", sw=2), 312, 264), cap(76, 176, "s", 17), cap(230, 176, "p (along y)", 15), cap(384, 176, "p (along x)", 15), cap(150, 360, "d (four lobes)", 15), cap(312, 360, "d (z²)", 15)]
add(A, "orbitals", "Shapes of orbitals", "An orbital is the space round the nucleus where an electron is most likely to be found. Each orbital holds at most 2 electrons.", 460, 370, art, [
    ("s orbital", "Round like a ball. There is one in each shell: 2 electrons.", 20, 24, "I"),
    ("p orbital", "Shaped like a dumb-bell. There are three (px, py, pz): 6 electrons in all.", 174, 24, "I"),
    ("p orbital, other direction", "The three p orbitals are at right angles to each other.", 326, 24, "I"),
    ("d orbital", "There are five: 10 electrons in all. Four of them have four lobes.", 92, 208, "I"),
    ("dz² orbital", "The fifth d orbital has two lobes and a ring.", 254, 208, "I"),
], "f orbitals: seven, 14 electrons in all. Order of filling: 1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p 6s 4f 5d 6p.")

at = lambda X, y, sym, shells, f, last=None, miss=0: "".join(E(X, y, 20 + 17 * (i + 1), s="#b3b9d6", sw=1.6) + "".join(el(*pt(X, y, 20 + 17 * (i + 1), 360 * k / (8 if n > 2 else 2) + (0 if i else 90)), 4.6) for k in range(n)) for i, n in enumerate(shells)) + E(X, y, 19, fill=f, sw=2) + T(X, y + 6, sym, 16)
art = [at(96, 92, "Na", (2, 8), "#cdbcf0"), E(96, 92, 71, s="#b3b9d6", sw=1.6), el(167, 92, 5.6), at(346, 92, "Cl", (2, 8), "#b9e0a8"), E(346, 92, 71, s="#b3b9d6", sw=1.6), *(el(*pt(346, 92, 71, a), 4.6) for a in (0, 45, 90, 135, 225, 270, 315)), E(275, 92, 6, s=RED, sw=1.8, x='stroke-dasharray="3 3"'), arr(176, 88, 264, 88, RED, 3, -.18), arr(220, 176, 220, 206),
       at(120, 268, "Na⁺", (2, 8), "#cdbcf0"), at(320, 268, "Cl⁻", (2, 8), "#b9e0a8"), E(320, 268, 71, s="#b3b9d6", sw=1.6), *(el(*pt(320, 268, 71, a), 4.6) for a in range(0, 360, 45)), P("M184 256H238M184 280H238", s=RED, sw=3, x='stroke-dasharray="6 5"')]
add(B_, "ionic-bond", "Ionic bond: sodium chloride", "One atom gives electrons and the other takes them. The two ions then attract each other.", 440, 346, art, [
    ("Sodium atom (2, 8, 1)", "Has one electron in its outer shell and loses it easily.", 18, 30, "I"),
    ("Electron moves", "The outer electron of sodium passes to chlorine.", 220, 44, "I"),
    ("Chlorine atom (2, 8, 7)", "Needs one electron to complete 8 (octet).", 426, 30, "I"),
    ("Sodium ion (Na+)", "A cation: it has lost one electron.", 48, 214, "I"),
    ("Attraction", "Opposite charges pull each other. This is the ionic (electrovalent) bond.", 211, 236, "I"),
    ("Chloride ion (Cl-)", "An anion: it has gained one electron.", 412, 214, "I"),
], "Ionic compounds have high melting points, dissolve in water and conduct electricity when melted or dissolved.")

wat = lambda X, y, k=1, r=0: G(L(0, 0, -44, 36, INK, 7) + L(0, 0, 44, 36, INK, 7) + E(0, 0, 27, fill="#f4a9a2", sw=2.2) + T(0, 7, "O", 19) + E(-46, 38, 17, fill="#f1f2f8", sw=2) + T(-46, 44, "H", 16) + E(46, 38, 17, fill="#f1f2f8", sw=2) + T(46, 44, "H", 16) + "".join(E(a, b, 3.6, fill=INK, s="none") for a, b in ((-20, -29), (-11, -34), (11, -34), (20, -29))), X, y, k, r)
art = [wat(210, 70, 1.25), wat(110, 240, .95), wat(320, 240, .95), P("M160 134L118 200M262 134L312 200", s=DEEP, sw=3, x='stroke-dasharray="4 6"'), P("M182 98Q210 116 238 98", s=RED, sw=2.4), T(210, 132, "104.5°", 14, RED), T(152, 90, "δ+", 15, DEEP) if 0 else "", T(132, 146, "δ+", 15, DEEP), T(288, 146, "δ+", 15, DEEP), T(258, 60, "δ−", 15, RED)]
add(B_, "water-molecule", "Water: covalent and hydrogen bonds", "In a covalent bond two atoms share electrons. Water is a bent, polar molecule.", 420, 310, art, [
    ("Lone pairs", "Two pairs of electrons of oxygen that are not shared. They push the bonds closer.", 190, 32),
    ("Hydrogen atom", "Slightly positive (δ+), because oxygen pulls the shared electrons.", 152, 118),
    ("Hydrogen bond", "A weak attraction between hydrogen of one molecule and oxygen of another. It gives water its high boiling point.", 136, 172),
    ("Oxygen atom", "Slightly negative (δ−). It is more electronegative than hydrogen.", 230, 72),
    ("Covalent bond", "One shared pair of electrons between oxygen and hydrogen.", 246, 100),
    ("Bond angle", "104.5° in water. In methane it is 109.5° and in ammonia 107°.", 214, 108, "R"),
])

from random import Random
rnd = Random(2)
box = lambda X: P(f"M{X} 30V170H{X + 124}V30", "#f7f9ff", sw=3)
ball = lambda X, y: E(X, y, 9.4, fill="#8fb4ec", sw=1.6)
liq = [(16 + i * 19.6 + rnd.uniform(-4, 4), 158 - j * 19 + rnd.uniform(-3, 3)) for i in range(6) for j in range(4)]
gas = [(20, 52), (64, 40), (104, 66), (36, 98), (82, 106), (16, 146), (62, 150), (108, 138)]
art = [box(8), *(ball(8 + 22 + i * 20, 158 - j * 20) for i in range(5) for j in range(4)), box(168), *(ball(168 + X * .98, y) for X, y in liq), box(328), *(ball(328 + X, y) + L(328 + X + 12, y - 8, 328 + X + 20, y - 14, "#8b90b5", 1.8) for X, y in gas), arr(118, 14, 182, 14, RED), arr(278, 14, 342, 14, RED), arr(182, 212, 118, 212, DEEP), arr(342, 212, 278, 212, DEEP), cap(70, 194, "Solid", 16), cap(230, 194, "Liquid", 16), cap(390, 194, "Gas", 16), P("M390 222C390 262 70 262 70 230", s="#8a72c6", sw=2.4, x='stroke-dasharray="6 5"'), arr(70, 240, 70, 222, "#8a72c6")]
add(M, "states-of-matter", "States of matter", "Heat makes the particles move faster and lets them move apart.", 460, 272, art, [
    ("Solid", "Particles are close and fixed. It has its own shape and volume.", 20, 44, "I"), ("Melting", "Solid to liquid. Ice melts at 0°C.", 150, 34, "I"), ("Liquid", "Particles are close but slide. It has a fixed volume but no fixed shape.", 180, 44, "I"),
    ("Boiling (vaporization)", "Liquid to gas. Water boils at 100°C at normal pressure.", 310, 34, "I"), ("Gas", "Particles are far apart and move freely. It fills any space.", 440, 44, "I"), ("Condensation", "Gas to liquid, on cooling.", 310, 232, "I"), ("Freezing", "Liquid to solid, on cooling.", 150, 232, "I"), ("Deposition", "Gas straight to solid. The opposite change, solid to gas, is sublimation (camphor, iodine, dry ice).", 230, 256, "I"),
])

cols = ["#d7301f", "#e5532d", "#ef7a35", "#f6a13c", "#fac64a", "#f7e35a", "#c9dd5b", "#7fc46f", "#4fb08a", "#3f9fb5", "#3f82c4", "#4a62c0", "#5a48b0", "#63369c", "#5a2482"]
art = [*(R(8 + i * 29.6, 70, 29.6, 56, cl, sw=1.6) + T(22.8 + i * 29.6, 104, str(i), 15, "#fff" if i < 3 or i > 9 else INK) for i, cl in enumerate(cols)), arr(200, 152, 20, 152, RED, 3), arr(260, 152, 440, 152, "#5a48b0", 3), cap(110, 176, "More acidic", 15), cap(350, 176, "More basic", 15), *(L(8 + 29.6 * (p + .5), 70, 8 + 29.6 * (p + .5), 48, INK, 1.6) for p in (1.5, 2.4, 4.4, 6.5, 7.4, 9.4, 11.3, 13.4)), *(T(8 + 29.6 * (p + .5), y, t, 12.5) for p, y, t in ((1.5, 40, "Stomach"), (2.4, 20, "Lemon"), (4.4, 40, "Tomato"), (6.5, 20, "Milk"), (7.4, 40, "Blood"), (9.4, 20, "Baking soda"), (11.3, 40, "Ammonia"), (13.4, 20, "NaOH")))]
add(M, "ph-scale", "The pH scale", "pH = -log[H+]. It was introduced by Sorensen in 1909. One step means ten times more or less hydrogen ions.", 460, 250, art, [
    ("Acid (pH below 7)", "Has more H+ ions. Turns blue litmus red.", 60, 206, "I"), ("Neutral (pH 7)", "Pure water at 25°C. H+ and OH- are equal.", 230, 206, "I"), ("Base (pH above 7)", "Has more OH- ions. Turns red litmus blue and phenolphthalein pink.", 400, 206, "I"),
], "Human blood is slightly basic: pH 7.35 to 7.45. Gastric juice is about 1.5 to 2.")

bk = lambda X, f: P(f"M{X} 130V300Q{X} 314 {X + 14} 314H{X + 126}Q{X + 140} 314 {X + 140} 300V130", "#fff", sw=3) + P(f"M{X + 3} 176V299Q{X + 3} 311 {X + 15} 311H{X + 125}Q{X + 137} 311 {X + 137} 299V176Z", f, s="none", sw=0)
art = [bk(30, "#e4e7f4"), bk(280, "#a8cdf4"), R(66, 96, 26, 180, "#b3b6c4", 3, sw=2.2), R(362, 96, 26, 180, "#d98a4a", 3, sw=2.2), P("M79 96V36H186M264 36H375V96", s=INK, sw=3), E(225, 36, 28, fill="#fff3c4", sw=2.4), T(225, 42, "V", 18), P("M124 260V120Q124 100 144 100H306Q326 100 326 120V260", s=INK, sw=24), P("M124 260V120Q124 100 144 100H306Q326 100 326 120V260", s="#fdf0d2", sw=19), arr(104, 20, 170, 20, RED), arr(288, 20, 350, 20, RED), T(79, 292, "Zn", 15), T(375, 292, "Cu", 15), T(79, 196, "−", 20), T(375, 196, "+", 20), arr(98, 236, 114, 246, "#6b6f8e", 2), arr(342, 246, 358, 236, DEEP, 2)]
add(L_, "daniell-cell", "Daniell cell", "A galvanic cell changes chemical energy into electricity. Zn + Cu²⁺ → Zn²⁺ + Cu. It gives about 1.1 volts.", 450, 324, art, [
    ("Electron flow", "Electrons pass through the wire from zinc to copper.", 138, 20),
    ("Anode (zinc, negative)", "Oxidation: Zn → Zn²⁺ + 2 electrons. The rod becomes thinner.", 70, 140),
    ("Zinc sulphate solution", "Zinc ions go into it.", 42, 226),
    ("Voltmeter", "Measures the voltage of the cell.", 246, 28),
    ("Cathode (copper, +)", "Reduction: Cu²⁺ + 2 electrons → Cu. Copper settles on the rod.", 384, 140),
    ("Copper sulphate solution", "A blue solution. Its colour slowly fades.", 408, 226),
    ("Salt bridge", "A tube with a salt such as KCl in agar. It completes the circuit and keeps the solutions neutral.", 300, 100),
], "Remember: ANode OXidation, REDuction CAThode (AN OX, RED CAT).")

art = [R(150, 380, 130, 14, "#6b6f8e", 4, sw=2), R(166, 371, 108, 9, "#fff", 2, sw=1.8), R(155, 10, 8, 372, "#b3b6c4", 2, sw=1.8), R(159, 92, 63, 10, "#6b6f8e", 3, sw=1.8), P("M210 14H230V238L224 250H216L210 238Z", "#fff", sw=2.4), R(211.5, 60, 17, 176, "#cdbcf0", s="none", sw=0), *(L(222, 40 + i * 11, 230, 40 + i * 11, INK, 1.4) for i in range(18)), R(204, 246, 32, 10, "#f6a15b", 3, sw=1.8), P("M216 256H224L221 276H219Z", "#fff", sw=1.8), E(220, 286, 3, 5, "#cdbcf0", sw=1.2), P("M208 290V312L172 362Q170 370 180 370H260Q270 370 268 362L232 312V290", "#fff", sw=2.6), P("M194 336H246L265 362Q266 367 260 367H180Q174 367 175 362Z", "#f7c4dc", s="none", sw=0), E(224, 94, 12, 8, "none", sw=0, s="none")]
art = [G("".join(art), -60, 0)]
add(L_, "titration", "Titration set-up", "Titration finds the strength of a solution by adding another solution of known strength drop by drop until the reaction is just complete.", 330, 400, art, [
    ("Stand and clamp", "Hold the burette upright.", 99, 120),
    ("Conical flask", "Holds the solution to be tested, measured with a pipette, and 1-2 drops of indicator.", 126, 344),
    ("White tile", "Placed under the flask so that the colour change is seen clearly.", 114, 376),
    ("Burette", "A long glass tube marked to 0.1 ml. Rinse it first with the solution that will fill it.", 166, 34),
    ("Known solution (titrant)", "Read its level at the bottom of the curve (meniscus), at eye level.", 160, 150),
    ("Stopcock", "Controls the flow, drop by drop.", 172, 251),
    ("End point", "The indicator just changes colour. Phenolphthalein: colourless in acid, pink in base.", 170, 354),
], "At the end point: N₁V₁ = N₂V₂.")

art = [G(P("M86 60V120C40 136 30 200 74 220H118C162 200 152 136 106 120V60Z", "#fff", sw=2.6) + P("M52 176C54 204 66 218 76 219H116C128 216 138 200 140 176Z", "#a8cdf4", s="none", sw=0) + "".join(E(X, y, 3, fill="#fff", sw=1.2) for X, y in ((80, 200), (96, 192), (110, 204), (92, 210))), 0, 0), R(82, 48, 28, 16, "#c98f5a", 3, sw=1.8), L(96, 10, 96, 104, INK, 7), L(96, 10, 96, 104, "#fff", 4), L(96, 60, 96, 104, RED, 2.4), E(96, 106, 5, fill=RED, sw=1.2),
       P("M106 84L140 96", s=INK, sw=16), P("M104 83L142 97", s="#fff", sw=11), G(R(0, -17, 200, 34, "#dcecfb", 8, sw=2.4) + R(-14, -6, 236, 12, "#fff", 3, sw=1.8), 140, 97, 1, 20), P("M170 122L164 146", s=DEEP, sw=6), P("M306 142L312 122", s=DEEP, sw=6) , arr(330, 100, 314, 118, DEEP, 2.2) if 0 else "", P("M340 170Q356 178 358 200", s=INK, sw=13), P("M338 169Q356 178 358 202", s="#fff", sw=8), E(358, 214, 2.6, 4, "#a8cdf4", sw=1), P("M344 216V262L318 314Q316 322 326 322H390Q400 322 398 314L372 262V216", "#fff", sw=2.6), P("M330 292H386L396 314Q397 319 390 319H326Q319 319 320 314Z", "#dcecfb", s="none", sw=0),
       P("M96 300C84 282 90 266 96 250C104 266 110 282 96 300Z", "#f6a15b", sw=1.8), R(86, 300, 20, 40, "#6b6f8e", 3, sw=1.8), R(66, 338, 60, 10, "#6b6f8e", 3, sw=1.8), P("M36 228H156M46 228V348M146 228V348", s=INK, sw=4)]
add(L_, "distillation", "Simple distillation", "Separates a liquid from dissolved solids, or two liquids whose boiling points differ by about 25°C or more.", 420, 356, art, [
    ("Thermometer", "Shows the temperature of the vapour. Its bulb is level with the side arm.", 96, 24),
    ("Distillation flask", "The mixture is boiled here.", 46, 164),
    ("Boiling chips", "Small pieces of porcelain that make boiling smooth.", 80, 200),
    ("Burner", "Gives heat.", 90, 316),
    ("Condenser (Liebig)", "A tube with a cold water jacket. The vapour cools and becomes liquid.", 246, 126),
    ("Water out", "Warm water leaves at the upper end.", 166, 138, "L"),
    ("Water in", "Cold water enters at the lower end, so the jacket stays full.", 310, 130),
    ("Receiver", "Collects the pure liquid, the distillate.", 380, 296),
])
