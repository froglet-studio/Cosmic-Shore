"""Thirteen solids, and each has inside it the one it was cut from.

Take a shape with every face alike. Slice its corners off, all by the same amount, and if you stop at the right moment every edge comes out equal.
Archimedes found thirteen that work, and wrote them down, and the book was lost. It took nineteen hundred years to find them all again. There were still thirteen.
"""
import itertools
import math

import numpy as np

import land
import world as W

KEY = "solids"
SEED = 1319
NAME = "Thirteen and No More"
DESCRIPTION = "Thirteen great cages hang round the world, every edge of a cage the same length, and each one holds the simpler shape it was carved from. In by a square, round the solid in the middle, out by a triangle. No two are alike, and there will never be another."
ORIGIN = {
    "maker": "a crystal that is only allowed to grow by losing its corners",
    "today": "crystals here are lumps with a skin (Geode, Hopper Crystals)",
    "needs": "a frame with doors in it, and every door a different number of sides",
}
H = W.frame([0.51, 0.63, 0.59], [0.9, -0.3, -0.4])
G0 = 456.0
F = (1 + math.sqrt(5)) / 2
Q2 = math.sqrt(2)


def signs(v, order="all", keep=None):
    """Every way to write the three numbers: all six orders, or only the three that turn, with every choice of sign."""
    turns = list(itertools.permutations(range(3))) if order == "all" else [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    out = set()
    for p in turns:
        even = p in ((0, 1, 2), (1, 2, 0), (2, 0, 1))
        for s in itertools.product((1, -1), repeat=3):
            if keep and not keep(s, even):
                continue
            out.add(tuple(round(s[i] * v[p[i]] + 0.0, 9) for i in range(3)))
    return list(out)


def twist():
    """The sixty places one point goes when a twenty-sided die is turned every way it will fit, moved until its neighbours are all as far off as they can be."""
    ax = [W.unit(np.array(v, float)) for v in signs((0, 1, F), "turn")]

    def turn(a, q):
        K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        return np.eye(3) + math.sin(q) * K + (1 - math.cos(q)) * K @ K
    G = [np.eye(3)]
    gens = [turn(ax[0], math.tau / 5), turn(ax[1], math.tau / 5), turn(ax[2], math.tau / 5)]
    grew = True
    while grew:
        grew = False
        for a in list(G):
            for g in gens:
                m = a @ g
                if all(np.abs(m - q).max() > 1e-6 for q in G):
                    G.append(m)
                    grew = True
    G = np.array(G)
    near = lambda p: np.sort(np.linalg.norm(G[1:] @ p - p, axis=1))[0]
    rng = np.random.default_rng(5)
    best = max((W.unit(rng.normal(size=3)) for _ in range(400)), key=near)
    step = 0.2
    while step > 1e-10:
        for _ in range(60):
            p = W.unit(best + step * rng.normal(size=3))
            if near(p) > near(best):
                best = p
        step *= 0.7
    return [tuple(q) for q in G @ best]


T3 = 1.839286755214161
CUT = [                                                          # its corners, how many edges it should have, and what it was cut from
    (signs((1, 1, 3), "all", lambda s, e: s[0] * s[1] * s[2] > 0), 18, "tetra"),
    (signs((1, 1, 0)), 24, "cube"),
    (signs((0, 1, 2)), 36, "octa"),
    (signs((Q2 - 1, 1, 1)), 36, "cube"),
    (signs((1, 1, 1 + Q2)), 48, "octa"),
    (signs((1, 1 + Q2, 1 + 2 * Q2)), 72, "cube"),
    (signs((1, 1 / T3, T3), "all", lambda s, e: (s[0] * s[1] * s[2] > 0) == e), 60, "cube"),
    (signs((0, 0, F)) + signs((0.5, F / 2, F * F / 2), "turn"), 60, "dodeca"),
    (signs((0, 1, 3 * F), "turn") + signs((1, 2 + F, 2 * F), "turn") + signs((F, 2, 2 * F + 1), "turn"), 90, "icosa"),
    (signs((0, 1 / F, 2 + F), "turn") + signs((1 / F, F, 2 * F), "turn") + signs((F, 2, F + 1), "turn"), 90, "dodeca"),
    (signs((1, 1, F ** 3), "turn") + signs((F * F, F, 2 * F), "turn") + signs((2 + F, 0, F * F), "turn"), 120, "icosa"),
    (signs((1 / F, 1 / F, 3 + F), "turn") + signs((2 / F, F, 1 + 2 * F), "turn") + signs((1 / F, F * F, 3 * F - 1), "turn") + signs((2 * F - 1, 2, 2 + F), "turn") + signs((F, 3, 2 * F), "turn"), 180, "dodeca"),
    (twist(), 150, "icosa"),
]
SEEDS = {
    "tetra": (signs((1, 1, 1), "all", lambda s, e: s[0] * s[1] * s[2] > 0), 6),
    "cube": (signs((1, 1, 1)), 12),
    "octa": (signs((1, 0, 0)), 12),
    "dodeca": (signs((1, 1, 1)) + signs((0, 1 / F, F), "turn"), 30),
    "icosa": (signs((0, 1, F), "turn"), 30),
}


def shape(points, edges):
    """Corners, edges and faces. An edge joins any two corners that are as near as corners get."""
    V = np.array(sorted(set(tuple(np.round(p, 7)) for p in points)))
    D = np.linalg.norm(V[:, None] - V[None], axis=2) + 9 * np.eye(len(V))
    E = [(i, j) for i in range(len(V)) for j in range(i) if D[i, j] < D.min() * 1.0005]
    assert len(E) == edges, (len(V), len(E), edges)
    near = {i: [] for i in range(len(V))}
    for i, j in E:
        near[i].append(j)
        near[j].append(i)
    faces = {}
    for i in near:
        for a, b in itertools.combinations(near[i], 2):
            n = np.cross(V[a] - V[i], V[b] - V[i])
            if np.linalg.norm(n) < 1e-6:
                continue
            n = n / np.linalg.norm(n)
            h = V @ n
            if h[i] < 0:
                n, h = -n, -h
            if h.max() > h[i] + 1e-5:
                continue
            faces[tuple(sorted(np.flatnonzero(h > h[i] - 1e-5)))] = n
    assert len(V) - len(E) + len(faces) == 2
    return V, E, [(np.array(f), n) for f, n in faces.items()]


SPOTS = [W.unit(H @ d) for d in W.fibonacci(13)]
ORDER = [8, 1, 5, 0, 10, 3, 12, 7, 2, 11, 4, 9, 6]               # so that plain ones stand beside busy ones


def place(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.7 * k
    x = a * math.cos(t) + b * math.sin(t)
    up = W.unit(d + 0.35 * x)
    x = W.unit(x - up * (x @ up))
    r = 122 + 5.5 * math.sqrt(len(CUT[ORDER[k]][0]))
    return d * (795 + 62 * math.cos(2.4 * k)), np.array([x, np.cross(up, x), up]), r


SIDES = {3: 0, 4: 1, 5: 2, 6: 2, 8: 0, 10: 0}


def cage(w, k):
    P, edges, seed = CUT[ORDER[k]]
    V, E, faces = shape(P, edges)
    c, A, r = place(k)
    size = np.linalg.norm(V[0])
    V = V / size * r @ A
    L = np.linalg.norm(V[E[0][0]] - V[E[0][1]])
    w.part = "edge"
    for i, j in E:
        m = (V[i] + V[j]) / 2
        g = W.unit(V[j] - V[i])
        n = max(1, round((L - 15) / 30))
        for q in range(n):
            w.plate(c + V[i] + g * (7.5 + (L - 15) * (q + 0.5) / n), m, g, (8, 8, (L - 15) / n * 0.93), W.BLUE)
    w.part = "corner"
    for v in V:
        w.plate(c + v * 1.01, v, W.tangent_pair(W.unit(v))[0], (12, 12, 12), W.TEAMS[(k + 1) % 3])
    w.part = "pane"
    for f, n in faces:                                           # a frame round every door, one colour to a number of sides
        n = n @ A
        m = V[f].mean(0)
        o = sorted(f, key=lambda i: math.atan2((V[i] - m) @ np.cross(n, W.unit(V[f[0]] - m)), (V[i] - m) @ W.unit(V[f[0]] - m)))
        s = len(o)
        hue = W.TEAMS[SIDES[s]]
        deep = L / (2 * math.tan(math.pi / s))                   # from the middle of the face to an edge
        band = min(24.0, deep * 0.55)
        for q in range(s):
            a, b = V[o[q]], V[o[(q + 1) % s]]
            g = W.unit(b - a)
            inn = W.unit(m - (a + b) / 2)
            wide = L - 2 * (8 + band / 2) * math.tan(math.pi / s) - 7
            if wide < 6:
                continue
            cuts = max(1, round(wide / 34))
            for z in range(cuts):
                w.plate(c + (a + b) / 2 + inn * (8 + band / 2) + g * wide * ((z + 0.5) / cuts - 0.5) - n * 2, n, g, (band * 0.90, 4.5, wide / cuts * 0.93), hue)
    # what it was, before
    V, E, faces = shape(*SEEDS[seed])
    V = V / np.linalg.norm(V[0]) * r * 0.36 @ A
    L = np.linalg.norm(V[E[0][0]] - V[E[0][1]])
    w.part = "seed"
    for i, j in E:
        g = W.unit(V[j] - V[i])
        n = max(1, round(L / 27))
        for q in range(n):
            w.plate(c + V[i] + g * (6 + (L - 12) * (q + 0.5) / n), V[i] + V[j], g, (8, 8, (L - 12) / n * 0.94), W.TEAMS[(k + 2) % 3])


def ground(w):
    """The same trick done to the ball: six great circles, and the thirty-two pieces they make."""
    ax = [W.unit(H @ np.array(v, float)) for v in ((0, 1, F), (0, 1, -F), (1, F, 0), (1, -F, 0), (F, 0, 1), (F, 0, -1))]
    n = 2250
    for i, d in enumerate(W.fibonacci(n) @ H.T):
        q = [a @ d for a in ax]
        near = int(np.argmin(np.abs(q)))
        off = abs(q[near]) * G0
        w.part = "floor"
        if off < 15:
            w.part = "circle"
            w.plate(d * (G0 - 6), d, W.unit(np.cross(ax[near], d)), (25, 12, 29), W.TEAMS[near % 3])
            continue
        five = max(abs(v) for v in q) > 0.85 and min(abs(v) for v in q) > 0.05 and sum(1 for v in q if abs(v) > 0.85) == 1
        ring = int(off / 27) % 3 == 1
        w.plate(d * (G0 - 14), d, W.unit(np.cross(ax[near], d)), (25, 5, 28), W.TEAMS[(near + 1) % 3] if five and ring else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    for k in range(13):
        cage(w, k)
    ground(w)
    land.first(w, "corner", "edge", "seed", "pane", "circle", "floor")


def by(k, u, v, q, fov=78):
    c, A, r = place(k)
    d = W.unit(c)
    a, b = W.tangent_pair(d)
    return {"pos": (c + a * u + b * v + d * q).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "football": by(0, 310, 60, 60),
    "great": by(2, -60, 320, 40),
    "busiest": by(9, 330, 60, 50),
    "twist": by(6, 60, -320, 60),
    "inside": by(9, 95, 40, -30, 100),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Constellation", "cytoplasm": ("Splinter", "streams"), "sky": "Library"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Ray", "Space", 5), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
