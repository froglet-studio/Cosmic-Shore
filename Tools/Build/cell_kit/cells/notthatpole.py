"""A white river going down a hill between striped poles hung on wires, and somebody in a very small boat trying not to touch any of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notthatpole"
SEED = 4250
NAME = "You Have to Do the Red Ones Backwards"
DESCRIPTION = "A white river going down a hill between striped poles hung on wires, and somebody in a very small boat trying not to touch any of them. The green ones you go down. The red ones you have to turn round and go up again, which the river does not agree with. If you touch one with your hat it is two seconds. He has been under twice, and both times he came up still paddling. His mother is running along the bank with a towel."
ORIGIN = {
    "maker": "a river, which was only trying to get to the sea",
    "today": "striped poles, and a very long wire",
    "needs": "somebody's mother, with a towel",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.92, 0.25, 0.32])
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


TURNS = 3.4


def way(k):
    a = 0.10 + 2.86 * k
    b = math.tau * TURNS * k + 0.35 * math.sin(math.tau * 6 * k)
    return spot(b, a)


def tall(k):
    return R + 92 - 90 * k


LINE = [(k / 900.0, way(k / 900.0)) for k in range(901)]
PTS = np.array([p for _, p in LINE])


def nearest(d):
    j = int(np.argmax(PTS @ d))
    return j / 900.0, math.acos(max(-1.0, min(1.0, float(PTS[j] @ d)))) * R


def rise(d):
    k, off = nearest(d)
    bank = min(1.0, max(0.0, (off - 52) / 34))
    return tall(k) - 8 + bank * (30 + 16 * math.sin(7 * d @ F + 5 * d @ S))


def frame(k):
    d = way(k)
    f = W.unit(way(min(1.0, k + 0.002)) - way(max(0.0, k - 0.002)))
    f = turned(d, f)
    return d, f, np.cross(d, f)


def steps(gap, a=0.0, b=1.0):
    out, k, last = [], a, way(a)
    while k < b:
        k += 0.0006
        p = way(min(1.0, k))
        if np.linalg.norm(p - last) * R >= gap:
            out.append(min(1.0, k))
            last = p
    return out


def boat(w, k, off, back, hue, trim, roll, size):
    d, f, s = frame(k)
    f = W.unit(f * (-1 if back else 1) + s * 0.35 * roll)
    s = np.cross(d, f)
    u = W.unit(d + s * 0.35 * roll)
    s = np.cross(u, f)
    c = d * (tall(k) + 14) + np.cross(d, frame(k)[1]) * off

    def at(x, z, y):
        return c + (f * x + s * z + u * y) * size
    w.part = "kayak"
    for x in range(6):
        r = (13, 25, 33, 33, 25, 13)[x]
        w.plate(at((x - 2.5) * 34, 0, 1.6 * (x - 2.5) ** 2), W.unit(u - f * 0.09 * (x - 2.5)), W.unit(f + u * 0.09 * (x - 2.5)), (r * size, 15 * size, 33 * size), hue if x not in (1, 4) else trim)
    w.part = "paddler"
    w.plate(at(-3, 0, 32), f, u, (31 * size, 21 * size, 42 * size), W.BLUE)
    w.plate(at(0, 0, 63), f, u, (19 * size, 19 * size, 19 * size), W.BLUE)
    w.plate(at(0, 0, 75), u, f, (25 * size, 9 * size, 27 * size), hue)
    w.part = "paddle"
    v = W.unit(s + u * 0.55 * (1 if roll >= 0 else -1))
    stick(w, at(26, 0, 42) - v * 66 * size, at(26, 0, 42) + v * 66 * size, 7, 7, trim)
    for m in (-1, 1):
        w.plate(at(26, 0, 42) + v * m * 84 * size, f, v, (22 * size, 6, 32 * size), hue)


def gates(w):
    # you have to do the red ones backwards
    for i, k in enumerate(steps(205.0, 0.0, 0.985)):
        d, f, s = frame(k)
        red = i % 4 == 2
        hue = C if red else A
        z = (-20, 16, 22, -14, 4)[i % 5]
        top = tall(k) + 132
        c = d * top
        w.part = "wire"
        for m in (-1, 1):
            p = W.unit(d * R + s * m * 104)
            stick(w, p * (rise(p) - 2), p * (top + 10), 9, 9, B)
        stick(w, W.unit(d * R + s * -104) * (top + 6), W.unit(d * R + s * 104) * (top + 6), 6, 6, B, 1.0)
        for m in (-1, 1):
            w.part = "pole"
            swing = 0.45 if i % 6 == 3 and m > 0 else 0.0
            v = W.unit(-d + s * swing)
            for h in range(5):
                w.plate(c + s * (z + m * 30) + v * (8 + 21 * h), f, v, (11, 11, 20), hue if h % 2 == 0 else W.BLUE)
            w.part = "number"
        w.plate(c + s * z + d * 24, f, d, (30, 7, 28), hue)
    for i, (k, off, back, roll) in enumerate(((0.075, -14, False, 1), (0.262, 12, True, -1), (0.43, -8, False, -1), (0.60, 14, False, 1), (0.775, 4, True, 1), (0.93, -10, False, 0))):
        boat(w, k, off, back, (C, B, A)[i % 3], (B, C, B)[i % 3], roll, 1.15)


def mothers(w):
    for i, k in enumerate(steps(84.0, 0.02, 0.98)):
        d, f, s = frame(k)
        m = 1 if i % 2 else -1
        p = W.unit(d * R + s * m * (92 + 9 * (i % 3)))
        kk, off = nearest(p)
        if off < 78:
            continue
        c = p * (rise(p) + 3)
        if i % 4 == 0:                                            # with a towel
            g = turned(p, f)
            person(w, c, p, g, (B, C, A)[i % 3], W.BLUE, (2.6, 1.6), 0.95)
            w.part = "towel"
            for j in range(3):
                w.plate(c + p * (112 - 5 * j) - g * (10 + 23 * j) + np.cross(p, g) * 34, W.unit(np.cross(p, g) + p * 0.3 * (-1) ** j), g, (30, 6, 22), W.BLUE)
        else:
            person(w, c, p, turned(p, -s * m), (A, W.BLUE, B)[i % 3], (C, B, C)[i % 3], (2.5, 2.5) if i % 3 == 0 else (0.5, 0.5), 0.84 if i % 5 else 0.55)


def woods(w):
    n = 0
    for i in range(150):
        z = 0.97 - 1.93 * (i + 0.5) / 150
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        k, off = nearest(d)
        if off < 120:
            continue
        n += 1
        f = turned(d, F if abs(z) > 0.9 else UP)
        c = d * (rise(d) + 1)
        w.part = "fir"
        w.plate(c + d * 24, f, d, (12, 12, 46), B)
        for h in range(3):
            hoop(w, c + d * (54 + 32 * h), d, f, 27 - 7 * h, 6, 36, 9, (B, W.BLUE) if n % 3 else (W.BLUE,), 0.75, 0.5 * h)
    for i, k in enumerate(steps(62.0)):                           # the river does not agree
        d, f, s = frame(k)
        for m in (-1, 1):
            if (i + m) % 3 == 0:
                w.part = "rock"
                p = W.unit(d * R + s * m * (52 + 5 * math.sin(3 * i)))
                w.plate(p * (tall(k) + 9), W.unit(p + s * m * 0.4 + f * 0.3), turned(p, f + s * math.sin(i)), (31, 29, 36), B)
        w.part = "foam"
        z = 24 * math.sin(2.1 * i)
        for m in (-1, 1):
            v = W.unit(-f + s * m * 0.8)
            w.plate(d * (tall(k) + 8) + s * (z + m * 11), W.unit(d - f * 0.5), v, (13, 8, 30), W.BLUE)


def water(w):
    def paint(d, i, h):
        k, off = nearest(d)
        if off < 60:
            return ("water", A if off < 48 else W.BLUE, False, 0)
        return ("bank", (B if k * 40 % 2 < 0.5 else C) if off < 92 else W.BLUE, (i + 2 * h) % 2 == 0 and off > 118, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    gates(w)
    mothers(w)
    woods(w)
    water(w)
    core(w)
    air.fill(w, "crown", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "man", "paddler", "paddle", "kayak", "pole", "number", "wire", "towel", "rock", "foam", "fir", "water", "bank", "core")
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
    "whole": look(F * 480 + S * 420 + UP * 960, UP * 480, 104, UP),
    "gate": look(way(0.225) * (tall(0.225) + 66), way(0.262) * (tall(0.262) + 40), 104, way(0.24)),
    "above": look(UP * 1080 + F * 40, UP * 480, 104, F),
    "race": look(way(0.385) * (tall(0.385) + 100), way(0.43) * (tall(0.43) + 30), 104, way(0.41)),
    "bank": look(way(0.74) * (tall(0.74) + 130), way(0.785) * (tall(0.785) + 20), 104, way(0.76)),
    "far": look(-F * 960 + S * 300 - UP * 240, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Splash", "membrane": "Cataract", "cytoplasm": ("Bailing", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Charge", 4), ("Sturgeon", "Mass", 4), ("Aix", "Time", 4), ("Gharial", "Space", 2), ("Clawfish", "Charge", 4))]
HIVES = []
