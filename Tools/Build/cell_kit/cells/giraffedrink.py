"""A giraffe having a drink, with its front legs so far apart that the core fits between them.

It does this every few days. It thinks about it first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giraffedrink"
SEED = 1490
NAME = "It Has to Think About It First"
DESCRIPTION = "It's fifteen feet tall and the water's on the floor. It stands there and has a good look round, for ten minutes, for twenty minutes, because once it's down there it isn't getting up quickly. Then it moves one foot out a bit. Then the other one. A bit more. It's like somebody trying to get in under a gate with their best clothes on. And the neck comes down, and it isn't long enough, it's the longest neck there is and it doesn't reach the floor, so out go the feet again. And then it's got it. It gets about five seconds. It comes up all at once with the water going off it in a big curl, and it stands there swallowing, and you can see it go up. Then it does the whole thing again. There's a zebra next to it that just bent down."
SUBJECT = "A giraffe drinking at a waterhole with its front legs splayed."
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Twobytwo", "cytoplasm": ("Puddle", "even"), "sky": "Loweryet"}
ORIGIN = {
    "maker": "living giraffes, and a pool a long way down",
    "today": "somebody tall who's thirsty",
    "needs": "a waterhole that you've got to get down to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, PATCH, GIRAFFE = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def giraffe(w):
    look = lambda t, f, i, q: W.BLUE if i % 9 == 8 else PATCH if (i % 4 != 3 and (q + (i // 4) * 2) % 5 not in (0, 1)) else GIRAFFE
    for m in (-1, 1):                                                      # a bit more
        L = curve([at(130 * m, 730, 150), at(400 * m, 480, 150), at(640 * m, 60, 160), at(740 * m, -260, 170), at(850 * m, -620, 180)], 500, 1090, 22); tube_(w, L, [(0, 128), (0.35, 84), (0.55, 74), (0.7, 48), (1, 46)], "foreleg", 27, 14, look, Z); w.part = "hoof"; ball(w, L[-1] + at(8 * m, -18, 12), (X, Y, Z), (60, 38, 62), 40, (28, 18, 28), lambda i, d: W.BLUE)
        H = curve([at(150 * m, 640, -480), at(250 * m, 300, -560), at(250 * m, -60, -600), at(230 * m, -400, -590), at(230 * m, -720, -560)], 500, 1090, 22); tube_(w, H, [(0, 130), (0.4, 80), (1, 48)], "hindleg", 28, 14, look, Z)
    B_ = curve([at(0, 690, 200), at(0, 780, 0), at(0, 780, -260), at(0, 680, -500)], 640, 860, 24); tube_(w, B_, [(0, 150), (0.4, 212), (0.8, 190), (1, 120)], "body", 36, 15, look, Y)
    N = curve([at(0, 720, 260), at(190, 610, 400), at(420, 330, 470), at(530, -20, 470), at(500, -330, 460), at(400, -520, 460)], 560, 860, 22); tube_(w, N, [(0, 142), (0.3, 104), (0.7, 74), (1, 62)], "neck", 27, 14, look, Z)
    for i in range(1, len(N) - 1):                                         # hair
        p = N[i]; g = W.unit(N[i + 1] - N[i - 1]); o = W.unit(at(p @ X, p @ Y, 0)); o = W.unit(o - g * (o @ g)); k = 142 - 80 * min(1, i / len(N) * 1.4); w.part = "mane"; w.rod([p + o * (k + 14 + 20 * j) for j in range(2)], 19, 15, 20, W.BLUE if i % 3 == 0 else PATCH, normal=Z)
    c = at(350, -590, 470); f = W.unit(at(-0.62, -0.74, 0.18)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); u, s = (u, s) if u @ Z > 0 else (-u, -s); s = np.cross(u, f); w.part = "head"; tube_(w, [c + f * (24 * i - 60) for i in range(10)], [(0, 74), (0.3, 96), (0.65, 62), (1, 50)], "head", 26, 14, lambda t, f1, i, q: W.BLUE if i == 7 else GIRAFFE, u)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + s * m * 84 + u * 62 + f * 0, 484, 1140), W.unit(u + s * m), f, (32, 26, 38), W.BLUE); w.part = "ossicone"; w.rod([hold(c - f * (74 + 20 * i) + s * m * 38 + u * (66 + 12 * i), 484, 1140) for i in range(4)], 28, 28, 20, lambda i, *_: W.BLUE if i == 3 else GIRAFFE); w.part = "ear"; w.rod([hold(c - f * (40 + 6 * i) + s * m * (90 + 21 * i) + u * 30, 484, 1140) for i in range(5)], 38, 18, 21, lambda i, *_: W.BLUE if i == 2 else GIRAFFE, normal=u, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t))
    w.part = "tail"; w.rod([v for v in [at(0, 660 - 26 * i, -640 - 6 * i) for i in range(18)]], 22, 22, 26, lambda i, *_: W.BLUE if i > 14 else GIRAFFE)


def pool(w):
    for k in range(15):                                                    # rings, from where it is
        r = 40 + 64 * k; n = max(6, int(math.tau * r / 62))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(200 + r * math.cos(a), -800 + 10 * math.sin(1.6 * k), 420 + r * math.sin(a)); w.part = "water"
            if np.linalg.norm(p) < 1096 and p @ Z > -200:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.9, 13, 56), W.BLUE if k % 4 == 0 else WATER)
    for i in range(-10, 11):
        for j in range(12):
            p = at(82 * i + 40 * (j % 2), -790 + 14 * math.sin(2 * i + 3 * j), -270 - 80 * j); w.part = "bank"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (75, 18, 73), W.BLUE if (i + 2 * j) % 8 == 0 else PATCH)


def build(w):
    giraffe(w)
    pool(w)
    B.first(w, "eye", "ossicone", "ear", "hoof", "head", "neck", "mane", "body", "foreleg", "hindleg", "tail", "water", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "drink": {"pos": at(620, -420, 1080).tolist(), "target": at(330, -560, 450).tolist(), "fov": 80},
    "up": {"pos": at(420, 760, 1000).tolist(), "target": at(150, 500, 250).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Egret", "Time"), ("Dragonfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
