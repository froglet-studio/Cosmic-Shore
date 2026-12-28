"""A pond skater standing on the water, and the other one standing on the other side of it, with the core half way through.

Neither of them has ever gone to see.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "waterstrider"
SEED = 1086
NAME = "The One Underneath Does Everything It Does"
DESCRIPTION = "It stands on the water because it is too light to go in. The water bends under each foot and does not break. There is another one just like it underneath, standing on the other side, foot to foot, that moves when it moves. The core has got half way through. Skim the water between the legs, then go down through the gap and do it all again upside down."
PARTS = {"nucleus": "Hippopotamus", "membrane": "Kingofthepond", "cytoplasm": ("Reedbed", "even"), "sky": "Hehasgotone"}
ORIGIN = {
    "maker": "living pond skaters, and whatever falls in",
    "today": "the space of a cell is the same all through",
    "needs": "a skin across the middle of a cell that light things can stand on and heavy things fall through",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ABOVE, WATER, BELOW = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


# the pond is tipped towards the pilots, so that it is seen as a surface and not as a line
UP = W.unit(at(0.13, 0.90, 0.42))
ALONG = W.unit(X - UP * (X @ UP))
OVER = np.cross(ALONG, UP)

FEET = [(-760, 330), (-800, -300), (640, 560), (700, -520), (-330, 640), (-300, -650)]


def lay(x, z, y):
    return ALONG * x + OVER * z + UP * y


def dent(x, z):
    """How far the water has gone down here."""
    return sum(-46 * math.exp(-((x - a) ** 2 + (z - b) ** 2) / 9000) for a, b in FEET[:4])


def water(w):
    for row in range(13):
        r = 470 + 50 * row
        n = int(math.tau * r / 66)
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            x, z = r * math.cos(a), r * math.sin(a)
            y = dent(x, z) + 7 * math.sin(r / 42)
            near = min(math.hypot(x - p, z - q) for p, q in FEET[:4])
            if near < 40 or r > 1085:
                continue
            ripple = math.sin(near / 20)
            if near > 250 and row % 3 != 0 or 150 < near < 205:
                continue
            nn = W.unit(UP - ALONG * (dent(x + 9, z) - dent(x - 9, z)) / 18 - OVER * (dent(x, z + 9) - dent(x, z - 9)) / 18)
            w.part = "water"
            w.plate(lay(x, z, y), nn, W.unit(lay(-math.sin(a), math.cos(a), 0)), (38, 12, 58), W.BLUE if near < 250 and ripple > 0.45 or near >= 250 and row % 5 == 0 else WATER)
    for k in range(2):                                                     # and round the core, where it climbs a little
        w.part = "rim"
        w.ring(UP * 0, UP, 440 + 30 * k, 44, 26, 22, W.BLUE if k else WATER, face="axis")


def skater(w, s, dom):
    """s is 1 for this one and -1 for the other."""
    def pt(x, z, y):
        return lay(x, z, y * s)
    n = 17
    line = [pt(-440 + 900 * t, 0, 575 + 40 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
    b = B.Body(B.path(np.array(line)), [(0, 34), (0.12, 58), (0.24, 60), (0.34, 108), (0.6, 98), (0.85, 60), (1, 22)], [(0, 32), (0.12, 50), (0.24, 46), (0.34, 66), (0.6, 60), (0.85, 40), (1, 16)], back=UP * s)
    skin(w, b, 23, 36, 15, lambda t, f, i, q: ("body", W.BLUE if i % 4 == 0 else dom))
    for m in (-1, 1):
        c, z, o, s_ = b.frame(0.03)
        w.part = "eye"
        ball(w, c + s_ * m * 56 + o * 10, (X, Y, Z), (38, 38, 38), 26, (25, 18, 25), WATER)
        w.part = "feeler"
        w.rod([c - z * L + s_ * m * (26 + 0.5 * L) + o * (30 + 0.16 * L) for L in np.arange(30, 260, 38)], 14, 14, 35, dom, normal=o)
        # short ones in front, for holding on to supper
        r = b.frame(0.16)[0]
        K = [r + s_ * m * 46, pt(-500, 170 * m, 560), pt(-600, 150 * m, 400), pt(-560, 90 * m, 330)]
        w.part = "arm"
        w.rod(W.resample(np.array([hold(p, 480, 1120) for p in B.bezier(K, 24)]), 38), 32, 28, 35, dom, taper=lambda t: 1.2 - 0.5 * t)
    for (fx, fz), root in zip(FEET[:4], (0.36, 0.36, 0.44, 0.44)):         # and four long ones, for the water
        r = b.frame(root)[0]
        m = 1 if fz > 0 else -1
        knee = pt(fx * 0.52 + 20, fz * 0.80 + 110 * m, 700)
        K = [r + OVER * m * 70, pt(fx * 0.22 + 20, fz * 0.45 + 60 * m, 760), knee, pt(fx * 0.90, fz * 0.96, 330), pt(fx, fz, 16)]
        R = W.resample(np.array([hold(p, 480, 1120) for p in B.bezier(K, 60)]), 42)
        w.part = "leg"
        for q in range(3):
            f = q / 3 * math.tau
            g0 = W.unit(R[-1] - R[0])
            u = W.unit(np.cross(g0, UP))
            v = np.cross(g0, u)
            w.rod([p + (u * math.cos(f) + v * math.sin(f)) * 17 for p in R], 29, 13, 39, W.BLUE if q == 0 else dom, normal=u * math.cos(f) + v * math.sin(f), taper=lambda t: 1.15 - 0.45 * t)
        foot = pt(fx, fz, 10)
        d = W.unit(lay(fx, fz * 0.4, 0))
        w.part = "foot"
        w.rod([hold(foot + d * L, 480, 1125) for L in (-70, -30, 34, 74)], 26, 18, 36, dom, normal=UP)


def visitor(w):
    """A fly that came down on the wrong part of the pond, and the same fly."""
    for s in (1, -1):
        c = lay(-120, 690, 46 * s)
        w.part = "fly"
        ball(w, c, (ALONG, UP, OVER), (74, 34, 38), 30, (26, 16, 26), ABOVE if s < 0 else BELOW)
        for m in (-1, 1):
            for k in range(3):
                w.plate(c + ALONG * (10 + 40 * k) + OVER * m * (48 + 20 * k) + UP * s * 30, UP, W.unit(ALONG + OVER * m * 0.7), (30, 12, 40), W.BLUE)


def build(w):
    skater(w, 1, ABOVE)
    skater(w, -1, BELOW)
    visitor(w)
    water(w)
    B.first(w, "eye", "feeler", "arm", "leg", "foot", "body", "fly", "rim", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": at(-520, 820, 620).tolist(), "target": at(0, 160, 0).tolist(), "fov": 110},
    "skim": {"pos": at(-1000, 330, 260).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
    "below": {"pos": at(420, -880, 560).tolist(), "target": at(0, -160, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WaterStrider", "Time"), ("Backswimmer", "Charge"), ("Pike", "Space"), ("Tadpole", "Mass"))]
HIVES = []
