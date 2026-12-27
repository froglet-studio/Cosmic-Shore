"""Unexpected item.
"""
import math

import numpy as np

import land
import world as W

KEY = "trolleys"
SEED = 2221
NAME = "The One with the Funny Wheel"
DESCRIPTION = "A supermarket that goes all the way round, with the shelves standing up out of the core in long curved aisles. Everything is in its place, in rows, facing you, apart from one pyramid of tins that somebody has taken the bottom one from. The trolleys are as big as houses and made of nothing but wire. Fly through one, along an aisle and over the top into the next. They all go straight except yours."
ORIGIN = {
    "maker": "a man with a clipboard, who has moved the eggs again",
    "today": "what grows here is wherever it grew, and nobody has put it at eye level",
    "needs": "shelves, and a reason to have come in that you can no longer remember",
}
G0 = 456.0
H = W.frame([0.24, 0.90, 0.36], [0.94, -0.28, 0.06])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
LATS = (-0.92, -0.46, 0.0, 0.46, 0.92)                           # the shelves run round, and the aisles are what is left
TALL = 236.0


def at(lat, e, h=0.0):
    """(place, up, along, across)"""
    g = X * math.cos(e) + Z * math.sin(e)
    d = g * math.cos(lat) + Y * math.sin(lat)
    f = Z * math.cos(e) - X * math.sin(e)
    return d * (G0 + h), d, f, np.cross(d, f)


GAPS = ((0.5, 3.4), (1.6, 4.6), (0.2, 2.9), (2.2, 5.3), (1.0, 4.0))      # where you can cut through


def shelves(w):
    for k, lat in enumerate(LATS):
        ring = math.tau * G0 * math.cos(lat)
        n = round(ring / 66)
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            if any(abs(math.remainder(e - g, math.tau)) < 0.17 / math.cos(lat) for g in GAPS[k]):
                continue
            p, u, f, s = at(lat, e)
            grow = lambda h: (G0 + h) / G0 * 66
            w.part = "shelf"
            for lev in range(4):
                h = 8 + 62 * lev
                for z in (-1, 1):
                    w.plate(at(lat, e, h)[0] + s * z * 21, u, f, (36, 6, grow(h) * 0.94), W.BLUE)
                    w.plate(at(lat, e, h - 2)[0] + s * z * 42, s, f, (12, 6, grow(h) * 0.94), C if (i // 5 + k + lev) % 5 == 0 else W.BLUE)
            w.plate(at(lat, e, 116)[0], s, u, (62, 6, 216), W.BLUE)
            kind = (i // 5 + 2 * k) % 6                          # five bays of a thing and then five of another
            hue = W.TEAMS[(i // 5 + k) % 3]
            w.part = "goods"
            for lev in range(3):
                base = at(lat, e, 13 + 62 * lev)[0]
                for z in (-1, 1):
                    if (7 * i + 5 * lev + 3 * z + k) % 23 == 0:
                        continue                                 # sold out
                    c = base + s * z * 23
                    if kind in (0, 3):                           # boxes, tall and thin
                        for q in (-1, 0, 1):
                            w.plate(c + f * q * 20 + u * 23, s, u, (17, 22, 44), hue if (q + lev) % 3 else W.BLUE)
                    elif kind in (1, 4):                         # tins, two high
                        for q in (-0.5, 0.5):
                            for v in (0, 1):
                                w.plate(c + f * q * 31 + u * (12 + 24 * v), s, u, (25, 25, 21), hue if v == 0 else W.BLUE)
                    elif kind == 2:                              # bottles
                        for q in (-1, 0, 1):
                            w.plate(c + f * q * 20 + u * 15, s, u, (15, 15, 29), hue)
                            w.plate(c + f * q * 20 + u * 38, s, u, (7, 7, 15), W.BLUE)
                    else:                                        # one big thing nobody needs
                        w.plate(c + u * 22, s, u, (56, 30, 41), hue)


def wire(w, p, q, thick, hue):
    v = W.unit(q - p)
    w.plate((p + q) / 2, W.tangent_pair(v)[0], v, (thick, thick, np.linalg.norm(q - p) * 0.96), hue)


def trolley(w, lat, e, h, turn, hue, K=1.0, load=0, funny=False, tip=0.0):
    p, u, f0, s0 = at(lat, e, h)
    f = f0 * math.cos(turn) + s0 * math.sin(turn)
    s = np.cross(u, f)
    if tip:
        u, s = u * math.cos(tip) + s * math.sin(tip), s * math.cos(tip) - u * math.sin(tip)
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    w.part = "trolley"
    B0, T0 = (34, -52, 62, 52), (48, -70, 88, 128)               # half width, back, front, height, at the floor and at the rim
    rim = lambda t: [a + (b - a) * t for a, b in zip(B0, T0)]
    for t in (0.0, 0.33, 0.66, 1.0):
        x, y0, y1, z = rim(t)
        fat = 9 if t == 1.0 else 6
        for m in (-1, 1):
            for i in range(3):
                wire(w, P(m * x, y0 + (y1 - y0) * i / 3, z), P(m * x, y0 + (y1 - y0) * (i + 1) / 3, z), fat * K, hue)
        for y in (y0, y1):
            wire(w, P(-x, y, z), P(x, y, z), fat * K, hue)
    a, b = rim(0), rim(1)
    for i in range(7):
        r = i / 6
        for m in (-1, 1):
            wire(w, P(m * a[0], a[1] + (a[2] - a[1]) * r, a[3]), P(m * b[0], b[1] + (b[2] - b[1]) * r, b[3]), 5 * K, hue)
    for i in range(1, 5):
        r = i / 5 * 2 - 1
        for q in (1, 2):
            wire(w, P(r * a[0], a[q], a[3]), P(r * b[0], b[q], b[3]), 5 * K, hue)
        wire(w, P(r * a[0], a[1], a[3]), P(r * a[0], a[2], a[3]), 5 * K, W.BLUE)
    for m in (-1, 1):                                            # legs, and the handle
        wire(w, P(m * 34, -56, 50), P(m * 38, -40, 16), 8 * K, W.BLUE)
        wire(w, P(m * 30, 56, 50), P(m * 30, 58, 16), 8 * K, W.BLUE)
        wire(w, P(m * 38, -40, 18), P(m * 30, 58, 18), 8 * K, W.BLUE)
        wire(w, P(m * 48, -72, 128), P(m * 44, -98, 140), 8 * K, W.BLUE)
        for y in (-40, 58):
            odd = funny and m > 0 and y > 0
            g = f if not odd else W.unit(f * 0.15 + s)
            w.plate(P(m * (38 if y < 0 else 30), y, 8 if not odd else 14), np.cross(u, g), g, (17 * K, 8 * K, 17 * K), C if odd else W.BLUE)
    wire(w, P(-46, -98, 140), P(46, -98, 140), 12 * K, C)
    w.part = "shopping"
    for i in range(load):
        x, y, z = ((-14, -20, 72), (16, 24, 74), (-10, 42, 76), (12, -36, 74), (0, 6, 112), (-20, 10, 104))[i]
        w.plate(P(x, y, z), W.unit(s + f * 0.3 * (i % 3 - 1)), W.unit(u + f * 0.3 * (i % 2)), tuple(K * q for q in ((26, 22, 38), (22, 30, 26), (30, 18, 44))[i % 3]), W.TEAMS[i % 3])
    return P, u, f, s


def shopper(w, P, u, f, s, hue, K):
    w.part = "shopper"
    q = lambda x, y, z: P(x, -136 + y, z)
    w.plate(q(0, 0, 40), f, u, (34 * K, 20 * K, 68 * K), W.BLUE)
    w.plate(q(0, 0, 108), f, u, (44 * K, 26 * K, 62 * K), hue)
    w.plate(q(0, 2, 158), f, u, (26 * K, 26 * K, 28 * K), W.BLUE)
    for m in (-1, 1):
        wire(w, q(m * 28, 0, 126), q(m * 26, 34, 140), 13 * K, hue)


def pyramid(w):
    """Tins, and the one from the bottom."""
    p, u, f, s = at(0.23, 3.42, 0)
    w.part = "tin"
    r = 21.0

    def tin(c, ax, hue):
        a, b = W.tangent_pair(ax)
        for i in range(6):
            t = math.tau * (i + 0.5) / 6
            o = a * math.cos(t) + b * math.sin(t)
            w.plate(c + o * r * 0.86, o, ax, (r * 0.92, 5, 44), hue)
        for z in (-1, 1):
            w.plate(c + ax * z * 23, ax, a, (r * 1.2, 4, r * 1.2), W.BLUE)

    n = 6
    for j in range(n):
        for a in range(n - j):
            for b in range(2 if j < 5 else 1):
                if j == 0 and a == 2 and b == 0:
                    continue
                shake = 0.05 * j * j
                c = p + f * (a - (n - j - 1) / 2) * 45 + s * (b - 0.5) * 45 + u * (26 + 50 * j)
                tin(c + f * shake * 9 + s * shake * 5 * math.sin(3 * a), W.unit(u + f * 0.07 * j * math.sin(2 * a + j)), (C, A)[(a + j) % 2])
    tin(p - s * 118 - f * 60 + u * 30, W.unit(u + s * 0.4), C)


def floor(w):
    w.part = "floor"
    m = 44
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 46))
        if min(abs(lat - q) for q in LATS) * G0 < 14:
            continue
        for i in range(c):
            e = math.tau * (i + 0.5 * (j % 2)) / c
            p, u, f, s = at(lat, e, -14)
            w.plate(p, u, f, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), W.BLUE if (i + j) % 7 else A)
            if (3 * i + 5 * j) % 14 == 0:
                w.sow(p + u * 7, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "sign"                                              # hanging over the aisles, on nothing much
    for k in range(4):
        for i in range(5):
            p, u, f, s = at((LATS[k] + LATS[k + 1]) / 2, math.tau * i / 5 + 0.5 * k, 340)
            for q in (-1, 0, 1):
                w.plate(p + s * q * 48, f, s, (62, 8, 45), C if q else B)
            for q in (-1, 1):
                w.plate(p + s * q * 60 + u * 62, f, u, (5, 5, 62), W.BLUE)


#          which aisle, where round it, which way, load, funny
CARTS = ((-0.69, 0.6, 0.0, 5, False), (-0.69, 2.4, 0.0, 3, False), (-0.69, 4.5, math.pi, 6, False), (-0.23, 1.2, 0.0, 6, False), (-0.23, 5.2, math.pi, 4, False), (0.23, 0.4, 0.62, 5, True), (0.23, 5.0, 0.0, 4, False),
         (0.69, 1.6, 0.0, 6, False), (0.69, 3.3, math.pi, 2, False), (0.69, 5.6, 0.0, 5, False))


def build(w):
    for i, (lat, e, turn, load, funny) in enumerate(CARTS):
        K = 0.92
        P, u, f, s = trolley(w, lat, e, 0, turn, W.TEAMS[1] if not funny else C, K, load, funny)
        shopper(w, P, u, f, s, W.TEAMS[i % 3], K)
    for z in (-1, 1):                                            # and at each end, the ones that have been put back
        for i in range(6):
            trolley(w, z * 1.33, math.tau * i / 6, 0, 0.0, B if i % 2 else A, 0.86, 0)
    pyramid(w)
    shelves(w)
    floor(w)
    land.first(w, "trolley", "shopper", "shopping", "tin", "sign", "goods", "shelf", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 22, "radius": 1000, "distance": 0.98, "centreOrigin": True, "fov": 64},
    "aisle": look(at(-0.23, 0.72, 190)[0], at(-0.23, 1.30, 90)[0], 90),
    "funny": look(at(0.23, 0.92, 170)[0], at(0.23, 0.45, 70)[0], 84),
    "tins": look(at(0.20, 2.95, 210)[0], at(0.23, 3.40, 130)[0], 82),
    "over": look(at(0.69, 1.05, 420)[0], at(0.66, 1.65, 80)[0], 88),
    "end": look(Y * 1000 + X * 200, Y * 470, 76, X),
}
PARTS = {"nucleus": "Druse", "membrane": "Rails", "cytoplasm": ("Coin", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
