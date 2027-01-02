"""A bridge made of grass rope, over a deep gorge, being made again by two villages who start from opposite sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "madeofgrass"
SEED = 4033
NAME = "We Do It Again Every Year"
DESCRIPTION = "It is made of grass, and it lasts about a year. So every summer both villages come down with their own piece of it, and meet in the middle, and throw the old one in the river."
ORIGIN = {
    "maker": "two villages, and what there is to make a bridge of",
    "today": "a bridge that is always new",
    "needs": "somebody willing to go first",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.62, 0.16, 0.77])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y                                                            # the gorge goes round the middle
S1, S2 = X, Z
RIM, LOW = 640.0, 462.0
EDGE = 0.30


def spot(a, lat, r=RIM):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


def wander(a):
    return 0.045 * math.sin(3 * a + 0.4) + 0.025 * math.sin(5 * a)


def cliffs(w):
    n = 54
    for z in (-1, 1):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            f = W.unit(np.cross(UP, spot(a, 0, 1.0)))
            for h in range(4):
                r = LOW + 24 + 44 * h
                lat = z * (0.215 + 0.026 * h) + wander(a)
                d = spot(a, lat, 1.0)
                up = turned(d, UP * z)
                w.part = "cliff"
                fall = (i % 18) == (4 if z > 0 else 13)
                w.plate(d * r + up * 7 * ((i * 5 + h * 3) % 3), W.unit(-up + d * 0.12), d, (math.tau * r / n * 0.95, 14, 42), A if fall else (B, W.BLUE, C, W.BLUE)[h] if (i + h) % 5 else W.BLUE)


def land_(w):
    def rise(d):
        a = math.atan2(d @ S2, d @ S1)
        lat = math.asin(max(-1.0, min(1.0, d @ UP)))
        return LOW if abs(lat - wander(a)) < 0.24 else RIM

    def paint(d, i, h):
        a = math.atan2(d @ S2, d @ S1)
        lat = math.asin(max(-1.0, min(1.0, d @ UP))) - wander(a)
        if abs(lat) < 0.24:
            return ("river", A if math.sin(17 * a + 30 * lat) > 0.1 else W.BLUE, abs(lat) > 0.14 and i % 3 == 0, 0)
        if abs(lat) < EDGE:
            return None
        k = int(abs(lat) * 9)                                     # steps, with potatoes on them
        return ("field", (B, W.BLUE, A, W.BLUE)[k % 4], (i * 2 + h) % 4 == 0, 0)
    ground(w, rise, 44, paint)


def rope(w, p, q, sag, n, th, hue, skip=lambda t: False):
    pts = []
    for i in range(n + 1):
        t = i / n
        c = p + (q - p) * t
        pts.append(c - W.unit(c) * sag * 4 * t * (1 - t))
    for i, (g, e) in enumerate(zip(pts, pts[1:])):
        if skip((i + 0.5) / n):
            continue
        v = W.unit(e - g)
        w.plate((g + e) / 2, turned(v, W.unit(g)), v, (th, th, np.linalg.norm(e - g) * 0.96), hue)
    return pts


def bridge(w, a, done):
    """You stand on it and tie it to the part that you are standing on."""
    p, q = spot(a, wander(a) - EDGE - 0.015, RIM + 14), spot(a, wander(a) + EDGE + 0.015, RIM + 14)
    d = spot(a, wander(a), 1.0)
    f = turned(d, np.cross(UP, d))
    gone = (lambda t: False) if done else (lambda t: 0.43 < t < 0.58)
    n = 16
    for m in range(4):
        w.part = "grass"
        rope(w, p + f * (m - 1.5) * 13, q + f * (m - 1.5) * 13, 74, n, 10, C if m % 2 else W.BLUE)
    for z in (-1, 1):
        w.part = "rail"
        rope(w, p + f * z * 44 + d * 62, q + f * z * 44 + d * 62, 78, n, 12, C)
    for i in range(n * 2 + 1):
        t = i / (2 * n)
        if gone(t):
            continue
        c = p + (q - p) * t - d * 74 * 4 * t * (1 - t)
        w.part = "mat"
        if i % 2:
            w.plate(c + d * 13, d, f, (np.linalg.norm(q - p) / n * 0.44, 5, 48), B)
        w.part = "lace"
        for z in (-1, 1):
            g0, g1 = c + f * z * 23 + d * 3, c + f * z * 42 + d * 56
            v = W.unit(g1 - g0)
            w.plate((g0 + g1) / 2, W.unit(q - p), W.unit(v + W.unit(q - p) * 0.35 * (-1) ** i), (5, 5, 50), W.BLUE)
    if done:
        return
    for z, t in ((1, 0.40), (-1, 0.61)):                          # nearly. Can you reach? No
        c = p + (q - p) * t - d * 74 * 4 * t * (1 - t) + d * 13
        w.part = "person"
        person(w, c, d, turned(d, (q - p) * z), (A, B)[z > 0], C, (1.7, 1.4), 0.80)
        c = p + (q - p) * (t - z * 0.13) - d * 74 * 4 * (t - z * 0.13) * (1 - t + z * 0.13) + d * 13
        person(w, c, d, turned(d, (q - p) * z), (B, A)[z > 0], W.BLUE, (1.3, 1.3), 0.80)


def old(w, a):
    """Thank you very much. And off it goes."""
    for z in (-1, 1):
        lat = wander(a) + z * 0.225
        d = spot(a, lat, 1.0)
        f = turned(d, np.cross(UP, d))
        g = turned(d, -UP * z)
        for m in (-1, 0, 1):
            w.part = "old"
            for j in range(4):
                w.plate(d * (RIM - 8 - 40 * j) + f * m * 17 + g * (30 + 5 * math.sin(2 * j + m)), g, W.unit(d + f * 0.15 * math.sin(j + m)), (11, 7, 38), C if (j + m) % 2 else W.BLUE)
    for k in range(13):
        b = a - 0.10 - 0.055 * k
        d = spot(b, wander(b) + 0.07 * math.sin(1.3 * k), 1.0)
        f = turned(d, np.cross(UP, d))
        w.part = "old"
        w.plate(d * (LOW + 14), d, W.unit(f + np.cross(d, f) * 0.7 * math.cos(1.3 * k)), (30, 8, 34), C if k % 2 else W.BLUE)


def carrying(w):
    """The big one takes everybody."""
    for z in (-1, 1):
        n = 26
        pts = []
        for k in range(n + 1):
            t = k / n
            a = z * 0.10 + 2.0 * t * z + 0.25 * math.sin(5 * t)
            lat = z * (EDGE + 0.075 + 0.36 * t + 0.05 * math.sin(9 * t))
            pts.append(spot(a, lat, 1.0))
        for k, (g, e) in enumerate(zip(pts, pts[1:])):
            d = W.unit(g + e)
            v = W.unit(e - g)
            w.part = "rope"
            w.plate(d * (RIM + 62), d, v, (19, 19, np.linalg.norm(e - g) * RIM * 0.98), C if k % 2 else A)
            w.part = "person"
            s = np.cross(d, v) * (-1) ** k
            person(w, d * (RIM + 5) + s * 33, d, -v, (B, A, W.BLUE)[k % 3], (C, B)[k % 2], (2.4 if s @ np.cross(-v, d) > 0 else 0.6, 2.4), 0.86)


def villages(w):
    for z in (-1, 1):
        for k in range(12):
            b = 2.399963 * k + (0.6 if z > 0 else 0)
            t = 0.17 + 0.115 * math.sqrt(k)
            d = W.unit(UP * z * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
            f = turned(d, S1)
            c = d * (RIM + 2)
            x, y = f, np.cross(d, f)
            K = 0.95 + 0.2 * (k % 3 == 0)
            for j in range(10):
                if j == 0:
                    continue
                e = math.tau * j / 10
                o = x * math.cos(e) + y * math.sin(e)
                w.part = "hut"
                w.plate(c + o * 35 * K + d * 21 * K, o, np.cross(d, o), (42 * K, 8, 22 * K), W.BLUE if j % 3 else B)
            for h, (r, hh) in enumerate(((42, 50), (25, 75), (9, 98))):
                m = (10, 7, 4)[h]
                for j in range(m):
                    e = math.tau * (j + 0.5) / m
                    o = x * math.cos(e) + y * math.sin(e)
                    w.part = "thatch"
                    w.plate(c + o * r * K + d * hh * K, W.unit(o + d * 0.85), np.cross(d, o), (29 * K, 7, math.tau * r * K / m * 0.88), C if h != 1 else A)


def all_(w):
    bridge(w, 0.0, False)
    old(w, math.pi - 0.2)
    carrying(w)
    villages(w)
    for a in (0.0,):                                              # and the stone ends, that are not made again
        for z in (-1, 1):
            d = spot(a, wander(a) + z * (EDGE + 0.05), 1.0)
            f = turned(d, np.cross(UP, d))
            for m in (-1, 1):
                for h in range(3):
                    w.part = "stone"
                    w.plate(d * (RIM + 22 + 36 * h) + f * m * 74, d, f, (52 - 7 * h, 34, 40 - 5 * h), W.BLUE if h % 2 else B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    all_(w)
    cliffs(w)
    land_(w)
    core(w)
    air.fill(w, "sheep", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="feather")
    land.first(w, "rope", "person", "rail", "mat", "grass", "lace", "old", "stone", "thatch", "hut", "cliff", "river", "field", "core")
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
    "whole": look(spot(0.55, 0.62, 1190), spot(0.2, 0.1, 200), 104, UP),
    "middle": look(spot(0.34, 0.10, 690), spot(-0.02, 0.0, 590), 104, spot(0.1, 0, 1.0)),
    "on": look(spot(0.0, -0.27, 690), spot(0.0, 0.16, 590), 104, spot(0, 0, 1.0)),
    "under": look(spot(-0.75, 0.02, 545), spot(-0.05, 0.0, 580), 106, spot(-0.4, 0, 1.0)),
    "carry": look(spot(0.75, 0.80, 850), spot(1.4, 0.55, 670), 104, spot(1.1, 0.7, 1.0)),
    "old": look(spot(3.6, 0.30, 790), spot(2.85, 0.0, 520), 104, spot(3.1, 0.2, 1.0)),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Frogs", "cytoplasm": ("Leaf", "streams"), "sky": "Somewhereelse"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrochelys", "Mass", 4), ("Triturus", "Charge", 4), ("Calopteryx", "Time", 4), ("Pipa", "Space", 4), ("Cygnus", "Mass", 4))]
HIVES = []
