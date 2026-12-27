"""Balls that all touch, with a smaller one in every gap, and a smaller one in every gap that leaves.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "roomforasmaller"
SEED = 3126
NAME = "There Is Always Room for a Smaller One"
DESCRIPTION = "Somebody put the core in a round box and then put in the biggest ball that would fit beside it, and then the next biggest, until they would not go in any more. But there were gaps, so they got some smaller ones. There were gaps between those. Every ball here touches all its neighbours and squashes none of them, and it could go on for ever, and the box would never be quite full. They are only hoops, so you can fly in and out of any of them. Go through from a big one to a small one to a smaller one and see where you have to stop."
ORIGIN = {
    "maker": "somebody packing, who could not leave it alone",
    "today": "round things here never touch but the once",
    "needs": "a gap, and something exactly its size",
}
G0 = 456.0
H = W.frame([0.30, 0.48, 0.82], [-0.28, 0.84, -0.46])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

BOX = 1098.0


def pack(n):
    """Always the largest ball that still fits: found on a cloud of points, then slid about until it touches."""
    rng = np.random.default_rng(SEED)
    P = rng.normal(size=(60000, 3))
    P *= (rng.uniform(470 ** 3, 1090 ** 3, 60000) ** (1 / 3) / np.linalg.norm(P, axis=1))[:, None]
    free = np.minimum(np.linalg.norm(P, axis=1) - G0 - 8, BOX - np.linalg.norm(P, axis=1))
    out = []

    def gap(c):
        r = np.linalg.norm(c, axis=1)
        g = np.minimum(r - G0 - 8, BOX - r)
        for q, s in out:
            g = np.minimum(g, np.linalg.norm(c - q, axis=1) - s)
        return g
    for _ in range(n):
        c = P[int(np.argmax(free))]
        step = 60.0
        for _ in range(26):
            t = c + rng.normal(size=(160, 3)) * step
            t = np.vstack([c[None], t])
            g = gap(t)
            c = t[int(np.argmax(g))]
            step *= 0.74
        r = float(gap(c[None])[0])
        out.append((c, r))
        free = np.minimum(free, np.linalg.norm(P - c, axis=1) - r)
    return out


BALLS = pack(62)


def ballish(w, c, r, k):
    """A ball made of hoops, with an open end toward the core and another away from it."""
    hue = (C if k % 4 else B) if r > 300 else A if r > 165 else B
    axis = W.unit(c)
    s, f = W.tangent_pair(axis)
    size = 62 if r > 300 else 46 if r > 165 else 34
    rows = max(5, round(math.pi * r / size) | 1)
    w.part = "big" if r > 300 else "middling" if r > 165 else "small" if r > 62 else "smaller"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        n = max(4, round(math.tau * r * math.cos(lat) / size))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = axis * math.sin(lat) + (s * math.cos(q) + f * math.sin(q)) * math.cos(lat)
            if j % 2 or (r > 100 and j in (0, rows - 1)):
                continue                                          # hoops only, so that you can see out and through
            w.plate(c + d * (r - 6), d, np.cross(axis, d), (math.pi * r / rows * 0.92, 8, math.tau * r * math.cos(lat) / n * 0.92), hue if i % 6 else W.BLUE)


def cast(w):
    w.part = "people"
    big = [(c, r) for c, r in BALLS if r > 120]
    for k, (c, r) in enumerate(big[:14]):
        d = W.unit(np.cross(W.unit(c), X + Y * 0.3)) if k % 2 else W.unit(c)
        q = W.unit(d * 0.75 + W.unit(np.cross(d, Z)) * 0.65)
        f = W.unit(np.cross(q, X + Z * 0.4))
        person(w, c + q * (r + 2), q, f, (A, B, C)[k % 3], (B, C, A)[k % 3], ((2.7, 0.4), (0.4, 0.4), (1.5, 1.5))[k % 3], 0.95)
    c, r = BALLS[-4]               # one that got in and cannot get out
    u = W.unit(c)
    person(w, c - u * 40, u, W.unit(np.cross(u, X)), C, A, (2.9, 2.9), 0.9)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    cast(w)
    for k, (c, r) in enumerate(BALLS):
        if r > 17:
            ballish(w, c, r, k)
    core(w)
    land.first(w, "people", "big", "middling", "small", "smaller", "core")
    beds(w, G0 - 4)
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




_big, _next = BALLS[0], BALLS[1]
_mid = [b for b in BALLS if 90 < b[1] < 165][0]
SHOTS = {
    "whole": look(W.unit(_big[0] + _next[0]) * 1105, X * 0, 112, Y),
    "inside": look(_big[0] - W.unit(np.cross(_big[0], Y)) * _big[1] * 0.75, _big[0] + W.unit(np.cross(_big[0], Y)) * _big[1], 112, W.unit(_big[0])),
    "between": look(_mid[0] * 1.0 + W.unit(np.cross(_mid[0], Z)) * (_mid[1] + 210), _mid[0], 100, Y),
    "back": look(-W.unit(_big[0]) * 1090, X * 0, 108, Y),
    "side": look(X * 1080 + Y * 100, X * 300, 104, Y),
    "top": look(Y * 1090 + X * 60, Y * 300, 108, X),
}
PARTS = {"nucleus": "Orrery", "membrane": "Lace", "cytoplasm": ("Ring", "clumps"), "sky": "Edge"}
FLORA = [
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 4), ("Swallow", "Space", 4), ("Beetle", "Mass", 3), ("Dragonfly", "Time", 4))]
HIVES = []
