"""A Christmas tree with its front open and the core in the middle of it, and a very small owl that came with it.

It went to New York. It hadn't asked to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owltree"
SEED = 1590
NAME = "It Came With the Tree"
DESCRIPTION = "It was asleep. That's all it did. It'd found a nice tree, it was seventy-five foot, it was a Norway spruce, and it got in next to the trunk where it's dark and shut its eyes. And it woke up on a lorry. They'd wrapped it up, branches and all, it was three days, it'd gone a hundred and seventy miles with nothing to eat. And there's a man up a ladder in the middle of New York undoing the string and there's a face. It's about as big as a cup of tea. He thought it was a baby. It's not a baby, that's how big they come. So he put it in a box with his jumper, and his wife knew a lady. It had mice. It had a lot of mice. And after a week they took it out at dusk where there's some proper trees and they opened the box, and off it went, and it didn't look round. They've got the tree up now with fifty thousand lights on it. It's a good tree. There's a hole by the trunk about as big as a cup of tea."
SUBJECT = "Rockefeller the saw-whet owl found in the Rockefeller Center Christmas tree in November 2020, spruce, baubles, star."
PARTS = {"nucleus": "Bud", "membrane": "Postroom", "cytoplasm": ("Star", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living owl, and a tree on a lorry",
    "today": "somebody who was asleep",
    "needs": "the middle of New York, in November 2020",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, BAUBLE, OWL = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def tree(w):
    for q in range(7):                                                     # tier on tier, open at the front
        for k in range(5):
            y = -640 + 232 * q - 42 * (k - 2); R = 900 * (980 - y) / 1680 - 60 + 46 * k; n = max(6, int(math.tau * R / 84))
            for i in range(n):
                a = (i + 0.5 * (k % 2)) / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R + Y * y
                if (o @ Z > 0.66 and -430 < y < 440) or not 490 < np.linalg.norm(p) < 1125:
                    continue
                w.part = "bough"; w.plate(p, W.unit(o + Y * 0.55), W.unit(Y - o * 0.75), (74, 4, 66), W.BLUE if k == 4 and i % 2 == 0 else TREE)
                if k == 4 and (i + q) % 3 == 0 and np.linalg.norm(p) < 1040:
                    w.part = "bauble"; ball(w, p + o * 62 - Y * 50, (X, Y, Z), (44, 44, 44), 22, (32, 18, 32), lambda i1, d: W.BLUE if d[1] > 0.6 else BAUBLE)
    w.part = "trunk"
    for i in range(6):
        for j in range(10):
            a = j / 10 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(Y * (-1010 + 52 * i) + o * 74, o, Y, (40, 20, 48), W.BLUE if (i + 2 * j) % 7 == 0 else BAUBLE)
    w.part = "star"
    for i in range(10):
        a = i / 10 * math.tau; d = X * math.sin(a) + Y * math.cos(a); rd(w, [Y * 985 + d * (20 + 26 * j) + Z * 10 for j in range(4 if i % 2 == 0 else 2)], 30, 24, 25, lambda j, *_: W.BLUE if j == 0 else BAUBLE)


def owl(w):
    B0 = [at(700 - 128 * i, -330 - 5 * i * i * 0.4, 560 + 6 * i) for i in range(10)]; w.part = "perch"; rd(w, B0, 46, 24, 120, lambda i, *_: W.BLUE if i % 4 == 3 else TREE)
    b = at(230, -120, 640); f = W.unit(at(0.16, 0.05, 0.98)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    w.part = "body"; ball(w, b - u * 60, (s, u, f), (150, 176, 128), 260, (33, 36, 33), lambda i, d: (W.BLUE if int((d[0] + 2) * 7) % 2 else OWL) if d[2] > 0.25 else W.BLUE if i % 12 == 0 else OWL); c = b + u * 170; w.part = "head"; ball(w, c, (s, u, f), (176, 146, 132), 260, (33, 34, 33), lambda i, d: W.BLUE if i % 13 == 0 else OWL)
    for m in (-1, 1):
        o = W.unit(s * m * 0.46 + f * 0.90 + u * 0.04); e = c + s * m * 76 + f * 118 + u * 6; disc_(w, e, o, 82, W.BLUE, "dish", 13, 18); disc_(w, e + o * 24, o, 50, BAUBLE, "eye", 9, 20); w.part = "pupil"; w.plate(e + o * 48, o, u, (38, 20, 38), W.BLUE)
        w.part = "wing"; rd(w, [b + s * m * (150 - 3 * i) + u * (70 - 34 * i) - f * 10 for i in range(8)], 96, 20, 34, lambda i, *_: W.BLUE if i % 3 == 2 else OWL, normal=s * m, taper=lambda t: 1.1 - 0.7 * t); w.part = "foot"
        for j in (-1, 0, 1):
            rd(w, [b - u * 236 + s * (m * 62 + 22 * j) + f * (60 + 19 * i) - u * (4 * i * i) for i in range(4)], 18, 18, 20, BAUBLE)
        w.part = "brow"; w.rod([c + s * m * (14 + 24 * i) + u * (52 + 17 * i) + f * (142 - 6 * i) for i in range(5)], 24, 20, 27, OWL)
    w.part = "bill"; w.rod([c - u * (4 + 19 * i) + f * (150 + 4 * i) for i in range(4)], 34, 30, 20, BAUBLE, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    owl(w)
    tree(w)
    B.first(w, "bill", "pupil", "eye", "dish", "brow", "foot", "wing", "head", "body", "perch", "star", "bauble", "bough", "trunk")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "owl": {"pos": at(330, 60, 1160).tolist(), "target": at(270, 0, 620).tolist(), "fov": 80},
    "star": {"pos": at(-460, 900, 740).tolist(), "target": at(0, 760, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
