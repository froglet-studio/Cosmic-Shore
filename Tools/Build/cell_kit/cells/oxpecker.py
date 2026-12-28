"""An old buffalo with the core resting between his horns, and the six small birds that look after his face.

He has an arrangement with them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oxpecker"
SEED = 1245
NAME = "She Does My Ears on Thursdays"
DESCRIPTION = "The horns go right across the top of his head like a bad parting, down past his ears, and up again at the ends. They are as wide as a door. He is an old bull and he lives by himself and is not pleased to see anybody, except the oxpeckers, who live on him. They take off his ticks and clean his ears, and hang from his nostrils, and if a lion is coming they hiss. They also drink a little of his blood, and he thinks that he does not know. Come up from under his chin, over his nose, in through one curl of the horns, round the core and out through the other."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Wildwest", "cytoplasm": ("Bee", "clumps"), "sky": "Savanna"}
ORIGIN = {
    "maker": "a living Cape buffalo and the oxpeckers on it",
    "today": "a small creature eats another creature, and that is the end of it",
    "needs": "small creatures who eat a big one, a very little at a time, and keep it well",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
OXPECKER, HORN, HIDE = W.TEAMS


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


f_ = W.unit(at(0, 0.10, 1.0)); u_ = W.unit(Y - f_ * (Y @ f_)); s_ = np.cross(u_, f_)
C = at(0, -530, 330)


def head(w):
    P = curve([C + u_ * 150 - f_ * 120, C + u_ * 40 + f_ * 60, C - u_ * 110 + f_ * 190, C - u_ * 210 + f_ * 270, C - u_ * 270 + f_ * 290], 500, 1080, 30); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 250), (0.3, 230), (0.7, 168), (0.9, 190), (1, 160)], [(0, 170), (0.3, 170), (0.7, 130), (0.9, 128), (1, 90)], back=f_), n, 42, 24, lambda s, f, i, q: ("face", W.BLUE if i % 5 == 4 else HIDE))
    e = P[-1]; w.part = "muzzle"
    ball(w, e + f_ * 20, (s_, u_, f_), (196, 116, 112), 130, (40, 26, 36), lambda q, d: W.BLUE if q % 6 == 0 else HIDE, keep=lambda d: d[2] > -0.3)
    for m in (-1, 1):
        for q in range(12):                                                # nostrils
            t = q / 12 * math.tau; g = s_ * math.cos(t) * 1.15 + u_ * math.sin(t); w.part = "nostril"
            w.plate(hold(e + f_ * 134 + s_ * m * 84 + u_ * 18 + g * 40, 470, 1134), f_, W.unit(g), (24, 28, 24), OXPECKER)
        n_ = W.unit(f_ * 0.75 + s_ * m * 0.72); a_ = W.unit(np.cross(n_, u_)); b_ = np.cross(a_, n_); o = C + s_ * m * 212 + u_ * 10 + f_ * 172; w.part = "eye"
        w.plate(hold(o + n_ * 16, 470, 1130), n_, b_, (40, 32, 36), W.BLUE)
        for q in range(12):
            t = q / 12 * math.tau; g = a_ * math.cos(t) * 1.2 + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(o + n_ * 6 + g * 54, 470, 1130), n_, W.unit(g), (30, 34, 28), HORN)
        for j in range(9):                                                 # ears, hanging, with a fringe
            t = j / 8; g = W.unit(s_ * m * 0.92 - u_ * 0.36); p = C + s_ * m * 270 + u_ * 10 - f_ * 10 + g * (20 + 40 * j); wd = 150 * math.sin(math.pi * (0.16 + 0.8 * t)) ** 0.7
            for q in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(p + u_ * q * wd * 0.33 - f_ * 26 * (1 - q * q), 470, 1130), W.unit(f_ + u_ * q * 0.4), g, (wd * 0.32, 20, 37), W.BLUE if j % 3 == 1 and q == 0 else HIDE)
            w.part = "fringe"
            w.rod([hold(p - u_ * (wd * 0.55 + 26 * i) + f_ * 6 * i, 470, 1130) for i in range(3)], 18, 15, 24, HIDE)
        # one horn: thick as a tree where it meets the other, down past the ear, and up round the core
        Q = curve([C + s_ * m * 40 + u_ * 214 + f_ * 90, C + s_ * m * 270 + u_ * 210 + f_ * 60, at(m * 540, -470, 330), at(m * 790, -300, 270), at(m * 900, 10, 190), at(m * 820, 330, 130), at(m * 600, 590, 90), at(m * 380, 700, 90)], 500, 1070, 31); k = len(Q)
        r = [(0, 150), (0.12, 156), (0.3, 118), (0.6, 84), (0.85, 50), (1, 20)]
        skin(w, B.Body(B.path(Q), r, r, back=Z), k, 40, 26, lambda s, f, i, q: ("horn", W.BLUE if i % 4 == 3 and i < k * 0.75 or i > k - 4 else HORN))


def back(w):
    P = curve([C - f_ * 200 + u_ * 40, at(0, -640, -200), at(0, -560, -520), at(0, -330, -830)], 560, 1050, 36); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 230), (0.4, 330), (0.8, 330), (1, 220)], [(0, 170), (0.4, 230), (0.8, 220), (1, 160)], back=Y), n, 50, 16, lambda s, f, i, q: ("back", W.BLUE if i % 5 == 4 else HIDE))


def pecker(w, o, up, go, k):
    up = W.unit(up); f = W.unit(go - up * (go @ up)); s = np.cross(up, f); p = lambda x, y, z: o + (s * x + up * y + f * z) * k
    P = [p(0, 60, -120), p(0, 74, -20), p(0, 104, 64), p(0, 150, 104)]; Q = W.resample(np.array(B.bezier(P, 24)), 28 * k)
    skin(w, B.Body(B.path(list(Q)), [(0, 26 * k), (0.4, 64 * k), (0.8, 50 * k), (1, 40 * k)], [(0, 24 * k), (0.4, 58 * k), (0.8, 48 * k), (1, 40 * k)], back=up), len(Q), 30, 20, lambda s_a, f_a, i, q: ("bird", OXPECKER))
    c = p(0, 178, 122); w.part = "bird"
    ball(w, c, (s, up, f), (52 * k, 50 * k, 56 * k), 44, (28, 18, 28), OXPECKER)
    w.part = "bill"
    w.rod([c + f * (62 + 24 * j) * k - up * 6 * j * k for j in range(3)], 30 * k, 26 * k, 26 * k, lambda j, *_: W.BLUE if j == 2 else HORN, normal=up, taper=lambda t: 1.2 - 0.5 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m + f * 0.35); w.part = "bird eye"
        w.plate(c + n_ * 60 * k, n_, up, (27, 27, 27), W.BLUE)
        for j in range(4):
            w.part = "bird wing"
            w.rod([p(m * (62 - 5 * j), 108 - 17 * j, 20 - 14 * j) - f * 30 * i * k - up * 5 * i * k for i in range(6 - j // 2)], 26 * k + 2, 15, 28 * k, lambda i, *_: W.BLUE if i % 3 == 2 else OXPECKER, normal=n_)
        w.part = "bird leg"
        w.rod([p(m * 26, 26 - 22 * j, -4) for j in range(3)], 18, 18, 21 * k, HORN)
    for j in range(5):
        g = W.unit(-f - up * 0.10 + s * (j - 2) * 0.13); w.part = "bird tail"
        w.rod([p(0, 58, -124) + g * (18 + 30 * i) * k for i in range(6)], 24 * k, 14, 28 * k, lambda i, *_: W.BLUE if i == 5 else OXPECKER, normal=up)


def birds(w):
    pecker(w, at(-815, 160, 240), at(-0.7, 0.15, 0.85), at(0.1, 1, 0.1), 1.2)          # up a horn
    pecker(w, at(640, -330, 330), at(0.55, 0.8, 0.3), at(-0.6, 0.9, 0.3), 1.15)          # doing an ear
    pecker(w, at(-250, -640, 600), at(-0.9, 0.3, 0.4), at(0.2, -0.9, 0.5), 0.95)          # and a nostril
    pecker(w, at(790, 390, 170), at(0.8, 0.5, 0.45), at(-0.5, 1, 0.3), 1.2)
    pecker(w, at(-250, -290, 470) * 1.02, at(-0.3, 0.9, 0.35), at(1, 0.1, 0.25), 1.05)
    for q, (x, y, z) in enumerate(((-540, 740, 260), (290, 850, 330), (-80, 860, -240), (890, -40, 400))):  # and some who have only just heard
        o = at(x, y, z); f = W.unit(at(-0.6 * x, -500, 200 - z)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "bird"
        Q = [o - f * 100, o, o + f * 90, o + f * 130]; skin(w, B.Body(B.path(Q, 24), [(0, 24), (0.5, 66), (1, 44)], [(0, 24), (0.5, 60), (1, 44)], back=u), 8, 30, 20, lambda s_a, f_a, i, q_: ("bird", OXPECKER)); w.part = "bill"
        w.rod([o + f * (164 + 26 * j) for j in range(3)], 34, 28, 27, HORN)
        for m in (-1, 1):
            a = W.unit(s * m + u * 0.45)
            for j in range(8):
                b = o + f * (56 - 6 * j) + a * (56 + 31 * j); g = W.unit(-f + a * (0.1 + 0.16 * j)); w.part = "bird wing"
                w.rod([hold(b + g * (12 + 34 * i), 470, 1130) for i in range(4 + (j > 2) + (j > 5))], 30, 15, 32, lambda i, *_: W.BLUE if i == 3 else OXPECKER, normal=W.unit(np.cross(a, f)) * m)
        for j in range(5):
            g = W.unit(-f + s * (j - 2) * 0.24); w.part = "bird tail"
            w.rod([hold(o + g * (110 + 30 * i), 470, 1130) for i in range(4)], 28, 14, 28, lambda i, *_: W.BLUE if i == 3 else OXPECKER, normal=u)


def build(w):
    birds(w)
    head(w)
    back(w)
    B.first(w, "eye", "bird eye", "nostril", "eye ring", "bill", "bird", "bird wing", "bird tail", "bird leg", "muzzle", "horn", "ear", "face", "fringe", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, -420, 1120).tolist(), "target": at(0, -470, 300).tolist(), "fov": 104},
    "horn": {"pos": at(-1010, 360, 620).tolist(), "target": at(-700, 120, 220).tolist(), "fov": 96},
    "behind": {"pos": at(560, 560, -880).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gazelle", "Mass"), ("Dungbeetle", "Charge"), ("Egret", "Time"), ("Lion", "Space"))]
HIVES = []
