"""A serpent tied itself in one knot round the core, took its own tail in its mouth, and stayed. Only the bones are left.

The knot is the simplest there is, three crossings, and its middle is where the core sits. The spine runs along the
outside and the ribs hang from it towards the core, open below, so the whole length is one hall of ribs. The skull holds
the tail behind four long teeth.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import room
import world as W

KEY = "serpentknot"
SEED = 75
NAME = "Serpent Knot"
DESCRIPTION = "One enormous snake, knotted round the core with its tail in its mouth, long since bones. Fly the hall of its ribs for two whole laps, and mind the teeth where it ends."
PARTS = {"nucleus": "Skullgarden", "membrane": "Snakesladders", "cytoplasm": ("Bone", "braid"), "sky": "Parting"}
ORIGIN = {
    "maker": "a serpent that had no end and so could not be eaten; what was inside it starved",
    "today": "serpents swim and trace their own path; a fallen giant keeps its prisms",
    "needs": "a serpent that closes on itself, and bones that outlast the prisms round them",
}
AX = W.unit(np.array([0.28, 0.42, 0.86]))
_U, _V = W.tangent_pair(AX)
R0, R1 = 786.0, 200.0
SKULL = 0.030                                    # how much of the length the skull takes


def knot(s):
    t = (s % 1.0) * math.tau
    r = R0 + R1 * math.cos(3 * t)
    return (_U * math.cos(2 * t) + _V * math.sin(2 * t)) * r + AX * R1 * 1.25 * math.sin(3 * t)


_n = 4000
_P = np.array([knot(k / _n) for k in range(_n + 1)])
_L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]
LONG = float(_L[-1])


def spine(x):
    """The point x (0..1) of the way from the skull to the tail tip, by true length."""
    return knot(float(np.interp((x % 1.0) * LONG, _L, np.arange(_n + 1) / _n)))


def frame(x):
    c = spine(x)
    z = W.unit(spine(x + 0.0008) - spine(x - 0.0008))
    o = W.unit(c - z * (c @ z))
    return c, z, o, np.cross(z, o)


def girth(x):
    return float(np.interp(x, (0, 0.03, 0.09, 0.30, 0.62, 0.85, 0.96, 1), (70, 84, 112, 134, 130, 88, 40, 18)))


def colour(x):
    return int(x * 9 - 1e-6)


def bones(w):
    x, k = SKULL + 0.012, 0
    while x < 0.985:
        g = girth(x)
        c, z, o, b = frame(x)
        team = W.TEAMS[colour(x) % 3]
        next_ = W.TEAMS[(colour(x) + 1) % 3]
        pitch = 24 + g * 0.26
        top = c + o * g * 0.80
        w.part = "vertebra"
        w.add(top, W.frame(z, o), (12 + g * 0.22, 10 + g * 0.20, pitch * 0.74), team)
        if g > 26:
            w.part = "spine"                                 # the blade on its back, and a wing to either side
            w.rod([top + o * (9 + g * 0.12), top + o * (18 + g * 0.42) - z * g * 0.10], pitch * 0.46, 6, g * 0.32, W.BLUE, normal=b)
            for m in (-1, 1):
                w.plate(top + b * m * (11 + g * 0.25), W.unit(o + b * m * 0.35), b * m - z * 0.35, (pitch * 0.42, 6, g * 0.26), next_ if k % 2 else team)
            w.part = "rib"
            for m in (-1, 1):
                Q = []
                for t in np.linspace(0.30, 2.55, 13):
                    r = g * (1.0 + 0.05 * math.sin(2 * t)) * (1 if t < 2.0 else 1 - 0.10 * (t - 2.0))
                    Q.append(c + (o * math.cos(t) * 0.94 + b * m * math.sin(t)) * r - z * g * 0.30 * (t / 2.55) ** 1.5)
                w.rod(Q, 9 + g * 0.07, 9, max(20, g * 0.27), team, normal=lambda p, c=c: p - c, taper=lambda t: 1.15 - 0.55 * t)
        if k % 9 == 4 and 0.1 < x < 0.9:
            w.sow(c - o * g * 0.35, -o, W.BASKET)
            w.sow(top + b * (g * 0.5 + 24) + o * 8, o, W.LEDGE)
        x += pitch / LONG
        k += 1


def skull(w):
    """It lies on its own tail: a long wedge of plates, two eye rings, a jaw let down on its hinge, four teeth."""
    c, z, o, b = frame(0.004)
    z = -z                                                   # it faces back along the body, at the tail tip
    S = 2.6
    at = lambda f, s, u: c + (z * f + b * s + o * u) * S
    w.part = "skull"
    rows = [(-58, 40, 27), (-36, 47, 33), (-12, 44, 36), (12, 35, 32), (34, 29, 26), (55, 24, 20), (74, 15, 14)]
    for i, (f, wide, tall) in enumerate(rows):
        n = 13
        for k in range(n):
            a = (k + 0.5) / n * math.pi - math.pi / 2
            p = at(f, wide * math.sin(a), 6 + tall * math.cos(a))
            q = b * math.sin(a) / wide + o * math.cos(a) / tall
            if i in (2, 3) and k in (1, 2, 3, 9, 10, 11):
                continue                                     # the eye holes
            w.plate(p, q, z, (math.pi * (wide + tall) / 2 / n * S * 0.84, 7, 19 * S), W.BLUE if k == 6 else W.TEAMS[(i // 5 + 1) % 3])
    for m in (-1, 1):
        w.part = "eye"
        w.ring(at(0, m * 45, 26), W.unit(b * m + o * 0.35), 15 * S, 13, 12, 15, W.TEAMS[2], face="axis")
        w.part = "jaw"
        J = [at(-60, m * 44, -4), at(-30, m * 47, -26), at(5, m * 41, -42), at(40, m * 29, -50), at(74, m * 11, -52)]
        w.rod(J, 34, 22, 34, lambda i, n: W.BLUE if i == n - 1 else W.TEAMS[0], normal=o)
        w.part = "fang"
        for f, s, long in ((62, 19, 54), (40, 26, 26), (18, 32, 20)):
            p = at(f, m * s, 0)
            w.rod([p, p - o * long * 0.6 * S + z * 10, p - o * long * S - z * 24], 24, 22, 26, W.TEAMS[1], kind=lambda i, n, long=long: W.DANGER if long > 50 else W.PLAIN, normal=z, taper=lambda t: 1.2 - 0.75 * t)
        for f, s in ((60, 17), (44, 25), (26, 32)):
            p = at(f, m * s, -45)
            w.rod([p, p + o * 46], 16, 15, 23, W.TEAMS[1], normal=z)


def ground(w):
    """What it lies on: a shell of its own cast scales, big as doors, in curved rows, with a stray rib here and there."""
    field = D.wander(11, 1.3)
    lines = D.streams(field, 0.125, step=0.035, longest=44, shortest=6, seed=3)
    three = np.array([AX, _U, _V])
    w.part = "scale"
    for k, line in enumerate(lines):
        for i in range(1, len(line) - 1, 2):
            d = line[i]
            g = W.unit(line[i + 1] - line[i - 1])
            t = W.TEAMS[int(np.argmax(np.abs(three @ d)))]
            w.plate(d * 440, W.unit(d - g * 0.24), g, (31, 6, 26), W.BLUE if (i // 2) % 6 == 5 else t)
    w.part = "stray"
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    for d in D.scatter(rng, 26, 0.40):
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        x, y = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        P = [d * (450 + 78 * math.sin(t)) + x * 66 * math.cos(t) + y * 10 * t for t in np.linspace(0.1, 2.5, 10)]
        if all(rm.free(p, 8) for p in P[2:-2]):
            w.rod(P, 13, 9, 24, W.TEAMS[int(np.argmax(np.abs(three @ d)) + 1) % 3], normal=y, taper=lambda t: 1.2 - 0.6 * t)
    for k, d in enumerate(D.scatter(rng, 44, 0.32)):
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def young(w):
    """What it was guarding: leathery eggs laid in the bends of the knot, split, and small skeletons that got as far as they could."""
    rng = np.random.default_rng(SEED + 5)
    path = np.array([spine(x) for x in np.linspace(0, 1, 300)])
    spots = []
    for d in W.fibonacci(500):
        for r in (560, 700, 860, 1010):
            p = d * r
            if np.linalg.norm(path - p, axis=1).min() > 225 and all(np.linalg.norm(p - q) > 235 for q in spots):
                spots.append(p)
    order = rng.permutation(len(spots))
    for n, i in enumerate(order[:22]):
        p = spots[i]
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        team = W.TEAMS[n % 3]
        if n % 2 == 0:
            w.part = "egg"
            for j in range(9):
                th = (j + 0.5) / 9 * math.pi
                m = max(5, int(math.tau * 58 * math.sin(th) / 27))
                for k in range(m):
                    a = (k + 0.5 * (j % 2)) * math.tau / m
                    if th < 1.0 + 0.28 * math.sin(3 * a) or (abs(math.sin(a / 2)) < 0.22 and th < 2.1):
                        continue                             # the slit it left by
                    o = u * math.cos(a) + v * math.sin(a)
                    q = ax * math.cos(th) * 84 + o * math.sin(th) * 58
                    nn = W.unit(ax * math.cos(th) / 84 + o * math.sin(th) / 58)
                    w.plate(p + q, nn, np.cross(nn, o) + np.cross(ax, o) * 0.6, (25, 5, math.tau * 58 * math.sin(th) / m * 0.8), W.BLUE if j == 3 else team)
            w.sow(p - ax * 100, -ax, W.BASKET)
        else:
            w.part = "young"
            c = lambda t: p + ax * (170 * (t - 0.5)) + (u * math.cos(8.5 * t) + v * math.sin(8.5 * t)) * (74 - 30 * t)
            for k in range(23):
                t = (k + 0.5) / 23
                z = W.unit(c(t + 0.01) - c(t - 0.01))
                o = W.unit(c(t) - p - ax * ((c(t) - p) @ ax))
                b = np.cross(z, o)
                s = 0.55 + 0.45 * math.sin(math.pi * min(1, 0.15 + t))
                w.add(c(t), W.frame(z, o), (10 * s, 10 * s, 17), team)
                for m in (-1, 1):
                    w.rod([c(t) + b * m * 7, c(t) + b * m * 23 * s - o * 8 * s, c(t) + b * m * 21 * s - o * 27 * s], 6, 5, 20, team, normal=z)
            h, z = c(0), W.unit(c(0) - c(0.02))
            for m in (-1, 1):
                w.plate(h + z * 20 + np.cross(z, ax) * m * 8, ax, z, (13, 9, 30), W.BLUE)


def husks(w):
    """Shreds of the last skin it cast, hung in long curls off the outside of the knot."""
    w.part = "shred"
    for k in range(34):
        x = 0.05 + 0.92 * k / 34
        c, z, o, b = frame(x)
        m = 1 if k % 2 else -1
        g = girth(x)
        P = [c + (o * math.cos(0.7 + 0.5 * t) + b * m * math.sin(0.7 + 0.5 * t)) * (g + 34 + 60 * t) + z * (150 * t) + o * 26 * math.sin(5 * t) for t in np.linspace(0, 1.5, 16)]
        P = [p for p in P if 470 < np.linalg.norm(p) < 1150]
        if len(P) > 4:
            w.rod(P, 34, 5, 27, lambda i, n, k=k: W.BLUE if i % 5 == 4 else W.TEAMS[(colour(x) + 2) % 3], normal=lambda p, c=c: p - c, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    bones(w)
    skull(w)
    ground(w)
    husks(w)
    young(w)
    B.first(w, "fang")
    B.plots(w, W.WATER, 9, air=(850, 1080))
    room.open_starts(w)


def _see(x, up=0.0, side=0.0):
    c, _z, o, b = frame(x)
    return c + o * up + b * side


SHOTS = {
    "whole": {"pos": (AX * 1900 + _U * 500).tolist(), "target": [0, 0, 0], "fov": 60},
    "hall": {"pos": _see(0.30, -10).tolist(), "target": _see(0.338, -10).tolist(), "fov": 96},
    "skull": {"pos": (_see(0.004) + frame(0.004)[3] * 430 - frame(0.004)[1] * 260 + frame(0.004)[2] * 90).tolist(), "target": (_see(0.004) - frame(0.004)[1] * 60).tolist(), "fov": 66},
    "crossing": {"pos": _see(0.42, -300, 160).tolist(), "target": _see(0.47).tolist(), "fov": 88},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "CaveFlower", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Ocotillo", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("BoneSnake", "Charge"), ("BoneSnake", "Space"), ("Rootvole", "Time"), ("Wisp", "Space"), ("Silkmoth", "Time"), ("Weaver", "Mass"))]
HIVES = []
