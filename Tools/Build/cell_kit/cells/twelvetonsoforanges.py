"""The back of a lorry has come open at the top of the steepest street in town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twelvetonsoforanges"
SEED = 4526
NAME = "It Was Only Meant to Be a Short Stop"
DESCRIPTION = "The steepest street in town, a minute after the back of a lorry came open at the top of it. Oranges are going down it in one great wave, over the steps and past the shops, and everybody at the bottom is holding out whatever they have got."
ORIGIN = {
    "maker": "a bolt that somebody was going to see to",
    "today": "twelve tons of oranges and the steepest street there is",
    "needs": "an apron, a hat, anything",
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
    return table(d, 470, 1.0)


def fall(x):
    """how high the street is: it starts at the lorry and it ends at the sea"""
    return 330 * smooth(330, -330, x) if False else 330 * max(0.0, min(1.0, (300 - x) / 620))


SLOPE = W.unit(F * 620 - UP * 330)
OVER = W.unit(F * 330 + UP * 620)


def lorry(w):
    c = G(-398, 334, 0)
    w.part = "lorry"
    for g in (-1, 1):
        w.plate(c + S * 40 * g + UP * 62, S, F, (62, 6, 118), B)
        for e in (-1, 1):
            hoop(w, c + S * 42 * g + UP * 17 + F * 38 * e, S, F, 15, 7, 11, 9, (W.BLUE,))
    w.plate(c + UP * 97, UP, F, (92, 6, 122), W.BLUE)
    w.plate(c + UP * 30, UP, F, (76, 8, 118), W.BLUE)
    w.plate(c + F * 78 + UP * 17, W.unit(UP - F * 0.5) * 1, W.unit(F + UP * -0.5), (78, 6, 40), B)   # that was the back of it
    person(w, G(-332, 336, 84), UP, W.unit(F - S * 0.3), W.BLUE, A, (2.6, 2.6), 1.0)


def oranges(w):
    w.part = "orange"
    n = 0
    for i in range(430):
        q = (i + 0.5) / 430
        x = -318 + 690 * q ** 0.82
        spread_ = 20 + 44 * smooth(-318, -120, x)
        z = spread_ * math.sin(i * 2.39996 * 1.7)
        y = 12 + 36 * abs(math.sin(i * 1.93)) * (0.4 + 0.9 * math.sin(math.pi * q))
        k = 15 + 4 * (i % 3)
        v = W.unit(F * math.sin(i) + S * math.cos(1.7 * i) + UP * math.sin(2.3 * i))
        a = W.unit(np.cross(v, UP) + F * 0.01)
        w.plate(G(x, fall(x) + y, z), v, a, (k, k, k), C)
    for i in range(12):                                           # those are the nearest ones
        x = -250 + 50 * i
        z = 46 * math.sin(2.4 * i + 1)
        c = G(x, fall(x) + 74 + 26 * math.sin(3 * i), z)
        for y, r, k, t in ((-10, 15, 6, -0.7), (6, 19, 8, 0.2), (19, 10, 5, 0.9)):
            hoop(w, c + UP * y, UP, F, r, k, 15, 7, (C,), tilt=t)
        w.plate(c + UP * 29, UP, F, (9, 5, 17), B)


def street(w):
    w.part = "step"
    for i in range(25):
        x = -308 + 25.0 * i
        for h in range(4):
            w.plate(G(x, fall(x) - 5, -66 + 44 * h), UP, F, (42, 14, 23.5), W.BLUE if (i + h) % 3 else A)
    n = 0
    for g in (-1, 1):
        for i in range(7):
            x = -262 + 92 * i
            y = fall(x)
            n += 1
            hue = (A, B, A, W.BLUE, B, A, B)[(i * 2 + (g > 0) * 3) % 7]
            c = G(x, y - 16, 104 * g)
            v = -S * g
            hi = 2 + (i + (g > 0)) % 2 if i else 1
            w.part = "window"
            for h in range(hi):
                for e in (-1, 1):
                    w.plate(c + v * 6 + UP * (62 + 66 * h) + F * 21 * e, v, UP, (22, 5, 36), W.BLUE if hue != W.BLUE else C)
            w.part = "house"
            w.plate(c + UP * 12, v, F, (46, 9, 88), hue)
            for h in range(hi):
                w.plate(c + UP * (66 + 66 * h), v, F, (62, 9, 88), hue)
                w.plate(c - v * 82 + UP * (66 + 66 * h), v, F, (62, 9, 88), hue)
                for e in (-1, 1):
                    w.plate(c - v * 41 + UP * (66 + 66 * h) + F * 42 * e, F, S, (62, 7, 70), hue)
            w.part = "roof"
            for e in (-1, 1):
                w.plate(c - v * 41 + UP * (66 * hi + 52) + v * 25 * e, W.unit(UP + v * e * 0.6), F, (62, 8, 91), W.BLUE if hue == A else A if hue == B else B)
            w.part = "bank"                                       # what it all stands on
            for h in range(int((y - 14) // 40)):
                w.plate(G(x, 22 + 40 * h, 192 * g), S, F, (38, 12, 88), C if h % 2 else B)
    w.part = "bank"
    for h in range(8):
        for i in range(-3, 4):
            w.plate(G(-452, 20 + 40 * h, 52 * i), F, S, (38, 12, 50), C if (h + i) % 2 else B)


def catchers(w):
    n = 0
    for lay in range(3):                                          # everybody with whatever they have got
        for i in range(7 + 2 * lay):
            a = (i - (6 + 2 * lay) / 2) * 0.30
            r = 100 + 46 * lay
            p = G(272, 4, 0) + F * r * math.cos(a) + S * r * math.sin(a)
            if math.hypot(272 + r * math.cos(a), r * math.sin(a)) > 460:
                continue
            v = W.unit(G(272, 4, 0) - p)
            n += 1
            person(w, p, UP, v, (B, A, W.BLUE)[n % 3], (C, W.BLUE, B)[n % 3], (1.7, 1.7), 0.95)
            w.part = "apron"
            w.plate(p + UP * 66 + v * 41, W.unit(UP + v * 0.3), S if abs(v @ F) > 0.6 else F, (24, 6, 44), W.BLUE if n % 3 != 2 else A)
            if n % 2:
                w.part = "orange"
                w.plate(p + UP * 80 + v * 41, W.unit(UP + S), F, (15, 15, 15), C)


def harbour(w):
    def clear(d, x, z):
        return d @ UP > 0.36

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        if d @ F > 0.1:                                           # boats, and they float, luckily
            c = d * (rise(d) + 6)
            w.part = "boat"
            for i in range(7):
                q = i - 3
                w.plate(c + s * 21 * q + d * (1.6 * q * q), d, s, (38 - 7 * abs(q), 12, 20), (W.BLUE, B, C)[k % 3])
            w.plate(c + d * 50, f, d, (7, 7, 84), W.BLUE)
            for m in range(3):
                w.plate(c + d * (34 + 26 * m) + s * (22 - 5 * m), f, d, (36 - 11 * m, 5, 24), (C, W.BLUE, B)[k % 3])
            return
        home(w, d, f, (B, A, W.BLUE)[k % 3], (A, B, B)[k % 3], 1.35, 1 + k % 2, W.BLUE if k % 3 != 2 else A)
    spread(w, 100, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("quay", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("water" if d @ F > 0.05 else "hill", (A if d @ F > 0.05 else C if d @ S > -0.1 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > -0.9 and math.sin(9 * q) > 0.1 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lorry(w)
    oranges(w)
    catchers(w)
    street(w)
    harbour(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "orange", "apron", "hat", "arm", "man", "lorry", "step", "window", "house", "roof", "boat", "bank", "wall", "quay", "water", "hill", "core", "core")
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
    "whole": look(F * 700 + S * 640 + UP * 1040, UP * 640, 104, UP),
    "bottom": look(G(432, 146, 10), G(-60, 190, 0), 108, UP),
    "top": look(G(-330, 460, -40), G(120, 60, 10), 110, UP),
    "side": look(G(30, 330, 60), G(180, 60, -20), 108, UP),
    "catch": look(G(196, 214, -24), G(400, 30, 30), 106, UP),
    "far": look(-S * 820 + F * 460 + UP * 900, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Slowtown", "cytoplasm": ("Orchard", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Time", 4), ("Dryocopus", "Mass", 4), ("Earwig", "Space", 4), ("Mouse", "Mass", 3), ("SandDollar", "Charge", 4))]
HIVES = []
