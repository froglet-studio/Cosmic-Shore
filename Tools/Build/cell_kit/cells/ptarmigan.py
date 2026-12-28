"""A ptarmigan as round as it goes, half in its summer coat and half in its winter one, with the core for its middle.

The snow has come on one side only.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ptarmigan"
SEED = 1326
NAME = "It Is Half Way Through Getting Changed"
DESCRIPTION = "In the summer it is the colour of a rock, and in the winter it is the colour of snow, and you can walk right past it either way. The difficult part is October. It takes about five weeks to change, a bit at a time, and it does it by how long the days are, because that has always worked. So it's exactly half white now, and the snow hasn't come. It is sitting very still. It has feathers on its feet, underneath as well, like slippers. It can't see what is wrong. It's doing everything right."
SUBJECT = "A rock ptarmigan in October, half moulted from brown summer plumage to white winter plumage."
PARTS = {"nucleus": "Snowglobe", "membrane": "Fourseasons", "cytoplasm": ("Advent", "even"), "sky": "Didntfeelathing"}
ORIGIN = {
    "maker": "living ptarmigans on a hill where it snows",
    "today": "a creature whose coat goes by the calendar",
    "needs": "a round where the snow comes late",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, ROCK, COAT = W.TEAMS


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


def turn(x, y):
    """How far on the change has got, here. It goes from one side to the other in patches."""
    return x / 420 + 0.9 * math.sin(0.011 * x + 0.7) * math.cos(0.013 * y) + 0.35 * math.sin(0.02 * y)


def feather(w, p, o, g, k, C, part):
    w.part = part
    w.plate(hold(p, 446, 1130), o, g, (45 * k, 20, 37 * k), C)


def bird(w):
    for ring_ in range(11):                                                 # all of it fluffed up, from the outside in
        r = 448 + 37 * ring_ if ring_ < 9 else 744 - 60 * (ring_ - 8); z = 210 - 5.2 * ring_ * ring_ if ring_ < 9 else -120 - 130 * (ring_ - 8); k = int(math.tau * r / 50)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; x, y = r * math.cos(t), r * math.sin(t) * 0.96 - 20; o = W.unit(at(math.cos(t) * (0.10 + 0.10 * ring_), math.sin(t) * (0.10 + 0.10 * ring_), 1 - 0.12 * ring_)); g = W.unit(at(math.cos(t) * 0.5, math.sin(t) * 0.5 - 0.75, -0.1)); g = W.unit(g - o * (g @ o))
            v = turn(x, y); C = SNOW if v > 0.25 else COAT if (q * 3 + ring_) % 4 else ROCK
            feather(w, at(x, y, z), o, g, 1.0, W.BLUE if (q * 5 + ring_ * 2) % 11 == 0 else C, "fluff")
    c = at(-30, 655, 350); f = W.unit(at(-0.35, -0.05, 0.94)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for i, d in enumerate(W.fibonacci(390)):
        p = c + s * d[0] * 212 + u * d[1] * 178 + f * d[2] * 190; n = W.unit(s * d[0] + u * d[1] + f * d[2]); w.part = "head"
        w.plate(hold(p, 474, 1130), n, W.unit(np.cross(n, u)), (34, 21, 34), SNOW if (p @ X) > 30 else COAT if i % 4 else ROCK)
    for i in range(4):
        w.part = "bill"
        for j in (-1, 1):
            w.plate(hold(c + f * (200 + 22 * i) - u * (30 + 10 * i) + s * 20 * j * (1 - i / 4), 474, 1140), W.unit(f + u * 0.7 + s * 0.6 * j), f, (40 - 7 * i, 34, 28), W.BLUE if i == 3 else ROCK)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.72 + f * 0.66 + u * 0.18); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        w.plate(hold(c + n_ * 226, 474, 1145), n_, b_, (50, 24, 50), W.BLUE)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "eye"
            w.plate(hold(c + n_ * 218 + (a_ * math.cos(t) + b_ * math.sin(t)) * 50, 474, 1145), n_, -a_ * math.sin(t) + b_ * math.cos(t), (22, 24, 26), ROCK)
        for q in range(6):                                                 # a red eyebrow, whatever the time of year
            t = 0.45 + q * 0.42; w.part = "brow"
            w.plate(hold(c + n_ * 218 + (a_ * math.cos(t) + b_ * math.sin(t)) * 84, 474, 1145), n_, -a_ * math.sin(t) + b_ * math.cos(t), (30, 28, 34), COAT)
        o = at(m * 220, -790, 330)                                         # slippers
        for i in range(6):
            r = 66 + 6 * i
            for q in range(13):
                t = q / 13 * math.tau; e = at(math.cos(t), 0, math.sin(t)); w.part = "slipper"
                w.plate(hold(o + e * r + Y * (105 - 27 * i), 474, 1130), W.unit(e + Y * 0.3), Y, (35, 21, 29), W.BLUE if (i + q) % 4 == 0 else SNOW)
        for d in (-0.5, 0, 0.5):
            for i in range(4):
                w.part = "slipper"
                w.plate(hold(o + at(math.sin(d) * (90 + 30 * i), -52, math.cos(d) * (90 + 30 * i)), 474, 1130), Y, at(math.sin(d), 0, math.cos(d)), (46 - 5 * i, 34, 29), W.BLUE if i == 3 else SNOW)
        for j in range(7):                                                 # wings, tucked in, one of each
            q0 = at(m * (815 + 10 * math.sin(j)), 170 - 62 * j, 40); g = W.unit(at(m * 0.12, -1, -0.25)); w.part = "wing"
            w.rod([hold(q0 + g * 31 * i, 474, 1130) for i in range(8 - abs(j - 3))], 50, 18, 31, lambda i, *_, j=j, m=m: W.BLUE if i % 4 == 3 else SNOW if m > 0 else COAT if j % 3 else ROCK, normal=W.unit(at(m, 0.1, 0.5)))


def hill(w):
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 64 * i, 64 * j; p = at(x, -930 + 30 * math.sin(i * 0.5) * math.cos(j * 0.6), z)
            if np.linalg.norm(p) < 1115:
                w.part = "ground"
                w.plate(p, W.unit(at(0.12 * math.sin(i * 1.1), 1, 0.12 * math.cos(j * 0.9))), X, (57, 24, 57), W.BLUE if (i * 3 + j * 5) % 9 == 0 else SNOW if x > 330 + 90 * math.sin(j) else ROCK)
    for q in range(30):
        a = q * W.GOLDEN; r = 480 + 430 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -860, r * math.sin(a)); k = 0.6 + 0.8 * ((q * 0.5698) % 1); w.part = "rock"
        if 760 < np.linalg.norm(c) < 1060 and not (abs(c @ X) < 330 and c @ Z > 0):
            ball(w, c, (X, Y, Z), (96 * k, 66 * k, 84 * k), int(44 * k), (42, 26, 42), lambda i, d: (SNOW if d[1] > 0.3 and c @ X > 0 else W.BLUE if i % 6 == 0 else ROCK))


def build(w):
    bird(w)
    hill(w)
    B.first(w, "eye", "brow", "bill", "head", "slipper", "wing", "fluff", "rock", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 820, 980).tolist(), "target": at(-60, 700, 200).tolist(), "fov": 84},
    "feet": {"pos": at(330, -420, 1040).tolist(), "target": at(120, -680, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Kestrel", "Time"), ("Beetle", "Charge"), ("Fox", "Space"))]
HIVES = []
