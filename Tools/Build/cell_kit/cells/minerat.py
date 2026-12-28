"""A rat with its nose on the core and its tail all the way round underneath, on a rope, in a field full of little flags.

It doesn't weigh enough to set it off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "minerat"
SEED = 1374
NAME = "He Has Found Another One"
DESCRIPTION = "He's a very large rat from Tanzania and he can smell a teaspoon of it through a foot of earth. He goes along a rope, up and back, up and back, and when he stops, and scratches, everybody else stops too. Then he looks round for his banana. A person with a machine would do a tennis court in four days, because of all the nails and bottle tops, and he does it before breakfast. He doesn't care about bottle tops. He found a hundred, more or less, in Cambodia, and people have got a school there now, and some goats. They gave him a gold medal, a real one, a very small one, on a ribbon. He tried to eat it. He retired when he was seven, he was getting slow, and he had earned it."
SUBJECT = "Magawa, the African giant pouched rat trained to sniff out landmines in Cambodia, who was given a gold medal."
PARTS = {"nucleus": "Cheeseboard", "membrane": "Bothends", "cytoplasm": ("Tomb", "knot"), "sky": "Onemorefurrow"}
ORIGIN = {
    "maker": "living pouched rats, and somebody with a banana",
    "today": "a small creature that makes a field safe to walk in",
    "needs": "a field that you have to be told about before you go in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MEDAL, GROUND, RAT = W.TEAMS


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


def rat(w):
    P = curve([at(620, 330, 60), at(520, 600, 60), at(230, 750, 70), at(-120, 740, 80), at(-430, 620, 100), at(-600, 430, 130)], 600, 1000, 27); n = len(P); W_ = [(0, 96), (0.14, 186), (0.36, 206), (0.66, 168), (0.86, 122), (1, 106)]
    b = B.Body(B.path(P), W_, W_, back=Y); skin(w, b, n, 42, 6, lambda t, f, i, q: ("rat", W.BLUE if (i * 5 + q * 3) % 16 == 0 or i % 8 == 7 else RAT))
    H = curve([P[-1] + at(-10, -14, 4), at(-690, 270, 180), at(-640, 100, 190), at(-545, -10, 170)], 560, 1050, 24); k = len(H); V = [(0, 116), (0.3, 122), (0.7, 74), (1, 34)]
    h = B.Body(B.path(H), V, V, back=Z); skin(w, h, k, 31, 9, lambda t, f, i, q: ("head", W.BLUE if i % 6 == 5 else RAT)); g = W.unit(H[-1] - H[-3]); s = W.unit(np.cross(g, Z))
    w.part = "nose"; ball(w, H[-1] + g * 32, (s, np.cross(g, s), g), (36, 36, 34), 20, (24, 20, 24), lambda i, d: W.BLUE if i % 5 == 0 else MEDAL)
    e = h.at(0.40, 0.35, 10); o = W.unit(e - H[int(0.40 * k)])
    for r, z, C in ((0, 26, W.BLUE), (27, 18, MEDAL)):
        m = max(1, int(math.tau * r / 26))
        for q in range(m):
            t = q / m * math.tau; w.part = "eye"; w.plate(hold(e + (g * math.cos(t) + np.cross(o, g) * math.sin(t)) * r + o * z, 474, 1140), o, g, (25, 24, 25), C)
    for m, dz in ((1, 100), (-1, -60)):                                    # ears like two saucers
        c = H[1] + at(-120, 90, dz)
        for r in (0, 30, 60, 88):
            j = max(1, int(math.tau * r / 32))
            for q in range(j):
                t = q / j * math.tau; w.part = "ear"; w.plate(hold(c + at(r * math.cos(t) * 0.9, r * math.sin(t), 0.10 * r), 474, 1135), Z, X, (29, 18, 29), W.BLUE if r == 88 and q % 2 else RAT)
    for j in range(7):                                                     # whiskers
        d = W.unit(s * (0.9 if j % 2 else -0.9) + g * (0.15 * j - 0.6) + Z * 0.5); w.part = "whisker"; w.rod([hold(H[-4] + d * (56 + 25 * i), 474, 1130) for i in range(6)], 11, 11, 24, lambda i, *_: W.BLUE if i % 3 == 2 else MEDAL)
    for K in ([at(-400, 560, 220), at(-520, 380, 330), at(-430, 260, 400)], [at(-330, 540, 60), at(-420, 330, -130), at(-440, 260, -250)], ):
        Q = curve(K, 500, 1060, 24); U = [(0, 74), (0.6, 46), (1, 38)]; a = B.Body(B.path(Q), U, U, back=Z); skin(w, a, len(Q), 26, 15, lambda t, f, i, q: ("arm", W.BLUE if i % 5 == 4 else RAT)); d0 = W.unit(Q[-1] - Q[-3])
        for j in range(-2, 3):                                             # scratching at it
            w.part = "claw"; w.rod([hold(Q[-1] + W.unit(d0 + at(0.30 * j, 0, 0.1)) * (28 + 23 * i), 474, 1130) for i in range(4)], 17, 16, 22, lambda i, *_: W.BLUE if i == 3 else MEDAL)
    Q = curve([at(600, 380, 180), at(780, 300, 220), at(740, 120, 230)], 520, 1060, 25); U = [(0, 110), (0.5, 84), (1, 52)]; a = B.Body(B.path(Q), U, U, back=Z); skin(w, a, len(Q), 31, 15, lambda t, f, i, q: ("arm", W.BLUE if i % 5 == 4 else RAT))
    T = curve([at(650, 260, 20), at(740, -60, 30), at(640, -420, 50), at(280, -680, 70), at(-160, -720, 90), at(-560, -520, 110), at(-760, -230, 120)], 560, 1000, 26); w.part = "tail"      # and half of it is white
    w.rod(T, 66, 62, 25, lambda i, *_, L=len(T): W.BLUE if i % 4 == 3 else MEDAL if i > L * 0.5 else RAT, taper=lambda t: 1.15 - 0.75 * t)
    for i in range(12):                                                    # the medal
        w.part = "ribbon"; w.plate(hold(at(-440 + 5 * i, 455 - 24 * i, 290 + 8 * i), 480, 1130), Z, Y, (34, 18, 22), W.BLUE if i % 3 == 2 else GROUND)
    c = at(-370, 160, 420)
    for r in (0, 28, 56, 84):
        k = max(1, int(math.tau * r / 28))
        for q in range(k):
            t = q / k * math.tau; w.part = "medal"; w.plate(hold(c + at(r * math.cos(t), r * math.sin(t), 0), 482, 1130), Z, X, (25, 50, 25), MEDAL)
    w.part = "rope"; w.rod(curve([P[len(P) // 2] + Y * 210, at(300, 1010, 180), at(720, 800, 260), at(1000, 440, 200)], 560, 1115, 26), 19, 19, 25, lambda i, *_: W.BLUE if i % 3 == 2 else GROUND)


def field(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -900 + 26 * math.sin(i * 0.9) * math.cos(j * 0.8), z); w.part = "earth"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(0.2 * math.sin(i), 1, 0.2 * math.cos(j))), X, (64, 8, 66), W.BLUE if (i + 2 * j) % 6 == 0 else GROUND)
    for q in range(24):                                                    # where the others were
        a = q * W.GOLDEN; r = 260 + 620 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -850, r * math.sin(a))
        if 640 < np.linalg.norm(c) < 1040:
            w.part = "flag"; w.rod([c + Y * 24 * i for i in range(8)], 13, 13, 23, lambda i, *_: W.BLUE if i % 4 == 3 else GROUND)
            for i in range(3):
                for j in range(3 - i):
                    w.plate(hold(c + at(22 + 27 * i, 168 - 24 * j - 12 * i, 5), 474, 1125), Z, X, (25, 40, 22), MEDAL)


def build(w):
    rat(w)
    field(w)
    B.first(w, "eye", "nose", "medal", "ribbon", "ear", "claw", "whisker", "head", "arm", "tail", "rat", "rope", "flag", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-900, 360, 900).tolist(), "target": at(-600, 220, 180).tolist(), "fov": 78},
    "flags": {"pos": at(420, -460, 1060).tolist(), "target": at(100, -800, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
