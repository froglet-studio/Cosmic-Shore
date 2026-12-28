"""A blue-tongued skink with the core in the bend of its body and its tongue out as far as it goes.

That is all it has got. It works nearly every time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "skink"
SEED = 1286
NAME = "It Has Not Got Anything Else"
DESCRIPTION = "It can't run, with those legs. It doesn't bite very hard and there's no poison in it. It is a fat brown sausage lying about in the sun, and everybody is hungry. But it's got a tongue, and the tongue is the brightest blue that there is, and nothing you eat is ever that colour. So when you get close it opens its mouth as wide as it can and goes bleh. And you stop, and you think about it, and by then it's under the shed."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Deeptime", "cytoplasm": ("Suntrap", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "a living skink on warm ground",
    "today": "a creature whose only defence is to be rude",
    "needs": "a colour that nobody would eat",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, BAND, HIDE = W.TEAMS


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


def skink(w):
    P = curve([at(610, 420, -120), at(720, 60, -60), at(560, -390, 10), at(120, -660, 60), at(-350, -580, 120), at(-650, -190, 200), at(-640, 130, 280)], 640, 1030, 29); n = len(P)
    b = B.Body(B.path(P), [(0, 34), (0.15, 92), (0.30, 128), (0.42, 128), (0.62, 190), (0.82, 176), (1, 132)], [(0, 30), (0.15, 84), (0.30, 112), (0.42, 110), (0.62, 150), (0.82, 142), (1, 116)], back=W.unit(at(0.2, 0.1, 1)))
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("body", W.BLUE if (i + q) % 7 == 0 else BAND if i % 6 in (0, 1) and abs(f) < 2.1 else HIDE))
    c = at(-560, 380, 400); f = W.unit(at(0.36, 0.02, 0.93)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    up = W.unit(f + u * 0.42); w.part = "head"
    ball(w, c + u * 118, (s, np.cross(up, s), up), (212, 100, 212), 330, (39, 24, 39), lambda q, d: W.BLUE if q % 9 == 0 else BAND if abs(d[0]) > 0.55 and d[1] < 0.2 else HIDE)
    dn = W.unit(f - u * 0.52); w.part = "jaw"
    ball(w, c - u * 150, (s, np.cross(dn, s), dn), (196, 58, 200), 210, (38, 24, 38), lambda q, d: W.BLUE if q % 9 == 0 else HIDE)
    for i in range(7):                                                     # the inside, which is pink
        for j in range(-2, 3):
            w.part = "mouth"
            w.plate(hold(c - f * 20 + s * 56 * j + u * (31 * (i - 3)), 474, 1140), f, s, (52, 24, 29), BAND)
    T = W.resample(np.array([c + f * 40 - u * 40, c + f * 190 - u * 48, c + f * 290 - u * 84, c + f * 330 - u * 170, c + f * 318 - u * 260, c + f * 290 - u * 310]), 27); k = len(T)      # bleh
    for j in range(-2, 3):
        w.part = "tongue"
        for i, p in enumerate(T):
            t = i / (k - 1); wd = 1.0 + 0.35 * math.sin(math.pi * min(1, t * 1.15)); g = W.unit(T[min(i + 1, k - 1)] - T[max(i - 1, 0)])
            if abs(j) == 2 and i > k - 3 or (j == 0 and i == k - 1):
                continue
            w.plate(hold(p + s * 25 * j * wd - np.cross(s, g) * 5 * abs(j), 474, 1150), np.cross(g, s), g, (24 * wd, 28, 26), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.36 + u * 0.48); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); e = c + u * 140 + s * m * 176 + f * 60 + u * 50; w.part = "eye"
        ball(w, hold(e, 474, 1140), (a_, b_, n_), (42, 40, 28), 20, (27, 20, 27), GRASS)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(e + (a_ * math.cos(t) + b_ * math.sin(t)) * 60, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (31, 22, 20), W.BLUE)
        for s0 in (0.46, 0.88):                                            # legs, such as they are
            o = b.out(s0, m * 1.9); q0 = b.at(s0, m * 1.9, -10); g = W.unit(b.path(min(1, s0 + 0.02)) - b.path(s0 - 0.02)); L = [q0 + o * 28 * j + g * 9 * j * (1 if s0 > 0.5 else -1) for j in range(6)]; w.part = "leg"
            w.rod([hold(p, 474, 1130) for p in L], 58, 48, 28, lambda j, *_: W.BLUE if j % 3 == 2 else HIDE, normal=g, taper=lambda t: 1.1 - 0.45 * t)
            for d in range(5):
                w.part = "toe"
                w.rod([hold(L[-1] + W.unit(o + g * 0.42 * (d - 2)) * (22 + 21 * j), 474, 1130) for j in range(3)], 14, 16, 21, HIDE)


def ground(w):
    """Bare warm ground, and tufts of dry grass that it could be under."""
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.50:
            continue
        w.part = "ground"
        w.plate(d * (1138 - 20 * (1 + math.sin(9 * d[0] + 4 * d[2]))), -d, W.unit(np.cross(d, Z)), (56, 17, 56), W.BLUE if q % 8 == 0 else BAND)
    for q in range(34):
        a = q * 2.39996; R = 620 + 330 * ((q * 0.7549) % 1); o = at(R * math.cos(a), -math.sqrt(1090 ** 2 - R * R), R * math.sin(a))
        if o[2] > 520 or np.linalg.norm(o - at(120, -660, 60)) < 330:
            continue
        for j in range(9):
            t = j * 2.39996; g = W.unit(at(0.42 * math.cos(t), 1, 0.42 * math.sin(t))); k = 5 + (q + j * 3) % 7; w.part = "grass"
            w.rod([hold(o + g * (26 + 31 * i) + at(math.cos(t), -0.4, math.sin(t)) * 1.5 * i * i, 620, 1138) for i in range(k)], 20, 14, 31, lambda i, *_, k=k: W.BLUE if i == k - 1 else GRASS, normal=W.unit(at(math.cos(t), 0.2, math.sin(t))), taper=lambda t: 1.1 - 0.6 * t)


def build(w):
    skink(w)
    ground(w)
    B.first(w, "tongue", "eye", "ring", "head", "jaw", "mouth", "toe", "leg", "body", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-330, 420, 1100).tolist(), "target": at(-540, 330, 420).tolist(), "fov": 84},
    "back": {"pos": at(860, 300, 760).tolist(), "target": at(420, -200, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
