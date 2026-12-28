"""A nightjar sitting on the core on the ground, looking exactly like the ground.

There's nothing there. You can go home.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "nightjaregg"
SEED = 1422
NAME = "Mind Where You Put Your Feet"
DESCRIPTION = "There isn't a nest. She's just put it down on the floor. She's put herself down on top of it and she's gone. She's bark and dead leaves and a bit of old fern, and she's shut her eyes, because that's the only part of her that shines, and she'll let you walk right up. She'll let you put your boot down next to her. If it's going to be on top of her she'll go off like a firework and flop about with a broken wing until you've followed her all the way over there, and then it'll be better. At night she opens her mouth and you see that it's most of her. She was supposed to milk goats with it. He's on a post somewhere making a noise like a small motorbike that's two fields away. He can do nineteen hundred notes a minute. She's heard them."
SUBJECT = "A nightjar sitting on her egg on the ground, camouflaged among dead leaves."
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Autumn", "cytoplasm": ("Understorey", "even"), "sky": "Fairyring"}
ORIGIN = {
    "maker": "living nightjars, and a wood with an untidy floor",
    "today": "a bird that has dressed as the floor",
    "needs": "a clearing where you ought to look down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, LITTER, BARK = W.TEAMS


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


def bird(w):
    P = curve([at(-560, 380, -30), at(-330, 580, -20), at(-20, 680, 0), at(300, 680, 20), at(520, 610, 40)], 620, 900, 24); n = len(P); tube_(w, P, [(0, 86), (0.35, 176), (0.75, 196), (1, 158)], "bird", 38, 12, lambda t, f, i, q: PALE if (i + 2 * q) % 7 == 0 else W.BLUE if (3 * i + q) % 11 == 0 else BARK)
    c = at(660, 560, 90); f = W.unit(at(0.86, -0.10, 0.50)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (166, 126, 168), 170, (35, 17, 35), lambda i, d: PALE if abs(d[0]) < 0.16 and d[1] > 0.2 else W.BLUE if i % 11 == 0 else BARK)
    for q in range(-9, 10):                                                # a mouth that goes most of the way round, shut
        a = q * 0.145; o = f * math.cos(a) + s * math.sin(a); w.part = "gape"; w.plate(hold(c + o * 178 * (1.0) - u * 34, 474, 1140), W.unit(o), s * math.cos(a) - f * math.sin(a), (26, 22, 15), LITTER)
        if abs(q) > 1:
            w.part = "bristle"; w.rod([hold(c + o * (188 + 20 * i) - u * (26 - 7 * i), 474, 1140) for i in range(4)], 10, 12, 19, PALE)
    w.part = "bill"; w.rod([hold(c + f * (182 + 17 * i) - u * (14 + 7 * i), 474, 1140) for i in range(3)], 34, 24, 17, LITTER, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.86 + u * 0.36 + f * 0.40); t = W.unit(np.cross(u, o)); b = np.cross(o, t); w.part = "eye"   # very nearly shut
        for q in range(-3, 4):
            w.plate(hold(c + o * 166 + t * 21 * q - b * (12 - 1.5 * q * q), 474, 1140), o, t, (15, 26, 20), W.BLUE); w.plate(hold(c + o * 164 + t * 23 * q + b * (16 - 1.8 * q * q), 474, 1140), o, t, (22, 24, 22), PALE)
        for r in range(6):                                                 # folded wings, longer than she is
            for j in range(17 - r):
                t1 = 0.86 - 0.052 * j; i0 = max(0, min(n - 1, int(max(0, t1) * (n - 1)))); ext = max(0, -t1) * 760; p = P[i0] + (P[0] - P[2]) / np.linalg.norm(P[0] - P[2]) * ext; rad = float(np.interp(max(0, t1), [0, 0.35, 0.75, 1], [86, 176, 196, 158])) + 20; an = 0.45 + 0.33 * r; o1 = W.unit(P[i0]); d = o1 * math.cos(an) + Z * m * math.sin(an); g = W.unit(P[min(n - 1, i0 + 1)] - P[max(0, i0 - 1)]); w.part = "wing"
                w.plate(hold(p + d * rad, 474, 1120), W.unit(d + g * 0.18), g, (56, 15, 40), PALE if (j + 2 * r) % 6 == 0 else W.BLUE if (j * 3 + r) % 10 == 0 else LITTER if (j + r) % 3 == 0 else BARK)
    g = W.unit(P[0] - P[2])
    for j in range(-4, 5):
        w.part = "tail"; w.rod([hold(P[0] + g * (60 + 26 * i) + Z * j * (17 + 3 * i) + Y * (18 - 4 * abs(j)), 474, 1115) for i in range(13 - abs(j) // 2)], 30, 14, 26, lambda i, *_, j=j: PALE if (i + abs(j)) % 5 == 4 else W.BLUE if i % 5 == 0 else BARK, normal=W.unit(np.cross(g, Z)))


def litter(w):
    for q in range(330):                                                   # what she looks like
        a = q * W.GOLDEN; r = 1040 * math.sqrt((q + 0.5) / 330); y = -470 + 34 * math.sin(3 * q) - 0.00040 * r * r; c = at(r * math.cos(a), y, r * math.sin(a))
        if not 520 < np.linalg.norm(c) < 1080:
            continue
        b = 2.4 * q; g = W.unit(at(math.cos(b), 0.30 * math.sin(1.7 * q), math.sin(b))); s = W.unit(np.cross(g, Y + 0.3 * at(math.sin(q), 0, math.cos(q)))); nrm = np.cross(s, g); C = PALE if q % 6 == 0 else BARK if q % 9 == 0 else LITTER; w.part = "leaf"
        for k in range(-2, 3):
            ww = (22, 40, 46, 38, 20)[k + 2]
            w.plate(hold(c + g * 25 * k + nrm * 3 * k * k, 480, 1108), W.unit(nrm - g * 0.2 * k), g, (ww * 1.25, 13, 25), W.BLUE if k == 0 and q % 3 == 0 else C)
    for q in range(5):                                                     # sticks
        a = 0.6 + 1.26 * q; r = 720; c = at(r * math.cos(a), -600, r * math.sin(a)); g = W.unit(at(-math.sin(a + 0.4), 0.05, math.cos(a + 0.4))); w.part = "stick"; w.rod([v for v in [c + g * 27 * i + Y * 8 * math.sin(i) for i in range(-9, 10)] if 500 < np.linalg.norm(v) < 1105], 34, 34, 27, lambda i, *_: W.BLUE if i % 5 == 4 else BARK)
    for q in range(3):                                                     # and a fern, standing about
        a = (2.6, 5.6, 4.4)[q]; b0 = at(760 * math.cos(a), -690, 760 * math.sin(a))
        for j in range(6):
            t = j / 6 * math.tau; d = at(math.cos(t), 0, math.sin(t)); K = [b0 + d * 27 * i + Y * (44 * i - 2.6 * i * i) for i in range(1, 11)]; K = [v for v in K if 500 < np.linalg.norm(v) < 1100]; w.part = "fern"
            for i, v in enumerate(K):
                w.plate(v, W.unit(Y - d * 0.4), np.cross(Y, d), (24, 12, 92 - 7 * i), W.BLUE if i % 4 == 3 else LITTER)


def build(w):
    bird(w)
    litter(w)
    B.first(w, "eye", "bill", "gape", "bristle", "head", "wing", "tail", "bird", "stick", "fern", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 560, 900).tolist(), "target": at(660, 570, 90).tolist(), "fov": 74},
    "floor": {"pos": at(-300, -160, 1080).tolist(), "target": at(-160, -460, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
