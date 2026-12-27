"""Looking straight down on four falcon chicks on the ledge of a cathedral, with their mouths open, and the core in the middle of them.

It's a long way down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "peregrinechicks"
SEED = 1455
NAME = "Saint Peter Has Got Pigeon on Him"
DESCRIPTION = "They're on the cathedral, two hundred feet up, between a saint and a gutter. Somebody put them a tray up there with some gravel in it. They're four balls of white wool with enormous feet, and they've got the expression already. Their mother's the fastest thing there is, and she comes in with a pigeon, and pulls it up very small, and hands it round, she's surprisingly gentle about it, a bit each, and whoever's at the front moves to the back when it's full. There's a camera. There are eleven thousand people watching, in offices mostly, and there was a terrible afternoon when it rained. In five weeks they'll be stood on the edge, flapping, and she'll fly past with their dinner, quite slowly, and not stop."
SUBJECT = "Peregrine falcon chicks on a cathedral ledge."
PARTS = {"nucleus": "Birdhouses", "membrane": "Castlecut", "cytoplasm": ("Hatchery", "even"), "sky": "Lookout"}
ORIGIN = {
    "maker": "living peregrines, and a cathedral for them to be on",
    "today": "the fastest thing in the world, before",
    "needs": "a church with an open mouth on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOUTH, STONE, CHICK = W.TEAMS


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


def chick(w, a, k):
    """Wool, feet, and a noise."""
    c = ring(a, 765, -10); o = ring(a, 1); t = ring(a + math.pi / 2, 1); w.part = "wool"
    ball(w, c + o * 30, (t, o, Z), (205 * k, 170 * k, 150 * k), 520, (33, 16, 33), lambda i, d: W.BLUE if i % 12 == 0 else CHICK)
    h = c - o * 60 + Z * 215 * k; w.part = "head"; ball(w, h, (t, o, Z), (128 * k, 118 * k, 108 * k), 260, (28, 15, 28), lambda i, d: W.BLUE if i % 14 == 0 else CHICK)
    f = W.unit(Z * 0.80 - o * 0.60); u = W.unit(np.cross(t, f))
    if u @ Z < 0:
        u = -u
    for q in (-1, 1):                                                      # open
        d = W.unit(f + u * 0.62 * q)
        for i in range(6):
            for j in range(3):
                w.part = "beak"; w.plate(hold(h + d * (118 * k + 25 * i) + t * (j - 1) * (50 - 7 * i), 474, 1140), W.unit(np.cross(d, t)), d, (46 - 6.5 * i, 30, 24), W.BLUE if i == 5 else MOUTH)
    w.part = "throat"; w.plate(hold(h + f * 128 * k, 474, 1140), f, u, (100, 18, 84), W.BLUE)
    for m in (-1, 1):
        e = h + W.unit(t * m * 0.80 + f * 0.42 + u * 0.36) * 128 * k; w.part = "eye"; w.plate(hold(e, 474, 1140), W.unit(e - h), f, (42, 24, 42), STONE); w.plate(hold(e + W.unit(e - h) * 19, 474, 1140), W.unit(e - h), f, (18, 17, 18), W.BLUE)
        w.part = "wing"; w.rod([hold(c + t * m * (196 + 5 * i) * k + o * (90 - 34 * i) + Z * (90 - 6 * i), 474, 1120) for i in range(7)], 64, 24, 33, lambda i, *_: W.BLUE if i == 3 else CHICK, normal=t, taper=lambda s: 1.2 - 0.6 * s)
        for j in range(4):                                                 # they'll grow into these
            g = W.unit(-o + t * (j - 1.5) * 0.42); w.part = "foot"; w.rod([hold(c - o * 128 + t * m * 92 + g * (24 + 24 * i) - Z * 90, 474, 1120) for i in range(4)], 36, 26, 23, lambda i, *_: W.BLUE if i == 3 else MOUTH)


def ledge(w):
    for i in range(360):                                                   # gravel, as provided
        a = i * W.GOLDEN; r = 470 + 480 * ((i * 0.7549) % 1); w.part = "gravel"; w.plate(ring(a, r, -215 - 22 * ((i * 0.5698) % 1)), W.unit(Z + ring(2.1 * i, 0.3)), ring(1.7 * i, 1), (46, 10, 40), W.BLUE if i % 8 == 0 else STONE)
    for k in range(3):
        for i in range(44):                                                # the edge
            a = (i + 0.5 * (k % 2)) / 44 * math.tau; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.35; r = 985; w.part = "edge"; w.plate(ring(a, r, -190 + 72 * k), ring(a, 1), Z, (math.tau * r / 44 * 0.92, 14, 64), W.BLUE if i % 11 == 0 else STONE)
    for q in range(8):                                                     # buttresses, going down a long way
        a = (q + 0.5) / 8 * math.tau; w.part = "buttress"; w.rod([v for v in [ring(a, 880 - 26 * i, -280 - 46 * i) for i in range(16)] if np.linalg.norm(v) < 1110], 96, 12, 46, lambda i, *_: W.BLUE if i % 5 == 4 else STONE, normal=ring(a, 1))


def dinner(w):
    for q in range(16):                                                    # some of a pigeon
        a = q * 2.399; p = ring(a, 560 + 24 * (q % 5), -168); w.part = "feather"; w.rod([p + ring(1.9 * q, 1) * 22 * i + Z * 0.8 * i * i for i in range(7)], 34, 18, 22, lambda i, *_: W.BLUE if i == 3 else MOUTH, normal=Z, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(1, t + 0.1)))


def build(w):
    for q, k in enumerate((1.34, 1.25, 1.40, 1.20)):
        chick(w, 0.62 + q * math.pi / 2, k)
    ledge(w)
    dinner(w)
    B.first(w, "eye", "throat", "beak", "foot", "head", "wing", "wool", "feather", "edge", "gravel", "buttress")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "chick": {"pos": at(560, 120, 1060).tolist(), "target": at(560, 400, 180).tolist(), "fov": 78},
    "down": {"pos": at(0, -900, 620).tolist(), "target": at(0, 0, 0).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hobby", "Mass"), ("Swallow", "Time"), ("Kestrel", "Charge"), ("Moth", "Space"))]
HIVES = []
