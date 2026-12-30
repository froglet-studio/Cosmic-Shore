"""A small grey bird on an enormous grey cliff, just as it opens its wings, and the wings are crimson.

The core's where the spring comes out.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wallcreeper"
SEED = 1478
NAME = "You Would Not Have Known"
DESCRIPTION = "You've been looking at a cliff for two days. You've brought sandwiches. There's a mile of it and it's grey, and what you've come for is grey, and as big as a sparrow, and it might be in France. Somebody next to you says there. You say where. And then a bit of the rock opens its wings, and they're crimson, with white spots, they're much too big for it, like something out of a theatre. And it shuts them. It's a cliff again. It does that every few seconds, it can't help it, it's a sort of twitch. It goes up the wall in hops with a beak like a bent pin, getting spiders out of the cracks. There's a man who's come from Japan. He was changing his film."
SUBJECT = "A wallcreeper bird on a cliff opening its crimson wings."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Kaijuday", "cytoplasm": ("Cavern", "even"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "living wallcreepers, and a cliff that's big enough",
    "today": "a grey thing with a secret",
    "needs": "a mountain with a door that opens for a second",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, CLIFF, CRIMSON = W.TEAMS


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


def bird(w):
    P = curve([at(330, -400, 380), at(200, 120 - 300, 540), at(60, 300, 500), at(-20, 560, 330), at(-60, 700, 250)], 560, 760, 20); P = curve([at(0, 410, 330), at(0, 560, 270), at(0, 720, 250), at(0, 830, 270)], 520, 890, 19); tube_(w, P, [(0, 74), (0.35, 132), (0.75, 122), (1, 92)], "bird", 26, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else BIRD, X)
    c = at(20, 905, 300); w.part = "head"; ball(w, c, (X, Y, Z), (96, 88, 92), 160, (27, 15, 27), lambda i, d: W.BLUE if i % 12 == 0 else BIRD)
    B_ = curve([c + at(88, 14, 10), at(230, 930, 330), at(350, 890, 350), at(440, 820, 360)], 800, 1090, 20); w.part = "bill"; w.rod(list(B_), 30, 30, 20, lambda i, *_: W.BLUE if i % 5 == 4 else BIRD, taper=lambda t: 1.25 - 0.7 * t)
    w.part = "eye"; w.plate(c + at(36, 22, 88), Z, Y, (30, 24, 30), CRIMSON); w.plate(c + at(36, 22, 106), Z, Y, (15, 15, 15), W.BLUE)
    for m in (-1, 1):                                                      # there
        for q in range(19):
            t = q / 18; a = 1.05 - 0.150 * q if q < 10 else -0.40 - 0.085 * (q - 10); root = at(m * (400 + 62 * math.cos(a)), 720 + 62 * math.sin(a), 300) if q < 10 else at(m * (385 - 32 * (q - 10)), 690 - 9 * (q - 10), 300); d = W.unit(at(m * math.cos(a), math.sin(a), 0.06)); L = 17 - abs(q - 4) // 2 if q < 10 else 12 - (q - 10) // 3; w.part = "wing"
            for i in range(L):
                p = root + d * 27 * i - Y * 0.10 * i * i; s = i / L
                if not 484 < np.linalg.norm(p) < 1118:
                    continue
                spot = q in (2, 3, 4, 5) and i in (L - 4, L - 8); w.plate(p, Z, d, (30 + 14 * math.sin(math.pi * min(1, s + 0.1)), 15, 25), W.BLUE if spot else BIRD if s > 0.80 else CRIMSON)
        L = [at(m * 62, 470, 380), at(m * 110, 430, 440), at(m * 130, 470, 470)]; w.part = "leg"; w.rod([hold(L[0] * (1 - s) + L[2] * s, 490, 1100) for s in np.linspace(0, 1, 5)], 24, 24, 22, BIRD)
        for j in range(4):
            w.part = "leg"; w.rod([hold(L[2] + at((j - 1.5) * 17 * (1 + 0.5 * i), (20 * i if j != 3 else -20 * i), 6), 490, 1100) for i in range(1, 4)], 13, 14, 19, lambda i, *_: W.BLUE if i == 2 else BIRD)
    for m in (-1, 1):
        w.part = "arm"; w.rod([at(m * (120 + 27 * i), 700 + 5 * i, 318) for i in range(11)], 66, 24, 27, lambda i, *_: W.BLUE if i % 4 == 3 else BIRD, normal=Z)
    for j in range(-3, 4):
        w.part = "tail"; w.rod([hold(at(24 * j + 5 * j * i, 420 - 21 * i, 350 + 21 * i * 0.9), 486, 1100) for i in range(6)], 30, 15, 22, lambda i, *_: W.BLUE if i == 5 else BIRD, normal=Z)


def cliff(w):
    for j in range(-15, 16):                                               # a mile of it
        for i in range(-11, 12):
            x, y = 98 * i + 49 * (j % 2), 72 * j; d = math.hypot(x, y); st = 26 * ((2 * i + 3 * j) % 4); p = at(x, y, -190 + st - 0.00016 * d * d); w.part = "cliff"
            if d > 455 and np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(Z + X * 0.18 * math.sin(3 * i + j) + Y * 0.18 * math.cos(2 * j - i)), X, (88, 8, 63), W.BLUE if (3 * i + 2 * j) % 11 == 0 else CLIFF)
    for q in range(26):                                                    # where the spring comes out
        a = -math.pi / 2 + 0.55 * math.sin(2.4 * q); V = [v for v in [ring(a, 480 + 29 * i, 120 - 4 * i) + X * 9 * math.sin(0.6 * i + q) for i in range(21)] if np.linalg.norm(v) < 1118]; w.part = "water"; w.rod(V, 22, 11, 29, lambda i, *_: W.BLUE if (i + q) % 5 == 0 else CLIFF, normal=Z)
    for q in range(9):                                                     # spiders, hoping
        c = ring(2.7 + 0.42 * q, 800 + 40 * (q % 3), -80); w.part = "spider"; w.plate(c, Z, Y, (28, 24, 34), CRIMSON)
        for k in range(6):
            b = k / 6 * math.tau + 0.3; w.rod([c + at(math.cos(b), math.sin(b), 0.1) * (26 + 15 * i) for i in range(3)], 9, 9, 15, CRIMSON)


def build(w):
    bird(w)
    cliff(w)
    B.first(w, "eye", "bill", "head", "leg", "arm", "bird", "wing", "tail", "spider", "water", "cliff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 860, 1060).tolist(), "target": at(100, 820, 290).tolist(), "fov": 74},
    "wing": {"pos": at(900, 620, 860).tolist(), "target": at(480, 640, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Swallow", "Time"), ("Hobby", "Charge"), ("Beetle", "Space"))]
HIVES = []
