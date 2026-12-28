"""A face with a beard made of bees, and the core for its nose.

It is important not to sneeze.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beebeard"
SEED = 1373
NAME = "He Is Trying Not to Laugh"
DESCRIPTION = "You put the queen in a little cage and hang it under your chin on a string. Then you stand very still. They come one at a time, and then a few, and then it goes dark on that side, and it's warm, he said, like somebody breathing on you, and heavy. There's about a stone of them. There are sixty thousand feet. They don't mean anything by it, they only want to be where she is. He's got cotton wool up his nose. His wife's standing over there with a camera and she's told him that he looks like his grandfather. He mustn't laugh. He's got something very small walking along his top lip, with its hands out, feeling for the edge."
SUBJECT = "Bee bearding, a beekeeper wearing a beard of honeybees on his face with the queen caged under his chin."
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Beehivecut", "cytoplasm": ("Orchard", "even"), "sky": "Atouchoffthetop"}
ORIGIN = {
    "maker": "living bees, following their queen",
    "today": "a crowd that hangs on to itself",
    "needs": "somebody who can keep still for as long as it takes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYE, SKIN, BEE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def face(w):
    """A bowl round the core, with the core sticking out where a nose would."""
    for ring_ in range(11):
        r = 500 + 47 * ring_; k = int(math.tau * r / 58)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; x, y = r * math.cos(t) * 0.86, r * math.sin(t); z = 190 - 0.00062 * (r - 440) ** 2 - 0.10 * (r - 500); p = at(x, y, z); w.part = "skin"
            if y > -150 - 0.0006 * x * x and 486 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(Z + at(x, y, 0) / 1300), at(-math.sin(t), math.cos(t), 0), (44, 15, math.tau * r / k * 0.80), W.BLUE if (q * 3 + ring_ * 5) % 17 == 0 or (y > 720 and ring_ % 3 == 0) else SKIN)
    for m in (-1, 1):
        c = at(m * 330, 470, 260); w.part = "eye"                          # two eyes, watering a bit
        for r, z, C in ((0, 74, W.BLUE), (30, 70, W.BLUE), (60, 58, EYE), (90, 42, EYE), (120, 22, EYE)):
            k = max(1, int(math.tau * r / 31))
            for q in range(k):
                t = q / k * math.tau; o = at(math.cos(t), math.sin(t) * 0.82, 0); w.plate(hold(c + o * r + Z * z + at(-m * 20, -14, 0) * (r < 50), 474, 1140), W.unit(Z + o * r / 190), at(-math.sin(t), math.cos(t), 0), (28, 24, 28), C)
        for i in range(13):                                                # eyebrows, right up
            t = (i - 6) / 6; w.part = "brow"; w.plate(hold(at(m * 330 + 26 * i - 156, 720 - 62 * t * t + 14 * m * t, 210), 474, 1130), W.unit(at(0, 0.4, 1)), X, (24, 34, 44), W.BLUE if i % 5 == 2 else EYE)
        for r in (0, 36, 72, 104):                                          # and ears
            k = max(1, int(math.tau * r / 36))
            for q in range(k):
                t = q / k * math.tau; w.part = "ear"; w.plate(hold(at(m * (905 + 0.7 * r * math.cos(t)), 210 + 1.25 * r * math.sin(t), -40), 474, 1125), W.unit(at(-m * 0.3, 0, 1)), at(-math.sin(t), math.cos(t), 0), (32, 20, 32), W.BLUE if r == 72 else SKIN)
    for i in range(17):                                                    # the mouth, which is having trouble
        t = (i - 8) / 8; w.part = "mouth"; w.plate(hold(at(300 * t, -505 + 120 * t * t + 16 * math.sin(6 * t), 330 - 60 * t * t), 480, 1130), Z, W.unit(at(300, 240 * t, 0)), (30, 34, 36), W.BLUE if i % 8 == 0 else EYE)


def bee(w, c, f, u, k, wings):
    s = np.cross(u, f)
    for i, (x, r) in enumerate(((26, 15), (3, 19), (-20, 20), (-43, 14))):
        for o in (u, s, -s):
            w.part = "bee"; w.plate(hold(c + (f * x + o * r * 0.8) * k, 472, 1130), o, f, (r * 1.5 * k, 13, 20 * k), W.BLUE if i == 2 else BEE)
    if wings:
        for m in (-1, 1):
            w.part = "wing"; w.plate(hold(c + (f * -14 + s * 31 * m + u * 24) * k, 472, 1135), W.unit(u + s * 0.3 * m), W.unit(f - s * 0.5 * m), (20 * k, 12, 44 * k), EYE)


def beard(w):
    n = 0
    for row in range(13):                                                  # they hang on to each other, all pointing up
        y = -190 - 60 * row; half = 760 * math.sqrt(max(0, 1 - ((row + 0.5) / 15) ** 2.2)); k = int(2 * half / 74)
        for q in range(k + 1):
            x = -half + 2 * half * q / max(1, k) + 14 * math.sin(3.1 * q + row); lip = math.hypot(x / 380, (y + 470) / 130)
            if math.hypot(x, y) < 500 or lip < 1:
                continue
            z = 300 - 0.00042 * x * x - 0.00020 * (y + 300) ** 2 + 34 * math.sin(1.7 * q + 2.3 * row); f = W.unit(at(0.55 * math.sin(2.3 * q + 1.1 * row), 1, 0.15)); u = W.unit(at(x / 1500, -0.10, 1)); u = W.unit(u - f * (u @ f)); p = at(x, y, z)
            if np.linalg.norm(p) < 1070:
                bee(w, p, f, u, 1.05, n % 3 == 0); n += 1
    for q in range(38):                                                    # and the ones that haven't landed
        a = q * W.GOLDEN; r = 700 + 330 * ((q * 0.7549) % 1); c = at(r * math.cos(a), r * math.sin(a) * 0.9, 420 - 700 * ((q * 0.5698) % 1)); o = W.unit(c)
        if np.linalg.norm(c) < 1050 and (c[2] > 330 or c[2] < -120):
            f = W.unit(np.cross(o, at(math.sin(q), math.cos(q), 0.4))); bee(w, c, f, o, 1.25, True)
    bee(w, at(120, -420, 385), W.unit(at(-1, 0.1, 0)), Z, 1.2, True)
    for i in range(24):                                                    # a collar and tie, he made an effort
        for m in (-1, 1):
            p = at(m * (90 + 26 * i), -1000 + 13 * i, 60 - 12 * i); w.part = "collar"
            if 500 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(m * 0.2, -0.5, 1)), W.unit(at(m * 26, 13, 0)), (62, 24, 27), W.BLUE if i % 6 == 5 else EYE)


def build(w):
    face(w)
    beard(w)
    B.first(w, "eye", "brow", "mouth", "ear", "bee", "wing", "skin", "collar")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(-200, 640, 1110).tolist(), "target": at(0, 480, 250).tolist(), "fov": 84},
    "beard": {"pos": at(220, -560, 1110).tolist(), "target": at(100, -520, 260).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
