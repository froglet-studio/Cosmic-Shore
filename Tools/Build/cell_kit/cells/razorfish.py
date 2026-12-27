"""Eighteen razorfish hanging head down in a ring round the core, all pretending to be something else.

It's how they swim. They do everything like that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "razorfish"
SEED = 1460
NAME = "They Do Everything Like That"
DESCRIPTION = "It isn't dead. It's a fish the shape of a ruler, and it lives standing on its head. It swims like that, sideways, with its face pointing at the floor, and so do all its friends, and when they turn they all turn, so that there's a crowd and then there's nothing, just some lines. It's got its whole skeleton on the outside, very thin, you can see the light through. If somebody comes they go and stand in a sea urchin. They've got a stripe down them that's just the width of a prickle. Nobody's sure what's up, for them. One of them swam the ordinary way once, for about a second, somebody filmed it. The others didn't say anything. He's back in line now, third from the left."
SUBJECT = "Razorfish (shrimpfish) swimming head down in a shoal."
PARTS = {"nucleus": "Radiolarian", "membrane": "Spillikins", "cytoplasm": ("Krill", "even"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "living razorfish, and an urchin for them to stand in",
    "today": "a crowd that turns into lines",
    "needs": "a sea where down is forwards",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRIPE, URCHIN, FISH = W.TEAMS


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


def fish(w, a, y, k, turn):
    """A ruler with a face at the bottom."""
    o = at(math.cos(a), 0, math.sin(a)); c = o * 690 + Y * y; s = W.unit(at(-math.sin(a), 0, math.cos(a)) * math.cos(turn) + o * math.sin(turn)); n = np.cross(s, Y)
    for i in range(27):
        t = i / 26; h = (330 - 660 * t) * k; wd = 56 * k * math.sin(math.pi * min(1, 0.10 + 0.72 * (1 - abs(t - 0.38) / 0.62))) ** 0.8
        p = c + Y * h
        if t > 0.80:                                                       # nose
            w.part = "nose"; w.plate(p, n, Y, (20 * k, 20, 19 * k), W.BLUE if i % 3 == 0 else FISH); continue
        for j in (-1, 0, 1):
            w.part = "stripe" if j == 0 else "fish"; w.plate(p + s * j * wd * 0.62 + n * (0 if j else 9), n, Y, (wd * 0.56 if j else wd * 0.52, 19 if j else 34, 21.5 * k), STRIPE if j == 0 else W.BLUE if i % 6 == 5 else FISH)
    for m in (-1, 1):
        e = c + Y * (-172 * k) + n * m * 26; w.part = "eye"; w.plate(e, n * m, Y, (30, 20, 30), STRIPE); w.plate(e + n * m * 17, n * m, Y, (14, 14, 14), W.BLUE)
    for q in range(3):                                                     # fins, at the back, which is the side
        g = W.unit(s * 0.9 + Y * (0.55 - 0.55 * q)); w.part = "fin"; w.rod([c + Y * (170 - 105 * q) * k + s * 58 * k + g * (14 + 20 * i) for i in range(4)], 34, 12, 20, lambda i, *_: W.BLUE if i == 3 else FISH, normal=n, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "tail"; w.rod([c + Y * (314 + 20 * i) * k + s * 10 * i for i in range(4)], 22, 14, 20, lambda i, *_: W.BLUE if i == 3 else STRIPE, normal=n)


def urchin(w):
    c = at(0, -1010, 0)
    for i in range(210):                                                   # somewhere to stand, if anybody comes
        z = 1 - (i + 0.5) / 210 * 1.02; a = i * W.GOLDEN; r = math.sqrt(max(0, 1 - z * z)); d = at(r * math.cos(a), z, r * math.sin(a)); w.part = "spine"; V = [v for v in [c * 0.90 + d * (170 + 25 * j) for j in range(9 + i % 5)] if 500 < np.linalg.norm(v) < 1112]
        if len(V) > 3:
            w.rod(V, 17, 17, 25, lambda j, *_: W.BLUE if j % 5 == 4 else URCHIN, taper=lambda t: 1.4 - 0.9 * t)
    for i in range(260):
        a = i * W.GOLDEN; r = 660 * math.sqrt((i + 0.5) / 260); p = at(r * math.cos(a), -845 - 14 * math.sin(0.02 * r), r * math.sin(a)); w.part = "floor"
        if r > 200:
            w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (56, 13, 52), W.BLUE if i % 8 == 0 else URCHIN)
    for q in range(26):                                                    # and light coming down in bars
        a = q * W.GOLDEN; r = 330 + 260 * ((q * 0.7549) % 1); w.part = "light"; w.rod([v for v in [at(r * math.cos(a), 600 + 26 * i, r * math.sin(a)) for i in range(19)] if 500 < np.linalg.norm(v) < 1110], 19, 13, 26, lambda i, *_: W.BLUE if i % 4 == 0 else URCHIN, normal=Z)


def build(w):
    for q in range(18):
        fish(w, q / 18 * math.tau + 0.17, 60 * math.sin(2.3 * q) + 40, 1.0 + 0.12 * math.sin(1.7 * q), 0.35 * math.sin(3.1 * q))
    urchin(w)
    B.first(w, "eye", "nose", "stripe", "fish", "fin", "tail", "spine", "floor", "light")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, -220, 1090).tolist(), "target": at(260, -120, 640).tolist(), "fov": 72},
    "urchin": {"pos": at(0, -420, 1100).tolist(), "target": at(0, -820, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seahorse", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Scallop", "Space"))]
HIVES = []
