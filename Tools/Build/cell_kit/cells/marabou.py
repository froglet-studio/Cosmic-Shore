"""A marabou stork standing on a rubbish heap with its coat on, and the core for the pouch at its throat.

It was here before the lorry was.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "marabou"
SEED = 1257
NAME = "He Came as Soon as He Heard"
DESCRIPTION = "They call him the undertaker, and he does dress for it, in a long dark coat with his hands behind his back, and a few white hairs combed over the top. He has no feathers on his head because of what he puts it into. The pouch isn't for food. He blows it up when he wants to look important, and nobody has told him. He is very sorry for your loss, and is anybody using that sandwich."
PARTS = {"nucleus": "Andbreathe", "membrane": "Oneleg", "cytoplasm": ("Bee", "clumps"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "a living marabou stork at the edge of a town",
    "today": "creatures that clear up afterwards",
    "needs": "a creature that clears up afterwards, and dresses for it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, HEAP, BARE = W.TEAMS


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


def coat(w):
    """Two wings let down on either side, like a man in a long coat."""
    for m in (-1, 1):
        for row in range(5):
            for j in range(15):
                t = j / 14; a = 0.30 + 1.18 * t; R = 1.0 - 0.02 * row
                x = (150, 330, 450, 470, 400)[row] + (330, 440, 480, 450, 380)[row] * t; top = at(m * x, 660 - 235 * row - (230, 130, 70, 40, 30)[row] * t, 170 - 330 * t); b = top; d = W.unit(at(m * (0.62, 0.34, 0.06, -0.10, -0.20)[row], -1.0, 0.02)); o = W.unit(at(m * 0.34, 0.12, 1.0)); w.part = "coat"
                L = 7 if row < 4 else 8 - int(3 * abs(t - 0.4))
                w.rod([hold(b + d * 36 * i + o * (12 + 13 * (4 - row) + 0.4 * i * i), 500, 1130) for i in range(L)], 58, 16, 36, lambda i, *_, L=L: W.BLUE if i == L - 1 or (i == L - 2 and row > 2) else COAT, normal=o)
    for q in range(40):                                                    # the shirt front, white, coming out at the collar
        a = (q / 39 - 0.5) * 3.7; e = at(math.sin(a), 0, math.cos(a))
        for j in range(3 + q % 2):
            w.part = "ruff"
            w.plate(hold(at(0, 640, 20) + e * (150 + 52 * j) - Y * (30 * j - 8) , 480, 1130), W.unit(e * 0.5 + Y * 0.9), e, (40, 16, 46), W.BLUE if j % 2 else COAT)


def head(w):
    N = curve([at(0, 610, -40), at(10, 740, 40), at(40, 850, 170), at(90, 860, 300)], 520, 1080, 28); n = len(N)
    skin(w, B.Body(B.path(N), [(0, 118), (0.5, 80), (1, 92)], [(0, 118), (0.5, 80), (1, 92)], back=X), n, 34, 30, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else BARE))
    c = at(110, 800, 400); f = W.unit(at(0.66, -0.52, 0.56)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (122, 118, 140), 170, (36, 32, 36), lambda q, d: W.BLUE if q % 11 == 0 else BARE, keep=lambda d: d[2] > -0.72)
    for m in (-1, 1):
        n_ = W.unit(f * 0.42 + s * m * 0.88 + u * 0.22); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 124 + f * 14; w.part = "eye"
        w.plate(hold(e + n_ * 16, 470, 1140), n_, b_, (34, 28, 34), W.BLUE)
        for q in range(11):
            t = q / 11 * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 10 + g * 48, 470, 1140), n_, W.unit(g), (28, 32, 24), HEAP)
    for v, k in ((1, 0), (-1, 1)):                                         # a bill like a pair of coal tongs
        for j in range(15):
            t = j / 14; R = 74 * (1 - t) ** 0.7 + 9; o = c + f * (124 + 31 * j) + u * v * (14 + R * 0.5)
            for q in range(-2, 3):
                th = q * 0.62; e = u * v * math.cos(th) + s * math.sin(th); w.part = "bill"
                w.plate(hold(o + e * R * 0.62, 474, 1140), e, f, (R * 0.46 + 8, 18, 28), W.BLUE if j % 5 == 4 else BARE)
    for q in range(34):                                                    # the hair, combed
        a = q * W.GOLDEN; r = math.sqrt((q + 0.5) / 34); d = W.unit(u + (s * math.cos(a) + f * math.sin(a)) * r * 0.9 - f * 0.4); w.part = "hair"
        w.rod([hold(c + d * (134 + 24 * j) - f * 7 * j * j * 0.5, 470, 1140) for j in range(3)], 9, 9, 23, W.BLUE)


def legs(w):
    for m in (-1, 1):
        Q = curve([at(m * 300, -430, 160), at(m * 330, -660, 130), at(m * 290, -880, 200)], 520, 1100, 30); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, 70), (0.3, 38), (0.5, 56), (0.62, 36), (1, 42)], [(0, 70), (0.3, 38), (0.5, 56), (0.62, 36), (1, 42)], back=X), k, 28, 34, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 3 else BARE))
        for a in (-0.7, 0, 0.7, math.pi):
            g = at(math.sin(a), 0, math.cos(a)); w.part = "toe"
            w.rod([hold(Q[-1] + g * (24 + 30 * j) - Y * (18 + 2 * j), 480, 1135) for j in range(6 if abs(a) < 2 else 3)], 34, 28, 28, lambda j, *_: W.BLUE if j == 5 else BARE, normal=Y)


def heap(w):
    for q in range(210):
        a = q * W.GOLDEN; h = -0.56 - 0.42 * ((q * 0.7549) % 1); r = math.sqrt(max(0, 1 - h * h)); d = at(math.sin(a) * r, h, math.cos(a) * r); u = W.unit(-d + 0.5 * at(math.sin(3 * q), 0, math.cos(5 * q))); v = W.unit(np.cross(u, at(math.cos(q), 0.2, math.sin(q)))); s = np.cross(u, v); c = d * (1040 + 40 * ((q * 0.5698) % 1)); kind = q % 5
        if kind == 0:                                                      # a tin
            for i in range(9):
                t = i / 9 * math.tau; o = u * math.cos(t) + s * math.sin(t); w.part = "tin"
                w.plate(hold(c + o * 40, 700, 1135), o, v, (25, 13, 84), HEAP if i % 3 else W.BLUE)
        elif kind == 1:                                                    # a tyre
            for i in range(14):
                t = i / 14 * math.tau; o = s * math.cos(t) + v * math.sin(t); w.part = "tyre"
                w.plate(hold(c + o * 66, 700, 1135), o, W.unit(np.cross(u, o)), (44, 15, 27), HEAP if i % 2 else W.BLUE)
        elif kind == 2:                                                    # a box, open
            for i, (o, g) in enumerate(((u, v), (v, u), (-v, u), (s, u), (-s, u))):
                w.part = "box"
                w.plate(hold(c + o * 40, 700, 1135), o, g, (66, 12, 66), W.BLUE if i == 0 else HEAP)
        elif kind == 3:                                                    # a fish, mostly bone
            for i in range(9):
                w.part = "bone"
                w.rod([hold(c + v * (22 * i - 90) + s * x * (46 - 4 * i), 700, 1135) for x in (-1, 0, 1)], 12, 13, 38, W.BLUE if i % 2 else HEAP)
        else:                                                              # a bag, tied
            w.part = "bag"
            ball(w, c, (s, u, v), (56, 62, 56), 26, (36, 10, 36), lambda i, e: W.BLUE if i == 0 else HEAP)
    for q, d in enumerate(W.fibonacci(2600)):
        if d @ Y > -0.60 + 0.05 * math.sin(7 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (56, 9, 56), W.BLUE if q % 8 == 0 else HEAP)


def build(w):
    head(w)
    coat(w)
    legs(w)
    heap(w)
    B.first(w, "eye", "eye ring", "bill", "head", "hair", "neck", "ruff", "toe", "leg", "coat", "tin", "tyre", "box", "bone", "bag", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 760, 900).tolist(), "target": at(170, 690, 460).tolist(), "fov": 92},
    "feet": {"pos": at(420, -560, 960).tolist(), "target": at(0, -720, 160).tolist(), "fov": 104},
    "behind": {"pos": at(-560, 420, -900).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vulture", "Mass"), ("Egret", "Charge"), ("Dungbeetle", "Time"), ("Catfish", "Space"))]
HIVES = []
