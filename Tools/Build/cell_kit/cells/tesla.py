"""There is a painted line on the floor. There is a sign, too, with a picture on it of a man who did not read the sign.

Your hair will tell you before anything else does.
"""
import math

import numpy as np

import land
import world as W

KEY = "tesla"
SEED = 1613
NAME = "Stand Well Clear"
DESCRIPTION = "Nine towers of wound copper stand in the dark with a great metal ring on the head of each, and lightning is jumping off all of them at once. The bolts fork as they go, some to the floor, some to the next tower, and some to nothing at all. Fly between two towers under the arc that joins them, and if it gets too much there is a cage where nothing can touch you."
ORIGIN = {
    "maker": "somebody who wanted to do away with wires",
    "today": "lightning here was caught in glass after it struck (Lightning Glass)",
    "needs": "the stroke itself, standing still, at the size it feels",
}
H = W.frame([0.50, 0.65, 0.57], [0.85, -0.11, -0.51])
G0 = 456.0
N = 9
_ALL = W.fibonacci(N + 1) @ H.T
CAGE = _ALL[4]
SPOTS = np.delete(_ALL, 4, axis=0)
TALL = [300 + 46 * ((k * 2) % 3) for k in range(N)]


def hoop(w, c, up, r, size, n, hue, turn=0.0, tilt=0.0):
    a, b = W.tangent_pair(up)
    for i in range(n):
        e = math.tau * (i + turn) / n
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, W.unit(o + up * tilt), np.cross(up, o), (size[0], size[1], math.tau * r / n * 0.95), hue)


def coil(w, k):
    d = SPOTS[k]
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall = TALL[k]
    w.part = "drum"                                              # a flat spiral of thick pipe at the bottom
    a, b = W.tangent_pair(d)
    P = [d * (G0 + 14 + 9 * t) + (a * math.cos(9.4 * math.pi * t / 1.5) + b * math.sin(9.4 * math.pi * t / 1.5)) * (58 + 62 * t) for t in np.linspace(0, 1, 260)]
    P = W.resample(np.array(P), 34)
    for j in range(len(P) - 1):
        g = P[j + 1] - P[j]
        L = np.linalg.norm(g)
        w.plate((P[j] + P[j + 1]) / 2, d, g / L, (13, 13, L * 0.95), trim)
    w.part = "coil"
    m = int(tall / 15.5)
    for j in range(m):
        band = j % 6 == 0
        hoop(w, d * (G0 + 8 + 15.5 * (j + 0.5)), d, 33, (11.5, 9), 7, W.BLUE if not band else hue, 0.5 * (j % 2))
    w.part = "neck"
    for j in range(2):
        hoop(w, d * (G0 + tall + 14 + 17 * j), d, 20, (15, 7), 5, trim)
    w.part = "crown"                                             # the ring that it all piles up in
    c = d * (G0 + tall + 52)
    for j in range(8):
        e = math.tau * j / 8
        r = 70 + 27 * math.cos(e)
        n = round(math.tau * r / 31)
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(q) + b * math.sin(q)
            u = o * math.cos(e) + d * math.sin(e)
            w.plate(c + o * r + d * 27 * math.sin(e), u, np.cross(d, o), (19.5, 6, math.tau * r / n * 0.95), hue)
    for i in range(5):
        q = math.tau * i / 5
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * 28, d, o, (9, 7, 32), trim)
    w.plate(c, a, d, (12, 12, 44), trim)


def path(p, q, rough, rng, deep=5):
    """Halve it, push the middle aside, and do that again to the halves."""
    P = [p, q]
    for level in range(deep):
        out = [P[0]]
        for x, y in zip(P, P[1:]):
            L = np.linalg.norm(y - x)
            m = (x + y) / 2 + rng.normal(size=3) * L * rough
            out += [m, y]
        P = out
    return np.array(P)


def bolt(w, P, hue, wide, part="bolt", taper=0.0):
    P = P[np.linalg.norm(P, axis=1) > G0 - 4]
    if len(P) < 3:
        return
    Q = W.resample(P, 29)
    for j in range(len(Q) - 1):
        g = Q[j + 1] - Q[j]
        L = np.linalg.norm(g)
        if L < 7:
            continue
        g = g / L
        k = wide * (1 - taper * j / len(Q))
        w.part = part
        w.plate((Q[j] + Q[j + 1]) / 2, W.tangent_pair(g)[0], g, (k, k * 0.8, L * 0.97), hue)


def forks(w, P, hue, n, rng, size=0.34):
    for i in range(n):
        j = int(len(P) * (0.22 + 0.6 * (i + rng.uniform()) / n))
        g = W.unit(P[min(len(P) - 1, j + 5)] - P[j])
        s = W.unit(np.cross(g, rng.normal(size=3)))
        L = np.linalg.norm(P[-1] - P[0]) * size * rng.uniform(0.6, 1.1)
        end = P[j] + (g * 0.8 + s * 0.75) * L
        if np.linalg.norm(end) < G0 + 20:
            end = W.unit(end) * (G0 + 40)
        F = path(P[j] + s * 9, end, 0.115, rng, 4)
        bolt(w, F, hue, 7.5, "fork", 0.55)
        if i % 2 == 0:
            m = len(F) // 2
            t = W.unit(np.cross(g, s))
            bolt(w, path(F[m] + t * 7, F[m] + (g + t) * L * 0.33, 0.12, rng, 3), hue, 5.5, "fork", 0.4)


def lightning(w):
    rng = np.random.default_rng(SEED)
    crown = [SPOTS[k] * (G0 + TALL[k] + 52) for k in range(N)]
    done = set()
    for k in range(N):
        d = SPOTS[k]
        hue = W.TEAMS[(k + 2) % 3]
        near = [int(j) for j in np.argsort(-(SPOTS @ d))[1:3]]
        for j in near[:2]:                                       # across to the neighbour, bowed up over the gap
            if (min(j, k), max(j, k)) in done:
                continue
            done.add((min(j, k), max(j, k)))
            g = SPOTS[j] - d * (SPOTS[j] @ d)
            h = d - SPOTS[j] * (SPOTS[j] @ d)
            p, q = crown[k] + W.unit(g) * 104, crown[j] + W.unit(h) * 104
            m = W.unit(p + q) * (np.linalg.norm(p + q) / 2 + 175)
            P = np.vstack([path(p, m, 0.085, rng, 5), path(m, q, 0.085, rng, 5)[1:]])
            bolt(w, P, W.BLUE, 15)
            forks(w, P, hue, 4, rng, 0.26)
        a, b = W.tangent_pair(d)
        for i in range(2):                                       # down to the floor, on the far side from anybody
            e = 2.2 * k + 2.6 * i
            o = a * math.cos(e) + b * math.sin(e)
            t = W.unit(d + o * (0.62 + 0.12 * i))
            P = path(crown[k] + o * 104 - d * 6, t * (G0 - 2), 0.10, rng, 5)
            bolt(w, P, W.BLUE, 13)
            forks(w, P, hue, 3, rng)
            w.part = "scorch"
            x, y = W.tangent_pair(t)
            for z in range(7):
                q = math.tau * z / 7 + i
                v = x * math.cos(q) + y * math.sin(q)
                w.plate(t * (G0 - 6) + v * 30, t, v, (9, 7, 33 if z % 2 else 46), hue)
        e = 2.2 * k + 4.4                                        # and up, at nothing
        o = a * math.cos(e) + b * math.sin(e)
        P = path(crown[k] + d * 32 + o * 62, crown[k] + d * 215 + o * 225, 0.115, rng, 5)
        bolt(w, P, hue, 10, "bolt", 0.5)
        forks(w, P, hue, 3, rng, 0.45)


def cage(w):
    """Bars all round, a door left open and a chair. Three bolts have come to it and gone round the outside."""
    d = CAGE
    a, b = W.tangent_pair(d)
    c = d * (G0 + 150)
    R = 138.0
    w.part = "bar"
    for i in range(16):
        e = math.tau * i / 16
        o = a * math.cos(e) + b * math.sin(e)
        P = np.array([c + (o * math.cos(q) + d * math.sin(q)) * R for q in np.linspace(-1.12, 1.40, 40)])
        if i in (0, 1):
            P = P[24:]
        P = W.resample(P, 33)
        for j in range(len(P) - 1):
            g = W.unit(P[j + 1] - P[j])
            u = W.unit(P[j] - c)
            w.plate((P[j] + P[j + 1]) / 2, W.unit(u - g * (u @ g)), g, (8, 8, 32), W.BLUE)
    for q, hue in ((-0.75, W.TEAMS[0]), (-0.05, W.TEAMS[1]), (0.62, W.TEAMS[2])):
        r = (R + 8) * math.cos(q)
        n = round(math.tau * r / 34)
        for i in range(n):
            e = math.tau * i / n
            if q < 0.3 and (e < 0.62 or e > 6.1):
                continue
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * r + d * (R + 8) * math.sin(q), o, np.cross(d, o), (13, 8, math.tau * r / n * 0.95), hue)
    w.part = "chair"
    m = d * (G0 + 32)
    w.plate(m + d * 34, d, a, (44, 8, 44), W.TEAMS[1])
    w.plate(m + d * 66 - a * 21, a, d, (44, 7, 54), W.TEAMS[1])
    for x in (1, -1):
        for y in (1, -1):
            w.plate(m + a * 17 * x + b * 17 * y + d * 14, a, d, (8, 8, 30), W.TEAMS[1])
    rng = np.random.default_rng(SEED + 9)
    for i in range(3):
        e = 1.6 + 1.7 * i
        o = a * math.cos(e) + b * math.sin(e)
        p = c + (o * 0.62 + d * 0.8) * 390
        q = c + W.unit(o * 0.8 + d * 0.6) * (R + 26)
        P = path(p, q, 0.10, rng, 5)
        bolt(w, P, W.BLUE, 13)
        forks(w, P, W.TEAMS[i], 3, rng, 0.4)


def ground(w):
    """Concrete, with a line round each of them that you are asked not to cross."""
    S = np.vstack([SPOTS, CAGE])
    A = H[:, 1]
    f, s = H[:, 0], H[:, 2]
    m = 46
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 38))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            c = np.arccos(np.clip(S @ d, -1, 1)) * G0
            k = int(np.argmin(c))
            line = 178 < c[k] < 208
            w.part = "floor"
            w.plate(d * (G0 - (12 if line else 18)), d, np.cross(A, o), (28.5, 6, math.tau * r / n * 0.95), (W.TEAMS[k % 3] if (i + j) % 2 else W.BLUE) if line else W.BLUE)
            if c[k] > 215 and (i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        coil(w, k)
    cage(w)
    lightning(w)
    ground(w)
    land.first(w, "crown", "chair", "bar", "bolt", "neck", "drum", "coil", "fork", "scorch", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, far, h, th, e=0.0, fov=86):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(e) + b * math.sin(e)) * far, d * (G0 + th), fov, d)


_j = int(np.argsort(-(SPOTS @ SPOTS[2]))[1])
_q = W.unit(SPOTS[2] + SPOTS[_j])
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "coil": by(0, 470, 300, 260, 0.9),
    "between": look(_q * 740 + W.unit(np.cross(SPOTS[2], SPOTS[_j])) * 400, _q * 760, 96),
    "up": by(5, 210, 60, 330, 3.0, 96),
    "cage": look(CAGE * 760 + W.tangent_pair(CAGE)[0] * 420 + W.tangent_pair(CAGE)[1] * 120, CAGE * 640, 84),
    "inside": look(CAGE * 600 - W.tangent_pair(CAGE)[0] * 60, CAGE * 680 + W.tangent_pair(CAGE)[0] * 200, 100),
}
PARTS = {"nucleus": "Windings", "membrane": "Secretbase", "cytoplasm": ("Thunderstorm", "clumps"), "sky": "Spiral"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 8), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 4), ("Hummingbird", "Time", 4))]
HIVES = []
