"""Two waxwings with the core between their bills, each trying to give it to the other.

There is a row of them, and it has already been to the end and back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "waxwings"
SEED = 1133
NAME = "It Has Been Up and Down the Row Twice"
DESCRIPTION = "They sit on a branch in a line, very well turned out, and the one at the end picks a berry. It gives it to the next one, who gives it to the next one, and when it gets to the last one that one gives it back. In the end somebody eats it, usually by mistake. The core is the berry. Get in the line on the branch, go up one bird and down the other, and do not eat it."
PARTS = {"nucleus": "Pegasus", "membrane": "Blossom", "cytoplasm": ("Snowflake", "even"), "sky": "Rime"}
ORIGIN = {
    "maker": "living waxwings in a rowan tree in the snow",
    "today": "a creature that finds something eats it",
    "needs": "a creature that hands its dinner along until somebody will take it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, BOUGH, BERRY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


from birds import Bird


def smart(w, o, z, k, look, seed, side):
    """A waxwing: a crest, a mask, and red wax on the ends of its wings."""
    b = Bird(w, o, Y, z, k, BIRD, BERRY, seed)
    b.draw(look, False, tail=False)
    p = b.p
    c = p(0, 690, 225)
    L = W.unit(look); up = W.unit(Y - L * (Y @ L)); s_ = np.cross(up, L)
    for q in range(5):                                                     # swept back
        f = (q - 2) / 2
        P = [c + up * 74 * k + L * 40 * k + s_ * f * 34 * k, c + up * 190 * k - L * 60 * k + s_ * f * 40 * k, c + up * 200 * k - L * (230 - 30 * abs(f)) * k + s_ * f * 24 * k]
        w.part = "crest"
        w.rod(W.resample(np.array([hold(x, 480, 1136) for x in B.bezier(P, 30)]), 36 * k + 6), 56 * k, 38 * k, 34 * k + 5, W.BLUE if q % 2 else BIRD, normal=s_, taper=lambda t: 1.3 - 0.9 * t)
    for m in (-1, 1):
        for j in range(4):
            w.part = "mask"
            w.plate(hold(c + s_ * m * (100 - 8 * j) * k + L * (30 - 38 * j) * k + up * 26 * k, 480, 1136), s_ * m, L, (30 * k, 18, 34 * k), BOUGH)
        for j in range(6):                                                 # wax
            w.part = "wax"
            w.plate(hold(p(m * (128 - 6 * j), 300 - 20 * j, -130 - 28 * j), 480, 1136), b.x * m, W.unit(-b.z - Y * 0.3), (26 * k + 5, 26, 44 * k + 4), BERRY)
    for q in range(5):                                                     # the tail, dipped in something
        f = (q - 2) / 2
        d = W.unit(-b.z * 0.62 - Y * 0.85 + b.x * f * 0.2)
        for j in range(6):
            w.part = "tail"
            w.plate(hold(p(f * 34, 210, -250) + d * (20 + 46 * j) * k, 480, 1134), W.unit(-b.z + Y * 0.6), d, (44 * k, 18, 42 * k), BERRY if j == 5 else W.BLUE if j == 4 else BIRD)


def pair(w):
    smart(w, at(845, -590, 60), at(-1, 0, 0.10), 1.0, at(-1, -0.10, 0.02), 5, 1)
    smart(w, at(-845, -590, 60), at(1, 0, 0.10), 1.0, at(1, -0.10, 0.02), 21, -1)
    smart(w, at(330, 640, -300), at(-0.7, 0, 0.7), 0.52, at(-0.6, -0.5, 0.5), 33, 1)
    smart(w, at(-300, 655, -330), at(0.6, 0, 0.8), 0.52, at(0.75, 0.05, 0.6), 47, -1)


def branch(w, P, size, seed, lo=560.0):
    R = W.resample(np.array([hold(p, lo, 1105) for p in B.bezier(P, 70)]), 44)
    w.part = "bough"
    w.rod(R, size * 1.2, size * 1.2, 43, lambda i, *_: W.BLUE if i % 7 == 6 else BOUGH, normal=Z, taper=lambda t: 1.0 + 0.35 * math.cos(t * 5 + seed))
    return R


def cluster(w, c, n, k):
    """Rowan berries, in a bunch, with snow on."""
    for i in range(n):
        d = at(math.sin(i * 2.4) * (i / n) ** 0.5, -0.25 * (i % 3), math.cos(i * 2.4) * (i / n) ** 0.5)
        p = hold(c + d * 150 * k, 520, 1090)
        w.part = "berry"
        ball(w, p, (X, Y, Z), (38 * k, 38 * k, 38 * k), 14, (25 * k, 20, 25 * k), lambda q, e: W.BLUE if e[1] > 0.8 else BERRY)
        w.part = "stalk"
        w.rod([p + (c + Y * 130 * k - p) * t for t in (0.45, 0.8)], 12, 12, 46, BOUGH, normal=Z)


def tree(w):
    A = branch(w, [at(900, -545, -60), at(700, -760, 80), at(0, -940, 120), at(-700, -760, 80), at(-900, -545, -60)], 64, 1)
    T = branch(w, [at(900, 420, -420), at(420, 640, -360), at(0, 660, -360), at(-420, 660, -350), at(-900, 380, -420)], 46, 3)
    branch(w, [at(-900, 380, -420), at(-1040, 0, -360), at(-1060, -300, -260), at(-900, -545, -60)], 60, 2)
    for R, idx, k in ((A, (9, 14, 19, 24, 29, 34), 1.0), (T, (3, 9, 20, 31, 36), 0.85)):
        for j, i in enumerate(idx):
            i = min(i, len(R) - 2)
            c = R[i] - Y * (190 if R is A else 170) * k + Z * 60 * (-1) ** j
            if np.linalg.norm(c) < 560:
                c = R[i] + Y * 150 * k - Z * 80
            cluster(w, hold(c, 560, 1030), 9, k)
            g = W.unit(R[i + 1] - R[i - 1])                                # and a leaf, like a ladder
            d = W.unit(g * (-1) ** j * 0.8 + Z * 0.5 + W.unit(R[i]) * 0.4)
            s = W.unit(np.cross(d, W.unit(R[i])))
            for q in range(6):
                for m in (-1, 1):
                    w.part = "leaf"
                    w.plate(hold(R[i] + d * (60 + 42 * q) + s * m * 52, 500, 1134), W.unit(R[i]), W.unit(s * m + d * 0.5), (32, 14, 84 - 6 * q), W.BLUE if q % 3 == 2 else BOUGH)


def build(w):
    pair(w)
    tree(w)
    B.first(w, "bird eye", "bill", "mask", "wax", "crest", "bird head", "bird neck", "bird body", "tail", "wing", "bird leg", "berry", "bough", "stalk", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(640, 420, 1000).tolist(), "target": at(620, 60, 60).tolist(), "fov": 96},
    "row": {"pos": at(-960, -60, 620).tolist(), "target": at(-100, 0, 0).tolist(), "fov": 112},
    "above": {"pos": at(200, 1040, 420).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Mistletoe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BeardLichen", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "MossBeard", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Waxwing", "Mass"), ("Siskin", "Charge"), ("Squirrel", "Time"), ("Starling", "Space"))]
HIVES = []
