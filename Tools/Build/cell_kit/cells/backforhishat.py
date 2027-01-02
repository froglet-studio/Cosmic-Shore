"""A tightrope walker with a long pole on a wire between two towers, with a crowd looking up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "backforhishat"
SEED = 4075
NAME = "He Has Gone Back for His Hat"
DESCRIPTION = "He was nearly there. Everybody had started to breathe again, and then he put a hand up to his head."
ORIGIN = {
    "maker": "two towers, and somebody with a rope and no sense",
    "today": "one person, one pole, and a very long way down",
    "needs": "a hat, which is still at the other end",
}
G0 = 456.0
H = W.frame([0.19, 0.93, 0.32], [0.90, 0.05, 0.43])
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


UP = Y                                                            # the wire goes over the top, along S1
S1, S2 = X, Z
R = 458.0
LEAN, HIGH = 0.60, 1010.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def end(m):
    return (UP * math.cos(LEAN) + S1 * m * math.sin(LEAN)) * HIGH


def wire(q):
    p = end(-1) * (1 - q) + end(1) * q
    return p - UP * 46 * 4 * q * (1 - q)


def rope(w, p, q, th, hue, n, part="wire"):
    v = W.unit(q - p)
    L = np.linalg.norm(q - p)
    for i in range(n):
        w.part = part
        w.plate(p + v * L * (i + 0.5) / n, W.unit(np.cross(v, S2 + UP * 0.1)), v, (th, th, L / n * 0.95), hue if i % 5 else W.BLUE)


def tower(w, m):
    d = W.unit(end(m))
    f = turned(d, UP)
    s = np.cross(d, f)
    n = 12
    H = (HIGH - 34 - R) / n
    for h in range(n):
        r = 50 - 1.4 * h
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = f * math.cos(g) + s * math.sin(g)
            if h in (4, 8) and j % 2 == 0:
                w.part = "window"
                w.plate(d * (R + H * (h + 0.5)) + o * (r - 3), o, d, (18, 5, H * 0.6), A)
                continue
            w.part = "tower"
            w.plate(d * (R + H * (h + 0.5)) + o * r, o, d, (math.tau * r / 8 * 0.88, 9, H * 0.94), (C if h % 4 == 3 else W.BLUE) if m > 0 else (B if h % 4 != 3 else W.BLUE))
        if h % 4 == 3:
            for j in range(8):
                g = math.tau * (j + 0.5) / 8
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "ledge"
                w.plate(d * (R + H * (h + 1)) + o * (r + 9), d, np.cross(d, o), (18, 7, math.tau * r / 8), C if m < 0 else B)
    w.part = "ledge"
    w.plate(d * (HIGH - 26), d, f, (96, 10, 96), W.BLUE)
    c = d * (HIGH - 20)
    if m < 0:                                                     # there it is
        x = c + s * 26 - f * 14
        w.part = "hat"
        w.plate(x + d * 4, d, f, (36, 5, 36), C)
        for j in range(6):
            o = f * math.cos(math.tau * j / 6) + s * math.sin(math.tau * j / 6)
            w.plate(x + d * 17 + o * 10, o, d, (11, 4, 20), C if j % 3 else A)
        w.part = "person"
        person(w, c - s * 24 - f * 16, d, W.unit(f + s * 0.4), A, B, (2.8, 1.6), 0.8)
    else:                                                         # with a towel, and a cup of tea, and now this
        w.part = "person"
        person(w, c - s * 20 - f * 16, d, f, B, C, (2.7, 2.7), 0.8)
        person(w, c + s * 24 - f * 22, d, f, A, C, (2.2, 0.6), 0.8)


def walker(w):
    q = 0.60
    p = wire(q)
    v = W.unit(wire(q + 0.01) - p)
    f = -v                                                        # going back
    u = W.unit(UP - v * (UP @ v))
    s = np.cross(u, f)
    K = 1.5
    w.part = "walker"
    w.plate(p + f * 13 * K + u * 24 * K, f, W.unit(u - f * 0.32), (12 * K, 14 * K, 48 * K), W.BLUE)
    w.plate(p - f * 12 * K + u * 24 * K, f, W.unit(u + f * 0.36), (12 * K, 14 * K, 48 * K), W.BLUE)
    for m in (-1, 1):
        w.plate(p + f * m * 19 * K + u * 4, u, f, (8 * K, 6, 21 * K), C)
        w.plate(p + s * m * 21 * K + u * 60 * K + f * 7 * K, f, W.unit(s * m * 0.8 - u * 0.8 + f * 0.5), (10 * K, 10 * K, 34 * K), C)
    w.plate(p + u * 66 * K, f, u, (30 * K, 17 * K, 38 * K), C)
    w.plate(p + u * 67 * K + f * 10 * K, f, u, (9 * K, 5 * K, 34 * K), A)
    w.plate(p + u * 98 * K, f, u, (18 * K, 18 * K, 20 * K), W.BLUE)
    w.plate(p + u * 111 * K, u, f, (19 * K, 6 * K, 19 * K), B)
    w.part = "pole"
    for i in range(-6, 7):                                        # it bends at the ends, and that is what holds him up
        x = 34 * i
        w.plate(p + u * (47 * K - 0.0016 * x * x) + f * 21 * K + s * x, f, W.unit(s - u * 0.0032 * x), (8, 8, 32), A if i % 3 else W.BLUE)


def wires(w):
    n = 40
    for i in range(n):
        a, b = wire(i / n), wire((i + 1) / n)
        v = W.unit(b - a)
        w.part = "wire"
        w.plate((a + b) / 2, W.unit(np.cross(v, S2)), v, (8, 8, np.linalg.norm(b - a) * 0.95), C)
    for i, q in enumerate((0.16, 0.32, 0.48, 0.74, 0.88)):        # people on the ends of these, holding very still
        for m in (-1, 1):
            p = wire(q)
            d = W.unit(W.unit(p) + S2 * m * 0.46)
            rope(w, p + S2 * m * 8, d * (R + 62), 5, B if i % 2 else W.BLUE, 13)
            f = turned(d, p - d * (p @ d))
            for j in range(2):
                e = W.unit(d - f * 0.06 * j)
                w.part = "person"
                person(w, e * (R + 5), e, turned(e, p), (A, B)[j], C, (1.9, 1.9), 0.92)
    for j in range(5):                                            # they do not see what the fuss is about
        q = 0.80 + 0.022 * j
        p = wire(q)
        v = W.unit(wire(q + 0.01) - p)
        u = W.unit(UP - v * (UP @ v))
        w.part = "bird"
        w.plate(p + u * 17, S2, W.unit(u + S2 * 0.3), (13, 12, 25), W.BLUE)
        w.plate(p + u * 33 + S2 * 6, u, S2, (10, 10, 12), A)
        w.plate(p + u * 33 + S2 * 15, u, S2, (4, 4, 9), C)


def crowd(w):
    k = 0
    for r in range(6):
        a = 0.10 + 0.068 * r
        n = round(math.tau * math.sin(a) * R / 47)
        for j in range(n):
            b = math.tau * (j + 0.5 * (r % 2)) / n
            d = at(a, b)
            k += 1
            if (k * 7) % 11 == 0 or np.linalg.norm(d - W.unit(end(1))) < 0.2 or np.linalg.norm(d - W.unit(end(-1))) < 0.2:
                continue
            f = turned(d, around(b + math.pi) if r else S1)
            s = np.cross(d, f)
            c = d * (R + 5)
            hue = (B, W.BLUE, A)[k % 3]
            K = 0.86
            w.part = "crowd"                                      # their faces are the bit that you can see from up there
            for m in (-1, 1):
                w.plate(c + s * m * 7 * K + d * 19 * K, f, d, (11 * K, 12 * K, 36 * K), W.BLUE)
                w.plate(c + s * m * 20 * K + d * (76 if k % 4 == 0 else 52) * K + f * 4, f, W.unit(d * (1 if k % 4 == 0 else -1) + s * m * 0.35), (9 * K, 9 * K, 36 * K), hue)
            w.plate(c + d * 56 * K, f, d, (28 * K, 17 * K, 36 * K), hue)
            w.plate(c + d * 87 * K, d, f, (22 * K, 14 * K, 24 * K), C)


def town(w):
    for r, a in enumerate((0.95, 1.24, 1.54, 1.86, 2.18, 2.5)):
        n = round(17 * math.sin(a))
        for k in range(n):
            b = math.tau * (k + 0.5 * (r % 2)) / n + 0.1
            d = at(a, b)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 3)
            H = 66 + 26 * ((k * 5 + r) % 3)
            hue = (B, A, W.BLUE, C)[(k * 3 + r) % 4]
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 38 + d * H / 2, f, s, (H, 7, 108), hue)
                w.plate(c + s * m * 53 + d * H / 2, s, f, (H, 7, 68), hue)
                w.part = "roof"
                w.plate(c + f * m * 23 + d * (H + 19), W.unit(d + f * m * 0.9), s, (62, 7, 122), C if hue != C else W.BLUE)
            for x in range(3):
                w.part = "window"
                w.plate(c + f * 45 + s * (x - 1) * 33 + d * H * 0.6, f, d, (17, 5, 26), A if hue != A else C)


def square(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.80:
            return ("square", W.BLUE if (i + h) % 2 else B, False, 0)
        return ("street", W.BLUE if (i + h) % 4 else A, (i * 5 + h) % 6 == 0, 0)
    ground(w, lambda d: R, 40, paint)


def towers(w):
    tower(w, 1)
    tower(w, -1)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walker(w)
    wires(w)
    towers(w)
    crowd(w)
    town(w)
    square(w)
    core(w)
    air.fill(w, "hat", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="ladder")
    land.first(w, "walker", "pole", "person", "hat", "bird", "wire", "crowd", "ledge", "window", "tower", "roof", "house", "square", "street", "core")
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
    "whole": look(UP * 960 + S2 * 700, UP * 620, 104, UP),
    "wire": look(end(1) * 1.075 + S1 * -40, wire(0.42), 104, UP),
    "walker": look(wire(0.60) + S2 * 190 + UP * 60 - S1 * 40, wire(0.60) + UP * 80, 104, UP),
    "under": look(at(0.06, 1.6, 575), wire(0.60), 104, S2),
    "crowd": look(wire(0.52) + UP * 140 + S2 * 40, UP * 460 + S1 * 40, 104, S1),
    "far": look(S1 * 860 - S2 * 720 + UP * 120, UP * 320, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Itgoesonlikethat", "cytoplasm": ("Commuters", "even"), "sky": "Brisk"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Mass", 4), ("StarMole", "Charge", 4), ("Pseudobiceros", "Space", 4), ("Caligo", "Time", 4), ("Bathypterois", "Time", 4))]
HIVES = []
