"""A Pallas's cat sitting round the core in the snow with its front feet up on its own tail.

It isn't fat. It's fur.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pallascat"
SEED = 1418
NAME = "It Has Brought Its Own Mat"
DESCRIPTION = "It's standing on its tail. The ground's forty below, and it's got a tail like a rolled up blanket, so it's put that down first and it's got its front feet on it. Nobody else has thought of that. It's looking at you. That's how it looks at everybody. It's got round pupils, which is wrong for a cat, and its ears are on the sides of its head, which is wrong for anything, and it's all fur, nine thousand hairs in a patch the size of a stamp, and inside there's a small thin person who's cross. It can't run very fast. When something comes it sits down and hopes to be a rock. It's had three little ones and they're over there being pebbles. It would like you to go away now, so that it can get on with waiting."
SUBJECT = "A Pallas cat (manul) sitting with its paws on its own tail to keep warm."
PARTS = {"nucleus": "Goldfishbowl", "membrane": "Witches", "cytoplasm": ("Catflap", "even"), "sky": "Sierra"}
ORIGIN = {
    "maker": "living cats of the cold sort, and stones for them to be",
    "today": "an animal that carries its own floor",
    "needs": "a high cold place with nothing in it to hide behind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, STONE, FUR = W.TEAMS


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


def cat(w):
    X_, Y_, Z_ = X, Y, Z
    for i, d in enumerate(W.fibonacci(860)):                                # a loaf of fur, with the core sat in the front of it
        d = at(*d); p = at(0, -50, -190) + X * (d @ X) * 760 + Y * (d @ Y) * 660 + Z * (d @ Z) * 520; n = W.unit(X * (d @ X) / 760 + Y * (d @ Y) / 660 + Z * (d @ Z) / 520); r = np.linalg.norm(p)
        if 500 < r < 1095 and p @ Z < 90:
            down = W.unit(-Y - n * (-Y @ n) + X * 0.001); w.part = "body"; w.plate(p + n * 10 * math.sin(3 * i), W.unit(n * 0.92 + Y * 0.38), down, (52, 11, 82), W.BLUE if i % 9 == 0 else STONE if False else FUR)
    c = at(0, 640, 130); f = W.unit(at(0, -0.20, 1.0)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    for i, d in enumerate(W.fibonacci(430)):                               # a wide flat head
        p = c + s * d[0] * 322 + u * d[1] * 198 + f * d[2] * 170; n = W.unit(s * d[0] / 322 + u * d[1] / 198 + f * d[2] / 170); front = d[2] > 0.2; w.part = "head"
        bar = front and abs(d[0]) > 0.42 and abs(d[1] + 0.05 + 0.5 * (abs(d[0]) - 0.42)) % 0.34 < 0.10
        if np.linalg.norm(p) > 470:
            w.plate(hold(p, 474, 1130), n, W.unit(np.cross(n, at(0.2, 1, 0.1))), (43, 13, 43), STONE if bar else PALE if front and d[1] < -0.25 and abs(d[0]) < 0.45 else W.BLUE if i % 11 == 0 and not front else FUR)
    for m in (-1, 1):
        for k in range(1, 5):                                              # ears, on the sides
            r = 24 * k; n = 6 * k
            for q in range(n):
                a = q / n * math.tau; w.part = "ear"
                if math.sin(a) > -0.75:
                    w.plate(hold(c + s * m * (292 + r * math.cos(a)) + u * (112 + r * math.sin(a) * 0.9) + f * 20, 474, 1140), W.unit(f + s * m * 0.25), W.unit(s * math.cos(a) + u * math.sin(a)), (24, 15, 21), PALE if k < 3 else W.BLUE if q % 4 == 0 and k == 4 else FUR)
        e = c + s * m * 122 + u * 30 + f * 158; o = W.unit(f + s * m * 0.30); t = W.unit(np.cross(Y, o)); b = np.cross(o, t); w.part = "eye"
        for r, n in ((0, 1), (25, 7), (50, 13)):
            for q in range(n):
                a = q / n * math.tau
                if r < 50 or math.sin(a) > -0.3:
                    w.plate(hold(e + (t * math.cos(a) + b * math.sin(a) * (0.62 if r == 50 else 1)) * r + b * (0 if r < 50 else 4), 474, 1142), o, b, (23, 26 - r * 0.1, 23), W.BLUE if r == 0 else PALE if r == 25 else STONE)
        for j in range(4):
            w.part = "whisker"; w.rod([hold(c + f * (176 - 5 * i) + s * m * (74 + 26 * i) + u * (-70 + 16 * (j - 1.5) + (j - 2) * 4 * i), 474, 1142) for i in range(9)], 10, 12, 23, PALE)
        F = curve([at(m * 200, -330, 420), at(m * 190, -470, 470), at(m * 165, -590, 540)], 560, 900, 24); tube_(w, F, [(0, 96), (1, 74)], "foreleg", 30, 14, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else FUR, X)
        w.part = "paw"; ball(w, F[-1] + at(0, -20, 56), (X, Y, Z), (82, 54, 78), 52, (30, 18, 30), lambda i, d: STONE if d[2] > 0.72 else FUR)
    w.part = "nose"
    for x, y in ((0, -26), (-22, -12), (22, -12), (0, -6)):
        w.plate(hold(c + f * 186 + s * x + u * y, 474, 1142), f, u, (23, 24, 16), STONE)
    for m in (-1, 1):
        w.part = "mouth"; w.rod([hold(c + f * (184 - 2 * j) + s * m * 18 * j + u * (-56 - 3.2 * j * j), 474, 1142) for j in range(5)], 15, 24, 19, STONE)
    T = curve([at(-560, -540, -140), at(-600, -660, 180), at(-420, -720, 480), at(-120, -735, 590), at(200, -735, 590), at(470, -700, 440), at(590, -640, 210)], 760, 1010, 25); tube_(w, T, [(0, 84), (0.5, 92), (1, 62)], "tail", 31, 13, lambda t, f1, i, q: STONE if i % 6 in (4, 5) or t > 0.93 else FUR)


def ground(w):
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 74 * i + 37 * (j % 2), 72 * j; p = at(x, -855 + 16 * math.sin(0.5 * i) * math.cos(0.4 * j) - 0.00012 * (x * x + z * z), z); w.part = "snow"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (68, 26, 66), W.BLUE if (2 * i + j) % 9 == 0 else PALE)
    for q in range(11):                                                    # stones. Three of them aren't
        a = 0.35 + q * 0.571; r = 740 + 60 * (q % 3); c = at(r * math.cos(a), -700 - 0.00006 * r * r, r * math.sin(a)); cat_ = q in (1, 2, 3)
        if abs(c @ X) < 300 and c @ Z > 0 and not cat_:
            continue
        w.part = "stone" if not cat_ else "kitten"
        for i, d in enumerate(W.fibonacci(44)):
            d = at(*d); w.plate(hold(c + X * (d @ X) * 104 + Y * (d @ Y) * 74 + Z * (d @ Z) * 92, 474, 1110), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (42, 28, 40), W.BLUE if i % 9 == 0 else FUR if cat_ else STONE)
        if cat_:
            o = W.unit(at(0, 0.25, 1168) - c)
            for m in (-1, 1):
                w.part = "kitten eye"; w.plate(hold(c + o * 108 + W.unit(np.cross(Y, o)) * m * 30 + Y * 24, 474, 1125), o, Y, (24, 24, 24), PALE); w.part = "kitten ear"; w.plate(hold(c + W.unit(np.cross(Y, o)) * m * 88 + Y * 66 + o * 20, 474, 1125), o, Y, (34, 18, 34), STONE)


def build(w):
    cat(w)
    ground(w)
    B.first(w, "eye", "nose", "mouth", "kitten eye", "whisker", "kitten ear", "ear", "head", "paw", "foreleg", "tail", "kitten", "stone", "body", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 620, 1125).tolist(), "target": at(0, 650, 100).tolist(), "fov": 78},
    "mat": {"pos": at(240, -440, 1100).tolist(), "target": at(0, -680, 460).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hare", "Time"), ("Kestrel", "Charge"), ("Rootvole", "Space"))]
HIVES = []
