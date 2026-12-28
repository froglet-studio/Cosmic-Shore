"""Two storks on their nest with the core between them, throwing their heads right back and rattling.

It's how they say hello.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "storkclatter"
SEED = 1448
NAME = "They Do This Every Time He Comes In"
DESCRIPTION = "They haven't got a voice. There's a bit missing where it goes. So when he gets home, even if he's only been out for a stick, they both put their heads back until they're lying along their own backs, upside down, and bang their bills together like somebody running a ruler along the railings. You can hear it in the next village. It might go on for a minute. It's the same nest as last year and it weighs as much as a cow. He gets here first, in March, all the way from Africa, and tidies, and he waits. She wasn't with him. They don't spend the winter together, they've never discussed it. Then one morning there's a speck, and he stands up and puts his head back."
SUBJECT = "Two white storks bill-clattering in greeting on a chimney nest."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Iusuallycutitup", "cytoplasm": ("Ringing", "even"), "sky": "Steeples"}
ORIGIN = {
    "maker": "living storks, and a roof for them to be noisy on",
    "today": "a hello from somebody with no voice",
    "needs": "a chimney with a nest on it as big as a bed",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STORK, NEST, BILL = W.TEAMS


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


def stork(w, m):
    P = curve([at(980 * m, 90, -10), at(820 * m, 110, 0), at(650 * m, 170, 10), at(545 * m, 280, 20)], 590, 1010, 23); tube_(w, P, [(0, 36), (0.3, 118), (0.7, 142), (1, 96)], "stork", 34, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else STORK, Z)
    N = curve([P[-1], at(430 * m, 440, 40), at(400 * m, 620, 60), at(450 * m, 770, 70), at(580 * m, 810, 70)], 590, 1010, 21); tube_(w, N, [(0, 88), (0.3, 50), (1, 42)], "neck", 26, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else STORK, Z)
    c = N[-1] + at(66 * m, -26, 6); f = W.unit(at(0.86 * m, -0.50, 0.10)); s = Z; u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (72, 74, 88), 80, (27, 16, 27), lambda i, d: W.BLUE if i % 11 == 0 else STORK)
    for q in (-1, 1):                                                      # open, or shut, you can't see which
        d = W.unit(f + u * 0.085 * q); w.part = "bill"; w.rod([hold(c + d * (84 + 22 * i) + u * 13 * q, 474, 1135) for i in range(21)], 36, 40, 22, lambda i, *_: W.BLUE if i % 6 == 5 else BILL, taper=lambda t: 1.35 - 0.95 * t)
    w.part = "eye"; w.plate(hold(c + Z * 76 + f * 14, 474, 1140), Z, f, (34, 22, 30), NEST); w.plate(hold(c + Z * 94 + f * 14, 474, 1140), Z, f, (17, 17, 17), W.BLUE)
    for j in range(7):                                                     # black in the wing, for best
        for z in (-1, 1):
            w.part = "wing"; V = [at((600 + 25 * i) * m, 300 - 24 * j - 9 * i + 0.5 * j * i * 0.4, z * (146 - 7 * j)) for i in range(17 - j)]; w.rod([hold(v, 474, 1125) for v in V], 23, 13, 25, lambda i, *_, j=j: NEST if i > 8 - j * 0.3 else W.BLUE if i == 4 else STORK, normal=Z)
    for z in (-1, 1):
        L = curve([at(690 * m, 60, 50 * z), at(730 * m, -110, 60 * z), at(690 * m, -290, 70 * z)], 590, 1000, 21); w.part = "leg"; w.rod(list(L), 28, 28, 21, lambda i, *_: W.BLUE if i == len(L) // 2 else BILL)


def nest(w):
    for i in range(430):                                                   # sticks, and other things
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; y = -300 - 330 * t; r = (900 - 260 * t) * (0.80 + 0.2 * ((i * 0.5698) % 1)); c = at(r * math.cos(a), y, r * 0.86 * math.sin(a)); g = W.unit(at(-math.sin(a), 0.35 * math.sin(2.7 * i), math.cos(a)) + at(math.cos(a), 0, math.sin(a)) * 0.45 * math.sin(4.1 * i)); L = 5 + i % 4; V = [v for v in [c + g * 27 * (j - L / 2) for j in range(L)] if 500 < np.linalg.norm(v) < 1108]; w.part = "stick"
        if len(V) > 2:
            w.rod(V, 21, 21, 27, lambda j, *_: W.BLUE if j == 0 and i % 4 == 0 else NEST)
    for i in range(90):
        a = i * W.GOLDEN; r = 640 * math.sqrt((i + 0.5) / 90); p = at(r * math.cos(a), -470 + 0.0002 * r * r, r * 0.86 * math.sin(a)); w.part = "lining"; w.plate(hold(p, 474, 1100), Y, ring(1.7 * i, 1), (62, 16, 54), W.BLUE if i % 8 == 0 else STORK if i % 3 == 0 else NEST)
    for i in range(26):                                                    # the chimney
        for j in range(8):
            a = (i + 0.5 * (j % 2)) / 26 * math.tau; p = at(330 * math.cos(a), -700 - 46 * j, 330 * math.sin(a)); w.part = "chimney"
            if np.linalg.norm(p) < 1108:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (70, 20, 38), W.BLUE if (i + 3 * j) % 9 == 0 else BILL)


def build(w):
    for m in (-1, 1):
        stork(w, m)
    nest(w)
    B.first(w, "eye", "bill", "head", "neck", "wing", "stork", "leg", "lining", "stick", "chimney")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(640, 900, 900).tolist(), "target": at(760, 680, 80).tolist(), "fov": 76},
    "nest": {"pos": at(160, -160, 1100).tolist(), "target": at(100, -420, 420).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shoebill", "Mass"), ("Swallow", "Time"), ("Hobby", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
