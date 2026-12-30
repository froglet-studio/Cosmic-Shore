"""A lantern husk long after summer: the skin has gone and its veins are left, with the core inside for the fruit.

Nine ribs run from stalk to tip. Side veins leave them in arches, and between those is a mesh that ends in loose spurs,
as the skeleton of a real leaf does. Wind has torn six ragged holes, which are the ways in.
"""
import math

import numpy as np

import world as W

KEY = "husk"
SEED = 11
NAME = "Lantern Husk"
DESCRIPTION = "The skin of a giant lantern fruit has withered to a lace of veins, and the fruit still hangs inside. Slip in through a torn hole and race round between the lace and the core."
PARTS = {"nucleus": "Holdverystill", "membrane": "Paperdragon", "cytoplasm": ("Cordial", "clumps"), "sky": "Untildark"}
ORIGIN = {
    "maker": "a lantern plant that closed its husk round the core as if it were its own fruit, then dried",
    "today": "a plant withers from its tips inward (ECOSYSTEM 26.10), limbs and leaves together",
    "needs": "a plant with skin and veins: when it withers the skin goes first and the veins stand",
}
AXIS = W.unit(np.array([0.42, 0.83, 0.36]))
_U, _V = W.tangent_pair(AXIS)
RIBS, AROUND, DOWN = 9, 45, 26
HOLES = [(0.9, 0.42), (2.3, 0.62), (3.6, 0.36), (4.6, 0.66), (5.6, 0.48), (0.1, 0.74)]        # (turn, share of the way down)


def skin(a, s, out=0.0):
    """a round the husk, s from the stalk (0) to the tip (1)."""
    th = 0.10 + (math.pi - 0.13) * s
    r = 800 + 70 * math.sin(math.pi * s) + 300 * max(0, (s - 0.58) / 0.42) ** 2.2 - 40 * math.exp(-(s / 0.10) ** 2)
    r *= 1 + 0.055 * math.cos(9 * a) * math.sin(math.pi * s) ** 0.6
    d = AXIS * math.cos(th) + (_U * math.cos(a) + _V * math.sin(a)) * math.sin(th)
    return d * (r + out)


def torn(a, s):
    """Under 1 inside a hole, with a ragged edge."""
    best = 9.0
    for i, (b, t) in enumerate(HOLES):
        x = ((a - b + math.pi) % math.tau - math.pi) * math.sin(0.1 + 3.0 * s) * 830
        y = (s - t) * 2700
        best = min(best, math.hypot(x, y * 0.8) / (170 + 26 * math.sin(5 * math.atan2(y, x) + i)))
    return best


def strand(w, pts, wide, thick, dom, step=30, **kw):
    w.rod(pts, wide, thick, step, dom, normal=lambda p: p, **kw)


def team(a):
    return W.TEAMS[int(a / math.tau * RIBS + 0.5) % RIBS % 3]


def build(w):
    w.part = "rib"
    for k in range(RIBS):                                        # a rib is a flat keel with a cord down each side
        a = k * math.tau / RIBS
        big = k % 2 == 0
        S = np.linspace(0.012, 0.985, 160)
        strand(w, [skin(a, s, 8) for s in S], 20 if big else 14, 9 if big else 7, W.BLUE, step=34, taper=lambda t: 0.55 + 0.6 * math.sin(math.pi * min(1, 0.1 + t)))
        for m in (-1, 1):
            strand(w, [skin(a + m * (0.026 if big else 0.020) / max(0.16, math.sin(0.1 + 3.0 * s)), s, 4) for s in S[6:-8]], 9, 6, team(a), step=32)
        for q in (0.16, 0.30, 0.44, 0.58, 0.72):
            p = skin(a, q + 0.02 * (k % 3), 16)
            w.sow(p, p, W.LEDGE)
            p = skin(a, q + 0.07, -8)
            w.sow(p, -p, W.WATER)
    w.part = "side"
    half = math.tau / RIBS
    for k in range(RIBS):                                        # side veins: leave a rib at a slant and arch over to the next
        a = k * half
        for j in range(8):
            s0 = 0.10 + 0.105 * j
            for m in (-1, 1):
                run = []
                for q in np.linspace(0.05, 0.96, 30):
                    b, s = a + m * half * 0.98 * q, s0 + 0.085 * q ** 0.8 - 0.05 * q ** 4 + 0.012 * m
                    if torn(b, s) < 1.0:
                        if len(run) > 5:
                            strand(w, run, 10, 6, team(a), step=28)
                        run = []
                        continue
                    run.append(skin(b, s, 0))
                if len(run) > 5:
                    strand(w, run, 10, 6, team(a), step=28, taper=lambda t: 1.15 - 0.45 * t)
    w.part = "mesh"
    rng = np.random.default_rng(SEED)
    jit = rng.normal(size=(DOWN + 2, 2 * AROUND, 2))
    da, ds = math.tau / AROUND, 0.92 / DOWN

    def node(i, j):
        """A honeycomb's corners on the husk, each pulled a little out of true."""
        j %= 2 * AROUND
        g = jit[i, j]
        s = 0.045 + ds * (i + (0.17 if (i + j) % 2 else -0.17) + 0.11 * g[1])
        return (j * da / 2 + 0.10 * da * g[0]), s

    def vein(a, b, wide, share=1.0):
        a0, s0 = a
        a1, s1 = b
        a1 = a0 + ((a1 - a0 + math.pi) % math.tau - math.pi)
        a1, s1 = a0 + (a1 - a0) * share, s0 + (s1 - s0) * share
        p, q = skin(a0, s0, -5), skin(a1, s1, -5)
        L = np.linalg.norm(q - p)
        if L < 13:
            return
        n = max(1, int(round(L / 38)))
        for h in range(n):
            c = p + (q - p) * (h + 0.5) / n
            w.plate(c, c, q - p, (wide, 4, L / n * 0.80), team((a0 + a1) / 2 % math.tau))
    for i in range(DOWN):
        for j in range(2 * AROUND):
            a = node(i, j)
            links = [node(i, j + 1)]
            if (i + j) % 2:
                links.append(node(i + 1, j))
            for b in links:
                ta, tb = torn(*a), torn(*b)
                if ta < 1 and tb < 1:
                    continue
                vein(a, b, 6.5, 1.0 if min(ta, tb) > 1 else 0.45) if ta >= 1 else vein(b, a, 6.5, 0.45)
            if (i + j) % 2 == 0 and torn(*a) > 1.1 and 2 < i < DOWN - 3:      # a loose spur into the cell below
                c = node(i, j)
                vein(c, (c[0] + 0.35 * da * jit[i, j % (2 * AROUND)][0], c[1] - ds * 0.42), 4.5)
    w.part = "stalk"
    top = [AXIS * r + _U * 60 * math.sin((r - 780) / 150) * ((r - 780) / 380) for r in np.linspace(775, 1130, 28)]
    for m in range(3):
        strand(w, [p + (_U * math.cos(m * 2.09 + i / 5) + _V * math.sin(m * 2.09 + i / 5)) * 13 for i, p in enumerate(top)], 14, 10, W.TEAMS[m], step=26)
    for k in range(6):                                           # six dry cords still hold the fruit by its crown
        a = (k + 0.5) * math.tau / 6
        o = _U * math.cos(a) + _V * math.sin(a)
        strand(w, [AXIS * (770 - 345 * q ** 0.9) + o * (26 + 120 * math.sin(math.pi * q) * 0.6 + 60 * q) for q in np.linspace(0.02, 0.93, 24)], 8, 6, W.TEAMS[k % 3], step=26)
    w.part = "crown"
    for k in range(6):                                           # the fruit's own star of dry leaves, lying on its crown
        a = (k + 0.5) * math.tau / 6
        o = _U * math.cos(a) + _V * math.sin(a)
        side = np.cross(AXIS, o)
        for j in range(8):
            th = 0.24 + 0.085 * j
            c = (AXIS * math.cos(th) + o * math.sin(th)) * (434 + 5 * j)
            wide = 62 * math.sin(math.pi * (0.22 + 0.72 * j / 7)) + 4
            for m in (-1, 1):
                w.plate(c + side * m * (wide * 0.26 + 2), W.unit(c) + side * m * 0.25, o - AXIS * 0.4, (wide * 0.48, 4, 31), W.TEAMS[(k + 1) % 3])
        w.sow((AXIS * math.cos(0.98) + o * math.sin(0.98)) * 424, AXIS * math.cos(0.98) + o * math.sin(0.98), W.CLIMB)
    for d in W.fibonacci(46):
        if d @ AXIS < 0.45:
            w.sow(d * 424, d, (W.BED, W.BED, W.CLIMB, W.BASKET)[len(w.sites) % 4])


def orbit(a, s, r, da, fov):
    x = W.unit(skin(a, s)) * r
    return {"pos": x.tolist(), "target": (W.unit(skin(a + da, s)) * (r + 20)).tolist(), "fov": fov}


SHOTS = {
    "whole": {"pos": (_U * 2050 + AXIS * 420).tolist(), "target": (-AXIS * 90).tolist(), "fov": 52},
    "between": orbit(1.3, 0.50, 620, 0.62, 86),
    "hole": {"pos": (skin(2.05, 0.62) * 1.42).tolist(), "target": skin(2.4, 0.60).tolist(), "fov": 60},
    "tip": {"pos": (-AXIS * 1250 + _V * 900).tolist(), "target": (-AXIS * 560).tolist(), "fov": 60},
}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 1.5},
    {"species": "VeilLantern", "element": "Time", "count": 8, "cap": 10, "sites": W.BASKET, "scale": 1.7},
    {"species": "Rosette", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.6},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
    {"species": "MapLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Space"), ("Beetle", "Time"), ("Silkmoth", "Time"), ("Spore", "Mass"), ("Dragonfly", "Charge"))]
HIVES = []
