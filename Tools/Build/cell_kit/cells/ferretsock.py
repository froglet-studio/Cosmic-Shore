"""A ferret in a sock, with its head out of the top of it and its tail out of the toe, going round the core.

It's taking it with it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ferretsock"
SEED = 1494
NAME = "So That Is Where They All Go"
DESCRIPTION = "There were eleven of them, and they were all odd. She'd had a look down the back of the machine, she'd had the front off. She'd had a man in. She thought that it was her. And then one night she was sat there with the light off and a sock came in. It came along by the skirting board, quite quickly, with a ferret in it. It went over her foot. It went behind the piano. They don't eat them, they haven't got a use for them, they've got to have them, that's all, it's what the name means, it's Latin, it's little thief. They do keys as well. They do anything rubber. It'd got a nest in there with ten socks, and a glove, and a door key, and her good glasses, and it had tucked it all in round the edge. It was very neat. She didn't like to take it."
SUBJECT = "A ferret stealing a sock."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Shutitquickly", "cytoplasm": ("Laundry", "even"), "sky": "Mostofithere"}
ORIGIN = {
    "maker": "living ferrets, and somebody who's always got odd ones",
    "today": "a very small thief with a very long back",
    "needs": "a sock with somebody in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FERRET, WOOL, SOCK = W.TEAMS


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


def sock(w):
    K = curve([at(540, 560, 60), at(690, 260, 40), at(700, -60, 20), at(600, -400, 0), at(330, -640, 0), at(-60, -700, 0), at(-420, -590, 20)], 640, 820, 23); n = len(K)
    tube_(w, K, [(0, 186), (0.35, 176), (0.55, 220), (0.8, 184), (1, 150)], "sock", 34, 15, lambda t, f, i, q: (W.BLUE if q % 2 else WOOL) if i < 4 else WOOL if (0.46 < t < 0.60 and math.cos(f) < 0.2) or t > 0.86 else W.BLUE if i % 6 == 5 else WOOL if i % 6 in (1, 2) else SOCK, Z)
    for q in range(9):                                                     # the hole
        a = q / 9 * math.tau; g = W.unit(K[-1] - K[-2]); s = Z; u = np.cross(g, s); o = s * math.cos(a) + u * math.sin(a); w.part = "thread"; w.rod([K[-1] + g * (20 + 19 * i) + o * (118 + 7 * i + 6 * math.sin(2 * i + q)) for i in range(4 + q % 3)], 15, 13, 19, WOOL if q % 2 else W.BLUE)


def ferret(w):
    N = curve([at(560, 520, 60), at(490, 690, 80), at(320, 800, 120), at(140, 780, 190)], 640, 960, 20); tube_(w, N, [(0, 118), (0.6, 112), (1, 90)], "ferret", 28, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else FERRET, Z)
    c = at(60, 730, 250); f = W.unit(at(-0.78, -0.34, 0.52)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (126, 104, 140), 230, (29, 15, 29), lambda i, d: SOCK if (0.10 < d[2] < 0.62 and d[1] > -0.1) else W.BLUE if i % 13 == 0 else FERRET)
    w.part = "snout"; ball(w, c + f * 126 - u * 22, (s, u, f), (60, 50, 62), 54, (24, 15, 24), lambda i, d: FERRET); w.part = "nose"; w.plate(hold(c + f * 196 - u * 14, 484, 1150), f, u, (30, 24, 26), W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.66 + u * 0.42 + f * 0.70) * 134; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (32, 26, 32), W.BLUE)
        for r, nn in ((14, 4), (42, 9)):
            for i in range(nn):
                b = i / nn * math.tau; h = c + s * m * 104 + u * 70 - f * 36; w.part = "ear"; w.plate(hold(h + (s * math.cos(b) + u * math.sin(b)) * r, 484, 1150), W.unit(f + s * m * 0.4), s * math.cos(b) + u * math.sin(b), (math.tau * r / nn * 0.9, 18, 25), SOCK if r < 20 else FERRET)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + f * (168 - 5 * i) + s * m * (44 + 18 * i) - u * (10 - (j - 1) * (6 + 4 * i)), 484, 1150) for i in range(6)], 8, 8, 18, W.BLUE)
        A = curve([at(420, 700, 60 + 110 * m), at(330, 600, 130 + 150 * m), at(190, 560, 180 + 160 * m)] if m > 0 else [at(400, 860, 20), at(230, 940, 40), at(70, 930, 90)], 520, 1080, 19); w.part = "arm"; w.rod(list(A), 62, 56, 19, lambda i, *_: W.BLUE if i == len(A) - 2 else SOCK)
    T = curve([at(-420, -590, 20), at(-650, -420, 40), at(-760, -120, 60), at(-720, 200, 60), at(-600, 420, 60)], 640, 860, 21); tube_(w, T, [(0, 88), (0.5, 74), (1, 24)], "tail", 26, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else FERRET, Z)


def loot(w):
    for i in range(-12, 13):                                               # behind the piano
        for j in range(-8, 9):
            p = at(80 * i + 40 * (j % 2), -960, 78 * j); w.part = "floor"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (75, 15, 71), W.BLUE if j % 4 == 0 else WOOL)
    k = at(-620, -760, 380); w.part = "key"
    for i in range(12):
        a = i / 12 * math.tau; w.plate(k + ring(a, 62), Z, ring(a, 1), (30, 26, 24), W.BLUE if i % 4 == 0 else FERRET)
    w.rod([k + at(74 + 20 * i, 0, 0) for i in range(9)], 26, 26, 20, FERRET); w.rod([k + at(214, -22 - 18 * i, 0) for i in range(3)], 22, 24, 18, FERRET); w.rod([k + at(170, -22 - 18 * i, 0) for i in range(2)], 22, 24, 18, FERRET)
    g = at(330, -930, 440); w.part = "glasses"                             # her good glasses
    for m in (-1, 1):
        for i in range(16):
            a = i / 16 * math.tau; w.plate(g + at(92 * m, 74, 0) + ring(a, 66), Z, ring(a, 1), (25, 22, 20), FERRET)
        w.rod([g + at(164 * m, 84, -14 - 20 * i) for i in range(7)], 14, 18, 20, FERRET)


def build(w):
    sock(w)
    ferret(w)
    loot(w)
    B.first(w, "eye", "nose", "whisker", "snout", "ear", "arm", "head", "ferret", "tail", "thread", "sock", "key", "glasses", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 800, 1080).tolist(), "target": at(100, 700, 200).tolist(), "fov": 76},
    "key": {"pos": at(-420, -560, 1120).tolist(), "target": at(-540, -740, 380).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Rootvole", "Space"))]
HIVES = []
