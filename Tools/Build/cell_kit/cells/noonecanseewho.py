"""Huge creatures and faces made of nothing but dahlias, being pushed down a village street by people hidden inside.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "noonecanseewho"
SEED = 4304
NAME = "There Are Two Hundred People Inside That One"
DESCRIPTION = "It is as high as three houses, it is a sort of giant with its hand out, and every bit of it down to the eyelids is made of dahlias, half a million of them, each one pinned on by hand in the last three days. The whole village grows them all summer in order to do this. There is no engine. If you look underneath there are two hundred pairs of feet, and they can not see where they are going, so somebody walks in front with a whistle. Fly down the street between the giants, up over the hand of the first one, and low past all of the feet"
ORIGIN = {
    "maker": "a whole village, since April",
    "today": "half a million dahlias and a great many pins",
    "needs": "somebody in front with a whistle",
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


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
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * (R + 40)
    return R + 4 + 12 * smooth(150, 164, z) + 14 * smooth(330, 520, z) * (1 + math.sin(6 * d @ F + 4 * d @ UP))


def bloom(w, c, u, f, r, hue, spot_=None, stretch=(1, 1, 1), n=9, rows=5):
    # every one of them pinned on by hand
    s = np.cross(u, f)
    w.part = "bloom"
    for h in range(rows):
        g = math.pi * (h + 0.5) / rows
        y, x = math.cos(g), math.sin(g)
        m = max(4, round(n * x))
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            o = f * math.cos(a) * stretch[1] + s * math.sin(a) * stretch[2]
            e = W.unit(u * y / stretch[0] + (f * math.cos(a) / stretch[1] + s * math.sin(a) / stretch[2]) * x)
            t = W.unit(np.cross(u, e))
            wide = math.tau * r * x / m * 0.5 * (stretch[1] + stretch[2])
            w.plate(c + (u * y * stretch[0] + o * x) * r, e, t, (math.pi * r / rows * stretch[0] * 0.90, 11, wide * 0.90), hue if (spot_ is None or (i + h) % 3) else spot_)


def face(w, c, u, f, r, hue):
    s = np.cross(u, f)
    w.part = "eye"
    for g in (-1, 1):
        w.plate(c + (f * 0.98 + s * g * 0.36 + u * 0.24) * r, W.unit(f + s * g * 0.35 + u * 0.2), s, (0.30 * r, 12, 0.32 * r), W.BLUE)
        w.plate(c + (f * 1.09 + s * g * 0.38 + u * 0.24) * r, W.unit(f + s * g * 0.35 + u * 0.2), s, (0.17 * r, 10, 0.16 * r), hue)
        w.plate(c + (f * 1.00 + s * g * 0.38 + u * 0.50) * r, W.unit(f + u * 0.5), W.unit(s - u * g * 0.2), (0.10 * r, 15, 0.38 * r), hue)
        w.plate(c + (f * 1.02 + s * g * 0.20 - u * 0.46) * r, W.unit(f - u * 0.4), W.unit(s + u * g * 0.5), (0.13 * r, 13, 0.36 * r), hue)
    w.plate(c + (f * 1.14 - u * 0.08) * r, W.unit(f + u * 0.3), u, (0.20 * r, 0.26 * r, 0.34 * r), hue)


def carried(w, t0, long, wide):
    # two hundred pairs of feet, and none of them can see
    for i in range(int(long / 34)):
        x = -long / 2 + 34 * (i + 0.5)
        for g in (-1, 1):
            d, f, s = axes(x, g * wide / 2, t0)
            w.part = "skirt"
            w.plate(at(x, g * wide / 2, 62, t0), s, f, (46, 8, 32), W.BLUE if i % 2 else A)
        for g in range(3):
            z = (g - 1) * wide * 0.31
            for m in (-1, 1):
                w.part = "foot"
                y = 8 if (i + g + m) % 2 else 0
                d, f, s = axes(x + 9 * m, z, t0)
                w.plate(at(x + 9 * m, z + 6 * m, 24 + y, t0), f, d, (10, 9, 30), W.BLUE)
                w.plate(at(x + 9 * m + 6, z + 6 * m, 8 + y, t0), d, f, (10, 7, 19), C)
        w.part = "deck"
        d, f, s = axes(x, 0, t0)
        w.plate(at(x, 0, 88, t0), d, f, (wide, 7, 32), W.BLUE)
    d, f, s = axes(long / 2 + 90, 0, t0)
    person(w, at(long / 2 + 90, 0, 6, t0), d, -f, C, A, (2.5, 2.5), 0.95)


def giant(w):
    d, f, s = axes(0, 0, 0.0)
    carried(w, 0.0, 300, 170)
    c = d * R
    bloom(w, c + d * 165, d, f, 78, B, None, (0.95, 0.9, 1.1), 12, 5)
    bloom(w, c + d * 262, d, f, 60, B, C, (0.7, 0.9, 1.25), 11, 4)
    h = c + d * 356 + f * 8
    bloom(w, h, d, f, 62, C, None, (1.05, 1, 1), 12, 6)
    face(w, h, d, f, 62, B)
    w.part = "hair"
    for i in range(15):
        a = math.tau * i / 15
        o = f * math.cos(a) * 0.9 + s * math.sin(a)
        v = W.unit(o * 0.8 + d * 0.9)
        w.plate(h + d * 48 + o * 38 + v * 22, W.unit(np.cross(v, d)), v, (17, 10, 48), A)
    for g in (-1, 1):
        a = c + d * 268 + s * g * 74
        b = a + s * g * 46 + f * (62 if g > 0 else 28) - d * (24 if g > 0 else 76)
        e = b + f * (92 if g > 0 else 36) + d * (26 if g > 0 else -40) - s * g * 14
        for p, q, r in ((a, b, 26), (b, e, 21)):
            v = W.unit(q - p)
            for j in range(3):
                hoop(w, p + (q - p) * (j + 0.5) / 3, v, W.unit(np.cross(v, d)), r, 7, float(np.linalg.norm(q - p)) / 3 * 0.92, 10, (B,) if j != 1 else (C,))
        v = W.unit(e - b)
        t = W.unit(np.cross(d, v))
        w.part = "hand"
        w.plate(e + v * 26, d, v, (50, 15, 46), C)
        for j in range(4):
            k = W.unit(v + t * 0.24 * (j - 1.5) + d * 0.2)
            w.plate(e + v * 54 + t * 14 * (j - 1.5) + k * 24, d, k, (11, 12, 44), C)
        w.plate(e + v * 22 + t * g * 38, d, W.unit(t * g + v), (12, 12, 40), C)


def others(w):
    d, f, s = axes(0, 0, 1.25)                                    # a fish
    carried(w, 1.25, 240, 120)
    c = d * (R + 178)
    bloom(w, c, d, f, 78, A, C, (0.95, 1.5, 0.75), 13, 6)
    face(w, c + f * 38, d, f, 74, C)
    w.part = "fin"
    for j in range(5):
        v = W.unit(-f + d * (0.55 * (j - 2)))
        w.plate(c - f * 112 + v * 52, s, v, (26, 12, 86), C if j % 2 else A)
        w.plate(c + d * 78 + f * (24 * j - 58), s, W.unit(d - f * 0.4), (21, 11, 58 - 5 * abs(j - 2)), C)
    d, f, s = axes(0, 0, -1.25)                                   # only a head
    carried(w, -1.25, 220, 170)
    c = d * (R + 208)
    bloom(w, c, d, f, 108, C, None, (1.0, 0.85, 0.95), 14, 7)
    face(w, c - f * 12, d, f, 106, A)
    w.part = "crown"
    for i in range(11):
        a = math.tau * i / 11
        o = f * math.cos(a) * 0.85 + s * math.sin(a)
        w.plate(c + d * 104 + o * 66, W.unit(o + d * 0.1), d, (32, 11, 64 if i % 2 else 40), A if i % 2 else B)
    t0 = 2.5                                                      # and something with a lot of middle
    carried(w, t0, 470, 100)
    for i in range(6):
        d, f, s = axes(82 * (i - 2.5), 26 * math.sin(1.5 * i), t0)
        c = at(82 * (i - 2.5), 26 * math.sin(1.5 * i), 148 + 26 * math.sin(1.9 * i) + (26 if i == 5 else 0), t0)
        bloom(w, c, d, f, 47 if i < 5 else 58, (B, A, C)[i % 3], None, (1, 0.9, 1), 9, 5)
        if i == 5:
            face(w, c, d, f, 58, B)
            for g in (-1, 1):
                w.part = "fin"
                stick(w, c + d * 56 + s * g * 14, c + d * 118 + s * g * 34, 9, 9, B)
                w.plate(c + d * 124 + s * g * 36, f, d, (22, 20, 22), C)


def street(w):
    n = 0
    for i in range(104):
        t = math.tau * i / 104
        for g in (-1, 1):
            for row in range(2):
                if (i + row) % 2 or (i * 5 + row + g) % 11 == 0:
                    continue
                n += 1
                d, f, s = axes(0, g * (176 + 34 * row), t)
                person(w, d * (rise(d) + 3), d, -s * g, (W.BLUE, A, W.BLUE, B)[n % 4], (W.BLUE, C, B)[n % 3], (2.6, 2.6) if n % 3 == 0 else (2.5, 0.5), 0.86 if n % 5 else 0.55)
    for i in range(42):
        t = math.tau * (i + 0.5) / 42
        for g in (-1, 1):
            d, f, s = axes(0, g * 280, t)
            home(w, d, -s * g, (W.BLUE, B, W.BLUE)[(i + g) % 3], A if i % 3 else C, 0.88, 1 + (i + g) % 2, C)


def fields(w):
    k = 0
    for i in range(460):                                          # these are for next year
        z = 1 - 2 * (i + 0.5) / 460
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if abs(d @ S) < 0.74:
            continue
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 3)
        w.part = "stalk"
        stick(w, c, c + d * 26, 6, 6, A)
        w.part = "flower"
        hoop(w, c + d * 35, d, f, 11, 6, 17, 7, ((C, B, A)[int((math.atan2(d @ F, d @ UP) + math.pi) * 3) % 3],), -0.7)


def country(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * (R + 40)
        if z < 158:
            return ("street", C if z < 52 else W.BLUE, False, 0)
        if z < 330:
            return ("pave", (C, W.BLUE, B)[(i + h) % 3], False, 0)
        return ("field", A if (i + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giant(w)
    others(w)
    street(w)
    fields(w)
    country(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="trumpet")
    land.first(w, "eye", "face", "hat", "head", "arm", "man", "hand", "hair", "crown", "fin", "foot", "bloom", "skirt", "deck", "window", "house", "roof", "flower", "stalk", "street", "pave", "field", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 1010, UP * 580, 104, UP),
    "giant": look(at(360, 90, 210), at(0, 0, 290), 104, UP),
    "hand": look(at(40, 260, 330), at(90, 40, 260), 104, UP),
    "fish": look(at(300, 130, 240, 1.25), at(0, 0, 180, 1.25), 104, at(0, 0, 0, 1.25)),
    "feet": look(at(-260, -30, 60), at(120, 0, 50), 104, UP),
    "far": look(-F * 860 - S * 460 + UP * 620, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Pumpkins", "membrane": "Festmasks", "cytoplasm": ("Valentine", "layers"), "sky": "Wasburied"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Time", 2), ("DesertLocust", "Charge", 4), ("Lycosa", "Mass", 4), ("Deathstalker", "Space", 4), ("Basilisk", "Time", 4))]
HIVES = []
