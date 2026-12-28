"""Somebody on a bicycle in a helmet that's all over spikes, and the core's the helmet, and a magpie coming down at it.

He's put cable ties on. They don't work.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "magpiecyclist"
SEED = 1634
NAME = "It Is Only You It Does Not Like"
DESCRIPTION = "It's September, and it's got a nest. It's a very nice bird, eleven months. And it knows everybody, it knows faces, it knows the lady with the pram and it knows the postman, they're all right. But there's him. He goes past at ten to eight on a bicycle. He's never done anything. And it waits, and it comes down out of the sun, there's this noise behind your ear like somebody shutting a pair of scissors. So he's tried all of it. He's tried a flag. He's drawn eyes on the back. Somebody at work said cable ties, you put them through the holes and they all stick up. So he looks like that now. He goes along like a sort of a sea urchin in a tie. And it thinks it's marvellous. It's never been so sure about anybody in its life. There's a map, you can look up where they all are. He's got off and he's pushing it. It's sitting on the saddle. And he said, all right, and he gave it a bit of his sandwich, and that was October."
SUBJECT = "A living Australian magpie swooping at a cyclist with cable ties on a helmet."
PARTS = {"nucleus": "Campervan", "membrane": "Courthouse", "cytoplasm": ("Onewheel", "even"), "sky": "Lunchbreak"}
ORIGIN = {
    "maker": "a living magpie, and eleven months of good behaviour",
    "today": "a man in a tie, at ten to eight",
    "needs": "a cycle path in Canberra, in September",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PATH, RIDER, MAGPIE = W.TEAMS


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


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def magpie(w):
    P = curve([at(330, 930, -60), at(180, 800, 60), at(20, 700, 170), at(-90, 640, 280)], 660, 1000, 20); tube_(w, P, [(0, 60), (0.35, 128), (0.75, 120), (1, 84)], "magpie", 34, 10, lambda t, f, i, q: W.BLUE if 0.62 < t < 0.8 else MAGPIE, Y)
    c = at(-170, 640, 370); f = W.unit(at(-0.62, -0.50, 0.60)); s, u = hd(w, c, f, (100, 96, 114), 160, (32, 18, 32), lambda i, d: W.BLUE if d[2] < -0.25 else MAGPIE)
    for g, n in ((1, 7), (-1, 6)):
        w.part = "bill"; w.rod([hold(c + f * (108 + 22 * i) + u * g * (12 + 5.5 * i - 0.5 * i * i), 500, 1120) for i in range(n)], 44, 26, 22, lambda i, *_: MAGPIE if i > 4 else W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 26 + f * 44, W.unit(s * m + f * 0.4), u, 40, RIDER)
        for i in range(13):                                                # it comes down out of the sun
            t = (i + 0.5) / 13; b = at(110 + m * (100 + 760 * t), 820 + 150 * math.sin(math.pi * 0.62 * t) - 330 * t * t, 60 - 80 * t); n = 6 - int(2.6 * t)
            for j in range(n):
                p = b + at(0.10 * m, -0.98, 0) * 60 * j; w.part = "wing"
                if 486 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + Y * 0.10), Y, (58, 24, 57), W.BLUE if 1 < j < 4 and 0.15 < t < 0.75 else MAGPIE)
    for j in range(-2, 3):
        w.part = "tail"; rd(w, [at(350 + 26 * i + 10 * j * i * 0.3, 930 + 8 * i, -80 - 40 * i) + at(-0.6, 0.6, 0) * 34 * j for i in range(5)], 32, 18, 46, lambda i, *_: MAGPIE if i > 2 else W.BLUE)


def rider(w):
    for i, d in enumerate(W.fibonacci(96)):                                # they all stick up
        y = d @ Y
        if y > -0.10 and not (d @ Y > 0.70):
            V = [d * (492 + 27 * j) + Y * (-2.2 * j * j) for j in range(5 + i % 4)]; w.part = "tie"; rd(w, V, 22, 20, 26, lambda j, *_: W.BLUE if j == 0 else PATH)
    for j in range(3):                                                     # the edge of it
        n = 40
        for i in range(n):
            a = i / n * math.tau; w.part = "rim"; w.plate(at((500 + 12 * j) * math.cos(a), -110 - 46 * j, (500 + 12 * j) * math.sin(a)), W.unit(at(math.cos(a), 0, math.sin(a))), Y, (72, 20, 42), W.BLUE if j == 1 else RIDER)
    c = at(0, -500, 270); w.part = "face"                                 # and him
    for i, d in enumerate(W.fibonacci(360)):
        p = c + at(d @ X * 250, d @ Y * 220, d @ Z * 250); o = W.unit(at(d @ X / 250, d @ Y / 220, d @ Z / 250))
        if 500 < np.linalg.norm(p) < 1100 and p @ Y < -260:
            w.plate(p, o, Y if abs(o @ Y) < 0.9 else X, (44, 11, 44), MAGPIE)
    for m in (-1, 1):
        eye_(w, at(m * 100, -400, 500), W.unit(at(m * 0.2, 0.25, 1)), Y, 62, PATH); w.part = "strap"; rd(w, [at(m * (300 - 24 * i), -270 - 52 * i, 420 + 8 * i) for i in range(8)], 26, 20, 50, W.BLUE); w.part = "brow"; rd(w, [at(m * (60 + 24 * i), -336 + 8 * i, 520) for i in range(5)], 22, 20, 23, PATH)
        w.part = "sleeve"; A = curve([at(m * 260, -800, 260), at(m * 520, -740, 330), at(m * 720, -560, 460), at(m * 640, -470, 600)], 640, 1060, 24); w.rod(list(A), 118, 84, 24, lambda i, *_: MAGPIE if i > len(A) - 4 else W.BLUE if i % 7 == 6 else RIDER); w.part = "bar"; rd(w, [at(m * (90 + 58 * i), -560 + 3 * i * i * 0.6 - 60, 700 - 6 * i * i) for i in range(10)], 40, 40, 55, lambda i, *_: W.BLUE if i > 7 else PATH)
    w.part = "nose"; rd(w, [at(0, -430 - 24 * i, 530 + 9 * i) for i in range(4)], 44, 40, 24, MAGPIE); w.part = "mouth"; rd(w, [at(-60 + 24 * i, -590 + 8 * math.sin(math.pi * i / 5), 530) for i in range(6)], 24, 20, 23, W.BLUE)
    w.part = "tie down"; rd(w, [at(0, -770 - 40 * i, 480 + 10 * i) for i in range(5)], 60, 26, 38, PATH)
    for i in range(-11, 12):
        for j in range(5):
            p = at(84 * i, -880 - 30 * abs(math.sin(i)), -520 + 86 * j); w.part = "path"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (78, 32, 78), W.BLUE if i % 6 == 0 else PATH)


def build(w):
    magpie(w)
    rider(w)
    B.first(w, "bill", "eye", "brow", "nose", "mouth", "strap", "head", "tail", "magpie", "wing", "tie down", "bar", "sleeve", "rim", "tie", "face", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(-260, 820, 1160).tolist(), "target": at(-60, 700, 220).tolist(), "fov": 84},
    "face": {"pos": at(0, -360, 1180).tolist(), "target": at(0, -420, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Moth", "Space"))]
HIVES = []
