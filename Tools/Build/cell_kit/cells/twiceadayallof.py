"""Two heaps of sea, one under the moon and one on the other side, and the ground that turns round inside them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twiceadayallof"
SEED = 3400
NAME = "It Is Not the Water That Moves"
DESCRIPTION = "Everybody says that the tide comes in. It does not. The sea is standing still, in two great heaps, one of them under the moon, because the moon is pulling at it, and one of them on the far side, where the moon can hardly reach. It is the ground that goes round. Twice a day it carries the harbour into a heap, with all its boats and somebody asleep in one of them, and twice a day it carries it out again and leaves the boats lying on their sides in the mud. The people on the wall say that the tide is late. Go out from the harbour to the top of the nearer heap, and you are as close to the moon as you can get in a boat."
ORIGIN = {
    "maker": "a moon that will not let go",
    "today": "two heaps of water and one ball turning in them",
    "needs": "six hours",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.95, -0.14, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def deep(a):
    """Where the top of the sea is, at an angle from the line to the moon."""
    return 512 + 418 * math.cos(a) ** 2 * (1 if a < math.pi / 2 else 0.88)


def sea(w):
    """One skin, in hoops about the line to the moon, each hoop one colour."""
    rows = 64
    for k in range(rows):
        a0, a1 = math.pi * k / rows, math.pi * (k + 1) / rows
        am = (a0 + a1) / 2
        n = max(6, round(math.tau * deep(am) * math.sin(am) / 50))
        hue = (A, A, W.BLUE, B, B, W.BLUE, C, W.BLUE)[k % 8]
        for i in range(n):
            q = math.tau * (i + 0.5 * (k % 2)) / n
            o = Z * math.cos(q) + Y * math.sin(q)
            t = Y * math.cos(q) - Z * math.sin(q)
            gate = min(abs((q - z + math.pi) % math.tau - math.pi) for z in (0.5, 2.6, 4.7))
            if gate < 0.20 and 0.45 < am < math.pi - 0.45:
                continue                                          # three ways in, right along it
            s = 7 * math.sin(6 * q + 0.8 * k)
            p0, p1 = (X * math.cos(a) + o * math.sin(a) for a in (a0, a1))
            p0, p1 = p0 * (deep(a0) + s), p1 * (deep(a1) + s)
            v = p1 - p0
            w.part = "sea"
            w.plate((p0 + p1) / 2, np.cross(v, t), t, (np.linalg.norm(v) * 0.94, 10, math.tau * deep(am) * math.sin(am) / n * 0.95), hue)


def moon(w):
    """The moon, as near as it can be got."""
    w.part = "moon"
    c = X * 1062
    r = 76.0
    for j in range(8):
        lat = math.pi * ((j + 0.5) / 8 - 0.5)
        n = max(5, round(math.tau * r * math.cos(lat) / 34))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            if np.linalg.norm(c + d * r) < 1125:
                w.plate(c + d * r, d, Z * math.cos(q) - X * math.sin(q), (math.pi * r / 8 * 0.95, 9, math.tau * r * math.cos(lat) / n * 0.93), C if (i * 5 + j * 3) % 7 else W.BLUE)


def boat(w, c, u, f, hue, lean=0.0):
    """A small boat with a mast."""
    s = np.cross(u, f)
    u, s = u * math.cos(lean) + s * math.sin(lean), s * math.cos(lean) - u * math.sin(lean)
    w.part = "boat"
    for z in (-1, 1):
        w.plate(c + s * z * 17 + u * 13, W.unit(s * z + u * 0.4), f, (22, 6, 82), hue)
        w.plate(c + s * z * 9 + f * 50 + u * 14, W.unit(s * z + f * 0.5), W.unit(f - s * z * 0.55), (20, 6, 30), hue)
    w.plate(c + u * 4, u, f, (26, 6, 80), W.BLUE)
    w.plate(c + u * 62 + f * 6, f, u, (7, 7, 84), W.BLUE)
    for g in range(3):
        w.plate(c + u * (38 + 22 * g) - f * (16 - 4 * g), s, f, (19, 5, 40 - 11 * g), C if hue != C else A)


def cast(w):
    for k, (a, q, hue) in enumerate(((0.16, 1.0, C), (0.55, 3.6, B), (math.pi - 0.2, 0.4, C), (math.pi - 0.62, 2.0, A), (0.85, 5.6, C))):
        o = Z * math.cos(q) + Y * math.sin(q)
        d = X * math.cos(a) + o * math.sin(a)
        u = W.unit(d)
        f = W.tangent_pair(u)[k % 2]
        boat(w, d * (deep(a) + 22), u, f, hue)
    for k in range(5):                                            # and the ones in the harbour, on their sides in the mud
        d = at(math.pi / 2 + 0.13 * (k - 2), 1, 0.10 + 0.05 * (k % 2))
        u = W.unit(d)
        boat(w, d * (G0 + 5), u, frame(math.pi / 2)[1] if k % 2 else Y, (B, C, A)[k % 3], 0.75 * (1 if k % 2 else -1))
    w.part = "quay"
    for i in range(13):
        q = math.pi / 2 + 0.075 * (i - 6)
        c = at(q, G0 + 22, -0.12)
        w.plate(c, Y, frame(q)[1], (44, 22, 33), B if i % 3 else W.BLUE)
    w.part = "people"
    for k, i in enumerate((-4, -1, 3)):
        q = math.pi / 2 + 0.075 * i
        c = at(q, G0 + 45, -0.12)
        person(w, c, W.unit(c), Y, (A, C, B)[k], (C, B, A)[k], ((0.3, 1.5), (0.3, 0.3), (2.3, 0.3))[k], 0.8)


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
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.45 * math.sin(2 * q)) < 0.16 else (W.BLUE, 0))


def build(w):
    cast(w)
    moon(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="moon")
    land.first(w, "people", "quay", "boat", "moon", "sea", "core")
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
    "whole": look(Z * 1010 + Y * 520 + X * 120, X * 60, 108, Y),
    "moon": look(X * 820 + Z * 480 + Y * 470, X * 960, 98, Y),
    "harbour": look(frame(math.pi / 2)[0] * 640 + Y * 260 + X * 150, frame(math.pi / 2)[0] * 470, 104, frame(math.pi / 2)[0]),
    "inside": look(X * 580 + Y * 120 + Z * 90, X * 700 - Z * 260, 112, Y),
    "far": look(X * -1060 + Y * 380 - Z * 330, X * -500, 102, Y),
    "gate": look((Z * math.cos(2.6) + Y * math.sin(2.6)) * 900 + X * 520, X * 220, 104, X),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Spacestation", "cytoplasm": ("Overhead", "layers"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.24},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Charge", 2), ("Firefish", "Time", 4), ("Chelmon", "Space", 4), ("Zalophus", "Mass", 2), ("Puffer", "Mass", 4))]
HIVES = []
