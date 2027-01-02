"""Bath ducks off a container ship, going round and round the world on the sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rubberducks"
SEED = 4011
NAME = "They Have Been Seen off Iceland"
DESCRIPTION = "A box fell off a ship in a storm, and twenty-eight thousand ducks got out. They have been going round the sea ever since, and all of them are smiling."
ORIGIN = {
    "maker": "a storm, a ship, and a box with a bad lock",
    "today": "twenty-eight thousand ducks who can only float",
    "needs": "a bath",
}
G0 = 456.0
H = W.frame([0.30, 0.88, 0.36], [-0.82, 0.30, 0.48])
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


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


ARMS = 3


def swell(d):
    """The sea goes round in one long curl, and so does everything in it."""
    lat = math.asin(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S2, d @ S1)
    return ARMS * a - 5.6 * lat


def rise(d):
    return 468 + 15 * math.sin(swell(d)) * (1 - (d @ UP) ** 6)


def sea(w):
    def paint(d, i, h):
        s = math.sin(swell(d))
        if abs(d @ UP) > 0.965:
            return ("sea", W.BLUE, (i + h) % 2 == 0, 0)
        return ("sea", B if s > 0.35 else W.BLUE if s > -0.75 else A, (i * 3 + h) % 6 == 0, 0)
    ground(w, rise, 36, paint)


def duck(w, c, u, f, K, hue):
    s = np.cross(u, f)
    P = lambda x, y, z: c + (f * x + s * y + u * z) * K
    w.part = "duck"
    w.plate(P(0, 0, 13), u, f, (42 * K, 26 * K, 58 * K), hue)
    w.plate(P(-2, 0, 30), u, f, (32 * K, 8 * K, 44 * K), hue)
    w.plate(P(-37, 0, 31), W.unit(u + f * 0.7), s, (20 * K, 9 * K, 25 * K), hue)
    for z in (-1, 1):
        w.plate(P(-6, z * 24, 19), s, W.unit(f - u * 0.25), (18 * K, 6 * K, 34 * K), hue)
    w.part = "head"
    w.plate(P(19, 0, 50), u, f, (28 * K, 30 * K, 29 * K), hue)
    w.plate(P(19, 0, 67), u, f, (20 * K, 5 * K, 21 * K), hue)
    w.part = "beak"
    w.plate(P(39, 0, 45), W.unit(u + f * 0.15), s, (12 * K, 7 * K, 22 * K), A)
    w.part = "eye"
    for z in (-1, 1):
        w.plate(P(26, z * 15.5, 55), s, u, (7 * K, 4 * K, 8 * K), B)


def flock(w):
    for i in range(66):
        lat = 1.04 - 2.08 * (i // ARMS + 0.5 + 0.16 * math.sin(5 * i)) / 22
        k = i % ARMS
        a = (5.6 * lat + math.pi / 2 + math.tau * k + 0.34 * math.sin(2.7 * i)) / ARMS
        d = spot(a, lat)
        if d @ SHIP > math.cos(0.36) or d @ BOX > math.cos(0.17):
            continue
        e = spot(a + 0.02, lat + 0.02 * ARMS / 5.6)
        f = turned(d, e - d)
        f = W.unit(f * math.cos(0.5 * math.sin(1.7 * i)) + np.cross(d, f) * math.sin(0.5 * math.sin(1.7 * i)))
        u = W.unit(d + np.cross(d, f) * 0.18 * math.sin(3.1 * i) + f * 0.14 * math.sin(2.3 * i))
        duck(w, d * (rise(d) + 7), u, f, 1.42 + 0.16 * math.sin(4.4 * i), C)


SHIP = spot(0.6, 0.42)
BOX = spot(0.6 + 0.30, 0.10)


def ship(w):
    """They did not notice until they counted them."""
    d = SHIP
    f = turned(d, spot(0.6 - 0.3, 0.55) - d)
    s = np.cross(d, f)
    o = d * 476
    P = lambda x, y, z: o + f * x + s * y + d * z
    n = 9
    half = lambda x: 47 * (1 - max(0.0, (x - 60) / 130) ** 2) + 2
    for z in (-1, 1):
        for i in range(n):
            x0, x1 = -168 + 350 * i / n, -168 + 350 * (i + 1) / n
            p, q = P(x0, z * half(x0), 14), P(x1, z * half(x1), 14)
            v = W.unit(q - p)
            w.part = "hull"
            w.plate((p + q) / 2, W.unit(np.cross(v, d) * z - d * 0.12), v, (50, 9, np.linalg.norm(q - p) * 0.96), B)
    w.plate(P(-176, 0, 14), f, s, (50, 9, 90), B)
    for i in range(8):
        x = -150 + 38 * i
        w.part = "deck"
        w.plate(P(x, 0, 32), d, s, (36, 7, 1.62 * half(x)), W.BLUE)
    for i in range(5):                                            # boxes, boxes, boxes, no box, boxes
        for j in range(3):
            for k in range(3):
                if i == 2 and j == 2 and k > 0 or (i == 2 and j == 1 and k == 2):
                    continue
                w.part = "cargo"
                w.plate(P(-72 + 44 * i, (j - 1) * 29, 56 + 27 * k), d, f, (27, 25, 42), (A, C, W.BLUE, B)[(i * 2 + j * 3 + k) % 4])
    w.part = "bridge"
    w.plate(P(-136, 0, 92), f, d, (82, 34, 104), W.BLUE)
    w.plate(P(-136, 0, 152), d, s, (46, 13, 112), C)
    drum(w, "bridge", P(-160, 0, 158), P(-164, 0, 206), 15, 14, 7, C)


def spilt(w):
    """That was the lock."""
    d = BOX
    f = turned(d, SHIP - d)
    s = np.cross(d, f)
    u = W.unit(d * 0.86 + f * 0.5)
    c = d * 500
    v = W.unit(np.cross(s, u))
    w.part = "box"
    for z in (-1, 1):
        w.plate(c + s * z * 41, s, v, (74, 8, 158), A)
        w.plate(c + u * z * 38, u, v, (78, 8, 158), A)
    w.plate(c - v * 82, v, s, (70, 8, 78), A)
    for z in (-1, 1):
        w.plate(c + v * 96 + s * z * 66, W.unit(v * z + s * 0.6), u, (42, 7, 74), A)
    for j in range(8):
        q = c + v * (74 + 36 * j) + u * (18 * math.sin(1.4 * j)) + s * 30 * math.sin(2.2 * j)
        q = W.unit(q) * max(np.linalg.norm(q), rise(W.unit(q)) + 10)
        if j > 1:
            duck(w, q, W.unit(W.unit(q) + s * math.sin(j)), turned(W.unit(q), v), 0.95, C)


def ice(w):
    """Iceland is that way. These ones have stopped to look at it."""
    for z in (-1, 1):
        for i in range(17):
            b = 2.399963 * i
            r = 0.055 * math.sqrt(i)
            d = W.unit(UP * z * math.cos(r) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(r))
            h = (118 - 23 * math.sqrt(i)) * (1.0 if z > 0 else 0.62)
            if h < 14:
                continue
            x, y = W.tangent_pair(d)
            e = x * math.cos(i) + y * math.sin(i)
            w.part = "berg"
            w.plate(d * (470 + h / 2), e, W.unit(d + e * 0.22 * math.sin(2 * i)), (33, 28, h), W.BLUE if i % 3 else A)
        for k in range(5):
            b = math.tau * k / 5 + z
            d = W.unit(UP * z * math.cos(0.33) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(0.33))
            duck(w, d * (rise(d) + 8), d, turned(d, UP * z), 1.0, C)


def storm(w):
    """It was only a small storm. It is still about."""
    for k in range(3):
        a = 2.5 + 1.2 * k
        n0 = spot(a, 0.62 - 0.40 * k)
        x, y = W.tangent_pair(n0)
        for i in range(26):
            t = i / 26
            b = 2.399963 * i
            r = 30 + 118 * math.sqrt(t)
            c = n0 * (905 + 42 * math.cos(3 * b)) + (x * math.cos(b) + y * math.sin(b) * 0.7) * r
            w.part = "cloud"
            w.plate(c, n0, x * math.cos(b) + y * math.sin(b), (56 - 18 * t, 24, 62 - 20 * t), (W.BLUE, B, W.BLUE)[i % 3])
        for i in range(15):
            b = 2.399963 * i + k
            c = n0 * (690 + 11 * (i % 5) * 2) + (x * math.cos(b) + y * math.sin(b) * 0.7) * 27 * math.sqrt(i)
            w.part = "rain"
            w.plate(c, x, W.unit(n0 + x * 0.2), (5, 5, 82), W.BLUE if i % 3 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    spilt(w)
    flock(w)
    ice(w)
    storm(w)
    sea(w)
    core(w)
    air.fill(w, "duck", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="crab")
    land.first(w, "beak", "eye", "head", "duck", "box", "bridge", "cargo", "deck", "hull", "berg", "rain", "cloud", "ice", "sea", "core")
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
    "whole": look(S1 * 820 + UP * 520 + S2 * 700, UP * 20, 104, UP),
    "spilt": look(BOX * 700 + spot(1.5, 0.0) * 260, BOX * 500 + SHIP * 60, 100, BOX),
    "ducks": look(spot(3.3, 0.02) * 590, spot(3.75, 0.24) * 500, 104, spot(3.5, 0.1)),
    "ship": look(SHIP * 830 + spot(0.6 + 1.3, 0.3) * 260, SHIP * 530, 96, SHIP),
    "ice": look(UP * 700 + S1 * 330 + S2 * 160, UP * 520, 104, UP),
    "far": look(-S1 * 880 - UP * 380 - S2 * 460, UP * 0, 108, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Bathtime", "globes"), "sky": "Dockside"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Mass", 2), ("Hammerhead", "Charge", 2), ("Pagurus", "Time", 4), ("MantisShrimp", "Space", 4), ("Uca", "Mass", 4))]
HIVES = []
