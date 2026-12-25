"""Fern crowns uncurl along one creeping rootstock, a hollow ribbed tube that winds once round the core.

Six great croziers are laid by the world and stand from the first moment; the rest are plants (Fiddlehead,
Tools/Build/author_drawn_flora_assets.py) that come up between them. The world is also the rootstock they rise from: rings of plates open enough to see out of and wide enough to fly down. The ground under it is a fern's first life,
the little green hearts that spores grow into, with last year's fronds fallen over them and new spores in the air.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "fiddleheads"
SEED = 16
NAME = "Fiddleheads"
DESCRIPTION = "Young ferns uncurl along a hollow root. Fly down the root, burst out under a crown, and loop the coil of the tallest fern."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each fern is one shoot that winds up as it grows",
    "today": "the Fiddlehead species grows the ferns at this cell's PlantScale; the rootstock is laid by the world",
    "needs": "a plant that creeps: a root that grows along the ground and sends up a crown every so often",
}
R0, BORE = 484.0, 54.0
CROWNS = 12
RINGS = 192
TWIST = 20 * math.tau / 10 / RINGS     # ten strands meet themselves again after the loop


def seam(t):
    """The line of a tennis ball's seam: once round, visiting every side of the core, never crossing itself."""
    a = t * math.tau
    b = 0.62
    x = (1 - b / 2) * math.cos(a) + b / 2 * math.cos(3 * a)
    y = (1 - b / 2) * math.sin(a) - b / 2 * math.sin(3 * a)
    z = 2 * math.sqrt((1 - b / 2) * b / 2) * math.sin(2 * a)
    return W.unit(np.array([x, z, y]))


def heart(w, d, up_to, size, dom):
    """A fern before it is a fern: one flat heart, two lobes and a notch, lifted at the notch."""
    side = np.cross(d, up_to)
    w.part = "heart"
    for m in (-1, 1):
        for j, (x, y, wide, long) in enumerate(((0.24, -0.18, 0.36, 0.78), (0.66, 0.16, 0.34, 0.70))):
            at = d * (432 + size * (0.22 + 0.16 * j)) + side * m * x * size + up_to * y * size
            w.plate(at, W.unit(d - side * m * 0.34 - up_to * 0.28), W.unit(up_to + side * m * 0.30 + d * 0.25), (wide * size, 2.6, long * size), dom)
    w.rod([d * 431 - up_to * size * 0.62, d * (433 + size * 0.1) - up_to * size * 0.05], 4, 3, size * 0.5, W.BLUE)


def frond(w, d, go, length, dom):
    """Last year's frond, arched over the ground: a rib with leaflets that shorten to the tip, and gaps where some are lost."""
    side = np.cross(d, go)
    rib = lambda s: W.unit(d * 440 + go * length * (s - 0.5)) * (436 + 54 * math.sin(math.pi * min(1, s * 1.1)) + 4 * s)
    w.part = "frond"
    w.rod([rib(s) for s in np.linspace(0, 1, 16)], 5, 4, 19, W.BLUE, normal=d, taper=lambda s: 1.3 - 0.8 * s)
    n = int(length / 12)
    for k in range(2, n):
        s = k / n
        reach = length * 0.21 * math.sin(math.pi * s ** 0.62) + 5
        for m in (-1, 1):
            if (k * 7 + m) % 9 == 0:
                continue
            out = W.unit(side * m + go * 0.45 - W.unit(rib(s)) * 0.28)
            w.plate(rib(s) + out * (reach * 0.5 + 4), W.unit(d + side * m * 0.3), out, (7.5, 2.4, reach), dom)


def spore(w, at, axis, size, dom):
    """A spore case sprung open: a bent spring of thick cells, and the two halves it threw apart."""
    u, v = W.tangent_pair(axis)
    w.part = "spore"
    for k in range(9):
        a = -2.0 + k * 0.5
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(at + o * size, o, np.cross(axis, o), (size * 0.34, size * 0.22, size * 0.40), dom)
    for m in (-1, 1):
        w.plate(at - u * size * 0.35 + axis * m * size * 0.42, W.unit(axis * m - u * 0.5), v, (size * 0.8, 2.2, size * 0.9), W.BLUE)


def floor(w, rng):
    room = D.Room(w)
    lie = D.wander(6, 1.7)
    n = 0
    for d in D.scatter(rng, 90, 0.27):
        length = 150 + 110 * rng.random()
        go = lie(d)
        if n < 34 and all(room.free(W.unit(d * 440 + go * length * x) * 468, 16, 34) for x in (-0.5, -0.25, 0, 0.25, 0.5)):
            frond(w, d, go, length, W.TEAMS[1])
            n += 1
    room.see()
    for k, d in enumerate(D.scatter(rng, 520, 0.068, tries=9000)):
        size = 20 + 22 * rng.random() ** 1.5
        if room.free(d * 444, size * 0.62, size + 8):
            u, v = W.tangent_pair(d)
            a = rng.uniform(0, math.tau)
            heart(w, d, u * math.cos(a) + v * math.sin(a), size, W.BLUE if k % 4 == 0 else W.TEAMS[0])
    room.see()
    n = 0
    for _ in range(600):
        d = W.unit(rng.normal(size=3))
        size = 9 + 13 * rng.random()
        p = d * rng.uniform(560, 1120)
        if n < 70 and room.free(p, size * 1.5 + 24):
            spore(w, p, W.unit(rng.normal(size=3)), size * 1.5, W.TEAMS[1])
            room.see()
            n += 1


def crozier(w, foot, up, along, size, k):
    """A fern's head half unrolled: a hollow stalk that rises, leans and winds up in a flat coil, with its leaflets still folded."""
    up = W.unit(up)
    along = W.unit(along - up * (along @ up))
    side = np.cross(up, along)
    c = foot + up * size * 1.62 + along * size * 0.52
    turns = 1.75
    P = [foot + up * size * 1.62 * t - along * size * 0.52 * math.sin(math.pi * t * 0.5) for t in np.linspace(0, 1, 26)[:-1]]
    for t in np.linspace(0, 1, 90):
        a = math.pi - t * turns * math.tau
        r = size * 1.04 * (1 - 0.80 * t ** 0.85)
        P.append(c + (along * math.cos(a) + up * math.sin(a)) * r + side * 26 * t)
    P = W.resample(np.array(P), 30)
    n = len(P) - 1
    for i in range(n):
        t = i / n
        g = W.unit(P[i + 1] - P[i])
        o = np.cross(side, g)
        r = size * (0.170 - 0.115 * t)
        m = 8
        p = (P[i] + P[i + 1]) / 2
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            q = o * math.cos(f) + side * math.sin(f)
            w.part = "crozier"
            w.plate(p + q * r, q, g, (math.tau * r / m * 0.88, 7, 27), W.BLUE if i % 6 == 5 else W.TEAMS[0])
        if i % 2 == 0 and t > 0.22:                               # folded leaflets, down both sides of the coil, each with a curl of its own
            for s in (-1, 1):
                long = size * (0.30 - 0.18 * t)
                w.part = "leaflet"
                w.rod([p + side * s * (r + 6), p + side * s * (r + long * 0.55) - o * long * 0.16, p + side * s * (r + long * 0.80) - o * long * 0.52, p + side * s * (r + long * 0.52) - o * long * 0.72],
                      17, 7, 22, W.TEAMS[1], normal=g, taper=lambda x: 1.2 - 0.6 * x)


def build(w):
    ts = np.linspace(0, 1, 4001)
    P = np.array([seam(t) for t in ts]) * R0
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    at = lambda s: np.array([np.interp(s * run[-1], run, P[:, i]) for i in range(3)])
    step = RINGS // CROWNS
    def ring(k):
        """The root at ring k: its centre, its frame, its bore, and how many rings off the nearest crown it is."""
        c = at((k % RINGS) / RINGS)
        along = W.unit(at(((k + 0.5) / RINGS) % 1) - at(((k - 0.5) / RINGS) % 1))
        up = W.unit(c)
        side = W.unit(np.cross(up, along))
        near = min(k % step, step - k % step)
        return c, along, up, side, BORE + 13 * math.exp(-(near / 2.2) ** 2), near

    STRANDS = 10
    for k in range(RINGS):
        c, along, up, side, bore, near = ring(k)
        crown = k // step
        dom = W.TEAMS[2]
        # the root is a rope: strands twisted along it, bound by a hoop at every fourth ring
        if k % 4 == 0:
            w.part = "hoop"
            n = 18
            for j in range(n):
                a = j * math.tau / n
                if near == 0 and math.cos(a) > 0.45:        # the way out, under the crown
                    continue
                o = up * math.cos(a) + side * math.sin(a)
                w.plate(c + o * (bore + 6), o, np.cross(along, o), (7, 4, math.tau * (bore + 6) / n * 0.82), W.BLUE)
        if k % 2 == 0:
            w.part = "strand"
            c2, _al, up2, side2, bore2, _n = ring(k + 2)
            for j in range(STRANDS):
                a = j * math.tau / STRANDS + TWIST * k
                if min(near, abs(near - 2)) == 0 and math.cos(a) > 0.45:
                    continue
                b = a + 2 * TWIST
                p = c + (up * math.cos(a) + side * math.sin(a)) * bore
                q = c2 + (up2 * math.cos(b) + side2 * math.sin(b)) * bore2
                w.plate((p + q) / 2, W.unit((p + q) / 2 - (c + c2) / 2), q - p, (9, 4, np.linalg.norm(q - p) * 0.93), dom)
        if near == 5 and k % 2:
            w.part = "rootlet"                       # wiry roots let down from the sides
            for s in (-1, 1):
                q = c + side * s * (bore + 5)
                w.rod([q + side * s * x * 34 + up * (6 * math.sin(3 * x) + 26 * x * x) + along * 22 * x * s for x in np.linspace(0, 1.6, 9)],
                      4, 4, 11, W.BLUE, taper=lambda t: 1.3 - 0.8 * t)
        if near == 3:
            for s in (-1, 1):
                w.sow(c + (up * 0.75 + side * s * 0.66) * (bore + 4), W.unit(up + side * s), W.BED)
        if near == 7:
            w.sow(c + up * (bore + 4), up, W.LEDGE)
        if k % step == 0:
            top = c + up * (bore + 2)
            big = crown % 2 == 0
            if big:
                crozier(w, top + along * 20, W.unit(up + side * 0.12), along, (205, 180, 192)[crown // 2 % 3], crown)
            else:
                w.sow(top + along * 62, W.unit(up + along * 0.10), W.BASKET)
            w.sow(top - along * 62 + side * 26, W.unit(up - along * 0.30 + side * 0.25), W.BASKET)
            w.sow(top - along * 58 - side * 34, W.unit(up - along * 0.35 - side * 0.5), W.CLIMB)
    floor(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 18, "radius": 1010, "distance": 0.74, "centreOrigin": True, "fov": 48},
    "crown": {"pos": [1010, 210, 420], "target": [560, 260, 60], "fov": 64},
    "along": {"pos": [840, 60, -420], "target": [420, 250, 260], "fov": 78},
    "floor": {"pos": [430, -330, 130], "target": [330, -330, -260], "fov": 84},
    "root": {"root": True, "pos": [0, 0, 0], "target": [0, 0, 1], "fov": 88},
}
_a, _b = seam(0.045) * R0, seam(0.075) * R0
SHOTS["root"] = {"pos": [float(x) for x in _a], "target": [float(x) for x in _b], "fov": 88}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Spore", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 12, "cap": 12, "sites": W.BASKET, "scale": 3.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 12, "cap": 12, "sites": W.CLIMB, "scale": 2.6},
    {"species": "MossCampion", "element": "Time", "count": 16, "cap": 22, "sites": W.BED, "scale": 2.4},
    {"species": "Frond", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.2},
    {"species": "RockTripe", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 2.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Dragonfly", "Space"), ("Dragonfly", "Time"), ("Rootvole", "Mass"), ("Weaver", "Time"), ("Wisp", "Space"))]
HIVES = []
