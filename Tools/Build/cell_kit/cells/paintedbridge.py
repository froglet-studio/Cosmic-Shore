"""His grandfather started at that end.
"""
import math

import numpy as np

import land
import world as W

KEY = "paintedbridge"
SEED = 2213
NAME = "By Then the Other End Wants Doing"
DESCRIPTION = "A great iron bridge goes all the way round, in diamonds, on sixteen stone feet, and they are painting it. They have been round before. Behind them it is bright and wet, and in front of them it is dull and flaking, and there is one place where the new paint meets the old and nobody looks at it for long. Fly through the middle where the trains go, out between the struts, and find the seven people with the brushes."
ORIGIN = {
    "maker": "engineers, once, and painters ever since",
    "today": "a thing that is made here is finished, and somebody goes home",
    "needs": "a bridge with no ends to it, and quite a lot of the one colour",
}
R = 905.0
G0 = 454.0
H = W.frame([0.24, 0.92, 0.30], [0.94, -0.26, 0.04])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 8                                                            # towers
FEW = 6                                                          # bays from one tower to the next
WET = 0.54                                                       # how much of the ring is new, from angle nought


def at(e, y=0.0, h=0.0):
    """Up is away from the core. (place, up, along, across)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (R + h) + Y * y, g, Z * math.cos(e) - X * math.sin(e), Y


def tall(t):
    """How deep the ironwork is: deep at a tower, shallow half way over. t runs round in bays."""
    s = abs(math.remainder(t, FEW)) / (FEW / 2)
    return 74 + 132 * (1 - s) ** 1.25


def paint(e, k=0):
    e = e % math.tau
    if e < math.tau * WET:
        return C
    return B if k % 3 else W.BLUE                                # flaking


def strut(w, p, q, fat, e, side, lattice=False):
    v = W.unit(q - p)
    L = np.linalg.norm(q - p)
    m = np.cross(v, side)
    n = max(1, round(L / 62))
    for i in range(n):
        c = p + v * L * (i + 0.5) / n
        hue = paint(e, i)
        if lattice:                                              # two flats and a zigzag
            for z in (-1, 1):
                w.plate(c + W.unit(m) * z * fat * 0.5, W.unit(m), v, (fat * 0.7, 6, L / n * 0.95), hue)
        else:
            for z in (-1, 1):
                w.plate(c + W.unit(m) * z * fat * 0.44, W.unit(m), v, (fat * 0.92, 6, L / n * 0.95), hue)
                w.plate(c + side * z * fat * 0.44, side, v, (fat * 0.70, 6, L / n * 0.95), hue)


def bridge(w):
    bays = N * FEW
    mid = 0.0
    P = lambda t, y, z: at(math.tau * t / bays, y * (92 + 0.24 * tall(t) * (1 if z < 0 else 0.4)), z * tall(t) + mid)[0]
    for t in range(bays):
        e = math.tau * (t + 0.5) / bays
        for y in (-1, 1):
            w.part = "chord"
            strut(w, P(t, y, 1), P(t + 1, y, 1), 25, e, Y)
            strut(w, P(t, y, -1), P(t + 1, y, -1), 33, e, Y)
            w.part = "strut"
            up = t % 2 == 0
            strut(w, P(t, y, -1 if up else 1), P(t + 1, y, 1 if up else -1), 19, e, Y, True)
            strut(w, P(t, y, 1 if up else -1), P(t + 1, y, -1 if up else 1), 14, e, Y, True)
        w.part = "tie"
        g = at(math.tau * t / bays)[2]
        for z in (-1, 1):
            strut(w, P(t, -1, z), P(t, 1, z), 13, e, g, True)
        if t % FEW == 0:
            w.part = "tower"
            for y in (-1, 1):
                strut(w, P(t, y, -1), P(t, y, 1), 46, e, Y)
            strut(w, P(t, -1, 1), P(t, 1, -0.1), 13, e, g, True)
            strut(w, P(t, 1, 1), P(t, -1, -0.1), 13, e, g, True)
    w.part = "track"                                             # the reason for all of it
    n = 150
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        p, u, f, s = at(e, 0, -20)
        w.plate(p, u, s, (18, 8, 124), W.BLUE)
        for z in (-1, 1):
            w.plate(p + s * z * 34 + u * 9, u, f, (7, 8, math.tau * (R - 20) / n * 0.95), A)


def feet(w):
    """Stone, wide at the bottom, standing in the water on the core."""
    w.part = "foot"
    for k in range(N):
        e = math.tau * k / N
        for z in (-1, 1):
            top, u, f, s = at(e, z * 140, -206)
            base = W.unit(X * math.cos(e) + Z * math.sin(e) + Y * z * 0.27) * (G0 - 6)
            v = W.unit(top - base)
            L = np.linalg.norm(top - base)
            for j in range(5):
                r = 50 - 5.5 * j
                for i in range(8):
                    t = math.tau * (i + 0.5 * (j % 2)) / 8
                    a = W.unit(f - v * (f @ v))
                    o = a * math.cos(t) + np.cross(v, a) * math.sin(t)
                    w.plate(base + v * L * (j + 0.5) / 5 + o * r, o, v, (math.tau * r / 8 * 0.92, 9, L / 5 * 0.93), W.BLUE if (i + j) % 4 else A)


def train(w, e0, cars=5):
    """The ten past eleven, across the join."""
    w.part = "train"
    for k in range(cars):
        e = e0 - k * 0.165
        p, u, f, s = at(e, 0, 34)
        front = k == 0
        for z in (-1, 1):
            for j in range(4):
                y = -51 + 34 * j
                w.plate(p + s * z * 41 + f * y - u * 12, s, f, (34, 7, 32), A)
                w.plate(p + s * z * 41 + f * (y - 17) + u * 18, s, u, (8, 7, 26), W.BLUE)
                w.plate(p + s * z * 24 + f * y + u * 38, W.unit(u + s * z * 0.4), f, (38, 7, 32), A if not front else B)
            for y in (-46, 46):
                w.plate(p + s * z * 34 + f * y - u * 36, s, f, (17, 8, 26), W.BLUE)
        w.plate(p + f * 70 - u * 2, f, s, (54, 7, 76), B if front else A)
        if front:
            for h in range(3):
                w.plate(p + f * 40 + u * (56 + 22 * h), f, u, (21 + 4 * h, 21, 20), B)
            for i in range(6):
                q = p + f * (30 - 44 * i) + u * (112 + 9 * i)
                r = 15 + 5 * i
                for t in range(6):
                    o = s * math.cos(math.tau * t / 6) + u * math.sin(math.tau * t / 6)
                    w.plate(q + o * r, W.unit(o + f * 0.3), f, (r * 0.95, 6, 34), W.BLUE)


def person(w, c, u, f, hue, K=1.0, reach=None):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 19), f, u, (22 * K, 14 * K, 36 * K), W.BLUE)
    w.plate(P(0, 0, 54), f, u, (28 * K, 17 * K, 30 * K), hue)
    w.plate(P(0, 1, 81), f, u, (17 * K, 17 * K, 18 * K), W.BLUE)
    w.plate(P(0, 4, 93), u, f, (21 * K, 7 * K, 28 * K), hue)
    for z in (-1, 1):
        v = W.unit(f * 0.9 + u * (0.7 if z > 0 else -0.6) + s * z * 0.15)
        w.plate(P(z * 17, 2, 64) + v * 19 * K, s, v, (8 * K, 8 * K, 35 * K), hue)
        if z > 0:                                                # the brush
            q = P(z * 17, 2, 64) + v * 48 * K
            w.plate(q, s, v, (6 * K, 6 * K, 22 * K), W.BLUE)
            w.plate(q + v * 17 * K, W.unit(np.cross(v, s)), v, (19 * K, 9 * K, 14 * K), C)


def painters(w):
    """Seven, on planks, hung from the top on ropes, all of them at the place where it changes."""
    e1 = math.tau * WET
    w.part = "painter"
    spots = ((-0.13, -1, 40, 1), (0.03, -1, 10, 1), (-0.02, 1, 20, 1), (0.13, 1, -20, 1), (-0.17, 1, -30, 1), (0.18, -1, -40, 1), (0.0, 0, 122, 0))
    for i, (de, z, h, rope) in enumerate(spots):
        p, u, f, s = at(e1 + de, z * 186 if z else 0, h)
        inward = -s * z if z else f
        w.part = "painter"
        person(w, p + u * 6, u, inward, A if i % 2 else B, 1.05)
        w.part = "plank"
        w.plate(p, u, f, (44, 7, 126), W.BLUE)
        w.plate(p + f * 44 + u * 16, f, u, (22, 20, 24), C)      # the tin
        if rope:
            for t in (-1, 1):
                L = 130 - h
                w.plate(p + f * t * 58 + u * L / 2, s, u, (5, 5, L), W.BLUE)
    w.part = "drip"
    for i in range(16):
        p, u, f, s = at(e1 - 0.02 - 0.035 * (i % 8), (-1 if i % 2 else 1) * (150 + 3 * (i % 5)), -150 - 27 * (i % 4))
        w.plate(p, f, u, (7, 7, 30 - 4 * (i % 3)), C)


def water(w):
    w.part = "water"
    m = 42
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 46))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            hi = 6 * math.sin(7 * q + 9 * lat)
            w.plate(d * (G0 - 18 + hi), W.unit(d - g * 0.10 * math.cos(7 * q + 9 * lat)), g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), A if hi > 5.2 else W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    painters(w)
    train(w, math.tau * WET + 0.42)
    bridge(w)
    feet(w)
    water(w)
    land.first(w, "painter", "drip", "plank", "train", "tower", "chord", "track", "strut", "tie", "foot", "water")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


J = math.tau * WET
SHOTS = {
    "whole": look(Y * 900 + X * 560, Y * 40 - X * 40, 88, Z),
    "join": look(at(J - 0.1, 540, 60)[0], at(J, 0, 20)[0], 88, at(J)[1]),
    "painters": look(at(J - 0.26, 330, 150)[0], at(J + 0.03, 150, 50)[0], 82, at(J)[1]),
    "through": look(at(1.10, 18, 58)[0], at(1.75, 0, 30)[0], 100, at(1.2)[1]),
    "under": look(at(2.0, 330, -330)[0], at(2.36, 0, -20)[0], 96, at(2.2)[1]),
    "old": look(at(4.6, -430, 130)[0], at(5.0, 0, 0)[0], 90, at(4.8)[1]),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Itisallintheneck", "cytoplasm": ("Bolt", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Cattail", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Crane", "Mass", 2), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 4))]
HIVES = []
