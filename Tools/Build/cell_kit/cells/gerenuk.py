"""A gerenuk on its hind legs with its neck over the core, eating the top of a thorn tree.

Other antelopes eat what they can reach. It has decided that it can reach this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gerenuk"
SEED = 1197
NAME = "It Has Never Once Had a Drink"
DESCRIPTION = "It is an antelope that wanted to be a giraffe and went about it by standing up. It has its back feet on the ground and its front feet on a bough, and its neck goes on for some time after you expect it to stop. It has little lips, for picking between thorns. It gets what water there is out of the leaves, and that has always been enough. Come up its back, along the neck over the core, off the end of its nose, and down through the thorns."
PARTS = {"nucleus": "Afteryou", "membrane": "Viewfromuphere", "cytoplasm": ("Tracks", "layers"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living gerenuk at a thorn tree",
    "today": "four legs go on the ground",
    "needs": "a creature that gets to the top of things by standing up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, GROUND, ANIMAL = W.TEAMS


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


def limb(w, part, T, k, plate=42, dom=None, each=5):
    P = curve(T, 482, 1110, 33)
    skin(w, B.Body(B.path(P), k, k, back=Z), len(P), plate, 22, lambda s, f, i, q: (part, W.BLUE if i % each == each - 1 else ANIMAL))
    return P


def animal(w):
    limb(w, "body", [at(-520, -470, 60), at(-640, -330, 60), at(-690, -80, 60), at(-680, 160, 60), at(-620, 330, 70)], [(0, 120), (0.25, 172), (0.6, 168), (0.85, 150), (1, 104)], 48)
    N = limb(w, "neck", [at(-620, 330, 70), at(-560, 520, 80), at(-400, 700, 90), at(-160, 790, 100), at(60, 790, 110)], [(0, 96), (0.3, 62), (1, 50)], 40)
    limb(w, "head", [N[-1], at(150, 775, 120), at(260, 715, 130), at(380, 640, 140), at(450, 590, 145)], [(0, 76), (0.35, 84), (0.7, 48), (1, 34)], 36)
    c = at(190, 760, 125)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(at(0.15, 0.28, m * 0.95)); p = c + n_ * 104
        for q in range(8):
            a = q / 8 * math.tau; o = X * math.cos(a) + W.unit(np.cross(n_, X)) * math.sin(a)
            w.plate(hold(p + o * 42, 480, 1134), n_, o, (28, 26, 22), TREE)
        w.plate(hold(p + n_ * 6, 480, 1134), n_, X, (42, 26, 42), W.BLUE)
        e = W.unit(at(-0.35, 0.42, m * 0.80))                              # ears like open fans
        s_ = W.unit(np.cross(e, X)); n2 = W.unit(np.cross(e, s_))
        for r in range(6):
            wd = (40, 84, 108, 96, 62, 28)[r]
            for q in (-1, 1):
                w.part = "ear"
                w.plate(hold(at(80, 850, 110 + m * 58) + e * (24 + 36 * r) + X * q * wd / 4, 480, 1130), W.unit(np.cross(e, X)), e, (wd / 2 * 0.92, 21, 33), W.BLUE if r in (2, 5) else ANIMAL)
        w.part = "horn"
        H_ = curve([at(100, 850, 110 + m * 30), at(60, 960, 110 + m * 60), at(-40, 1030, 110 + m * 96), at(-150, 1050, 110 + m * 96), at(-215, 1075, 110 + m * 60)], 480, 1112, 27)
        w.rod(list(H_), 46, 44, 25, lambda j, *_: W.BLUE if j % 3 == 2 else GROUND, taper=lambda t: 1.15 - 0.7 * t)
    for m in (-1, 1):
        limb(w, "hind leg", [at(-560 + 30 * m, -480, 60 + m * 110), at(-470 + 40 * m, -640, 70 + m * 130), at(-620 + 40 * m, -760, 70 + m * 130), at(-570 + 50 * m, -905, 90 + m * 130)], [(0, 104), (0.35, 62), (0.6, 36), (1, 30)], 36)
        limb(w, "fore leg", [at(-590, 220, 110 + m * 90), at(-500, 60, 260 + m * 90), at(-520, -110, 330 + m * 90), at(-440, -250, 380 + m * 90)], [(0, 74), (0.4, 42), (1, 28)], 34)
    w.part = "tail"
    w.rod([hold(at(-650 - 20 * j, -470 - 30 * j, 20)) for j in range(8)], 26, 24, 30, lambda j, *_: W.BLUE if j > 5 else ANIMAL)


def tree(w):
    def bough(T, r0, r1):
        P = curve(T, 482, 1100, 36)
        r = [(0, r0), (1, r1)]
        skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 40, 24, lambda s, f, i, q: ("trunk", W.BLUE if i % 6 == 5 else TREE))
        return P
    A_ = [bough([at(520, -930, 60), at(620, -640, 40), at(610, -300, 20), at(690, 20, 0), at(730, 330, 10), at(640, 600, 40)], 92, 40),
          bough([at(610, -330, 60), at(400, -430, 330), at(60, -420, 480), at(-300, -330, 470), at(-560, -300, 430)], 52, 30),
          bough([at(690, 20, 0), at(860, 240, -120), at(960, 420, -180)], 44, 24),
          bough([at(720, 320, 0), at(620, 520, -260), at(420, 700, -420), at(160, 800, -470)], 42, 22),
          bough([at(700, 200, 30), at(800, 330, 330), at(720, 520, 480), at(560, 640, 520)], 40, 20)]
    k = 0
    for a, P in enumerate(A_):
        for i in range(3 if a else 9, len(P), 2):
            if a == 1 and P[i] @ X < 200:
                continue
            for q in range(2):
                k += 1
                d = W.unit(at(math.cos(k * 2.4), 0.35 + 0.5 * math.sin(k * 1.7), math.sin(k * 2.4)))
                w.part = "thorn" if k % 3 == 0 else "leaf"
                if k % 3 == 0:
                    w.rod([hold(P[i] + d * (52 + 27 * j), 480, 1125) for j in range(4)], 21, 20, 28, GROUND, taper=lambda t: 1.2 - 0.6 * t)
                    continue
                s_ = W.unit(np.cross(d, Y)); n_ = np.cross(s_, d)
                for j in range(4):                                         # pairs of small round leaflets
                    for m in (-1, 1):
                        w.plate(hold(P[i] + d * (56 + 38 * j) + s_ * m * 27, 480, 1125), W.unit(n_ + s_ * m * 0.3), s_, (32, 21, 40), W.BLUE if j == 3 else TREE)


def ground(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.74 + 0.04 * math.sin(3 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * (1098 + 16 * math.sin(8 * (d @ X) + 5 * (d @ Z))), W.unit(-d + Y * 0.6), W.unit(np.cross(Y, d)), (60, 40, 60), W.BLUE if q % 7 == 0 else GROUND)
    for q in range(26):                                                    # dry grass
        a = q * W.GOLDEN; r = 0.62 * math.sqrt((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        for k in range(4):
            o = W.unit(-d + at(math.cos(k * 1.57 + q), 0, math.sin(k * 1.57 + q)) * 0.35)
            w.part = "grass"
            w.rod([hold(d * 1070 + o * 32 * (j + 0.6), 600, 1130) for j in range(4)], 24, 24, 30, GROUND, taper=lambda t: 1.1 - 0.5 * t)


def build(w):
    animal(w)
    tree(w)
    ground(w)
    B.first(w, "eye", "horn", "ear", "head", "neck", "body", "fore leg", "hind leg", "tail", "trunk", "leaf", "thorn", "ground", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 700, 820).tolist(), "target": at(60, 760, 110).tolist(), "fov": 104},
    "up": {"pos": at(-300, -700, 860).tolist(), "target": at(-300, 200, 60).tolist(), "fov": 112},
    "side": {"pos": at(1100, 160, -200).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Giraffe", "Mass"), ("WeaverBird", "Charge"), ("Gazelle", "Time"), ("Ostrich", "Space"))]
HIVES = []
