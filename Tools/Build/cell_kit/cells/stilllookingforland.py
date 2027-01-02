"""Figureheads off a great many wrecked ships, all in one place and all leaning forward.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stilllookingforland"
SEED = 4272
NAME = "They Are Still Looking for Land"
DESCRIPTION = "The wooden ladies, sailors and beasts that were carved for the fronts of old sailing ships, saved from the wrecks and set up again on their own bows round one sea, so that they all lean out at once. The biggest is a woman in a cyan dress with one arm out, on the front of a ship that is not there, and the sea underneath is the one that they came out of. Fly up in front of the lady and look her in the face, then go down the line between the others"
ORIGIN = {
    "maker": "a shipwright with a chisel and some paint",
    "today": "a tree for each of them",
    "needs": "a rock that was not on the map",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.30], [0.92, 0.16, 0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def swell(d):
    return math.sin(6.5 * (d @ F) + 2.2 * math.sin(3 * d @ S) + 1.6 * d @ UP)


def rise(d):
    return R + 12 + 11 * swell(d)


def bow(w, c, d, f, k, hue, rows=4, cols=3, spar=True):
    # the ship that is not there
    s = np.cross(d, f)
    w.part = "bow"
    for r in range(rows):
        h = 12 + 25 * r
        x = 6 * r
        for m in (-1, 1):
            v = W.unit(-f + s * m * (0.42 + 0.09 * r))
            for j in range(cols):
                w.plate(c + (f * (x - 4) + d * h + v * (20 + 37 * j)) * k, W.unit(np.cross(v, d) * m - d * 0.18), v, (22 * k, 9 * k, 35 * k), hue if (r + j) % 3 else W.BLUE)
    w.part = "stem"
    for r in range(rows + 1):
        w.plate(c + (f * (6 * r + 5) + d * (6 + 24 * r)) * k, f, W.unit(d + f * 0.24), (12 * k, 13 * k, 23 * k), A if hue == C else C)
    if not spar:
        return
    w.part = "spar"
    a = c + (d * (25 * rows + 20) - f * 10) * k
    v = W.unit(f + d * 0.42)
    for j in range(4):
        w.plate(a + v * (30 + 46 * j) * k + d * 32 * k, np.cross(v, s), v, (9 * k, 9 * k, 43 * k), W.BLUE)


def lady(w, c, d, f, k, dress, hair, fine=False):
    s = np.cross(d, f)
    v = W.unit(d * 0.86 + f * 0.50)
    o = W.unit(f * 0.86 - d * 0.50)

    def at(x, z, h):
        return c + (o * x + s * z + v * h) * k
    w.part = "face"
    w.plate(at(4, 0, 158), o, v, (22 * k, 20 * k, 29 * k), C)
    w.plate(at(1, 0, 139), v, o, (11 * k, 11 * k, 11 * k), C)
    if fine:
        for m in (-1, 1):
            w.plate(at(16, m * 5.6, 162), o, s, (3.4 * k, 4 * k, 5.6 * k), A)
            w.plate(at(16, m * 5.8, 167), o, W.unit(s - v * m * 0.2), (1.6 * k, 3 * k, 7 * k), B)
        w.plate(at(17, 0, 157), o, v, (3.6 * k, 5 * k, 7 * k), W.BLUE)
        w.plate(at(16, 0, 150), o, s, (2.8 * k, 4 * k, 9 * k), B)
    w.part = "hair"
    w.plate(at(-2, 0, 176), v, s, (27 * k, 9 * k, 27 * k), hair)
    for r in range(5 if fine else 3):
        q = 172 - r * (17 if fine else 26)
        for m in (-1, 0, 1):
            w.plate(at(-13 - 5 * r, m * (12 + 2 * r), q), W.unit(-o + s * m * 0.5), W.unit(v + o * 0.28 + s * m * 0.1 * math.sin(2 * r)), (12 * k, 8 * k, (17 if fine else 25) * k), hair if (r + m) % 4 else W.BLUE)
    w.part = "arm"
    a = at(3, 21, 126)
    b = at(76, 34, 150)
    stick(w, a, b, 10 * k, 10 * k, C)
    w.plate(b + W.unit(b - a) * 9 * k, v, W.unit(b - a), (13 * k, 6 * k, 16 * k), C)
    a = at(2, -21, 126)
    b = at(14, -26, 90)
    stick(w, a, b, 11 * k, 10 * k, C)
    stick(w, b, at(20, -4, 108), 9 * k, 9 * k, C)
    w.part = "dress"
    n = 14 if fine else 7
    rows = ((123, 17, 21), (103, 14, 19), (83, 18, 21), (62, 24, 22), (41, 30, 22), (20, 37, 22), (-1, 44, 22))
    for i, (h, r, t) in enumerate(rows):
        hoop(w, at(-3 - max(0, 3 - i) * 0.5, 0, h), v, o, r * k, n, t * k * 0.95, 8 * k, (dress,) if i % 3 else (dress, W.BLUE), 0.0 if i < 2 else 0.28)


def sailor(w, c, d, f, k):
    s = np.cross(d, f)
    v = W.unit(d * 0.9 + f * 0.43)
    o = W.unit(f * 0.9 - d * 0.43)

    def at(x, z, h):
        return c + (o * x + s * z + v * h) * k
    w.part = "face"
    w.plate(at(4, 0, 144), o, v, (24 * k, 21 * k, 28 * k), C)
    w.plate(at(15, 0, 133), o, s, (13 * k, 9 * k, 22 * k), W.BLUE)
    w.part = "hair"
    w.plate(at(2, 0, 163), v, s, (38 * k, 7 * k, 44 * k), B)
    w.plate(at(0, 0, 171), v, s, (24 * k, 10 * k, 26 * k), B)
    w.part = "arm"
    a, b = at(6, 25, 116), at(36, 27, 142)
    stick(w, a, b, 11 * k, 11 * k, A)
    stick(w, at(18, 14, 148), at(78, 17, 153), 8 * k, 8 * k, W.BLUE)
    w.part = "dress"
    for r in range(5):
        w.plate(at(0, 0, 112 - 24 * r), o, v, ((46 + 4 * r) * k, 28 * k, 22.5 * k), A if r != 2 else C)


def beast(w, c, d, f, k, kind):
    s = np.cross(d, f)
    w.part = "face"
    pts = [c + (f * (14 + 21 * j + (0 if kind else 9 * math.sin(j))) + d * (18 + 25 * j)) * k for j in range(5)]
    if kind == 0:                                                 # a lion
        e = pts[3] + (f * 24 + d * 15) * k
        g = W.unit(f - d * 0.1)
        w.plate(e, g, d, (38 * k, 30 * k, 38 * k), C)
        w.plate(e + (g * 22 - d * 8) * k, g, s, (15 * k, 18 * k, 21 * k), W.BLUE)
        w.plate(e + (g * 34 - d * 4) * k, g, s, (7 * k, 6 * k, 11 * k), B)
        for m in (-1, 1):
            w.plate(e + (g * 17 + s * m * 10 + d * 8) * k, g, s, (6 * k, 6 * k, 7 * k), A)
            stick(w, pts[1] + (s * m * 20) * k, pts[1] + (s * m * 24 + f * 52 + d * 8) * k, 15 * k, 15 * k, C)
        w.part = "hair"
        hoop(w, e - g * 8 * k, g, d, 37 * k, 11, 16 * k, 13 * k, (B,), -0.3)
        w.part = "dress"
        for j in range(3):
            hoop(w, pts[j], W.unit(d + f * 0.8), f, (27 - 2 * j) * k, 7, 27 * k, 9 * k, (C,))
    else:                                                         # a unicorn, or a swan
        hue = B if kind == 1 else W.BLUE
        e = pts[4] + (f * 20 + d * 14) * k
        g = W.unit(f - d * (0.45 if kind == 1 else 0.1))
        w.plate(e, np.cross(g, s), g, (21 * k, 23 * k, (54 if kind == 1 else 34) * k), hue)
        for m in (-1, 1):
            w.plate(e + (s * m * 12 + d * 5) * k, s, g, (6 * k, 5 * k, 7 * k), C)
        if kind == 1:
            v = W.unit(f + d * 0.8)
            for j in range(4):
                w.plate(e + (d * 16 + v * (10 + 19 * j)) * k, np.cross(v, s), v, ((10 - 2 * j) * k, (10 - 2 * j) * k, 18 * k), C if j % 2 else A)
        else:
            w.plate(e + g * 31 * k, d, g, (12 * k, 9 * k, 28 * k), C)
            for m in (-1, 1):
                for j in range(4):
                    v = W.unit(-f + d * (0.9 - 0.25 * j) + s * m * 0.35)
                    w.plate(pts[0] + (s * m * 27 + d * (20 - 8 * j)) * k + v * 48 * k, W.unit(np.cross(v, d)), v, (15 * k, 7 * k, 82 * k), W.BLUE if j % 2 else A)
        w.part = "dress"
        for j in range(4):
            hoop(w, pts[j] + (f * 3 + d * 4) * k, W.unit(d + f * 0.8), f, (22 - 3.4 * j) * k, 7, 29 * k, 8 * k, (hue,))
        if kind == 1:
            w.part = "hair"
            for j in range(5):
                w.plate(pts[0] + (pts[4] - pts[0]) * (j / 4.0) + (d * 22 - f * 21) * k, W.unit(d - f), W.unit(f + d), (9 * k, 20 * k, 21 * k), A)


def great(w):
    d = UP
    f = turned(d, F + S * 0.35)
    c = d * (R + 6)
    bow(w, c - f * 60, d, f, 2.5, B, 5, 4, False)
    lady(w, c + f * 55 + d * 118, d, f, 2.3, A, B, True)


def others(w):
    made = [UP]
    n = 0
    for i in range(300):
        z = 0.80 - 1.72 * (i + 0.5) / 300
        a = 2.399963 * i + 0.4
        d = spot(a, math.acos(z))
        if any(d @ e > (0.76 if e is UP else 0.905) for e in made):
            continue
        made.append(d)
        f = turned(d, UP * 0.25 + np.cross(UP, d) * (1 if n % 2 else -1))
        c = d * (rise(d) - 5)
        k = 1.0 + 0.12 * (n % 3)
        bow(w, c, d, f, k, B if n % 3 == 2 else C)
        e = c + (f * 30 + d * 52) * k
        q = n % 6
        if q in (0, 3):
            lady(w, e, d, f, 0.92 * k, (B, A)[q == 3], (A, B)[q == 3])
        elif q == 1:
            beast(w, e, d, f, k, 0)
        elif q == 2:
            sailor(w, e, d, f, k)
        else:
            beast(w, e, d, f, k, q - 3)
        n += 1
    n = 0
    for i in range(170):
        z = 0.86 - 1.8 * (i + 0.5) / 170
        d = spot(2.399963 * i + 1.7, math.acos(z))
        if any(d @ e > (0.85 if e is UP else 0.955) for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, F * math.sin(n) + S * math.cos(n))
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        if n % 2:                                                 # and a gull that is not looking for anything
            w.part = "gull"
            p = c + d * (90 + 40 * (n % 3))
            w.plate(p, d, f, (13, 12, 34), W.BLUE)
            w.plate(p + f * 22, d, f, (6, 6, 12), C)
            for m in (-1, 1):
                w.plate(p + s * m * 25 + d * 7, W.unit(d - s * m * 0.4), W.unit(s * m + d * 0.4), (16, 5, 38), W.BLUE)
                w.plate(p + s * m * 58 + d * 9, W.unit(d + s * m * 0.3), W.unit(s * m - d * 0.3), (11, 5, 30), A)
        else:
            w.part = "plank"
            for j in range(3):
                w.plate(c + s * (17 * j - 17) + f * 9 * math.sin(3 * j + n), d, W.unit(f + s * 0.12 * (j - 1)), (13, 8, 74 - 14 * j), C if j % 2 else W.BLUE)


def sea(w):
    def paint(d, i, h):
        v = swell(d)
        return ("sea", (W.BLUE if v > 0.72 else A if v > 0.15 else W.BLUE if v > -0.45 else B), (i + 2 * h) % 3 == 0 and d @ UP < 0.6, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    great(w)
    others(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="shell")
    land.first(w, "face", "hair", "arm", "dress", "stem", "spar", "bow", "gull", "plank", "sea", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(F * 900 + S * 300 + UP * 930, UP * 600, 104, UP),
    "face": look(UP * 900 + (F + S * 0.35) * 420, UP * 850 + (F + S * 0.35) * 130, 104, UP),
    "below": look(UP * 520 + (F + S * 0.35) * 330 + S * 120, UP * 760 + (F + S * 0.35) * 120, 104, UP),
    "row": look(spot(1.0, 1.15) * (R + 250), spot(1.6, 1.4) * (R + 70), 104, spot(1.2, 1.2)),
    "close": look(spot(3.4, 1.2) * (R + 190), spot(3.8, 1.5) * (R + 90), 104, spot(3.5, 1.3)),
    "far": look(-F * 900 + S * 520 + UP * 420, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Masks", "membrane": "Krakenattack", "cytoplasm": ("Wreck", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BoxJelly", "Time", 4), ("Cucumaria", "Mass", 4), ("Cyanea", "Charge", 4), ("Haliclystus", "Space", 4), ("Harlequin", "Charge", 4))]
HIVES = []
