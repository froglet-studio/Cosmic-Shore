"""A chinchilla on its back in a bowl of dust with its feet in the air round the core, and the dust going up everywhere.

This is how it gets clean.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chinchilla"
SEED = 1276
NAME = "That Is It Clean"
DESCRIPTION = "It mustn't get wet. There are sixty hairs where you have one, and water goes in and never comes out. So it has a bath in dust. It has found the finest dust on the whole mountain, and it gets in, and goes round and round on its back like a wheel, and there's dust in its ears and dust in the neighbours. Then it gets out and gives one shake, and it's the cleanest thing for miles, and nobody else is."
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Attic", "cytoplasm": ("Bubbles", "even"), "sky": "Hehasseenyou"}
ORIGIN = {
    "maker": "a living chinchilla in its dust bath",
    "today": "a creature that washes without water",
    "needs": "a cloud of dust that something is having a good time in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DUST, ROCK, FUR = W.TEAMS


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


def chinchilla(w):
    P = curve([at(470, -420, 0), at(260, -650, 20), at(-60, -730, 40), at(-370, -620, 70), at(-560, -400, 120)], 640, 1000, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 120), (0.25, 212), (0.6, 206), (0.85, 158), (1, 120)], [(0, 116), (0.25, 208), (0.6, 200), (0.85, 158), (1, 120)], back=-Y)
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.35 else FUR))      # a pale front, uppermost
    c = at(-650, -170, 260); f = W.unit(at(0, 60, 1168) - c); u = W.unit(at(-0.30, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (172, 158, 166), 290, (38, 24, 38), lambda q, d: W.BLUE if d[1] < -0.30 and d[2] > 0.1 else FUR)
    w.part = "nose"
    ball(w, hold(c + f * 172 - u * 34, 480, 1140), (s, u, f), (34, 26, 24), 14, (24, 20, 24), DUST)
    for m in (-1, 1):
        n_ = W.unit(f * 0.72 + s * m * 0.66 + u * 0.22); w.part = "eye"
        ball(w, hold(c + n_ * 164, 480, 1140), (W.unit(np.cross(u, n_)), u, n_), (42, 42, 28), 22, (27, 20, 27), DUST)
        e = c + s * m * 150 + u * 176; a_ = W.unit(s * m * 0.55 + u); b_ = np.cross(f, a_)
        for i in range(-3, 4):                                             # very large ears
            for j in range(-2, 3):
                r = (i / 3.5) ** 2 + (j / 2.7) ** 2
                if r > 1:
                    continue
                w.part = "ear"
                w.plate(hold(e + a_ * 34 * i + b_ * 34 * j - f * 26 * (1 - r), 480, 1140), f, a_, (31, 24, 31), W.BLUE if r < 0.32 else FUR)
        for q in range(4):                                                 # and whiskers
            g = W.unit(s * m + u * (0.35 - 0.24 * q) + f * 0.25); w.part = "whisker"
            w.rod([hold(c + f * 130 - u * 40 + s * m * 70 + g * (30 + 29 * j) - u * 1.6 * j * j, 480, 1145) for j in range(8)], 10, 12, 28, W.BLUE)
    for m in (-1, 1):                                                      # long back feet, straight up
        L = curve([at(300, -560, m * 130), at(470, -330, m * 190 + 60), at(590, -90, m * 170 + 90), at(560 + 60 * m, 160, m * 170 + 120)], 500, 1040, 28); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 118), (0.35, 92), (0.6, 42), (1, 40)], [(0, 100), (0.35, 80), (0.6, 36), (1, 34)], back=Z), k, 30, 19, lambda s_, f_, i, q: ("leg", W.BLUE if i > k * 0.55 and abs(f_) < 1 else FUR))
        g = W.unit(L[-1] - L[-3]); e = np.cross(g, Z)
        for d in range(-1, 3):
            w.part = "toe"
            w.rod([hold(L[-1] + g * (20 + 25 * j) + e * (24 * d - 12) * (1 + 0.25 * j), 480, 1130) for j in range(4)], 24, 26, 24, lambda j, *_: DUST if j == 3 else FUR)
        A = curve([at(-430, -480, m * 120 + 70), at(-440, -330, m * 190 + 110), at(-390, -270, m * 220 + 170)], 480, 1040, 26); k = len(A)       # and very small front ones
        skin(w, B.Body(B.path(A), [(0, 60), (1, 34)], [(0, 60), (1, 34)], back=Z), k, 26, 19, lambda s_, f_, i, q: ("arm", FUR))
        for d in range(-1, 3):
            w.part = "finger"
            w.rod([hold(A[-1] + W.unit(at(0.35 + 0.22 * d, 0.9, 0.2)) * (18 + 21 * j), 474, 1130) for j in range(3)], 18, 20, 20, DUST)
    T = curve([at(470, -420, -10), at(760, -260, -40), at(830, 60, -40), at(740, 380, 0), at(520, 560, 40)], 600, 1080, 28); k = len(T)          # a brush of a tail
    for i, p in enumerate(T):
        g = W.unit(T[min(i + 1, k - 1)] - T[max(i - 1, 0)]); a_ = W.unit(np.cross(g, Z)); b_ = np.cross(g, a_); t = i / (k - 1); r = 40 + 70 * math.sin(math.pi * min(1, 0.15 + 0.85 * t)) ** 0.8; w.part = "tail"
        for q in range(9):
            t_ = (q + 0.5 * (i % 2)) / 9 * math.tau; o = a_ * math.cos(t_) + b_ * math.sin(t_)
            w.plate(hold(p + o * r, 500, 1140), W.unit(o - g * 0.35), g, (r * 0.66, 18, 40), W.BLUE if (i + q) % 5 == 0 else FUR)


def dust(w):
    """Thrown up in long curls, the way that it was going round."""
    for a in range(15):
        a0 = 2.2 + a * 0.41; k = 13 + (a * 5) % 9; z0 = 330 * math.sin(a * 2.4) - 120; R0 = 640 + 40 * (a % 4)
        for j in range(k):
            t = j / (k - 1); th = a0 + 0.95 * t; R = R0 + 330 * t ** 1.3; p = at(math.cos(th) * R, math.sin(th) * R, z0 * (1 - 0.3 * t) - 60)
            if p[2] > 130 and abs(p[0]) < 700:
                p[2] = 130
            for q in range(1 + int(3 * math.sin(math.pi * (0.1 + 0.8 * t)))):
                w.part = "puff"
                o = W.unit(at(math.cos(th + 1.9 * q), math.sin(th + 1.9 * q), 0.6 * (-1) ** q)); s = 48 - 22 * t
                w.plate(hold(p + o * (22 + 26 * q), 560, 1140), o, W.unit(np.cross(o, Z + X * 0.1)), (s, 26, s), W.BLUE if (j + q) % 6 == 5 else DUST)


def bowl(w):
    """The bowl that it has worn, and the rocks round it."""
    for q, d in enumerate(W.fibonacci(2400)):
        if d @ Y > -0.44:
            continue
        r = 1120 - 34 * math.sin(26 * math.acos(max(-1, min(1, -d @ Y)))); w.part = "floor"
        w.plate(d * r, -d, W.unit(np.cross(d, Z)), (56, 18, 56), W.BLUE if q % 9 == 0 else ROCK if d @ Y > -0.62 else DUST)
    for q in range(17):
        a = q / 17 * math.tau; e = at(math.cos(a), 0, math.sin(a)); r = 90 + 46 * ((q * 0.7549) % 1); c = e * 890 + Y * (-430 - 60 * (q % 3))
        if e @ Z > 0.72:
            continue
        w.part = "rock"
        ball(w, c, (W.unit(np.cross(Y, e)), Y, e), (r * 1.25, r, r * 0.8), 62, (50, 24, 50), lambda i, d: W.BLUE if i % 8 == 0 else ROCK)


def build(w):
    chinchilla(w)
    bowl(w)
    dust(w)
    B.first(w, "eye", "nose", "whisker", "ear", "head", "finger", "toe", "arm", "leg", "tail", "body", "rock", "floor", "puff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-620, 120, 1000).tolist(), "target": at(-640, -100, 240).tolist(), "fov": 94},
    "feet": {"pos": at(520, 320, 1000).tolist(), "target": at(480, -160, 60).tolist(), "fov": 100},
    "behind": {"pos": at(420, 520, -960).tolist(), "target": at(0, -80, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
