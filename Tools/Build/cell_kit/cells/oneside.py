"""A broad band bent round the core and joined to itself with three half turns, so that it has one side and one edge.

Nothing on it is ever underneath. Ants walk it in single file, and the file is twice as long as the band: fly with them for one lap
and you are where you started, on the other face; fly two and you are home. The edge is one unbroken rail tied in a knot.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "oneside"
SEED = 81
NAME = "One Side"
DESCRIPTION = "A road round the core with only one side. Follow the ants for a lap and you will find yourself on the back of where you began. Go round again and you are home."
PARTS = {"nucleus": "Bottomrow", "membrane": "Foam", "cytoplasm": ("Helix", "even"), "sky": "Mostofithere"}
ORIGIN = {
    "maker": "a colony of ants that built a road out of prisms and, by luck or not, joined it with a twist",
    "today": "ants link into bridges (the Ant Bridge cell); none lays a road others can use",
    "needs": "a trail that a colony thickens where it is walked, until it is a road",
}
AX = W.unit(np.array([0.36, 0.82, 0.45]))
_U, _V = W.tangent_pair(AX)
R0, HALF, TWISTS = 800.0, 262.0, 3


def frame(ph):
    """At ph round the core (two laps come home): middle, the way it runs, the way across, the way it faces."""
    o = _U * math.cos(ph) + _V * math.sin(ph)
    t = -_U * math.sin(ph) + _V * math.cos(ph)
    f = TWISTS * ph / 2 + 0.5
    across = o * math.cos(f) + AX * math.sin(f)
    return o * R0, t, across, np.cross(t, across)


def at(ph, x, h=0.0):
    c, _t, a, n = frame(ph)
    return c + a * x * HALF + n * h


def band(w):
    rows, cols = 118, 13
    for i in range(rows):
        for j in range(cols):
            ph, x = (i + 0.5) * math.tau / rows, (j + 0.5) / cols * 2 - 1
            lane = abs(j - cols // 2)
            p, n = at(ph, x), frame(ph)[3]
            u = at(ph + math.pi / rows, x) - at(ph - math.pi / rows, x)
            v = at(ph, x + 1 / cols) - at(ph, x - 1 / cols)
            if lane in (2, 5) and i % 4 in (1, 2):           # windows, in four rows, to dive through
                continue
            s = ((i / rows) * 6 + 0.55 * abs(x)) % 3         # chevrons: the same read from either end, so they join up
            w.part = "road"
            w.plate(p, n, u, (np.linalg.norm(v) * 0.86, 9, np.linalg.norm(u) * 0.87), W.BLUE if s % 1 < 0.09 else W.TEAMS[int(s)])
    w.part = "rail"                                          # the one edge: two laps long
    P = [at(ph, 1.0) + frame(ph)[2] * 22 for ph in np.linspace(0, 2 * math.tau, 520, endpoint=False)]
    w.rod(P, 26, 22, 33, lambda k, n: W.BLUE if k % 11 == 10 else W.TEAMS[k * 3 // n], normal=lambda p: p, closed=True)
    w.part = "kerb"
    for k in range(148):
        ph = k * 2 * math.tau / 148
        c, t, a, n = frame(ph)
        q = at(ph, 1.0) + a * 46
        w.add(q, W.frame(a, n), (13, 13, 20), W.TEAMS[(k * 3 // 148 + 1) % 3])


def ant(w, ph, x, side, team, load):
    c, t, a, n = frame(ph)
    n = n * side
    a = np.cross(n, t)
    g = lambda f, s, h: at(ph, x) + t * f + a * s + n * (h + 8)
    w.part = "ant"
    for f, h, r, long, rows in ((-62, 40, 25, 60, 4), (-14, 34, 13, 34, 2), (28, 37, 21, 40, 3)):
        for i in range(rows):
            q = (i + 0.5) / rows * 2 - 1
            rr = r * math.sqrt(max(0.1, 1 - (q * 0.92) ** 2))
            w.ring(g(f + q * long / 2, 0, h), t, rr, long / rows * 0.86, 8, 7, W.BLUE if f < -50 and i % 2 else team, face="out")
    for m in (-1, 1):
        w.part = "leg"
        for k, (f0, f1) in enumerate(((2, 46), (-12, -14), (-26, -70))):
            step = 10 * math.sin(k * 2.1 + m + ph * 9)
            w.rod([g(f0, 12 * m, 36), g((f0 + f1) / 2, 44 * m, 60), g(f1 + step, 72 * m, 6)], 7, 7, 32, team, normal=t)
        w.part = "antenna"
        w.rod([g(48, 9 * m, 46), g(72, 24 * m, 74), g(104, 30 * m, 60)], 6, 6, 27, team, normal=n)
    if load:                                                 # it carries a leaf over its back
        w.part = "leaf"
        o = W.TEAMS[(W.TEAMS.index(team) + 1) % 3]
        for i in range(-2, 3):
            for j in range(3 - abs(i) // 2):
                w.plate(g(26 + 27 * i, 4 * math.sin(i), 84 + 30 * j + 5 * abs(i)), a, n, (24, 5, 26), W.BLUE if j == 0 and i == 0 else o)


def file(w):
    count = 22
    for k in range(count):
        s = (k + 0.4) * 2 * math.tau / count                 # evenly along the DOUBLED road, so on both faces
        ph, side = (s, 1) if s < math.tau else (s - math.tau, -1)
        ant(w, s if side > 0 else ph, 0.0, side, W.TEAMS[k % 3], k % 2 == 0)


def ground(w):
    """The core is their nest: low rings of spoil round every door, and beaten paths from door to door."""
    rng = np.random.default_rng(SEED)
    doors = D.scatter(rng, 24, 0.55)
    w.part = "path"
    done = set()
    for i, d in enumerate(doors):
        for j in np.argsort(-(doors @ d))[1:4]:
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            e = doors[j]
            g = math.acos(float(d @ e))
            side = W.unit(np.cross(d, e))
            P = [(d * math.sin((1 - t) * g) + e * math.sin(t * g)) / math.sin(g) + side * 0.05 * math.sin(math.pi * 2 * t) for t in np.linspace(56 / (430 * g), 1 - 56 / (430 * g), 14)]
            for m in (-1, 1):
                w.rod([W.unit(p + side * 0.026 * m) * 432 for p in P], 10, 7, 25, W.TEAMS[(i + j) % 3], normal=W.unit)
    for i, d in enumerate(doors):
        u, v = W.tangent_pair(d)
        w.part = "door"
        for r, h, n in ((25, 13, 8), (38, 8, 13), (50, 4, 11)):
            for k in range(n):
                a = (k + 0.5 * (r == 38)) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                w.plate(d * (428 + h) + o * r, W.unit(d + o * (0.8 if r > 30 else -0.7)), np.cross(d, o), (12, 7, math.tau * r / n * 0.84), W.BLUE if r == 25 else W.TEAMS[i % 3])
    for k, d in enumerate(W.fibonacci(70)):
        if (doors @ d).max() < math.cos(0.20):
            w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def ladders(w):
    """Living ropes from the nest up to the road, and ropes thrown on from the road's edge into the open, ants strung along each."""
    rng = np.random.default_rng(SEED + 4)
    for k in range(34):
        ph = k * 2 * math.tau / 34
        c, t, a, n = frame(ph)
        p = at(ph, 1.0) + a * 60
        out = k % 2 == 0
        if out:
            q = p + a * 200 + t * 160 * math.sin(k) + n * 130 * math.cos(1.7 * k)
        else:
            q = W.unit(p + t * 200) * 446
        P = B.bezier([p, p + a * 90, (p + q) / 2 + t * 140, q], 40)
        P = np.array([x for x in P if 446 < np.linalg.norm(x) < 1130])
        if len(P) < 12:
            continue
        team = W.TEAMS[k % 3]
        w.part = "rope"
        for m in (0, 1):
            Q = []
            for i in range(1, len(P) - 1):
                z = W.unit(P[i + 1] - P[i - 1])
                u, v = W.tangent_pair(z)
                f = m * math.pi + 0.45 * i
                Q.append(P[i] + (u * math.cos(f) + v * math.sin(f)) * 9)
            w.rod(Q, 9, 8, 25, W.BLUE if m else team, normal=n)
        w.part = "climber"
        for i in range(4, len(P) - 4, 6):
            z = W.unit(P[i + 1] - P[i - 1])
            u, v = W.tangent_pair(z)
            g = rng.uniform(0, math.tau)
            o = u * math.cos(g) + v * math.sin(g)
            b = np.cross(z, o)
            e = W.TEAMS[(k + 1 + i // 12) % 3]
            for f, s in ((-19, 17), (0, 10), (15, 13)):
                w.add(P[i] + o * 25 + z * f, W.frame(z, o), (s, s, 15), e)
            for h in (-1, 1):
                for f in (-9, 3, 14):
                    w.add(P[i] + o * 23 + z * f + b * h * 16, W.frame(b * h + o * 0.5, z), (4, 4, 15), e)


def adrift(w):
    """Small bands of the same kind, one half turn each, tumbling in the open."""
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    n = 0
    for _ in range(5000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1090)
        if not rm.free(p, 62):
            continue
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        w.part = "little band"
        for k in range(17):
            a = k * math.tau / 17
            o, t = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            f = a / 2
            w.plate(p + o * 38, np.cross(t, o * math.cos(f) + ax * math.sin(f)), t, (22, 5, 12), W.BLUE if k % 6 == 5 else W.TEAMS[(n + k // 6) % 3])
        rm.see()
        n += 1
        if n >= 58:
            break


def build(w):
    band(w)
    file(w)
    ground(w)
    ladders(w)
    adrift(w)
    B.plots(w, W.LEDGE, 10, parts=("road",))
    B.plots(w, W.BASKET, 9, parts=("rail",))
    B.plots(w, W.WATER, 9, air=(700, 1090))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (AX * 1700 + _U * 900).tolist(), "target": [0, 0, 0], "fov": 60},
    "march": {"pos": (at(0.35, 0.30, 150)).tolist(), "target": at(0.80, 0.0, 30).tolist(), "fov": 88},
    "edge": {"pos": (at(2.6, 1.5, 120)).tolist(), "target": at(3.2, 0.7, 0).tolist(), "fov": 88},
    "side": {"pos": (_V * 1850 + AX * 300).tolist(), "target": [0, 0, 0], "fov": 60},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "MossCampion", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Beetle", "Time"), ("Dragonfly", "Time"), ("Wisp", "Space"), ("Spore", "Charge"))]
HIVES = []
