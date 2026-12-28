"""A covered market with sixty streets and a roof, and everybody in it has a cousin who sells carpets.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cousinssell"
SEED = 4321
NAME = "My Cousin Also Sells Carpets"
DESCRIPTION = "It has a roof on, because it has been going for five hundred years and it does rain. There are sixty streets inside, and four thousand shops, and one way out that you will not find. There are lamps in one street, all lit, and slippers in the next, and then you turn left at the brass and it is carpets for half a mile. Somebody has given you a small glass of tea. You did not ask for it. You now have a carpet. Fly down the long street under the painted vaults, between the hanging carpets, past the lamps, and up into the dome where the streets cross"
ORIGIN = {
    "maker": "somebody who sold a carpet in 1461",
    "today": "sixty streets and one way out",
    "needs": "a small glass of tea",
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


HALF = 104.0
STEP = 118.0
SPRING = 176.0


def pt(k, x, z, h):
    e, o = (F, S) if k == 0 else (S, F)
    u = UP * math.cos(x / R) + e * math.sin(x / R)
    return u * (R + h) + o * z, u, W.unit(e * math.cos(x / R) - UP * math.sin(x / R)), o


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6


def street(w, k, n):
    for i in range(-n, n + 1):
        x = STEP * i
        if i == 0:
            continue
        near = i in (-1, 1)
        if not near:
            m = 9                                                 # the painted vaults
            for j in range(m):
                a = math.pi * (j + 0.5) / m
                for g in (-1, 1):
                    p, u, f, o = pt(k, x + g * STEP / 4, 0, 0)
                    v = o * math.cos(a) + u * math.sin(a)
                    q = p + u * SPRING + v * HALF * 1.02
                    w.part = "vault"
                    w.plate(q, v, W.unit(np.cross(f, v)), (STEP / 2 * 0.94 * (1 + 0.5 * math.sin(a)), 9, math.pi * HALF / m * 0.95), (C if (j + (g > 0)) % 2 else W.BLUE) if j not in (0, 8) else B)
            for j in range(9):                                    # and a rib between
                a = math.pi * (j + 0.5) / 9
                p, u, f, o = pt(k, x + STEP / 2, 0, 0)
                v = o * math.cos(a) + u * math.sin(a)
                w.part = "rib"
                w.plate(p + u * SPRING + v * HALF * 0.90, v, W.unit(np.cross(f, v)), (11, 9, math.pi * HALF * 0.9 / 9 * 0.95), B)
        for g in (-1, 1):
            p, u, f, o = pt(k, x + STEP / 2 * (1 if i > 0 else -1), g * HALF, 0)
            w.part = "pier"
            for h in range(3):
                w.plate(p + u * (32 + 56 * h), o, u, (30, 17, 53), W.BLUE if h % 2 else B)
            if near:
                continue
            p, u, f, o = pt(k, x, g * HALF, 0)
            shop(w, k, i, g, p, u, f, o * g)


def shop(w, k, i, g, p, u, f, o):
    # o goes out into the wall
    w.part = "wall"
    w.plate(p + u * 158 + o * 6, o, f, (30, 8, 82), W.BLUE)
    w.plate(p + u * 74 + o * 52, o, f, (134, 8, 84), B)
    kind = 0 if k == 0 and i < 0 else 1 if k == 0 else 2 if i < 0 else 3
    if kind == 0:                                                 # carpets for half a mile
        hue = ((A, C), (C, A), (B, C))[(i + g) % 3]
        carpet(w, p - o * 16 + u * 84, -o, u, 62, 118, hue)
        w.part = "roll"
        for h in range(3):
            w.plate(p - o * 25 + f * (18 * h - 18) + u * 21, f, u, (13, 13, 38), (C, A, B)[h])
        if i % 2:
            q = p - o * HALF
            for y in (-1, 1):
                carpet(w, p - o * (HALF * (1 - 0.42 * y)) + u * 206, f, u, 56, 84, hue if y > 0 else hue[::-1])
    elif kind == 1:                                               # all lit
        w.part = "lamp"
        for h in range(6):
            q = p - o * (14 + 22 * (h % 3)) + f * (26 * (h % 2) - 13 + 7 * (h // 2)) + u * (124 + 21 * ((h * 2 + i) % 4))
            hoop(w, q, u, f, 10, 5, 13, 6, ((C, A, C)[h % 3],), 0.5)
            hoop(w, q - u * 13, u, f, 10, 5, 13, 6, ((C, A, C)[h % 3],), -0.5)
            w.plate(q + u * 26, f, u, (4, 4, 26), W.BLUE)
    elif kind == 2:                                               # slippers
        w.part = "shelf"
        for h in range(4):
            w.plate(p - o * 6 + u * (32 + 30 * h), u, f, (30, 5, 80), W.BLUE)
            for j in range(5):
                q = p - o * 8 + u * (40 + 30 * h) + f * (16 * j - 32)
                hue = (C, A, C, A)[(j + h + i) % 4]
                w.part = "slipper"
                w.plate(q, u, -o, (10, 8, 21), hue)
                w.plate(q - o * 14 + u * 6, W.unit(u + o * 0.9), W.unit(-o + u * 0.9), (6, 5, 11), hue)
                w.part = "shelf"
    else:                                                         # the brass
        w.part = "brass"
        for h in range(3):
            for j in range(2):
                q = p - o * 10 + u * (34 + 46 * h) + f * (38 * j - 19)
                hoop(w, q, -o, u, 13, 7, 7, 9, (C,), 0.4)
                w.plate(q - o * 1, o, u, (13, 6, 13), W.BLUE)
        hoop(w, p - o * 34 + u * 16, u, f, 16, 7, 28, 8, (C,), 0.35)
    if (i + g + k) % 2 == 0:
        person(w, p - o * 44 + f * 34 + u * 2, u, -o, (A, B)[(i + k) % 2], C, (1.6, 1.0), 0.80)
        w.part = "tea"
        w.plate(p - o * 66 + f * 24 + u * 62, u, f, (8, 11, 8), C)


def carpet(w, c, n, u, wide, tall, hues):
    t = np.cross(u, n)
    w.part = "carpet"
    a, b = hues
    for g in (-1, 1):
        w.plate(c + t * g * wide * 0.42, n, u, (wide * 0.15, 5, tall), a)
        w.plate(c + u * g * tall * 0.44, n, t, (tall * 0.11, 5, wide * 0.66), a)
        w.plate(c + u * g * tall * 0.25, n, W.unit(u + t), (wide * 0.26, 5, wide * 0.26), b)
    w.plate(c, n, W.unit(u + t), (wide * 0.36, 5, wide * 0.36), W.BLUE)
    w.part = "fringe"
    for j in range(5):
        w.plate(c - u * (tall * 0.5 + 6) + t * wide * (0.2 * j - 0.4), n, u, (4, 4, 9), W.BLUE)


def dome(w):
    # up where the streets cross
    c = UP * R
    for k in range(6):
        q0 = math.pi / 2 * (k + 0.5) / 6.4
        n = 24 if k < 4 else 14 if k < 5 else 8
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            r = 158 * math.cos(q0)
            v = W.unit(o * math.cos(q0) + UP * math.sin(q0))
            w.part = "dome"
            w.plate(c + UP * (318 + 158 * math.sin(q0)) + o * r, v, W.unit(np.cross(UP, o)), (39, 9, math.tau * r / n * 0.94), (C, A, C, W.BLUE, C, A)[k] if (i + k) % 3 else W.BLUE)
    w.part = "drum"
    for i in range(24):
        a = math.tau * i / 24
        o = F * math.cos(a) + S * math.sin(a)
        if i % 3:
            w.plate(c + UP * 296 + o * 160, o, UP, (38, 10, 40), B)
    w.part = "rib"
    for a in range(4):
        q = math.pi / 2 * (a + 0.5)
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(5):
            w.plate(c + UP * (30 + 54 * h) + o * (158 - 3 * h), o, UP, (40, 24, 51), W.BLUE if h % 2 else B)
    w.part = "drip"
    for h in range(4):
        w.plate(c + UP * (356 + 28 * h), F, UP, (5, 5, 26), W.BLUE)
    for r, y in ((46, 330), (28, 306)):
        w.part = "lamp"
        for i in range(10 if r > 40 else 6):
            a = math.tau * i / (10 if r > 40 else 6)
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(c + UP * y + o * r, o, UP, (12, 10, 19), C)
    w.part = "fountain"
    hoop(w, c + UP * 20, UP, F, 34, 9, 27, 8, (W.BLUE,))
    w.plate(c + UP * 44, F, UP, (11, 11, 60), A)
    hoop(w, c + UP * 66, UP, F, 15, 6, 8, 8, (A,), 0.9)


def crowd(w):
    for k in range(2):
        for i in range(-17, 18):
            for g in (-1, 1):
                x = 46 * i + 20 * g
                if abs(x) < 90 and k or abs(x) < 50 or (3 * i + g) % 4 == 0:
                    continue
                p, u, f, o = pt(k, x, g * (22 + 17 * abs(math.sin(2.1 * i + k))), 8)
                person(w, p, u, f * g if (i + k) % 4 else o * g, (W.BLUE, A, B, C)[(i + g + k) % 4], (B, W.BLUE, C)[i % 3], (0.4, 0.8) if i % 2 else (1.2, 0.3), 0.76)


def roofs(w):
    made = []
    k = 0
    for i in range(1100):
        d = spot(2.399963 * i, math.acos(1 - 2 * (i + 0.5) / 1100))
        x, z = abs(math.asin(max(-1, min(1, d @ S)))) * R, abs(math.asin(max(-1, min(1, d @ F)))) * R
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 1.72 and min(x, z) < 236 or any(d @ e > 0.982 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, F if abs(d @ F) < 0.8 else S)
        c = d * R
        w.part = "lead"
        y = 60 if q < 1.72 else 20
        hoop(w, c + d * (y + 13), d, f, 40, 9, 28, 8, (B,), 0.12)
        hoop(w, c + d * (y + 38), d, f, 33, 9, 28, 8, (B,), 0.65)
        w.plate(c + d * (y + 53), d, f, (21, 8, 21), C)
        if k % 4 == 0:
            w.part = "cat"
            p = c + d * (y + 66)
            w.plate(p, d, f, (9, 11, 23), W.BLUE)
            w.plate(p + d * 9 + f * 12, d, f, (9, 9, 9), W.BLUE)
            stick(w, p - f * 11, p - f * 16 + d * 19, 4, 4, W.BLUE)


def town(w):
    def paint(d, i, h):
        x, z = abs(math.asin(max(-1, min(1, d @ S)))) * R, abs(math.asin(max(-1, min(1, d @ F)))) * R
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 1.72 and min(x, z) < 110:
            return ("floor", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("town", W.BLUE if (i + h) % 2 else C, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def streets(w):
    street(w, 0, 6)
    street(w, 1, 5)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dome(w)
    streets(w)
    crowd(w)
    roofs(w)
    town(w)
    core(w)
    air.fill(w, "lantern", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "head", "arm", "man", "tea", "slipper", "fringe", "lamp", "brass", "carpet", "roll", "shelf", "fountain", "drip", "cat", "rib", "pier", "dome", "drum", "vault", "wall", "lead", "floor", "town", "core")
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
    "whole": look(-F * 620 + S * 560 + UP * 960, UP * 480, 104, UP),
    "carpets": look(pt(0, -640, 10, 130)[0], pt(0, -260, 0, 140)[0], 104, pt(0, -640, 0, 0)[1]),
    "lamps": look(pt(0, 640, -20, 90)[0], pt(0, 250, 0, 130)[0], 104, pt(0, 640, 0, 0)[1]),
    "dome": look(pt(0, -96, 40, 60)[0], UP * (R + 380), 104, F),
    "slippers": look(pt(1, -520, 0, 110)[0], pt(1, -160, 0, 130)[0], 104, pt(1, -520, 0, 0)[1]),
    "far": look(F * 820 + S * 620 + UP * 560, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Trams", "cytoplasm": ("Lamplight", "layers"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 3), ("Fox", "Time", 2), ("Cockroach", "Time", 4), ("Harvestman", "Space", 4), ("Squirrel", "Mass", 3))]
HIVES = []
