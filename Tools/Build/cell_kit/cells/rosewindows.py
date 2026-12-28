"""Twelve rose windows standing in a round hall with no walls, and the light that comes through them lying in patterns on the floor.

The windows stand on the faces of a twelve-sided room, each with its own number of petals, from five to sixteen. Clustered columns rise
where three windows meet and open into ribs. The floor is the core: every tile of it takes the colour of the glass that light would have
come through to reach it, so each window is there twice.
"""
import math

import numpy as np

import world as W

KEY = "rosewindows"
SEED = 283
NAME = "Rose Windows"
DESCRIPTION = "A round hall of twelve great windows, no two alike. Fly out through the petals of one and in by the next, and look down to see all of them lying on the floor in light."
ORIGIN = {
    "maker": "a hive that builds each comb round a single middle, and lets no two combs come out the same",
    "today": "mass takes a team's colour whole, and no light passes through it to colour anything else (ECOSYSTEM 41.3.3)",
    "needs": "thin mass that light passes through, and a floor that keeps the colour that falls on it",
}
G = (1 + 5 ** 0.5) / 2
TILT = W.frame([0.42, 0.61, 0.67], [0.7, -0.6, 0.1])
WINDOWS = [TILT @ W.unit(np.array(v, float)) for v in ((0, 1, G), (0, 1, -G), (0, -1, G), (0, -1, -G), (1, G, 0), (1, -G, 0), (-1, G, 0), (-1, -G, 0),
                                                       (G, 0, 1), (G, 0, -1), (-G, 0, 1), (-G, 0, -1))]
PETALS = (12, 8, 10, 6, 16, 9, 7, 12, 8, 14, 5, 10)
CORNERS = []
for _i in range(12):
    for _j in range(_i):
        for _k in range(_j):
            a, b, c = WINDOWS[_i], WINDOWS[_j], WINDOWS[_k]
            if min(a @ b, b @ c, a @ c) > 0.4:
                CORNERS.append(W.unit(a + b + c))
FAR, SIZE = 800.0, 425.0


def glass(k, x, y):
    """The colour of window k at a place on it, 0 to 1 from the middle, or None where there is stone: what the floor asks."""
    r, a = math.hypot(x, y), math.atan2(y, x)
    n = PETALS[k]
    if r > 1.0:
        return None
    if r < 0.13:
        return W.TEAMS[(k + 2) % 3]
    turn = (a / math.tau * n) % 1
    if r < 0.60:                                                 # petals: two colours in each, and a mullion between
        if min(turn, 1 - turn) * math.tau * r / n < 0.022:
            return W.BLUE
        return W.TEAMS[k % 3] if r > 0.36 else W.TEAMS[(k + 1) % 3]
    c = (math.floor((a / math.tau * n) % n) + 0.5) / n * math.tau
    d = math.hypot(x - 0.78 * math.cos(c), y - 0.78 * math.sin(c))
    ring = round_size(n)
    return W.TEAMS[(k + 1) % 3] if d < ring * 0.5 else W.TEAMS[(k + 2) % 3] if d < ring else W.BLUE


def round_size(n):
    return min(0.165, 0.78 * math.sin(math.pi / n) * 0.92)


def window(w, k):
    d = WINDOWS[k]
    u, v = W.tangent_pair(d)
    n = PETALS[k]
    own, other, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    at = lambda r, a, up=0.0: d * (FAR + up) + (u * math.cos(a) + v * math.sin(a)) * r * SIZE
    way = lambda a: u * math.cos(a) + v * math.sin(a)
    flat = lambda q: d
    w.part = "rim"
    m = 48
    for r, up, wide, tall, team in ((1.0, 0, 22, 44, own), (0.945, 16, 12, 14, W.BLUE), (0.61, 0, 13, 26, other)):
        c = max(20, round(m * r))
        for i in range(c):
            a = math.tau * i / c
            w.plate(at(r, a, up), way(a), np.cross(d, way(a)), (tall, wide, math.tau * r * SIZE / c * 0.93), team)
    w.part = "tracery"
    for i in range(n):
        a = math.tau * i / n
        w.rod([at(r, a) for r in np.linspace(0.17, 0.585, 6)], 11, 20, 36, W.BLUE, normal=flat)
        mid = a + math.pi / n
        half = math.pi / n
        for s in (-1, 1):                                        # the pointed head of each petal
            pts = [at(0.44 + 0.135 * math.sin(t * math.pi / 2), mid + s * half * 0.90 * math.cos(t * math.pi / 2) ** 0.8) for t in np.linspace(0, 1, 6)]
            w.rod(pts, 8, 14, 26, other, normal=flat)
    big = round_size(n)
    w.part = "round"
    foils = 3 + k % 3
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        c = at(0.78, a)
        out, side = way(a), np.cross(d, way(a))
        ringed = max(9, round(big * SIZE * math.tau / 30))
        w.ring(c, d, big * SIZE, 18, 9, ringed, third if i % 2 else own)
        for f in range(foils):
            b = math.tau * f / foils
            g = out * math.cos(b) + side * math.sin(b)
            w.plate(c + g * big * SIZE * 0.50, d, g, (big * SIZE * 0.42, 5, big * SIZE * 0.62), other if f % 2 or foils % 2 else W.BLUE)
    w.part = "glass"
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        for r, long, team in ((0.27, 0.12, other), (0.42, 0.13, own)):
            wide = 2 * math.tan(math.pi / n) * r * SIZE * 0.60
            if i % 2 == 0 or r > 0.3:                            # every other inner light is out, so a pilot can see through and slip by
                w.plate(at(r, a), d, way(a), (min(wide, 110), 4, long * SIZE), team)
        w.plate(at(0.905, a + math.pi / n), d, way(a + math.pi / n), (26, 5, 26), other)
    w.part = "eye"
    w.ring(at(0, 0), d, 0.13 * SIZE, 26, 10, 14, own)
    for i in range(6):
        a = math.tau * i / 6
        w.plate(at(0.065, a), d, way(a), (15, 5, 36), third)
    w.part = "ray"
    for i in range(0, n, 2 if n > 9 else 1):                     # the light itself, thin, from the petals towards the floor
        a = math.tau * (i + 0.5) / n
        p, q = at(0.40, a, -26), d * 470 + way(a) * 105
        w.rod([p + (q - p) * t for t in np.linspace(0.02, 0.98, 9)], 5, 5, 62, own if i % 4 < 2 else other, normal=flat)
    for i in range(3):
        a = math.tau * i / 3 + k
        w.sow(at(1.0, a, 26), d, W.LEDGE)
        w.sow(at(1.03, a + 1, 0), way(a + 1), W.CLIMB)


def columns(w):
    for i, c in enumerate(CORNERS):
        u, v = W.tangent_pair(c)
        w.part = "column"
        for s in range(3):
            g = u * math.cos(math.tau * s / 3) + v * math.sin(math.tau * s / 3)
            w.rod([c * h + g * 15 for h in np.linspace(458, 900, 12)], 14, 14, 40, W.TEAMS[(i + s) % 3] if s else W.BLUE, normal=lambda q, g=g: g)
        for h, r in ((470, 34), (690, 28), (905, 36)):
            w.ring(c * h, c, r, 14, 8, 10, W.TEAMS[i % 3])
        w.part = "rib"
        for s in range(6):                                       # it opens like a palm against the wall
            g = u * math.cos(math.tau * s / 6 + 0.3) + v * math.sin(math.tau * s / 6 + 0.3)
            pts = [c * (912 + 190 * math.sin(t * math.pi / 2)) + g * (18 + 150 * (1 - math.cos(t * math.pi / 2))) for t in np.linspace(0, 1, 9)]
            w.rod(pts, 11, 9, 32, W.TEAMS[(i + s) % 3], normal=lambda q: q)
        w.sow(c * 925, c, W.BASKET)


def floor(w):
    w.part = "floor"
    P = W.fibonacci(2100)
    D = np.array(WINDOWS)
    F = [W.tangent_pair(d) for d in WINDOWS]
    for i, p in enumerate(P):
        k = int((D @ p).argmax())
        d, (u, v) = D[k], F[k]
        s = 1 / (0.60 * (p @ d))                                 # the window, thrown down on the floor a little smaller than the room
        x, y = (p @ u) * s, (p @ v) * s
        team = glass(k, x, y)
        g = W.unit(np.cross(d, p)) if math.hypot(x, y) > 0.02 else u
        w.plate(p * 440, p, g, (21, 6, 25) if team else (9, 5, 19), team or W.BLUE)
        if i % 41 == 0:
            w.sow(p * 447, p, W.BED)


def build(w):
    for k in range(12):
        window(w, k)
    columns(w)
    floor(w)


def seen(k, x, y, r, k2, r2, fov=86):
    u, v = W.tangent_pair(WINDOWS[k])
    p = WINDOWS[k] * r + u * x + v * y
    return {"pos": p.tolist(), "target": (WINDOWS[k2] * r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "window": {**seen(4, 120, -60, 1130, 4, 700, 92), "up": W.tangent_pair(WINDOWS[4])[0].tolist()},
    "inside": seen(0, 60, 260, 600, 8, 800, 92),
    "floor": seen(5, 170, 120, 760, 5, 440, 84),
    "column": seen(2, -330, 250, 700, 2, 700, 90),
}
PARTS = {"nucleus": "Vault", "membrane": "Upforthewedding", "cytoplasm": ("Valentine", "rays"), "sky": "Chapel"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Space"), ("Swift", "Charge"), ("Dragonfly", "Time"), ("Tern", "Mass"), ("WeaverBird", "Time"))]
HIVES = []
