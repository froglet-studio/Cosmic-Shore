"""A whelk on top of the ball of eggs that it has just made, and the ball is round the core.

Sailors used to wash with these.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "whelk"
SEED = 1330
NAME = "You Can Wash With It"
DESCRIPTION = "You find them on the beach, dry, about the size of an orange and as light as nothing, and most people think it's a bit of old sponge. It is two thousand little purses stuck together, and each one had about a thousand eggs in it. The whelk took all night over it. Out of each purse about ten come out, and they're a good deal fatter than you would expect, because the other nine hundred and ninety were lunch. Sailors used to pick up the empty ones and wash with them. They are really quite good. Nobody told the whelk either."
SUBJECT = "A common whelk, Buccinum undatum, on its spongy ball of egg capsules, the sea wash ball sailors washed with."
PARTS = {"nucleus": "Behindtheears", "membrane": "Krakenattack", "cytoplasm": ("Tideline", "even"), "sky": "Everybodysball"}
ORIGIN = {
    "maker": "living whelks and somewhere flat to stick a ball down",
    "today": "a creature that builds the house for its young out of a thousand small ones",
    "needs": "something left behind by one creature that another one finds a use for",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PURSE, SHELL, FOOT = W.TEAMS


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


def purses(w):
    n = 330
    for q, d in enumerate(W.fibonacci(n)):                                 # each one a little cushion with a door in it
        o = at(*d); d = np.array(d)
        if o @ Y > 0.80 and q % 2:
            continue
        g = W.unit(np.cross(o, Y + 0.01 * X)); h = np.cross(o, g); r = 452 + 20 * math.sin(q * 1.9); a = 0.5 * math.sin(q * 2.3); g, h = g * math.cos(a) + h * math.sin(a), h * math.cos(a) - g * math.sin(a); open_ = q % 7 == 3; w.part = "purse"
        w.plate(o * r, W.unit(o + 0.22 * g * math.sin(q)), g, (54, 24, 40), PURSE)
        w.part = "door"
        w.plate(o * (r + 27), W.unit(o + 0.22 * g * math.sin(q)), g, (30, 20, 22), W.BLUE if not open_ else FOOT)
        if open_:                                                          # and out of some of them, somebody
            for i in range(4):
                w.part = "baby"
                w.plate(o * (r + 54 + 17 * i) + (g * math.cos(i * 1.5) + h * math.sin(i * 1.5)) * (17 - 4 * i), W.unit(o + 0.5 * g * math.cos(i * 1.5)), h, (33 - 7 * i, 15, 33 - 7 * i), SHELL if i % 2 else W.BLUE)


def whelk(w):
    ax = W.unit(at(0.80, 0.52, -0.16)); c0 = at(-90, 640, 90); e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)            # the shell, point up and away
    turns = 4.3; N = 170
    for i in range(N):
        t = i / (N - 1); a = 0.5 + turns * math.tau * t; R = 238 * (1 - t) ** 1.25 + 14; rr = R * 0.60 + 5; c = c0 + ax * (40 + 560 * t ** 0.86); m = max(5, int(math.pi * 1.25 * rr / 34))
        o = e1 * math.cos(a) + e2 * math.sin(a); g = W.unit(np.cross(ax, o) + ax * 0.08); L = turns * math.tau / N * (R + rr * 0.7)
        for q in range(m):
            th = -0.35 * math.pi + (q + 0.5) / m * 1.25 * math.pi - 0.28 * math.pi; n = o * math.cos(th) + ax * math.sin(th); w.part = "shell"
            p = c + o * R * 0.62 + n * rr
            if 480 < np.linalg.norm(p) < 1140 and L > 6:
                w.plate(p, n, g, (math.pi * 1.25 * rr / m * 0.90, 10, L * 0.88), W.BLUE if i % 8 == 0 or q in (1, m - 2) and i % 2 else SHELL)
    for i in range(24):                                                    # its foot, over the top of the ball
        for j in range(-5, 6):
            x = -300 + 25 * i; z = 34 * j; hw = 178 * math.sin(math.pi * min(1, (i + 2) / 25)) ** 0.5
            if abs(z) < hw:
                d = W.unit(at(x, 520, z + 60)); w.part = "foot"
                w.plate(d * (512 + 10 * math.sin(i * 0.8)), d, X, (32, 32, 23), W.BLUE if (i + j) % 6 == 0 else FOOT)
    P = curve([at(-190, 560, 100), at(-330, 600, 140), at(-440, 570, 170), at(-520, 480, 180)], 520, 1100, 26); k = len(P)
    skin(w, B.Body(B.path(P), [(0, 96), (0.5, 82), (1, 56)], [(0, 96), (0.5, 82), (1, 56)], back=Y), k, 30, 26, lambda s, f, i, q: ("neck", W.BLUE if (i + q) % 6 == 0 else FOOT))
    for m in (-1, 1):
        T = [P[-3] + Z * m * 46 + W.unit(at(-0.62, 0.66, 0.42 * m)) * (22 + 27 * i) - Y * 1.4 * i * i for i in range(8)]; w.part = "horn"
        w.rod([hold(v, 474, 1130) for v in T], 26, 26, 27, lambda i, *_: W.BLUE if i == 6 else FOOT, taper=lambda t: 1.2 - 0.5 * t)
        w.part = "eye"
        w.plate(hold(P[-3] + Z * m * 78 + at(-30, 66, 0), 474, 1130), W.unit(at(-0.3, 0.4, m)), Y, (24, 22, 24), PURSE)
    S = curve([at(-150, 660, 110), at(-260, 790, 120), at(-420, 880, 140), at(-600, 870, 150), at(-690, 800, 150)], 620, 1120, 27); w.part = "snorkel"
    skin(w, B.Body(B.path(S), [(0, 52), (1, 36)], [(0, 52), (1, 36)], back=Y), len(S), 27, 23, lambda s, f, i, q: ("snorkel", W.BLUE if i % 5 == 4 else FOOT))


def sea(w):
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 66 * i, 66 * j; p = at(x, -800 + 22 * math.sin(i * 0.5 + 0.6 * math.sin(j * 0.5)) + 0.00008 * (x * x + z * z), z)
            if np.linalg.norm(p) < 1115:
                w.part = "sand"
                w.plate(p, W.unit(at(-0.22 * math.cos(i * 0.5), 1, 0)), X, (59, 7, 59), W.BLUE if i % 4 == 0 else SHELL)
    for q in range(9):                                                     # some old dry ones, rolled about
        a = q * W.GOLDEN + 0.4; r = 420 + 340 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -700, r * math.sin(a)); w.part = "dry"
        ball(w, c, (X, Y, Z), (62, 56, 62), 30, (30, 24, 24), lambda i, d: W.BLUE if i % 4 == 0 else PURSE)


def build(w):
    whelk(w)
    purses(w)
    sea(w)
    B.first(w, "eye", "horn", "neck", "snorkel", "foot", "shell", "baby", "purse", "door", "dry", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 700, 760).tolist(), "target": at(-260, 600, 130).tolist(), "fov": 84},
    "purses": {"pos": at(420, -160, 1000).tolist(), "target": at(150, -60, 300).tolist(), "fov": 66},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Krill", "Charge"), ("Minnow", "Space"))]
HIVES = []
