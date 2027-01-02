"""Paths that never cross themselves, never repeat, and never leave.

Each was found by somebody trying to work out something plain, such as tomorrow's weather. A thing pushed by these few rules goes round one eye for
a while and then, for no reason anybody could have given in advance, crosses to the other. The road it wears has a shape all the same.
"""
import math

import numpy as np

import land
import world as W

KEY = "attractors"
SEED = 1123
NAME = "Never Twice the Same"
DESCRIPTION = "Nine roads worn by things that obey a rule and still cannot be foretold, each one long line that loops for ever and never meets itself. Fly round one eye of the great wings, guess when the road will cross to the other, and be wrong."
ORIGIN = {
    "maker": "a thing with three simple habits, followed for a very long time",
    "today": "swimmers here steer by what is near and leave no road (/fauna-motion)",
    "needs": "a path that is drawn and kept as it is flown",
}
H = W.frame([0.44, 0.58, 0.69], [0.9, 0.1, -0.4])
G0 = 456.0
RULES = {                                                        # the rule, where it starts, the step, how long it runs, and the way up
    "wings": (lambda x, y, z: (10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z), (1, 1, 20), 0.004, 5200, (0, 0, 1)),
    "fold": (lambda x, y, z: (-y - z, x + 0.2 * y, 0.2 + z * (x - 5.7)), (4, 0, 0), 0.02, 5200, (0, 0, 1)),
    "apple": (lambda x, y, z: ((z - 0.7) * x - 3.5 * y, 3.5 * x + (z - 0.7) * y, 0.6 + 0.95 * z - z ** 3 / 3 - (x * x + y * y) * (1 + 0.25 * z) + 0.1 * z * x ** 3), (0.1, 0, 0), 0.01, 4200, (0, 0, 1)),
    "three": (lambda x, y, z: (-1.89 * x - 4 * y - 4 * z - y * y, -1.89 * y - 4 * z - 4 * x - z * z, -1.89 * z - 4 * x - 4 * y - x * x), (-1.48, -1.51, 2.04), 0.004, 4600, (1, 1, 1)),
    "lattice": (lambda x, y, z: (math.sin(y) - 0.19 * x, math.sin(z) - 0.19 * y, math.sin(x) - 0.19 * z), (1.1, 1.1, -0.01), 0.06, 4200, (1, 1, 1)),
    "scroll": (lambda x, y, z: (40 * (y - x), -12 * x - x * z + 28 * y, x * y - 3 * z), (-0.1, 0.5, -0.6), 0.0016, 5400, (0, 0, 1)),
}
ORDER = ("wings", "fold", "three", "apple", "scroll", "lattice", "wings", "three", "fold")
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
LENGTH = {"wings": 15500, "fold": 12500, "three": 13500, "apple": 13500, "scroll": 15500, "lattice": 12500}


def road(name):
    rule, p, h, n, up = RULES[name]
    f = lambda q: np.array(rule(*q))
    p = np.array(p, float)
    P = []
    for i in range(n + 900):
        k1 = f(p)
        k2 = f(p + h / 2 * k1)
        k3 = f(p + h / 2 * k2)
        k4 = f(p + h * k3)
        p = p + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if i >= 900:
            P.append(p)
    P = np.array(P)
    P -= (P.max(0) + P.min(0)) / 2
    z = W.unit(np.array(up, float))
    x = W.unit(np.cross(z, [0.3, -1.0, 0.1]))
    P = P @ np.array([x, np.cross(z, x), z]).T
    return P / np.linalg.norm(P, axis=1).max()


ROADS = {n: road(n) for n in RULES}


def one(w, k):
    name = ORDER[k]
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.7 * k + 0.5
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    R = 292.0 if name in ("wings", "fold", "scroll") else 262.0
    c = d * (R + 512)
    F = np.array([x, y, d]) if name != "fold" else np.array([x, W.unit(y + 0.8 * d), W.unit(d - 0.8 * y)])
    Q = c + (ROADS[name] * R) @ F
    S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    Q = Q[S < LENGTH[name]]
    P = W.resample(Q, 25)
    G = np.array([W.unit(v) for v in np.gradient(P, axis=0)])
    K = np.gradient(G, axis=0)
    local = (P - c) @ F.T
    p, q, r = (W.TEAMS[(k + i) % 3] for i in range(3))
    n = len(P)
    w.part = "road"
    for i in range(n):
        v = K[i] if np.linalg.norm(K[i]) > 0.03 else d - G[i] * (d @ G[i])
        side = W.unit(np.cross(G[i], v))                         # the road lies in the sheet it is weaving
        if name in ("wings", "scroll"):
            colour = p if local[i, 0] > 0 else q
        elif name == "fold":
            colour = q if local[i, 2] > 0.10 * R else p
        elif name == "apple":
            colour = q if math.hypot(local[i, 0], local[i, 1]) < 0.36 * R else p
        else:
            colour = (p, q, r)[int(np.argmax(local[i] @ np.array([[1, -.5, -.5], [0, .866, -.866], [0, 0, 0]])))]
        if i % 9 == 0:
            colour = W.BLUE
        w.plate(P[i], side, G[i], (9, 3.5, 23), colour)
    w.part = "traveller"                                         # the thing itself, at the end of its road so far
    g = G[-1]
    a, b = W.tangent_pair(g)
    at = P[-1] + g * 34
    for i in range(4):
        e = math.tau * i / 4
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(at + o * 12, W.unit(o + 0.4 * g), W.unit(g - 0.4 * o), (14, 4, 30), r)
        w.plate(at - g * 26 + o * 19, W.unit(o - 0.7 * g), W.unit(g + 0.7 * o), (11, 4, 14), W.BLUE)


def ground(w):
    """The oldest of them all, wound once round the world: one answer, then two by turns, then four, then no telling."""
    for i, d in enumerate(W.fibonacci(1350) @ H.T):
        w.part = "floor"
        w.plate(d * (G0 - 12), d, W.tangent_pair(d)[0], (30, 6, 30), W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.WATER)[(i // 41) % 3])
    m = 124
    for j in range(m):
        r = 2.82 + 1.17 * j / (m - 1)
        x = 0.4
        for _ in range(400):
            x = r * x * (1 - x)
        seen = []
        for _ in range(70):
            x = r * x * (1 - x)
            if all(abs(x - s) > 0.045 for s in seen):
                seen.append(x)
        e = math.tau * (j + 0.5) / m
        for s in seen:
            la = (s - 0.5) * 2.5
            d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            tall = 14 if len(seen) > 8 else 30 if len(seen) > 2 else 40
            w.part = "answer"
            w.plate(d * (G0 - 6 + tall / 2), d, t, (16, tall, math.tau * G0 * math.cos(la) / m * 0.86), W.TEAMS[0 if len(seen) <= 2 else 1 if len(seen) <= 8 else 2])


def build(w):
    for k in range(9):
        one(w, k)
    ground(w)
    land.first(w, "traveller", "road", "answer", "floor")


def by(k, out, up, th=80):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.7 * k + 0.5
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    c = d * 800
    return {"pos": (c + x * out[0] + y * out[1] + d * up).tolist(), "target": c.tolist(), "fov": th, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wings": by(0, (130, 480), 40),
    "fold": by(1, (60, 460), 160),
    "three": by(2, (420, 230), 90),
    "apple": by(3, (440, 180), 120),
    "eye": by(4, (120, 300), 20, 92),
}
PARTS = {"nucleus": "Orrery", "membrane": "Swirl", "cytoplasm": ("Repeatafterme", "streams"), "sky": "Fourways"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Firefly", "Charge", 7), ("Swallow", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
