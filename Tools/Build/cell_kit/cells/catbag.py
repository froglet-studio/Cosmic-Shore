"""A cat going flat out over the core with its head through the handle of a paper bag, and the bag coming after it.

It had only gone in to look.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catbag"
SEED = 1552
NAME = "It Is Right Behind It"
DESCRIPTION = "There was a bag on the floor. It was empty, it'd had shoes in. So the cat's been in it, and it was very good, it sat in there with its eyes going black and waited for a foot. And then it came out, and it came out through the handle. And it's gone two steps and there's a noise. There's something behind it. It's big, it's square, and it's breathing. It goes faster and the thing goes faster. It's gone along the back of the sofa and up the curtain and over the table with the jigsaw on, and it's still there, it's right on it, it's flapping. It went under the bed, and it can hear it in there with it. And you've got to get hold of it, and it doesn't want getting hold of, and you've had to use the scissors. It's under there now. It's looking at the bag. You've put it in the recycling. It'll be Thursday before it comes down for its tea."
SUBJECT = "domestic cat with its head through the handle of a paper carrier bag, running from the bag, panic"
PARTS = {"nucleus": "Allthetens", "membrane": "Itwaslikethat", "cytoplasm": ("Catflap", "streams"), "sky": "Askingforafriend"}
ORIGIN = {
    "maker": "living cats, and an empty bag",
    "today": "somebody who'd only gone in to look",
    "needs": "all over a front room",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAG, RUG, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(600, 380, 0), at(440, 610, 0), at(120, 740, 0), at(-220, 720, 0), at(-480, 560, 0)], 620, 780, 21); tube_(w, P, [(0, 104), (0.2, 132), (0.55, 124), (0.85, 138), (1, 84)], "cat", 31, 14, lambda t, f, i, q: W.BLUE if i % 4 == 3 else CAT, Y)
    c = at(700, 290, 160); f = W.unit(at(0.44, -0.30, 0.86)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (150, 126, 132), 250, (31, 15, 31), lambda i, d: W.BLUE if i % 13 == 0 else CAT)
    for m in (-1, 1):
        o = W.unit(s * m * 0.50 + u * 0.18 + f * 0.86); w.part = "eye"; w.plate(c + o * 146, o, u, (66, 22, 66), RUG); w.plate(c + o * 168, o, u, (40, 17, 44), W.BLUE)   # its eyes going black
        for i in range(5):                                                 # its ears flat
            for j in (-1, 0, 1):
                w.part = "ear"; w.plate(c + s * m * (110 + 25 * i) + u * (74 + 4 * i) - f * (26 + 9 * i) + f * j * 26 * (1 - i / 6), W.unit(u + f * 0.35), s, (24 * (1 - i / 7), 17, 23), W.BLUE if i == 4 else CAT)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 134 + s * m * (74 + 25 * i) - u * (40 - 15 * j - 5 * i * j) for i in range(7)], 11, 11, 25, W.BLUE)
        A = curve([at(560, 330, 90 * m), at(690, 90, 110 * m), at(820, -90, 120 * m), at(930, -160, 130 * m)], 560, 1000, 21); w.part = "leg"; w.rod(list(A), 78, 70, 21, lambda i, *_: W.BLUE if i % 5 == 4 or i > len(A) - 3 else CAT, taper=lambda t: 1.25 - 0.4 * t)
        L = curve([at(-440, 520, 90 * m), at(-640, 300, 110 * m), at(-640, 60, 120 * m), at(-800, -130, 130 * m), at(-900, -140, 130 * m)], 560, 1000, 21); w.part = "leg"; w.rod(list(L), 92, 78, 21, lambda i, *_: W.BLUE if i % 5 == 4 or i > len(L) - 3 else CAT, taper=lambda t: 1.35 - 0.6 * t)
    w.part = "nose"; w.plate(c + f * 144 - u * 18, f, u, (28, 24, 22), RUG)
    T = [at(-540 - 36 * i, 600 + 15 * i + 13 * math.sin(i), 0) for i in range(11)]; w.part = "tail"; w.rod([v for v in T if np.linalg.norm(v) < 1090], 96, 90, 38, lambda i, *_: W.BLUE if i % 3 == 2 else CAT, taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))
    return c, f, s, u


def bag(w, c, f, s, u):
    d = W.unit(at(-0.60, -0.80, 0.10)); e = W.unit(Y - d * (Y @ d)); g = np.cross(d, e); o = at(-470, 800, 150)   # it's big, it's square, and it's breathing
    for i in range(12):
        for j in range(6):
            for sg in (-1, 1):
                x = 52 * i; y = (j - 2.5) * 38; puff = 58 + 30 * math.sin(math.pi * (i + 0.5) / 12) + 9 * math.sin(2 * i + j); p = o + d * x + e * (y * 1.35 + 60) + g * sg * puff; w.part = "bag"
                if 560 < np.linalg.norm(p) < 1112:
                    w.plate(p, g * sg, d, (46, 11, 47), W.BLUE if (i in (0, 11) or j == 2 and i % 3 == 0) else BAG)
    for i in range(12):
        for sg in (-1, 1):
            for j in (-1, 0, 1):
                p = o + d * 52 * i + e * (sg * 158 + 60) + g * 40 * j; w.part = "bag"
                if 560 < np.linalg.norm(p) < 1112:
                    w.plate(p, e * sg, d, (36, 11, 47), W.BLUE if i == 0 else BAG)
    n0 = c - f * 70 + at(-60, 60, 0)                                       # through the handle
    for m in (-1, 1):
        H = curve([o + g * 60 * m, at(-150, 830, 150 * m), at(330, 800, 150 * m), n0 + at(-30, 130, 150 * m), n0 + at(60, -70, 170 * m), n0 + at(-20, -150, 60 * m)], 560, 1100, 22); w.part = "handle"; w.rod(list(H), 24, 24, 22, lambda i, *_: W.BLUE if i % 4 == 0 else BAG)


def lounge(w):
    for i in range(-12, 13):
        for j in range(-11, 12):
            p = at(84 * i, -700, 84 * j); w.part = "rug"; e = max(abs(i), abs(j))
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (76, 11, 76), W.BLUE if e % 4 == 2 else RUG if e % 4 != 3 else BAG)
    for q in range(26):                                                    # the table with the jigsaw on
        a = q * W.GOLDEN; r = 560 + 420 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -500 + 300 * ((q * 0.5698) % 1), r * math.sin(a)); n = W.unit(at(math.sin(3 * q), math.cos(2 * q), 0.6)); g = W.unit(np.cross(n, Y + X * 0.3)); w.part = "jigsaw"
        if 560 < np.linalg.norm(p) < 1080:
            w.plate(p, n, g, (54, 15, 54), RUG if q % 3 else W.BLUE); w.plate(p + g * 40, n, g, (22, 15, 22), RUG if q % 3 else W.BLUE)


def build(w):
    bag(w, *cat(w))
    lounge(w)
    B.first(w, "nose", "eye", "whisker", "ear", "head", "handle", "leg", "tail", "cat", "bag", "jigsaw", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 360, 1010).tolist(), "target": at(680, 300, 140).tolist(), "fov": 76},
    "bag": {"pos": at(-420, 980, 760).tolist(), "target": at(0, 800, 0).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Hedgehog", "Charge"), ("Butterfly", "Space"))]
HIVES = []
