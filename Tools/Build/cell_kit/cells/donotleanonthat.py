"""A village of potters, with ten thousand pots put out to dry on every step and wall and roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotleanonthat"
SEED = 4030
NAME = "Do Not Lean on That"
DESCRIPTION = "Ten thousand pots, put out to dry in the sun on every step and every wall and every roof. There is a goat."
ORIGIN = {
    "maker": "a hill made of the right sort of mud",
    "today": "ten thousand pots, and the whole of the summer to dry them in",
    "needs": "somebody to catch the goat",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.35], [0.70, 0.22, 0.68])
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


UP = Y
S1, S2 = X, Z
R = 470.0


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def pot(w, c, u, f, K, hue, kind=0):
    s = np.cross(u, f)
    w.part = "pot"
    if kind == 0:                                                 # water
        w.plate(c + u * 14 * K, W.unit(f + s), u, (30 * K, 30 * K, 27 * K), hue)
        w.plate(c + u * 33 * K, f, u, (15 * K, 15 * K, 9 * K), hue)
        w.plate(c + u * 41 * K, u, f, (24 * K, 6 * K, 24 * K), W.BLUE)
    elif kind == 1:                                               # oil
        w.plate(c + u * 20 * K, f, u, (23 * K, 23 * K, 38 * K), hue)
        w.plate(c + u * 47 * K, W.unit(f + s), u, (11 * K, 11 * K, 14 * K), W.BLUE)
        w.plate(c + u * 34 * K + s * 16 * K, f, u, (6 * K, 6 * K, 23 * K), hue)
    else:                                                         # something for the wedding
        w.plate(c + u * 6 * K, u, f, (18 * K, 11 * K, 18 * K), W.BLUE)
        w.plate(c + u * 20 * K, u, f, (34 * K, 14 * K, 34 * K), hue)


def racks(w):
    """Both sides of the street, all the way round. It has only ever gone wrong twice."""
    n = 46
    for z in (-1, 1):
        for i in range(n):
            a = math.tau * (i + 0.25 * z) / n
            d = spot(a, z * 0.135)
            f = turned(d, spot(a + 0.05, z * 0.135) - d)
            s = np.cross(d, f)
            s = s if s @ UP * z > 0 else -s
            gap = (i * z) % 23 == 7
            c = d * (R + 3)
            if gap:
                continue
            for h in range(4):
                q = c + d * (58 * h + 4) + s * 24 * h
                w.part = "shelf"
                w.plate(q, d, f, (54, 7, 62), W.BLUE)
                for m in (-1, 1):
                    k = (i * 5 + h * 3 + (m > 0) * 2) % 11
                    pot(w, q + d * 4 + f * m * 16, d, f, 0.88, (C, B, C, A, B, C, C, B, A, C, B)[(i // 3 + h) % 11], (0, 1, 0, 2)[(i // 4 + h) % 4])
            if i % 2:
                w.part = "post"
                bar(w, c + s * 40 + f * 34, c + d * 226 + s * 134 + f * 34, 4, 8, W.BLUE)


def kilns(w):
    for z in (-1, 1):
        for k in range(5 if z > 0 else 6):
            a = math.tau * k / (5 if z > 0 else 6) + 0.3 * z
            d = spot(a, z * 0.86)
            f = turned(d, -UP * z)
            s = np.cross(d, f)
            c = d * (R - 4)
            w.part = "kiln"
            K = 1.0 + 0.16 * (k % 2)
            m = 13
            for h, (r0, r1) in enumerate(((58, 64), (64, 56), (56, 36), (36, 19))):
                for j in range(m):
                    if h == 0 and j == 0:
                        continue                                  # do not open it. She said do not open it
                    b = math.tau * j / m
                    o = f * math.cos(b) + s * math.sin(b)
                    x = (r0 + r1) / 2 * K
                    v = W.unit(d * 40 * K + o * (r1 - r0) * K)
                    w.plate(c + d * (20 + 40 * h) * K + o * x, W.unit(np.cross(v, np.cross(d, o))) * (1 if W.unit(np.cross(v, np.cross(d, o))) @ o > 0 else -1), np.cross(d, o), (39 * K, 9, math.tau * min(r0, r1) * K / m * 0.95), C if h % 2 else B)
            w.part = "fire"
            w.plate(c + d * 20 * K + f * 36 * K, f, d, (24, 14, 32), A)
            for j in range(5):
                w.part = "smoke"
                x = 15 + 5 * j
                q = c + d * (186 + 34 * j) * K + s * 5 * j * j * 0.7
                for e in range(4):
                    b = math.tau * e / 4 + j
                    o = f * math.cos(b) + s * math.sin(b)
                    w.plate(q + o * x * 0.8, W.unit(o + d * 0.3), np.cross(d, o), (x * 1.2, 6, x * 1.2), W.BLUE)


def houses(w):
    """Flat roofs. You can put things on them."""
    tall = 0
    for z in (-1, 1):
        for k in range(11):
            a = math.tau * (k + 0.5 * (z > 0)) / 11
            d = spot(a, z * 0.47)
            f = turned(d, -UP * z)
            s = np.cross(d, f)
            c = d * (R - 4)
            n = 1 + (k * 3 + (z > 0)) % 2
            w.part = "house"
            for h in range(n):
                x = 47 - 8 * h
                for m in (-1, 1):
                    w.plate(c + d * (30 + 60 * h) + f * m * x, f, s, (56, 9, 2 * x + 6), W.BLUE if m < 0 else (A, B, W.BLUE)[(k + h) % 3])
                    w.plate(c + d * (30 + 60 * h) + s * m * x, s, f, (56, 9, 2 * x - 14), W.BLUE)
                w.plate(c + d * (62 + 60 * h), d, f, (2 * x + 12, 7, 2 * x + 12), C if k % 3 == 0 else W.BLUE)
                w.part = "door"
                w.plate(c + d * 24 + f * (x + 7), f, d, (22, 5, 40), C) if h == 0 else None
                w.part = "house"
            top = c + d * (6 + 60 * n)
            x = 47 - 8 * (n - 1)
            for j in range(9):
                if n == 2 and k == 3:
                    break
                p = top + f * (j % 3 - 1) * x * 0.66 + s * (j // 3 - 1) * x * 0.66
                pot(w, p, d, f, 0.72, (C, A, B)[(k + j // 3) % 3], (k + j // 3) % 3)
            if n == 2 and k == 3 and not tall:                    # somebody was very pleased with this
                tall = 1
                for h in range(6):
                    pot(w, top + d * 46 * h, d, f, 1.05, (C, B)[h % 2], 0)
                g = top + d * 46 * 6
                w.part = "goat"
                w.plate(g + d * 28, d, f, (22, 22, 44), W.BLUE)
                w.plate(g + d * 48 + f * 25, d, W.unit(f - d * 0.3), (15, 15, 25), W.BLUE)
                for m in (-1, 1):
                    w.plate(g + d * 66 + f * 16 + s * m * 6, s, W.unit(d - f * 0.6), (5, 5, 22), A)
                    w.plate(g + d * 8 + s * m * 5 + f * m * 5, s, d, (6, 6, 17), W.BLUE)
                w.plate(g + d * 36 - f * 26, f, W.unit(d - f * 0.4), (6, 6, 15), A)
    # nobody has seen it yet


def potters(w):
    for k in range(16):
        z = (-1) ** k
        a = math.tau * k / 16 + 0.2
        d = spot(a, z * 0.02)
        f = turned(d, spot(a + 0.1, 0) - d) * z
        f = turned(d, f)
        s = np.cross(d, f)
        c = d * (R + 1)
        if k % 2:                                                 # carrying six
            w.part = "person"
            person(w, c, d, f, (A, B)[k % 4 == 1], C, (2.7, 2.7), 0.80)
            w.plate(c + d * 101, d, s, (32, 6, 84), W.BLUE)
            for m in (-1, 0, 1):
                pot(w, c + d * 105 + s * m * 27, d, f, 0.70, C, 0)
            continue
        drum(w, "wheel", c, c + d * 26, 9, 9, 6, W.BLUE)
        w.part = "wheel"
        w.plate(c + d * 31, d, f, (44, 7, 44), A)
        pot(w, c + d * 35, d, f, 0.90, C, 2 if k % 4 else 0)
        w.part = "person"
        person(w, c - f * 42, d, f, (B, A)[k % 4 == 0], W.BLUE, (1.2, 1.2), 0.74)


def hill(w):
    def paint(d, i, h):
        y = abs(d @ UP)
        if y < 0.09:
            return ("street", W.BLUE if (i + h) % 3 else B, False, 0)
        if y < 0.33:
            return ("under", W.BLUE, (i + h) % 4 == 0, 0)
        return ("hill", (B, W.BLUE, A, W.BLUE)[(h + int(y * 9)) % 4], (i * 2 + h) % 3 == 0, 0)
    ground(w, lambda d: R - 4 + (0 if abs(d @ UP) < 0.93 else 60 * (abs(d @ UP) - 0.93) / 0.07), 36, paint)
    for z in (-1, 1):                                             # a little one, for luck, at each end of the world
        for ring, m in ((0, 1), (44, 7), (86, 13)):
            for j in range(m):
                b = math.tau * j / m
                d = W.unit(UP * z * (R + 40) + (S1 * math.cos(b) + S2 * math.sin(b)) * ring)
                pot(w, d * (R + 52 - ring * 0.32), d, turned(d, S1), 1.2 if ring else 2.4, (C, A, B)[ring // 40], 0)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    houses(w)
    potters(w)
    kilns(w)
    racks(w)
    hill(w)
    core(w)
    air.fill(w, "pot", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "goat", "pot", "person", "wheel", "fire", "smoke", "door", "shelf", "post", "kiln", "house", "street", "under", "hill", "core")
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
    "whole": look(spot(0.6, 0.62) * 1190, UP * 0, 104, UP),
    "street": look(spot(0.95, 0.01) * 560, spot(1.6, 0.0) * 530, 106, spot(1.2, 0)),
    "goat": look(spot(math.tau * 3.0 / 11 + 0.24, -0.38) * 850, spot(math.tau * 3.0 / 11, -0.47) * 800, 100, spot(math.tau * 3.0 / 11, -0.47)),
    "kilns": look(spot(1.0, 0.62) * 690, spot(1.9, 0.92) * 540, 104, UP),
    "shelves": look(spot(3.6, 0.0) * 650, spot(4.0, 0.16) * 560, 104, spot(3.8, 0)),
    "far": look(-spot(0.6, 0.45) * 1190, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Allotment", "membrane": "Dominoes", "cytoplasm": ("Grain", "even"), "sky": "Hasallday"}
FLORA = [
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phrynosoma", "Mass", 4), ("Armadillo", "Space", 4), ("Chlamyphorus", "Charge", 4), ("Ostrich", "Time", 2), ("Bactrianus", "Charge", 2))]
HIVES = []
