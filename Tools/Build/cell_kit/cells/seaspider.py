"""A sea spider with the core where its body ought to be, and eight legs going off in all directions.

There is so little of it in the middle that it has to keep its stomach in its legs.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seaspider"
SEED = 929
NAME = "Nearly All Legs"
DESCRIPTION = "A sea spider is nearly all legs. There is no room for a stomach in the middle, so it keeps that in the legs too, and you can see it going down every one of them. The core is all the body it has. Pick a leg and fly along the inside of it from the hip to the claw, or go in and out of all eight and count them."
PARTS = {"nucleus": "Knifewheel", "membrane": "Reefwall", "cytoplasm": ("Webbing", "even"), "sky": "Highwire"}
ORIGIN = {
    "maker": "a living sea spider from very cold water",
    "today": "a creature has its crystal and its prisms in one body",
    "needs": "a creature that is nearly all limb: its food can be seen moving down inside its legs, and it can lose any of them and go on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELL, GUT, EGG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def leg(a, m):
    """The joints of one leg, seen from above. a is the angle from the front, m the side."""
    d = X * m * math.sin(a) + Y * math.cos(a)
    side = X * m * math.cos(a) - Y * math.sin(a)
    j = 0.5 + 0.5 * math.sin(a * 5.1 + m)
    return [d * 470 - Z * 60, d * 580 - Z * 150, d * 830 - Z * (300 + 40 * j) + side * 30, d * 990 - Z * (110 - 60 * j) + side * 60, d * 1010 + Z * 200 + side * 40, d * 900 + Z * (500 + 40 * j)]


def legs(w):
    for m in (-1, 1):
        for n, a in enumerate((0.52, 1.17, 1.86, 2.58)):
            J = leg(a, m)
            for k in range(5):
                A, C = J[k], J[k + 1]
                g = W.unit(C - A)
                L = np.linalg.norm(C - A)
                r0, r1 = (78, 66, 70, 52, 38)[k], (62, 74, 50, 38, 14)[k]
                o = W.unit(A + C)
                o = W.unit(o - g * (o @ g))
                s_ = np.cross(o, g)
                count = max(3, int(L / 46))
                for i in range(count):                                     # open hoops: you can see in
                    t = (i + 0.5) / count
                    r = (r0 + (r1 - r0) * t) * (1.0 + 0.22 * math.cos(math.tau * t))
                    p = A + (C - A) * t
                    ends = i in (0, count - 1)
                    f0 = 6
                    for q in range(f0):
                        f = math.tau * (q + 0.5) / f0
                        if q in (0, 5) and not ends:                       # the window along the top
                            continue
                        dd = o * math.cos(f) + s_ * math.sin(f)
                        e = p + dd * r
                        if 440 < np.linalg.norm(e) < 1125:
                            w.part = "knuckle" if ends else "leg"
                            w.plate(e, dd, g, (math.tau * r / f0 * 0.80, 5.5, L / count * 0.82), W.BLUE if ends else SHELL)
                w.part = "gut"                                             # and its dinner on the way down
                P = [A + (C - A) * t + o * 7 * math.sin(20 * t + k) for t in np.linspace(0.05, 0.95, max(3, int(L / 40)))]
                w.rod(P, 38 - 4 * k, 38 - 4 * k, 37, GUT, normal=o)
            e = J[5]
            g = W.unit(J[5] - J[4])
            w.part = "claw"
            w.rod([hold(e + g * x + W.unit(-e) * 0.002 * x * x, 470, 1120) for x in (20, 56, 92)], 24, 20, 34, EGG, normal=X, taper=lambda t: 1.2 - 0.8 * t)


def middle(w):
    """Four rings and a collar at each hip. That is all of it."""
    for k, y in enumerate((-330, -110, 110, 330)):
        r = math.sqrt(500 ** 2 - y * y * 0.9)
        n = int(math.tau * r / 62)
        for i in range(n):
            f = math.tau * i / n
            if math.cos(f) > 0.45 and abs(y) < 200:
                continue
            d = at(math.sin(f), 0, math.cos(f))
            w.part = "ring"
            w.plate(d * r + Y * y, W.unit(d * r + Y * y), W.unit(np.cross(Y, d)), (44, 8, 54), SHELL if i % 5 else W.BLUE)
    # the head: a long snout, a little tower with four eyes in it, and two feelers
    tube(w, (at(0, 470, 150), at(0, 600, 230), at(0, 790, 300), at(0, 960, 320)), [(0, 100), (0.35, 74), (0.7, 104), (1, 50)], [(0, 90), (0.35, 70), (0.7, 100), (1, 50)], 13, 38,
         lambda s, f, i, q: ("snout", EGG if i in (8, 11) else W.BLUE if i == 4 else SHELL), hi=1110)
    c = at(0, 500, 330)
    w.part = "tower"
    ball(w, c, (X, Y, Z), (62, 62, 96), 40, (32, 10, 32), SHELL)
    for m in (-1, 1):
        for n in (-1, 1):
            w.part = "eye"
            ball(w, c + at(m * 58, n * 46, 66), (X, Y, Z), (30, 30, 30), 18, (23, 13, 23), EGG)
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1110) for p in B.bezier([at(m * 110, 560, 250), at(m * 260, 700, 420), at(m * 200, 900, 480), at(m * 90, 990, 400)], 18)]), 36), 28, 24, 34, SHELL, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    tube(w, (at(0, -480, 130), at(0, -590, 200), at(0, -690, 330)), [(0, 66), (1, 26)], [(0, 66), (1, 26)], 6, 34, lambda s, f, i, q: ("stub", SHELL if i % 2 else W.BLUE))


def eggs(w):
    """He carries them, in balls, on a pair of legs he keeps for it."""
    for m in (-1, 1):
        P = B.bezier([at(m * 170, 470, 210), at(m * 420, 440, 480), at(m * 420, 40, 640), at(m * 200, -330, 620)], 40)
        w.part = "bracelet"
        w.rod(W.resample(np.array([hold(p, 500, 1100) for p in P]), 38), 20, 18, 36, SHELL, normal=X)
        for i in range(4):
            p = P[10 + 8 * i]
            w.part = "egg"
            ball(w, hold(p + at(m * 62, 0, 40), 560, 1080), (X, Y, Z), (52, 52, 52), 34, (30, 26, 30), lambda q, d: W.BLUE if q % 6 == 0 else EGG)


def build(w):
    middle(w)
    legs(w)
    eggs(w)
    B.first(w, "eye", "tower", "snout", "gut", "knuckle", "egg", "leg", "claw", "ring", "stub", "feeler", "bracelet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 40, 1165).tolist(), "target": at(0, 0, 0).tolist(), "fov": 122},
    "leg": {"pos": at(-900, 420, 560).tolist(), "target": at(-300, 120, -60).tolist(), "fov": 104},
    "face": {"pos": at(420, 760, 800).tolist(), "target": at(0, 480, 200).tolist(), "fov": 100},
    "under": {"pos": at(300, -300, -1090).tolist(), "target": at(0, 0, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SeaSpider", "Space"), ("SeaSpider", "Time"), ("Isopod", "Mass"), ("FeatherStar", "Charge"))]
HIVES = []
