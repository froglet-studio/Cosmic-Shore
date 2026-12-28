"""A cat that has come through a blind to look out of the window, and the core is what it bent the blind round.

The bird's gone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catblind"
SEED = 1492
NAME = "There Was a Bird"
DESCRIPTION = "They were new. They're wood, they were made to measure, somebody'd come round with a tape. You pull one string and they go up and you pull the other one and they go flat, and you'd got them just so, with the light coming in in stripes. Then there was a noise. It was like somebody dropping a xylophone. And there's a head in the middle, looking out, with one slat over its eyebrow and one under its chin and its ears pressed down, and two paws. It isn't stuck. It's perfectly comfortable. It only wanted to see who it was. It was a pigeon. You can hear it breathing on the glass. There's nine of them bent, and one's come right off and it's hanging, and it's still going round. It's got its own window, in the kitchen, with a cushion on it."
SUBJECT = "A cat with its head through a venetian blind at a window."
PARTS = {"nucleus": "Itfits", "membrane": "Itwaslikethat", "cytoplasm": ("Catflap", "even"), "sky": "Hehashadthecake"}
ORIGIN = {
    "maker": "living cats, and pigeons to go past",
    "today": "somebody who had to know",
    "needs": "a window that used to have a blind on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIGEON, BLIND, CAT = W.TEAMS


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


def blind(w):
    for k in range(-13, 14):
        y0 = 80 * k
        for i in range(-24, 25):                                           # made to measure
            x = 44 * i; q = x * x + (y0 - 130) ** 2; push = 560 * math.exp(-(x / 560) ** 2) * math.exp(-((y0 - 130) / 520) ** 2); y = 130 + (y0 - 130) + (1 if y0 >= 130 else -1) * push; p = at(x, y, 60 + 0.12 * push); r = math.hypot(x, y); w.part = "slat"
            if 508 < np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(Y * 0.75 + Z * 0.65), X, (42, 6, 62), W.BLUE if k % 5 == 0 or abs(i) == 14 else BLIND)
    for m in (-1, 1):                                                      # one string and the other one
        w.part = "string"; w.rod([v for v in [at(935 * m, 480 - 30 * i, 130) for i in range(34)] if np.linalg.norm(v) < 1110], 14, 14, 30, W.BLUE)


def cat(w):
    c = at(0, 700, 260); w.part = "head"; ball(w, c, (X, Y, Z), (212, 172, 176), 400, (33, 13, 33), lambda i, d: W.BLUE if (abs(d[0]) < 0.42 and d[1] > 0.35 and int((d[0] + 1) * 11) % 3 == 0) else CAT)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + at(56 * m, -62, 150), (X, Y, Z), (72, 56, 50), 60, (26, 16, 26), lambda i, d: CAT); e = c + at(92 * m, 34, 158); w.part = "eye"; ball(w, e, (X, Y, Z), (48, 44, 34), 40, (24, 16, 24), lambda i, d: PIGEON if abs(d[0]) > 0.26 else W.BLUE)
        for i in range(7):                                                 # ears pressed down
            for j in range(-2, 3):
                v = c + at(m * (150 + 27 * i), 104 + 13 * i - 1.5 * i * i, 30) + W.unit(at(-0.3 * m, 1, 0)) * j * 32 * (1 - i / 7.6); w.part = "ear"
                if np.linalg.norm(v) < 1138:
                    w.plate(v, Z, X, (25, 18, max(10, 30 * (1 - i / 9))), PIGEON if abs(j) < 1 and i < 5 else CAT)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + at(m * (128 + 22 * i), -62 + (j - 1) * (12 + 4 * i), 190 - 6 * i), 484, 1150) for i in range(9)], 9, 9, 22, PIGEON)
        A = curve([at(330 * m, 560, 110), at(470 * m, 420, 260), at(500 * m, 170, 330), at(490 * m, -20, 350)], 520, 800, 21); tube_(w, A, [(0, 92), (0.6, 74), (1, 82)], "paw", 28, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else PIGEON if t > 0.8 else CAT, Z)
        for j in range(4):
            w.part = "toe"; w.rod([hold(at(m * 490 + (j - 1.5) * 38, -70 - 18 * i, 370), 484, 1100) for i in range(3)], 32, 40, 18, lambda i, *_: W.BLUE if i == 2 else PIGEON)
    w.part = "nose"; w.rod([hold(c + at(13 * i, -26, 200), 484, 1150) for i in (-1, 0, 1)], 30, 24, 14, BLIND, normal=Z)
    P = curve([at(0, 640, -80), at(-160, 660, -330), at(-420, 460, -520), at(-520, 120, -600)], 600, 900, 23); tube_(w, P, [(0, 150), (0.5, 206), (1, 150)], "body", 36, 7, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, Y); T = curve([at(-560, 20, -600), at(-540, -300, -620), at(-300, -560, -640), at(0, -600, -700)], 700, 1050, 21); w.part = "tail"; w.rod(list(T), 66, 60, 21, lambda i, *_: W.BLUE if i % 5 == 4 else CAT)


def bird(w):
    c = at(-560, -420, 700); f = W.unit(at(-0.8, 0.35, 0.3)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "bird"; ball(w, c, (s, u, f), (58, 58, 104), 70, (28, 34, 28), lambda i, d: PIGEON); w.part = "bird"; ball(w, c + f * 118 + u * 34, (s, u, f), (34, 34, 38), 24, (23, 22, 23), lambda i, d: W.BLUE)
    for m in (-1, 1):
        for j in range(5):
            d = W.unit(s * m + u * 0.7 - f * 0.22 * j); w.part = "wing"; w.rod([v for v in [c + s * m * 44 + f * (40 - 22 * j) + d * (20 + 22 * i) for i in range(8 - j)] if np.linalg.norm(v) < 1130], 24, 14, 22, lambda i, *_: W.BLUE if i == 5 else PIGEON, normal=W.unit(u - s * m))
    for i in range(-2, 3):
        w.part = "wing"; w.rod([c - f * (112 + 22 * k) + s * i * (12 + 4 * k) for k in range(4)], 20, 13, 22, PIGEON, normal=u)


def sill(w):
    for i in range(-11, 12):
        for j in range(-3, 5):
            p = at(84 * i, -960, 80 * j + 40); w.part = "sill"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (78, 12, 74), W.BLUE if j == 4 else BLIND)


def build(w):
    cat(w)
    blind(w)
    bird(w)
    sill(w)
    B.first(w, "nose", "eye", "cheek", "whisker", "ear", "toe", "head", "paw", "body", "tail", "bird", "wing", "string", "slat", "sill")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 680, 1130).tolist(), "target": at(0, 640, 250).tolist(), "fov": 78},
    "bird": {"pos": at(-300, -360, 1160).tolist(), "target": at(-540, -400, 680).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Hobby", "Charge"), ("Mouse", "Space"))]
HIVES = []
