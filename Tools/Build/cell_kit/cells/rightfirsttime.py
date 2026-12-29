"""A space telescope unfolding itself: eighteen gold mirrors in a honeycomb behind the core, with the last wing of three still swinging into place, a small round mirror held out in front on three long legs, five thin sheets of sunshade being pulled tight one under another between booms, and one screwdriver, which is not supposed to be there.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rightfirsttime"
SEED = 2616
NAME = "Nobody Can Go and Fix It"
DESCRIPTION = "It would not fit in the rocket, so it was folded up. Now it has to unfold, by itself, a million miles from anybody, and there are three hundred and forty four things that have to go right, in order, once. The sheets are as thin as a crisp packet and as big as a tennis court. The gold is thinner than that. The left side has clicked. The right side is on its way round. Everybody who built it is in one room with a jar of peanuts, looking at a number. When it opens its eye it will see the first light that there ever was, which has been on its way here the whole time. Whose screwdriver is that?"
ORIGIN = {
    "maker": "ten thousand people, over twenty five years, in white paper hats",
    "today": "day thirteen, and three hundred and thirty nine down",
    "needs": "somewhere very cold and very dark, and a way of folding a tennis court",
}
SHADE, FRAME, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FLAT = 286.0                                                                 # across one mirror, side to side
BACK = 700.0


def lean(p):
    """The whole thing is turned a little, so that the sheets are seen in layers and the mirror not dead on."""
    x, y, z = p
    c, s = math.cos(0.30), math.sin(0.30)
    x, z = x * c - z * s, x * s + z * c
    c, s = math.cos(0.10), math.sin(0.10)
    return np.array([x, y * c + z * s, -y * s + z * c])


HINGE = 1.5 * FLAT * math.sin(math.pi / 3)


def bowl(x, y, swing=0.0):
    """A point of the big mirror, on its bowl. The right wing is still on its hinge, folded back by swing."""
    z = BACK - (x * x + y * y) / 2700
    if swing and x > HINGE:
        d = x - HINGE
        z0 = BACK - (HINGE * HINGE + y * y) / 2700
        x, z = HINGE + d * math.cos(swing), z0 + d * math.sin(swing)
    return np.array([x, y, z])


def mirror(w):
    side = FLAT / math.sqrt(3)
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) > 2 or (q == 0 and r == 0):
                continue
            cx, cy = 1.5 * side * q, FLAT * (r + q / 2)
            swing = 0.88 if q == 2 else 0.0
            n = 7
            for j in range(n):                                               # one mirror: seven strips
                v = (j + 0.5) / n * 2 - 1
                y = cy + v * FLAT / 2 * 0.93
                half = side * (1 - abs(v) / 2) * 0.93
                m = 4
                for i in range(m):
                    x = cx + ((i + 0.5) / m * 2 - 1) * half
                    p = bowl(x, y, swing)
                    if q == 2:                                               # the wing turns about its hinge, not about each mirror
                        p = bowl(HINGE + max(1.0, x - HINGE), y, swing)
                    a, b = bowl(x + 3, y, swing) - bowl(x - 3, y, swing), bowl(x, y + 3, swing) - bowl(x, y - 3, swing)
                    w.part = "mirror"
                    w.plate(lean(p), lean(np.cross(a, b)), lean(b), (half * 2 / m * 0.97, 12, FLAT * 0.93 / n * 0.97), GOLD)
            for k in range(6):                                               # its edge
                a0, a1 = math.tau * k / 6, math.tau * (k + 1) / 6
                e = [bowl(cx + side * 0.99 * math.cos(a), cy + side * 0.99 * math.sin(a), swing) + np.array([0, 0, 20]) for a in (a0, a1)]
                w.part = "edge"
                w.rod([lean(e[0]), lean(e[1])], 11, 18, 80, W.BLUE)
    for t in range(3):                                                       # the back of it: long beams across
        y = (-1, 0, 1)[t] * 250
        w.part = "frame"
        w.rod([lean(bowl(x, y) + np.array([0, 0, 74])) for x in np.linspace(-560, HINGE, 14)], 40, 30, 70, FRAME)
    for y in (-300, -100, 100, 300):                                         # the hinge that is working
        w.part = "frame"
        w.plate(lean(bowl(HINGE, y) + np.array([0, 0, 44])), lean(np.array([0, 0, 1.0])), UP, (36, 44, 80), FRAME)


SMALL = np.array([0.0, 40.0, -640.0])


def small_mirror(w):
    for x, y in ((0, 640), (-560, -330), (400, -430)):
        p = bowl(x, y)
        pts = [p + (SMALL - p) * t + np.array([x, y - 40, 0]) * 0.42 * math.sin(math.pi * t) for t in np.linspace(0.03, 0.97, 30)]
        w.part = "legs"
        w.rod([lean(q) for q in pts], 25, 25, 52, FRAME)
    for d, k in ((0, 1), (62, 6), (124, 12)):
        for i in range(k):
            a = math.tau * i / k
            w.part = "small mirror"
            w.plate(lean(SMALL + np.array([math.cos(a) * d, math.sin(a) * d, -(d / 62) ** 2 * 5])), lean(np.array([0, 0, 1.0])), lean(np.array([-math.sin(a), math.cos(a), 0]) if d else UP), (56, 14, 58), GOLD if d < 100 else W.BLUE)


def kite(t):
    """The outline of a sheet, as angle to distance: a long kite with six corners."""
    corners = [(0.0, 960), (0.95, 790), (2.19, 790), (math.pi, 960), (4.08, 750), (5.34, 750), (math.tau, 960)]
    for (a, p), (b, q) in zip(corners, corners[1:]):
        if a <= t <= b:
            f = (t - a) / (b - a)
            x = p * math.cos(a) * (1 - f) + q * math.cos(b) * f
            z = p * math.sin(a) * (1 - f) + q * math.sin(b) * f
            return math.hypot(x, z) * (1 - 0.13 * math.sin(math.pi * f))     # and pulled in between them


def shade(w):
    for s in range(5):
        y0 = -520 - 50 * s
        size = (0.97, 0.94, 0.91, 0.87, 0.82)[s]
        n = 54
        for j, f in enumerate((0.36, 0.54, 0.72, 0.90)):
            m = (24, 42, 58, 72)[j]
            for i in range(m):
                a = math.tau * (i + 0.5 * (j % 2)) / m
                r = kite(a) * f * size
                sag = 44 * (1 - f) + (26 * math.sin(a * 5 + s) if s == 4 and math.cos(a) > 0.2 else 0)
                p = np.array([r * math.cos(a), y0 - sag * 0.4 - (0.10 * s) * r * 0.55 * f, r * math.sin(a)])
                if not 450 < np.linalg.norm(p) < 1130 or (s > 0 and j < 2):  # only the top one goes all the way in
                    continue
                w.part = "shade"
                w.plate(lean(p), UP, lean(np.array([math.cos(a), 0, math.sin(a)])), (math.tau * r / m * 0.95, 8, kite(a) * 0.165 * size), W.BLUE if (s + j) % 2 and s else SHADE)
    for a in (0.0, 0.95, 2.19, math.pi, 4.08, 5.34):                         # the booms that pull the corners out
        o = np.array([math.cos(a), 0, math.sin(a)])
        r = kite(min(a, math.tau))
        w.part = "booms"
        w.rod([lean(o * q + UP * -500) for q in np.linspace(300, r * 0.93, 12)], 22, 22, 60, FRAME)
        w.rod([lean(o * r * 0.95 + UP * y) for y in (-470, -600, -700) if np.linalg.norm(o * r * 0.95 + UP * y) < 1110] or [lean(o * r * 0.9 + UP * -480), lean(o * r * 0.9 + UP * -560)], 18, 18, 60, FRAME)
    for i in range(18):                                                      # the box underneath with the works in it
        a = math.tau * i / 18
        for k in range(3):
            w.part = "works"
            w.plate(lean(np.array([math.cos(a) * 150, -850 - 62 * k, math.sin(a) * 150])), lean(np.array([math.cos(a), 0, math.sin(a)])), UP, (48, 20, 56), FRAME if (i + k) % 3 else W.BLUE)


def screwdriver(w):
    m, d = np.array([-560.0, 520.0, -560.0]), W.unit(np.array([0.72, 0.50, 0.30]))
    a, b = W.tangent_pair(d)
    for k in range(5):
        for i in range(6):
            t = math.tau * i / 6
            o = a * math.cos(t) + b * math.sin(t)
            w.part = "screwdriver"
            w.plate(m - d * (40 + 34 * k) + o * (30, 34, 34, 34, 26)[k], o, d, (30, 14, 32), SHADE)
    w.part = "screwdriver"
    w.rod([m + d * t for t in (0, 60, 120, 180)], 17, 17, 60, W.BLUE)
    w.plate(m + d * 208, a, d, (36, 9, 44), W.BLUE)


def build(w):
    mirror(w)
    small_mirror(w)
    shade(w)
    screwdriver(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1090), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mirror", "small mirror", "legs", "booms", "screwdriver", "shade", "frame", "works", "edge")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-520, 170, -900], [40, -60, 160], 104),
    "sheets": eye([-1010, -430, -470], [0, -640, 0], 96),
    "wing": eye([1010, 260, 250], [330, 40, 640], 100),
    "above": eye([-120, 1060, -430], [0, -80, 80], 104),
}
PARTS = {"nucleus": "Whichofus", "membrane": "Moonshot", "cytoplasm": ("Fireworks", "streams"), "sky": "Listeners"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Gecko", "Time", 3))]
HIVES = []
