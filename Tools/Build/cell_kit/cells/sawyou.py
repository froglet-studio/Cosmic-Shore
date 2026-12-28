"""A fly, face to face: two great eyes of funnels, one of them cut open, and the core between them for the little brain it all goes to.

Every funnel sees one patch of the world and only one. All of them run inward to a stalk, and the stalks run into the core.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "sawyou"
SEED = 1433
NAME = "It Saw You Coming"
DESCRIPTION = "This is why you missed. A fly has four thousand eyes on each side of its face, and each one looks at a different bit of you. None of them sees very well. It gets a picture made of dots, but it gets it six times faster than you get yours, so as far as the fly is concerned the newspaper is coming down through treacle. One eye has been cut open so you can see how it is done. Fly down a funnel to where the wires begin, follow them in to the core, and go out by the other eye."
ORIGIN = {
    "maker": "a fly on a kitchen table, and somebody with a newspaper",
    "today": "the funnels are walls and see nothing",
    "needs": "eyes that each light when something crosses the one patch they look at, and pass the news inward",
}
WALLS, FACE, GLASS = W.TEAMS
UP = W.unit([0.04, 1.0, 0.10])
Z = np.array([-0.12, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
SQUASH = np.array((0.86, 1.22, 1.0))                                         # an eye is taller than it is wide


def spot(side, d, r):
    """A point at r (1 is the outside) along the direction d of an eye. d is in the eye's own (outward, up, forward)."""
    q = d * SQUASH * 545 * r
    return X * side * (565 + q[0]) + UP * (70 + q[1]) + Z * (120 + q[2])


def eyeball(w, side):
    for i, d in enumerate(W.fibonacci(190)):
        if d[0] < -0.22:
            continue
        cut = side < 0 and d[2] > 0.10 and d[1] < 0.42                       # the slice out of one of them
        x, y = W.tangent_pair(d)
        a0 = 0.35 * i
        n = W.unit(spot(side, d, 1.0) - spot(side, d, 0.9))
        for j in range(6):
            a, wide = a0 + math.tau * j / 6, 0.128
            e = x * math.cos(a) + y * math.sin(a)
            t = -x * math.sin(a) + y * math.cos(a)
            for k in range(4):                                               # the funnel's walls, narrowing inward
                r1, r0 = 0.97 - 0.15 * k, 0.97 - 0.15 * (k + 1)
                if cut and k < 2:
                    continue
                m = (r0 + r1) / 2
                p = spot(side, d + e * wide * 0.86, m)
                along = W.unit(spot(side, d + e * wide * 0.86, r1) - spot(side, d + e * wide * 0.86, r0))
                away = W.unit(spot(side, d + e * wide, m) - spot(side, d, m))
                w.part = "funnel"
                w.plate(p, away, along, (wide * 545 * m * 1.0, 4, 74), W.BLUE if k == 3 else WALLS)
        if not cut:                                                          # the lens: a boss of glass in a six-sided rim
            c = spot(side, d, 1.03)
            u = W.unit(spot(side, d + x * 0.1, 1.0) - spot(side, d, 1.0))
            w.part = "lens"
            if i % 11:
                w.plate(c + n * 10, n, u, (112, 10, 112), GLASS)
        else:
            w.part = "wire"
            limb(w, [spot(side, d, 0.40), spot(side, d, 0.66)], (13, 9), 4, 34, 8, "wire", GLASS, band=0)
    stalk = [spot(side, np.array((0.05, 0.0, -0.05)), 0.4), X * side * 500 - Z * 60 + UP * 40, X * side * 436 - Z * 20 + UP * 10]
    for j in range(7):                                                       # the wires gathered into a stalk
        a = math.tau * j / 7
        o = UP * math.cos(a) + Z * math.sin(a)
        limb(w, bend([p + o * (70 - 14 * k) for k, p in enumerate(stalk)]), (15, 13), 4, 36, 9, "wire", GLASS, band=0)


def mask(w):
    """What there is of a face: a brow, a stripe between the eyes, two feelers with a feather on each, and the mop it eats with."""
    for t in np.linspace(-1.05, 1.0, 17):
        for s in np.linspace(-1, 1, 5):
            p = UP * (690 * math.sin(t) + 60) + Z * (560 + 270 * math.cos(t) - 120 * s * s) + X * s * (92 + 40 * abs(t))
            if abs(t) < 0.72 or np.linalg.norm(p) < 450:
                continue
            w.part = "face"
            w.plate(p, W.unit(UP * math.sin(t) + Z * math.cos(t) + X * s * 0.5), X, (50, 14, 76), W.BLUE if abs(s) < 0.2 else FACE)
    for s in (-1, 1):
        L = bend([X * s * 84 + UP * 560 + Z * 640, X * s * 120 + UP * 520 + Z * 800, X * s * 140 + UP * 370 + Z * 880])
        limb(w, L, (30, 36, 44, 30), 7, 32, 18, "feeler", FACE, band=4)
        B = bend([L[-4], L[-4] + X * s * 120 + UP * 40 + Z * 40, L[-4] + X * s * 300 + UP * 190 + Z * 20])
        limb(w, B, (9, 7, 5), 4, 32, 8, "feeler", FACE, band=0)
        for k, p in enumerate(W.resample(np.array(B), 30)[2:]):
            for q in (-1, 1):
                w.part = "feeler"
                w.rod([p, p + UP * q * (62 - 4 * k) + X * s * 34], 6, 6, 32, W.BLUE)
    J = bend([UP * -470 + Z * 420, UP * -640 + Z * 560, UP * -800 + Z * 520])
    limb(w, J, (92, 66, 58, 74), 10, 40, 24, "mop", FACE, band=4)
    for s in (-1, 1):                                                        # the two pads, grooved to soak things up
        c = J[-1] - UP * 70 + X * s * 92
        ball(w, c, ((UP, 0.55), (X, 1), (Z, 1.25)), 118, 58, "mop", FACE, lambda q: False, 24)
        for k in range(-3, 4):
            w.part = "mop"
            w.rod([c - UP * 78 + Z * (34 * k) - X * 74, c - UP * 88 + Z * (34 * k), c - UP * 78 + Z * (34 * k) + X * 74], 9, 9, 36, W.BLUE)
    rng = np.random.default_rng(SEED)
    for k in range(34):                                                      # bristles, over the top and down the back
        d = W.unit(np.array((rng.uniform(-0.75, 0.75), 1.0, rng.uniform(-1.0, 0.55))))
        p = (X * d[0] * 0.8 + UP * d[1] + Z * d[2]) * rng.uniform(760, 800)
        o = W.unit(X * d[0] + UP * 1.1 - Z * 0.5)
        limb(w, bend([p, p + o * 110, p + o * 200 - Z * 60], 5), (13, 9, 5), 4, 42, 8, "bristle", FACE, band=0)


def swat(w):
    """The newspaper, on its way."""
    c, n = UP * 640 - Z * 760 + X * 60, W.unit(-UP * 0.55 + Z * 0.8)
    v = W.unit(np.cross(X, n))
    for i in range(-5, 6):
        for j in range(-4, 5):
            p = c + X * i * 74 + v * j * 62 - n * (14 * math.cos(i * 0.6) * 3)
            if 430 < np.linalg.norm(p) < 1140:
                w.part = "paper"
                w.plate(p, n, X, (54, 11, 66), W.BLUE)


def build(w):
    for side in (-1, 1):
        eyeball(w, side)
    mask(w)
    swat(w)
    e = setting.Empty(w, Z, 240)
    rng = np.random.default_rng(SEED + 1)
    for k, p in enumerate(e.places(40, 34, 110, low=440)):                   # crumbs of toast
        w.part = "crumb"
        n = W.unit(rng.normal(size=3))
        w.plate(p, n, W.tangent_pair(n)[0], (28, 22, 28), GLASS)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lens", "funnel", "feeler", "mop", "wire", "face", "bristle", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1165 + UP * 20, UP * 20, 114),
    "cut": eye(-X * 420 + Z * 1010 - UP * 200, -X * 620 + UP * 30, 100),
    "side": eye(X * 760 + Z * 860 + UP * 200, X * 420 + UP * 40, 100),
    "back": eye(-Z * 1090 + UP * 60, UP * 80, 108),
}
PARTS = {"nucleus": "Flytrap", "membrane": "Guestsfordinner", "cytoplasm": ("Longstare", "hourglass"), "sky": "Peacocks"}
FLORA = [
    {"species": "Sundew", "element": "Charge", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Horsefly", "Charge", 5), ("Chameleon", "Mass", 3), ("Swallow", "Space", 4), ("Trapdoor", "Time", 3))]
HIVES = []
