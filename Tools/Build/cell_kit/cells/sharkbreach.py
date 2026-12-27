"""A white shark right out of the water beside the core, with its mouth open, and the seal it was after getting away over the top.

It went up very fast and it's got a bit of time to think.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sharkbreach"
SEED = 1390
NAME = "It Was a Piece of Carpet"
DESCRIPTION = "She was thirty yards down, looking up, and there was a seal on the ceiling. So she came straight up at it at twenty-five miles an hour, and she weighs as much as a van, and there isn't any way of stopping. Now she's in the air. She's all the way out, tail and everything, and there's a lot of light, and it's gone quiet. It was a piece of carpet. Some people in a boat cut it out in the shape of a seal, and they're pulling it along on a string to see what she'd do, and now they've seen. There's a real one going over the top, laughing. She has got about a second and a half before she lands, and she's going to spend it pretending that she meant to."
SUBJECT = "A great white shark breaching after a seal decoy."
PARTS = {"nucleus": "Sharks", "membrane": "Biggerfish", "cytoplasm": ("Overboard", "even"), "sky": "Flukes"}
ORIGIN = {
    "maker": "living sharks, and water deep enough to get a run up",
    "today": "a great big hurry that ends in the air",
    "needs": "a sea with a hole in it that somebody came out of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BELLY, SPLASH, SHARK = W.TEAMS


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


def shark(w):
    P = curve([at(330, -900, -30), at(620, -640, -20), at(800, -280, 0), at(800, 100, 10), at(700, 430, 30), at(520, 640, 50)], 700, 950, 27); n = len(P); V = [(0, 44), (0.12, 70), (0.35, 150), (0.6, 190), (0.85, 186), (1, 166)]
    out = lambda i: W.unit(P[i] * [1, 1, 0] if False else P[i]); b = tube_(w, P, V, "shark", 42, 13, lambda t, f, i, q: BELLY if abs(f) > 1.75 else W.BLUE if i % 9 == 8 else SHARK, X * 0.9 + Y * 0.45)
    c, f = P[-1], W.unit(P[-1] - P[-3]); s = Z; u = W.unit(np.cross(s, f)); u = u if u @ c > 0 else -u
    for j in range(6):                                                     # a snout, above, and a jaw, below, and a good deal of room
        r = 172 - 23 * j; k = max(5, int(math.pi * r / 30)); g = W.unit(f * 0.92 + u * 0.38)
        for q in range(k + 1):
            t = -math.pi / 2 + math.pi * q / k; o = u * math.cos(t) + s * math.sin(t); w.part = "snout"; w.plate(hold(c + g * (20 + 42 * j) + u * 40 + o * r, 474, 1145), W.unit(o + g * 0.5), g, (31, 15, 41), W.BLUE if j == 3 and q % 2 else SHARK)
        g2 = W.unit(f * 0.45 - u * 0.89)
        for q in range(k + 1):
            t = math.pi / 2 + math.pi * q / k; o = u * math.cos(t) * 0.5 + s * math.sin(t); w.part = "jaw"; w.plate(hold(c + g2 * (70 + 36 * j) + f * 8 + o * r * 0.86, 474, 1145), W.unit(-f * 0.3 + o), g2, (28, 15, 35), W.BLUE if j == 5 else BELLY)
    for row, g, o0, C in ((0, W.unit(f * 0.92 + u * 0.38), -u, BELLY), (1, W.unit(f * 0.45 - u * 0.89), W.unit(f + u * 0.3), BELLY)):
        for q in range(-5, 6):
            t = 0.29 * q; L = (262 if row == 0 else 268) - 14 * abs(q); w.part = "tooth"; p = c + g * (40 + (L - 40) * math.cos(t)) + s * 150 * math.sin(t) * (1 if row == 0 else 0.9) + o0 * (4 if row == 0 else 26)
            w.plate(hold(p + o0 * 12, 474, 1145), W.unit(g * math.cos(t) + s * math.sin(t)), o0, (27, 16, 40), W.BLUE if q % 4 == 0 else C); w.plate(hold(p + o0 * 46, 474, 1145), W.unit(g * math.cos(t) + s * math.sin(t)), o0, (15, 15, 30), C)
    for m in (-1, 1):
        w.part = "eye"; e = c + f * 40 + u * 80 + s * m * 178; w.plate(hold(e, 474, 1145), s * m, f, (44, 22, 44), BELLY); w.plate(hold(e + s * m * 22, 474, 1145), s * m, f, (25, 18, 25), W.BLUE)
        for h in range(5):                                                 # gills
            i = n - 6 - h; q0 = b.at(i / (n - 1), 1.45 * m, 10); w.part = "gill"; w.rod([hold(q0 + (P[i] / np.linalg.norm(P[i])) * 23 * j + s * m * 6, 474, 1140) for j in range(-1, 3)], 12, 14, 22, W.BLUE)
        i = int(0.62 * n); q0 = b.at(0.62, 1.8 * m, 0); d = W.unit(-P[i] / np.linalg.norm(P[i]) * 0.25 + s * m * 0.75 - f * 0.0 + W.unit(P[i - 3] - P[i]) * 0.75); w.part = "fin"
        for j in range(6):
            L = int(11 - 1.3 * j); w.rod([hold(q0 + W.unit(P[i - 3] - P[i]) * 27 * j + d * (10 + 25 * h), 474, 1135) for h in range(L)], 25, 14, 24, lambda h, *_, L=L: W.BLUE if h == L - 1 else SHARK)
    i = int(0.52 * n); o = W.unit(P[i]); g = W.unit(P[i - 2] - P[i])         # the fin that everybody knows
    for j in range(8):
        L = [3, 5, 7, 8, 7, 5, 3, 1][j]; q0 = b.at(0.52, 0, -6); w.part = "fin"; w.rod([hold(q0 + g * (27 * j - 90 + 12 * h) + o * (14 + 25 * h), 474, 1140) for h in range(L)], 26, 20, 24, lambda h, *_, L=L: W.BLUE if h == L - 1 else SHARK, normal=Z)
    g = W.unit(P[0] - P[2]); o = W.unit(np.cross(Z, g))
    for m in (-1, 1):
        for j in range(5):
            w.part = "tail"; w.rod([hold(P[0] + g * (10 + 24 * j) + W.unit(o * m + g * 0.45) * (8 + 25 * h), 474, 1135) for h in range(11 - 2 * j if m > 0 else 9 - 2 * j)], 25, 18, 24, lambda h, *_: W.BLUE if h % 5 == 4 else SHARK, normal=Z)


def seal(w):
    """The real one."""
    P = curve([at(-820, 330, 130), at(-690, 540, 150), at(-510, 690, 160), at(-310, 760, 160)], 700, 1000, 24); tube_(w, P, [(0, 26), (0.3, 66), (0.65, 82), (1, 60)], "seal", 28, 15, lambda t, f, i, q: BELLY if abs(f) > 2 else W.BLUE if i % 6 == 5 else SPLASH)
    c = P[-1] + at(44, -6, 6); f = W.unit(at(0.9, -0.2, 0.42)); face_(w, c, f, 0.62, "seal", SPLASH, BELLY, 3)
    for m in (-1, 1):
        w.part = "flipper"; w.rod([hold(P[int(0.68 * len(P))] + Z * m * 60 + at(-0.55, -0.7, 0.35 * m) * (14 + 23 * i), 480, 1140) for i in range(7)], 40, 14, 23, lambda i, *_: W.BLUE if i == 6 else SPLASH, taper=lambda t: 1.1 - 0.6 * t); w.rod([hold(P[0] + W.unit(at(-0.7, -0.6, 0.6 * m)) * (12 + 23 * i), 480, 1140) for i in range(5)], 32, 14, 23, SPLASH)


def sea(w):
    c0 = at(330, 0, -20)
    for k in range(11):                                                    # the hole she came out of
        r = 130 + 82 * k; n = int(math.tau * r / 66)
        for q in range(n):
            t = q / n * math.tau; p = c0 + at(r * math.cos(t), -905 + 120 * math.exp(-((k - 0.6) / 1.1) ** 2) + 26 * math.cos(1.6 * k) - 0.00002 * r * r, r * math.sin(t)); w.part = "sea"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(-0.3 * math.cos(t), 1, -0.3 * math.sin(t))), at(-math.sin(t), 0, math.cos(t)), (60, 17, 54), W.BLUE if k % 3 == 0 else SPLASH)
    for q in range(26):                                                    # and what came with her
        a = q * W.GOLDEN; L = 5 + q % 6; d = W.unit(at(0.45 * math.cos(a), 1, 0.45 * math.sin(a))); p0 = c0 + at(150 * math.cos(a), -830, 150 * math.sin(a)); w.part = "spray"
        w.rod([v for v in [p0 + d * 27 * i + at(0.8 * i * i * math.cos(a), -0.9 * i * i, 0.8 * i * i * math.sin(a)) for i in range(L)] if 500 < np.linalg.norm(v) < 1112] or [at(0, -900, 0)], 22, 22, 25, lambda i, *_: BELLY if i % 3 == 2 else SPLASH, taper=lambda t: 1.2 - 0.6 * t)
    c = at(-650, -470, 420)                                                # a boat, some way off, with a string
    for i in range(-4, 5):
        for j in range(3):
            w.part = "boat"; wd = 60 * math.cos(0.33 * i) - 6 * (2 - j)
            for m in (-1, 1):
                w.plate(c + at(27 * i, 22 * j, m * wd), W.unit(at(0, -0.3, m)), X, (15, 25, 24) if False else (25, 14, 21), W.BLUE if j == 2 else SHARK)
    for x in (-50, 0, 46):
        w.part = "sailor"; w.rod([c + at(x, 40 + 23 * i, 0) for i in range(4)], 28, 24, 22, lambda i, *_: BELLY if i == 3 else SPLASH)


def build(w):
    shark(w)
    seal(w)
    sea(w)
    B.first(w, "eye", "tooth", "gill", "snout", "jaw", "fin", "shark", "tail", "seal eye", "seal nose", "seal head", "seal", "flipper", "boat", "sailor", "spray", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "teeth": {"pos": at(20, 900, 880).tolist(), "target": at(330, 740, 60).tolist(), "fov": 80},
    "boat": {"pos": at(-300, -160, 1080).tolist(), "target": at(-650, -440, 420).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Gull", "Space"))]
HIVES = []
