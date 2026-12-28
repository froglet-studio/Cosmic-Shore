"""A tree kangaroo sitting on a branch with its tail hanging down, and its back bent round the core, and somebody looking out of its front.

Its great-grandmother came down out of the trees. It thought about that, and went back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "treekangaroo"
SEED = 1269
NAME = "It Did Not Care for the Ground"
DESCRIPTION = "Once everybody lived in the trees. Then some of them came down and learned to hop, and did very well, and were put on the coins. And after a few million years of that this one's family looked at the ground, and at each other, and went back up. It isn't very good at it. It climbs like somebody carrying a wardrobe, and when it wants to get down it lets go, sixty feet, and walks off."
PARTS = {"nucleus": "Tyreswing", "membrane": "Wrongwayround", "cytoplasm": ("Bounce", "even"), "sky": "Joeys"}
ORIGIN = {
    "maker": "a living tree kangaroo in a mountain forest",
    "today": "a creature that hops",
    "needs": "a creature whose family changed its mind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOREST, SKIN, COAT = W.TEAMS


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


def roo(w):
    P = curve([at(-330, -520, 60), at(-660, -260, 40), at(-720, 140, 20), at(-520, 520, 40), at(-180, 690, 190)], 620, 1030, 30); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 170), (0.3, 214), (0.65, 160), (1, 116)], [(0, 140), (0.3, 176), (0.65, 142), (1, 112)], back=Z), n, 42, 12, lambda s, f, i, q: ("coat", W.BLUE if i % 6 == 5 else COAT))
    c = at(50, 690, 330); f = W.unit(at(0.60, -0.40, 0.70)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    H = np.array([hold(c + f * (-130 + 29 * i), 520, 1100) for i in range(15)])
    skin(w, B.Body(B.path(H), [(0, 126), (0.35, 172), (0.62, 112), (1, 72)], [(0, 126), (0.35, 160), (0.62, 104), (1, 68)], back=u), 15, 34, 19, lambda s_, f_, i, q: ("head", SKIN if i > 9 else W.BLUE if i in (8, 9) else COAT))
    w.part = "nose"
    w.plate(hold(c + f * 306 + u * 14, 480, 1145), f, u, (62, 28, 40), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.86 + f * 0.42 + u * 0.25); w.part = "eye"
        ball(w, hold(c + f * 74 + s * m * 128 + u * 62, 480, 1140), (W.unit(np.cross(u, n_)), u, n_), (38, 38, 26), 20, (26, 20, 26), W.BLUE)
        o = c - f * 52 + s * m * 122 + u * 158; e = W.unit(f * 0.55 + s * m * 0.5 + u * 0.2); a_ = W.unit(np.cross(e, u)); b_ = np.cross(a_, e)
        for r in range(3):
            for q in range((1, 6, 12)[r]):
                t = q / (1, 6, 12)[r] * math.tau; w.part = "ear"
                w.plate(hold(o + (a_ * math.cos(t) + b_ * math.sin(t)) * 32 * r, 480, 1140), e, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (33, 18, 33), W.BLUE if r < 2 else COAT)
        # arms that were meant for a tree, holding on to a leaf
        A = curve([at(-300, 560, 90 + m * 150), at(60, 480, 330 + m * 130) if m > 0 else at(-40, 560, -230), at(430, 470, 250 if m > 0 else -110), at(640, 300, 150 if m > 0 else 20)], 520, 1060, 28); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 104), (0.4, 66), (1, 50)], [(0, 104), (0.4, 66), (1, 50)], back=Y), k, 30, 24, lambda s_, f_, i, q: ("arm", SKIN if i > k * 0.55 else W.BLUE if i % 6 == 5 else COAT))
        for d in range(4):
            g = W.unit(W.unit(A[-1] - A[-3]) + Z * (d - 1.5) * 0.35 - Y * 0.2); w.part = "claw"
            w.rod([hold(A[-1] + g * (20 + 25 * j) - Y * 4 * j * j, 480, 1140) for j in range(5)], 19, 20, 23, lambda j, *_: W.BLUE if j > 2 else SKIN)
        L = curve([at(-440, -430, 60 + m * 150), at(-120, -560, 150 + m * 220), at(240, -590, 100 + m * 200), at(520, -640, 60 + m * 150)], 590, 1040, 29); k = len(L)      # feet far too long for this
        skin(w, B.Body(B.path(L), [(0, 170), (0.35, 104), (0.6, 62), (1, 52)], [(0, 150), (0.35, 96), (0.6, 52), (1, 40)], back=Y), k, 34, 26, lambda s_, f_, i, q: ("foot", SKIN if i > k * 0.42 else W.BLUE if i % 6 == 5 else COAT))
        for d in (-1, 0, 1):
            w.part = "claw"
            w.rod([hold(L[-1] + W.unit(X + Z * 0.3 * d) * (14 + 26 * j) - Y * 5 * j * j, 480, 1140) for j in range(4)], 22, 22, 25, lambda j, *_: W.BLUE if j > 1 else SKIN)
    T = curve([at(-500, -500, 0), at(-760, -520, 120), at(-850, -330, 380), at(-800, -40, 600), at(-770, 300, 640), at(-640, 560, 640)], 700, 1080, 28); k = len(T)
    T = curve([at(-560, -480, 40), at(-800, -480, 200), at(-800, -560, 420), at(-560, -760, 560), at(-250, -880, 560), at(20, -960, 440)], 700, 1080, 28); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 84), (0.2, 62), (0.9, 56), (1, 24)], [(0, 84), (0.2, 62), (0.9, 56), (1, 24)], back=Z), k, 30, 12, lambda s_, f_, i, q: ("tail", W.BLUE if i % 4 == 3 else COAT))


def joey(w):
    c = hold(at(-420, -130, 420), 640, 700); f = W.unit(at(0.45, 0.1, 0.9)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for q in range(20):                                                    # the edge of the pouch
        t = q / 20 * math.tau; e = s * math.cos(t) + u * math.sin(t) * 0.7; w.part = "pouch"
        w.plate(hold(c + e * 142 - u * 50, 480, 1100), W.unit(f + 0.5 * e), W.unit(-s * math.sin(t) + u * 0.7 * math.cos(t)), (36, 48, 46), SKIN)
    H = np.array([c + f * (-40 + 24 * i) for i in range(8)])
    skin(w, B.Body(B.path(H), [(0, 76), (0.4, 88), (1, 34)], [(0, 76), (0.4, 82), (1, 32)], back=u), 8, 28, 20, lambda s_, f_, i, q: ("young", W.BLUE if i == 7 else COAT))
    for m in (-1, 1):
        w.part = "young"
        w.plate(hold(c + f * 62 + s * m * 74 + u * 32, 480, 1140), W.unit(s * m + f * 0.5), u, (28, 20, 28), W.BLUE)
        for j in range(3):
            w.plate(hold(c - f * 20 + s * m * (50 + 8 * j) + u * (82 + 25 * j), 480, 1140), f, u, (40 - 10 * j, 20, 25), W.BLUE if j == 1 else COAT)


def forest(w):
    def bough(C, r, n_leaf, seed):
        k = len(C); skin(w, B.Body(B.path(C), [(0, r), (1, r * 0.6)], [(0, r), (1, r * 0.6)], back=Y), k, 36, 20, lambda s, f, i, q: ("bough", W.BLUE if (i + 2 * q) % 9 == 0 else FOREST))
        for j in range(n_leaf):
            p = C[int((j * 0.618 % 1) * (k - 1))]; g = W.unit(at(math.sin(2.4 * j + seed), 0.7 * math.cos(1.7 * j), math.cos(2.4 * j + seed))); w.part = "leaf"
            w.rod([hold(p + g * (r * 0.9 + 12 + 28 * i) - Y * 2.2 * i * i, 640, 1135) for i in range(8)], 46, 16, 28, lambda i, *_: W.BLUE if i in (3, 7) else FOREST, normal=W.unit(Y + g * 0.4), taper=lambda t: 0.5 + 1.2 * math.sin(math.pi * min(1, t + 0.12)))
    bough(curve([at(-1000, -520, -40), at(-520, -740, 20), at(0, -800, 60), at(520, -780, 60), at(960, -560, 40)], 700, 1100, 34), 92, 26, 0.3)
    bough(curve([at(980, -480, 60), at(960, -60, 60), at(820, 260, 60), at(560, 380, 150)], 640, 1090, 34), 46, 20, 1.3)          # the one it wants
    bough(curve([at(-420, 960, -400), at(200, 900, -520), at(700, 640, -560), at(960, 300, -460)], 700, 1090, 34), 60, 26, 2.1)
    for q in range(26):
        a = q * W.GOLDEN; h = -0.60 - 0.34 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); w.part = "fern"      # it is a long way down
        for j in range(6):
            t = j / 6 * math.tau + q; g = W.unit(np.cross(d, Z) * math.cos(t) + np.cross(d, W.unit(np.cross(d, Z))) * math.sin(t))
            w.rod([hold(d * 1130 + g * 27 * i - d * (22 * i - 3.4 * i * i), 700, 1140) for i in range(6)], 32, 15, 26, lambda i, *_: W.BLUE if i == 5 else FOREST, normal=-d, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    roo(w)
    joey(w)
    forest(w)
    B.first(w, "eye", "nose", "claw", "ear", "young", "pouch", "head", "arm", "foot", "tail", "coat", "bough", "leaf", "fern")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 640, 1020).tolist(), "target": at(150, 700, 240).tolist(), "fov": 98},
    "joey": {"pos": at(-160, -40, 1140).tolist(), "target": at(-380, -120, 420).tolist(), "fov": 92},
    "behind": {"pos": at(-700, 420, -840).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "NestFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StiltPalm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kangaroo", "Mass"), ("Cacatua", "Charge"), ("Moth", "Time"), ("Macaw", "Space"))]
HIVES = []
