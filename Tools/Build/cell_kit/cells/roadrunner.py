"""A roadrunner at full speed over the core, with more legs than it has got.

The lizard was also going at full speed.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "roadrunner"
SEED = 1121
NAME = "It Can Fly, It Cannot Be Bothered"
DESCRIPTION = "It has perfectly good wings. It uses them to turn corners. If you count its legs while it is running there are eleven, and if you count them when it stops there are two, and it has a lizard. The core is what the legs are going round. Get in among the feet, keep up with them if you can, and leave by the road before somebody blows a horn."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Kaijuday", "cytoplasm": ("Underarock", "streams"), "sky": "Saguaro"}
ORIGIN = {
    "maker": "a living roadrunner in a hurry on a straight desert road",
    "today": "a creature that runs has as many legs as it has",
    "needs": "a creature that goes so fast that its legs are in all their places at once",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, ROAD, LEG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def ring(deg, r, z=0.0):
    a = math.radians(deg)
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * z


def legs(w):
    """Eleven places that two legs are in. The two real ones are whole, and the rest are on their way."""
    for k in range(11):
        a = -178 + 17.6 * k
        real = k in (1, 5, 9)
        side = 90 if k % 2 else -90
        P = [ring(a + 13, 490, side), ring(a + 9, 600, side), ring(a - 11, 740, side), ring(a + 1, 870, side), ring(a + 5, 1000, side)]
        R = W.resample(np.array([hold(p, 488, 1105) for p in B.bezier(P, 70)]), 40)
        w.part = "leg" if real else "blur"
        w.rod(R, 96 if real else 46, 74 if real else 40, 40, LEG if real else (lambda i, *_: LEG if i % 3 else W.BLUE), normal=Z, taper=lambda t: 1.25 - 0.75 * min(1, t * 1.6))
        f = R[-1]
        t_ = W.unit(-X * math.sin(math.radians(a)) + Y * math.cos(math.radians(a)))
        for u, v in ((1, 0.4), (1, -0.4), (-1, 0.4), (-1, -0.4)):          # two toes forward and two back
            d = W.unit(t_ * u + Z * v)
            w.part = "toe" if real else "blur toe"
            w.rod([hold(f + W.unit(f) * 22 + d * s, 480, 1120) for s in ((26, 60, 94, 124) if real else (28, 62, 92))], 34 if real else 24, 24, 32, LEG, normal=W.unit(f), taper=lambda t: 1.2 - 0.6 * t)


def bird(w):
    b = B.Body(B.path([at(-420, 610, 0), at(-240, 690, 0), at(0, 720, 0), at(230, 730, 0), at(410, 765, 10), at(530, 835, 20)]), [(0, 60), (0.25, 140), (0.5, 160), (0.72, 84), (0.85, 58), (1, 60)], [(0, 50), (0.25, 120), (0.5, 130), (0.72, 84), (0.85, 58), (1, 60)], back=Y)
    skin(w, b, 24, 44, 22, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 5 == 0 else BIRD))
    for m in (-1, 1):                                                      # a wing, for corners
        for k in range(9):
            r = at(180 - 34 * k, 770 - 5 * k, 215 * m)
            d = W.unit(at(-1, 0.10 - 0.09 * k, 0.28 * m))
            for j in range(4):
                w.part = "wing"
                w.plate(hold(r + d * (40 + 66 * j) + Z * m * (k % 2) * 30, 500, 1134), W.unit(Z * m + Y * 0.3), d, (40, 16, 54), W.BLUE if j == 3 else BIRD)
    for k in range(7):                                                     # and a tail, for stopping
        f = (k - 3) / 3
        P = [at(-420, 630, 0), at(-640, 640, 110 * f), at(-850, 540 + 60 * abs(f), 260 * f), at(-980, 360 + 120 * abs(f), 380 * f)]
        w.part = "tail"
        w.rod(W.resample(np.array([hold(p, 520, 1132) for p in B.bezier(P, 40)]), 48), 58, 18, 46, lambda i, *_: W.BLUE if i > 14 else BIRD, normal=W.unit(Y + X * 0.4), taper=lambda t: 0.8 + 0.4 * t)
    h = at(600, 835, 40)
    F = W.unit(at(0.95, -0.10, 0.28)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (104, 98, 128), 90, (36, 22, 36), lambda q, d: W.BLUE if q % 9 == 0 else BIRD)
    for m in (-1, 1):
        w.part = "eye"
        for j in range(8):
            a = j / 8 * math.tau
            w.plate(hold(h + S_ * m * 108 + (V * math.sin(a) + F * math.cos(a)) * 30 + V * 20 + F * 34, 480, 1138), S_ * m, V * math.cos(a) - F * math.sin(a), (16, 20, 20), LEG)
    for k in range(7):                                                     # hair up, in the wind
        d = W.unit(V * (1.0 - 0.13 * k) - F * (0.25 + 0.2 * k))
        w.part = "crest"
        w.rod([hold(h + V * 90 + F * (50 - 24 * k) + d * s, 480, 1138) for s in (16, 50, 84, 114 + 6 * k)], 24, 18, 34, BIRD if k % 2 else W.BLUE, normal=S_, taper=lambda t: 1.3 - 0.8 * t)
    for dn in (24, -26):
        w.part = "bill"
        w.rod(W.resample(np.array([hold(h + F * (100 + s) + V * (dn * (1 - s / 400) - s * s / 900), 480, 1136) for s in np.linspace(0, 190, 12)]), 32), 46, 26, 31, LEG, normal=V, taper=lambda t: 1.2 - 0.6 * t)
    P = [h + F * 210 - V * 20 + S_ * 210 + Y * 40, h + F * 210 - V * 30 + S_ * 90, h + F * 205 - V * 40 - S_ * 60, h + F * 190 - V * 130 - S_ * 170, h + F * 120 - V * 260 - S_ * 200]
    R = W.resample(np.array([hold(p, 520, 1120) for p in B.bezier(P, 50)]), 30)
    w.part = "lizard"
    w.rod(R, 62, 34, 29, lambda i, *_: W.BLUE if i % 4 == 3 else ROAD, normal=V, taper=lambda t: 1.1 - 0.8 * max(0.0, t - 0.35) / 0.65 if t > 0.1 else 1.0)
    for i in (3, 7):
        for m in (-1, 1):
            w.part = "lizard"
            w.rod([hold(R[i] + F * m * (30 + 22 * s) - V * 14 * s, 500, 1136) for s in range(3)], 15, 13, 24, ROAD, normal=V)


def road(w):
    for i in range(44):
        a = -172 + 164 * (i + 0.5) / 44
        for q in range(5):
            z = (q - 2) * 78
            r = math.sqrt(max(1.0, 1122 ** 2 - z * z))
            line = q == 2 and i % 4 < 2
            edge = q in (0, 4)
            if q == 2 and not line:
                continue
            w.part = "line" if line else "road"
            g = ring(a + 90, 1)
            w.plate(ring(a, r, z), W.unit(ring(a, r, z)), g, (70 if not line else 34, 34, 62), W.BLUE if line or edge else ROAD)
    for k, (a, r) in enumerate(((-1, 990), (6, 890), (13, 980))):   # where it was a moment ago
        w.part = "dust"
        ball(w, ring(a, r, 60 * (-1) ** k), (X, Y, Z), (44 + 8 * k,) * 3, 16, (34, 20, 34), W.BLUE)


def build(w):
    bird(w)
    legs(w)
    road(w)
    B.first(w, "eye", "bill", "head", "lizard", "crest", "body", "wing", "tail", "leg", "toe", "blur", "blur toe", "line", "road", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(900, 760, 740).tolist(), "target": at(640, 840, 20).tolist(), "fov": 98},
    "feet": {"pos": at(420, -560, 940).tolist(), "target": at(0, -640, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-900, 420, -640).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ocotillo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Monitor", "Mass"), ("Sidewinder", "Charge"), ("Jerboa", "Time"), ("DesertLocust", "Space"))]
HIVES = []
