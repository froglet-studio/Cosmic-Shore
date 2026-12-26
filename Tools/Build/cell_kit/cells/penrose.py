"""Two shapes of tile, and a floor that will never repeat.

Lay a fat one and a thin one edge to edge and obey one small rule at the corners, and you can go on for ever, and no part of the floor, moved over, will ever
lie down on top of another. It is easy to see that it has fives in it. It is quite hard to believe that the fives never line up.

It is made here by cutting. Each fat half tile becomes three smaller ones and each thin half becomes two, and then again, and again.
"""
import cmath
import math

import numpy as np

import land
import world as W

KEY = "penrose"
SEED = 1361
NAME = "Never the Same Floor Twice"
DESCRIPTION = "Six great round floors stand about the world, each laid with only two shapes of tile in a pattern that never repeats. Stars and roses of five turn up everywhere and never in step. Go through the open rose in the middle of one floor and look for the same place in the next."
ORIGIN = {
    "maker": "a layer of cells that divides by one rule and has forgotten how to count to six",
    "today": "every floor here repeats, or is thrown down by chance",
    "needs": "an order with no period, and eyes to miss it with",
}
H = W.frame([0.57, 0.62, 0.54], [0.8, -0.5, -0.3])
G0 = 456.0
F = (1 + math.sqrt(5)) / 2


def cut(times):
    """Ten half tiles round a point, cut and cut again. 0 is half of a thin rhomb, 1 half of a fat one."""
    T = []
    for i in range(10):
        b, c = cmath.rect(1, (2 * i - 1) * math.pi / 10), cmath.rect(1, (2 * i + 1) * math.pi / 10)
        T.append((0, 0j, c, b) if i % 2 == 0 else (0, 0j, b, c))
    for _ in range(times):
        N = []
        for kind, a, b, c in T:
            if kind == 0:
                p = a + (b - a) / F
                N += [(0, c, p, b), (1, p, c, a)]
            else:
                q, r = b + (a - b) / F, b + (c - b) / F
                N += [(1, r, c, a), (1, q, r, b), (0, r, q, a)]
        T = N
    whole = {}
    for kind, a, b, c in T:                                      # two halves with the same long or short side make a rhomb
        m = (b + c) / 2
        whole.setdefault((kind, round(m.real, 6), round(m.imag, 6)), []).append((a, b, c))
    return [(k[0], h[0][0], h[0][1], h[1][0], h[0][2]) for k, h in whole.items() if len(h) == 2]


TILES = cut(4)
R0 = 300.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def place(k):
    """Each floor stands well off the ball and leans, like a plate in a rack."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.7 + 1.1 * k
    x = a * math.cos(t) + b * math.sin(t)
    up = W.unit(d * (0.86 if k % 2 else 0.42) + np.cross(d, x))
    x = W.unit(x - up * (x @ up))
    return d * 805, np.array([x, np.cross(up, x), up])


def floor(w, k):
    c, A = place(k)
    size = R0 * (1.0, 0.86, 0.94, 0.8, 0.9, 1.0)[k]
    dome = (0.20, -0.18, 0.0, 0.24, -0.22, 0.12)[k]              # some are dished, one is flat
    fat, thin, vein = (W.TEAMS[(k + i) % 3] for i in range(3))

    def at(z, h=0.0):
        r = abs(z)
        return c + A[0] * z.real * size + A[1] * z.imag * size + A[2] * (dome * size * (1 - 2 * r * r) + h)

    def face(z):
        e = 0.02
        n = np.cross(at(z + e) - at(z - e), at(z + 1j * e) - at(z - 1j * e))
        return W.unit(n) if n @ A[2] > 0 else -W.unit(n)
    side = abs(TILES[0][1] - TILES[0][2]) * size
    for kind, a, b, a2, b2 in TILES:
        m = (a + b + a2 + b2) / 4
        if abs(m) < 0.15 or abs(m) > 0.90:                      # an open rose in the middle, and a ragged edge
            continue
        n = face(m)
        # a rhomb is as many strips as it needs, each parallel to one pair of its sides
        u, v = b - a, b2 - a
        g = at(m + u / 2) - at(m - u / 2)
        L = np.linalg.norm(g)
        g = W.unit(g)
        s = at(m + v / 2) - at(m - v / 2)
        s = s - g * (s @ g)
        high = np.linalg.norm(s)
        slide = (at(m + v / 2) - at(m - v / 2)) @ g
        s = W.unit(s)
        rows = 3 if kind else 2
        lift = 9.0 if kind else -9.0
        star = abs(math.sin(2.5 * cmath.phase(m) + 0.2)) > 0.86 and kind and 0.3 < abs(m) < 0.8
        w.part = "fat" if kind else "thin"
        for j in range(rows):
            f = (j + 0.5) / rows - 0.5
            w.plate(at(m) + n * lift + s * high * f * 0.90 + g * slide * f * 0.90, n, g, (high * 0.90 / rows * 0.90, 13 if kind else 7, L * 0.74 if kind else L * 0.66), vein if star else fat if kind else thin)
    seen = set()
    w.part = "lead"
    for kind, a, b, a2, b2 in TILES:                             # the lines between them, one to an edge
        for p, q in ((a, b), (b, a2), (a2, b2), (b2, a)):
            m = (p + q) / 2
            key = (round(m.real, 5), round(m.imag, 5))
            if key in seen or abs(m) < 0.10 or abs(m) > 0.93:
                continue
            seen.add(key)
            g = at(q) - at(p)
            L = np.linalg.norm(g)
            w.plate(at(m), face(m), W.unit(g), (4.5, 9, L * 0.74), W.BLUE)
    w.part = "rim"
    n = int(math.tau * size / 29)
    for i in range(n):
        z = cmath.rect(0.985, math.tau * i / n)
        w.plate(at(z), face(z), W.unit(at(z * cmath.rect(1, 0.02)) - at(z * cmath.rect(1, -0.02))), (13, 22, 26.5), vein if i % 10 < 5 else W.BLUE)
    w.part = "rose"
    for i in range(5):                                           # five petals standing up round the way through
        for q in range(3):
            t = math.tau * (i + 0.1) / 5
            z = cmath.rect(0.150 + 0.045 * q, t)
            u = W.unit(A[2] * (1.0 - 0.33 * q) + (A[0] * math.cos(t) + A[1] * math.sin(t)) * (0.25 + 0.55 * q))
            o = np.cross(u, A[0] * -math.sin(t) + A[1] * math.cos(t))
            w.plate(at(z, 34 + 13 * q), W.unit(o), u, (22 - 5 * q, 6, 30), vein if q % 2 else fat)


def tilers(w):
    """The two shapes on their own, loose, coming in to be laid."""
    rng = np.random.default_rng(SEED)
    for k in range(6):
        c, A = place(k)
        for i in range(11):
            e = math.tau * i / 11 + 0.3 * k
            o = A[0] * math.cos(e) + A[1] * math.sin(e)
            p = c + o * (R0 * 1.02 + 26 * (i % 3)) + A[2] * (55 + 31 * (i % 4)) * (1 if i % 2 else -1)
            if not 505 < np.linalg.norm(p) < 1130:
                continue
            kind = i % 2
            t = math.radians(72 if kind else 36)
            n = W.unit(A[2] + 0.7 * rng.normal(size=3))
            g = W.unit(np.cross(n, o))
            s = np.cross(n, g)
            L = 40.0
            rows = 2 if kind else 1
            w.part = "loose"
            for j in range(rows):
                f = (j + 0.5) / rows - 0.5
                w.plate(p + s * L * math.sin(t) * f + g * L * math.cos(t) * f, n, g, (L * math.sin(t) / rows * 0.93, 8, L), W.TEAMS[(k + (0 if kind else 1)) % 3])


def ground(w):
    """A ball cannot be laid this way either. It has twelve places where it gives up, and a star at each."""
    five = [W.unit(H @ np.array(v, float)) for v in [(0, s, t * F) for s in (1, -1) for t in (1, -1)] + [(s, t * F, 0) for s in (1, -1) for t in (1, -1)] + [(t * F, 0, s) for s in (1, -1) for t in (1, -1)]]
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        k = int(np.argmax([q @ d for q in five]))
        q = five[k]
        a, b = W.tangent_pair(q)
        r = math.acos(min(1, q @ d)) * G0
        e = math.atan2(d @ b, d @ a)
        arm = r * (1 + 0.55 * math.cos(5 * e))
        step = int(arm / 44)
        o = d * (q @ d) - q
        w.part = "star" if step < 4 else "floor"
        w.plate(d * (G0 - 13 + (5 if step == 1 else 0)), d, W.unit(o) if np.linalg.norm(o) > 1e-6 else a, (25, 6, 28), W.TEAMS[(k + step) % 3] if step in (1, 3) else W.BLUE)
        if i % 43 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 43) % 3])


def build(w):
    for k in range(6):
        floor(w, k)
    tilers(w)
    ground(w)
    land.first(w, "rose", "rim", "fat", "thin", "lead", "loose", "star", "floor")


def by(k, u, v, q, fov=80, look=0.0):
    c, A = place(k)
    return {"pos": (c + A[0] * u + A[1] * v + A[2] * q).tolist(), "target": (c + A[0] * look).tolist(), "fov": fov, "up": A[1].tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "floor": by(0, 60, -60, 330, 84),
    "low": by(2, -300, 60, 95, 88, 90),
    "rose": by(4, 25, 20, 190, 84),
    "under": by(5, 120, 90, -260, 84),
    "skim": by(3, 240, -120, 80, 92, -60),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Crazing", "cytoplasm": ("Sherd", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Firefly", "Charge", 6), ("Silkmoth", "Space", 5), ("Hummingbird", "Time", 4))]
HIVES = []
