"""A tug of war with a rope that goes the whole way round the world, over a muddy river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thehandkerchief"
SEED = 4003
NAME = "There Is a Handkerchief in the Middle"
DESCRIPTION = "Two villages have got hold of one rope, and they have been pulling since dinner time. The handkerchief has not moved. The rope goes all the way round and joins up at the back, and somebody ought to go and look."
ORIGIN = {
    "maker": "two villages that have never got on",
    "today": "a rope, a river, and an argument about a pig",
    "needs": "somebody to walk round to the back",
}
G0 = 456.0
H = W.frame([0.86, 0.36, 0.36], [-0.30, 0.55, 0.78])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def river(d):
    """How far from the middle of the water: it only comes round this side."""
    if d @ X < -0.25:
        return 9.0
    z = d @ Z
    return abs(d @ Y - 0.10 * math.sin(4 * z)) - 0.13 - 0.05 * z * z


def rise(d):
    q = river(d)
    if q < 0:
        return 452.0
    return 466 + 14 * smooth(0.12, 0.6, abs(d @ Z)) + 5 * math.sin(6 * (d @ Z) + 1) * math.sin(5 * (d @ Y))


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fields(w):
    def paint(d, i, h):
        q = river(d)
        if q < 0:
            return ("water", W.BLUE if (i + h) % 3 else A, False, 0)
        if q < 0.07:
            return ("mud", C, (i + h) % 4 == 0, 0)
        if abs(d @ Z) < 0.19:
            return ("mud", C if (i * 2 + h) % 5 else W.BLUE, False, 0)
        k = (int(3 * math.atan2(d @ Y, d @ X) + 20) + int(3 * (d @ Z) + 9)) % 3
        return ("field", (A if h % 2 else W.BLUE, W.BLUE, B)[k], (i + 2 * h) % 5 == 0, 0)
    ground(w, rise, 34, paint)


ROPE = 580.0


def on(a):
    return X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)


def rope(w):
    n = 116
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o, v = on(a)
        r = ROPE - 9 * math.cos(a) ** 8 * (math.cos(a) > 0)
        w.part = "rope"
        w.plate(o * r, W.unit(o + Z * 0.8), v, (24, 24, math.tau * r / n * 0.97), A)
    o, v = on(0.0)
    w.part = "handkerchief"
    for j in range(3):
        w.plate(o * (ROPE - 30 - 26 * j) + v * 5 * math.sin(1.6 * j), W.unit(v + o * 0.2 * (j - 1)), Z, (26, 6, 84 - 22 * j), C)


def teams(w):
    """The big one at the back is called Tiny. There is one at each end, and they have their backs to each other."""
    for z in (-1, 1):
        m = 17
        for i in range(m):
            a = z * (0.33 + (math.pi - 0.33 - 0.13) * i / (m - 1))
            o, v = on(a)
            v = v * -z                                            # they look at the handkerchief
            side = (-1, 1)[i % 2]
            K = 2.0 if i == m - 1 else 1.62 + 0.1 * math.sin(2.1 * i)
            u = W.unit(o - v * (0.52 + 0.10 * math.sin(1.7 * i)))
            foot = o * (rise(o) + 9) + v * 38 * K + Z * side * 44
            f = W.unit(v - u * (v @ u))
            w.part = "team"
            hue = C if z > 0 else B
            person(w, foot, u, f, hue, W.BLUE if i % 3 else (A), (1.75, 1.75), K)
            w.part = "heel"
            w.plate(foot + v * 40 - o * 1, W.unit(o * 0.5 + v), Z, (30, 11, 52), B if z > 0 else C)


def village(w):
    for z in (-1, 1):
        u0 = W.unit(Y * z * 0.52 + Z * 0.80 + X * 0.22)
        for k, (p, q, K) in enumerate(((0, 0, 1.25), (0.25, 0.10, 1.0), (-0.24, 0.12, 1.05), (0.10, -0.24, 0.95), (-0.12, 0.30, 1.0), (0.32, -0.16, 0.9))):
            e, g = W.tangent_pair(u0)
            d = W.unit(u0 + e * p + g * q)
            if river(d) < 0.09 or abs(d @ Z) < 0.24:
                continue
            c = d * (rise(d) + 9)
            f = turned(d, e * math.cos(k) + g * math.sin(k))
            cottage(w, c, d, f, K * 1.12, W.BLUE, C if z > 0 else B)
            if k == 0:                                            # the church, which has not taken sides
                t = c + f * 74
                w.part = "church"
                for j in range(4):
                    b = math.tau * j / 4
                    o = f * math.cos(b) + np.cross(d, f) * math.sin(b)
                    w.plate(t + o * 24 + d * 62, o, d, (45, 7, 124), W.BLUE)
                    w.plate(t + o * 15 + d * 160, W.unit(o + d * 0.32), d, (32, 7, 74), C if z > 0 else B)
        for k in range(16):
            a = 2.39996 * k + z
            b = 0.35 + 0.035 * k
            e, g = W.tangent_pair(u0)
            d = W.unit(u0 * math.cos(b) + (e * math.cos(a) + g * math.sin(a)) * math.sin(b))
            if river(d) < 0.09 or abs(d @ Z) < 0.27:
                continue
            round_tree(w, d * (rise(d) + 6), d, 0.85 + 0.1 * (k % 3), A if k % 2 else B)


def fete(w):
    """There is a tent with cakes. That is really why they came."""
    for k in range(5):
        a = math.tau * k / 5 + 0.5
        d = W.unit(-Z * 0.86 + (X * math.cos(a) + Y * math.sin(a)) * 0.50)
        if river(d) < 0.10:
            continue
        f = turned(d, X)
        s = np.cross(d, f)
        c = d * (rise(d) + 7)
        for i in range(8):
            b = math.tau * (i + 0.5) / 8
            o = f * math.cos(b) + s * math.sin(b)
            w.part = "tent"
            w.plate(c + o * 58 + d * 28, o, d, (45, 6, 52), W.BLUE if i % 2 else (A, C, B)[k % 3])
            w.plate(c + o * 32 + d * 78, W.unit(o + d * 0.9), W.unit(d - o * 0.9), (31, 6, 72), (A, C, B)[k % 3] if i % 2 else W.BLUE)
        w.part = "flag"
        w.plate(c + d * 128, f, d, (6, 6, 58), W.BLUE)
        w.plate(c + d * 144 + f * 24, s, f, (24, 4, 42), C)


def crowd(w):
    """One has gone in already. It is only up to there."""
    for z in (-1, 1):
        for i in range(18):
            a = 0.42 + 5.45 * (i + 0.5) / 18
            o, v = on(a)
            d = W.unit(o + Z * z * (0.40 + 0.045 * (i % 2)))
            if river(d) < 0.03:
                continue
            w.part = "crowd"
            person(w, d * (rise(d) + 8), d, W.unit(o - d * (o @ d) - Z * z * 0.2), (C if a < math.pi else B) if i % 4 else A, W.BLUE, (0.4 + 2.3 * (i % 3 == 0), 0.4 + 2.3 * (i % 3 != 1)), 0.92)
    d = W.unit(X + Y * 0.05 + Z * 0.12)
    w.part = "wet"
    person(w, d * 432, d, turned(d, -Z), C, B, (2.6, 2.6), 1.15)
    e, g = W.tangent_pair(d)
    for i in range(9):
        b = math.tau * i / 9
        o = e * math.cos(b) + g * math.sin(b)
        w.plate(d * 478 + o * 44, W.unit(o - d * 0.3), W.unit(d + o * 0.4), (15, 5, 38), W.BLUE if i % 2 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    teams(w)
    rope(w)
    crowd(w)
    village(w)
    fete(w)
    fields(w)
    core(w)
    air.fill(w, "boot", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "handkerchief", "wet", "rope", "team", "heel", "flag", "crowd", "church", "roof", "house", "tent", "leaf", "trunk", "mud", "water", "field", "core")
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
    "whole": look(X * 880 + Z * 640 + Y * 330, X * 60, 106, Z),
    "middle": look(X * 730 + Z * 330 - Y * 40, X * 530, 104, X),
    "team": look(on(0.50)[0] * 760 + Z * 290, on(1.05)[0] * 540, 104, on(0.7)[0]),
    "back": look(-X * 800 + Z * 300 + Y * 60, -X * 520, 100, -X),
    "village": look((Y * 0.40 + Z * 0.80 + X * 0.55) * 740, (Y * 0.52 + Z * 0.80 + X * 0.12) * 540, 102, W.unit(Y * 0.5 + Z * 0.8)),
    "far": look(Y * 1010 - Z * 430 + X * 260, Y * 0, 108, X),
}
PARTS = {"nucleus": "Chairs", "membrane": "Antcity", "cytoplasm": ("Splashing", "streams"), "sky": "Nightfishers"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Podiceps", "Charge", 4), ("Macrochelys", "Time", 4), ("Carassius", "Space", 4), ("Sturgeon", "Mass", 4), ("Cygnus", "Space", 4))]
HIVES = []
