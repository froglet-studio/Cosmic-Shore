"""A tall wooden church on an island, with twenty-two domes like onions one above another, and not one nail in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notonenail"
SEED = 4300
NAME = "Then He Threw His Axe in the Lake"
DESCRIPTION = "He built it with an axe. There is not one nail in it, only logs cut so that they hold on to each other, and twenty-two domes shaped like onions climbing up on one another's shoulders, each with thousands of little shingles that were cut by hand and shine like silver when it has rained. When it was finished he threw the axe as far as he could into the lake, so that nobody would ever have another one like it. It is all still up. Fly round and round it from the bottom dome to the top one, in under the porch, and out over the lake to look for the axe"
ORIGIN = {
    "maker": "one person with one axe",
    "today": "logs, and more logs",
    "needs": "a lake to throw it in",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def shore(d):
    a = math.atan2(d @ S, d @ F)
    return 0.44 + 0.05 * math.sin(3 * a + 1), 1.50 + 0.12 * math.sin(4 * a) + 0.06 * math.sin(7 * a + 2)


def rise(d):
    q = ang(d)
    near, far = shore(d)
    return R + 4 + 22 * smooth(near + 0.03, near - 0.05, q) + 34 * smooth(far - 0.02, far + 0.10, q) if q > near + 0.03 else R + 4 + 22 * (1 - smooth(near - 0.05, near + 0.03, q))


BASE = R + 26


def onion(w, p, r, n):
    # thousands of shingles, all cut by hand
    w.part = "onion"
    f = W.unit(F + S * 0.3 * n)
    for h, (y, x, t) in enumerate(((0.10, 0.52, -0.3), (0.52, 0.93, -0.35), (0.98, 0.95, 0.35), (1.42, 0.60, 0.8), (1.86, 0.27, 0.6))):
        hoop(w, p + UP * y * r * 1.05, UP, turned(UP, f), r * x, 8 if h < 4 else 6, r * 0.47, 7, (B,) if h != 1 else (B, B, B, W.BLUE), t)
    w.part = "point"
    stick(w, p + UP * r * 2.1, p + UP * r * 3.2, 5 + r * 0.05, 5 + r * 0.05, C)
    w.plate(p + UP * r * 3.25, UP, F, (r * 0.24, r * 0.24, r * 0.24), C)


def church(w):
    c = UP * BASE
    for lo, hi, r in ((0, 128, 122), (128, 214, 84), (214, 296, 53), (296, 366, 27)):
        rows = round((hi - lo) / 20)
        for h in range(rows):                                     # they hold on to each other
            w.part = "log"
            hoop(w, c + UP * (lo + (hi - lo) * (h + 0.5) / rows), UP, F, r - 5 * (h % 2), 8, (hi - lo) / rows * 0.94, 13, (C,) if h % 4 != 3 else (W.BLUE,))
    n = 0
    for many, r, h, k, turn in ((8, 156, 104, 25, 0.0), (4, 112, 196, 23, 0.4), (4, 80, 268, 20, 0.0), (4, 196, 32, 24, 0.4)):
        for i in range(many):
            a = math.tau * i / many + turn
            o = F * math.cos(a) + S * math.sin(a)
            n += 1
            w.part = "log"
            p = c + o * r + UP * h
            hoop(w, p - UP * 15, UP, o, k * 0.55, 6, 30, 7, (C,))
            t = np.cross(UP, o)
            w.part = "gable"
            for g in (-1, 1):
                w.plate(p - UP * 40 + t * 15 * g, W.unit(UP + t * g * 0.9), o, (38, 7, 44), W.BLUE)
            if h < 50:
                w.part = "log"
                for g in (-1, 1):
                    w.plate(c + o * r + t * 24 * g - UP * 4, t, o, (34, 9, 50), C)
            onion(w, p, k, n)
    onion(w, c + UP * 366, 36, 30)
    d = W.unit(F + S * 0.42)                                      # come in under the porch
    t = np.cross(UP, d)
    onion(w, c + d * 232 + UP * 78, 19, 22)
    w.part = "gable"
    for g in (-1, 1):
        for j in range(2):
            w.plate(c + d * (212 + 42 * j) + t * 21 * g + UP * 66, W.unit(UP + t * g * 0.9), d, (52, 7, 40), W.BLUE)
            stick(w, c + d * (212 + 42 * j) + t * 38 * g - UP * 8, c + d * (212 + 42 * j) + t * 38 * g + UP * 48, 9, 9, C)


def throw(w):
    a = 2.45
    d = spot(a, 0.40)
    o = turned(d, spot(a, 0.8) - d)
    person(w, d * (rise(d) + 4), W.unit(d - o * 0.15), o, C, B, (2.9, 0.7), 1.5)
    for j in range(5):                                            # that was the only one he had
        e = spot(a + 0.05 * j, 0.52 + 0.10 * j)
        h = 150 + 150 * math.sin(math.pi * (j + 1.6) / 6.4)
        g = 1.25 * j
        x = turned(e, spot(a, 1.2) - e)
        v = e * math.cos(g) + x * math.sin(g)
        k = 1.0 + 0.17 * j
        p = e * (R + h)
        w.part = "axe"
        t = np.cross(e, x)
        w.plate(p, t, v, (10 * k, 8 * k, 92 * k), C)
        u = np.cross(t, v)
        w.plate(p + (v * 38 + u * 17) * k, t, v, (30 * k, 9 * k, 24 * k), W.BLUE)
        w.plate(p + (v * 38 + u * 37) * k, t, v, (11 * k, 9 * k, 40 * k), W.BLUE)
    e = spot(a + 0.28, 1.08)
    w.part = "ring"
    for r in (34, 66, 102, 142):
        m = round(math.tau * r / 30)
        for i in range(m):
            b = math.tau * i / m
            g = W.unit(e * R + (turned(e, UP) * math.cos(b) + np.cross(e, turned(e, UP)) * math.sin(b)) * r)
            w.plate(g * (R + 14), g, np.cross(g, turned(g, e)), (11, 9, 26), W.BLUE)
    for i in range(9):
        b = math.tau * i / 9
        v = W.unit(e + (turned(e, UP) * math.cos(b) + np.cross(e, turned(e, UP)) * math.sin(b)) * 0.35)
        w.plate(e * (R + 8) + v * (38 + 16 * (i % 3)), turned(v, UP), v, (9, 7, 40), W.BLUE)


def lake(w):
    for i, (a, q) in enumerate(((0.35, 0.62), (0.1, 0.95), (4.1, 0.85), (5.2, 1.15), (3.4, 1.2), (1.4, 1.0))):
        d = spot(a, q)
        f = turned(d, spot(a + 0.5, q) - d)
        s = np.cross(d, f)
        c = d * (R + 10)
        w.part = "boat"
        for j in range(4):
            y = 31 * (j - 1.5)
            b = 21 - 5.5 * abs(j - 1.5)
            for g in (-1, 1):
                w.plate(c + f * y + s * b * g + d * 14, W.unit(s * g - d * 0.5), W.unit(f - s * g * 0.24 * (j - 1.5)), (27, 7, 32), C)
        person(w, c + d * 8 - f * 8, d, f, B, W.BLUE, (1.1, 1.1), 0.95)
        stick(w, c + d * 58 + f * 14 - s * 54, c + d * 40 + f * 14 + s * 54, 6, 6, W.BLUE)
    for i in range(16):
        d = spot(0.40 + 0.7 * i / 16 * 0, 0.47 + 0.021 * i)       # the jetty
        f = turned(d, F)
        w.part = "jetty"
        if i % 2:
            w.plate(d * (R + 32), d, f, (52, 8, 18), C)
    k = 0
    made = []
    for i in range(420):
        d = spot(2.399963 * i, math.acos(1 - 2 * (i + 0.5) / 420))
        q = ang(d)
        near, far = shore(d)
        isle = q < near - 0.03 and q > 0.36 and abs(math.atan2(d @ S, d @ F) - 0.4) > 0.4 and abs(math.atan2(d @ S, d @ F) - 2.45) > 0.3
        if not (q > far + 0.22 or isle) or any(d @ e > (0.968 if not isle else 0.985) for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 7 == 3 and not isle:
            home(w, d, f, C, W.BLUE, 0.95, 1, A)
            continue
        z = 1.0 if not isle else 0.62
        w.part = "tree"
        stick(w, c, c + d * 36 * z, 12 * z, 12 * z, C)
        for h in range(4):
            hoop(w, c + d * (44 + 29 * h) * z, d, f, (34 - 8 * h) * z, 7, 33 * z, 8 * z, (B if k % 3 else W.BLUE,), 0.75)


def country(w):
    def paint(d, i, h):
        q = ang(d)
        near, far = shore(d)
        if q < near:
            return ("isle", C, False, 0)
        if q < far:
            return ("lake", A, q > near + 0.3 and (i + 2 * h) % 4 == 0, 0)
        if q < far + 0.24:
            return ("sand", C, False, 0)
        return ("wood", B if (i + h) % 2 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    church(w)
    throw(w)
    lake(w)
    country(w)
    core(w)
    air.fill(w, "tree", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="candle")
    land.first(w, "hat", "head", "arm", "man", "axe", "point", "onion", "gable", "log", "boat", "jetty", "ring", "window", "house", "roof", "tree", "isle", "lake", "sand", "wood", "core")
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
    "whole": look(F * 620 + S * 420 + UP * 900, UP * 500, 104, UP),
    "church": look(UP * (R + 190) + F * 520 + S * 90, UP * (R + 215), 104, UP),
    "domes": look(UP * (R + 330) + F * 210 - S * 130, UP * (R + 285), 104, UP),
    "porch": look(UP * (R + 60) + W.unit(F + S * 0.42) * 400, UP * (R + 130), 104, UP),
    "axe": look(spot(2.2, 0.35) * (R + 170), spot(2.65, 0.95) * (R + 130), 104, UP),
    "far": look(-F * 860 + S * 560 + UP * 620, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Posy", "membrane": "Woodgrain", "cytoplasm": ("Joinery", "layers"), "sky": "Domes"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caddis", "Charge", 4), ("Clawfish", "Space", 4), ("Argyroneta", "Mass", 4), ("WaterBug", "Time", 4), ("Dytiscus", "Time", 4))]
HIVES = []
