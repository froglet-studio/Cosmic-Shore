"""A marmoset with a ruff of white hair, its striped tail wound all the way round the core, and a baby on each shoulder.

He is the father. She has gone for something to eat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "marmoset"
SEED = 1369
NAME = "He Has Them Until Six"
DESCRIPTION = "There are always two. They weigh a quarter of what she does, it's as if you'd had a pair of eight year olds, so she hands them over. He's got one on each side with a fist in his hair. He carries them all day, up and down, along the thin bits, over the gaps, and he can't put them down because there's nowhere that is down. He gives them back at mealtimes. They're sticky. They have a good look at whatever he's eating and then they've got it. He puts on weight before they're born, he does it to be ready, and he has lost it all again by the second week. He's a very small person with an enormous amount of hair, and he looks at you as if you'd said that he was babysitting."
SUBJECT = "A common marmoset father carrying twin babies, with white ear tufts and a ringed tail."
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Justthefringe", "cytoplasm": ("Orchard", "even"), "sky": "Skylights"}
ORIGIN = {
    "maker": "living marmosets, two at a time",
    "today": "a father who does the carrying",
    "needs": "thin branches with nowhere to put anything down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUFT, BABY, FUR = W.TEAMS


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


def head(w, c, k, C, tuft):
    """Face on. A dark mask, two eyes close together, and hair out of both ears."""
    f = Z; u = Y; R = int(150 * k)
    for r in range(0, R, max(20, int(29 * k ** 0.5))):
        m = max(1, int(math.tau * r / 34))
        for q in range(m):
            t = q / m * math.tau; x, y = r * math.cos(t), r * math.sin(t); z = 90 * k * (1 - (r / R) ** 2); w.part = "face"
            w.plate(hold(c + X * x + u * y * 1.08 + f * z, 474, 1140), W.unit(f + (X * x + u * y) / R * 0.9), at(-math.sin(t), math.cos(t), 0), (27, 15, 31), W.BLUE if (abs(x) < 24 * k and y > 40 * k) else C)
    for m in (-1, 1):
        e = c + X * m * 52 * k + u * 18 * k + f * 108 * k; w.part = "eye"
        for r, z, D in ((0, 34, W.BLUE), (27, 22, TUFT)) if k > 0.7 else ((0, 26, TUFT),):
            n = max(1, int(math.tau * r / 26))
            for q in range(n):
                t = q / n * math.tau; w.plate(hold(e + (X * math.cos(t) + u * math.sin(t)) * r + f * z, 474, 1150), f, X, (26, 22, 26), D)
        for j in range(tuft):                                              # hair, sideways
            a = (j / (tuft - 1) - 0.5) * 2.1 + 0.12; d = W.unit(at(m * math.cos(a), math.sin(a), 0.25 - 0.1 * (j % 2))); L = int((8 if k > 0.7 else 3) - 2 * abs(a)); w.part = "tuft"
            w.rod([hold(c + d * (150 * k + 14 + 26 * i), 474, 1140) for i in range(max(3, L))], 30 * k + 8, 13, 25, lambda i, *_, L=max(3, L): W.BLUE if i == L - 1 else TUFT, normal=Z)
    for i in range(3):
        w.part = "mouth"; w.plate(hold(c + X * (i - 1) * 25 * k - u * (62 - 5 * abs(i - 1)) * k + f * 112 * k, 474, 1145), W.unit(f - u * 0.3), X, (15, 20, 25 * k), TUFT if i != 1 else W.BLUE)


def father(w):
    P = curve([at(0, 700, 180), at(130, 560, 60), at(420, 520, -40), at(640, 300, 0)], 590, 1000, 26); n = len(P); W_ = [(0, 104), (0.3, 142), (0.75, 128), (1, 72)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 36, 12, lambda t, f, i, q: ("body", W.BLUE if i % 5 == 4 else FUR))
    head(w, at(0, 800, 330), 1.0, FUR, 11)
    r0 = 690; T = [at((r0 + 34 * i / 40) * math.cos(0.42 - i * 0.0385), (r0 + 34 * i / 40) * math.sin(0.42 - i * 0.0385), 20 + 1.7 * i) for i in range(134)]; k = len(T); V = [(0, 78), (0.5, 70), (1, 54)]
    a = B.Body(B.path(T), V, V, back=Z); skin(w, a, k, 28, 11, lambda t, f, i, q: ("tail", TUFT if (i // 5) % 2 else FUR))
    for K in ([at(-90, 600, 210), at(-330, 640, 260), at(-470, 500, 260), at(-560, 420, 160)], [at(120, 560, 210), at(330, 520, 330), at(430, 380, 320), at(520, 280, 210)]):
        Q = curve(K, 520, 1050, 25); U = [(0, 62), (0.5, 46), (1, 40)]; h = B.Body(B.path(Q), U, U, back=Z); skin(w, h, len(Q), 25, 14, lambda t, f, i, q: ("arm", W.BLUE if i % 5 == 4 else FUR)); g = W.unit(Q[-1] - Q[-3]); s = W.unit(np.cross(Z, g))
        for j in range(-2, 3):
            w.part = "hand"; w.rod([hold(Q[-1] + W.unit(g + s * 0.35 * j) * (30 + 23 * i), 474, 1130) for i in range(4)], 18, 16, 22, lambda i, *_: W.BLUE if i == 3 else TUFT)


def twins(w):
    for m, dy in ((-1, 0), (1, 34)):
        c = at(m * 345, 830 + dy, 210); head(w, c, 0.60, BABY, 5)
        P = curve([c - Z * 40, c + at(m * 60, -120, -60), c + at(m * 10, -210, -40)], 560, 1080, 25); V = [(0, 66), (0.5, 84), (1, 40)]; b = B.Body(B.path(P), V, V, back=Z); skin(w, b, len(P), 27, 24, lambda t, f, i, q: ("baby", W.BLUE if i % 4 == 3 else BABY))
        for j in range(3):                                                 # a fist in his hair
            w.part = "fist"; w.rod([hold(c + at(-m * (70 + 25 * i), -70 - 16 * j - 4 * i, 90 - 10 * i), 474, 1140) for i in range(6)], 16, 22, 24, lambda i, *_: W.BLUE if i == 5 else BABY)


def branches(w):
    for K, _ in (([at(-1080, 180, -40), at(-760, 400, -60), at(-430, 560, -130), at(-60, 640, -200), at(340, 620, -230), at(760, 700, -260)], 0), ([at(1060, 60, -60), at(780, 220, -120), at(500, 420, -190)], 1), ([at(-1010, -420, -100), at(-780, -640, 40), at(-420, -840, 80), at(60, -920, 60), at(520, -880, 0), at(900, -600, -60)], 2)):
        Q = curve(K, 500, 1110, 27); w.part = "branch"; w.rod(Q, 58, 58, 26, lambda i, *_: W.BLUE if i % 7 == 6 else BABY)
        for q in range(2, len(Q) - 1, 3):                                  # leaves
            g = W.unit(Q[q + 1] - Q[q - 1]); d = W.unit(np.cross(g, Z) * (1 if q % 2 else -1) + g * 0.5 - Z * 0.3); w.part = "leaf"
            w.rod([hold(Q[q] + d * (44 + 25 * i), 480, 1130) for i in range(6)], 52, 14, 24, lambda i, *_: W.BLUE if i == 2 else BABY, taper=lambda t: 0.35 + 1.0 * math.sin(math.pi * min(1, t + 0.1)), normal=Z)


def build(w):
    father(w)
    twins(w)
    branches(w)
    B.first(w, "eye", "mouth", "face", "fist", "hand", "tuft", "baby", "arm", "tail", "body", "leaf", "branch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-120, 860, 1110).tolist(), "target": at(0, 790, 300).tolist(), "fov": 80},
    "tail": {"pos": at(300, -760, 960).tolist(), "target": at(200, -480, 80).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
