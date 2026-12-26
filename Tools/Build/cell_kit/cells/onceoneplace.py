"""What is left of a headland: stone towers in the sea, each with a bit of the same field on top.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onceoneplace"
SEED = 3202
NAME = "It Used to Be Easier to Visit"
DESCRIPTION = "There was one farm here, with one long field, and you could walk from the house to the barn. The sea got into a crack. Then it was a cave and then it was an arch, and then one night the middle of the arch fell in, and that has now happened eleven times. The house is on one stack and the barn is on another. There is a gate, with nothing on either side of it. They still talk every evening, by shouting. The sheep were not all on the same side when it went. Fly round the feet of them where the sea is still at it, go through the arches that are left, and be quick through the thin one."
ORIGIN = {
    "maker": "the sea, one crack at a time",
    "today": "flat layers, all at the same heights, that used to go straight across",
    "needs": "gaps",
}
G0 = 456.0
SEA = 545.0
TOP = 985.0
H = W.frame([0.34, 0.45, 0.83], [-0.24, 0.88, -0.41])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

STACKS = [W.unit(np.asarray(d, float) + 0.10 * np.array([math.sin(3.1 * i), math.sin(5.7 * i), math.sin(4.3 * i)])) for i, d in enumerate(W.fibonacci(13))]
LAYERS = 9


def outline(k, g, q):
    """How far a stack comes out, at layer g, going round by q. Hard beds stick out."""
    size = 118 + 34 * ((k * 0.618) % 1)
    t = g / (LAYERS - 1)
    r = size * (1.10 - 0.42 * math.sin(math.pi * min(1, 1.25 * (1 - t))) ** 2 * (1 - t) ** 0.5)
    r *= 1 + 0.14 * math.sin(2 * q + k) + 0.08 * math.sin(3 * q + 2.1 * k)
    return r * ((1.0, 0.88, 0.95)[g % 3])


def stack(w, k):
    d = STACKS[k]
    s, f = W.tangent_pair(d)
    tall = TOP - 60 * ((k * 0.382) % 1)
    step = (tall - SEA + 30) / LAYERS
    hue = (B, W.BLUE, C, C, W.BLUE, B, C, W.BLUE, B)
    w.part = "rock"
    for g in range(LAYERS):
        r = SEA - 30 + step * (g + 0.5)
        n = 15
        for j in range(n):
            q0, q1 = math.tau * (j + 0.5 * (g % 2)) / n, math.tau * (j + 1 + 0.5 * (g % 2)) / n
            a = d * r + (s * math.cos(q0) + f * math.sin(q0)) * outline(k, g, q0)
            b = d * r + (s * math.cos(q1) + f * math.sin(q1)) * outline(k, g, q1)
            v = b - a
            o = np.cross(v, d)
            o = o if o @ ((a + b) / 2 - d * r) > 0 else -o
            w.plate((a + b) / 2, o, v, (step * 0.90, 19, np.linalg.norm(v) * 0.96), hue[g])
        if g % 3 == 0 and g:                                      # a ledge that birds have found
            w.part = "bird"
            for j in range(6):
                q = math.tau * j / 6 + k
                p = d * (r + step * 0.5 + 9) + (s * math.cos(q) + f * math.sin(q)) * (outline(k, g, q) - 4)
                w.plate(p, d, s * math.cos(q) + f * math.sin(q), (11, 14, 21), W.BLUE if j % 2 else A)
            w.part = "rock"
    w.part = "grass"
    R = outline(k, LAYERS - 1, 0)
    for ring, m in ((0.0, 1), (0.36, 6), (0.74, 12)):
        for j in range(m):
            q = math.tau * j / m
            o = s * math.cos(q) + f * math.sin(q)
            rr = outline(k, LAYERS - 1, q) * ring
            w.plate(d * (tall + 8) + o * rr, d, o, ((60, 46, 55)[(ring > 0) + (ring > 0.5)], 13, 50 if ring else 60), A if (j + k) % 4 else W.BLUE)
    w.part = "foam"                                               # still at it
    for j in range(13):
        q = math.tau * j / 13
        o = s * math.cos(q) + f * math.sin(q)
        rr = outline(k, 0, q) + 26
        p = W.unit(d * SEA + o * rr) * (SEA + 10)
        w.plate(p, d + o * 0.6, np.cross(d, o), (22, 10, 50), W.BLUE if j % 3 else A)
    for j in range(5):
        q = math.tau * j / 5 + k
        o = s * math.cos(q) + f * math.sin(q)
        e = W.unit(d * SEA + o * (outline(k, 0, q) + 78))
        w.sow(e * (G0 + 4), e, (W.BED, W.CLIMB, W.LEDGE)[(j + k) % 3])
    return d, s, f, tall


def arches(w):
    """Two that have not fallen yet, and one that mostly has."""
    w.part = "arch"
    pairs = []
    for a in range(len(STACKS)):
        for b in range(a + 1, len(STACKS)):
            pairs.append((-(STACKS[a] @ STACKS[b]), a, b))
    used, done = set(), 0
    for _c, a, b in sorted(pairs):
        if a in used or b in used or done == 4:
            continue
        used |= {a, b}
        p, q = STACKS[a], STACKS[b]
        n = 15
        for i in range(n):
            t = (i + 0.5) / n
            if done == 3 and 0.30 < t < 0.72:
                continue
            e = W.unit(p * (1 - t) + q * t)
            v = W.unit(q - p)
            v = W.unit(v - e * (v @ e))
            x = np.cross(e, v)
            r = 850 + 46 * math.sin(math.pi * t)
            for z in range(-1, 2):
                for g in range(2):
                    long = math.acos(max(-1, min(1, float(p @ q)))) * r / n
                    w.plate(e * (r + 44 * g) + x * z * 39, e, v, (36, 38, long * 0.95), (C, B)[g] if z else W.BLUE)
        done += 1


def sheep(w, p, u, f, K=1.0):
    s = np.cross(u, f)
    P = lambda a, b, c: p + (s * a + f * b + u * c) * K
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(P(6 * a, 11 * b, 7), f, u, (5, 5, 15), C)
    for e in W.fibonacci(12):
        e = np.asarray(e, float)
        w.plate(P(0, 0, 24) + (s * e[0] * 14 + f * e[2] * 20 + u * e[1] * 12) * K, s * e[0] + f * e[2] + u * e[1], W.tangent_pair(W.unit(s * e[0] + f * e[2] + u * e[1]))[0], (15 * K, 7 * K, 15 * K), W.BLUE)
    w.plate(P(0, 25, 30), f, u, (11 * K, 14 * K, 15 * K), C)


def farm(w):
    """One thing on each."""
    for k, d in enumerate(STACKS):
        s, f = W.tangent_pair(d)
        tall = TOP - 60 * ((k * 0.382) % 1) + 15
        P = lambda a, b, c: d * tall + s * a + f * b + d * c
        near = max((e for e in STACKS if e is not d), key=lambda e: e @ d)
        to = W.unit(near - d * (near @ d))
        if k in (3, 6, 9):                                        # the house, the barn, the privy
            w.part = "house"
            m = {3: 1.0, 6: 1.15, 9: 0.62}[k]
            for a in (-1, 1):
                w.plate(P(29 * a * m, 0, 25 * m), s, d, (58 * m, 9, 48 * m), C if k == 3 else B)
                w.plate(P(0, 29 * a * m, 25 * m), f, d, (48 * m, 9, 48 * m), W.BLUE)
                w.plate(P(16 * a * m, 0, 64 * m), s * a + d * 0.8, d - s * a * 0.8, (68 * m, 9, 48 * m), B if k == 3 else C)
            if k == 3:
                w.plate(P(18, -18, 98), s, d, (14, 14, 26), C)
        elif k == 1:                                              # a gate
            w.part = "house"
            for a in (-1, 1):
                w.plate(P(34 * a, 0, 26), f, d, (9, 9, 52), C)
            for c in range(3):
                w.plate(P(0, 0, 14 + 15 * c), f, s, (6, 5, 58), C)
        elif k % 3 == 2:
            w.part = "sheep"
            for j in range(3):
                q = 2.1 * j + k
                sheep(w, P(52 * math.cos(q), 52 * math.sin(q), 0), d, s * math.cos(q + 2) + f * math.sin(q + 2), 1.0)
        w.part = "people"
        if k % 3 != 2:
            person(w, P(*(62 * np.array([to @ s, to @ f])), 0), d, to, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.2, 2.2), (2.8, 0.4))[k % 2], 1.15)


def sea(w):
    """Swell going round, with gaps to look down through."""
    w.part = "sea"
    for i in range(27):
        lat = -1.38 + 2.76 * i / 26
        n = max(6, round(math.tau * math.cos(lat) * SEA / 74))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            u = (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)
            if max(u @ d for d in STACKS) > math.cos(0.235):
                continue
            h = 11 * math.sin(6 * lat + 3 * q) + 6 * math.sin(9 * q)
            if h < -9:
                continue
            v = np.cross(Y, u)
            w.plate(u * (SEA + h), u + np.cross(v, u) * 0.2 * math.cos(6 * lat + 3 * q), v, (48, 9, 68), A if h > 6 else W.BLUE)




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


def core(w):
    ball(w, 34, 10, lambda lat, q: (W.BLUE, 0))


def build(w):
    farm(w)
    for k in range(len(STACKS)):
        stack(w, k)
    arches(w)
    sea(w)
    core(w)
    land.first(w, "people", "sheep", "house", "arch", "rock", "grass", "bird", "foam", "sea", "core")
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




def between(a, r, b, r2, fov, off=0.0):
    p = W.unit(STACKS[a] + STACKS[max((i for i in range(13) if i != a), key=lambda i: STACKS[i] @ STACKS[a])])
    s, f = W.tangent_pair(p)
    return look(p * r + s * off, STACKS[b] * r2, fov, p)


SHOTS = {
    "whole": look(X * 700 + Y * 520 + Z * 780, X * 0, 110, Y),
    "feet": between(3, 640, 5, 700, 106),
    "house": look(STACKS[3] * 1090 + W.tangent_pair(STACKS[3])[0] * 190, STACKS[3] * 1010, 96, STACKS[3]),
    "arches": between(7, 700, 10, 800, 108, 60),
    "over": between(1, 1080, 4, 900, 104),
    "low": between(9, 590, 12, 640, 108, -40),
}
PARTS = {"nucleus": "Peel", "membrane": "Strata", "cytoplasm": ("Feather", "streams"), "sky": "River"}
FLORA = [
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
