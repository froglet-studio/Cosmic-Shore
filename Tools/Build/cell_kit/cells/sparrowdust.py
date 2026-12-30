"""Looking straight down on nine sparrows having a dust bath in a ring round the core, each in the hole it's made.

There's plenty of dust. They all want that bit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sparrowdust"
SEED = 1488
NAME = "That One Is Taken, Actually"
DESCRIPTION = "There's a dry place at the edge of the path where nothing grows. It's covered in little bowls. A sparrow gets in one, it fits, it's made it with its front, and it puts its head down and kicks and throws dust over its own back and goes round in it, and shuts its eyes, and shakes, and it all comes off in a cloud. It's for the fleas. Then it lies there on its side with one leg out as if it's been shot. Next to it there's another one doing it, and there's nine, and there's always one who hasn't got a bowl. It stands on the edge and shouts. There's a hundred yards of path. It doesn't want any of that. It wants the one with somebody in it. And they have a proper bath after that, in the puddle, all of them, in the same order."
SUBJECT = "House sparrows having a dust bath."
PARTS = {"nucleus": "Rubberduck", "membrane": "Pinwheels", "cytoplasm": ("Eightseconds", "even"), "sky": "Fourthattempt"}
ORIGIN = {
    "maker": "living sparrows, and a dry place to lie down in",
    "today": "a lot of small people who all want the same one",
    "needs": "a bath with no water in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BEAK, DUST, SPARROW = W.TEAMS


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


def bird(w, a, k):
    r = 770; c = ring(a, r, 0); h = a + math.pi / 2 + 0.5 * math.sin(2.4 * k); f = ring(h, 1); s = ring(h + math.pi / 2, 1); u = Z; roll = 0.30 * math.sin(1.9 * k); u, s = W.unit(u * math.cos(roll) + s * math.sin(roll)), W.unit(s * math.cos(roll) - u * math.sin(roll))
    w.part = "bird"; ball(w, c, (s, u, f), (116, 96, 150), 170, (30, 16, 30), lambda i, d: W.BLUE if d[1] > 0.55 and int((d[0] + 2) * 5) % 2 else SPARROW)
    q = c + f * 164 + u * 36; w.part = "head"; ball(w, q, (s, u, f), (68, 62, 68), 80, (26, 22, 26), lambda i, d: BEAK)
    w.part = "beak"; w.rod([q + f * (74 + 15 * i) - u * 4 for i in range(3)], 34, 28, 15, BEAK, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        w.part = "eye"; w.plate(q + W.unit(s * m * 0.75 + u * 0.55 + f * 0.35) * 76, W.unit(s * m + u * 0.8), f, (20, 20, 20), W.BLUE)
        for j in range(6):                                                 # one wing up, throwing it
            d = W.unit(s * m * 1.0 - f * (0.10 + 0.24 * j) + u * (0.35 if m > 0 else 0.1)); V = [c + s * m * 82 + f * (52 - 18 * j) + u * 30 + d * 21 * i for i in range(8 - j // 2)]; w.part = "wing"
            w.rod([v for v in V if np.linalg.norm(v) < 1135], 23, 26, 21, lambda i, *_: W.BLUE if i == 5 else BEAK, normal=u)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([c - f * (144 + 21 * i) + s * j * (9 + 4 * i) for i in range(7)], 19, 13, 21, lambda i, *_: W.BLUE if i == 5 else SPARROW, normal=u)


def bowls(w):
    for k in range(9):
        a = k / 9 * math.tau + 0.12; c = ring(a, 770, 0)
        if k < 8:
            bird(w, a, k)
        else:                                                              # and one who hasn't got one
            bird(w, a, k)
        for j in range(3):
            r = 150 + 36 * j; n = int(math.tau * r / 44)
            for i in range(n):
                b = (i + 0.5 * (j % 2)) / n * math.tau; p = c + ring(b, r, -190 + 34 * j); w.part = "bowl"
                if 520 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(Z - ring(b, 0.8)), ring(b, 1), (40, 7, 40), W.BLUE if j == 2 and i % 4 == 0 else DUST)
        for q in range(9):                                                # up it goes
            b = q * W.GOLDEN; r = 90 + 26 * math.sqrt(q) * 1.2; p = c + ring(b, r, 130 + 34 * ((q * 0.7549) % 1) * 4); w.part = "puff"
            if 520 < np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(math.sin(q), math.cos(2 * q), 1)), X, (20, 14, 20), DUST if q % 3 else W.BLUE)
    for i in range(420):                                                   # and a hundred yards of path
        a = i * W.GOLDEN; r = 54 * math.sqrt(i); p = ring(a, r, -430 - 0.00010 * r * r + 14 * math.sin(3 * i)); w.part = "path"
        if 500 < np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(Z + at(math.sin(2 * i), math.cos(3 * i), 0) * 0.15), ring(a, 1), (66, 6, 62), W.BLUE if i % 10 == 0 else DUST)


def build(w):
    bowls(w)
    B.first(w, "eye", "beak", "head", "bird", "wing", "tail", "puff", "bowl", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(760, 420, 900).tolist(), "target": at(640, 440, 0).tolist(), "fov": 74},
    "low": {"pos": at(-1000, -300, 520).tolist(), "target": at(-560, -420, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Beetle", "Time"), ("Hobby", "Charge"), ("Butterfly", "Space"))]
HIVES = []
