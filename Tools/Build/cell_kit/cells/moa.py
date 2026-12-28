"""A moa standing over the core, and the core is the egg, and he is deciding how to sit on it.

The shell is about as thick as a fingernail.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moa"
SEED = 1357
NAME = "He Is Going to Have to Be Very Careful"
DESCRIPTION = "She weighs as much as a piano, and she's gone. It is his job. He is a lot smaller, but he's not small, he is the size of a big dog, on stilts. And the egg is as big as a football and the shell is so thin that you could put your thumb through it. Nobody has told him this. He has been walking round it since the morning. If he sits, there is a noise that he doesn't want to hear. If he doesn't sit it'll get cold. There were birds that had no wings at all, not even little ones, and this was one, so he can't even put his arms out. He bends his knees a bit. He stops. He stands up again. There's all day."
SUBJECT = "A male moa, the extinct giant flightless bird of New Zealand, about to sit on a very thin-shelled egg."
PARTS = {"nucleus": "Shortarms", "membrane": "Dinoswamp", "cytoplasm": ("Understorey", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "moa, which nobody has seen for six hundred years",
    "today": "a creature that has to be gentle with a thing far too thin for it",
    "needs": "a nest with something in it that breaks if you land too hard",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NEST, LEG, FEATHER = W.TEAMS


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


def bird(w):
    P = curve([at(-560, 610, -60), at(-330, 760, -40), at(0, 800, -20), at(300, 730, 0), at(480, 620, 30)], 700, 960, 27); n = len(P); W_ = [(0, 90), (0.25, 215), (0.55, 235), (0.85, 170), (1, 96)]
    b = B.Body(B.path(P), W_, W_, back=Y); skin(w, b, n, 44, 11, lambda t, f, i, q: ("body", W.BLUE if (i + 2 * q) % 9 == 0 else FEATHER))
    for i in range(230):                                                   # feathers like hair, hanging down all round
        t = 0.05 + 0.90 * ((i * 0.618) % 1); fi = 2.5 * (((i * 0.7549) % 1) * 2 - 1); q0 = b.at(t, fi, 12); o = W.unit(q0 - P[int(t * (n - 1))]); d = W.unit(o * 0.6 - X * 0.35 - Y * 0.75); L = 3 + i % 3; w.part = "feather"
        w.rod([hold(q0 + d * (12 + 24 * j) + o * 5 * j, 474, 1130) for j in range(L)], 20, 13, 23, lambda j, *_, L=L: W.BLUE if j == L - 1 else FEATHER)
    N = curve([P[-1] + at(20, 0, 10), at(690, 680, 170), at(790, 590, 330), at(690, 450, 500), at(500, 370, 590)], 560, 1040, 25); k = len(N); V = [(0, 88), (0.3, 58), (0.7, 44), (1, 42)]
    a = B.Body(B.path(N), V, V, back=X); skin(w, a, k, 27, 16, lambda t, f, i, q: ("neck", W.BLUE if i % 6 == 5 else FEATHER if t < 0.7 else LEG))
    f = W.unit(at(-0.72, -0.66, -0.05)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); c = N[-1] + f * 26; w.part = "head"
    ball(w, hold(c, 540, 1080), (s, u, f), (56, 50, 72), 56, (24, 19, 24), lambda i, d: W.BLUE if i % 9 == 0 else LEG)      # having a look at it
    for i in range(4):
        w.part = "bill"
        w.plate(hold(c + f * (72 + 20 * i) - u * (3 + 5 * i), 474, 1130), u, f, (52 - 9 * i, 32, 19), W.BLUE if i == 3 else NEST)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + s * m * 56 + u * 14 + f * 16, 474, 1140), s * m, f, (25, 24, 25), NEST)
        L = W.resample(np.array([at(-110 + 520 * m, 560, 40), at(690 * m, 240, 150), at(600 * m, -190, 60), at(620 * m, -560, 130)]), 27); L = [hold(v, 560, 1080) for v in L]; k = len(L); U = [(0, 150), (0.3, 112), (0.42, 66), (0.5, 60), (0.9, 52), (1, 62)]
        a = B.Body(B.path(L), U, U, back=Z); skin(w, a, k, 31, 16, lambda t, f_, i, q: ("leg", W.BLUE if i % 5 == 4 else FEATHER if t < 0.30 else LEG))
        for t in (-0.75, 0, 0.75, 3.0):                                     # feet
            d = at(math.sin(t), -0.10, math.cos(t)); w.part = "toe"; J = 8 if abs(t) < 1 else 4
            w.rod([hold(L[-1] + d * (30 + 26 * i) - Y * 40 + Y * 9 * math.sin(math.pi * i / J), 474, 1130) for i in range(J)], 44, 38, 25, lambda i, *_, J=J: W.BLUE if i == J - 1 else LEG, taper=lambda t_: 1.2 - 0.6 * t_)


def nest(w):
    for ring_ in range(9):                                                 # twigs, bitten off short, laid round and round
        r = 480 + 46 * ring_; k = int(math.tau * r / 88); y = -560 + 21 * abs(ring_ - 4) - 40 * ring_ / 8 + 90 * math.exp(-((ring_ - 1.5) / 1.6) ** 2)
        for q in range(k):
            t = (q + 0.37 * ring_) / k * math.tau; j = 0.35 * math.sin(q * 2.4 + ring_); g = at(-math.sin(t + j), 0.16 * math.sin(q * 1.9), math.cos(t + j)); p = at(r * math.cos(t), y, r * math.sin(t)); w.part = "twig"
            if 480 < np.linalg.norm(p) < 1120:
                w.plate(p, Y, g, (27, 24, 80), W.BLUE if (q + ring_) % 6 == 0 else NEST)
    for ring_ in range(5):
        r = 200 + 80 * ring_; k = int(math.tau * r / 80)
        for q in range(k):
            t = q / k * math.tau; p = at(r * math.cos(t), -640 + 14 * math.sin(q + ring_), r * math.sin(t)); w.part = "twig"; w.plate(hold(p, 474, 1120), Y, at(-math.sin(t + 0.3), 0, math.cos(t + 0.3)), (56, 20, 70), W.BLUE if (q + ring_) % 5 == 0 else NEST)
    for q in range(9):                                                     # tree ferns at the edge of the clearing
        t = math.pi * (1.08 + 0.84 * q / 8); c = at(900 * math.cos(t), -330 + 60 * (q % 3), 760 * math.sin(t)); w.part = "fern"
        Q = [v for v in (c - Y * (300 - 31 * i) for i in range(10)) if 620 < np.linalg.norm(v) < 1120]
        if len(Q) > 3:
            w.rod(Q, 34, 32, 29, lambda i, *_: W.BLUE if i % 4 == 3 else LEG)
        for h in range(9):
            b_ = h / 9 * math.tau; d = at(math.cos(b_), 0, math.sin(b_)); Q = [v for v in (c + d * (24 + 26 * i) + Y * (30 + 15 * i - 3.2 * i * i) for i in range(8)) if 500 < np.linalg.norm(v) < 1125]
            if len(Q) > 3:
                w.rod(Q, 40, 13, 25, lambda i, *_: W.BLUE if i > 5 else NEST, normal=Y)


def build(w):
    bird(w)
    nest(w)
    B.first(w, "eye", "bill", "head", "toe", "neck", "leg", "feather", "body", "fern", "twig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 300, 1000).tolist(), "target": at(640, 160, 400).tolist(), "fov": 76},
    "feet": {"pos": at(-820, -300, 880).tolist(), "target": at(-600, -420, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Macaw", "Space"))]
HIVES = []
