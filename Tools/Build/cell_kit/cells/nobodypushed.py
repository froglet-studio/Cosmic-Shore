"""A dry lake, with stones on it that have moved when nobody was looking.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodypushed"
SEED = 3191
NAME = "Nobody Has Ever Seen One Do It"
DESCRIPTION = "This was a lake, once, for about a week. Now it is the flattest place there is, and it has cracked into tiles right to the edge. There are stones on it as big as a piano, and behind every stone there is a track, and nobody has pushed any of them. They have been measured. They all turn left at the same place. Some have gone round in a circle and one went back for something. People have sat up all night with a flask and a torch, and in the morning the stones had not moved, and then on the way back to the car they looked round. Follow a track. Down in the cracks it is cool, and there are things living there that would rather not say."
ORIGIN = {
    "maker": "a lake one finger deep, and then a very long summer",
    "today": "mud that shrank and had to let go of itself",
    "needs": "tiles that curl at the edges and a night with ice in it",
}
G0 = 456.0
FLAT = 640.0                      # the top of the mud
H = W.frame([0.34, 0.50, 0.80], [-0.24, 0.86, -0.45])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS



def seeds(n):
    P = np.asarray(W.fibonacci(n), float)
    P = np.array([p + 0.055 * np.array([math.sin(12.9 * i), math.sin(7.7 * i + 1), math.sin(17.3 * i + 2)]) for i, p in enumerate(P)])
    P /= np.linalg.norm(P, axis=1)[:, None]
    dense = np.asarray(W.fibonacci(9000), float)
    for _ in range(3):                                            # settle, as mud does, into even tiles
        own = (dense @ P.T).argmax(1)
        P = np.array([W.unit(dense[own == i].sum(0)) for i in range(n)])
    return P


TILES = seeds(118)


def near(i, k=9):
    o = np.argsort(-(TILES @ TILES[i]))
    return o[1:k]


def corners(i):
    """The outline of a tile: where the halfway lines to its neighbours meet."""
    c = TILES[i]
    s, f = W.tangent_pair(c)
    cuts = []
    for j in near(i):
        d = TILES[j]
        n = W.unit(d - c)
        cuts.append((n @ s, n @ f, -(n @ c)))
    poly = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    for a, b, k in cuts:                                          # keep the side where a x + b y <= k
        new = []
        for m in range(len(poly)):
            p, q = poly[m], poly[(m + 1) % len(poly)]
            hp, hq = a * p[0] + b * p[1] - k, a * q[0] + b * q[1] - k
            if hp <= 0:
                new.append(p)
            if hp * hq < 0:
                t = hp / (hp - hq)
                new.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        poly = new
    return s, f, poly


def path(k, m=70):
    """Every stone's road: the same bends for all, because it was the same wind."""
    d = np.asarray(W.fibonacci(11), float)[k]
    d = W.unit(d + 0.12 * X)
    s, f = W.tangent_pair(d)
    a = 0.7 + 0.35 * k
    P = [d]
    for i in range(m):
        t = i / m
        turn = 0.02 * math.sin(6 * t + 0.3) + (0.085 if 0.44 < t < 0.60 else 0) - (0.055 if 0.72 < t < 0.80 else 0)
        if k == 4:
            turn = 0.105                                          # this one went round
        a += turn * (1 if k != 7 else -1)
        s, f = W.tangent_pair(P[0])
        e = s * math.cos(a) + f * math.sin(a)
        p = P[-1]
        e = W.unit(e - p * (e @ p))
        P.append(W.unit(p + e * 0.030))
    return np.array(P)


ROADS = [path(k) for k in range(11)]
ALL = np.vstack(ROADS)


def mud(w):
    w.part = "mud"
    for i in range(len(TILES)):
        c = TILES[i]
        s, f, poly = corners(i)
        pts = [W.unit(c + s * p[0] * 0.90 + f * p[1] * 0.90) for p in poly]
        n = len(pts)
        size = max(np.linalg.norm(p - c) for p in pts) * FLAT
        w.plate(c * (FLAT - 6), c, s, (size * 0.62, 17, size * 0.62), W.BLUE)
        for m in range(n):
            p, q = pts[m], pts[(m + 1) % n]
            e = W.unit((p + q) / 2)
            v = (q - p) * FLAT
            L = np.linalg.norm(v)
            if L < 14:
                continue
            o = W.unit(e - c * (e @ c))
            far = np.linalg.norm(e - c) * FLAT
            hot = (ALL @ e).max() > math.cos(24 / FLAT)
            w.part = "mud"                                        # two strips on top, the outside one curling up
            w.plate(W.unit(c + (e - c) * 0.52) * (FLAT - 3), c - o * 0.05, v, (far * 0.34, 15, L * 0.52), W.BLUE)
            w.part = "rim"
            w.plate(W.unit(c + (e - c) * 0.84) * (FLAT + 6), c - o * 0.42, v, (far * 0.27, 13, L * 0.80), W.BLUE if hot else C if i % 2 else A)
            for g in range(2):                                    # and the sides of the crack, going down
                w.part = "crack"
                w.plate(e * (FLAT - 42 - 62 * g) - o * (13 + 11 * g), o + c * 0.2, v, (56, 12, L * (0.86 - 0.12 * g)), B if g and i % 2 else W.BLUE)
        if i % 2 == 0:
            e = W.unit((pts[0] + pts[1]) / 2)
            w.sow(e * (G0 + 14), e, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def stone(w, k):
    P = ROADS[k]
    d = P[-1]
    v = W.unit(P[-1] - P[-3])
    s = np.cross(d, v)
    size = 34 + 13 * ((k * 0.618) % 1) + (16 if k == 0 else 0)
    c = d * (FLAT + 12 + size * 0.72)
    w.part = "stone"
    for i, e in enumerate(W.fibonacci(26)):
        e = np.asarray(e, float)
        r = size * (1 + 0.20 * math.sin(3 * i + k))
        o = s * e[0] * 1.05 + v * e[2] * 1.2 + d * e[1] * 0.95
        n = W.unit(s * e[0] + v * e[2] + d * e[1])
        w.plate(c + o * r, n, W.tangent_pair(n)[0], (size * 0.70, size * 0.26, size * 0.70), B if i % 4 else C)
    w.part = "track"                                              # two banks and a floor
    for i in range(3, len(P) - 2):
        p, q = P[i], P[i + 1]
        e = W.unit(p + q)
        t = (q - p) * FLAT
        x = np.cross(e, W.unit(t))
        for z in (-1, 1):
            w.plate(e * (FLAT + 15) + x * z * (size * 0.74), e + x * z * 0.5, t, (15, 15, np.linalg.norm(t) * 0.95), A if k % 2 else B)
        if i % 2:
            w.plate(e * (FLAT + 9), e, t, (size * 1.10, 7, np.linalg.norm(t) * 1.5), W.BLUE if i % 4 == 1 else A if k % 2 else B)


def watchers(w):
    """A tent, a flask, and everybody looking the wrong way."""
    d = W.unit(ROADS[0][-1] + 0.33 * np.cross(ROADS[0][-1], ROADS[0][-1] - ROADS[0][-4]) / np.linalg.norm(ROADS[0][-1] - ROADS[0][-4]))
    s, f = W.tangent_pair(d)
    w.part = "tent"
    for z in (-1, 1):
        for g in range(3):
            for j in range(3):
                w.plate(d * (FLAT + 24 + 31 * g) + s * z * (62 - 21 * g) + f * (j - 1) * 45, s * z + d * 0.68, d - s * z * 0.68, (43, 8, 36), C if (g + j) % 2 else A)
    w.part = "people"
    away = ROADS[0][-1] - d
    for k in range(6):
        q = -1.2 + 0.5 * k
        e = W.unit(d * FLAT + (s * math.cos(q) + f * math.sin(q)) * (118 + 26 * (k % 2)))
        person(w, e * (FLAT + 14), e, -away, (A, B, C)[k % 3], (C, A, B)[k % 3], ((1.5, 1.2), (0.3, 0.3), (2.5, 0.3))[k % 3], 1.0)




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
    for k in range(len(ROADS)):
        stone(w, k)
    watchers(w)
    mud(w)
    core(w)
    land.first(w, "people", "stone", "track", "tent", "mud", "rim", "crack", "core")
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




def after(k, i, r, j, r2, fov, side=0.0):
    P = ROADS[k]
    p, q = P[i], P[j]
    v = P[min(i + 1, len(P) - 1)] - P[i - 1]
    x = W.unit(np.cross(p, v))
    return look(p * r + x * side, q * r2, fov, p)


SHOTS = {
    "whole": look(ROADS[0][30] * 1130 + X * 90, ROADS[0][50] * 420, 104, Y),
    "track": after(0, 30, 760, 62, 650, 100, 40),
    "stone": after(0, 58, 730, 70, 680, 84, 70),
    "round": after(4, 10, 860, 40, 640, 104, 0),
    "crack": look(W.unit(TILES[20] + TILES[near(20)[0]]) * 530, W.unit(TILES[20] + TILES[near(20)[3]]) * 560, 108, TILES[20]),
    "plain": after(2, 6, 720, 36, 640, 104, -90),
}
PARTS = {"nucleus": "Chairs", "membrane": "Mudflat", "cytoplasm": ("Drought", "layers"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "RockJasmine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Llama", "Mass", 2), ("Diplodocus", "Space", 2), ("Pipa", "Charge", 4), ("Dimetrodon", "Time", 2), ("Salamander", "Charge", 4))]
HIVES = []
