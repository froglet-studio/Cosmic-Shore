"""Seven bumblebees asleep in one big flower round the core, with their heads in and their backsides out.

They're all boys. They've not got anywhere to be.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beesasleep"
SEED = 1569
NAME = "They Could Not Be Bothered to Go Home"
DESCRIPTION = "He went out in July and he didn't go back. They don't, the boys, there's nothing for them to do there. He's got no basket on his legs and he's got no sting, he just goes from one flower to the next one all day and has a drink, and he looks for a girl, and it gets to about seven and it's getting cold, and he thinks, well, this one'll do. So he gets in. And there's somebody in there already, and he gets in next to him. They hold on with their feet. You can come out in the morning with a cup of tea and there's a row of small furry bottoms sticking out of the hollyhock with the dew on them. You can stroke one. He'll put a leg up. That's him saying not yet. He can't start until he's warm, he's got to shiver first. He'll be ten minutes. It's the only thing he's got on today, and he isn't late."
SUBJECT = "male bumblebees asleep inside a hollyhock flower in the early morning, drones roosting in flowers"
PARTS = {"nucleus": "Anyminutenow", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Daisychain", "spikes"), "sky": "Andhowdidthatmakeyoufeel"}
ORIGIN = {
    "maker": "living bumblebees, and a flower that stays open late",
    "today": "somebody who'll be ten minutes",
    "needs": "a hollyhock by a back door, at six in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUZZ, PETAL, BEE = W.TEAMS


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


def flower(w):                                                             # this one'll do
    for q in range(5):
        a0 = q / 5 * math.tau + 0.31
        for i in range(11):
            r = 470 + 58 * i; hw = 0.60 * math.sin(math.pi * min(1, 0.30 + 0.62 * i / 10)) ** 0.8 * (1.05 if i < 9 else 0.86); n = max(3, int(2 * hw * r / 66)); z = -330 + 0.00052 * (r - 470) ** 2 * 1.0
            for j in range(n):
                x = (j + 0.5) / n * 2 - 1; p = ring(a0 + x * hw, r, z + 26 * math.sin(9 * x + 0.5 * i) * i / 10 + 14 * (q % 2)); w.part = "petal"
                if np.linalg.norm(p) < 1108:
                    w.plate(p, W.unit(Z - ring(a0 + x * hw, 0.0011 * (r - 470))), ring(a0 + x * hw, 1), (2 * hw * r / n * 0.86, 12, 51), W.BLUE if j % 4 == 2 or i == 10 else PETAL)
    for q in range(40):                                                    # with the dew on them
        a = q * W.GOLDEN; r = 520 + 460 * ((q * 0.7549) % 1); p = ring(a, r, -262 + 0.00052 * (r - 470) ** 2); w.part = "dew"; ball(w, p, (X, Y, Z), (15, 15, 15), 8, (14, 10, 14), lambda i, d: W.BLUE)


def bee(w, a, r, z, k, q):
    f = W.unit(-ring(a + 0.18 * math.sin(3 * q), 1) * 0.86 - Z * 0.36); u = W.unit(Z - f * (Z @ f)); s = np.cross(u, f); c = ring(a, r, z)
    P = curve([c + f * k * 0.62, c + f * k * 0.1 + u * k * 0.06, c - f * k * 0.45 + u * k * 0.02, c - f * k * 0.80 - u * k * 0.12], 484, 1090, 15); tube_(w, P, [(0, k * 0.34), (0.25, k * 0.47), (0.42, k * 0.44), (0.7, k * 0.50), (1, k * 0.16)], "bee", k * 0.15, 13, lambda t, g, i, qq: FUZZ if 0.06 < t < 0.24 or 0.56 < t < 0.68 else W.BLUE if t > 0.86 else BEE, Z)
    h = c + f * k * 0.80 - u * k * 0.05; w.part = "beehead"; ball(w, hold(h, 480, 1100), (s, u, f), (k * 0.27, k * 0.25, k * 0.20), 44, (k * 0.14, 13, k * 0.14), lambda i, d: FUZZ if d[2] > 0.6 else BEE)
    for m in (-1, 1):
        V = [c + f * k * 0.14 + s * m * k * (0.36 + 0.02 * i) - f * k * 0.16 * i + u * k * (0.52 - 0.03 * i) for i in range(6)]; w.part = "wing"; w.rod(V, k * 0.20, 11, k * 0.14, W.BLUE, normal=W.unit(u + s * m * 0.5), taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, t * 0.8 + 0.1)))
        for j in range(3):                                                 # he'll put a leg up
            up = 1 if (q == 3 and m > 0 and j == 1) else 0; b = c + f * k * (0.36 - 0.30 * j) + s * m * k * 0.50 - u * k * 0.10; V = [b + s * m * k * 0.15 * i + (u * k * 0.24 * i if up else -u * k * 0.05 * i * i) - f * k * 0.05 * (j - 1) * i for i in range(4)]; w.part = "beeleg"; w.rod(V, k * 0.09, k * 0.08, k * 0.16, lambda i, *_: W.BLUE if i == 3 else BEE)
        w.part = "feeler"; w.rod([hold(h + s * m * k * (0.12 + 0.08 * i) + u * k * (0.22 + 0.10 * i), 480, 1100) for i in range(4)], 12, 12, k * 0.12, BEE)


def build(w):
    for q in range(7):
        bee(w, q / 7 * math.tau + 0.1, 740, 0, 250, q)
    flower(w)
    for i in range(150):                                                   # the middle of it
        a = i * W.GOLDEN; r = 430 + 90 * ((i * 0.7549) % 1); p = ring(a, r, -330 - 40 * ((i * 0.5698) % 1)); w.part = "pollen"; w.rod([p + (Z * 0.75 + ring(a, 0.5)) * 24 * j for j in range(3)], 19, 19, 24, lambda j, *_: W.BLUE if j == 2 and i % 3 == 0 else FUZZ)
    B.first(w, "beehead", "feeler", "wing", "bee", "beeleg", "dew", "pollen", "petal")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bees": {"pos": at(-520, -420, 820).tolist(), "target": at(-500, -420, 20).tolist(), "fov": 82},
    "bottoms": {"pos": at(960, 360, 420).tolist(), "target": at(640, 240, 0).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
