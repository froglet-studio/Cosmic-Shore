"""A rubber stamp half way up from the paper: a turned wooden handle with the core for its knob, the block with a raised star in a ring, the inky print under it, and the pad.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "intriplicate"
SEED = 2151
NAME = "And the Pink One Is for You"
DESCRIPTION = "You have come to the right window. It is the one you were at first. The core is the knob on the handle, polished by thirty years of the same palm, and it has just come down and is on the way up again, and there underneath it is the star, in its ring, still wet, a little bit crooked. That is you done. That is all it needed. Fly in under the block while there is room, between the star that stamps and the star that is stamped, they are the wrong way round from one another, like you and a mirror. It does this four hundred times a day. It has never once been asked what it thinks. The white one is for them, the yellow one goes in a drawer, and the pink one is for you. Do not lose that. You will be asked for it at the other window."
ORIGIN = {
    "maker": "an office with a very long corridor",
    "today": "five to four, and they shut at four",
    "needs": "a heavy thing on its way up, the mark that it left, and just enough room between",
}
WOOD, PAPER, INK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.22, 0.95, 0.10])
X = W.unit(np.array([0.95, 0.0, 0.30]) - Y * float(np.array([0.95, 0.0, 0.30]) @ Y))
Z = np.cross(X, Y)
YP = W.unit([0.03, 0.99, 0.12])                                              # the desk lies flatter than the stamp
XP = W.unit(np.array([0.97, 0.0, 0.18]) - YP * float(np.array([0.97, 0.0, 0.18]) @ YP))
ZP = np.cross(XP, YP)


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def star(x, z, r):
    """Is this place in the star or in its ring?"""
    d, f = math.hypot(x, z), math.atan2(x, z)
    k = (f / (math.tau / 5)) % 1.0
    k = abs(k - 0.5) * 2                                                     # one at a point, none in a notch
    edge = r * (0.30 + 0.36 * k ** 1.25)
    return d < edge or 0.80 * r < d < 0.97 * r


def turned(w):
    """The handle: a cup the core sits in, a thin waist and a skirt, turned on a lathe, with pale rings cut in it."""
    prof = [(-60, 474), (-150, 470), (-235, 430), (-310, 370), (-372, 290), (-428, 205), (-490, 158), (-560, 150), (-628, 190), (-680, 280)]
    prof = [(a, r) for a, r in prof if math.hypot(a, r) > 452]
    P = W.resample(np.array([(r, a, 0.0) for a, r in prof]), 66)
    g = np.gradient(P, axis=0)
    for i, (q, t) in enumerate(zip(P, g)):
        t = t / np.linalg.norm(t)
        m = max(7, int(math.tau * q[0] / 68))
        for j in range(m):
            if i < 4 and 0 <= j - m * 0.02 < m * 0.17:                       # a door in the cup
                continue
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = X * math.cos(f) + Z * math.sin(f)
            p = Y * q[1] + d * q[0]
            if ok(p):
                w.part = "handle"
                w.plate(p, d * -t[1] + Y * t[0], d * t[0] + Y * t[1], (math.tau * q[0] / m * 0.93, 14, 61), W.BLUE if i % 4 == 3 else WOOD)


def block(w):
    """The block, and the star standing down from it."""
    top, low = -706.0, -770.0
    for i in range(-8, 9):
        for j in range(-6, 7):
            x, z = i * 70.0, j * 70.0
            p = Y * top + X * x + Z * z
            if ok(p):
                w.part = "block"
                w.plate(p, Y, X, (65, 14, 65), WOOD)
            if star(x, z, 420) and ok(Y * low + X * x + Z * z):
                w.part = "star"
                w.plate(Y * low + X * x + Z * z, Y, X, (66, 40, 66), INK)
    for s in (-1, 1):
        for i in range(-8, 9):
            p = Y * (top - 34) + X * (i * 70) + Z * s * 462
            if ok(p):
                w.part = "block"
                w.plate(p, Z * s, X, (56, 14, 65), W.BLUE)
        for j in range(-6, 7):
            p = Y * (top - 34) + Z * (j * 70) + X * s * 602
            if ok(p):
                w.part = "block"
                w.plate(p, X * s, Z, (56, 14, 65), W.BLUE)


def desk(w):
    """Three sheets, the wrong way round, and the print on the top one."""
    n = 0
    for k, (turn, drop, dx, dz) in enumerate(((0.10, 0, 0, 40), (-0.16, 34, 150, 90), (0.34, 68, -190, 60))):
        c, s = math.cos(turn), math.sin(turn)
        u, v = XP * c + ZP * s, ZP * c - XP * s
        for i in range(-11, 12):
            for j in range(-9, 10):
                x, z = i * 60.0, j * 60.0
                if k and abs(x) < 480 and abs(z) < 330:
                    continue
                p = YP * (-985 - drop) + XP * dx + ZP * dz + u * x + v * z
                p = p + YP * 0.00016 * (x * x + z * z)                       # sheets curl a little at the edge
                if not ok(p, 446, 1160):
                    continue
                mark = k == 0 and star(x, z, 420)
                w.part = "print" if mark else "sheet"
                w.plate(p, YP - u * 0.00032 * x - v * 0.00032 * z, u, (55, 14 if mark else 11, 55), INK if mark else (W.BLUE if j % 4 == 0 and abs(i) > 7 else PAPER))


def pad(w):
    """The ink pad with its lid up, away to one side, and a paper clip or two that went flying."""
    c = X * 760 - Y * 330 + Z * 330
    for i in range(-3, 4):
        for j in range(-2, 3):
            for y, col, part in ((0, INK, "pad"), (-52, WOOD, "tin")):
                p = c + X * i * 70 + Z * j * 70 + Y * y
                if ok(p):
                    w.part = part
                    w.plate(p, Y, X, (65, 18, 65), col)
            p = c - Z * 190 + Y * (60 + 66 * (j + 2)) + X * i * 70 - Z * 26 * (j + 2)
            if ok(p):
                w.part = "tin"
                w.plate(p, Z + Y * 0.4, X, (62, 12, 65), W.BLUE if abs(i) == 3 or abs(j) == 2 else WOOD)
    rng = np.random.default_rng(SEED)
    for k in range(11):
        c = W.unit(rng.normal(size=3) + UP * 0.6) * rng.uniform(680, 980)
        a, b = W.tangent_pair(W.unit(rng.normal(size=3)))
        pts = []
        for r, y0, y1 in ((34, -70, 80), (26, -50, 60)):
            pts += [c + a * r * s * math.cos(f) + b * (y1 + r * math.sin(f)) for s in (1,) for f in np.linspace(0, math.pi, 8)]
            pts += [c + a * (r * math.cos(f)) + b * (y0 + r * math.sin(f)) for f in np.linspace(math.pi, math.tau - 0.4, 8)]
        if all(ok(p, 470, 1130) for p in pts):
            w.part = "clip"
            w.rod(pts, 16, 16, 42, INK if k % 2 else W.BLUE)


def build(w):
    turned(w)
    block(w)
    desk(w)
    pad(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "star", "print", "clip", "handle", "pad", "block", "tin", "sheet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1080 - Y * 60 - X * 160, -Y * 330, 112),
    "under": eye(Z * 860 - Y * 700 - X * 420, -Y * 880, 100),
    "pad": eye(X * 1060 + Y * 160 + Z * 200, -Y * 300, 106),
    "above": eye(Y * 760 + Z * 720 - X * 330, -Y * 330, 104),
}
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Keys", "cytoplasm": ("Parade", "layers"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 2), ("Raccoon", "Charge", 2), ("Starling", "Space", 4), ("Gecko", "Time", 3))]
HIVES = []
