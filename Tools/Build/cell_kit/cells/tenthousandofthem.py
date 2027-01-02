"""A plain with thousands of old brick temples on it, at sunrise, all of them different and nobody in most of them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "tenthousandofthem"
SEED = 4319
NAME = "Everybody Wanted One of His Own"
DESCRIPTION = "There was a king who built a temple so that he would be remembered. Then his son did, and the general, and the general's aunt, and a man who had done well in onions. This went on for two hundred and fifty years, until there were ten thousand of them and no trees left. Now in the morning there is mist as high as the doors, and only the tops stick out, like bells and beehives and pineapples. A boy is taking goats through. Some have a gold one inside sitting quite still. Fly low over the mist between the points, up the steps of the biggest one, and in at a door to see who is sitting there"
ORIGIN = {
    "maker": "a king, his son, the general, and the general's aunt",
    "today": "bricks, and two hundred and fifty years of this",
    "needs": "mist as high as the doors",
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


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    return R + 6 + 12 * (1 + math.sin(3 * a + 5 * q)) * smooth(0.6, 1.0, q)


def tier(w, c, d, f, half, y, tall, hue, part, holes=False):
    s = np.cross(d, f)
    w.part = part
    for k in range(4):
        o = (f, s, -f, -s)[k]
        t = np.cross(d, o)
        for g in ((-1, 1) if holes else (0,)):
            wide = half * 0.62 if holes else half * 1.90
            w.plate(c + d * (y + tall / 2) + o * half + t * g * half * 0.66, W.unit(o + d * 0.08), d, (wide, 10, tall * 0.94), hue)
        w.plate(c + d * (y + tall) + o * half * 0.82, d, t, (half * 0.40, 7, half * 1.62), W.BLUE)


def bell(w, c, d, f, r, y, z, hue, part="bell"):
    # like bells and beehives and pineapples
    w.part = part
    for k, (q, tilt) in enumerate(((1.0, 0.05), (0.90, 0.22), (0.66, 0.5), (0.36, 0.5))):
        hoop(w, c + d * (y + (15 + 31 * k) * z), d, f, r * q, 8, 31 * z, 9, (hue if k % 2 == 0 else hue,), tilt)
    w.part = "point"
    for h in range(4):
        w.plate(c + d * (y + (132 + 25 * h) * z), f, d, ((15 - 3 * h) * z, (15 - 3 * h) * z, 23 * z), C)


def hive(w, c, d, f, r, y, z, hue):
    w.part = "hive"
    for k in range(6):
        q = math.cos(1.35 * (k / 6) ** 1.5)
        hoop(w, c + d * (y + (14 + 27 * k) * z), d, f, r * q, 9, 26 * z, 8, (hue, W.BLUE) if k % 2 else (hue,), 0.05 + 0.10 * k)
    w.part = "point"
    hoop(w, c + d * (y + 178 * z), d, f, r * 0.30, 9, 13 * z, 7, (C,), 0.6)
    w.plate(c + d * (y + 200 * z), f, d, (8 * z, 8 * z, 33 * z), C)


def inside(w, c, d, f, y, z):
    # some have a gold one sitting quite still
    s = np.cross(d, f)
    w.part = "gold"
    for g in (-1, 1):
        w.plate(c + d * (y + 9 * z) + s * 17 * g * z + f * 7 * z, d, W.unit(s * g - f * 0.5), (17 * z, 15 * z, 38 * z), C)
        w.plate(c + d * (y + 44 * z) + s * 21 * g * z, s, W.unit(d * 1 + s * g * -0.1), (9 * z, 11 * z, 38 * z), C)
    w.plate(c + d * (y + 40 * z), f, d, (32 * z, 21 * z, 46 * z), C)
    w.plate(c + d * (y + 76 * z), f, d, (19 * z, 19 * z, 24 * z), C)
    w.plate(c + d * (y + 93 * z), f, d, (9 * z, 9 * z, 11 * z), W.BLUE)


def temple(w, d, f, k, z):
    c = d * (rise(d) + 1)
    kind = k % 4
    hue = (B, C, B, B, A)[k % 5]
    if kind == 0:
        tier(w, c, d, f, 46 * z, 0, 40 * z, hue, "wall", True)
        tier(w, c, d, f, 33 * z, 40 * z, 26 * z, hue, "wall")
        bell(w, c, d, f, 27 * z, 66 * z, 0.62 * z, hue)
        if z > 0.8:
            inside(w, c, d, f, 0, 0.42 * z)
    elif kind == 1:
        hive(w, c, d, f, 42 * z, 0, 0.82 * z, hue)
    elif kind == 2:
        for h in range(3):
            tier(w, c, d, f, (52 - 13 * h) * z, 27 * h * z, 27 * z, hue, "wall")
        bell(w, c, d, f, 19 * z, 81 * z, 0.50 * z, C)
    else:
        w.part = "wall"
        hoop(w, c + d * 14 * z, d, f, 47 * z, 11, 27 * z, 8, (W.BLUE,))
        bell(w, c, d, f, 38 * z, 28 * z, 0.86 * z, hue)


def great(w):
    # so that he would be remembered
    d, f = UP, F
    s = np.cross(d, f)
    c = d * (R + 8)
    for h in range(4):
        half, tall = 172 - 34 * h, 46
        w.part = "terrace"
        for k in range(4):
            o = (f, s, -f, -s)[k]
            t = np.cross(d, o)
            for i in range(6 - h):
                n = 6 - h
                x = (i - (n - 1) / 2) * half * 2 / n
                if abs(x) < 22:
                    continue
                w.plate(c + d * (tall * h + tall / 2) + o * half + t * x, o, d, (half * 2 / n * 0.95, 11, tall * 0.93), B if (i + h) % 3 else C)
            for i in range(5 - h):
                n = 5 - h
                w.plate(c + d * tall * (h + 1) + o * (half - 17) + t * (i - (n - 1) / 2) * (half * 2 - 34) / n, d, t, (31, 7, (half * 2 - 34) / n * 0.95), W.BLUE)
            w.part = "stair"
            for i in range(3):
                w.plate(c + d * (tall * h + 8 + 15 * i) + o * (half + 14 - 10 * i), d, t, (15, 8, 38), W.BLUE)
            w.part = "terrace"
        for a in range(4):
            q = f * (1 if a % 2 else -1) + s * (1 if a // 2 else -1)
            bell(w, c + q * (half - 15), d, f, 11, tall * (h + 1), 0.34, C, "small")
    y = 184
    for k in range(4):
        o = (f, s, -f, -s)[k]
        t = np.cross(d, o)
        w.part = "terrace"
        for g in (-1, 1):
            w.plate(c + d * (y + 50) + o * 58 + t * 41 * g, o, d, (31, 12, 97), B)
        w.plate(c + d * (y + 108) + o * 56, W.unit(o + d * 0.3), t, (20, 11, 104), C)
    inside(w, c, d, f, y + 4, 0.95)
    bell(w, c, d, f, 54, y + 120, 1.24, C)
    for i in range(5):
        person(w, c + d * (10 + 46 * (i % 4)) - f * (190 - 34 * (i % 4)) + s * (62 - 28 * i), d, f, A, W.BLUE, (2.2, 0.4) if i % 2 else (0.4, 0.4), 0.55)


def plain(w):
    made = [(UP, 0.50)]
    k = 0
    for i in range(2600):
        z = 1 - 2 * (i + 0.5) / 2600
        d = spot(2.399963 * i, math.acos(z))
        size = (1.0, 0.66, 1.35, 0.8, 0.58, 1.1)[k % 6]
        if any(math.acos(max(-1.0, min(1.0, float(d @ e)))) < g + 0.128 * size for e, g in made):
            continue
        made.append((d, 0.128 * size))
        k += 1
        if k % 9 == 0:
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (rise(d) + 2)
            if k % 2:                                             # taking goats through
                person(w, c, d, f, C, B, (0.5, 2.4), 0.8)
                for g in range(4):
                    p = c + s * (24 + 15 * (g % 2)) * (1 if g < 2 else -1) - f * 20 * (g % 2)
                    w.part = "goat"
                    w.plate(p + d * 19, d, f, (10, 11, 23), W.BLUE)
                    w.plate(p + d * 29 + f * 13, W.unit(d + f * 0.3), f, (8, 8, 13), W.BLUE)
                    w.plate(p + d * 6, f, d, (8, 15, 11), B)
            else:
                w.part = "palm"
                stick(w, c, c + d * 104 + s * 12, 9, 9, B)
                for g in range(7):
                    o = f * math.cos(math.tau * g / 7) + s * math.sin(math.tau * g / 7)
                    v = W.unit(o - d * 0.25)
                    w.plate(c + d * 108 + s * 12 + v * 27, W.unit(np.cross(v, np.cross(d, v))), v, (13, 5, 46), A)
            continue
        temple(w, d, turned(d, UP), k, size)


def mist(w):
    # and only the tops stick out
    w.part = "mist"
    n = 410
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        d = spot(2.399963 * i + 0.4, math.acos(z))
        if d @ UP > 0.90:
            continue
        a = 1.7 * math.sin(3 * d @ F + 2 * d @ S)
        f = turned(d, F * math.cos(a) + S * math.sin(a))
        if math.sin(5 * d @ F + 3 * d @ UP) + math.sin(4 * d @ S - 2 * d @ F) < -0.35:
            continue
        w.plate(d * (rise(d) + 38 + 7 * math.sin(3 * i)), W.unit(d + f * 0.08), f, (17, 6, 66), A)


def earth(w):
    def paint(d, i, h):
        return ("earth", C if (i + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    great(w)
    plain(w)
    mist(w)
    earth(w)
    core(w)
    land.first(w, "hat", "head", "arm", "man", "gold", "point", "goat", "small", "stair", "bell", "hive", "terrace", "wall", "palm", "mist", "earth", "core")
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
    "whole": look(-F * 640 + S * 520 + UP * 860, UP * 560, 104, UP),
    "steps": look(UP * (R + 210) - F * 380 + S * 40, UP * (R + 220), 104, UP),
    "inside": look(UP * (R + 268) - F * 196 + S * 12, UP * (R + 236), 104, UP),
    "low": look(spot(2.62, 1.12) * 660, spot(2.4, 0.4) * 560, 104, UP),
    "tops": look(spot(0.7, 1.5) * 700, spot(0.7, 0.9) * 570, 104, UP),
    "far": look(F * 820 - S * 560 + UP * 560, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Fiveroofs", "membrane": "Insidepyramid", "cytoplasm": ("Glowflies", "layers"), "sky": "Balloons"}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lion", "Mass", 2), ("Hornet", "Space", 4), ("Elephant", "Charge", 2), ("Cicada", "Time", 4), ("Butterfly", "Time", 4))]
HIVES = []
