"""A burrowing owl standing over the core on its long legs, outside its own front door, which it has decorated.

With what it could find.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "burrowowl"
SEED = 1461
NAME = "It Has Done the Front Up Nicely"
DESCRIPTION = "It's an owl that lives down a hole. It's up in the day, and it's got legs like somebody who's borrowed them. It didn't dig, a prairie dog did all that. But it's made it nice. It's gone out and got some dung, from a cow, and it's put it round the front door, and pulled it about till it was right. That's for the beetles. They come from all over, they can't believe their luck, and there's an owl. It's also put out a bottle top and a bit of foil and half a glove. That's so that people know there's somebody in. If you come up to it then it bobs, up and down, like somebody trying to see over a hedge. If you put your arm down the hole it does a rattlesnake. It's very good. You won't stay to check."
SUBJECT = "A burrowing owl decorating its burrow entrance with cow dung."
PARTS = {"nucleus": "Betterorworse", "membrane": "Treetown", "cytoplasm": ("Crumbs", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "living burrowing owls, and a living beetle or two",
    "today": "an owl with the ground floor flat",
    "needs": "a prairie with somebody's front garden in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEG, PRAIRIE, OWL = W.TEAMS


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


def owl(w):
    b = at(0, 640, -30)
    for k in range(15):                                                    # the body, as a barrel, over the top
        y = 470 + 25 * k; r = 235 * math.sin(math.pi * min(1, 0.22 + 0.60 * k / 14)) ** 0.6; n = int(math.tau * r / 38)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; d = at(math.cos(a), 0, math.sin(a)); p = at(1.30 * r * math.cos(a), y, r * math.sin(a) - 10); w.part = "owl"
            if np.linalg.norm(p) > 486:
                w.plate(p, d, Y, (math.tau * 1.12 * r / n * 0.86, 15, 30), W.BLUE if k % 4 == 3 else LEG if d @ Z > 0.3 and (i + k) % 3 == 0 else OWL)
    c = at(0, 905, 60); w.part = "head"; ball(w, c, (X, Y, Z), (205, 140, 160), 330, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else OWL)
    for m in (-1, 1):                                                      # it isn't cross, that's just how they come
        e = c + at(88 * m, 6, 158)
        for k, (r, C) in enumerate(((78, LEG), (50, W.BLUE), (0, LEG))):
            n = max(1, int(math.tau * r / 27))
            for i in range(n):
                a = i / n * math.tau; w.part = "eye"; w.plate(hold(e + at(r * math.cos(a), r * math.sin(a), 6 * k), 474, 1150), Z, W.unit(at(math.cos(a), math.sin(a), 0)) if r else Y, (26 if r else 44, 24, 25 if r else 44), C)
        w.part = "brow"; w.rod([hold(c + at(m * (30 + 27 * i), 72 + 11 * i, 176 - 6 * i), 474, 1150) for i in range(7)], 32, 30, 28, lambda i, *_: W.BLUE if i == 6 else LEG, normal=Z)
        for i in range(17):                                                # wings, folded, like hands in pockets
            t = i / 16
            for j in range(4):
                w.part = "wing"; w.plate(hold(at(m * (330 + 58 * math.sin(math.pi * t) + 26 * j), 780 - 24 * i, 60 - 44 * j), 486, 1120), W.unit(at(m, 0, 0.9)), Y, (33, 15, 21), W.BLUE if (i + j) % 5 == 0 else OWL)
        Q = curve([at(170 * m, 470, 90), at(400 * m, 330, 110), at(500 * m, 60, 120), at(490 * m, -230, 130), at(500 * m, -440, 150)], 500, 760, 24); tube_(w, Q, [(0, 78), (0.35, 58), (0.6, 40), (1, 38)], "leg", 27, 15, lambda t, f, i, q: OWL if t < 0.24 else W.BLUE if i % 6 == 5 else LEG, Z)
        for j in range(4):
            g = W.unit(at((j - 1.4) * 0.62, -0.10, 1.0 if j < 3 else -1.0)); w.part = "foot"; w.rod([hold(Q[-1] - Y * 28 + g * (24 + 23 * i), 474, 1120) for i in range(6)], 34, 30, 23, lambda i, *_: W.BLUE if i == 5 else LEG, taper=lambda t: 1.15 - 0.5 * t)
    for j in range(5):
        w.part = "beak"; w.plate(hold(c + at(0, -30 - 17 * j, 184 + 10 * math.sin(0.8 * j)), 474, 1150), Z, Y, (44 - 7 * j, 30, 16), W.BLUE if j == 4 else LEG)


def door(w):
    for k in range(5):                                                     # down there
        r = 330 - 22 * k; y = -560 - 80 * k; n = 32
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "door"; w.plate(at(r * math.cos(a), y, 150 + r * math.sin(a)), at(math.cos(a), 0.1, math.sin(a)), Y, (math.tau * r / n * 0.86, 18, 68), W.BLUE if k % 2 and i % 5 == 0 else PRAIRIE)
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 76 * i + 38 * (j % 2), 76 * j; d = math.hypot(x, z - 150); p = at(x, -530 - 0.0002 * d * d + 70 * math.exp(-((d - 420) / 110) ** 2), z); w.part = "prairie"
            if d > 345 and np.linalg.norm(p) < 1106:
                w.plate(p, Y, X, (68, 11, 68), W.BLUE if (2 * i + j) % 9 == 0 else PRAIRIE)
    for q in range(30):                                                    # what a cow had finished with, arranged
        a = q / 30 * math.tau; r = 440 + 40 * (q % 2); p = at(r * math.cos(a), -425 + 6 * (q % 3), 150 + r * math.sin(a)); w.part = "dung"
        if np.linalg.norm(p) > 500:
            w.plate(p, W.unit(Y + at(0.3 * math.sin(q), 0, 0.3 * math.cos(q))), at(math.cos(a), 0, math.sin(a)), (54, 38, 46), OWL if q % 5 else W.BLUE)
    for q in range(5):                                                     # and some customers
        a = 0.6 + q * 1.25; c = at(620 * math.cos(a), -500, 150 + 620 * math.sin(a)); g = at(-math.cos(a), 0, -math.sin(a)); s = np.cross(g, Y); w.part = "beetle"; w.rod([c + g * 24 * i for i in range(-1, 3)], 62, 38, 23, lambda i, *_: W.BLUE if i == 1 else LEG, normal=Y, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
        for m in (-1, 1):
            for j in range(3):
                w.rod([c + g * 25 * (j - 0.5) + s * m * (40 + 17 * i) - Y * 7 * i for i in range(3)], 11, 11, 18, LEG)


def build(w):
    owl(w)
    door(w)
    B.first(w, "eye", "beak", "brow", "head", "foot", "leg", "wing", "owl", "beetle", "dung", "door", "prairie")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 860, 1060).tolist(), "target": at(0, 860, 60).tolist(), "fov": 74},
    "door": {"pos": at(160, -200, 1130).tolist(), "target": at(0, -520, 150).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Beetle", "Time"), ("Hare", "Charge"), ("Moth", "Space"))]
HIVES = []
