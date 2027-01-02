"""A market at fifty below, with the fish standing on their tails in buckets.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyneedsafridge"
SEED = 4549
NAME = "It Has Been Fresh Since November"
DESCRIPTION = "The open air fish market in the coldest city that there is, where the fish are as stiff as planks and stand up in bundles like umbrellas, the milk is sold in round slabs with a string in, and the fog is everybody breathing. Fly along the stalls."
ORIGIN = {
    "maker": "the coldest city that there is",
    "today": "fifty below, and a good coat over another good coat",
    "needs": "something hot, held in both hands",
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
    return R + 8 + 5 * math.sin(9 * (d @ X) + 1) * math.cos(8 * (d @ Z))


def fish(w, p, u, v, k, hue):
    """stiff as a plank, nose up"""
    s = np.cross(u, v)
    w.plate(p + u * 30 * k, v, u, (17 * k, 10 * k, 38 * k), hue)
    w.plate(p + u * 60 * k, v, u, (12 * k, 9 * k, 20 * k), W.BLUE)
    w.plate(p + u * 4 * k, v, u, (21 * k, 5 * k, 12 * k), hue)


def stalls(w):
    n = 0
    for i in range(30):                                           # all the way round, on both sides
        t = math.tau * i / 30
        for e in (-1, 1):
            n += 1
            p, u, f, s = at_(t, 128 * e, 0)
            c = p + u * 4
            o = -s * e
            hue = (C, B, A)[(i + (e > 0)) % 3]
            w.part = "table"
            for g in (-1, 1):
                w.plate(c + f * 23 * g + u * 34, u, f, (46, 7, 44), W.BLUE)
                w.plate(c + f * 38 * g + u * 14 - o * 10, f, u, (28, 7, 32), W.BLUE)
            if n % 5 == 2:                                        # milk, by the slab, with a string in
                w.part = "milk"
                for j in range(3):
                    for h in range(2 + j % 2):
                        hoop(w, c + f * 28 * (j - 1) + u * (42 + 10 * h), u, f, 7, 5, 8, 9, (W.BLUE, A))
            else:
                w.part = "fish"
                for j in range(6):
                    lean = 0.22 * math.sin(2.1 * j + n)
                    fish(w, c + f * 15 * (j - 2.5) + u * 40 + o * 9 * (1 if j % 2 else -1), W.unit(u + f * lean + o * 0.15), o, 0.92 + 0.14 * math.sin(3 * j + n), hue if j % 3 else (A, C, B)[(i + (e > 0)) % 3])
            w.part = "bucket"
            for g in (-1, 1):
                q = c + o * 48 + f * 27 * g
                if (n + g) % 3 == 0:
                    continue
                hoop(w, q + u * 15, u, f, 17, 7, 28, 6, (B, W.BLUE))
                w.part = "fish"
                for j in range(4):
                    a = math.tau * j / 4
                    v = f * math.cos(a) + o * math.sin(a)
                    fish(w, q + v * 8 + u * 28, W.unit(u + v * 0.24), v, 1.05, (C, A)[j % 2])
                w.part = "bucket"
            w.part = "man"                                        # you cannot see who anybody is
            person(w, c - o * 40, u, o, (B, C)[n % 2], W.BLUE, (1.1, 0.8), 1.25)
            w.part = "fur"
            hoop(w, c - o * 40 + u * 101, u, f, 16, 7, 20, 9, (hue,))
            w.part = "awning"
            if n % 2:
                for m in range(3):
                    w.plate(c - o * (30 - 26 * m) + u * (176 - 7 * m), W.unit(u + o * 0.27), f, (25, 6, 98), hue if m % 2 == 0 else W.BLUE)
                for g in (-1, 1):
                    stick(w, c - o * 34 + f * 46 * g + u * 4, c - o * 34 + f * 46 * g + u * 172, 6, 6, W.BLUE)


def breath(w):
    w.part = "fog"
    for i in range(54):                                           # everybody is, that is all it is
        t = math.tau * (i + 0.3) / 54
        p, u, f, s = at_(t, 74 * math.sin(2.4 * i), 212 + 26 * math.sin(1.7 * i))
        hoop(w, p, u, f, 24 + 7 * math.sin(i), 7, 15, 12, (W.BLUE, W.BLUE, A), tilt=0.7)
    n = 0
    for i in range(44):
        t = math.tau * (i + 0.5) / 44
        z = 34 * math.sin(2.7 * i)
        p, u, f, s = at_(t, z, 0)
        n += 1
        w.part = "man"
        person(w, p + u * 3, u, f * (1 if i % 2 else -1), (A, B, C)[n % 3], W.BLUE, (0.9, 0.9), 0.95)
        w.part = "fur"
        hoop(w, p + u * 80, u, f, 13, 7, 14, 7, ((C, B, A)[n % 3],))
    w.part = "sledge"
    for i in range(9):                                            # she has bought two, for the week
        t = math.tau * (i + 0.2) / 9
        p, u, f, s = at_(t, -62 if i % 2 else 62, 0)
        w.plate(p + u * 12, u, f, (30, 7, 62), C)
        for g in (-1, 1):
            w.plate(p + u * 5 + s * 13 * g, s, f, (6, 5, 74), W.BLUE)
        for j in range(3):
            w.plate(p + u * 22 + s * 9 * (j - 1), u, f, (8, 10, 54), A if j % 2 else B)


def city(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.44

    def put(k, d, x, z):
        f = turned(d, S if d @ S < 0 else -S)
        s = np.cross(d, f)
        high = 2 + k % 3
        c = d * (rise(d) + 22)
        w.part = "leg"                                            # on legs, or it would melt the street
        for g in (-1, 1):
            for e in (-1, 1):
                w.plate(c + f * 24 * g + s * 32 * e - d * 7, f, d, (12, 12, 26), W.BLUE)
        w.part = "pane"
        for h in range(high):
            for g in (-1, 0, 1):
                w.plate(c + f * 37 + s * 25 * g + d * (30 + 38 * h), f, d, (15, 6, 22), A)
        w.part = "block"
        for h in range(high):
            w.plate(c + d * (28 + 38 * h), d, s, (62, 35, 88), ((C, W.BLUE), (B, W.BLUE), (C, B))[k % 3][h % 2])
        w.part = "cap"
        w.plate(c + d * (54 + 38 * (high - 1)), d, s, (70, 12, 96), W.BLUE)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.16:
            return ("street", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("snow", W.BLUE if (i + h) % 3 == 0 else (B if d @ S > 0 else C), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(6 * q) + math.cos(5 * lat)) > 1.5 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stalls(w)
    breath(w)
    city(w)
    core(w)
    air.fill(w, "fish", "fence", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, 26, 6, second="flake")
    land.first(w, "hat", "arm", "man", "fur", "fish", "milk", "bucket", "table", "awning", "sledge", "fog", "leg", "pane", "cap", "block", "street", "snow", "core", "core")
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
    "whole": look(F * 420 + S * 480 + UP * 900, UP * 420, 104, UP),
    "street": look(at_(0.0, 6, 112)[0], at_(0.55, 0, 40)[0], 106, UP),
    "fish": look(at_(0.92, 20, 92)[0], at_(1.12, 116, 70)[0], 104, at_(1.0)[1]),
    "over": look(at_(1.7, -230, 330)[0], at_(2.1, 20, 40)[0], 104, at_(1.9)[1]),
    "low": look(at_(3.0, -72, 40)[0], at_(3.4, -96, 84)[0], 106, at_(3.2)[1]),
    "far": look(-F * 640 + S * 620 + UP * 460, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Wonkywheel", "clumps"), "sky": "Anglers"}
FLORA = [
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("HorseshoeCrab", "Mass", 4), ("Hymenocera", "Charge", 4), ("Cotylorhiza", "Space", 4), ("SeaDragon", "Time", 4), ("Fregata", "Charge", 4))]
HIVES = []
