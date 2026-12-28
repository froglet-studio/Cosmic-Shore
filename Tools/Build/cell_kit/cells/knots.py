"""One rope, and every knot somebody could think of on the way.

A knot is only a curve that cannot find its way out of itself. The ones with names were found by people with cold hands, and then found again, much
later, by people with chalk. Both agree that you can tell one from another only by trying to undo it.
"""
import math

import numpy as np

import land
import world as W

KEY = "knots"
SEED = 1301
NAME = "Learning the Ropes"
DESCRIPTION = "A single rope as thick as a tree goes all the way round the world, and there are eight great knots in it. Follow it over and under itself, through the loops of a trefoil and a Turk's head, and see whether you come out facing the way you went in."
ORIGIN = {
    "maker": "a creature that holds on by being hard to undo",
    "today": "one knot here is a skeleton with its tail in its mouth (Serpent Knot)",
    "needs": "a line that goes on after the knot, to the next one",
}
H = W.frame([0.54, 0.60, 0.59], [0.9, -0.2, -0.5])
G0 = 456.0


def head(n):
    """A Turk's head: three strands plaited round a ring, over one and under the next, n times round."""
    return lambda t: np.array([(2 + math.cos(n * t)) * math.cos(3 * t), (2 + math.cos(n * t)) * math.sin(3 * t), 1.05 * math.sin(2 * n * t)]) / 3


def weave(a, b, c, p, q):
    """Three swings at once, each in its own direction and its own time."""
    return lambda t: np.array([math.cos(a * t + p), math.cos(b * t + q), 0.62 * math.cos(c * t)]) * 0.92


KNOTS = [
    ("trefoil", lambda t: np.array([math.sin(t) + 2 * math.sin(2 * t), math.cos(t) - 2 * math.cos(2 * t), -1.1 * math.sin(3 * t)]) / 3, 176),
    ("figure eight", head(4), 182),
    ("cinquefoil", lambda t: np.array([(2 + math.cos(5 * t)) * math.cos(2 * t), (2 + math.cos(5 * t)) * math.sin(2 * t), 1.1 * math.sin(5 * t)]) / 3, 180),
    ("three twist", weave(3, 2, 7, 0.7, 0.2), 176),
    ("turk", head(5), 192),
    ("stevedore", weave(3, 2, 5, 1.5, 0.2), 172),
    ("star", lambda t: np.array([(2 + math.cos(7 * t)) * math.cos(2 * t), (2 + math.cos(7 * t)) * math.sin(2 * t), 1.1 * math.sin(7 * t)]) / 3, 190),
    ("plait", head(7), 204),
]


def tour():
    """The eight places in an order that never goes far."""
    P = [W.unit(H @ d) for d in W.fibonacci(8)]
    best = None
    rng = np.random.default_rng(SEED)
    for _ in range(1500):
        o = [0] + list(1 + rng.permutation(7))
        L = sum(math.acos(max(-1, min(1, P[o[i]] @ P[o[(i + 1) % 8]]))) for i in range(8))
        if best is None or L < best[0]:
            best = (L, o)
    return [P[i] for i in best[1]]


SPOTS = tour()


def axes(k):
    """The knot's face looks out to one side, and its ends point back and on along the rope."""
    d = SPOTS[k]
    on = SPOTS[(k + 1) % 8] - SPOTS[k - 1]
    x = W.unit(on - d * (on @ d))
    lean = 0.45 * math.sin(1.9 * k)
    y = W.unit(d + np.cross(d, x) * lean)
    return d * (812 + 24 * math.cos(2.4 * k)), x, y, np.cross(x, y)


def smooth(P, n):
    P = [np.array(p) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    Q = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            Q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    Q.append(P[-2])
    return np.array(Q)


def opened(k):
    """The knot with its outermost bend cut, and the two ends led away. Nothing passes the cut, so it is still the same knot."""
    name, f, R = KNOTS[k]
    T = np.linspace(0, math.tau, 721)[:-1]
    P = np.array([f(t) for t in T])
    c, x, y, z = axes(k)
    low = int(np.argmin(P[:, 1] + 0.02 * np.abs(P[:, 0])))       # let it go at the bottom, where the rope comes and goes
    P = np.roll(P, -low, axis=0)
    gap = 26
    P = P[gap:-gap]
    if P[0][0] > P[-1][0]:
        P = P[::-1]
    Q = c + (P[:, :1] * x + P[:, 1:2] * y + P[:, 2:] * z) * R
    return Q


def rope(w):
    parts = [opened(k) for k in range(8)]
    for k in range(8):
        Q = parts[k]
        N = parts[(k + 1) % 8]
        c, x, y, z = axes(k)
        c2, x2, y2, z2 = axes((k + 1) % 8)
        a, b = Q[-1], N[0]
        out, back = W.unit(Q[-1] - Q[-6]), W.unit(N[5] - N[0])
        a1, b1 = a + out * 95, b - back * 95
        mid = []
        for i in range(1, 5):                                    # hung between them, and dipping
            t = i / 5
            d = W.unit(W.unit(a1) * (1 - t) + W.unit(b1) * t)
            r = np.linalg.norm(a1) * (1 - t) + np.linalg.norm(b1) * t
            mid.append(d * (r - 120 * math.sin(math.pi * t) + 34 * math.sin(math.tau * t + k)) + np.cross(d, W.unit(b1 - a1)) * 50 * math.sin(math.tau * t + 2 * k))
        link = smooth([Q[-8], a, a1] + mid + [b1, b, N[7]], 14)[14:-14]
        lay(w, Q, k, "knot")
        lay(w, link, k, "line")


def lay(w, P, k, part):
    """Three strands laid up together, each turning about the others."""
    P = W.resample(P, 17.0)
    G = W.unit(np.gradient(P, axis=0))
    n = np.zeros_like(P)
    v = W.tangent_pair(G[0])[0]
    for i in range(len(P)):
        v = W.unit(v - G[i] * (v @ G[i]))
        n[i] = v
    w.part = part
    for s in range(3):
        hue = (W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.BLUE)[s] if part == "knot" else (W.TEAMS[k % 3], W.BLUE, W.BLUE)[s]
        Q = []
        for i in range(len(P)):
            e = i * 0.33 + math.tau * s / 3
            Q.append(P[i] + (n[i] * math.cos(e) + np.cross(G[i], n[i]) * math.sin(e)) * 11.5)
        for i in range(len(P) - 1):
            m, c = (Q[i] + Q[i + 1]) / 2, (P[i] + P[i + 1]) / 2
            if np.linalg.norm(m) < G0 + 20:
                continue
            w.plate(m, m - c, Q[i + 1] - Q[i], (18.5, 15, np.linalg.norm(Q[i + 1] - Q[i]) * 0.93), hue)


def gear(w):
    """Blocks with a wheel in them, hooks, and iron rings, waiting on lines from nowhere."""
    for i, d in enumerate(W.fibonacci(22) @ H.T):
        r = 655 + 330 * ((i * 0.618) % 1.0)
        c = d * r
        if min(np.linalg.norm(c - axes(k)[0]) for k in range(8)) < 275:
            continue
        a, b = W.tangent_pair(d)
        t = 2.4 * i
        x = a * math.cos(t) + b * math.sin(t)
        z = np.cross(d, x)
        hue, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        w.part = "block"
        for g in (1, -1):                                        # two cheeks, egg-shaped
            for j, wide in enumerate((26, 38, 42, 36, 22)):
                w.plate(c + z * g * 15 + d * (j - 2) * 17, z * g, x, (15.5, 7, wide), hue)
        for j in range(10):                                      # the wheel, with a groove
            e = math.tau * j / 10
            o = x * math.cos(e) + d * math.sin(e)
            w.plate(c + o * 21, o, np.cross(z, o), (15, 5, 12), W.BLUE if j % 2 else other)
        w.part = "hook"
        w.plate(c + d * 49, z, d, (9, 9, 13), W.BLUE)
        w.rod([c - d * (44 + q * 9) + x * 0 for q in range(3)], 8, 8, 14, other, normal=z, fill=0.93)
        w.rod([c - d * 78 + (d * math.cos(e) + x * math.sin(e)) * 17 for e in np.linspace(0, 4.3, 14)], 8, 8, 12, other, normal=z, fill=0.92)
        w.part = "fall"
        for g in (1, -1):
            w.rod([c + x * g * 27, c + x * g * 27 + d * 90], 6, 6, 22, W.BLUE, normal=z, fill=0.9)


def ground(w):
    """The deck, with every spare line coiled down flat on it, sunwise, from the outside in."""
    C = W.fibonacci(17) @ H.T
    n = 2250
    for i, d in enumerate(W.fibonacci(n) @ H.T):
        k = int(np.argmax(C @ d))
        q = math.acos(min(1, C[k] @ d)) * G0
        s = np.cross(C[k], d)
        s = W.unit(s) if np.linalg.norm(s) > 1e-6 else W.tangent_pair(d)[0]
        if q < 152:
            continue
        w.part = "deck"
        f = W.unit(np.cross(H[:, 0], d))
        w.plate(d * (G0 - 14), d, f, (25, 5, 28), W.BLUE)
        if i % 43 == 0:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 43) % 3])
    for k, c in enumerate(C):
        a, b = W.tangent_pair(c)
        way = 1 if k % 2 else -1
        for j in range(6):
            r = 14 + 24.5 * j
            m = max(4, int(math.tau * r / 27))
            for i in range(m):
                e = way * math.tau * (i + 0.37 * j) / m
                g = a * math.cos(e) + b * math.sin(e)
                p = W.unit(c + g * (r + 24.5 * i / m) / G0)
                along = W.unit(np.cross(c, g) * way + g * 24.5 / (math.tau * r))
                w.part = "coil"
                w.plate(p * (G0 - 5), p, W.unit(along - p * (along @ p)), (21, 15, math.tau * (r + 12) / m * 0.88), W.TEAMS[k % 3] if (i + j) % 3 else W.BLUE)


def build(w):
    rope(w)
    gear(w)
    ground(w)
    land.first(w, "knot", "line", "hook", "block", "fall", "coil", "deck")


def by(k, u, v, q, fov=80):
    c, x, y, z = axes(k)
    return {"pos": (c + x * u + y * v + z * q).tolist(), "target": c.tolist(), "fov": fov, "up": y.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "trefoil": by(0, 40, 30, 340),
    "eight": by(1, -60, 60, 340),
    "turk": by(4, 60, -40, 340),
    "plait": by(7, 120, 60, 330),
    "line": by(2, 380, -40, 170),
}
PARTS = {"nucleus": "Anchors", "membrane": "Tieddown", "cytoplasm": ("Bakersdozen", "streams"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5))]
HIVES = []
