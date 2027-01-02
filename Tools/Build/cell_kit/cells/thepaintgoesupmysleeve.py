"""A wooden bridge right up under the roof of a very long hall, with one man on it, and above him a ceiling full of giants that he has nearly finished.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thepaintgoesupmysleeve"
SEED = 4363
NAME = "He Has Been Up There Since Tuesday Four Years Ago"
DESCRIPTION = "He said that he was not a painter, he did statues, and they said yes, but could you do the ceiling. So he built a bridge that stands on nothing but some holes in the wall, and climbed up, and he has been standing there with his head bent back ever since. It drips. It goes in his beard and up his sleeve. He has done three hundred people up there, and they are all enormous, and nobody down here has been told which of them are cross with him about it. There are arms and legs hanging over the edges. In the very middle two hands are reaching out for each other, and there is a gap as wide as one finger, and he has left it. He writes letters home about his neck. Down on the floor somebody important is shouting when will it be finished, and he is shouting back, when I have finished it."
ORIGIN = {
    "maker": "a man who said that he did statues",
    "today": "a bridge that stands on six holes in the wall",
    "needs": "one finger, to reach a tiny bit further",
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


WIDE, LONG, SPRING, TOPS = 142.0, 268.0, 262.0, 128.0


def rise(d):
    return table(d, 318, 1.06)


def vault(q, z, down=0.0):
    """on the ceiling: q from 0 on one wall to pi on the other, z along the hall. Down is how far under it"""
    n = W.unit(F * math.cos(q) / WIDE + UP * math.sin(q) / TOPS)
    return G(WIDE * math.cos(q), SPRING + TOPS * math.sin(q), z) - n * down, n


def ceiling(w):
    n, m = 11, 14
    for i in range(n):
        q = math.pi * (i + 0.5) / n
        long = np.linalg.norm(vault(q + 0.05, 0)[0] - vault(q - 0.05, 0)[0]) * 10 * math.pi / n
        for j in range(m):
            z = -LONG + 2 * LONG * (j + 0.5) / m
            p, o = vault(q, z)
            bare = j >= m - 2 and (i + j) % 3                     # that he has nearly finished
            w.part = "plaster"
            w.plate(p, o, S, (long * 0.95, 8, 2 * LONG / m * 0.95), W.BLUE if bare else A if (i in (4, 5, 6)) or (j // 2 + i // 2) % 3 else B)
    w.part = "rib"
    for j in range(8):
        z = -LONG + 2 * LONG * j / 7
        for i in range(n):
            p, _ = vault(math.pi * i / n + 0.02, z, 11)
            q, _ = vault(math.pi * (i + 1) / n - 0.02, z, 11)
            stick(w, p, q, 12, 9, C)


def giants(w):
    # with arms and legs hanging over the edges
    k = 0
    for j in range(6):
        for g in (-1, 1):
            for r in range(2):
                k += 1
                q = math.pi / 2 + g * (0.95 if r == 0 else 0.48)
                z = -LONG + 2 * LONG * (j + 0.5) / 7 + 12 * r
                if r == 1 and j in (2, 3):
                    continue
                p, o = vault(q, z, 25)
                a = 2.1 * k if r else 0.25 * math.sin(3 * k)
                t = np.cross(S, o)
                up = W.unit((t * math.cos(a) * (1 if t @ UP > 0 else -1)) + S * math.sin(a))
                person(w, p - up * 30, up, -o, (C, B, C)[k % 3], (W.BLUE, C, B)[(k // 2) % 3], ((2.6, 1.0), (1.4, 2.4), (0.6, 2.9))[k % 3], 0.78)
    for g in (-1, 1):                                             # and there is a gap as wide as one finger
        p, o = vault(math.pi / 2, -22, 26)
        v = W.unit(S * -g + F * 0.10 * g)
        s = np.cross(o, v)
        hue = C if g > 0 else B
        w.part = "hand"
        w.plate(p - v * 40, o, v, (24, 11, 28), hue)
        for i in range(4):
            w.plate(p - v * (12 if i == 1 else 17) + s * (8.4 * i - 12.6) - o * (0 if i == 1 else 5), W.unit(o + v * (0 if i == 1 else 0.4)), v, (7, 7, 22 if i == 1 else 15), hue)
        w.plate(p - v * 32 + s * 18 * g, o, W.unit(v + s * g * 0.8), (8, 8, 20), hue)
        w.part = "limb"
        for i in range(3):
            w.plate(p - v * (70 + 31 * i), o, v, (22 + 4 * i, 14, 29), hue if i else W.BLUE)


def bridge(w):
    # that stands on nothing but some holes in the wall
    for m in (0, 1):
        z = 62 + 44 * m
        w.part = "truss"
        for g in (-1, 1):
            a, b, c = G(134 * g, SPRING - 46, z), G(92 * g, SPRING + 6, z), G(40 * g, SPRING + 28, z)
            stick(w, a, b, 9, 9, C)
            stick(w, b, c, 9, 9, C)
            stick(w, G(134 * g, SPRING - 10, z), b, 7, 7, C)
        stick(w, G(-38, SPRING + 28, z), G(38, SPRING + 28, z), 9, 9, C)
    w.part = "step"
    for k in range(-5, 6):
        y = SPRING + 40 - (0 if abs(k) < 3 else 18 * (abs(k) - 2))
        w.plate(G(22 * k, y, 84), UP, F, (62, 6, 21), W.BLUE if k % 2 else C)
    c = G(4, SPRING + 43, 84)
    person(w, c, W.unit(UP + S * 0.14), -S, B, W.BLUE, (2.8, 1.8), 0.66)
    w.part = "pot"
    for k, hue in enumerate((A, C, B)):
        hoop(w, c + F * (-34 + 14 * k) + S * 20 + UP * 7, UP, F, 5, 5, 12, 3.4, (hue,))
    w.part = "drip"
    for k in range(18):
        w.plate(G(26 * math.sin(2.4 * k), 30 + 13 * k, 84 + 24 * math.cos(1.7 * k)), F, UP, (3.4, 3.4, 9), (A, C, B)[k % 3])


def walls(w):
    for g in (-1, 1):
        for j in range(12):
            z = -LONG + 2 * LONG * (j + 0.5) / 12
            wide = 2 * LONG / 12
            for h in range(5):
                y = 28 + 52 * h
                w.part = "wall"
                if h in (3,) and j % 2:
                    w.part = "pane"
                    w.plate(G(WIDE * g, y, z), F, UP, (24, 5, 46), W.BLUE)
                    continue
                w.plate(G(WIDE * g, y, z), F, S, (50, 9, wide * 0.96), B if h % 2 == 0 else (C if j % 2 else W.BLUE))
            w.part = "curtain"
            w.plate(G((WIDE - 9) * g, 28, z), F, S, (40, 4, wide * 0.7), C if j % 2 else A)


def below(w):
    # when will it be finished
    w.part = "tile"
    for i in range(6):
        for j in range(11):
            w.plate(G(-115 + 46 * i, 3, -245 + 49 * j), UP, F, (43, 6, 46), W.BLUE if (i + j) % 2 else A)
    person(w, G(12, 7, -40), W.unit(UP - S * 0.18), S, C, W.BLUE, (2.8, 2.2), 0.92)
    for k in range(8):
        person(w, G(-84 + 24 * k, 7, -120 + 18 * (k % 2)), UP, S, (C, B)[k % 2], C, (0.5, 0.5) if k % 3 else (2.4, 0.5), 0.62)


def town(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.74)

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 9 == 4:                                            # he did one of these as well
            c = d * (rise(d) + 3)
            w.part = "house"
            hoop(w, c + d * 34, d, f, 46, 10, 62, 8, (W.BLUE, B))
            w.part = "roof"
            for h in range(3):
                q = 0.26 + 0.42 * h
                hoop(w, c + d * (66 + 60 * math.sin(q)), d, f, 50 * math.cos(q), 10 - 2 * h, 26, 8, (C,), 1.2 * math.sin(q))
        else:
            home(w, d, f, (W.BLUE, C, B)[k % 3], C, 0.95, 1 + k % 3, A)
    spread(w, 132, clear, put)


def land_(w):
    def paint(d, i, h):
        return ("land", (B if h % 3 else A) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0 and d @ UP < 0.8, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    giants(w)
    bridge(w)
    below(w)
    ceiling(w)
    walls(w)
    town(w)
    land_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giants(w)
    bridge(w)
    below(w)
    ceiling(w)
    walls(w)
    town(w)
    land_(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "hand", "hat", "head", "arm", "man", "limb", "pot", "drip", "step", "truss", "rib", "plaster", "pane", "curtain", "wall", "tile", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 920 + S * 520 + UP * 780, UP * 620, 104, UP),
    "in": look(G(20, 120, -290), G(0, 250, 40), 108, UP),
    "up": look(G(-30, 170, -150), G(0, 390, -10), 108, UP),
    "hands": look(G(44, SPRING + 40, -70), G(-8, SPRING + 116, -18), 104, UP),
    "him": look(G(-20, SPRING + 78, 190), G(6, SPRING + 74, 60), 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 440, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Swings", "membrane": "Heiscomingdown", "cytoplasm": ("Matinee", "layers"), "sky": "Scenery"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("TreeFrog", "Mass", 4), ("Triops", "Space", 4), ("Cygnus", "Time", 4), ("Theraphosa", "Charge", 4), ("Gharial", "Time", 2))]
HIVES = []
