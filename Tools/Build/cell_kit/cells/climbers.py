"""The thing that makes ants climb.

It is a fungus. It gets into an ant on the forest floor and a few days later the ant leaves her road, climbs to exactly the
height the fungus likes, bites the underside of a leaf along the vein, and never lets go. Then a stalk comes out at the back
of her neck. The other ants, down on the road, know to keep away.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "climbers"
SEED = 1031
NAME = "The Climbers"
DESCRIPTION = "Down on the floor the ants are on their road. But look up. Under the leaves, all at one height, there are others, holding on by their jaws and quite still, and something tall has grown out of each. Fly along beneath them, and do not wonder too long why they climbed."
ORIGIN = {
    "maker": "a living fungus that drives",
    "today": "a fungus here lives on what is already dead",
    "needs": "a flora that takes a fauna, walks it to where the flora wants to be, and grows there",
}
N = 17
LEVEL = 800.0                                                   # where it likes to be


def ant(w, c, go, up, S, dom, k, grip):
    """Three beads and six legs. `up` is her back. Gripping, her legs hang and only the jaws hold."""
    s = np.cross(up, go)
    ball = lambda p, g, r, l, n, m: T.turned(w, p, g, lambda v: (r * math.sin(math.pi * (0.07 + 0.86 * v)), l * (2 * v - 1)), n, m, dom, thick=7)
    w.part = "ant"
    ball(c - go * S * 0.62 - up * S * 0.04, W.unit(go - up * 0.12), S * 0.25, S * 0.36, 9, 6)
    ball(c - go * S * 0.02, go, S * 0.14, S * 0.27, 7, 4)
    ball(c + go * S * 0.45 + up * S * 0.03, go, S * 0.21, S * 0.21, 8, 4)
    for z in (-1, 1):
        for j in range(3):
            a = c + go * S * (0.14 - 0.15 * j) + s * z * S * 0.13
            b = a + s * z * S * 0.34 + up * S * (0.24 if not grip else 0.02) + go * S * (0.20 - 0.22 * j)
            e = b + s * z * S * (0.26 if not grip else 0.10) - up * S * (0.62 if not grip else 0.42) + go * S * (0.10 - 0.16 * j)
            w.rod([a, (a + b) / 2, b], S * 0.055, S * 0.055, S * 0.2, dom)
            w.rod([b, (b + e) / 2, e], S * 0.042, S * 0.042, S * 0.3, dom)
        h = [c + go * S * 0.60 + s * z * S * 0.09 + up * S * 0.10, c + go * S * 0.78 + s * z * S * 0.32 + up * S * 0.20, c + go * S * 1.12 + s * z * S * 0.36 + up * S * 0.02]
        w.rod(h, S * 0.035, S * 0.035, S * 0.26, dom)
        w.plate(c + go * S * 0.72 + s * z * S * 0.07 + up * S * (0.09 if grip else 0), up, W.unit(go - s * z * 0.4 + up * (0.5 if grip else 0)), (S * 0.05, S * 0.05, S * 0.20), dom)


def spear(w, p, g, L, dom, head, k):
    """The stalk, bent toward the light, with its swollen collar."""
    o = T.round_about(g, k * 1.7)
    e = lambda t: p + g * L * t + o * L * 0.20 * math.sin(2.6 * t)
    w.part = "stalk"
    w.rod([e(t) for t in np.linspace(0, 1, 9)], 13, 13, L / 9, dom, taper=lambda t: 1.3 - 0.7 * t)
    w.part = "head"
    T.turned(w, e(0.66), W.unit(e(0.72) - e(0.60)), lambda v: (31 * math.sin(math.pi * (0.08 + 0.84 * v)), 44 * (2 * v - 1)), 9, 5, head, thick=8, k=k)
    x, y = W.tangent_pair(g)
    for j in range(9):                                          # what falls from it
        a = j * W.GOLDEN
        w.plate(e(0.66) + (x * math.cos(a) + y * math.sin(a)) * (58 + 9 * (j % 3)) + g * (12 - 11 * j), g, x * math.cos(a) + y * math.sin(a), (8, 8, 13), head)


def build(w):
    green, bad, ants = W.TEAMS
    feet = T.spread(N, 1031, jitter=0.4)
    k = 0
    for i, d in enumerate(feet):
        dom = green
        lean = T.round_about(d, i * 2.0)
        H = LEVEL - T.FLOOR + (150, 60, 235)[i % 3]
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 40 * math.sin(2.2 * t)
        w.part = "stem"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 20)], lambda t: 20 - 9 * t, 6, 38, dom, thick=7, stagger=0.5)
        for j in range(6):
            r = (560, 660, LEVEL + 26, LEVEL + 26, 930, 1010)[j]
            t = (r - T.FLOOR - 5) / H
            if t > 0.99:
                continue
            special = j in (2, 3)
            o = T.round_about(d, i * 1.1 + j * 2.4)
            s = np.cross(d, o)
            L = 340 if special else 235 - 14 * j
            p = at(t)
            f = lambda u, v: p + o * (16 + L * v) + s * (u - 0.5) * L * 0.50 * math.sin(math.pi * (0.09 + 0.86 * v)) ** 0.7 + d * (L * (0.30 * v - 0.36 * v * v) + 0.10 * L * abs(2 * u - 1))
            w.part = "leaf"
            T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(0, 1, 9), dom, thick=6, skip=lambda a, b: (a * 3 + b * 5 + i + j) % 23 == 0)
            if special and k % 5 != 4:                          # biting the vein from below, back to the ground
                S = 158 + 14 * math.sin(k * 2.0)
                c = f(0.5, 0.52) - d * (S * 0.30 + 12)
                go = W.unit(o * (1 if k % 2 else -1) + s * 0.5 * math.sin(k * 1.9))
                ant(w, c, go, d, S, ants, k, True)
                n = c + go * S * 0.23 - d * S * 0.16
                spear(w, n, W.unit(-d * 0.85 + go * 0.25 + s * 0.3 * math.sin(k)), 215 + 40 * math.sin(k * 1.3), bad, bad, k)
                w.part = "thread"                               # stitched to the leaf
                for q in range(6):
                    b = T.round_about(d, q * math.tau / 6 + k)
                    w.rod([c + b * S * 0.30 + d * S * 0.10, c + b * S * 0.55 + d * S * 0.34], 5, 5, S * 0.3, bad)
            k += special
        for j in range(2):
            b = T.ground(d, T.round_about(d, i + j * math.pi), 112, 2)
            w.sow(b, b, W.BED)
    # the road, right round, with everyone on it who is well
    road = lambda t: W.unit(np.array([math.cos(t), 0.45 * math.sin(2 * t + 0.4), math.sin(t)]))
    n = 30
    for j in range(n):
        t = j * math.tau / n
        d = road(t)
        go = W.unit(road(t + 0.02) - road(t - 0.02))
        s = np.cross(d, go)
        if any(d @ f > 0.986 for f in feet):
            continue
        S = 74
        side = 34 if j % 2 else -34
        ant(w, d * (T.FLOOR + 52) + s * side, go if j % 2 else -go, d, S, ants, j, False)
        w.part = "crumb"
        if j % 4 == 0:                                          # a piece of leaf held up like a sail
            h = go if j % 2 else -go
            w.plate(d * (T.FLOOR + 52) + s * side + h * S * 0.8 + d * 62, s, d, (56, 5, 74), green if j % 3 else bad)
    w.part = "bones"                                            # beneath each climber, a ring nobody crosses
    for i, d in enumerate(T.spread(14, 91, jitter=0.4)):
        for q in range(9):
            o = T.round_about(d, q * math.tau / 9 + i)
            w.plate(T.ground(d, o, 58, 9), d, np.cross(d, o), (13, 13, 30), bad)


F = T.spread(N, 1031, jitter=0.4)
D0 = F[4]
O0 = T.round_about(D0, 4 * 1.1 + 2 * 2.4)
S0 = np.cross(D0, O0)
D1 = F[7]
O1 = T.round_about(D1, 7 * 1.1 + 2 * 2.4)
SHOTS = {
    "whole": {"azimuth": 140, "elevation": -12, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "climber": {"pos": (D0 * 640 - S0 * 420 + O0 * 330).tolist(), "target": (D0 * 730 + O0 * 150).tolist(), "fov": 84},
    "level": {"pos": (D1 * 600 + O1 * 520 - np.cross(D1, O1) * 330).tolist(), "target": (D1 * 730).tolist(), "fov": 98},
    "road": {"pos": (W.unit(np.array([math.cos(0.3), 0.45 * math.sin(1.0), math.sin(0.3)])) * 600).tolist(), "target": (W.unit(np.array([math.cos(1.0), 0.45 * math.sin(2.4), math.sin(1.0)])) * 480).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Gorillatower", "membrane": "Beanstalk", "cytoplasm": ("Sprig", "twine"), "sky": "Fairyring"}
FLORA = [
    {"species": "DevilsFingers", "element": "Charge", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
    {"species": "LanternCap", "element": "Mass", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Charge"), ("Ant", "Mass"), ("Ant", "Time"), ("LeafInsect", "Space"), ("Gecko", "Time"), ("Beetle", "Space"))]
HIVES = []
