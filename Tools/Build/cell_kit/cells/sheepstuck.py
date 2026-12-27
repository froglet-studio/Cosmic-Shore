"""A sheep that has rolled on to its back and can't get up, with its legs in the air and the core on its stomach.

It only wanted to scratch.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepstuck"
SEED = 1458
NAME = "Could Somebody Give It a Push"
DESCRIPTION = "It lay down. It had an itch, in the middle, where you can't get at it, so it rolled, and it went a bit too far and now it's on its back with four legs in the air and it can't do anything about it. It's the wool. It's got a year's worth on, and it's rained, and it's a shape that a sheep can't get up from. The others have had a look. They've gone back to eating. If nobody comes it'll blow up like a balloon, and there's a crow on the wall who's got the time. So if you're out for a walk, and you see one, you go over and get hold of a good handful each side and heave. It'll stand there. It's got to have a lean on you for a minute, till its legs have come back. Then it'll go off without a word."
SUBJECT = "A sheep stuck on its back (cast sheep), unable to get up."
PARTS = {"nucleus": "Sheepdog", "membrane": "Tussock", "cytoplasm": ("Luck", "even"), "sky": "Parting"}
ORIGIN = {
    "maker": "living sheep, and a hillside for them to fall over on",
    "today": "an animal that's no good upside down",
    "needs": "a field with a problem in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FIELD, LEG, WOOL = W.TEAMS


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


def sheep(w):
    for k in range(26):                                                    # a great deal of wool, the wrong way up
        th = 1.62 + 1.38 * k / 25
        for i in range(max(6, int(62 * math.sin(th)))):
            a = (i + 0.5 * (k % 2)) / max(6, int(62 * math.sin(th))) * math.tau; d = at(math.sin(th) * math.cos(a) * 1.0, math.cos(th), math.sin(th) * math.sin(a)); r = 560 + 34 * math.sin(7 * a + 2.1 * k) * math.sin(3 * th) + 90 * abs(d @ X); w.part = "wool"; w.plate(d * r, d, W.unit(np.cross(d, at(math.sin(a), 0.2, math.cos(a)))), (54, 26, 50), W.BLUE if (i + 2 * k) % 8 == 0 else WOOL)
            if (i * 7 + k * 3) % 5 == 0 and k > 1:                         # curls
                w.part = "curl"; w.plate(d * (r + 34), d, W.unit(np.cross(d, Y + X * 0.01)), (34, 26, 34), WOOL)
    for sx in (-1, 1):
        for sz in (-1, 1):                                                 # all four, for what good it does
            K = [at(470 * sx, -90, 330 * sz), at(500 * sx, 150, 330 * sz), at((430 + 50 * (sz > 0)) * sx, 400, 300 * sz), at((520 - 90 * (sz > 0)) * sx, 640, 280 * sz), at((470 + 60 * (sz > 0)) * sx, 800, 270 * sz)]; Q = curve(K, 500, 1060, 24); tube_(w, Q, [(0, 104), (0.25, 72), (0.5, 60), (0.8, 40), (1, 46)], "leg", 28, 15, lambda t, f, i, q: WOOL if t < 0.14 else W.BLUE if i % 6 == 5 else LEG, Z)
            g = W.unit(Q[-1] - Q[-3])
            for m in (-1, 1):
                w.part = "hoof"; w.rod([hold(Q[-1] + X * m * 24 + g * (20 + 20 * j), 474, 1125) for j in range(3)], 38, 52, 20, lambda j, *_: W.BLUE if j == 2 else FIELD, taper=lambda t: 1.1 - 0.35 * t)
    c = at(810, -200, 300); f = W.unit(at(0.60, 0.42, 0.68)); u = W.unit(at(0.62, -0.70, -0.10)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (146, 150, 180), 320, (29, 16, 29), lambda i, d: W.BLUE if i % 13 == 0 else LEG)
    w.part = "nose"; w.rod([hold(c + f * (170 + 20 * i) - u * 18, 474, 1150) for i in range(5)], 124, 98, 20, lambda i, *_: W.BLUE if i == 4 else LEG, normal=u, taper=lambda t: 1.1 - 0.3 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.74 + u * 0.38 + f * 0.55) * 172; w.part = "eye"; w.plate(hold(e, 474, 1150), W.unit(e - c), s, (66, 24, 52), WOOL); w.plate(hold(e + W.unit(e - c) * 19, 474, 1150), W.unit(e - c), s, (46, 18, 17), W.BLUE); w.part = "ear"; w.rod([hold(c + W.unit(s * m + u * 0.28) * (158 + 23 * i) - f * 30, 474, 1145) for i in range(8)], 74, 20, 23, lambda i, *_: W.BLUE if i == 2 else LEG, normal=f, taper=lambda t: 0.8 + 0.8 * math.sin(math.pi * min(1, t + 0.15)))


def field(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 76 * i + 38 * (j % 2), 76 * j; p = at(x, -760 + 0.10 * x + 40 * math.sin(0.009 * x + 0.013 * z), z); w.part = "field"
            if np.linalg.norm(p) < 1105 and math.hypot(x, z) > 240:
                w.plate(p, W.unit(Y - X * 0.10), X, (68, 13, 68), W.BLUE if (i + 2 * j) % 9 == 0 else FIELD)
                if (3 * i + 5 * j) % 4 == 0:
                    w.part = "grass"; w.rod([p + W.unit(Y + X * 0.4 * math.sin(3 * i + j) + Z * 0.4 * math.cos(i - 2 * j)) * (20 + 22 * q) for q in range(4)], 22, 12, 22, FIELD, taper=lambda t: 1.2 - 0.8 * t)


def crow(w):
    b = at(-900, -290, 330); w.part = "crow"; ball(w, b, (X, Y, Z), (92, 66, 58), 90, (27, 15, 27), lambda i, d: LEG); h = b + at(66, 78, 30); ball(w, h, (X, Y, Z), (44, 42, 42), 34, (24, 14, 24), lambda i, d: LEG); w.rod([h + at(48 + 18 * i, -4 * i, 10) for i in range(4)], 24, 22, 18, W.BLUE, taper=lambda t: 1.2 - 0.8 * t); w.rod([hold(b + at(-90 - 22 * i, -10 - 10 * i, 0), 474, 1120) for i in range(5)], 50, 14, 22, LEG)
    for i in range(6):
        for j in range(3):
            w.part = "wall"; w.plate(hold(at(-1010 + 62 * i + 30 * (j % 2), -400 - 42 * j, 330), 474, 1110), Z, X, (55, 60, 36), W.BLUE if (i + j) % 4 == 0 else FIELD)


def build(w):
    sheep(w)
    crow(w)
    field(w)
    B.first(w, "eye", "nose", "ear", "head", "hoof", "leg", "crow", "wall", "curl", "wool", "grass", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, 40, 1000).tolist(), "target": at(860, -180, 240).tolist(), "fov": 74},
    "legs": {"pos": at(-420, 760, 980).tolist(), "target": at(-100, 380, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Beetle", "Space"))]
HIVES = []
