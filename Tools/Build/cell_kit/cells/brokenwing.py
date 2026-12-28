"""A plover dragging one wing along the shingle in front of a fox, and the core is one of the eggs.

There is nothing the matter with the wing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "brokenwing"
SEED = 1266
NAME = "There Is Nothing the Matter With Her Wing"
DESCRIPTION = "She laid them on the bare stones with nothing round them, because they look like stones. That has always been enough. But this one was going to tread on them. So she has let one wing fall over and is dragging herself away with a dreadful noise, a little slower than a fox can walk, and she'll go on dying in front of him for as far as the gate."
PARTS = {"nucleus": "Henhouse", "membrane": "Therightwayup", "cytoplasm": ("Sweethearts", "even"), "sky": "Seehowyoulikeit"}
ORIGIN = {
    "maker": "a living plover on a bank of shingle",
    "today": "a creature that nests on open ground",
    "needs": "a creature that pretends to be hurt so that somebody else isn't",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHINGLE, FOX, BIRD = W.TEAMS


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


def fan(w, root, n_, a0, a1, N, L, wd, part, step=33, lag=0.0):
    """Feathers spread flat to whoever n_ points at."""
    u = W.unit(Y - n_ * (Y @ n_)); s = np.cross(n_, u)
    for j in range(N):
        t = j / (N - 1); a = a0 + (a1 - a0) * t; g = s * math.cos(a) + u * math.sin(a); k = int(L[0] + (L[1] - L[0]) * t); w.part = part
        w.rod([hold(root + g * (46 + step * i) + n_ * (14 * (j % 2) - lag * i), 474, 1140) for i in range(k)], wd, 30, step, lambda i, *_, k=k: W.BLUE if i in (k - 1, k - 2) or i == 3 else BIRD, normal=n_, taper=lambda t: 0.65 + 0.5 * t)


def bird(w):
    P = curve([at(-560, -260, 330), at(-430, -500, 380), at(-150, -640, 420), at(120, -600, 480)], 600, 1040, 28); n = len(P)
    F = at(0.1, 0.35, 1.0); F = W.unit(F)
    b = B.Body(B.path(P), [(0, 70), (0.35, 150), (0.75, 138), (1, 86)], [(0, 60), (0.35, 128), (0.75, 124), (1, 80)], back=Y)
    skin(w, b, n, 38, 36, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.2 or i in (n - 3, n - 4, n - 7) else BIRD))      # two bands on the chest
    c = at(260, -500, 560); f = W.unit(at(0.78, 0.34, 0.52)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (108, 106, 122), 140, (36, 27, 36), lambda q, d: W.BLUE if abs(d[1] - 0.45) < 0.13 or d[1] < -0.55 else BIRD)
    for v in (-1, 1):                                                      # making the noise
        w.part = "bill"; g = W.unit(f + u * 0.24 * v)
        w.rod([hold(c + f * 116 + u * 10 * v + g * 27 * j, 474, 1145) for j in range(5)], 32, 24, 27, FOX, taper=lambda t: 1.1 - 0.7 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.9 + f * 0.35 + u * 0.1); w.part = "eye"
        ball(w, hold(c + n_ * 112 + u * 14, 474, 1140), (f, u, n_), (40, 40, 26), 20, (27, 20, 27), lambda q, d: W.BLUE if d[2] > 0.2 else FOX)
    fan(w, at(-150, -520, 520), F, math.pi * 1.02, math.pi * 1.46, 13, (9, 15), 44, "wing")         # the one that is "broken", all down the bank
    fan(w, at(-250, -380, 360), F, math.pi * 0.52, math.pi * 0.86, 11, (11, 9), 42, "good wing")        # and the one that is not, held up
    fan(w, at(-590, -230, 330), F, math.pi * 0.86, math.pi * 1.16, 9, (9, 9), 40, "tail")


def fox(w):
    P = curve([at(-560, 560, -520), at(-120, 760, -360), at(330, 760, -120), at(620, 600, 120)], 660, 1040, 30); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 110), (0.3, 156), (0.6, 140), (1, 116)], [(0, 116), (0.3, 156), (0.6, 150), (1, 122)], back=Y), n, 42, 9, lambda s, f, i, q: ("fox", W.BLUE if i % 6 == 5 or abs(f) > 2.7 else FOX))
    c = at(700, 420, 340); f = W.unit(at(-0.30, -0.62, 0.62)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    H = np.array([hold(c + f * (-130 + 28 * i), 490, 1130) for i in range(15)])
    skin(w, B.Body(B.path(H), [(0, 112), (0.35, 146), (0.55, 84), (1, 34)], [(0, 110), (0.35, 124), (0.55, 74), (1, 30)], back=u), 15, 36, 14, lambda s_, f_, i, q: ("fox head", W.BLUE if i > 6 and abs(f_) > 1.4 else FOX))
    w.part = "nose"
    w.plate(hold(c + f * 296, 474, 1145), f, u, (48, 30, 38), W.BLUE)
    for m in (-1, 1):
        w.part = "fox eye"
        w.plate(hold(c + f * 60 + s * m * 92 + u * 84, 474, 1140), W.unit(f * 0.55 + s * m * 0.5 + u * 0.6), W.unit(s * m + u * 0.4), (28, 30, 52), W.BLUE)
        for j in range(7):
            wd = (74, 68, 60, 50, 39, 27, 15)[j]; o = c - f * 60 + s * m * (84 + 10 * j) + u * (108 + 29 * j)
            for dm, z, q in ((FOX, 0, 1.2), (W.BLUE, 25, 0.6)):
                w.part = "ear"
                w.plate(hold(o + f * z, 474, 1145), f, W.unit(u * 29 + s * m * 10), (wd * q, 18, 29), dm)
    for x, z, lift in ((640, 60, 1), (560, -330, 0), (-480, -500, 0), (-640, -400, 0)):
        L = curve([at(x, 560, z), at(x * 1.12, 180, z), at(x * 1.18, -160, z + 40), at(x * 1.02 + (30 if lift else 0), -470 if lift else -640, z + 60 + 120 * lift)], 560, 1080, 30); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 100), (0.35, 56), (1, 40)], [(0, 100), (0.35, 56), (1, 40)], back=Z), k, 30, 8, lambda s_, f_, i, q: ("fox leg", W.BLUE if i > k * 0.6 and i % 3 else FOX))
    T = curve([at(-600, 520, -520), at(-860, 400, -380), at(-960, 120, -200), at(-900, -120, -60)], 640, 1070, 30); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 58), (0.5, 128), (0.8, 110), (1, 30)], [(0, 58), (0.5, 128), (0.8, 110), (1, 30)], back=X), k, 38, 9, lambda s_, f_, i, q: ("brush", W.BLUE if i > k * 0.76 else FOX))


def shingle(w):
    for q, d in enumerate(W.fibonacci(620)):                               # stones, and stones, and stones
        if d @ Y > -0.52 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        R = 38 + 22 * ((q * 0.7549) % 1); a_ = W.unit(np.cross(d, Y + 0.1 * X)); a_ = W.unit(a_ * math.cos(q) + np.cross(d, a_) * math.sin(q)); b_ = np.cross(d, a_); w.part = "stone"
        ball(w, d * (1106 - 14 * (q % 3)), (a_, b_, d), (R, R * 0.74, 30), 14, (30, 26, 30), lambda i, e, q=q: W.BLUE if q % 5 == 0 or i == 0 and q % 2 else SHINGLE, keep=lambda e: e[2] < 0.3)
    for q in range(40):                                                    # the speckles, which is how you can tell that one is an egg
        d = W.fibonacci(40)[q]
        if d @ Z > 0.75:
            continue
        a_ = W.unit(np.cross(d, Y + 0.1 * X)); b_ = np.cross(d, a_); w.part = "speckle"
        for j in range(3):
            w.plate(d * 440 + (a_ * math.cos(2.1 * j + q) + b_ * math.sin(2.1 * j + q)) * 27, d, a_, (24 + 8 * (j == 0), 15, 28), BIRD if j else SHINGLE)
    for x, y, z in ((-260, -900, 60), (60, -960, -60), (300, -900, 60)):   # the other three
        o = at(x, y, z); u = W.unit(-o + Z * 90); a_ = W.unit(np.cross(u, Z)); b_ = np.cross(a_, u); w.part = "egg"
        ball(w, o, (a_, u, b_), (92, 120, 92), 74, (31, 16, 31), lambda q, d: BIRD if q % 7 == 0 else W.BLUE if q % 3 == 0 else SHINGLE)


def build(w):
    bird(w)
    fox(w)
    shingle(w)
    B.first(w, "eye", "bill", "head", "wing", "good wing", "tail", "body", "fox eye", "nose", "ear", "fox head", "fox", "fox leg", "brush", "speckle", "egg", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, -300, 1120).tolist(), "target": at(120, -520, 480).tolist(), "fov": 100},
    "fox": {"pos": at(300, 420, 1100).tolist(), "target": at(620, 420, 200).tolist(), "fov": 98},
    "behind": {"pos": at(-620, 320, -940).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Tern", "Charge"), ("Beetle", "Time"), ("Gull", "Space"))]
HIVES = []
