"""A big red kangaroo lying on its side round the core with its head on its hand.

It's forty-four degrees. It isn't getting up for you.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kangaroolie"
SEED = 1496
NAME = "It Is Much Too Hot to Get Up"
DESCRIPTION = "They jump. Everybody knows that, it's on the coins and the aeroplanes, thirty feet at a go. You've come nine thousand miles to have a look at it. And there's one under a tree, and it's lying on its side with its head propped on its hand and one leg up, like somebody's uncle at the beach. It's got muscles. It's scratching its stomach. It looks at you, and then it looks a bit to one side of you. It's been licking its arms, it's dug a hole down to where it's cool and got its hip in it, and it's going to be there till about six. There's nineteen of them, there's one under every tree there is, and they're all doing that. There's a fly on its nose. It'll move when the shade does. It's about a foot an hour. It doesn't get up for that either."
SUBJECT = "A red kangaroo lying down on its side in the shade."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Plains", "cytoplasm": ("Drought", "even"), "sky": "Hewastoldawallaby"}
ORIGIN = {
    "maker": "living kangaroos, and one tree's worth of shade",
    "today": "somebody very strong with nothing on till six",
    "needs": "the shade under the only tree",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, DUST, ROO = W.TEAMS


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


def roo(w):
    P = curve([at(560, -330, 0), at(300, -600, 20), at(-60, -680, 20), at(-400, -580, 20), at(-640, -310, 20), at(-740, -20, 30)], 660, 820, 22); tube_(w, P, [(0, 214), (0.25, 218), (0.6, 176), (0.85, 128), (1, 84)], "roo", 36, 5, lambda t, f, i, q: W.BLUE if i % 7 == 6 else PALE if math.cos(f) > 0.62 and t > 0.1 else ROO, W.unit(at(0.0, 0.7, 0.7)))
    N = curve([at(-740, -20, 30), at(-800, 180, 40), at(-770, 360, 70)], 700, 900, 20); tube_(w, N, [(0, 86), (1, 70)], "neck", 26, 9, lambda t, f, i, q: W.BLUE if i % 5 == 4 else ROO, Z)
    c = at(-720, 440, 110); f = W.unit(at(0.66, -0.12, 0.74)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (102, 104, 124), 210, (28, 15, 28), lambda i, d: ROO); tube_(w, [c + f * (92 + 21 * i) - u * (18 + 2 * i) for i in range(8)], [(0, 76), (0.6, 60), (1, 46)], "muzzle", 24, 22, lambda t, f1, i, q: W.BLUE if i == 6 else PALE, u); w.part = "nose"; w.plate(hold(c + f * 258 - u * 22, 484, 1150), f, u, (44, 26, 32), W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.76 + u * 0.36 + f * 0.52) * 116; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 26), PALE); w.plate(hold(e + W.unit(e - c) * 19 - u * 3, 484, 1150), W.unit(e - c), u, (24, 16, 14), W.BLUE); g = W.unit(u + s * m * 0.42 - f * 0.1)
        for i in range(11):                                                # ears, one's listening
            wd = 78 * math.sin(math.pi * min(1, 0.22 + 0.74 * i / 10)) ** 0.8
            for j in (-1, 0, 1):
                v = c + s * m * 58 + u * 84 + g * 22 * i + s * j * wd * 0.34; w.part = "ear"
                if np.linalg.norm(v) < 1140:
                    w.plate(v, f, g, (wd * 0.31, 30, 20), PALE if j == 0 else ROO)
    A = curve([at(-640, -120, 130), at(-880, -330, 200), at(-960, -420, 210), at(-900, -120, 210), at(-810, 220, 190), at(-770, 330, 180)], 600, 1090, 20); w.part = "arm"; w.rod(list(A), 70, 60, 20, lambda i, *_: W.BLUE if i % 6 == 5 else ROO)      # head on its hand
    G = curve([at(-580, -220, 170), at(-420, -340, 330), at(-180, -520, 360), at(20, -560, 330)], 540, 760, 20); w.part = "arm"; w.rod(list(G), 66, 56, 20, lambda i, *_: W.BLUE if i % 6 == 5 else PALE)                                                # and scratching
    for j in range(4):
        w.part = "claw"; w.rod([hold(G[-1] + at(20 + 17 * i, (j - 1.5) * 26, 10), 484, 1100) for i in range(3)], 18, 18, 17, W.BLUE)
    for z, K in ((150, [(560, -300), (820, 60), (850, 260), (660, 480), (560, 700)]), (-150, [(560, -330), (840, -180), (940, -330), (860, -560), (640, -760)])):
        L = curve([at(a, b, z * (1 + 0.1 * i)) for i, (a, b) in enumerate(K)], 520, 1070, 21); tube_(w, L, [(0, 170), (0.3, 122), (0.5, 62), (0.62, 58), (1, 46)], "leg", 29, 5, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else PALE if t > 0.86 else ROO, Z)
    T = curve([at(700, -400, -60), at(800, -620, -300), at(520, -780, -500), at(60, -800, -640), at(-360, -720, -680)], 700, 1060, 22); tube_(w, T, [(0, 118), (0.5, 78), (1, 36)], "tail", 28, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else ROO, Y)


def shade(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 52 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -930 + 0.00004 * r * r, z); w.part = "dust"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.12), at(math.cos(a), 0, math.sin(a)), (72, 9, 66), W.BLUE if r < 330 and i % 2 else DUST)
    T = curve([at(260, -900, -420), at(330, -500, -560), at(240, -60, -660), at(300, 360, -620), at(160, 700, -480)], 620, 1000, 26); w.part = "trunk"; w.rod(list(T), 66, 60, 26, lambda i, *_: W.BLUE if i % 6 == 5 else DUST, taper=lambda t: 1.2 - 0.4 * t)
    for q in range(230):                                                   # one tree's worth
        a = q * W.GOLDEN; r = 44 * math.sqrt(q); x, z = r * math.cos(a), r * math.sin(a) - 80; y = 960 - 0.00055 * r * r + 40 * math.sin(5 * q); p = at(x, y, z); w.part = "leaf"
        if 700 < np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(Y * 0.7 + at(math.sin(q), 0, math.cos(2 * q)) * 0.6), at(math.cos(3 * q), 0.2, math.sin(3 * q)), (28, 10, 70), W.BLUE if q % 8 == 0 else DUST)


def build(w):
    roo(w)
    shade(w)
    B.first(w, "eye", "nose", "ear", "muzzle", "claw", "head", "arm", "neck", "roo", "leg", "tail", "trunk", "leaf", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-360, 560, 1120).tolist(), "target": at(-640, 360, 150).tolist(), "fov": 76},
    "hand": {"pos": at(60, -300, 1140).tolist(), "target": at(-160, -480, 320).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Bee", "Time"), ("Gecko", "Charge"), ("Jerboa", "Space"))]
HIVES = []
