"""A village where eight thousand people paint copies of the same few famous pictures, and hang them up on lines to dry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theninethofhertoday"
SEED = 4383
NAME = "That Is the Ninth of Her Today"
DESCRIPTION = "Everybody here can do the lady with the smile. It takes two hours, or an hour and a half if somebody else does the hands. They are pegged out down every street to dry, and all of them are looking at you. One man went to see the real one, on a plane. He said that it was smaller, and that she needed a bit more brown."
ORIGIN = {
    "maker": "somebody in Italy, once",
    "today": "eight thousand brushes and one lady",
    "needs": "an hour and a half, if you do the hands",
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


HER = ("AAAAAAAAAAAA", "AAAABBBBAAAA", "AAABBCCBBAAA", "AABBCCCCBBAA", "AABNCCCCNBAA", "AABCNCCNCBAA", "ABBCCCCCCBBA", "ABBCCCCCCBBA",
       "ABBCNCCNCBBA", "ABBBCNNCBBBA", "AABBCCCCBBAA", "ABBNCCCCNBBA", "BBNNNCCNNNBB", "BNNNNNNNNNNB", "BNNNNNNNNNNB", "BNNCCCCCNNNB", "BNCCCCCCCNNB", "BNNNCCCNNNNB")


def rise(d):
    return R + 8


def picture(w, c, u, f, K, how):
    """her. c is the bottom of the frame, in the middle; 12 across and 18 up"""
    s = np.cross(u, f)
    rows = list(HER)
    if how == 1:                                                  # he was in a good mood
        rows[7], rows[8], rows[9] = "ABBNCCCCNBBA", "ABBCNNNNCBBA", "ABBBCCCCBBBA"
    if how == 2:                                                  # somebody has added this
        rows[7], rows[8] = "ABBNNCCNNBBA", "ABBCCNNCCBBA"
    for h, row in enumerate(rows):
        i = 0
        while i < 12:                                             # one brush stroke at a time
            j = i
            while j + 1 < 12 and row[j + 1] == row[i] and j - i < 3:
                j += 1
            t = {"A": A, "B": B, "C": C, "N": W.BLUE}[row[i]]
            w.part = {"A": "sky", "B": "hair", "C": "skin", "N": "dress"}[row[i]]
            w.plate(c + (s * ((i + j) / 2 - 5.5) * 15 + u * (17.5 - h) * 15) * K + f * (3 if row[i] in "CN" else 0) * K, f, s, (14 * K, 8 * K, 15 * (j - i + 1) * 0.95 * K), t)
            i = j + 1
    w.part = "frame"
    for g in (-1, 1):
        w.plate(c + (s * 99 * g + u * 135) * K, f, u, (15 * K, 15 * K, 296 * K), C)
        w.plate(c + (u * (135 + 143 * g)) * K, f, s, (15 * K, 15 * K, 180 * K), C)


SPOTS = ((0.0, 0), (math.tau / 3, 1), (2 * math.tau / 3, 2))


def big(w):
    for q, how in SPOTS:
        d = UP * math.cos(q) + F * math.sin(q)
        f = S
        s = np.cross(d, f)
        c = d * (R + 40)
        picture(w, c, d, W.unit(f + d * 0.12), 1.0, how)
        w.part = "easel"
        for g in (-1, 1):
            stick(w, d * (R + 4) + s * 84 * g + f * 32, d * (R + 330) - f * 14 + s * 20 * g - f * 14, 14, 14, B)
        stick(w, d * (R + 4) - f * 130, d * (R + 320) - f * 32, 14, 14, B)
        w.plate(c - d * 16 + f * 14, d, s, (34, 10, 216), W.BLUE)
        b = Bigger(w, d * (R + 12) + f * 190 + s * 86, 1.7)       # and he can do this with his eyes shut
        p = d * (R + 12) + f * 190 + s * 86
        person(b, p, d, W.unit(-f - s * 0.35), (B, C, A)[how], C if how != 1 else B, (2.1, 1.3), 1.0)
        w.part = "brush"
        b.plate(p - f * 38 + d * 82 - s * 22, s, W.unit(-f + d * 0.4), (5, 5, 52), W.BLUE)
        b.plate(p - f * 66 + d * 93 - s * 22, s, W.unit(-f + d * 0.4), (10, 10, 14), C)
        w.part = "palette"
        b.plate(p - f * 26 + d * 46 + s * 32, W.unit(d - f * 0.4), f, (32, 4, 44), W.BLUE)
        for m, t in enumerate((A, B, C)):
            b.plate(p - f * (16 + 11 * m) + d * 52 + s * 32, W.unit(d - f * 0.4), f, (9, 5, 9), t)


def small(w, c, u, f, K):
    """if you stand back it is her"""
    s = np.cross(u, f)
    w.part = "sky"
    for g in (-1, 1):
        w.plate(c + (s * 24 * g + u * 16) * K, f, u, (15 * K, 5 * K, 50 * K), A)
        w.part = "hair"
        w.plate(c + (s * 12 * g + u * 13) * K, f, u, (8 * K, 6 * K, 32 * K), B)
        w.part = "sky"
    w.part = "skin"
    w.plate(c + u * 15 * K, f, u, (15 * K, 6 * K, 24 * K), C)
    w.part = "hair"
    w.plate(c + u * 33 * K, f, s, (9 * K, 6 * K, 30 * K), B)
    w.part = "dress"
    w.plate(c - u * 22 * K, f, s, (22 * K, 6 * K, 62 * K), W.BLUE)
    w.part = "skin"
    w.plate(c - u * 23 * K + f * 4 * K, f, s, (8 * K, 5 * K, 25 * K), C)


def washing(w):
    # rows and rows of her, pegged up by the corners
    for j, lat in enumerate((-0.98, -0.62, 0.70, 1.06)):
        n = round(38 * math.cos(lat))
        e = [W.unit((UP * math.cos(q) + F * math.sin(q)) * math.cos(lat) + S * math.sin(lat)) for q in (math.tau * (k + 0.5 * (j % 2)) / n for k in range(n))]
        for k, d in enumerate(e):
            nxt = e[(k + 1) % n]
            w.part = "post"
            stick(w, d * (R + 6), d * (R + 142), 7, 7, C)
            m = W.unit(d + nxt)
            t = W.unit(nxt - d)
            f = W.unit(np.cross(t, m)) * (1 if np.cross(t, m) @ S > 0 else -1)
            w.part = "line"
            w.plate(m * (R + 131), m, t, (4, 4, np.linalg.norm(nxt - d) * R * 1.22), W.BLUE)
            small(w, m * (R + 86) + f * 3 * (-1) ** k, m, W.unit(f + m * 0.12 * math.sin(2 * k)), 1.02)


def shops(w):
    def clear(d, x, z):
        lat = math.asin(max(-1, min(1, d @ S)))
        if min(abs(lat - v) for v in (-0.98, -0.62, 0.70, 1.06)) * R < 40:
            return True
        return any(d @ (UP * math.cos(q) + F * math.sin(q)) > math.cos(0.40) for q, _ in SPOTS) or 0.05 < lat < 0.55 and any(abs(math.atan2(math.sin(math.atan2(d @ F, d @ UP) - q), math.cos(math.atan2(d @ F, d @ UP) - q))) < 0.45 for q, _ in SPOTS)

    def put(k, d, x, z):
        f = turned(d, S if k % 2 else -S)
        s = np.cross(d, f)
        c = d * (rise(d) + 5)
        if k % 3 == 1:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.9, 2, A)
            return
        w.part = "easel"
        for g in (-1, 1):
            stick(w, c + s * 26 * g + f * 9, c + d * 126 + s * 7 * g - f * 7, 6, 6, B)
        small(w, c + d * 72 + f * 7, d, W.unit(f + d * 0.15), 0.95)
        person(w, c + f * 66 + s * 26, d, W.unit(-f - s * 0.3), (A, B, C)[k % 3], W.BLUE, (1.9, 0.9), 0.86)
    spread(w, 92, clear, put)


def floor_(w):
    def paint(d, i, h):
        lat = math.asin(max(-1, min(1, d @ S)))
        if abs(lat) < 0.42:
            return ("land", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("land", (B if lat > 0 else C) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    big(w)
    washing(w)
    shops(w)
    floor_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    big(w)
    washing(w)
    shops(w)
    floor_(w)
    core(w)
    air.fill(w, "page", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "head", "arm", "man", "brush", "palette", "skin", "dress", "hair", "sky", "frame", "easel", "line", "post", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 420 + S * 1000 + UP * 700, UP * 420, 104, UP),
    "her": look(UP * (R + 190) + S * 380 + F * 40, UP * (R + 180), 104, UP),
    "him": look(UP * (R + 260) + S * 420 - F * 240, UP * (R + 170) + S * 60, 104, UP),
    "street": look(W.unit(UP * math.cos(0.5) - F * math.sin(0.5) + S * 0.62) * (R + 150), W.unit(UP * math.cos(0.1) + F * math.sin(0.1) + S * 0.72) * (R + 70), 104, UP),
    "other": look((UP * math.cos(math.tau / 3) + F * math.sin(math.tau / 3)) * (R + 200) + S * 360, (UP * math.cos(math.tau / 3) + F * math.sin(math.tau / 3)) * (R + 170), 104, UP * math.cos(math.tau / 3) + F * math.sin(math.tau / 3)),
    "far": look(-F * 860 - S * 760 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Nohurry", "layers"), "sky": "Holdstill"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silverfish", "Mass", 5), ("Earwig", "Charge", 4), ("Tapirus", "Space", 2), ("Greyhound", "Time", 4), ("Mouse", "Mass", 4))]
HIVES = []
