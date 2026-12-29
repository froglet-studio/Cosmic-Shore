"""A goat flat on its back with four stiff legs in the air round the core, and an umbrella above it that has just gone up.

It'll be fine in a minute. It's always like this with umbrellas.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatfaint"
SEED = 1551
NAME = "Somebody Put Up an Umbrella"
DESCRIPTION = "It hasn't fainted. It's wide awake. It knows exactly what's going on. It's only that its legs have locked, all four of them, like an ironing board, and it was on the grass and now it's on the grass sideways, and then it's gone right over. It's still chewing. There's some people who don't get a fright so much as get stuck in one. He'd only come to the gate to look, and it was starting to spit. So he put his umbrella up and nine goats fell over. He's put it down again. He's said sorry. They get up one at a time, very stiff, like people getting off a coach, and nobody mentions it, and one of them comes over to see if he's got anything in his pocket. He has. It's a paper bag. He's thinking about how he's going to get it out without it making a noise."
SUBJECT = "myotonic fainting goat, Tennessee, myotonia congenita, legs stiffening when startled, umbrella opening"
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Heiscomingdown", "cytoplasm": ("Rain", "even"), "sky": "Masthead"}
ORIGIN = {
    "maker": "living goats, and an umbrella",
    "today": "somebody who'd only come to look",
    "needs": "a field in Tennessee, just starting to spit",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FIELD, BROLLY, GOAT = W.TEAMS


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


def goat(w):
    P = curve([at(-560, -640, 0), at(-300, -700, 0), at(0, -710, 0), at(300, -700, 0), at(520, -630, 20)], 640, 780, 21); tube_(w, P, [(0, 110), (0.2, 168), (0.6, 176), (0.9, 150), (1, 104)], "goat", 34, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BROLLY if (0.42 < t < 0.60) else GOAT, Y)
    N = curve([at(520, -640, 30), at(660, -600, 100), at(740, -520, 190)], 760, 1000, 21); w.part = "neck"; tube_(w, N, [(0, 104), (1, 84)], "neck", 28, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOAT, Z)
    c = at(770, -430, 280); f = W.unit(at(0.30, 0.55, 0.78)); u = at(0.86, -0.50, 0.02); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (98, 96, 122), 190, (28, 15, 28), lambda i, d: W.BLUE if i % 14 == 0 or abs(d[0]) < 0.18 and d[1] > 0.2 else GOAT)
    w.part = "muzzle"; w.rod([c + f * (108 + 20 * i) - u * (12 + 3 * i) for i in range(5)], 84, 76, 20, lambda i, *_: W.BLUE if i == 4 else GOAT, taper=lambda t: 1.15 - 0.35 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.80 + u * 0.30 + f * 0.48); w.part = "eye"; w.plate(c + o * 116, o, f, (46, 22, 50), BROLLY); w.plate(c + o * 138, o, f, (15, 17, 34), W.BLUE); w.part = "horn"; w.rod([v for v in [c + u * (92 + 22 * i) + s * m * (30 + 6 * i) - f * (14 + 3 * i * i) for i in range(6)] if np.linalg.norm(v) < 1150], 34, 32, 24, lambda i, *_: W.BLUE if i % 3 == 2 else BROLLY, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "ear"; w.rod([c + s * m * (92 + 22 * i) + u * (10 - 5 * i) - f * 24 for i in range(7)], 58, 18, 22, lambda i, *_: W.BLUE if i == 6 else GOAT, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
        for x0, x1 in ((330, 560), (-330, -560)):                          # like an ironing board
            A = [at(x0 + (x1 - x0) * min(1, i / 9), -570 + 40 * i, 120 * m + (150 * m) * min(1, i / 9)) for i in range(25)]; A = curve([a for a in A[::4]], 500, 900, 21); tube_(w, A, [(0, 96), (0.25, 58), (0.5, 52), (0.55, 60), (0.9, 40), (1, 46)], "leg", 26, 14, lambda t, f1, i, q: BROLLY if t > 0.92 else W.BLUE if i % 7 == 6 else GOAT, X)
    w.part = "tail"; w.rod([at(-620 - 22 * i, -600 + 18 * i, 0) for i in range(5)], 50, 36, 28, lambda i, *_: W.BLUE if i == 4 else GOAT)


def brolly(w):
    for k in range(8):                                                     # has just gone up
        for j in range(9):
            r = 90 + 88 * j; n = 1 + j
            for i in range(n):
                b = (k + (i + 0.5) / n) / 8 * math.tau; sag = 34 * math.sin(math.pi * (i + 0.5) / n) * j / 8; y = 985 - 0.00052 * r * r - sag * 0.9; p = at(r * math.cos(b), y, r * math.sin(b)); w.part = "brolly"
                if 500 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(at(0.0010 * r * math.cos(b), 1, 0.0010 * r * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (math.tau * r / 8 / n * 0.90, 14, 80), W.BLUE if j == 8 and i % 2 else BROLLY if k % 2 else FIELD)
        b = k / 8 * math.tau; w.part = "rib"; w.rod([v for v in [at((60 + 44 * i) * math.cos(b), 958 - 0.00052 * (60 + 44 * i) ** 2, (60 + 44 * i) * math.sin(b)) for i in range(18)] if np.linalg.norm(v) < 1112], 13, 13, 44, W.BLUE)
    w.part = "stick"; w.rod([at(0, 930 - 40 * i, 0) for i in range(11)], 26, 26, 40, lambda i, *_: W.BLUE if i % 4 == 3 else BROLLY)


def field(w):
    for i in range(360):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 360); p = at(r * math.cos(a) * 1.0, -925 + 0.0 * r, r * math.sin(a)); w.part = "field"; b = 2.3 * a
        if np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(at(0.35 * math.cos(b), 1, 0.35 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (28, 12, 60), W.BLUE if i % 8 == 0 else FIELD)


def build(w):
    goat(w)
    brolly(w)
    field(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "neck", "leg", "tail", "goat", "stick", "rib", "brolly", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, -120, 1020).tolist(), "target": at(660, -440, 200).tolist(), "fov": 80},
    "brolly": {"pos": at(-620, 300, 900).tolist(), "target": at(-80, 640, 0).tolist(), "fov": 98},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Swallow", "Charge"), ("Hare", "Space"))]
HIVES = []
