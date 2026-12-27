"""A spotted quoll going over the core with six children on her back.

They used to be in a pocket.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "quollmum"
SEED = 1384
NAME = "They Are Getting Too Big for This"
DESCRIPTION = "They were as big as a grain of rice, and there were eighteen of them and six places, and that was that. Then they were in the pocket, and then they weren't all in the pocket, and now they've come out and they hold on to her back. She goes hunting like that. It's like going to work with a sack of cats. They're nearly half as big as she is, and they've got her by the ears, and one's upside down underneath and has been since the creek. They have got spots on already. She jumps, and they all go up, and come down again a bit further along. She's stopped on a log to count. In about a week she'll go out one evening and lie down flat, and they won't fit, and she'll look so relieved."
SUBJECT = "A spotted-tailed quoll carrying her six young on her back."
PARTS = {"nucleus": "Rootball", "membrane": "Moons", "cytoplasm": ("Glowflies", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "living quolls, and logs to run along",
    "today": "a mother who is carrying more than she weighs",
    "needs": "a wood that's best crossed on somebody's back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, BABY, QUOLL = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, C, E, every=6, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, W.BLUE if i % every == every - 1 else E if E is not None and (i * 3 + q * 5) % 13 == 0 else C)); return b


def head(w, c, f, k, part, C):
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (92 * k, 92 * k, 108 * k), int(92 * k ** 1.3), (31 * k ** 0.4, 18, 31 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (108 * k + 6 + 22 * i) - u * (8 + 3 * i) * k, 474, 1140) for i in range(4 if k > 0.7 else 3)], 58 * k + 6, 50 * k + 6, 21, lambda i, *_, L=(3 if k > 0.7 else 2): SPOT if i == L else C, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.75 + u * 0.35 + f * 0.6) * 104 * k; w.part = part + " eye"; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (34 * k + 6, 22, 34 * k + 6), SPOT); w.plate(hold(e + W.unit(e - c) * 21, 474, 1145), W.unit(e - c), u, (16, 16, 16), W.BLUE)
        for h in range(3):
            w.part = part + " ear"; w.plate(hold(c + s * m * (60 + 5 * h) * k + u * (96 * k + 22 * h) - f * 14 * k, 474, 1145), W.unit(f + s * m * 0.4), u, ((52 - 13 * h) * k + 6, 15, 21), W.BLUE if h == 1 else C)


def mum(w):
    P = curve([at(660, 250, 70), at(520, 540, 70), at(140, 700, 80), at(-280, 660, 100), at(-540, 480, 140)], 610, 950, 27); n = len(P)
    b = tube_(w, P, [(0, 118), (0.2, 158), (0.55, 142), (0.85, 128), (1, 96)], "quoll", 37, 13, QUOLL, SPOT); head(w, P[-1] + at(-116, -30, 60), W.unit(at(-0.72, -0.40, 0.56)), 1.15, "quoll", QUOLL)
    for K, V in (([P[2] + Y * -40 + Z * 70, at(690, 60, 220), at(560, -130, 270), at(640, -330, 290)], [(0, 104), (0.4, 66), (1, 44)]), ([P[2] - Z * 60, at(800, 100, -60), at(700, -110, -110), at(760, -300, -120)], [(0, 96), (0.4, 62), (1, 42)]),
                 ([P[-5] + Z * 60, at(-470, 250, 260), at(-560, 30, 270), at(-520, -170, 300)], [(0, 78), (0.5, 50), (1, 40)]), ([P[-5] - Z * 60, at(-640, 260, -60), at(-720, 40, -90), at(-660, -150, -110)], [(0, 76), (0.5, 50), (1, 40)])):
        Q = curve(K, 540, 1060, 25); tube_(w, Q, V, "leg", 27, 14, QUOLL, None, 5, Z); d0 = W.unit(Q[-1] - Q[-3])
        for j in range(-1, 2):
            w.part = "toe"; w.rod([hold(Q[-1] + W.unit(at(-0.75, -0.55, 0.45 * j)) * (22 + 22 * i), 474, 1130) for i in range(3)], 20, 18, 21, lambda i, *_: W.BLUE if i == 2 else SPOT)
    T = curve([P[0] + at(20, 10, -10), at(900, 330, 40), at(990, 60, 20), at(960, -260, 0), at(860, -420, 0)], 640, 1070, 26); tube_(w, T, [(0, 52), (0.6, 56), (1, 30)], "tail", 27, 16, QUOLL, None, 4, Z)
    return P, b


def babies(w, P, b):
    n = len(P)
    for q, (t, a, tw) in enumerate(((0.10, -0.10, 0.3), (0.28, 0.55, -0.4), (0.33, -0.55, 0.1), (0.52, 0.10, 0.5), (0.70, 0.62, -0.2), (0.76, -0.35, 0.2))):
        i = int(t * (n - 1)); q0 = b.at(t, a, 52); o = W.unit(q0 - P[i]); g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); g = W.unit(g + np.cross(o, g) * tw)
        K = [q0 - g * 92, q0 + o * 24, q0 + g * 74 + o * 34]; Q = curve(K, 560, 1075, 23); tube_(w, Q, [(0, 42), (0.45, 62), (1, 42)], "baby", 24, 20, BABY, SPOT, 4, o); head(w, Q[-1] + g * 40 + o * 30, W.unit(g + Z * 0.5 + o * 0.35), 0.56, "baby", BABY)
        w.part = "baby tail"; w.rod([hold(q0 - g * (110 + 22 * j) + o * (4 + 3.5 * j * j), 474, 1130) for j in range(5)], 21, 19, 21, lambda j, *_: W.BLUE if j == 4 else BABY)
    i = int(0.46 * n); c = P[i] - Y * 178 + Z * 40; Q = curve([c + at(96, 12, 0), c, c + at(-84, 16, 10)], 500, 1000, 23); tube_(w, Q, [(0, 36), (0.5, 48), (1, 38)], "baby", 24, 20, BABY, SPOT, 4, -Y)


def log(w):
    for i in range(-14, 15):                                               # one very big log, with moss
        for q in range(26):
            a = q / 26 * math.tau; x = 74 * i; p = at(x, -560 + 250 * math.sin(a) + 16 * math.sin(0.8 * i), 250 * math.cos(a) + 40); w.part = "log"
            if 500 < np.linalg.norm(p) < 1115:
                w.plate(p, at(0, math.sin(a), math.cos(a)), X, (54, 10, 68), W.BLUE if (q * 2 + i) % 9 == 0 else SPOT if math.sin(a) > 0.75 and i % 3 else BABY)
    for q in range(30):
        a = q * W.GOLDEN; x = -900 + 1800 * ((q * 0.7549) % 1); w.part = "sprig"; w.rod([v for v in [at(x + 9 * i * math.sin(q), -430 - 40 * abs(math.sin(q)) + 22 * i, 60 + 300 * abs(math.cos(a))) for i in range(4)] if 500 < np.linalg.norm(v) < 1110] or [at(x * 0.6, -800, 0)], 24, 14, 21, lambda i, *_: W.BLUE if i == 3 else SPOT)


def build(w):
    P, b = mum(w)
    babies(w, P, b)
    log(w)
    B.first(w, "quoll eye", "quoll nose", "quoll ear", "quoll head", "baby eye", "baby nose", "baby ear", "baby head", "baby", "toe", "quoll", "leg", "tail", "baby tail", "log", "sprig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-840, 560, 960).tolist(), "target": at(-600, 440, 220).tolist(), "fov": 76},
    "babies": {"pos": at(160, 1060, 760).tolist(), "target": at(60, 740, 100).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
