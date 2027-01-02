"""A ship that has sunk on purpose, so that a much bigger thing can float over the top of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyuptotheankles"
SEED = 4260
NAME = "It Has Sunk on Purpose"
DESCRIPTION = "A ship that has sunk on purpose, so that a much bigger thing can float over the top of it. It lets the water in until there is only the front of it showing, and the four corners. Then the tugs bring along something that nobody could ever pick up, and they park it very carefully over the place where the deck is. Then it pumps the water out again. Up they come, both of them. They are going twelve thousand miles like that, and the one on top is doing none of the work."
ORIGIN = {
    "maker": "a thing that was built in the wrong place",
    "today": "twelve thousand miles of sea",
    "needs": "pumps, and a lot of patience",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.90, 0.10, 0.42])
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


LONG = 0.86
WIDE = 0.40


def under(d):
    # let the water in until there is only the front of it showing
    x = math.atan2(d @ F, d @ UP)
    z = math.asin(max(-1.0, min(1.0, d @ S)))
    if d @ UP < 0:
        return 9.0
    return max(abs(x + 0.02) / LONG, abs(z) / WIDE)


def rise(d):
    u = under(d)
    x = math.atan2(d @ F, d @ UP)
    if u < 1:
        return R - 2
    return R + 118 + 9 * math.sin(7 * x + 3 * (d @ S) * 4) * min(1.0, u - 1)


def D(t, z, h):
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def slab(w, t, z, h, size, hue, tip=0.0):
    c = D(t, z, h)
    d = W.unit(c)
    f = turned(d, D(t + 0.02, z, h) - c)
    w.plate(c, W.unit(d + f * tip), f, size, hue)


def deck(w):
    for i in range(20):
        t = -0.80 + 1.56 * (i + 0.5) / 20
        for j in range(5):
            w.part = "deck"
            slab(w, t, 58 * (j - 2), 20, (55, 12, 34), C if (i + j) % 4 else W.BLUE)
        for m in (-1, 1):
            w.part = "hull"
            c = D(t, m * 152, 8)
            w.plate(c, S, UP, (34, 11, 30), C)
    for t in (-0.72, 0.62):                                       # and the four corners
        for m in (-1, 1):
            w.part = "tower"
            for h in range(5):
                c = D(t, m * 118, 52 + 50 * h)
                d = W.unit(c)
                f = turned(d, F if abs(d @ F) < 0.9 else -UP)
                for v, n in ((f, S), (-f, S), (S, f), (-S, f)):
                    w.plate(c + v * 25, v, d, (44, 8, 46), C if h % 2 == 0 else W.BLUE)
    for h in range(7):                                            # only the front of it
        w.part = "bridge"
        t = 0.76
        for j in range(5):
            c = D(t, 56 * (j - 2), 46 + 46 * h)
            d = W.unit(c)
            f = turned(d, D(t + 0.02, 0, 0) - D(t, 0, 0))
            w.plate(c - f * 20, f, d, (52, 9, 42), (W.BLUE if h % 2 else C) if h < 6 else A)
            w.plate(c + f * 34, f, d, (52, 9, 42), C if h < 6 else A)
    c = D(0.76, 0, 370)
    d = W.unit(c)
    w.part = "mast"
    w.plate(c + d * 40, S, d, (12, 12, 94), W.BLUE)
    w.plate(c + d * 60, S, np.cross(d, S), (9, 9, 60), A)


def rig(w):
    # doing none of the work
    base = 156
    for m in (-1, 1):
        w.part = "pontoon"
        for i in range(9):
            t = -0.56 + 0.115 * i
            slab(w, t, m * 82, base, (62, 40, 52), B if i % 2 else A)
        w.part = "leg"
        for t in (-0.46, -0.08, 0.28):
            for h in range(4):
                c = D(t, m * 82, base + 48 + 46 * h)
                d = W.unit(c)
                hoop(w, c, d, S, 24, 7, 42, 10, (B if h % 2 else W.BLUE,), 0.0)
    top = R + base + 236
    w.part = "platform"
    a = -0.09
    u = W.unit(UP * math.cos(a) + F * math.sin(a))
    f = turned(u, F)
    for i in range(7):
        for j in range(5):
            w.plate(u * top + f * 62 * (i - 3) + S * 62 * (j - 2), u, f, (58, 15, 58), B if (i + j) % 2 else W.BLUE)
    for i in range(7):
        for m in (-1, 1):
            w.plate(u * (top + 26) + f * 62 * (i - 3) + S * 158 * m, S, f, (30, 7, 58), C)
    w.part = "derrick"
    for h in range(6):
        r, q = 66 - 9 * h, 66 - 9 * (h + 1)
        y = top + 12 + 58 * h
        for j in range(4):
            g = math.tau * (j + 0.5) / 4
            e = math.tau * (j + 1.5) / 4
            p = u * y + (f * math.cos(g) + S * math.sin(g)) * r
            stick(w, p, u * (y + 58) + (f * math.cos(g) + S * math.sin(g)) * q, 10, 10, C)
            stick(w, p, u * (y + 58) + (f * math.cos(e) + S * math.sin(e)) * q, 6, 6, W.BLUE)
    w.part = "cabin"
    for i in range(3):
        for h in range(2 + (i == 1)):
            w.plate(u * (top + 30 + 38 * h) - f * 146 + S * 72 * (i - 1), u, S, (66, 33, 66), (A, W.BLUE, B)[(i + h) % 3])
    p = u * (top + 26) + f * 160 - S * 60                         # a crane that is not to be touched
    w.part = "crane"
    stick(w, p, p + u * 90, 19, 19, A)
    stick(w, p + u * 88, p + u * 170 + f * 180 - S * 30, 12, 12, A)
    stick(w, p + u * 170 + f * 180 - S * 30, p + u * 60 + f * 180 - S * 30, 4, 4, W.BLUE)


def tug(w, d, f, k, hue):
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    w.part = "tug"
    for i in range(4):
        w.plate(c + (f * (28 * i - 42) + d * 14) * k, d, f, ((40, 44, 40, 26)[i] * k, 22 * k, 26 * k), hue)
    w.plate(c + (d * 42 - f * 2) * k, d, f, (27 * k, 30 * k, 34 * k), W.BLUE)
    w.plate(c + (d * 74 - f * 18) * k, f, d, (13 * k, 13 * k, 30 * k), C)
    w.part = "wake"
    for j in range(6):
        for m in (-1, 1):
            e = W.unit(c - f * (64 + 30 * j) * k + s * m * (18 + 13 * j) * k)
            w.plate(e * (rise(e) + 9), e, turned(e, f + s * m * 0.4), (11 * k, 8, 27 * k), W.BLUE)


def tugs(w):
    for t, z, hue in ((-1.12, -120, A), (-1.12, 120, A), (0.10, 390, A), (-0.35, -400, A), (1.18, 0, A)):
        d = W.unit(D(t, z, 0) if abs(z) < 200 else UP * math.cos(t) + F * math.sin(t) + S * z / 420)
        f = turned(d, d - UP)
        tug(w, d, f, 1.25, hue)
        a = d * (rise(d) + 40) - f * 50
        b = D(max(-0.42, min(0.2, t)), max(-70, min(70, z)), 290)
        w.part = "rope"
        n = 9
        for i in range(n):
            p = a + (b - a) * i / n - W.unit(a + b) * 38 * math.sin(math.pi * i / n)
            q = a + (b - a) * (i + 1) / n - W.unit(a + b) * 38 * math.sin(math.pi * (i + 1) / n)
            stick(w, p, q, 6, 6, C)


def others(w):
    # they are going twelve thousand miles like that
    n = 0
    for i in range(60):
        z = 0.10 - 1.04 * (i + 0.5) / 60
        a = 2.399963 * i
        d = spot(a, math.acos(z))
        if i % 5 != 2 or under(d) < 1.35:
            continue
        n += 1
        f = turned(d, np.cross(d, UP) + 0.1 * UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 5)
        w.part = "ship"
        for j in range(6):
            w.plate(c + f * (40 * j - 100) + d * 13, d, f, (62 if j < 5 else 36, 20, 37), C)
        w.plate(c + f * 78 + d * 56, f, d, (56, 26, 60), W.BLUE)
        w.part = "load"
        if n % 3 == 0:                                            # a crane, lying down
            for j in range(5):
                w.plate(c + f * (34 * j - 126) + d * (44 + 15 * j), W.unit(d - f * 0.4), f, (22, 13, 34), B)
        elif n % 3 == 1:                                          # somebody else's boat
            for j in range(4):
                w.plate(c + f * (36 * j - 96) + d * 42, d, f, (34 if j < 3 else 18, 26, 33), A)
            w.plate(c - f * 60 + d * 74, f, d, (24, 24, 34), B)
        else:
            for g in (-1, 1):
                hoop(w, c - f * 40 + s * 17 * g + d * 60, s, f, 28, 9, 30, 8, (B, A), 0.0)


def sea(w):
    def paint(d, i, h):
        u = under(d)
        if u < 1:
            return ("bottom", W.BLUE, False, 0)
        x = math.atan2(d @ F, d @ UP)
        g = math.sin(9 * x + 5 * math.sin(3 * d @ S)) * math.sin(6 * d @ S + x)
        return ("sea", A if g > 0.62 else B if g < -0.55 else W.BLUE, (i + 2 * h) % 2 == 0 and u > 1.5, 0)
    ground(w, rise, 56, paint)
    w.part = "edge"                                               # the side of the water
    for i in range(26):
        t = -LONG - 0.02 + 2 * LONG * (i + 0.5) / 26
        for m in (-1, 1):
            for h in range(2):
                p = W.unit(UP * math.cos(t) + F * math.sin(t)) * math.cos(WIDE) + S * m * math.sin(WIDE)
                w.plate(p * (R + 30 + 54 * h), S, turned(p, F * math.cos(t) - UP * math.sin(t)), (50, 7, 2 * LONG * R / 26), A if (i + h) % 2 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rig(w)
    deck(w)
    tugs(w)
    others(w)
    sea(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="anchor")
    land.first(w, "crane", "derrick", "cabin", "mast", "bridge", "tower", "platform", "leg", "pontoon", "tug", "rope", "load", "ship", "deck", "hull", "wake", "edge", "bottom", "sea", "core")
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
    "whole": look(S * 900 + F * 260 + UP * 760, UP * 560, 104, UP),
    "deck": look(D(-1.05, 60, 170), D(0.3, 0, 100), 104, UP),
    "side": look(S * 620 + UP * 600 - F * 60, UP * 640, 104, UP),
    "above": look(UP * 1160 + F * 40, UP * 500, 104, F),
    "front": look(D(1.35, -210, 330), D(0.2, 0, 260), 104, UP),
    "far": look(-F * 940 - S * 300 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Buoys", "cytoplasm": ("Moorings", "even"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parthenope", "Space", 4), ("Harlequin", "Mass", 4), ("Octopus", "Charge", 4), ("SpinyLobster", "Time", 4), ("FanWorm", "Time", 4))]
HIVES = []
