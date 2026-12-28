"""Looking up into a big leaf that's been folded into a tent, with eight small white bats asleep in a ring round the core.

They bit it along the middle until it gave in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tentbats"
SEED = 1473
NAME = "It Is Only for a Few Weeks"
DESCRIPTION = "You could walk past it every day. It's a leaf, it's drooping a bit. It's had somebody along the middle of it, chewing, in a line, just enough so that the sides come down, and it took them most of a night. If you get under it and look up then there's eight cotton wool balls. They're about as big as a plum each. They're white, and they've got yellow ears and a yellow nose, like something you'd win. The sun comes through the leaf and it turns them all green, so there's nothing there. The rain goes down the outside. If a snake gets on to the stalk the whole house shakes, that's the doorbell. In a few weeks it goes brown and they'll need another. They've got one they like the look of."
SUBJECT = "Honduran white bats roosting under a leaf tent."
PARTS = {"nucleus": "Vampire", "membrane": "Roundandup", "cytoplasm": ("Downpour", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "living white bats, and leaves big enough for a family",
    "today": "a house made by nibbling",
    "needs": "a green room with eight people asleep on the ceiling",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NOSE, LEAF, BAT = W.TEAMS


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


def bat(w, a, k):
    c = ring(a, 720, 40); o = ring(a, 1); t = ring(a + math.pi / 2, 1); w.part = "fluff"
    ball(w, c, (t, o, Z), (150 * k, 140 * k, 128 * k), 260, (32, 18, 32), lambda i, d: W.BLUE if i % 13 == 0 else BAT)
    for m in (-1, 1):                                                      # arms, put away
        w.part = "wing"; V = [c + t * m * (150 - 14 * i) * k + o * (100 - 38 * i) * k + Z * (54 + 20 * math.sin(math.pi * i / 6)) for i in range(7)]; w.rod([hold(v, 480, 1120) for v in V], 40, 26, 38, lambda i, *_: W.BLUE if i == 6 else NOSE, normal=t)
    h = c - o * 96 * k + Z * 120 * k; f = W.unit(Z * 0.86 - o * 0.5); u = W.unit(np.cross(t, f)); u = u if u @ o > 0 else -u; w.part = "head"; ball(w, h, (t, u, f), (86 * k, 80 * k, 80 * k), 110, (27, 16, 27), lambda i, d: BAT)
    for m in (-1, 1):
        w.part = "ear"
        for i in range(5):
            w.plate(hold(h + t * m * (66 + 13 * i) * k + u * (40 + 17 * i) * k + f * 34, 480, 1130), f, W.unit(u + t * m * 0.7), ((74 - 12 * i) * k, 18, 20), W.BLUE if i == 3 else NOSE)
        w.part = "eye"; w.rod([h + t * (m * 40 + 9 * i) * k + u * (10 - 2 * i * i) + f * 92 * k for i in (-1, 0, 1)], 13, 16, 10, W.BLUE, normal=f)
    for i in range(4):                                                     # it's called a nose leaf. it would be
        w.part = "nose"; w.plate(h - u * (24 - 15 * i) * k + f * (98 + 2 * i) * k, f, u, ((44 - 10 * i) * k, 26, 16), NOSE)


def leaf(w):
    for j in range(-17, 18):                                               # the ridge runs up and down, and the sides come toward you
        y = 58 * j
        for i in range(-13, 14):
            s = 62 * (i + 0.5 * (j % 2)); half = 860 * math.sqrt(max(0, 1 - (y / 1060) ** 2)); fold = abs(s) / 860; p = at(s * (1 - 0.22 * fold), y - 0.25 * abs(s) * 0.4, -330 + 560 * fold ** 1.6 + 14 * math.sin(0.02 * y))
            if abs(s) > half or not 490 < np.linalg.norm(p) < 1108:
                continue
            chew = abs(s) < 60 and j % 2; vein = (j + abs(i)) % 6 == 0; w.part = "leaf"
            if not chew:
                w.plate(p, W.unit(Z - X * math.copysign(0.75 * fold ** 0.6, s)), W.unit(Y), (57, 13, 52), W.BLUE if vein else LEAF)
    w.part = "rib"; w.rod([v for v in [at(0, 40 * i, -520 + 0.05 * abs(40 * i)) for i in range(-24, 25)] if 500 < np.linalg.norm(v) < 1110], 46, 34, 40, lambda i, *_: W.BLUE if i % 6 == 5 else LEAF, normal=Z)


def build(w):
    for q in range(8):
        bat(w, (q + 0.5) / 8 * math.tau, 1.22 + 0.10 * math.sin(2.3 * q))
    leaf(w)
    B.first(w, "eye", "nose", "ear", "head", "wing", "fluff", "rib", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bat": {"pos": at(360, 520, 1080).tolist(), "target": at(560, 320, 100).tolist(), "fov": 70},
    "low": {"pos": at(0, -1050, 420).tolist(), "target": at(0, -200, 0).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("TreeFrog", "Charge"), ("Macaw", "Space"))]
HIVES = []
