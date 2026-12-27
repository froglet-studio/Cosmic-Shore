"""Looking along at fourteen long-tailed tits asleep in a ring round the core with their tails out.

Somebody has found a round branch.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "titring"
SEED = 1431
NAME = "Nobody Has to Be on the End"
DESCRIPTION = "Each one weighs the same as two sheets of paper, and it's four below. So they sit in a row on a twig, all pushed up together, like a string of small dumplings with sticks in. It's the ones on the end who get cold. So all night the end one gets up and flies over everybody and shoves in at the middle, and then there's a new end one, and it goes on like that until it's light and nobody's had any sleep. But look at this. It's a hoop. It's got no end. They can't believe it. The one who found it has been told how clever she is by thirteen people. They're all brothers and aunts, and if one's nest falls down it goes and helps with somebody else's. That's a feather. It took two thousand of those."
SUBJECT = "Long-tailed tits (bushtits) roosting huddled in a ring on a branch."
PARTS = {"nucleus": "Birdhouses", "membrane": "Plumage", "cytoplasm": ("Snowday", "even"), "sky": "Snowfirs"}
ORIGIN = {
    "maker": "living long-tailed tits, a whole family of them",
    "today": "a row with no ends, so that everybody's in the middle",
    "needs": "a cold wood with one warm hoop in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOWN, NIGHT, ROSE = W.TEAMS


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


def tit(w, a, k, q):
    """A round ball of fluff, face to you, with a tail that goes straight out."""
    o = ring(a, 1); t = ring(a + math.pi / 2, 1); c = o * 665 + Z * (100 + 12 * math.sin(3 * q)); w.part = "tit"
    for i, d in enumerate(W.fibonacci(92)):
        p = c + t * d[0] * 98 * k + o * d[1] * 106 * k + Z * d[2] * 96 * k; w.plate(hold(p, 474, 1125), W.unit(t * d[0] + o * d[1] + Z * d[2]), W.unit(np.cross(t * d[0] + o * d[1] + Z * d[2], at(0.3, 0.4, 0.85))), (36 * k, 17, 36 * k), W.BLUE if i % 13 == 0 else ROSE)
    h = c - o * 62 * k + Z * 74 * k; tl = 0.35 * math.sin(2.3 * q); u = W.unit(-o + t * tl); s = np.cross(u, Z); w.part = "head"
    for i, d in enumerate(W.fibonacci(62)):
        if d[2] > -0.3:
            p = h + (s * d[0] + u * d[1]) * 66 * k + Z * d[2] * 56 * k; w.plate(hold(p, 474, 1130), W.unit(s * d[0] + u * d[1] + Z * d[2]), u if abs(d[1]) < 0.9 else s, (27 * k, 16, 27 * k), DOWN)
    for m in (-1, 1):                                                      # a dark stripe over each eye
        w.part = "stripe"; w.rod([hold(h + s * m * (34 - 2 * i) * k + u * (30 - 17 * i) * k * -1 + Z * (62 - 1.5 * (i - 2) ** 2) * k, 474, 1135) for i in range(5)], 22, 26, 22, NIGHT, normal=Z)
    for m in (-1, 1):                                                      # asleep, nearly all of them
        e = h + s * m * 30 * k + Z * 84 * k + u * 4; w.part = "eye"
        if q == 6:
            w.plate(hold(e, 474, 1135), Z, u, (27, 20, 27), ROSE)
        else:
            w.rod([hold(e + s * 14 * i - u * 3 * i * i, 474, 1135) for i in range(-1, 2)], 13, 20, 14, ROSE)
    w.part = "beak"; w.rod([hold(h + Z * (66 + 13 * i) * k - u * (12 + 4 * i), 474, 1135) for i in range(2)], 26, 18, 13, NIGHT)
    L = 10 + (q * 5) % 3; w.part = "tail"
    for m in (-1, 0, 1):
        w.rod([hold(c + o * (112 * k + 22 * i) + t * (m * (13 + 1.2 * i) + 5 * math.sin(q)) - Z * (30 + 3 * i), 474, 1120) for i in range(L - 2 * abs(m))], 22, 14, 24, lambda i, *_, m=m: W.BLUE if i % 5 == 4 else ROSE if m == 0 else DOWN, normal=Z)
    for m in (-1, 1):
        w.part = "foot"; w.rod([hold(c + t * m * 34 + Z * (-6 + 12 * i) - o * (92 + 8 * i) * k, 474, 1120) for i in range(3)], 14, 14, 14, NIGHT)


def hoop(w):
    n = 150
    for i in range(n):                                                     # the round branch
        a = i / n * math.tau; r = 520 + 6 * math.sin(5 * a); w.part = "branch"
        for q in range(6):
            b = q / 6 * math.tau; d = ring(a, 1) * math.cos(b) + Z * math.sin(b); w.plate(hold(ring(a, r, 60) + d * 24, 474, 1100), d, ring(a + math.pi / 2, 1), (23, 13, 20), W.BLUE if i % 9 == 0 else NIGHT)
    for q in range(9):                                                     # and what it's part of
        a = 0.3 + q * 0.698; K = [ring(a + 0.05 * i * (1 if q % 2 else -1), 545 + 34 * i, 40 - 62 * i) for i in range(11)]; K = [v for v in K if 480 < np.linalg.norm(v) < 1105]; w.part = "twig"; w.rod(K, 30, 30, 34, lambda i, *_: W.BLUE if i % 5 == 4 else NIGHT, taper=lambda t: 1.3 - 0.8 * t)
        for i in (3, 6, 8):
            if i < len(K):
                for m in (-1, 1):
                    d = W.unit(ring(a + 1.2 * m, 1) - Z * 0.5); w.rod([v for v in [K[i] + d * 25 * j for j in range(1, 7)] if 480 < np.linalg.norm(v) < 1105] or [K[i], K[i] + Z * 20], 18, 18, 25, lambda j, *_: DOWN if j == 5 else NIGHT, taper=lambda t: 1.2 - 0.6 * t)


def snow(w):
    for i in range(150):
        a = i * W.GOLDEN; r = 940 * math.sqrt((i + 0.5) / 150); c = ring(a, r, -700 - 0.00022 * r * r); w.part = "snow"
        if np.linalg.norm(c) < 1105:
            w.plate(c, W.unit(Z + ring(2.3 * i, 0.12)), ring(1.7 * i, 1), (104, 20, 92), W.BLUE if i % 8 == 0 else NIGHT if i % 3 else DOWN)


def build(w):
    for q in range(14):
        tit(w, (q + 0.5) / 14 * math.tau + 0.02 * math.sin(5 * q), 1.36 + 0.05 * math.sin(3 * q), q)
    hoop(w)
    snow(w)
    B.first(w, "eye", "beak", "stripe", "head", "tail", "foot", "tit", "branch", "twig", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "two": {"pos": at(640, 260, 820).tolist(), "target": at(620, 200, 120).tolist(), "fov": 72},
    "awake": {"pos": at(-260, 620, 900).tolist(), "target": at(-200, 600, 120).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Kestrel", "Charge"), ("Beetle", "Space"))]
HIVES = []
