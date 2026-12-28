"""A cheetah and a yellow dog sitting one each side of the core with their heads together over the top of it.

The dog's for its nerves.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cheetahdog"
SEED = 1589
NAME = "The Dog Says It Is All Right"
DESCRIPTION = "It can do seventy miles an hour and it's frightened of a bucket. They're all like that, cheetahs, they're a bundle of nerves. They've got to be, everything out there's bigger than they are, they spend their whole life about to run away. And you put one in a zoo and there's a lorry goes past, and there's a man with a balloon. So they get it a dog. They get them both at eight weeks old and they put them in together, and they fall over each other, and that's that. It goes everywhere with it. And when there's a noise the cheetah looks at the dog. The dog's wagging. It's a lorry, it's brilliant, it might have sausages in. And so it's all right then. It lies down. It puts its chin on the dog's back. It's the fastest thing there is on legs and it's got somebody. They have their dinner separately, mind. The dog eats both."
SUBJECT = "Cheetah raised with a labrador companion dog in San Diego zoo, emotional support dog for a nervous cheetah."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Racecourse", "cytoplasm": ("Paw", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living cheetah, and its dog",
    "today": "somebody who's frightened of a bucket",
    "needs": "a zoo in San Diego, at ten in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, DOG, CHEETAH = W.TEAMS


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


def sitter(w, m, col, tag, dark, spotted):
    """somebody sitting on the side m, leaning in"""
    k = 1.0 if spotted else 1.12
    P = curve([at(600 * m, -540, -120), at(690 * m, -290, -20), at(640 * m, 60, 60), at(540 * m, 380, 130), at(390 * m, 560, 190)], 600, 820, 21); tube_(w, P, [(0, 170 * k), (0.25, 176 * k), (0.6, 128 * k), (0.85, 92 * k), (1, 90 * k)], tag, 34, 10, lambda t, f, i, q: dark if spotted and (3 * q + 7 * i) % 11 < 3 else W.BLUE if i % 9 == 8 else col, X)
    c = at(228 * m, 640, 300); f = W.unit(at(-0.10 * m, -0.10, 0.98)); s = W.unit(np.cross(Y, f)); u = W.unit(np.cross(f, s) - X * 0.0); w.part = tag + "head"; R = (146, 140, 140) if spotted else (166, 158, 152); ball(w, c, (s, u, f), R, 280, (32, 15, 32), lambda i, d: dark if spotted and d[1] > 0.1 and i % 6 == 0 else W.BLUE if i % 17 == 0 else col)
    n = 3 if spotted else 6; w.part = tag + "muzzle"; w.rod([c + f * (R[2] - 10 + 20 * i) - u * 40 for i in range(n)], 104 if spotted else 126, 78 if spotted else 100, 20, lambda i, *_: W.BLUE if i == n - 2 else col, taper=lambda t: 1.08 - 0.2 * t); w.part = tag + "nose"; w.plate(c + f * (R[2] + 20 * n) - u * 22, f, s, (32, 26, 50), GRASS if not spotted else dark)
    for j in (-1, 1):
        o = W.unit(s * j * 0.48 + u * 0.24 + f * 0.84); eye_(w, c + o * (R[0] + 8), o, u, 46, dark if spotted else GRASS, tag + "eye")
        if spotted:                                                        # it's been crying, it's only how they're made
            w.part = "tear"; rd(w, [c + s * j * (58 - 5 * i) - u * (2 + 23 * i) + f * (R[2] + 6 - 1.5 * i * i * 0) for i in range(5)], 20, 32, 22, dark, normal=f); e = c + s * j * 108 + u * 112 - f * 10; w.part = tag + "ear"
            for i in range(7):
                a = math.pi * i / 6; w.plate(hold(e + (s * math.cos(a) + u * math.sin(a)) * 44, 484, 1140), f, s * -math.sin(a) + u * math.cos(a), (44, 20, 25), W.BLUE if i == 3 else col)
        else:
            w.part = tag + "ear"; w.rod([c + s * j * (150 + 9 * i) + u * (92 - 30 * i) + f * 6 for i in range(8)], 84, 22, 30, lambda i, *_: W.BLUE if i == 7 else col, normal=W.unit(s * j + f * 0.8), taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))
        A = curve([at((590 - 60 * j * m) * m, 60, 200 + 60 * j), at((620 - 80 * j * m) * m, -230, 330 + 40 * j), at((600 - 90 * j * m) * m, -590, 390 + 40 * j)], 600, 960, 21); tube_(w, A, [(0, 84 * k), (0.6, 54 * k), (0.9, 48 * k), (1, 66 * k)], tag + "leg", 27, 11, lambda t, f1, i, q: dark if spotted and (3 * q + 7 * i) % 13 < 2 else W.BLUE if i % 9 == 8 else col, Z)
    V = curve([at(700 * m, -600, -200), at(880 * m, -520, -60), at(960 * m, -380, 160), at(940 * m, -180, 300)], 800, 1090, 26); w.part = tag + "tail"; w.rod(list(V), 58 * k, 54 * k, 25, lambda i, *_: (dark if i % 4 == 3 else W.BLUE if i > len(V) - 4 else col) if spotted else W.BLUE if i % 6 == 5 else col, taper=lambda t: 1.15 - 0.3 * t)


def lawn(w):
    for k in range(9):
        r = 60 + 92 * k; n = max(6, int(math.tau * r / 60))
        for i in range(n):
            a = (i + 0.4 * k) / n * math.tau; p = at(r * math.cos(a), -720 + 16 * math.sin(3 * a + k), r * math.sin(a)); b = 2.3 * i + k; w.part = "grass"
            if np.linalg.norm(p) < 1086:
                w.plate(p, W.unit(at(math.cos(b), 0.5, math.sin(b))), W.unit(Y + at(math.cos(b), 0, math.sin(b)) * -0.5), (30, 13, 78), W.BLUE if (i + k) % 7 == 0 else GRASS)
    c = at(20, -640, 620)                                                  # it's frightened of a bucket
    for j in range(4):
        r = 58 + 9 * j
        for i in range(12):
            a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "bucket"; w.plate(c + Y * 32 * j + o * r, W.unit(o - Y * 0.25), Y, (math.tau * r / 12 * 0.86, 20, 29), W.BLUE if j == 3 else GRASS)


def build(w):
    sitter(w, 1, CHEETAH, "cheetah", GRASS, True)
    sitter(w, -1, DOG, "dog", GRASS, False)
    lawn(w)
    B.first(w, "cheetahnose", "cheetaheye", "tear", "cheetahear", "cheetahmuzzle", "cheetahhead", "dognose", "dogeye", "dogear", "dogmuzzle", "doghead", "cheetahleg", "dogleg", "cheetah", "dog", "cheetahtail", "dogtail", "bucket", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(0, 700, 1150).tolist(), "target": at(0, 600, 280).tolist(), "fov": 86},
    "bucket": {"pos": at(160, -420, 1080).tolist(), "target": at(20, -560, 560).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
