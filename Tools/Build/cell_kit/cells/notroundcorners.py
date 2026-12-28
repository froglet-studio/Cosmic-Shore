"""A very long thin car with two jet engines going for the land speed record across a dried up lake.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notroundcorners"
SEED = 4088
NAME = "It Will Not Go Round Corners"
DESCRIPTION = "A white salt lake cracked into six sided pieces, a line of flags to stay on, a cloud of dust and a stopwatch."
ORIGIN = {
    "maker": "a lake that dried up, so flat that you can see the world bend",
    "today": "a car with two engines and no way of turning round",
    "needs": "a flag, a stopwatch, and a lot of empty",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.88, 0.02, 0.47])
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


UP = Y                                                            # it is going along S1, and nothing is in the way
S1, S2 = X, Z
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


G = 1.3                                                           # it is a big one


class Big:
    """Draws the car on a smaller world and then makes both of them bigger."""
    def __init__(self, w):
        self.w = w

    def plate(self, p, n, v, size, team):
        self.w.part = self.part
        self.w.plate(p * G, n, v, tuple(G * x for x in size), team)


def P(y, x, z):
    """y along the car, x to the side, z up. The world bends, so the car does."""
    d = at(y * G / R)
    return d * (R / G + 6 + z) + S2 * x, d, turned(d, at(y * G / R + 0.01) - d)


def hoop(w, y, r, z, n, col, L, part="body", up=1.0):
    q, d, f = P(y, 0, z)
    for j in range(n):
        g = math.tau * (j + 0.5) / n
        o = S2 * math.cos(g) + d * math.sin(g)
        w.part = part
        w.plate(q + o * r, o, f, (math.tau * r / n * 0.90, 7, L), col(j) if callable(col) else col)


def car(w):
    w = Big(w)
    N = 25
    for i in range(N):                                            # as thin as they could make it, with somebody still inside
        y = -330 + 27.5 * i
        u = i / (N - 1)
        r = 34 * min(1.0, (1.03 - u) * 2.1) ** 0.62
        hoop(w, y, max(r, 7), 52, 10, (lambda j, i=i: W.BLUE if (j in (0, 4, 5, 9)) else (C if (i // 4) % 4 != 1 else A)), 26)
    for m in (-1, 1):                                             # the two engines
        for i in range(9):
            y = -300 + 30 * i
            q, d, f = P(y, m * 74, 62)
            for j in range(8):
                g = math.tau * (j + 0.5) / 8
                o = S2 * math.cos(g) + d * math.sin(g)
                r = 31 + (4 if i == 8 else 0) - (5 if i == 0 else 0)
                w.part = "engine"
                w.plate(q + o * r, o, f, (math.tau * r / 8 * 0.9, 7, 28), B if i in (0, 8) else (A if i % 2 else W.BLUE))
        for i in range(3):
            q, d, f = P(-270 + 95 * i, m * 40, 60)
            w.plate(q, d, f, (22, 8, 40), W.BLUE)
        q, d, f = P(-52, m * 74, 62)                              # the fans
        for j in range(8):
            g = math.tau * j / 8
            o = S2 * math.cos(g) + d * math.sin(g)
            w.part = "fan"
            w.plate(q + o * 13, W.unit(f + np.cross(f, o) * 0.6), o, (9, 4, 21), W.BLUE)
        for k in range(30):                                       # and it is quite loud behind
            z = (k + 0.5) / 30
            g = 2.399963 * k
            q, d, f = P(-322 - 215 * z, m * (74 + 8 * z), 62 + 10 * z)
            o = S2 * math.cos(g) + d * math.sin(g)
            w.part = "fire"
            w.plate(q + o * (8 + 17 * math.sin(math.pi * min(1, 1.3 * z))), o, W.unit(f + o * 0.15), (17 - 8 * z, 8, 40 - 12 * z), C if k % 3 else W.BLUE)
    for m in (-1, 1):                                             # a tail, so that it stays that way round
        q, d, f = P(-300, 0, 88)
    for h in range(5):
        q, d, f = P(-300 - 7 * h, 0, 104 + 28 * h)
        w.part = "fin"
        w.plate(q, S2, f, (26, 8, 92 - 12 * h), C if h % 2 else A)
    for m in (-1, 1):
        for h in range(3):
            q, d, f = P(-322, m * (18 + 34 * h), 232)
            w.plate(q, d, f, (32, 7, 40 - 5 * h), B if h % 2 else W.BLUE)
    for y, xs in ((-215, (-112, 112)), (225, (-13, 13))):         # wheels made of metal. Rubber would come off
        for x in xs:
            q, d, f = P(y, x, 24)
            for j in range(10):
                g = math.tau * j / 10
                o = f * math.cos(g) + d * math.sin(g)
                w.part = "wheel"
                w.plate(q + o * 27, o, np.cross(S2, o), (15, 7, 17), B if j % 2 else W.BLUE)
            if abs(x) > 50:
                w.part = "strut"
                q, d, f = P(y, x * 0.80, 36)
                w.plate(q, d, S2, (22, 8, 42), W.BLUE)
    q, d, f = P(62, 0, 92)                                        # him
    w.part = "glass"
    for k in range(3):
        g, d2, f2 = P(30 + 30 * k, 0, 92 + (7 if k == 1 else 0))
        w.plate(g, W.unit(d2 + f2 * 0.28 * (k - 1)), f2, (30, 5, 28), W.BLUE if k else B)


def dust(w):
    for i in range(92):                                           # it was a very clean lake
        z = (i + 0.5) / 92
        g = 2.399963 * i
        d = at(-1.10 - 1.5 * z, (0.10 + 0.20 * z) * math.cos(g))
        f = turned(d, S1)
        h = (26 + 150 * math.sin(math.pi * min(1.0, 0.85 * z + 0.12))) * (0.5 + 0.5 * math.sin(g))
        o = W.unit(d * (0.7 + math.sin(g)) + S2 * math.cos(g))
        w.part = "dust"
        w.plate(d * (R + 20 + h), o, W.unit(np.cross(o, f) + 0.01 * f), (32 + 38 * z, 12, 36 + 34 * z), W.BLUE if i % 4 else B)


def course(w):
    for k in range(20):                                           # the line. He only has to stay on it
        t = 1.12 + 0.155 * k
        for m in (-1, 1):
            d = at(t, m * 0.30)
            f = turned(d, at(t + 0.01, m * 0.30) - d)
            w.part = "marker"
            w.plate(d * (R + 38), f, d, (30, 6, 58), C if k % 2 else A)
            w.plate(d * (R + 76), f, d, (30, 6, 14), W.BLUE)
    for k, t in enumerate((1.30, 1.66)):                          # in at this one, and out at that one
        d = at(t)
        f = turned(d, at(t + 0.01) - d)
        for m in (-1, 1):
            for h in range(6):
                w.part = "gate"
                w.plate(d * (R + 24 + 40 * h) + S2 * m * 150, f, d, (20, 14, 38), C if (h + k) % 2 else W.BLUE)
        for x in range(8):
            w.part = "banner"
            w.plate(d * (R + 262) + S2 * (x - 3.5) * 38, f, d, (36, 7, 50), (B, W.BLUE)[(x + k) % 2])
    for k in range(15):                                           # everybody who came, and there is a chair for each of them
        t = 0.05 + 0.085 * k
        m = -1 if k % 2 else 1
        d = at(t, m * 0.60)
        f = turned(d, at(t, 0) - d)
        s = np.cross(d, f)
        w.part = "person"
        person(w, d * (R + 4), d, f, (A, C, B)[k % 3], (C, B, A)[k % 3], ((2.6, 2.6), (2.2, 2.2), (0.6, 2.7))[k % 3], 0.66)
        if k % 3 == 0:
            c = d * (R + 4) - f * 84
            w.part = "tent"
            for x in (-1, 1):
                for y in (-1, 1):
                    w.plate(c + s * x * 42 + f * y * 34 + d * 46, s, d, (6, 6, 88), W.BLUE)
                w.plate(c + s * x * 23 + d * 101, W.unit(d + s * x * 0.55), f, (54, 7, 88), (C, B, A)[k // 3 % 3])
    d = at(-3.05, 0.0)                                            # the lorry it came on. It is a long way back now
    f = turned(d, S2)
    s = np.cross(d, f)
    c = d * (R + 6)
    w.part = "lorry"
    for i in range(5):
        w.plate(c + f * (i - 2) * 52 + d * 24, d, f, (66, 14, 49), W.BLUE if i % 2 else B)
    w.plate(c + f * 152 + d * 46, d, f, (64, 58, 46), C)
    w.plate(c + f * 174 + d * 58, f, s, (22, 6, 52), W.BLUE)
    for i in (-110, -70, 70, 152):
        for m in (-1, 1):
            w.plate(c + f * i + s * m * 32 + d * 10, s, f, (24, 10, 27), B)


def lake(w):
    n = 0
    SP = []
    for k in range(230):                                          # it cracks like this, when it dries. Always six sides, nearly
        z = 1 - 2 * (k + 0.5) / 230
        a = 2.399963 * k
        d = S2 * z + (UP * math.cos(a) + S1 * math.sin(a)) * math.sqrt(1 - z * z)
        SP.append(d)
    SP = np.array(SP)
    for k, d in enumerate(SP):
        g = SP @ d
        near = np.argsort(-g)[1:7]
        f = turned(d, SP[near[0]] - d)
        s = np.cross(d, f)
        y = math.asin(max(-1.0, min(1.0, d @ S2)))
        w.part = "salt"
        q = 27
        w.plate(d * (R - 8), d, f, (54, 9, 70), (W.BLUE, A, A, W.BLUE, A)[k % 5] if abs(y) > 0.30 else W.BLUE)
        if k % 2 == 0 and abs(y) > 0.4:
            w.sow(d * (R - 3), d, (W.BED, W.CLIMB, W.LEDGE)[k // 2 % 3])
        for j in near:
            if j < k:
                continue
            m = W.unit(d + SP[j])
            v = W.unit(np.cross(m, SP[j] - d))
            w.part = "crack"
            w.plate(m * (R + (1 if abs(m @ S2) < 0.26 else 7)), W.unit(m), v, (9, 13, 47), B if (j + k) % 3 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    car(w)
    course(w)
    dust(w)
    lake(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "person", "glass", "fan", "wheel", "strut", "fin", "fire", "engine", "body", "marker", "banner", "gate", "tent", "lorry", "dust", "crack", "salt", "core")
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
    "whole": look(at(0.10, 0.86, 940), at(0.0, 0.0, 580), 104, UP),
    "nose": look(at(1.24, 0.10, 610), at(0.2, 0.0, 570), 104, at(0.7)),
    "beside": look(at(0.62, 0.44, 610), at(-0.2, 0.0, 560), 104, at(0.2, 0.2)),
    "behind": look(at(-1.62, 0.14, 700), at(-0.5, 0.0, 600), 104, at(-1.0)),
    "over": look(at(-1.35, 0.30, 800), at(-0.1, 0.0, 590), 104, at(-0.6)),
    "far": look(-UP * 300 - S1 * 860 + S2 * 760, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Snails", "cytoplasm": ("Repairs", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Mass", 4), ("Dytiscus", "Charge", 4), ("Catfish", "Space", 4), ("WaterBug", "Time", 4), ("Sunbittern", "Mass", 4))]
HIVES = []
