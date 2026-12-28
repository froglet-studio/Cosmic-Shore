"""A desmid: one green cell in the shape of a star, made of two halves that mirror each other, with the core at the waist.

When it is time to be two, it parts at the waist, and each half grows itself a new other half to match. So of every one of them there has ever been,
exactly half is the older. One of these two halves may be last Tuesday's. The other may be from before there were fish.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "halves"
SEED = 1188
NAME = "Exactly Half of It"
DESCRIPTION = "A single green cell out of a bog pool, cut like a snowflake and folded like a paper one, so that each half is the other in a mirror. When it wants company it comes apart at the waist and each half grows the half it has lost. So one side of this is new, and nobody can say how old the other is. Fly the long cut in to the core, then out between two points, and down each branch to a smaller one until you do not fit."
ORIGIN = {
    "maker": "a life that divides by giving away half of itself and growing it back",
    "today": "a colony's child is planted whole and small, and the parent is left as it was (REPRODUCTION)",
    "needs": "a division: a flora that parts down the middle, and both halves growing the missing one back",
}
OLD, NEW, GREEN = W.TEAMS
N = W.unit([0.30, 0.26, 0.92])                                               # it lies flat; this is out of the flat
X = W.unit(np.cross([0.05, 1.0, 0.1], N))                                    # along the cut
Y = np.cross(N, X)
RIM = 1118.0
CUTS = [(0.0, 452, 0.045), (math.pi, 452, 0.045)]                            # (where, how far in, how wide): the waist first, then ever smaller
CUTS += [(m * math.pi * k / 5, 640, 0.036) for m in (1, -1) for k in (1, 2, 3, 4)]
CUTS += [(m * math.pi * (k + 0.5) / 5, 800, 0.027) for m in (1, -1) for k in range(5)]
CUTS += [(m * math.pi * (k + 0.25 + 0.5 * h) / 5, 930, 0.020) for m in (1, -1) for k in range(5) for h in (0, 1)]
CUTS += [(m * math.pi * (k + 0.125 + 0.25 * h) / 5, 1030, 0.014) for m in (1, -1) for k in range(5) for h in range(4)]


def off(f, g):
    return abs((f - g + math.pi) % math.tau - math.pi)


def gape(r, deep, wide):
    """Half the width of a cut, r out: a drop shape, round at the bottom and opening to the rim."""
    return (13 + wide * 3.1 * (r - deep)) if r > deep else 0.0


def inside(r, f, spare=0.0):
    return all(off(f, g) * r > gape(r, deep, wide) + spare for g, deep, wide in CUTS if r > deep - spare)


def high(r):
    """How far the shell stands off the flat, r out: a lens, thick at the core."""
    return 46 + 470 * max(0.0, 1 - (r / 1150) ** 2) ** 1.35


def at(r, f, z):
    return (X * math.cos(f) + Y * math.sin(f)) * r + N * z


def lobe(f):
    return OLD if (f + math.tau) % math.tau < math.pi else NEW


def faces(w):
    """Both sides of it. Between the green ribs the shell is thin, and in places there is none."""
    rows = [55 + 43 * i for i in range(25)]
    for z in (1, -1):
        for i, r in enumerate(rows):
            n = max(6, int(math.tau * r / 47))
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                if not inside(r, f, 24):
                    continue
                if 200 < r < 620 and math.sin(5 * f) ** 2 * math.sin(r / 60 + (z > 0)) > 0.35:
                    continue
                if r < 190:
                    continue                                                 # a round window over the core on either side
                slope = (high(r + 5) - high(r - 5)) / 10
                o = X * math.cos(f) + Y * math.sin(f)
                w.part = "shell"
                w.plate(at(r, f, z * high(r)), W.unit(N * z - o * slope), np.cross(N, o), (43 * math.hypot(1, slope) * 0.9, 11, math.tau * r / n * 0.90), lobe(f) if i % 6 else W.BLUE)
    w.part = "window"
    for z in (1, -1):
        w.ring(N * z * (high(180) + 8), N, 186, 34, 16, 24, GREEN, face="axis")


def walls(w):
    """The sides of every cut, from the front face to the back, so that a cut is a lane with walls and not a slit in a card."""
    w.part = "cut"
    for g, deep, wide in CUTS:
        for m in (-1, 1):
            r = deep + 30
            while r < RIM - 12:
                f = g + m * gape(r, deep, wide) / r
                h = high(r) * 0.90
                k = max(1, round(2 * h / 78))
                o = X * math.cos(f) + Y * math.sin(f)
                s = np.cross(N, o) * m
                for q in range(k):
                    if k > 4 and q in (k // 2, k // 2 - 1) and int(r / 42) % 3 == 0:                 # doors into the arms
                        continue
                    w.plate(at(r, f, -h + 2 * h * (q + 0.5) / k) + s * 8, s, o, (2 * h / k * 0.90, 11, 37), lobe(f + 0.01 * m) if q % 3 else W.BLUE)
                r += 41
        if deep < 1000:                                                      # the round end of it
            h = high(deep) * 0.86
            k = max(1, round(2 * h / 78))
            for q in range(k):
                o = X * math.cos(g) + Y * math.sin(g)
                w.plate(at(deep - 2, g, -h + 2 * h * (q + 0.5) / k), o, N, (30, 11, 2 * h / k * 0.9), W.BLUE)


def points(w):
    """Two teeth on the end of every arm."""
    w.part = "tooth"
    for k in range(80):
        f = math.pi * (k + 0.5) / 40
        for m in (-1, 1):
            p = at(RIM - 6, f + m * 0.013, 0)
            d = W.unit(X * math.cos(f + m * 0.03) + Y * math.sin(f + m * 0.03))
            w.plate(p + d * 22, np.cross(N, d), d, (30, 9, 44), GREEN)


def ribs(w):
    """The green of it: one ridge up the middle of every arm, forking whenever the arm does, with a round store of sugar at each fork."""
    for z in (1, -1):
        for m in (1, -1):
            for k in range(5):
                mid = lambda q, n: m * math.pi * (k + (q + 0.5) / n) / 5
                S = [(215, 760, mid(0, 1), mid(0, 1))]
                S += [(760, 905, mid(0, 1), mid(q, 2)) for q in (0, 1)]
                S += [(905, 1015, mid(q // 2, 2), mid(q, 4)) for q in range(4)]
                S += [(1015, 1100, mid(q // 2, 4), mid(q, 8)) for q in range(8)]
                for a, b, f0, f1 in S:
                    L = []
                    for t in np.linspace(0, 1, 14):
                        r = a + (b - a) * t
                        u = min(1, t * 2.4)
                        L.append(at(r, f0 + (f1 - f0) * u * u * (3 - 2 * u), z * (high(r) + 26)))
                    w.part = "rib"
                    w.rod(np.array(L), 34 if a < 700 else 25 if a < 900 else 17, 26, 36, GREEN, normal=N, fill=0.92)
                for r, f, R in ((690, mid(0, 1), 34), (430, mid(0, 1), 40)):
                    c = at(r, f, z * (high(r) + 62))
                    w.part = "store"
                    for d in W.fibonacci(14):
                        if d @ N * z > -0.6:
                            w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.72, 8, R * 0.72), GREEN if d @ N * z < 0.7 else W.BLUE)


def moons(w):
    """The neighbours in the same pool: crescents, each of them two halves as well, one old and one new."""
    e = setting.Empty(w, N, 300)
    for k, p in enumerate(e.places(24, 135, 330)):
        a = W.unit(np.array([math.sin(2.3 * k), math.cos(1.7 * k), math.sin(0.9 * k + 1)]))
        b, c = W.tangent_pair(a)
        R = 150 + 50 * ((k * 0.618) % 1)
        P = [p + a * R * math.sin(t) + b * R * (math.cos(t) - 0.75) for t in np.linspace(-1.25, 1.25, 15)]
        for i in range(1, 14):
            t = abs(i - 7) / 7
            g = W.unit(P[i + 1] - P[i - 1])
            r = 34 * (1 - t ** 1.8) + 7
            w.part = "moon"
            if i == 7:
                w.ring(P[i], g, r + 6, 18, 9, 9, W.BLUE, face="out")
            else:
                w.ring(P[i], g, r, np.linalg.norm(P[i + 1] - P[i]) * 0.88, 8, 5 if r < 22 else 8, (GREEN if k % 3 else OLD) if i < 7 else (GREEN if k % 3 else NEW), face="out")


def build(w):
    points(w)
    ribs(w)
    walls(w)
    faces(w)
    moons(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tooth", "store", "rib", "cut", "moon", "shell")
    room.open_starts(w)


def eye(p, q, fov=92, up=Y):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(N * 1150 + Y * 60, (0, 0, 0), 112),
    "slant": eye(N * 700 - X * 700 - Y * 520, X * 40 + Y * 60, 100, N),
    "cut": eye(X * 1150 + N * 20, (0, 0, 0), 92, N),
    "arms": eye(at(1000, 0.9, 420), at(760, 1.9, 0), 98, N),
}
PARTS = {"nucleus": "Microscope", "membrane": "Palazzo", "cytoplasm": ("Rod", "hourglass"), "sky": "Laboratory"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Snowflake", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Edelweiss", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.45},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vorticella", "Space"), ("Tardigrade", "Time"), ("Daphne", "Charge"), ("Mayfly", "Mass"))]
HIVES = []
