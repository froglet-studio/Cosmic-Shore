"""A blue-ringed octopus holding the core, with every one of its rings switched on.

They are not usually on. It has asked you once already.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bluering"
SEED = 1285
NAME = "It Did Ask You Nicely"
DESCRIPTION = "It would fit in an egg cup. It lives in a rock pool under a stone, and most of the time it's the colour of the stone. It doesn't want any trouble. But if you go on poking about, sixty blue rings come up all over it, and get brighter, and start to flash, and that is the only warning there is. It has got enough in it for twenty-six people. It would much rather that you put the stone back."
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Hehasgotoff", "cytoplasm": ("Inkcloud", "even"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living blue-ringed octopus at the bottom of a rock pool",
    "today": "a creature that warns you with light before it does anything",
    "needs": "a hunter as small as an egg that nobody touches",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, STONE, SKIN = W.TEAMS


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


def halo(w, p, o, r, tag="ring"):
    """One ring, standing a little off the skin, with a dark spot in it."""
    a_ = W.unit(np.cross(o, Y + X * 0.13)); b_ = np.cross(o, a_); k = max(7, int(math.tau * r / 25)); w.part = tag
    for q in range(k):
        t = q / k * math.tau; e = a_ * math.cos(t) + b_ * math.sin(t)
        w.plate(hold(p + o * 26 + e * r, 440, 1145), o, np.cross(o, e), (17, 30, math.tau * r / k * 0.92), W.BLUE)
    w.part = "spot"
    w.plate(hold(p + o * 20, 440, 1145), o, a_, (r * 0.95, 22, r * 0.95), STONE)


def octopus(w):
    c = at(40, 650, 150); f = W.unit(at(0.04, -0.34, 0.94)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    M = curve([c - f * 20, at(150, 830, -60), at(330, 860, -260), at(480, 760, -460)], 640, 1000, 28); n = len(M)      # the bag that it keeps everything in
    b = B.Body(B.path(M), [(0, 150), (0.45, 215), (0.85, 150), (1, 70)], [(0, 140), (0.45, 190), (0.85, 130), (1, 60)], back=Y)
    skin(w, b, n, 40, 19, lambda s_, f_, i, q: ("bag", POOL if (i * 5 + q * 3) % 17 == 0 else SKIN))
    for q in range(15):
        s_ = 0.16 + 0.75 * ((q * 0.7549) % 1); f_ = q * 2.39996; p, o = b.at(s_, f_, 14), b.out(s_, f_)
        halo(w, p, o, 46 + 10 * (q % 3))
    w.part = "head"
    ball(w, c, (s, u, f), (176, 140, 140), 260, (39, 24, 39), lambda q, d: SKIN)
    for m in (-1, 1):                                                      # eyes on two bumps
        e = c + s * m * 128 + u * 96 + f * 50; n_ = W.unit(s * m * 0.42 + f * 0.88 + u * 0.14); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "bump"
        ball(w, e, (a_, b_, n_), (76, 70, 66), 60, (32, 22, 32), lambda q, d: SKIN)
        w.part = "eye"
        for i in range(-2, 3):
            w.plate(hold(e + n_ * 74 + a_ * 23 * i - b_ * 0.0, 474, 1145), n_, a_, (22, 26, 26 - 5 * abs(i)), STONE)
        for q in range(12):
            t = q / 12 * math.tau; w.part = "lid"
            w.plate(hold(e + n_ * 68 + (a_ * math.cos(t) * 1.25 + b_ * math.sin(t) * 0.75) * 58, 474, 1145), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (18, 28, 30), POOL)
    arms = (((480, 620, 220), (800, 430, 190), (990, 600, 90), (900, 770, 40), (770, 690, 60)),
            ((560, 380, 300), (690, 70, 330), (860, -190, 290), (1040, -20, 150), (950, 130, 110), (840, 50, 150)),
            ((520, 300, 60), (600, -110, 40), (500, -470, 110), (680, -720, 200), (870, -600, 200), (790, -450, 200)),
            ((420, 420, -260), (560, 0, -380), (420, -420, -300), (130, -640, -80), (-90, -610, 170), (-70, -500, 300)))
    for m, k_ in [(m, k_) for k_ in range(4) for m in (-1, 1)]:            # eight arms, and all but two of them loose
        C = [c + s * m * (60 + 24 * k_) - u * 90 + Z * (40 - 34 * k_)] + [at(m * x, y - 30 * (m > 0), z) for x, y, z in arms[k_]]
        A = curve(C, 500, 1070, 35); k = len(A)
        ba = B.Body(B.path(A), [(0, 86), (0.5, 62), (1, 20)], [(0, 80), (0.5, 58), (1, 20)], back=W.unit(at(0.3 * m, 0.2, 1)))
        skin(w, ba, k, 38, 19, lambda s_, f_, i, q: ("arm", SKIN))
        for j in range(8):
            s_ = 0.08 + 0.105 * j; f_ = (0.5 if j % 2 else -0.5) + 0.3 * k_; halo(w, ba.at(s_, f_, 8), ba.out(s_, f_), 50 - 3.0 * j)
        for i in range(2, k - 1, 1):                                       # two rows of suckers inside
            for d in (-0.35, 0.35):
                s_ = i / (k - 1); w.part = "sucker"
                w.plate(hold(ba.at(s_, math.pi + d, 22), 428, 1140), ba.out(s_, math.pi + d), W.unit(A[i] - A[i - 1]), (17 - 6 * s_, 24, 17 - 6 * s_), POOL)


def pool(w):
    """The pool, with its stones and its weed, and the one that somebody has turned over."""
    for q in range(26):
        a = q * 2.39996; R = 560 + 420 * ((q * 0.7549) % 1); y = -math.sqrt(max(0, 1010 ** 2 - R * R)) * 0.98; c = at(R * math.cos(a), min(-420, y), R * math.sin(a)); r = 96 + 60 * ((q * 0.5698) % 1)
        if np.linalg.norm(c) + r * 0.9 > 1100:
            c = c * ((1090 - r * 0.9) / np.linalg.norm(c))
        w.part = "stone"
        ball(w, c, (W.unit(at(math.cos(q), 0.2, math.sin(q))), Y, W.unit(np.cross(at(math.cos(q), 0.2, math.sin(q)), Y))), (r * 1.2, r * 0.62, r), int(r * r / 230), (60, 22, 60), lambda i, d: W.BLUE if i % 9 == 0 else STONE)
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.40:
            continue
        w.part = "floor"
        w.plate(d * 1146, -d, W.unit(np.cross(d, Z)), (58, 16, 58), W.BLUE if q % 7 == 0 else POOL)
    for q in range(22):                                                    # weed
        a = q * 0.79 + 0.3; e = at(math.cos(a), 0, math.sin(a)); R = 900
        if e @ Z > 0.62:
            continue
        w.part = "weed"; L = 13 + (q * 5) % 9
        w.rod([hold(e * (R - 6 * j) + Y * (-560 + 31 * j) + np.cross(Y, e) * 46 * math.sin(0.42 * j + q), 640, 1135) for j in range(L)], 40, 16, 31, lambda j, *_: W.BLUE if j % 5 == 4 else POOL, normal=e, taper=lambda t: 1.1 - 0.6 * t)


def build(w):
    octopus(w)
    pool(w)
    B.first(w, "eye", "lid", "ring", "spot", "bump", "head", "sucker", "arm", "bag", "stone", "weed", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 740, 1080).tolist(), "target": at(40, 640, 200).tolist(), "fov": 88},
    "arms": {"pos": at(720, -380, 900).tolist(), "target": at(200, -300, 120).tolist(), "fov": 104},
    "behind": {"pos": at(420, 620, -900).tolist(), "target": at(100, 200, -100).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Tadpole", "Space"))]
HIVES = []
