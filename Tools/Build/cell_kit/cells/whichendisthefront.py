"""A harbour full of warships painted in stripes and zigzags, so that nobody can tell which way they are going.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whichendisthefront"
SEED = 4434
NAME = "Which End Is the Front"
DESCRIPTION = "You cannot hide a ship. It is as big as a street and it has smoke coming out. So they asked a painter, and the painter said not to hide it, but to paint it so that nobody could say what they were looking at. There are stripes, and zigzags, and a false front at the back. A submarine came up and looked for nearly a minute, and went down again with a headache. Two of them have already run into each other. The captains are being very polite about it."
ORIGIN = {
    "maker": "a painter who was asked to hide a ship",
    "today": "a great deal of paint and no plan",
    "needs": "a captain with a headache",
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
    return R + 2 + 7 * math.sin(13 * (d @ F) + 5 * (d @ S)) * math.sin(9 * (d @ UP) + 3 * (d @ S))


def stripe(a, y, m, k):
    """which colour a bit of ship is. it is not meant to help"""
    e = a * (0.021, -0.026, 0.017)[k % 3] + y * (0.034, 0.028, -0.045)[(k + m) % 3] + 2 * m
    if a > (30, -40, 0)[k % 3]:                                   # and then it goes the other way
        e = -a * 0.024 + y * 0.041 + k
    q = math.floor(e) % 3
    return ((C, W.BLUE, B), (B, C, W.BLUE), (W.BLUE, B, C))[k % 3][q]


def warship(w, d, f, k, L=168.0, tip=0.0):
    s = np.cross(d, f)
    o = d * (R - 12)
    w = Bigger(w, o, 1.42)

    def at(a, y, z=0.0):
        return o + f * a + d * (y + tip * a) + s * z

    def wide(a, t):
        x = a / L
        return 34 * max(0.0, 1 - max(0.0, x) ** 2.2 - max(0.0, -x) ** 5) ** 0.8 * (0.72 + 0.28 * t)
    w.part = "hull"
    n = 22
    for i in range(n):
        a = L * (2 * (i + 0.5) / n - 1)
        for j in range(4):
            t = (j + 0.5) / 4
            y = -26 + 88 * t + 12 * max(0, a / L) ** 2 * t
            z = wide(a, t)
            sl = (wide(min(L - 0.5, a + 6), t) - wide(max(0.5 - L, a - 6), t)) / 12
            for m in (-1, 1):
                al = W.unit(f + s * m * sl)
                w.plate(at(a, y, m * z), W.unit(np.cross(al, d)) * m, al, (21.5, 6, 2 * L / n * 0.96 * math.hypot(1, sl)), stripe(a, y, m, k))
        w.plate(at(a, 57 + 10 * max(0, a / L) ** 2), d, f, (max(8, 2 * wide(a, 1) - 8), 5, 2 * L / n * 0.95), A if i % 3 else W.BLUE)
    w.part = "bridge"
    for h in range(3):
        r = 21 - 4 * h
        for v in (f, -f, s, -s):
            w.plate(at(52, 74 + 25 * h) + v * r, v, d, (2 * r - 3, 7, 24), stripe(40 * h, 50 * h, int(v @ s > 0.5), k + h))
    stick(w, at(46, 136), at(40, 226), 6, 5, C)
    for h in range(2):
        w.plate(at(42, 182 + 26 * h), d, s, (6, 6, 48 - 16 * h), W.BLUE)
    w.part = "funnel"
    for m in range(3 if k % 2 else 2):
        a = 2 - 40 * m
        for h in range(4):
            hoop(w, at(a - 2 * h, 72 + 20 * h), W.unit(d - f * 0.12), f, 14, 9, 19, 6, ((C, B, W.BLUE)[(h + m + k) % 3],), off=0.5 * (h % 2))
    w.part = "smoke"
    for m in range(3 if k % 2 else 2):
        for h in range(7):
            p = at(2 - 40 * m - 21 * h, 158 + 17 * h + 7 * math.sin(2 * h + m), 9 * math.sin(1.4 * h + m))
            w.plate(p, W.unit(d + s * math.sin(h)), W.unit(f + d * 0.3), (17 + 3 * h, 7, 25 + 2 * h), W.BLUE)
    w.part = "gun"
    for a, g, y in ((112, 1, 66), (86, 1, 76), (-112, -1, 60)):
        hoop(w, at(a, y), d, f, 14, 7, 15, 7, (stripe(a, 0, 0, k),))
        for m in (-1, 1):
            stick(w, at(a + 10 * g, y + 3, 6 * m), at(a + 48 * g, y + 13, 6 * m), 5, 5, W.BLUE)
    w.part = "wave"
    for m in (-1, 1):                                             # a false one at the back as well
        for e in (-1, 1):
            for h in range(4):
                a = (L - 6 - 25 * h) * e
                w.plate(at(a, 7 - 2 * h, m * (9 + 12 * h) + m * wide(min(a, L - 2), 0.4)), W.unit(d + s * m), W.unit(f * e - s * m * 0.5), (15, 6, 25), W.BLUE)


FLEET = ((0.20, 3.4, 0.25), (0.42, 5.6, 2.05), (1.36, 0.45, 0.9), (1.40, 2.05, -1.0), (1.36, 3.7, 1.9), (1.40, 5.2, 2.6), (2.62, 1.0, 0.4))


def where(p, q):
    return UP * math.cos(p) + (F * math.cos(q) + S * math.sin(q)) * math.sin(p)


def fleet(w):
    # the two that have run into each other come first
    d = W.unit(UP + S * 0.16 - F * 0.34)
    warship(w, d, W.unit(turned(d, F)), 0, 172, 0.0)
    d2 = W.unit(UP + S * -0.34 + F * 0.44)
    f2 = turned(d2, W.unit(S * 0.62 - F * 0.42))
    warship(w, d2, f2, 1, 156, 0.05)
    for k, (p, q, a) in enumerate(FLEET[2:]):
        d = where(p, q)
        f = turned(d, UP)
        s = np.cross(d, f)
        warship(w, d, W.unit(f * math.cos(a) + s * math.sin(a)), k + 2, (150, 168, 138)[k % 3])


def under(w):
    """it went down again with a headache"""
    d = where(0.86, 4.45)
    f = turned(d, F)
    s = np.cross(d, f)
    o = d * (R + 32)
    w.part = "sub"
    for h in range(7):
        r = (9, 18, 23, 24, 22, 16, 8)[h]
        hoop(w, o + f * 30 * (h - 3), f, d, r, 9, 29, 6, (B,) if h % 3 else (C,), off=0.5 * (h % 2))
    for h in range(2):
        hoop(w, o + d * (34 + 21 * h), d, f, 13, 8, 20, 6, (B,))
    stick(w, o + d * 60, o + d * 128, 6, 6, C)
    w.plate(o + d * 131 + f * 7, f, d, (13, 20, 13), C)
    person(w, o + d * 48 - f * 2, d, f, W.BLUE, C, (2.3, 2.3), 0.72)
    # and here is the painter, on a raft, standing back to look
    d = where(0.80, 1.35)
    f = turned(d, UP)
    s = np.cross(d, f)
    o = d * (R + 16)
    w.part = "raft"
    for k in range(5):
        w.plate(o + s * 17 * (k - 2), d, f, (15, 11, 92), C if k % 2 else B)
    person(w, o + d * 7, d, f, B, C, (1.9, 1.3), 1.0)
    w.part = "pot"
    for k in range(4):
        c = o + f * (-30 + 21 * (k % 2)) + s * (26 * (-1) ** k + 4 * k) * 0.9 + d * 15
        hoop(w, c, d, f, 8, 7, 16, 4, ((A, B, C, W.BLUE)[k],))
    stick(w, o + d * 74 + f * 24 + s * 18, o + d * 96 + f * 52 + s * 24, 4, 4, W.BLUE)


def harbour(w):
    def clear(d, x, z):
        return any(d @ where(p, q) > 0.90 for p, q, a in FLEET) or d @ UP > 0.82

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (R + 8)
        if k % 2:
            w.part = "buoy"
            hoop(w, c + d * 10, d, f, 24, 9, 21, 8, (C, W.BLUE), tilt=0.3)
            hoop(w, c + d * 36, d, f, 13, 7, 30, 6, (C,), tilt=0.2)
            w.plate(c + d * 60, d, f, (12, 14, 12), W.BLUE)
            return
        for e in (-1, 1):                                         # rowing round to have a look
            w.part = "dinghy"
            s = np.cross(d, f)
            for i in range(4):
                a = 24 * (i - 1.5)
                w.plate(c + f * a + s * e * (17 - 0.008 * a * a) + d * 12, W.unit(s * e - d * 0.4 + f * a * 0.012), f, (20, 5, 24), B)
        w.plate(c + d * 4, d, f, (28, 5, 80), B)
        person(w, c + d * 7, d, f, W.BLUE, C, (2.3, 0.5), 0.68)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        low = d @ F                                               # the sun is going down, round the other side
        return ("sea", ((C if low > 0 else B) if d @ UP < -0.12 else A) if (i * 2 + h) % 7 else W.BLUE, (i + h) % 4 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    fleet(w)
    under(w)
    harbour(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    under(w)
    harbour(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "gun", "hat", "arm", "man", "pot", "sub", "raft", "bridge", "funnel", "hull", "smoke", "wave", "dinghy", "buoy", "sea", "core", "core")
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
    "whole": look(S * 560 + F * 420 + UP * 1010, UP * 440, 104, UP),
    "crash": look(UP * (R + 330) + S * 420 + F * 250, UP * (R + 80) - F * 20, 104, UP),
    "deck": look(UP * (R + 330) - F * 430 + S * 170, UP * (R + 110) + F * 60, 104, UP),
    "painter": look(where(1.0, 1.55) * (R + 190), where(0.40, 1.0) * (R + 60), 104, where(0.7, 1.4)),
    "side": look(where(1.0, 0.95) * (R + 330), where(1.4, 0.45) * (R + 60), 104, where(1.0, 0.7)),
    "far": look(-S * 800 - F * 560 + UP * 480, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Seafront", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uroplatus", "Space", 4), ("Anteater", "Charge", 4), ("Lepas", "Time", 4), ("Euprymna", "Mass", 4), ("MantisShrimp", "Time", 4))]
HIVES = []
