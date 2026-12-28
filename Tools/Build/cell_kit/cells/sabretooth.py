"""The face of a sabre-toothed cat with its mouth open, and the core between the two teeth.

It had to be very careful with them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sabretooth"
SEED = 1339
NAME = "It Had to Be Very Careful With Them"
DESCRIPTION = "You'd think that with teeth like that it would just bite things. It couldn't. They're as thin as a bread knife and nearly as long, and if it hit a bone, or if somebody wriggled, they snapped, and it only ever got the one pair. So it had to be done properly. It got hold of its dinner with its arms, which were like a bear's, and sat on it till it had quite finished moving, and then it opened its mouth nearly twice as wide as a lion can, and thought. It couldn't manage anything small. It couldn't pick anything up off a plate. It must have dribbled a good deal."
SUBJECT = "The open jaws of a sabre-toothed cat, Smilodon, with long fragile canine teeth."
PARTS = {"nucleus": "Cannotreach", "membrane": "Ithasbeenfed", "cytoplasm": ("Dig", "even"), "sky": "Wideopen"}
ORIGIN = {
    "maker": "living sabre-toothed cats, which there are not any of",
    "today": "a creature whose best thing is also its most breakable",
    "needs": "a mouth that you can fly through, between two teeth",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOOTH, GUM, FUR = W.TEAMS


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


def fang(w, m):
    P = curve([at(m * 380, 560, 250), at(m * 455, 330, 330), at(m * 495, 60, 370), at(m * 490, -220, 370), at(m * 440, -480, 330), at(m * 380, -640, 270)], 500, 1090, 27); n = len(P)
    for i in range(n - 1):
        t = i / (n - 1); g = W.unit(P[i + 1] - P[i]); f = W.unit(Z - g * (Z @ g)); s = np.cross(g, f); a, b = 74 * (1 - t) ** 0.62 + 9, 48 * (1 - t) ** 0.62 + 8; k = max(4, int(math.tau * (a + b) / 2 / 27))
        for q in range(k):
            th = q / k * math.tau; w.part = "fang"
            w.plate(hold(P[i] + f * math.cos(th) * a + s * math.sin(th) * b, 446, 1130), W.unit(f * math.cos(th) / a + s * math.sin(th) / b), g, (math.tau * math.hypot(a * math.sin(th), b * math.cos(th)) / k * 0.9, 19, 24), W.BLUE if i % 6 == 5 or q == 0 and i % 2 else TOOTH)
    for r in (92, 112):                                                    # the gum round the top of it
        for q in range(16):
            th = q / 16 * math.tau; w.part = "gum"
            w.plate(hold(at(m * 385, 545 + 20 * (r > 100), 255) + at(math.cos(th), 0.15 * math.cos(th), math.sin(th)) * r, 474, 1130), at(math.cos(th), 0.3, math.sin(th)), Y, (math.tau * r / 16 * 0.86, 24, 30), GUM)


def face(w):
    for ring_ in range(12):                                                # the top half: a wide cat's face, tipped back
        for q in range(46):
            t = (q + 0.5 * (ring_ % 2)) / 46 * math.pi; r = 468 + 48 * ring_; x, y = r * 1.02 * math.cos(t), 60 + r * 0.95 * math.sin(t); z = 330 - 0.00034 * x * x - 0.00042 * max(0, y - 520) ** 2 + 90 * math.exp(-(x / 210) ** 2) * (1 if y < 830 else 0.4); p = at(x, y, z)
            if y < 150 or np.linalg.norm(p) > 1125 or np.linalg.norm(p) < 480 or min(np.linalg.norm(p - at(m * 300, 800, z)) for m in (-1, 1)) < 84 or (abs(x) < 120 and 560 < y < 690):
                continue
            n = W.unit(at(0.0011 * x, 0.0008 * (y - 420), 1)); g = W.unit(at(x * 0.6, y - 300, 0)); g = W.unit(g - n * (g @ n)); stripe = abs(math.sin(0.011 * x + 0.006 * y * (1 if x > 0 else -1))) < 0.22 and y > 640; w.part = "fur"
            w.plate(p, n, g, (34, 9, 43), W.BLUE if stripe or (q * 3 + ring_ * 5) % 17 == 0 else FUR)
    for i in range(6):                                                     # nose
        hw = [3, 4, 4, 3, 2, 1][i]
        for j in range(-hw, hw + 1):
            w.part = "nose"
            w.plate(hold(at(27 * j, 684 - 25 * i, 452 - 3 * j * j), 474, 1130), W.unit(at(0.10 * j, -0.2, 1)), X, (22, 40, 24), W.BLUE if abs(j) == 2 and i in (2, 3) else GUM)
    for m in (-1, 1):
        fang(w, m)
        c = at(m * 300, 800, 268); n = W.unit(at(m * 0.25, 0.1, 1)); a = W.unit(np.cross(Y, n)); b = np.cross(n, a)
        for r, C in ((0, W.BLUE), (28, W.BLUE), (54, TOOTH), (78, GUM)):
            k = max(1, int(math.tau * r / 28))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"
                w.plate(hold(c + n * (46 - 0.004 * r * r) + (a * math.cos(t) + b * math.sin(t) * 0.8) * r, 474, 1140), n, a, (26, 24, 26), C)
        for i in range(8):                                                 # ears
            hw = [3, 3, 3, 2, 2, 1, 1, 0][i]
            for j in range(-hw, hw + 1):
                p = at(m * (470 + 17 * i), 860 + 27 * i, 130 - 4 * i) + at(m * 0.8, -0.6, 0) * 28 * j; w.part = "ear"
                if np.linalg.norm(p) < 1135:
                    w.plate(p, W.unit(at(-m * 0.1, 0, 1)), W.unit(at(m * 0.5, 0.86, 0)), (25, 21, 25), GUM if abs(j) < hw and i < 6 else FUR)
        for j in range(5):
            a0 = 0.34 - 0.20 * j; w.part = "whisker"
            w.rod([hold(at(m * (530 + 33 * i * math.cos(a0)), 470 - 26 * j + 33 * i * math.sin(a0) - 0.8 * i * i, 330), 474, 1130) for i in range(13)], 13, 13, 33, W.BLUE)
    for i in range(6):                                                     # small ones in the middle
        for h in range(3):
            w.part = "small"
            w.plate(hold(at(-137 + 55 * i, 520 - 26 * h, 372 - 0.0016 * (-137 + 55 * i) ** 2), 474, 1130), Z, Y, (40 - 10 * h, 30, 24), W.BLUE if h == 0 else TOOTH)


def jaw(w):
    """And the rest of the mouth, a very long way down."""
    for ring_ in range(6):
        r = 540 + 45 * ring_
        for q in range(30):
            t = math.pi * (1.17 + 0.66 * (q + 0.5 * (ring_ % 2)) / 30); x, y = r * 0.92 * math.cos(t), -150 + r * math.sin(t); p = at(x, y, 330 - 26 * ring_ - 0.0002 * x * x); w.part = "jaw"
            if 480 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(0.0010 * x, -0.12 * ring_, 1)), at(-math.sin(t), math.cos(t), 0), (39, 20, r * 0.66 * math.pi / 30 * 0.88), GUM if ring_ == 0 else W.BLUE if (q + ring_) % 7 == 0 else FUR)
    for i in range(8):
        x = -196 + 56 * i
        for h in range(4 if i in (0, 7) else 2):
            w.part = "small"
            w.plate(hold(at(x, -640 + 25 * h - 0.0009 * (196 ** 2 - x * x), 350), 474, 1130), Z, Y, (42 - 9 * h, 30, 23), W.BLUE if h == 0 else TOOTH)
    for i in range(9):                                                     # a tongue, kept well down
        hw = [2, 3, 3, 3, 3, 3, 2, 2, 1][i]
        for j in range(-hw, hw + 1):
            p = at(31 * j, -575 + 9 * abs(j), -230 + 52 * i); w.part = "tongue"
            if np.linalg.norm(p) > 474:
                w.plate(p, W.unit(at(-0.06 * j, 1, 0)), Z, (27, 22, 46), W.BLUE if j == 0 else GUM)
    for ring_ in range(5):                                                 # the ruff, behind
        r = 1010 - 6 * ring_
        for q in range(64):
            t = q / 64 * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "ruff"; p = o * r + Z * (10 - 82 * ring_)
            if np.linalg.norm(p) < 1115 and (math.sin(t) < 0.45 or ring_ > 1):
                w.plate(p, W.unit(o + Z * 0.3), W.unit(Z * -1 + o * 0.3), (62, 8, 70), W.BLUE if (q + ring_) % 5 == 0 else FUR)


def build(w):
    face(w)
    jaw(w)
    B.first(w, "eye", "nose", "fang", "gum", "small", "ear", "whisker", "fur", "tongue", "jaw", "ruff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-260, 820, 1090).tolist(), "target": at(-300, 760, 260).tolist(), "fov": 80},
    "fang": {"pos": at(760, 60, 1000).tolist(), "target": at(480, -80, 350).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Hare", "Time"), ("Beetle", "Charge"), ("Skua", "Space"))]
HIVES = []
