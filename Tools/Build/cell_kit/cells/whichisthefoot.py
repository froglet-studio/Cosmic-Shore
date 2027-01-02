"""The biggest coloured window in the country being taken out of its hole one piece at a time, and carried down ladders in baskets.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whichisthefoot"
SEED = 4508
NAME = "Do Not Mix Up the Feet"
DESCRIPTION = "There are nine thousand bits of glass in it, and it has not been touched since it was made. Now somebody has a feeling that things are going to get loud. So there are ladders up the inside, right to the top, and at the top there is a man with a little knife bending back the lead. Every piece goes into a basket, and down, and along the church from hand to hand, and into a box of sawdust with a number on it. Half of the window is sky already, and there is a pigeon sitting in it. There are eleven saints. All of the feet look the same, and somebody has just dropped the list."
ORIGIN = {
    "maker": "somebody with a feeling",
    "today": "ladders, sawdust and a very small knife",
    "needs": "the list, which has just been dropped",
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 470, 1.0)


WX = -210.0
SPAN = 104.0


def gone(z, y):
    """half of the window is sky already"""
    return z > 34 + 26 * math.sin(y * 0.031) - 0.42 * (y - 240)


def saint(w, z0, y0, k, robe, cloak):
    """one tall window, with somebody in it"""
    X = WX
    cols = {"r": robe, "c": cloak, "w": W.BLUE, "h": C if robe != C else A, "f": W.BLUE}
    art = ("..hh..", ".hffh.", ".hffh.", "..rr..", ".crrc.", "crrrrc", "crrrrc", "ccrrcc", "c.rr.c", "c.rr.c", "c.rrrc", "..rrr.", "..rrr.", ".rrrr.", ".w..w.")
    H = 330.0
    for j, row in enumerate(art):
        y = y0 + H * (1 - (j + 0.5) / len(art))
        for i, ch in enumerate(row):
            z = z0 + SPAN * 0.86 * ((i + 0.5) / 6 - 0.5)
            top_ = y0 + H - 74 * (2 * abs(z - z0) / SPAN) ** 2
            if y > top_ or gone(z, y):
                continue
            t = cols.get(ch, B if (robe != B and cloak != B) else A)
            w.plate(G(X, y, z), F, UP, (SPAN * 0.86 / 6 * 0.90, 7, H / len(art) * 0.88), t if ch != "." else (W.BLUE if (i + j) % 3 == 0 else t))


def glasswork(w):
    w.part = "glass"
    saint(w, -SPAN, 34, 0, C, B)
    saint(w, 0, 34, 1, A, C)
    saint(w, SPAN, 34, 2, B, A)
    o = G(WX, 452, 0)                                             # and the round one above
    for lay, (r, n, cs) in enumerate(((22, 6, (C,)), (52, 12, (B, C)), (86, 18, (A, B, A)))):
        for m in range(n):
            a = math.tau * (m + 0.5) / n
            v = S * math.cos(a) + UP * math.sin(a)
            if gone(r * math.cos(a), 452 + r * math.sin(a) - 100):
                continue
            w.plate(o + v * r, F, np.cross(F, v), (28, 7, math.tau * r / n * 0.84), cs[m % len(cs)])
    w.part = "stone"
    for z in (-1.5, -0.5, 0.5, 1.5):
        for m in range(8):
            w.plate(G(WX, 26 + 42 * m, SPAN * z), S, UP, (24, 11 if abs(z) < 1 else 24, 40), W.BLUE)
    hoop(w, o, F, UP, 112, 26, 26, 14, (W.BLUE,))
    hoop(w, o, F, UP, 36, 12, 16, 6, (W.BLUE,))
    for g in (-1, 1):                                             # the wall it is in
        for h in range(13):
            for i in range(4):
                z = 182 + 42 * i
                y = 22 + 41 * h
                if h > 9 and i > 3 - (h - 9):
                    continue
                w.plate(G(WX, y, z * g), F, UP, (40, 26, 39), W.BLUE if (h + i) % 5 == 0 else B)
        for m in range(4):
            a = 0.35 + 0.33 * m
            w.plate(G(WX, 372 + 190 * math.sin(a), 172 * math.cos(a) * g), W.unit(UP * math.sin(a) + S * g * math.cos(a)), W.unit(UP * math.cos(a) - S * g * math.sin(a)), (28, 26, 62), B)


def ladders(w):
    n = 0
    for z, y, x0 in ((-70, 330, 96), (52, 430, 118), (120, 300, 88), (176, 210, 66)):
        a, b = G(WX + x0, 4, z), G(WX + 20, y, z)
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        w.part = "ladder"
        k = max(3, int(L / 58))
        for g in (-1, 1):
            for m in range(k):
                stick(w, a + (b - a) * m / k + S * 15 * g, a + (b - a) * (m + 1) / k + S * 15 * g, 5, 5, C)
        for m in range(int(L / 26)):
            w.plate(a + v * (14 + 26 * m), F, S, (5, 5, 24), C)
        for t in (0.30, 0.62, 0.90):
            n += 1
            p = a + (b - a) * t + F * 15
            person(w, p, UP, -F, (A, W.BLUE, A)[n % 3], (C, B, W.BLUE)[n % 3], (2.4, 1.0), 0.70)
            w.part = "basket"
            hoop(w, p + UP * 26 + S * 26, UP, F, 9, 6, 15, 5, (C,), tilt=-0.12)
            w.plate(p + UP * 36 + S * 26, UP, F, (10, 8, 10), (A, B, C)[n % 3])


def nave(w):
    w.part = "pillar"
    for x in (-60, 70, 200, 330):
        for g in (-1, 1):
            for m in range(6):
                hoop(w, G(x, 22 + 44 * m, 204 * g), UP, F, 17, 6, 42, 12, (B, B, W.BLUE) if m % 3 == 2 else (B,), off=0.5 * (m % 2))
            for m in range(6):                                    # and up into the roof
                a = 0.18 + 0.24 * m
                w.plate(G(x, 272 + 214 * math.sin(a), 204 * math.cos(a) * g), W.unit(UP * math.sin(a) + S * g * math.cos(a)), W.unit(UP * math.cos(a) - S * g * math.sin(a)), (16, 16, 50), B if m % 3 else C)
    w.part = "crate"                                              # and into a box of sawdust with a number on it
    n = 0
    for m in range(7):
        for g in (-1, 1):
            n += 1
            c = G(40 + 52 * m, 4, 128 * g)
            w.plate(c + UP * 7, UP, F, (62, 6, 40), W.BLUE)
            for e in (-1, 1):
                w.plate(c + UP * 22 + S * 30 * e, S, F, (30, 5, 42), C)
                w.plate(c + UP * 22 + F * 19 * e, F, S, (30, 5, 54), C)
            for i in range(3):
                w.plate(c + UP * (18 + 3 * (i % 2)) + S * 16 * (i - 1), W.unit(UP + S * 0.3), F, (12, 5, 24), (A, B, C)[(n + i) % 3])
    for m in range(13):                                           # along the church from hand to hand
        x = -130 + 44 * m
        z = 52 * math.sin(0.55 * m)
        person(w, G(x, 3, z), UP, W.unit(F * (0.6 if m % 2 else -0.2) + S), (A, B, W.BLUE)[m % 3], (C, W.BLUE, A)[m % 3], (1.4, 1.4), 0.88)
        w.part = "basket"
        if m % 2 == 0:
            c = G(x, 60, z) + W.unit(F * -0.2 + S) * 38
            hoop(w, c, UP, F, 11, 6, 17, 5, (C,), tilt=-0.12)
            w.plate(c + UP * 9, UP, F, (13, 9, 13), (A, B, C)[m % 3])
    w.part = "pigeon"                                             # and there is a pigeon sitting in it
    c = G(WX, 402, 120)
    w.plate(c, UP, W.unit(F + UP * 0.3), (18, 18, 40), A)
    w.plate(c + F * 22 + UP * 20, UP, F, (13, 13, 14), A)
    w.plate(c + F * 32 + UP * 20, UP, F, (5, 5, 9), C)
    w.plate(c - F * 28 - UP * 8, UP, F, (15, 5, 24), A)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (A, B, A)[k % 3], 1.25, 1 + k % 3, C)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("flags", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("land", (A if d @ F > 0 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B, C)[int(q * 2) % 3], 0) if math.sin(5 * lat) > 0.3 else (W.BLUE, 0))


def build(w):
    glasswork(w)
    ladders(w)
    nave(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    glasswork(w)
    ladders(w)
    nave(w)
    town(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "pigeon", "basket", "hat", "arm", "man", "ladder", "glass", "crate", "stone", "pillar", "window", "house", "wall", "roof", "flags", "land", "core", "core")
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
    "whole": look(F * 900 + S * 300 + UP * 1010, UP * 720, 104, UP),
    "window": look(G(190, 200, 30), G(-210, 290, 0), 104, UP),
    "up": look(G(-60, 40, 10), G(-190, 420, 20), 108, UP),
    "behind": look(G(-420, 260, 130), G(-100, 260, 20), 106, UP),
    "hands": look(G(330, 120, -60), G(0, 60, 10), 106, UP),
    "far": look(-F * 820 - S * 440 + UP * 960, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Somebodythere", "cytoplasm": ("Buzzerbeater", "even"), "sky": "Shafts"}
FLORA = [
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Space", 4), ("Owlfly", "Mass", 4), ("Sagittarius", "Charge", 4), ("Merops", "Time", 4), ("Drongo", "Space", 4))]
HIVES = []
