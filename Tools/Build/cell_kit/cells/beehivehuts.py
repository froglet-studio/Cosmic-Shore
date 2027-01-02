"""A steep rock in the sea with six stone huts and six hundred steps.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "beehivehuts"
SEED = 3960
NAME = "He Wanted Somewhere Quiet"
DESCRIPTION = "A monks' island, a jagged rock with drystone beehive huts, stairs cut in the cliff, and puffins that are not quiet."
ORIGIN = {
    "maker": "six men who had had enough of everybody",
    "today": "a village with nobody next door to it",
    "needs": "ear plugs",
}
G0 = 456.0
H = W.frame([0.96, -0.18, 0.21], [0.20, 0.96, 0.18])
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


SIX = 6


def rise(d):
    q = math.atan2(d @ Y, d @ X)
    return 466 + 7 * math.sin(5 * q + 9 * (d @ Z)) + 5 * math.sin(3 * (d @ X) * 4)


def girth(z, a):
    """A very steep rock. It has two tops and a dip in the middle."""
    t = (z - 466) / 540
    r = 292 * (1 - t) ** 0.86 + 12
    if 0.50 < t < 0.60:
        r += 44
    return r * (1 + 0.13 * math.sin(3 * a + 1.3) + 0.09 * math.sin(7 * a + 5 * t) + 0.05 * math.sin(13 * a))


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def rock(w):
    m = 15
    for h in range(m):
        z = 466 + 36 * (h + 0.5)
        n = max(6, round(math.tau * girth(z, 0) / 46))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o, t = ring(a)
            r = girth(z, a)
            slope = (girth(z - 18, a) - girth(z + 18, a)) / 36
            w.part = "crag"
            w.plate(Z * z + o * r, W.unit(o + Z * slope + t * 0.3 * math.sin(4 * i + h)), W.unit(Z - o * slope), (math.tau * r / n * 0.96, 17, 36 * math.hypot(1, min(slope, 2.2)) * 0.95), (B, W.BLUE, B, W.BLUE, C)[(h + int(3 * math.sin(2 * a))) % 5])


def steps(w):
    """There are six hundred of these, and he has forgotten his hat."""
    n = 104
    for i in range(n):
        t = i / n
        a = 0.4 + 1.75 * math.tau * t
        z = 486 + 262 * t
        o, s = ring(a)
        r = girth(z, a)
        w.part = "step"
        w.plate(Z * z + o * (r + 26), Z, o, (math.tau * 1.75 * r / n * 0.90, 10, 48), A)
        if i in (18, 47, 80):
            w.part = "people"
            person(w, Z * (z + 6) + o * (r + 34), Z, s if i != 47 else -s, C, B, ((0.6, 0.6), (2.4, 0.4), (0.6, 1.8))[i // 30 % 3], 0.8)


def village(w):
    """Six huts, all the same, not facing each other."""
    z = 768
    for i in range(14):
        a = 0.62 * math.tau * i / 14 + 3.5
        o, s = ring(a)
        r = girth(752, a)
        w.part = "terrace"
        w.plate(Z * z + o * (r - 8), Z, s, (112, 13, 0.62 * math.tau * r / 14 * 0.94), W.BLUE if i % 2 else C)
    for k in range(SIX):
        a = 3.72 + 0.62 * k
        o, s = ring(a)
        c = Z * (z + 8) + o * (girth(752, a) + 2)
        for h in range(6):
            t = (h + 0.5) / 6
            r = 41 * math.cos(1.30 * t) ** 0.8
            n = max(5, round(math.tau * r / 23))
            for i in range(n):
                b = math.tau * (i + 0.5 * (h % 2)) / n
                e = o * math.cos(b) + s * math.sin(b)
                if h < 2 and e @ o > 0.86:
                    continue
                w.part = "hut"
                w.plate(c + e * r + Z * 78 * t, W.unit(e + Z * 0.9 * t), np.cross(Z, e), (13, 9, math.tau * r / n * 0.93), (C, W.BLUE)[(h + k) % 2])
        if k % 2 == 0:                                            # nobody is speaking. It is just as well
            w.part = "people"
            person(w, c + o * 62 + s * 10, Z, o, C, B, (2.95, 2.95), 0.78)


def puffins(w):
    """There were a few of them here already."""
    for i in range(86):
        a = 2.39996 * i
        z = 520 + 430 * ((i * 0.618) % 1)
        o, s = ring(a)
        c = Z * (z + 12) + o * (girth(z, a) + (62 if z < 745 else 30))
        f = W.unit(o + s * 0.8 * math.sin(i))
        if 745 < z < 860:
            continue
        w.part = "puffin"
        w.plate(c + Z * 14, f, Z, (16, 15, 25), A if i % 2 else B)
        w.plate(c + Z * 34, Z, f, (14, 13, 15), W.BLUE)
        w.plate(c + Z * 33 + f * 14, Z, f, (6, 10, 11), C)
        if i % 5 == 0:                                            # they are not good at it
            for g in (-1, 1):
                w.plate(c + Z * (17 + 7 * g) + np.cross(Z, f) * g * 19, W.unit(Z + np.cross(Z, f) * g * 0.5), np.cross(Z, f), (13, 4, 24), A if i % 2 else B)


def small(w):
    """And the other rock, which is full."""
    c, x, y = -Z, X, Y
    for h in range(8):
        z = 470 + 34 * (h + 0.5)
        r = 170 * (1 - h / 8.6) ** 0.8
        n = max(5, round(math.tau * r / 38))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            q = r * (1 + 0.16 * math.sin(3 * a + 2) + 0.08 * math.sin(8 * a))
            w.part = "crag"
            w.plate(c * z + e * q, W.unit(e + c * 0.6), np.cross(c, e), (38, 15, math.tau * r / n * 0.94), W.BLUE if h % 3 else B)
            w.part = "gannet"
            p = c * (z + 20) + e * (q + 13)
            w.plate(p, W.unit(c + e * 0.3), np.cross(c, e), (11, 13, 27), A)
            w.plate(p + c * 14 + np.cross(c, e) * 10, W.unit(c), np.cross(c, e), (7, 7, 15), C)


def boat(w):
    o, s = ring(0.15)
    d = W.unit(Z * 0.60 + o * 0.80)
    f = W.unit(s - d * (s @ d))
    g = np.cross(d, f)
    c = d * 490
    for i in range(7):
        r = (17, 25, 29, 29, 26, 19, 9)[i]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + f * (-72 + 24 * i) + g * z * r, W.unit(g * z - d * 0.5), f, (29, 6, 24), C)
        w.plate(c + f * (-72 + 24 * i) - d * 10, d, f, (2 * r - 10, 6, 23), W.BLUE)
    w.part = "people"
    person(w, c - d * 6, d, W.unit(-o - d * (-o @ d)), A, B, (2.8, 0.5), 0.8)


def sea(w):
    def paint(d, i, h):
        return ("sea", (A, W.BLUE, B, W.BLUE)[(i // 2 + 2 * h) % 4], abs(d @ Z) < 0.7 and (i + 3 * h) % 9 == 0, 0)
    ground(w, rise, 28, paint, Z)
    for k in range(3):                                            # the only way on is to jump at the right moment
        n = 26 + 6 * k
        for i in range(n):
            a = math.tau * i / n
            o, s = ring(a)
            t = 0.70 + 0.19 * k + 0.03 * math.sin(4 * a)
            d = W.unit(Z * math.cos(t) + o * math.sin(t))
            out = W.unit(o * math.cos(t) - Z * math.sin(t))
            for g, (x, y, nn) in enumerate(((-20, 13, d - out * -0.8), (4, 28, d - out * 0.5))):
                w.part = "wave"
                w.plate(d * (470 + y) + out * x, W.unit(nn), s, (30, 8, math.tau * 470 * math.sin(t) / n * 0.92), A if g else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    village(w)
    steps(w)
    rock(w)
    puffins(w)
    small(w)
    boat(w)
    sea(w)
    core(w)
    air.fill(w, "mushroom", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "people", "step", "hut", "terrace", "puffin", "gannet", "boat", "crag", "wave", "sea", "core")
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
    "whole": look(Z * 760 + X * 760 - Y * 330, Z * 640, 106, Z),
    "huts": look(Z * 900 + ring(4.9)[0] * 420, Z * 790 + ring(4.9)[0] * 120, 104, Z),
    "steps": look(Z * 640 + ring(0.6)[0] * 480 + ring(0.6)[1] * -160, Z * 700 + ring(0.9)[0] * 120, 106, Z),
    "top": look(Z * 1140 + X * 160, Z * 640 + Y * 60, 108, Y),
    "full": look(-Z * 800 + X * 430, -Z * 610, 102, -Z),
    "far": look(X * 960 - Y * 420 + Z * 180, Z * 160, 108, Z),
}
PARTS = {"nucleus": "Village", "membrane": "Hundredstrokes", "cytoplasm": ("Guidinglight", "clumps"), "sky": "Backintheday"}
FLORA = [
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chiton", "Charge", 4), ("Hymenocera", "Time", 4), ("Tiger", "Mass", 2), ("Tursiops", "Space", 2), ("Murex", "Space", 4))]
HIVES = []
