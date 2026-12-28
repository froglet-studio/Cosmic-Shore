"""A gelada sitting on a mountain eating the lawn, and the core for the red heart that it has on its chest.

It has been sitting there since breakfast and has moved about a yard.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gelada"
SEED = 1278
NAME = "It Has Been Sat There Since Breakfast"
DESCRIPTION = "Everybody expects a monkey to be up a tree. There isn't a tree. There is a mountain with a very good lawn, and eight hundred of them sitting on it, shuffling along on their bottoms and picking it with both hands. Since they are always sitting down there's no point in having a red behind like the others, so they wear it on the front. At night they climb down over the edge and sleep on the cliff."
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Dandelions", "cytoplasm": ("Nofootholds", "streams"), "sky": "Elder"}
ORIGIN = {
    "maker": "a living gelada on a high meadow",
    "today": "a creature that mows",
    "needs": "grass that comes back when it has been eaten",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, SKIN, HAIR = W.TEAMS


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


def gelada(w):
    c = at(0, 640, 330); f = W.unit(at(0.10, -0.42, 0.90)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c - f * 30, (s, u, f), (176, 170, 150), 300, (40, 24, 40), lambda q, d: SKIN if d[2] > 0.35 and d[1] < 0.42 else HAIR)
    for i in range(6):                                                     # a long face, squared off, with three furrows down each side
        r = 1 - 0.05 * i
        for j in range(9):
            a = (j - 4) * 0.42; o = c + f * (112 + 25 * i) - u * (52 + 6 * i) + (s * math.sin(a) * 92 + u * math.cos(a) * 62) * r; w.part = "muzzle"
            w.plate(hold(o, 474, 1140), W.unit(s * math.sin(a) + u * math.cos(a)), f, (41, 30, 24), W.BLUE if j in (1, 7) or (j in (2, 6) and i % 2) else SKIN)
    e = c + f * 262 - u * 92
    for i in range(-3, 4):
        for j in range(-2, 3):
            if (i / 3.6) ** 2 + (j / 2.8) ** 2 > 1:
                continue
            w.part = "nose"
            w.plate(hold(e + s * 27 * i + u * 27 * j, 474, 1140), f, s, (24, 30, 24), GRASS if j == 1 and abs(i) == 1 else W.BLUE if j == -1 else SKIN)
    for m in (-1, 1):
        n_ = W.unit(f * 0.88 + s * m * 0.40 + u * 0.18); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 152, 474, 1140), (a_, b_, n_), (36, 32, 26), 18, (25, 20, 25), GRASS)
        for q in range(5):                                                 # pale eyelids, for being rude with
            w.part = "lid"
            w.plate(hold(c + n_ * 160 + a_ * 26 * (q - 2) + b_ * (52 - 5 * (q - 2) ** 2), 474, 1145), n_, a_, (24, 26, 22), W.BLUE)
    for r in range(4):                                                     # the patch: a heart, edged with beads
        k = 40 + 5 * r
        for q in range(k):
            t = q / k * math.tau; hx = 16 * math.sin(t) ** 3; hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t); R = 29 + 2.6 * r
            p = at(hx * R * 1.02, hy * R - 10, 190 - 32 * r)
            if np.linalg.norm(p) < 452:
                p = W.unit(p) * 452
            w.part = "heart"
            w.plate(hold(p, 452, 1140), W.unit(at(p[0] * 0.4, p[1] * 0.4, 400)), W.unit(np.cross(p, Z)), (36, 42, 32), W.BLUE if r == 0 and q % 2 else SKIN)
    for i in range(46):                                                    # and all that hair, like somebody's good curtains
        a = 0.30 + (i + 0.5) / 46 * (math.tau - 0.60); back = i % 2
        o = at(math.sin(a) * 200, 640 + math.cos(a) * 170, 150 - 150 * back)
        side = math.sin(a); drop = 0.5 + 0.5 * (1 - math.cos(a)) / 2
        C = [o, at(side * (420 + 60 * back), 640 + math.cos(a) * 250 - 80, 120 - 190 * back), at(side * (640 + 80 * back) + 40 * math.sin(5 * a), 330 - 260 * drop + 120 * math.cos(a), 80 - 230 * back), at(side * (710 + 70 * back), -60 - 420 * drop + 160 * math.cos(a), 60 - 240 * back)]
        C = curve(C, 500, 1120, 31); w.part = "mane"
        w.rod([hold(p, 500, 1130) for p in C], 42, 15, 31, lambda j, *_, i=i: W.BLUE if (j + i) % 9 == 8 else HAIR, normal=lambda p: W.unit(p * np.array([1, 0.6, 1]) + Z * 200), taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):                                                      # hands, busy
        A = curve([at(m * 470, 190, 190), at(m * 600, -120, 330), at(m * 480, -370, 480), at(m * (300 + 40 * m), -470 + 60 * m, 560)], 520, 1080, 28); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 96), (0.5, 70), (1, 40)], [(0, 90), (0.5, 66), (1, 38)], back=Z), k, 32, 19, lambda s_, f_, i, q: ("arm", W.BLUE if (i + 2 * q) % 8 == 0 else HAIR))
        for d in range(5):
            g = W.unit(at(-m * (0.7 if d < 4 else 0.1), -0.75, 0.16 * (d - 2))); w.part = "finger"
            w.rod([hold(A[-1] + at(0, 0, 26 * (d - 2)) + g * (20 + 24 * j), 520, 1140) for j in range(5 if d < 4 else 3)], 23, 32, 23, SKIN)
        for q in range(7):                                                 # what it has picked
            w.part = "picked"
            w.rod([hold(A[-1] + at(-m * 60, -40, 12 * (q - 3)) + W.unit(at(0.16 * (q - 3), 1, 0.12 * (q % 3 - 1))) * 30 * j, 520, 1140) for j in range(3 + q % 3)], 13, 16, 29, GRASS)
        K = curve([at(m * 330, -560, -40), at(m * 620, -480, 130), at(m * 520, -620, 320), at(m * 420, -700, 480)], 560, 1080, 29); k = len(K)
        skin(w, B.Body(B.path(K), [(0, 120), (0.4, 110), (1, 46)], [(0, 100), (0.4, 92), (1, 40)], back=Y), k, 34, 19, lambda s_, f_, i, q: ("leg", W.BLUE if (i + 2 * q) % 9 == 0 else HAIR))
        for d in range(4):
            w.part = "toe"
            w.rod([hold(K[-1] + at(m * (d - 1.5) * 28, 0, 24 + 24 * j), 560, 1140) for j in range(3)], 23, 34, 23, SKIN)


def lawn(w):
    """A lawn, with the part that it has done already nice and short."""
    for i in range(-19, 20):
        for j in range(-19, 20):
            x, z = 56 * (i + 0.5 * (j % 2)), 56 * j; y = -770 + 60 * math.sin(0.005 * x + 0.004 * z); p = at(x, y, z); r = np.linalg.norm(p)
            if not 600 < r < 1130:
                continue
            w.part = "ground"
            w.plate(p, Y, X, (50, 18, 50), W.BLUE if (i + 2 * j) % 7 == 0 else GRASS)
            short = z > 120 and abs(x) < 640
            if (i * 3 + j * 5) % (5 if short else 3) == 0:
                k = 2 if short else 4 + (i * i + j) % 4; g = at(0.28 * math.sin(i * 1.7 + j), 1, 0.28 * math.cos(j * 1.3)); w.part = "blade"
                w.rod([hold(p + Y * 14 + g * 32 * (q + 0.5) + at(4 * q * q, 0, 0), 560, 1140) for q in range(k)], 20, 15, 32, lambda q, *_, k=k: W.BLUE if q == k - 1 else GRASS, normal=Z, taper=lambda t: 1.1 - 0.6 * t)


def build(w):
    gelada(w)
    lawn(w)
    B.first(w, "eye", "lid", "nose", "muzzle", "head", "heart", "finger", "toe", "picked", "arm", "leg", "mane", "ground", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 560, 1120).tolist(), "target": at(0, 600, 300).tolist(), "fov": 90},
    "hands": {"pos": at(460, -320, 1060).tolist(), "target": at(200, -460, 400).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 380, -1020).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
