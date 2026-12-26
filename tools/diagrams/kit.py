"""Small drawing kit for the syllabus diagrams. Each diagram = SVG art + a list of parts.
Run  python tools/diagrams/build.py  to write frontend/src/diagrams.json."""
from math import cos, sin, pi, radians

INK = "#2b2b52"
PINK, ROSE, TAN, SAND, GREEN, LEAF, BLUE, SKY, YEL, PUR, RED, DEEP, GREY, WHITE, ORG = (
    "#f9c6cf", "#ee8fa0", "#f3d3a2", "#fbeacb", "#b9e0a8", "#5fa85a", "#a8cdf4", "#dcecfb", "#ffd666", "#cdbcf0",
    "#e0574d", "#3f6fd1", "#d5d8e6", "#ffffff", "#f6a15b")
ALL: list[dict] = []
SUBJECT = "Zoology"  # changed by the part files


def _a(fill, s, sw, extra):
    return f'fill="{fill}" stroke="{s}" stroke-width="{sw}" {extra}'


def P(d, fill="none", s=INK, sw=2, x=""):
    return f'<path d="{d}" {_a(fill, s, sw, x)}/>'


def E(cx, cy, rx, ry=None, fill="none", s=INK, sw=2, rot=0, x=""):
    t = f'transform="rotate({rot} {cx} {cy})"' if rot else ""
    return f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry or rx:g}" {t} {_a(fill, s, sw, x)}/>'


def R(X, y, w, h, fill="none", r=0, s=INK, sw=2, rot=0, x=""):
    t = f'transform="rotate({rot} {X + w / 2} {y + h / 2})"' if rot else ""
    return f'<rect x="{X:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" {t} {_a(fill, s, sw, x)}/>'


def L(x1, y1, x2, y2, s=INK, sw=2, x=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{s}" stroke-width="{sw}" stroke-linecap="round" {x}/>'


def T(X, y, text, size=15, fill=INK, w=600, anchor="middle"):
    return f'<text x="{X:g}" y="{y:g}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{text}</text>'


def ARR(x1, y1, x2, y2, s=INK, sw=2.5, bend=0):
    """Arrow, straight or bent."""
    mx, my = (x1 + x2) / 2 - (y2 - y1) * bend, (y1 + y2) / 2 + (x2 - x1) * bend
    from math import atan2
    a = atan2(y2 - my, x2 - mx)
    h = 9
    p = [(x2 - h * cos(a + k), y2 - h * sin(a + k)) for k in (-.45, .45)]
    bx, by = x2 - 6 * cos(a), y2 - 6 * sin(a)
    return (P(f"M{x1:.1f} {y1:.1f}Q{mx:.1f} {my:.1f} {bx:.1f} {by:.1f}", s=s, sw=sw, x='stroke-linecap="round"')
            + f'<path d="M{x2:.1f} {y2:.1f}L{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}Z" fill="{s}"/>')


def pt(cx, cy, r, deg, ry=None):
    a = radians(deg)
    return cx + r * cos(a), cy + (ry or r) * sin(a)


def G(body, tx=0, ty=0, sc=1, rot=0):
    return f'<g transform="translate({tx} {ty}) scale({sc}) rotate({rot})">{body}</g>'


def add(unit, id, title, intro, w, h, art, parts, note=""):
    """parts: (name, explanation, x, y[, 'L' or 'R'])"""
    out = []
    for p in parts:
        name, text, X, y = p[:4]
        side = p[4] if len(p) > 4 else ("L" if X < w / 2 else "R")
        out.append({"name": name, "text": text, "x": round(X), "y": round(y), "side": side})
    ALL.append({"id": id, "subject": SUBJECT, "unit": unit, "title": title, "intro": intro, "note": note, "w": w, "h": h,
                "art": "".join(art) if isinstance(art, list) else art, "parts": out})


# ── curves ──
def spline(pts, closed=True, k=1 / 6):
    """Smooth path through the points."""
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += (f"C{b[0] + (c[0] - a[0]) * k:.1f} {b[1] + (c[1] - a[1]) * k:.1f} "
              f"{c[0] - (e[0] - b[0]) * k:.1f} {c[1] - (e[1] - b[1]) * k:.1f} {c[0]:.1f} {c[1]:.1f}")
    return d + ("Z" if closed else "")


def along(pts, step, closed=True, k=1 / 6):
    """Points at equal distances on spline(pts): (x, y, outward unit normal) for clockwise shapes."""
    n = len(pts)
    g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    q = []
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        c1 = (b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k)
        c2 = (c[0] - (e[0] - b[0]) * k, c[1] - (e[1] - b[1]) * k)
        for j in range(40):
            t = j / 40
            u = 1 - t
            q.append(tuple(u**3 * b[m] + 3 * u * u * t * c1[m] + 3 * u * t * t * c2[m] + t**3 * c[m] for m in (0, 1)))
    out, acc = [], step
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        d = ((x1 - x0)**2 + (y1 - y0)**2)**.5
        acc += d
        if acc >= step and d:
            acc = 0
            out.append((x0, y0, (y1 - y0) / d, -(x1 - x0) / d))
    return out


def hairs(pts, step, length, s=INK, sw=1.3, closed=True, lean=0.35):
    return "".join(L(X, y, X + length * (nx - lean * ny), y + length * (ny + lean * nx), s, sw)
                   for X, y, nx, ny in along(pts, step, closed))


def star(cx, cy, r, n, c, s=INK, r0=0, sw=1.6, rot=0):
    return "".join(L(*pt(cx, cy, r0, rot + 360 * i / n), *pt(cx, cy, r, rot + 360 * i / n), s, sw) for i in range(n))


def cap(X, y, text, size=16):
    """Name written inside the drawing (hidden in self-test mode)."""
    return f'<text class="nm" x="{X:g}" y="{y:g}" font-size="{size}" font-weight="600" fill="{INK}" text-anchor="middle">{text}</text>'
