"""A raft of fire ants in a flood, seen from above, all holding on to each other, with the core in the middle where it's dry.

The raft is the ants.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fireantraft"
SEED = 1544
NAME = "Hold On to Somebody's Foot"
DESCRIPTION = "The river came up in the night. There's ten thousand of them and they lived under the ground, and they've got about two minutes, and nobody shouts. One of them takes hold of another one's foot. And that one takes hold of somebody's. They do it with their jaws and their hands and a sticky bit on the end of each leg, and it goes out and out like a plate, and it's a raft, and they've put the queen in the middle, and the babies underneath because the babies float. And off they go. They'll do that for three weeks. The ones at the bottom don't drown, they've got a bubble. And they swap. You can push it under with a stick and it comes up dry. And they go past the church, and they go over the football pitch, and they're looking for anything that sticks up. That's you. Don't stand there."
SUBJECT = "Fire ants making a raft of themselves in a flood."
PARTS = {"nucleus": "Clawmachine", "membrane": "Antcity", "cytoplasm": ("Antsforsupper", "even"), "sky": "Dandelions"}
ORIGIN = {
    "maker": "living fire ants, and a flood",
    "today": "ten thousand of somebody",
    "needs": "a flooded field in Texas",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, GRUB, ANT = W.TEAMS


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


def ant(w, c, f, k, q, tag="ant", col=None):
    s = np.cross(Z, f); C = ANT if col is None else col; w.part = tag
    ball(w, c - f * k * 0.62, (s, Z, f), (k * 0.33, k * 0.30, k * 0.42), 46, (k * 0.20, 14, k * 0.20), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.rod([c + f * k * (-0.12 + 0.14 * i) for i in range(4)], k * 0.24, k * 0.24, k * 0.14, lambda i, *_: W.BLUE if i == 0 else C)
    h = c + f * k * 0.62; ball(w, h, (s, Z, f), (k * 0.27, k * 0.22, k * 0.25), 28, (k * 0.18, 13, k * 0.18), lambda i, d: C)
    for m in (-1, 1):
        w.part = tag + "eye"; w.plate(h + s * m * k * 0.20 + Z * k * 0.18, W.unit(Z + s * m), f, (k * 0.10, 15, k * 0.10), W.BLUE); w.part = tag + "jaw"; w.rod([h + f * k * (0.26 + 0.09 * i) + s * m * k * (0.14 - 0.035 * i) for i in range(3)], k * 0.08, k * 0.09, k * 0.09, W.BLUE)
        w.part = tag + "horn"; V = [h + f * k * 0.20 + s * m * k * 0.15 + Z * k * 0.10, h + f * k * 0.36 + s * m * k * 0.36 + Z * k * 0.22, h + f * k * 0.62 + s * m * k * 0.42 + Z * k * 0.22]; w.rod(list(W.resample(np.array(V), k * 0.13)), k * 0.07, k * 0.07, k * 0.13, C)
        for j, (dx, reach) in enumerate(((0.55, 0.92), (0.05, 1.0), (-0.55, 0.95))):   # hold on to somebody's foot
            b0 = c + f * k * (0.16 - 0.10 * j) + s * m * k * 0.12; kn = c + f * k * (0.16 - 0.10 * j + 0.40 * dx) + s * m * k * 0.50 + Z * k * 0.34; ft = c + f * k * (0.10 + 1.0 * dx) + s * m * k * reach - Z * k * 0.05; V = list(W.resample(np.array([b0, kn, ft]), k * 0.17)); w.part = tag + "leg"
            if all(478 < np.linalg.norm(v) < 1110 for v in V):
                w.rod(V, k * 0.09, k * 0.09, k * 0.17, lambda i, *_: W.BLUE if i == len(V) - 1 else C)


def raft(w):
    for k, (r, n, size) in enumerate(((620, 8, 235), (880, 12, 225))):   # like a plate
        for q in range(n):
            a = (q + 0.5 * (k % 2)) / n * math.tau; tilt = 0.7 * math.sin(2.7 * q + 1.9 * k); c = ring(a, r + 13 * math.sin(3 * q), 20 - 40 * k); f = ring(a + (math.pi / 2 if (q + k) % 3 else -math.pi / 2) + tilt, 1); ant(w, c, f, size, q)
    for q in range(16):                                                    # the babies float
        a = (q + 0.5) / 16 * math.tau; c = ring(a, 680 + 170 * (q % 2), -130); f = ring(a + 0.8 + q, 1); w.part = "grub"; w.rod([c + f * 24 * i + Z * 5 * abs(i) for i in range(-3, 4)], 62, 58, 24, lambda i, *_: W.BLUE if i % 2 else GRUB, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, t + 0.1)))


def flood(w):
    for k in range(10):
        r = 470 + 64 * k; n = int(math.tau * r / 84)
        for i in range(n):
            a = (i + 0.31 * k) / n * math.tau; z = -270 - 0.04 * r + 17 * math.sin(6 * a + 0.9 * k); p = ring(a, r, z); w.part = "water"
            if np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(Z + ring(a + math.pi / 2, 0.20 * math.cos(6 * a + 0.9 * k))), ring(a + math.pi / 2, 1), (50, 11, math.tau * r / n * 0.88), W.BLUE if (i + 3 * k) % 9 == 0 else WATER)
    for q in range(20):                                                    # it's coming up dry
        a = q * W.GOLDEN; r = 560 + 420 * ((q * 0.7549) % 1); c = ring(a, r, -190); w.part = "bubble"; ball(w, c, (X, Y, Z), (27, 27, 27), 14, (22, 13, 22), lambda i, d: W.BLUE if i % 4 == 0 else WATER)
    a = 0.9; V = [ring(a + 0.012 * i, 1012 + 4 * i, -220 + 38 * i) for i in range(12)]; w.part = "stick"; w.rod([v for v in V if np.linalg.norm(v) < 1110], 36, 34, 38, lambda i, *_: W.BLUE if i % 4 == 3 else GRUB)   # anything that sticks up


def build(w):
    raft(w)
    flood(w)
    B.first(w, "anteye", "antjaw", "anthorn", "ant", "antleg", "stick", "grub", "bubble", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "close": {"pos": at(-520, -460, 760).tolist(), "target": at(-440, -400, 0).tolist(), "fov": 86},
    "low": {"pos": at(980, -160, 360).tolist(), "target": at(500, -60, -20).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crayfish", "Time"), ("Dragonfly", "Charge"), ("Egret", "Space"))]
HIVES = []
