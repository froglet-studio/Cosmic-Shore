"""A bearded vulture high over the core, and the bone it's just let go of.

It practises for years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bonedrop"
SEED = 1419
NAME = "It Only Eats the Bones"
DESCRIPTION = "Everybody else has been. There were wolves, and then ravens, and then the bald ones, and now there's only the bones left, and that's when this one comes. It wants the bones. It'll swallow one as long as your arm. If it's longer than that it carries it up, turns into the wind, looks down for its favourite rock and lets go. Then it follows it down in a spiral to see. It takes them years to get good at it. It's nearly white underneath and it's painted itself orange, on purpose, in a rusty puddle, and it won't be seen doing it. A tortoise was dropped on a playwright once, and he'd gone outside because he'd been told that a house would fall on him. They say it was an eagle. It was probably this one."
SUBJECT = "A bearded vulture (lammergeier) dropping bones on rocks to break them."
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Danse", "cytoplasm": ("Dig", "even"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "living vultures with beards, and a mountain with a flat rock on it",
    "today": "a bird that comes when everybody has finished",
    "needs": "a valley full of wind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BONE, ROCK, WING = W.TEAMS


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


def vulture(w):
    c = at(0, 660, -60); u = W.unit(at(0, 0.35, 0.94)); f = W.unit(at(0, 0.94, -0.35)); f = W.unit(at(0.16, -0.25, 0.95)); R = W.unit(np.cross(Y, f)); U = np.cross(f, R)
    b = B.Body(B.path([at(0, 730, -330), at(0, 720, -170), at(0, 700, 0), at(0, 680, 110)]), [(0, 50), (0.5, 128), (0.85, 112), (1, 76)], [(0, 44), (0.5, 116), (0.85, 104), (1, 72)], back=Y); skin(w, b, 18, 34, 15, lambda t, f1, i, q: ("body", W.BLUE if i % 5 == 4 else WING))
    for m in (-1, 1):                                                      # long narrow wings, held a little down at the ends
        A = curve([at(m * 90, 735, 20), at(m * 330, 830, 40), at(m * 610, 790, 20), at(m * 850, 610, 0), at(m * 990, 400, 0)], 700, 1085, 26); n = len(A)
        tube_(w, A, [(0, 52), (0.4, 38), (1, 18)], "arm", 26, 15, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else WING)
        for i in range(0, n, 1):
            t = i / (n - 1); L = int(7 + 5 * math.sin(math.pi * min(1, 0.25 + 0.75 * t))); g = W.unit(A[min(n - 1, i + 1)] - A[max(0, i - 1)]); d = W.unit(at(-m * 0.10 + m * 0.75 * max(0, t - 0.55), -1.0, 0.10)); d = W.unit(d + g * (1.4 * max(0, t - 0.7))); nrm = W.unit(np.cross(g, d)); w.part = "feather"; K = [A[i] + d * (34 + 24 * k) for k in range(L)]; K = [v for v in K if 474 < np.linalg.norm(v) < 1130]
            if len(K) > 1:
                w.rod(K, 23, 13, 24, lambda k, *_, i=i, L=L: W.BLUE if k == L - 1 else BONE if k in (1, 2) and i % 2 else ROCK if k > L - 4 else WING, normal=nrm)
    for j in range(-4, 5):                                                 # a tail like a diamond
        d = W.unit(at(0.17 * j, -0.10 + 0.0 * abs(j), -1.0) + Y * 0.32); w.part = "tail"; w.rod([hold(at(13 * j, 740, -330) + d * 25 * k, 474, 1120) for k in range(12 - abs(j))], 30, 13, 25, lambda k, *_, j=j: W.BLUE if k > 10 - abs(j) else WING, normal=Y)
    h = at(20, 640, 260); w.part = "head"; ball(w, h, (R, U, f), (82, 82, 96), 74, (31, 17, 31), lambda i, d: BONE if d[1] > -0.1 else W.BLUE if i % 9 == 0 else WING)
    w.part = "beak"; w.rod([hold(h + f * (92 + 21 * i) - U * (2 + 2.6 * i * i), 474, 1130) for i in range(6)], 46, 44, 22, lambda i, *_: W.BLUE if i == 5 else ROCK, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        e = h + R * m * 62 + U * 26 + f * 60; o = W.unit(R * m * 0.8 + f * 0.6); w.part = "eye"; w.plate(hold(e, 474, 1140), o, U, (36, 24, 34), ROCK); w.plate(hold(e + o * 22, 474, 1140), o, U, (19, 19, 19), BONE)
        w.part = "beard"
        for j in range(3):
            w.rod([hold(h + f * (100 - 12 * j) + R * m * (14 + 10 * j) - U * (40 + 21 * i), 474, 1130) for i in range(4)], 14, 14, 21, ROCK)
        w.part = "leg"; w.rod([hold(at(m * 66, 590 - 24 * i, 60 + 16 * i), 474, 1120) for i in range(3)], 48, 44, 24, WING)
        for j in range(3):
            w.rod([hold(at(m * 66 + 16 * (j - 1) * (1 + 0.5 * i), 520 - 12 * i, 120 + 17 * i), 474, 1120) for i in range(3)], 14, 14, 17, ROCK)


def bone(w, c, g, L, k):
    """A thigh, with a knob on each end."""
    g = W.unit(g); s = W.unit(np.cross(g, Z)); n = np.cross(s, g); w.part = "bone"; w.rod([hold(c + g * 25 * i, 474, 1130) for i in range(-L, L + 1)], 44 * k, 44 * k, 25, BONE)
    for e in (-1, 1):
        for m in (-1, 1):
            ball(w, c + g * e * (25 * L + 30) + s * m * 34 * k, (s, g, n), (40 * k, 40 * k, 38 * k), 20, (30, 20, 30), lambda i, d: W.BLUE if i % 7 == 0 else BONE)


def rocks(w):
    for q in range(26):                                                    # the favourite one, and the rest of the mountain
        a = q * W.GOLDEN; r = 860 * math.sqrt((q + 0.5) / 26); c = at(r * math.cos(a), -780 - 0.00016 * r * r - 40 * ((q * 0.7549) % 1), r * math.sin(a)); k = 1.0 + 0.5 * ((q * 0.5698) % 1); w.part = "rock"
        for i, d in enumerate(W.fibonacci(26)):
            d = at(*d); p = c + X * (d @ X) * 150 * k + Y * (d @ Y) * 92 * k + Z * (d @ Z) * 140 * k
            if d @ Y > -0.35 and np.linalg.norm(p) < 1085:
                w.plate(hold(p, 480, 1110), W.unit(d + Y * 0.2), W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (88 * k, 11, 82 * k), W.BLUE if i % 8 == 0 else ROCK)
    for q in range(46):                                                    # splinters, from the last few hundred goes
        a = q * W.GOLDEN; r = 90 + 560 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -610 + 26 * math.sin(2 * q) - 0.00016 * r * r, 200 + 0.8 * r * math.sin(a)); g = W.unit(at(math.sin(5 * q), 0.4 * math.cos(3 * q), math.cos(4 * q))); w.part = "splinter"; w.rod([hold(c + g * 24 * i, 474, 1105) for i in range(2 + q % 3)], 22, 20, 24, BONE, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    vulture(w)
    bone(w, at(560, 40, 330), at(0.55, 0.83, 0.1), 6, 1.25)
    bone(w, at(-600, -330, 330), at(0.8, -0.5, 0.2), 4, 1.0)
    rocks(w)
    B.first(w, "eye", "beak", "beard", "head", "bone", "leg", "body", "arm", "feather", "tail", "splinter", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 560, 1000).tolist(), "target": at(20, 660, 120).tolist(), "fov": 80},
    "bones": {"pos": at(160, -420, 1080).tolist(), "target": at(40, -640, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Skua", "Time"), ("Kestrel", "Charge"), ("Rootvole", "Space"))]
HIVES = []
