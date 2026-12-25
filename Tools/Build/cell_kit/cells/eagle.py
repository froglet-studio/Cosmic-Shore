"""An eagle in the moment after the strike, wings thrown up to brake, with the core in both feet.

Everything about it is pointed at eight claws. Far below, all round the wall, are the mountains it came down past.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "eagle"
SEED = 373
NAME = "Feet First"
DESCRIPTION = "An eagle has the core in its talons and its wings thrown open to stop. Fly up between the claws, along the great feathers to their tips, and down among the peaks that ring the floor."
PARTS = {"nucleus": "Knot", "membrane": "Plumage", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a living eagle, which saw something shine from two miles up",
    "today": "whatever hunts in a cell comes at its prey along the level",
    "needs": "a hunter that circles high out by the wall, folds, falls the whole height of the cell, and has one chance",
}
Y = W.unit(np.array([-0.05, 0.99, 0.05]))
Z = W.unit(np.array([0.10, 0.0, -0.99]) - Y * (np.array([0.10, 0.0, -0.99]) @ Y))      # the way it faces
X = np.cross(Y, Z)
PLUME, GOLD, ROCK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1122.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


TRUNK = B.Body(B.path(B.bezier([at(0, 800, 160), at(0, 760, 40), at(0, 740, -130), at(0, 760, -330)], 40)), [(0, 118), (0.35, 178), (0.7, 142), (1, 62)], [(0, 112), (0.35, 142), (0.7, 112), (1, 48)], back=Y)


def feather(w, root, tip, bow, wide, dom, end, part):
    """A quill and a vane either side, bowed, with a dark end."""
    mid = (root + tip) / 2 + bow
    P = W.resample(np.array([hold(p) for p in B.bezier([root, mid, tip], 24)]), 46)
    n = len(P) - 1
    w.part = part
    for i in range(n):
        c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        o = W.unit(Z - g * (Z @ g))
        s = np.cross(g, o)
        t = (i + 0.5) / n
        wd = wide * (0.72 + 0.40 * math.sin(math.pi * min(1, 0.15 + 0.80 * t)) - 0.45 * max(0, t - 0.8) / 0.2)
        d = end if t > 0.80 else dom
        w.plate(c, o, g, (9, 21, 41), W.BLUE)
        for m in (-1, 1):
            w.plate(c + s * m * (wd * 0.25 + 6), W.unit(o - s * m * 0.14), W.unit(g + s * m * 0.16), (wd * 0.47, 11, 41), d)


def wing(w, m):
    q = lambda x, y, z=0.0: at(m * x, y, z)
    arm = B.path(B.bezier([q(120, 800, 40), q(300, 930, 20), q(500, 930, 0), q(690, 800, -10)], 40))
    # the long ones, spread like fingers from the wrist
    n = 10
    for k in range(n):
        t = k / (n - 1)
        a = 0.38 - 1.98 * t                                                # from nearly level round to straight down
        root = arm(1.0 - 0.10 * t) - Z * 9 * (k % 2)
        g = W.unit(q(math.cos(a), math.sin(a)))
        L = (400 + 560 * math.sin(math.pi * (0.16 + 0.60 * t)))
        tip = root + g * L - Z * 60
        while np.linalg.norm(tip) > 1112:
            L -= 12
            tip = root + g * L - Z * 60
        feather(w, root + g * 40, tip, q(0.5, 0.6) * 42, 74, PLUME, W.BLUE, "primary")
    # the shorter ones along the arm
    for k in range(9):
        t = k / 8
        root = arm(0.16 + 0.70 * t) - Z * (24 + 9 * (k % 2))
        g = W.unit(q(0.10 + 0.40 * t, -1, 0))
        feather(w, root + g * 26, root + g * (300 + 170 * t), q(1, 0.1) * 20, 68, PLUME, W.BLUE, "secondary")
    # two rows laid over the roots, and the arm itself
    for row, (L, z, d) in enumerate(((210, 26, GOLD), (118, 52, PLUME))):
        for k in range(15):
            t = (k + 0.5 * row) / 15
            root = arm(0.06 + 0.92 * t) + Z * z
            g = W.unit(q(0.05 + 0.75 * t * t, -1 + 0.55 * t * t, 0.06))
            w.part = "covert"
            w.rod([hold(root + g * r) for r in np.linspace(8, L * (0.85 + 0.3 * t), 5)], 46, 24 if d == GOLD else 14, 42, d, normal=Z, taper=lambda u: 1.05 - 0.35 * u ** 2)
    w.part = "arm"
    w.rod([hold(arm(t) + Z * 74) for t in np.linspace(0, 1, 16)], 58, 40, 46, lambda k, n: W.BLUE if k % 5 == 4 else PLUME, normal=Z, taper=lambda t: 1.1 - 0.4 * t)


def foot(w, m):
    """A feathered thigh, a bare shank, and four toes shut on the core."""
    hip, heel = at(m * 118, 700, 60), at(m * 205, 545, 130)
    thigh = B.Body(B.path(np.array([hip + Y * 40, (hip + heel) / 2 + X * m * 18, heel])), [(0, 96), (0.6, 74), (1, 42)])
    w.part = "thigh"
    B.tufts(w, thigh, 6, 30, PLUME, along=1, out=0.18, long=1.5, thick=11, seed=4 + m)
    w.part = "ankle"
    w.ring(heel, heel - hip, 40, 27, 20, 9, GOLD)
    base = W.unit(heel)
    fore = W.unit(Z - base * (Z @ base))
    side = np.cross(base, fore)
    for k, (a, L) in enumerate(((-0.62, 330), (0.0, 380), (0.62, 330), (math.pi, 270))):
        g = fore * math.cos(a) + side * math.sin(a)
        reach = L / 478
        arc = [W.unit(base * math.cos(q) + g * math.sin(q)) * (486 + 34 * abs(math.sin(q / reach * math.pi * 3))) for q in np.linspace(0.07, reach, 14)]
        w.part = "toe"
        w.rod(arc, 56, 48, 33, GOLD, normal=W.unit, taper=lambda t: 1.15 - 0.35 * t)
        w.part = "talon"
        e = arc[-1]
        d = W.unit(arc[-1] - arc[-2])
        o = W.unit(e)
        hook = [e + d * 105 * math.sin(q) + o * (44 * math.sin(2 * q) - 38 * (1 - math.cos(q))) for q in np.linspace(0.10, 1.65, 7)]
        w.rod([hold(p, 446) for p in hook], 34, 34, 26, W.BLUE, normal=W.unit, taper=lambda t: 1.35 - 0.85 * t)


def head(w):
    look = W.unit(at(-0.86, -0.34, 0.40))                                  # turned aside, so that the beak shows
    up = W.unit(Y - look * (Y @ look))
    side = np.cross(up, look)
    c = at(-14, 806, 340)
    neck = B.Body(B.path(B.bezier([at(0, 815, 130), at(0, 850, 230), c - look * 20], 20)), [(0, 126), (1, 92)], back=Y)
    skull = B.Body(B.path([c - look * 96, c, c + look * 96], 20), [(0, 70), (0.45, 86), (1, 60)], [(0, 74), (0.45, 84), (1, 66)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.68, m * 1.32, 6), skull.out(0.68, m * 1.32)
        w.ring(p + o * 9, o, 9, 13, 14, 6, W.BLUE, face="axis")
        w.ring(p, o, 30, 18, 14, 10, ROCK, face="axis")
        w.part = "brow"                                                    # the ridge that makes it look angry
        for k in range(4):
            q = skull.at(0.92 - 0.15 * k, m * (0.86 + 0.03 * k), 20)
            w.plate(q, W.unit(up + side * m * 0.6), look, (30, 18, 26), W.BLUE)
    w.part = "beak"
    P = [c + look * (98 + 184 * math.sin(q)) - up * (0 + 138 * (1 - math.cos(q))) for q in np.linspace(0, 1.75, 9)]
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i])
        o = np.cross(g, side)
        o = o if o @ (up + look) > 0 else -o
        t = i / (len(P) - 2)
        wd = 126 * (1 - 0.76 * t)
        for m in (-1, 1):
            w.plate((P[i] + P[i + 1]) / 2 + side * m * wd * 0.25, W.unit(o + side * m * 0.7), g, (wd * 0.60, 20, np.linalg.norm(P[i + 1] - P[i]) * 0.9), W.BLUE if t > 0.84 else GOLD)
    w.rod([c + look * L - up * (46 + 0.10 * L) for L in (98, 126, 154, 182, 210)], 58, 16, 20, GOLD, normal=up, taper=lambda t: 1.0 - 0.45 * t)
    w.part = "head"
    B.tufts(w, skull, 6, 25, GOLD, along=-1, out=0.16, long=1.4, thick=11, seed=9)
    w.part = "nape"
    B.tufts(w, neck, 6, 29, lambda s, f, i, k: W.BLUE if k % 5 == 0 else GOLD, along=-1, out=0.26, long=1.9, thick=11, seed=10)


def bird(w):
    head(w)
    for m in (-1, 1):
        foot(w, m)
    w.part = "breast"
    B.tufts(w, TRUNK, 13, 37, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 9 == 0 else PLUME, along=1, out=0.18, long=1.5, thick=12, seed=1)
    for m in (-1, 1):
        wing(w, m)
    for k in range(11):                                                    # the tail, spread to stop
        a = (k - 5) * 0.155
        root = at(26 * (k - 5), 745 - 4 * abs(k - 5), -330 - 10 * (k % 2))
        g = W.unit(at(math.sin(a) * 1.05, -0.62, -0.78 * math.cos(a)))
        tip = root + g * (430 - 14 * abs(k - 5))
        feather(w, root, hold(tip, 600, 1105), Y * 22, 62, PLUME if k % 2 else GOLD, W.BLUE, "tail")
    w.sow(TRUNK.at(0.5, 0, 16), TRUNK.out(0.5, 0), W.LEDGE)


def mountains(w):
    """Peaks standing in from the wall all round the lower half, in courses, with snow on the upper ones."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(52)):
        if d @ Y > -0.12 or d @ W.unit(at(-150, 90, 1110)) > 0.52:
            continue
        high = 250 + 150 * abs(math.sin(2.3 * i)) + 90 * max(0, -(d @ Y) - 0.6)
        wide = 0.165 + 0.035 * math.sin(1.7 * i)
        u, v = W.tangent_pair(d)
        rows = int(high / 44)
        for r in range(rows):
            t = (r + 0.4) / rows
            rad = 1140 - high * t
            a = wide * (1 - t) ** 0.85 + 0.010
            m = max(4, int(2 * math.pi * a * rad / 62))
            for k in range(m):
                q = 2 * math.pi * (k + 0.5 * (r % 2)) / m
                ridge = 1 + 0.20 * math.cos(3 * q + i) + 0.10 * math.cos(7 * q + 2 * i)
                e = u * math.cos(q) + v * math.sin(q)
                p = W.unit(d + e * a * ridge) * rad
                if not rm.free(p, 24, 0) and r == 0:
                    continue
                w.part = "snow" if t > 0.66 else "rock"
                w.plate(p, W.unit(e * 0.86 - d * 0.5), W.unit(-u * math.sin(q) + v * math.cos(q)), (43, 9, 2 * math.pi * a * ridge * rad / m * 0.86), W.BLUE if t > 0.66 else ROCK)
        if n % 3 == 0:
            w.sow(W.unit(d + u * wide * 1.3) * 1112, -d, W.CLIMB)
        n += 1


def build(w):
    bird(w)
    mountains(w)
    B.first(w, "eye", "beak", "brow", "talon", "toe", "ankle", "head", "nape")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-150, 90, 1110).tolist(), "target": at(0, 200, 0).tolist(), "fov": 102},
    "talons": {"pos": at(420, 420, 760).tolist(), "target": at(0, 560, 100).tolist(), "fov": 88},
    "wing": {"pos": at(-420, 300, 960).tolist(), "target": at(620, 520, -60).tolist(), "fov": 98},
    "peaks": {"pos": at(760, 420, -640).tolist(), "target": at(-120, -240, 80).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Swallow", "Space"), ("Gazelle", "Mass"), ("Ladybird", "Charge"))]
HIVES = []
