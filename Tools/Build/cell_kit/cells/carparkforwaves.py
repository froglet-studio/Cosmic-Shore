"""The place where the waves are kept when they are not wanted, parked in rows, with a ticket on each.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "carparkforwaves"
SEED = 4632
NAME = "That One Has Been Here Since Tuesday"
DESCRIPTION = "There are nine rows, and the big ones go at the back because they break. A man in a cap waves them in, and they wave to him. You pay by the hour, or you can pay by the splash. One has gone over the line, so it is in two places. Children are not allowed to run under them, and they do. At six o'clock they are all let out together and it is high tide. Fly along a row, underneath the curl of every one, and then over the barrier to the sea, which is quite flat."
ORIGIN = {
    "maker": "the harbour master",
    "today": "somewhere to put the waves",
    "needs": "somebody to lift the barrier",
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


T0, T1 = -1.5, 1.32                                             # the way in, and the barrier


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    return R + 10 + 4 * math.sin(7 * (d @ X)) * math.cos(8 * (d @ Z))


#   the shape of a wave from its back to its lip, how far over and how high, and it is hollow
CURL = [(-62, 4), (-50, 34), (-36, 66), (-17, 97), (9, 121), (40, 132), (68, 122), (84, 98), (83, 72)]


def wave(w, t0, t1, z, e, k, i):
    """parked, with its open side to the lane"""
    m = 3
    for j in range(m):
        t = t0 + (t1 - t0) * (j + 0.5) / m
        for h in range(len(CURL) - 1):
            (a, b), (c, g) = CURL[h], CURL[h + 1]
            p = at_(t, z - e * a * k, b * k)[0]
            p2 = at_(t, z - e * c * k, g * k)[0]
            f = at_(t)[2]
            v = p2 - p
            n = W.unit(np.cross(v, f))
            w.part = "wave"
            w.plate((p + p2) / 2, n, f, (float(np.linalg.norm(v)) * 0.98, 9, (t1 - t0) / m * (R + 70) * 0.93), (B, B, W.BLUE, A, A, W.BLUE, A, W.BLUE)[h] if (j + h + i) % 5 else W.BLUE)
        w.part = "foam"
        p, d, f, s = at_(t, z - e * 80 * k, 58 * k)
        for q in (-1, 0, 1):
            w.plate(p + f * 15 * q - d * (7 if q else 0), W.unit(s + d * 0.5 * q), d, (9, 9, 15), W.BLUE)


def park(w):
    n = 0
    for row, e in ((0, -1), (1, 1)):
        for i in range(9):
            t0 = T0 + 0.31 * i
            n += 1
            k = 0.86 + 0.05 * ((i * 5 + row * 3) % 5)
            if i == 6 and row == 1:                               # that one has gone
                w.part = "puddle"
                p, d, f, s = at_(t0 + 0.13, 150, 0)
                hoop(w, d * (rise(d) + 9), d, f, 30, 8, 26, 6, (A, W.BLUE), tilt=9)
                w.part = "man"
                person(w, d * (rise(d) + 5) - s * 64, d, s, C, A, (2.9, 2.9), 0.95)
                continue
            z = 152 * e * (0.86 if i == 3 and row == 0 else 1)
            wave(w, t0, t0 + 0.255, z, e, k, i)
            w.part = "line"
            for h in range(4):
                p, d, f, s = at_(t0 - 0.026, e * (76 + 38 * h), 0)
                w.plate(d * (rise(d) + 9), d, s, (8, 7, 35), C)
            w.part = "ticket"
            p, d, f, s = at_(t0 + 0.13, z - e * 14, 80 * k)
            w.plate(d * (R + 12 + 98 * k) - s * e * 26, W.unit(-s * e + d * 0.5), f, (22, 5, 30), C)
            w.plate(d * (R + 12 + 98 * k) - s * e * 31, W.unit(-s * e + d * 0.5), f, (5, 5, 20), B)
    for row, e in ((0, -1), (1, 1)):                              # the big ones go at the back
        for i in range(7):
            t0 = -1.24 + 0.36 * i
            wave(w, t0, t0 + 0.3, 330 * e, e, 1.45, i)


def staff(w):
    for i, (t, z, hue) in enumerate(((-1.62, 20, B), (-0.52, -30, C), (0.5, 26, A), (1.2, -40, B))):
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 4)
        w.part = "man"
        person(w, c, d, -f if i % 2 else f, hue, C if hue != C else B, (2.9, 1.5) if i % 2 else (2.7, 2.7), 1.05)
        hoop(w, c + d * 113, d, f, 14, 6, 15, 5, (C,), tilt=9)    # with a cap
    w.part = "child"                                              # they are not allowed
    for i in range(12):
        t = -1.3 + 0.2 * i
        e = 1 if i % 2 else -1
        if i == 10:
            continue
        p, d, f, s = at_(t, 128 * e, 0)
        person(w, d * (rise(d) + 4), d, W.unit(f - s * e * 0.4), (C, A, B)[i % 3], (B, C, C)[i % 3], (2.4, 2.4), 0.55)
    for i in range(4):                                            # one of these takes coins
        p, d, f, s = at_(-1.05 + 0.66 * i, 58 * (-1) ** i, 0)
        c = d * (rise(d) + 3)
        w.part = "meter"
        for h in range(2):
            w.plate(c + d * (17 + 32 * h), f, d, (10, 10, 31), W.BLUE)
        hoop(w, c + d * 80, f, d, 13, 7, 14, 13, (C, C, B))
    w.part = "arrow"
    for i in range(12):
        t = T0 + 0.1 + 0.235 * i
        if abs(t - 1.32) < 0.06:
            continue
        for e in (-1, 1):
            p, d, f, s = at_(t, 12 * e, 0)
            w.plate(d * (rise(d) + 9), d, W.unit(f - s * e), (10, 7, 34), W.BLUE)


def gate(w):
    p, d, f, s = at_(T1 + 0.12, 0, 0)
    c = d * rise(d)
    w.part = "barrier"
    for h in range(7):
        w.plate(c + d * 66 + s * (34 * h - 102), f, s, (17, 12, 32), C if h % 2 else W.BLUE)
    for e in (-1, 1):
        for h in range(2):
            w.plate(c + s * 128 * e + d * (20 + 36 * h), f, d, (24, 24, 35), B)
    w.part = "sign"
    for h in range(5):
        for e in (-1, 1):
            w.plate(c + s * 172 * e + d * (20 + 42 * h), f, d, (13, 13, 40), W.BLUE)
    for i in range(7):
        w.plate(c + d * 226 + s * (52 * i - 156), f, s, (50, 11, 49), B if i % 2 else C)
        w.plate(c + d * 226 + s * (52 * i - 156) - f * 11, W.unit(f + d * 0.01), W.unit(d + s * (0.9 if i % 2 else -0.9)), (8, 7, 36), W.BLUE)
    w.part = "man"
    p, d, f, s = at_(T1 + 0.05, 92, 0)
    person(w, d * (rise(d) + 4), d, -f, W.BLUE, C, (1.6, 0.6), 1.0)


def sea(w):
    """it is quite flat"""
    w.part = "boat"
    for i in range(7):
        t = 1.95 + 0.29 * i
        p, d, f, s = at_(t, 190 * math.sin(2.4 * i), 0)
        c = d * (rise(d) + 9)
        f = turned(d, f + s * math.sin(1.7 * i))
        s = np.cross(d, f)
        for h in range(4):
            x = 27 * h - 40
            half = (13, 19, 18, 10)[h]
            w.plate(c + f * x, d, f, (half * 1.7, 7, 26), W.BLUE)
            for e in (-1, 1):
                w.plate(c + f * x + s * e * half + d * 11, W.unit(s * e - d * 0.4), f, (21, 7, 26), C)
        w.plate(c + d * 42, f, d, (7, 7, 74), W.BLUE)
        for h in range(3):                                        # nothing in that
            w.plate(c + d * (32 + 24 * h) - f * (21 - 5 * h), s, f, (22, 5, 34 - 10 * h), C if i % 2 else B)
        person(w, c + d * 4 + f * 26, d, f, (B, A)[i % 2], C, (1.2, 1.2), 0.5)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        if T0 - 0.25 < t < T1 + 0.15:
            if abs(z) < 66:
                return ("lane", B if (i + h) % 3 else W.BLUE, False, 0)
            if abs(z) < 240:
                return ("bay", (C, W.BLUE)[(i // 2 + h) % 2], (i + h) % 3 == 0, 0)
            return ("bay", (B, C, B, W.BLUE)[(i // 2 + h) % 4], (i + h) % 3 == 0, 0)
        return ("sea", (A, C, W.BLUE)[(h + i // 4) % 3], (i + h) % 4 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if (lat * 3 + 0.5 * math.sin(3 * q)) % 1 < 0.45 else (W.BLUE if (lat * 3 + 0.5 * math.sin(3 * q)) % 1 < 0.62 else C), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    staff(w)
    park(w)
    gate(w)
    sea(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "child", "ticket", "meter", "arrow", "line", "foam", "puddle", "barrier", "sign", "wave", "boat", "lane", "bay", "sea", "core", "core")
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
    "whole": look(F * 250 + S * 780 + UP * 930, UP * 470, 104, UP),
    "lane": look(at_(-1.5, 0, 110)[0], at_(-0.6, 0, 70)[0], 106, at_(-1.05)[1]),
    "under": look(at_(-0.95, -112, 62)[0], at_(-0.2, -118, 60)[0], 108, at_(-0.6)[1]),
    "barrier": look(at_(0.85, 20, 120)[0], at_(1.44, 0, 130)[0], 104, at_(1.1)[1]),
    "back": look(at_(-0.9, 330, 75)[0], at_(0, 326, 80)[0], 108, at_(-0.45)[1]),
    "sea": look(at_(2.0, 120, 250)[0], at_(1.3, 0, 90)[0], 106, at_(1.65)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ripples", "cytoplasm": ("Tideline", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parthenope", "Space", 4), ("Mola", "Time", 2), ("Delphinapterus", "Charge", 2), ("Shark", "Mass", 2), ("Tridacna", "Charge", 4))]
HIVES = []
