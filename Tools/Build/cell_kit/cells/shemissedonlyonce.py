"""A girl who delivers the post by jumping off a boat that does not stop.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shemissedonlyonce"
SEED = 4518
NAME = "She Has Only Missed Once"
DESCRIPTION = "A lake with a wooden jetty in front of every house, and a white mail boat that never stops. A girl jumps off the front of it with the letters, runs up the jetty to the box, runs back, and jumps on again before the end of the boat has gone by."
ORIGIN = {
    "maker": "a lake with no road round it",
    "today": "a boat that is in a hurry",
    "needs": "very good shoes",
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


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def rise(d):
    z = d @ S
    if z < 0.40:
        return R + 6 + 3 * math.sin(16 * math.atan2(d @ F, d @ UP) + 7 * z)
    return R + 12 + 60 * smooth(0.40, 0.95, z)


def boat(w):
    """she is painted white, and she does not stop"""
    n = 21
    st = 31 / R
    for i in range(n):
        x = i - (n - 1) / 2
        e = x / ((n - 1) / 2)
        wd = 54 * (1 - max(0.0, e) ** 2.4 * 0.9 - 0.25 * max(0.0, -e - 0.6) * 2)
        lift = 26 * max(0.0, e - 0.3) ** 2
        c, u, f, s = at_(st * x, 0, 4 + lift)
        w.part = "hull"
        for g in (-1, 1):
            w.plate(c + s * wd * g + u * 14, W.unit(s * g - u * 0.3), f, (28, 8, 32), B)
            w.plate(c + s * (wd + 5) * g + u * 42, W.unit(s * g - u * 0.12), f, (25, 7, 32), W.BLUE)
        w.part = "deck"
        w.plate(c + u * 45, u, f, (2 * wd - 9, 6, 31), C)
        if -8 <= x <= 5:                                          # the saloon, and a roof to sit on
            w.part = "cabin"
            for g in (-1, 1):
                w.plate(c + s * 41 * g + u * 74, s, f, (46, 7, 30), W.BLUE if i % 2 else A)
            w.plate(c + u * 103, u, f, (102, 7, 31), W.BLUE)
            if i % 2:
                w.part = "rail"
                for g in (-1, 1):
                    w.plate(c + s * 49 * g + u * 120, f, u, (5, 5, 26), W.BLUE)
            if x < 4 and i % 2 == 0:
                for g in (-1, 1):                                 # and they are all watching
                    person(w, c + s * 27 * g + u * 107, u, W.unit(s + f * 0.5), (B, A, C)[(i // 2 + (g > 0)) % 3], (C, W.BLUE, B)[(i + g) % 3], (0.5, 2.4 if i % 4 else 0.5), 0.66)
    c, u, f, s = at_(-0.05, 0, 104)
    w.part = "funnel"
    for m in range(4):
        hoop(w, c + u * (18 + 25 * m), u, f, 19, 8, 24, 7, (C if m != 2 else W.BLUE,))
    for m in range(5):
        hoop(w, c + u * (126 + 20 * m) - f * (16 + 26 * m), u, f, 15 + 7 * m, 6 + m, 22, 6, (W.BLUE,), tilt=-0.2)
    c, u, f, s = at_(st * 7.4, 0, 60)
    w.part = "cabin"                                              # the captain has not looked round since May
    for g in (-1, 1):
        w.plate(c + s * 26 * g + u * 34, s, f, (62, 6, 44), A)
    w.plate(c + f * 25 + u * 18, f, s, (30, 6, 48), W.BLUE)
    w.plate(c + u * 71, u, f, (68, 7, 62), C)
    w.part = "wake"
    for m in range(14):
        for g in (-1, 1):
            p, u, f, s = at_(-0.72 - 0.055 * m, (30 + 11 * m) * g, 6)
            w.plate(p, W.unit(u + s * g * 0.4), W.unit(f - s * g * 0.35), (15, 6, 34), W.BLUE)


def girl(w):
    # she is in the air. She has the letters in her teeth
    c, u, f, s = at_(0.44, 92, 66)
    w.part = "girl"
    k = 1.5
    w.plate(c + u * 34 * k, W.unit(f + s * 0.5), W.unit(u + s * 0.35), (25 * k, 15 * k, 38 * k), C)
    h = c + (u * 66 + s * 13) * k
    w.plate(h, f, u, (18 * k, 18 * k, 19 * k), W.BLUE)
    w.plate(h + (u * 13) * k, u, f, (23 * k, 8 * k, 23 * k), B)
    for m in range(3):                                            # plait
        w.plate(h - (s * (15 + 14 * m) - u * (3 - 2 * m)) * k, u, s, (8 * k, 8 * k, 13 * k), B)
    w.plate(h + (s * 14 - u * 6) * k, u, f, (4 * k, 13 * k, 24 * k), A)
    for g in (-1, 1):
        w.plate(c + (u * 44 + f * 19 * g + s * 14 * g) * k, u, W.unit(s * g + f * 0.7 * g + u * 0.3), (8 * k, 8 * k, 32 * k), C)
        v = W.unit(s * g * 1.0 - u * 0.5)
        w.plate(c + (u * 10 + v * 20) * k, np.cross(v, f), v, (11 * k, 11 * k, 32 * k), A)
        w.plate(c + (u * 10 + v * 42 - u * 3) * k, u, s, (10 * k, 8 * k, 16 * k), B)


def shore(w):
    n = 0
    for m in range(13):                                           # one for every house
        t = 0.50 + math.tau * m / 13
        w.part = "jetty"
        for i in range(8):
            c, u, f, s = at_(t, 128 + 19 * i, 32)
            w.plate(c, u, f, (17, 7, 62), C if i % 7 else W.BLUE)
            if i % 2 == 0:
                for e in (-1, 1):
                    w.plate(c + f * 24 * e - u * 16, f, u, (9, 9, 24), W.BLUE)
        c, u, f, s = at_(t + 0.075, 240, 30)
        w.part = "box"
        w.plate(c + u * 26, f, u, (9, 9, 44), W.BLUE)
        w.plate(c + u * 62, f, u, (28, 24, 28), B)
        w.plate(c + u * 82, W.unit(u + s * 0.4), f, (34, 6, 32), C)
        if m % 3 == 1:                                            # that dog does it every single day
            w.part = "dog"
            q, u, f, s = at_(t, 236, 38)
            w.plate(q + u * 21, u, s, (15, 15, 38), A)
            w.plate(q + u * 38 - s * 23, u, s, (15, 15, 21), A)
            w.plate(q + u * 38 + s * 23, s, W.unit(u + s * 0.4), (6, 6, 22), W.BLUE)
            for e in (-1, 1):
                for z in (-1, 1):
                    w.plate(q + u * 7 + s * 13 * e + f * 5 * z, s, u, (5, 5, 13), A)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(0.72) + S * math.sin(0.72))
        n += 1
        home(w, d, turned(d, -S), (W.BLUE, B, C, A)[n % 4], (C, C, B, B)[n % 4], 1.5, 2, A if n % 4 != 3 else W.BLUE)


def lake(w):
    def clear(d, x, z):
        return -0.42 < d @ S < 0.80

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        if d @ S > 0:
            w.part = "fir"
            for m in range(4):
                hoop(w, c + d * (18 + 26 * m), d, turned(d, F), 34 - 8 * m, 8 - m, 30, 9, (B, B, W.BLUE), tilt=0.75, off=0.5 * (m % 2))
            return
        f = turned(d, F)                                          # people with nothing to deliver
        s = np.cross(d, f)
        w.part = "sail"
        for g in (-1, 1):
            for m in range(4):
                w.plate(c + d * (26 + 25 * m) + f * g * (22 - 5 * m), s, f, (24, 5, 40 - 10 * m), (C, B, C)[k % 3] if g > 0 else W.BLUE)
        w.part = "dinghy"
        for i in range(5):
            w.plate(c + f * 21 * (i - 2) + d * 2, d, f, (30 - 8 * abs(i - 2), 13, 20), W.BLUE if k % 2 else C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if d @ S < 0.42:
            return ("water", A if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("wood", (B if d @ S > 0.7 else C) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.2 or abs(math.sin(2 * q)) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    girl(w)
    boat(w)
    shore(w)
    lake(w)
    core(w)
    air.fill(w, "letter", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "girl", "dog", "box", "hat", "arm", "man", "rail", "funnel", "cabin", "deck", "hull", "jetty", "wake", "sail", "dinghy", "fir", "window", "house", "roof", "wall", "water", "wood", "core", "core")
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
    "whole": look(S * 660 + F * 420 + UP * 900, UP * 540, 104, UP),
    "girl": look(at_(0.80, 118, 120)[0], at_(0.42, 76, 90)[0], 104, at_(0.6)[1]),
    "over": look(at_(-0.62, 96, 260)[0], at_(0.1, 30, 60)[0], 106, at_(-0.3)[1]),
    "jetty": look(at_(0.60, 262, 130)[0], at_(0.40, 40, 70)[0], 106, at_(0.5)[1]),
    "lake": look(-S * 700 + F * 300 + UP * 560, UP * 300, 104, UP),
    "far": look(S * 700 - F * 660 + UP * 640, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lidwasloose", "cytoplasm": ("Puddle", "layers"), "sky": "Billfull"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.45},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aix", "Time", 4), ("WaterBug", "Charge", 4), ("Matamata", "Mass", 4), ("Cygnus", "Space", 4), ("Waterscorpion", "Charge", 4))]
HIVES = []
