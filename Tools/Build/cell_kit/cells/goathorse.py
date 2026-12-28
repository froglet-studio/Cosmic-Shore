"""A racehorse with its neck over the core and its nose down to a goat.

The goat's for the nerves.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goathorse"
SEED = 1404
NAME = "It Will Not Go Without the Goat"
DESCRIPTION = "He's worth four million pounds and he's frightened of a paper bag. He can do a mile and a half in two and a half minutes, and he used to walk round his box all night and kick the door. So they got him a goat. It's a small brown one with a bad eye. It eats his hay and it sleeps on his feet, and it's never run anywhere in its life. He won't go in the lorry without it, he won't eat until it's come back. When he won at Ascot it was standing in the car park, eating somebody's hat. There were people once who'd creep in the night before a race and steal the goat, that's where it comes from, getting your goat. He's got his chin on its back. It isn't doing anything. It's very good at that."
SUBJECT = "A nervous racehorse with its companion goat in a stable."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Heiscomingdown", "cytoplasm": ("Threshing", "even"), "sky": "Windmills"}
ORIGIN = {
    "maker": "living horses, and somebody small to stand next to them",
    "today": "a nervous giant and the friend who isn't impressed",
    "needs": "a warm stable with the top door open",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GOAT, STRAW, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(860, -470, -260), at(880, -190, -170), at(820, 130, -60), at(700, 430, 10), at(480, 670, 50), at(180, 770, 80)], 640, 960, 27); n = len(P); tube_(w, P, [(0, 232), (0.2, 222), (0.45, 184), (0.75, 138), (1, 112)], "neck", 42, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HORSE, X)
    H = curve([P[-1] + at(-20, 6, 6), at(-20, 770, 130), at(-230, 660, 200), at(-420, 480, 270), at(-520, 330, 300)], 640, 960, 25); tube_(w, H, [(0, 128), (0.2, 156), (0.55, 104), (0.85, 82), (1, 70)], "head", 34, 14, lambda t, f, i, q: STRAW if abs(f) < 0.32 and 0.15 < t < 0.9 else W.BLUE if i % 6 == 5 else HORSE)
    k = len(H); f = W.unit(H[-1] - H[-4]); s = Z; g = lambda t: H[int(t * (k - 1))]; up = lambda t: W.unit(g(t))
    for m in (-1, 1):
        e = g(0.30) + s * m * 146 + up(0.3) * 34; w.part = "eye"; w.plate(hold(e, 474, 1140), W.unit(s * m + up(0.3) * 0.3), f, (62, 24, 44), GOAT); w.plate(hold(e + s * m * 22, 474, 1140), W.unit(s * m + up(0.3) * 0.3), f, (34, 18, 28), W.BLUE); w.part = "nostril"; w.plate(hold(H[-1] + f * 16 + s * m * 44 + up(1) * 20, 474, 1140), W.unit(f + s * m * 0.7), s, (26, 18, 36), W.BLUE)
        for h in range(6):
            w.part = "ear"; w.plate(hold(g(0.06) + s * m * (62 + 8 * h) + up(0.06) * (128 + 22 * h) + X * 6 * h, 474, 1145), W.unit(-X + s * m * 0.5), up(0.06), ([44, 56, 54, 42, 28, 14][h], 17, 22), W.BLUE if h == 2 else HORSE)
    for j in range(5):
        w.part = "lip"; w.plate(hold(H[-1] + f * 26 + s * 27 * (j - 2) - up(1) * 30, 474, 1140), f, s, (24, 24, 40), STRAW)
    for i in range(int(0.30 * n), n):                                      # a plaited mane
        o = W.unit(P[i]); w.part = "mane"; r = float(np.interp(i / (n - 1), [0, 0.2, 0.45, 0.75, 1], [232, 222, 184, 138, 112])); L = 3 if i % 3 else 4
        if i % 3 != 2:
            w.rod([hold(P[i] + o * (r + 12 + 21 * j) + Z * 8 * j, 474, 1130) for j in range(L)], 24, 26, 20, lambda j, *_, L=L: W.BLUE if j == L - 1 else STRAW)
    for r in (0.40, 0.62, 0.80):                                           # a headcollar
        c = g(r); d = W.unit(H[int(r * (k - 1)) + 1] - c); o = W.unit(np.cross(d, Z)); R = float(np.interp(r, [0, 0.2, 0.55, 0.85, 1], [128, 156, 104, 82, 70])) + 15; w.part = "strap"
        for q in range(16):
            a = q / 16 * math.tau; w.plate(hold(c + (o * math.cos(a) + Z * math.sin(a)) * R, 474, 1140), o * math.cos(a) + Z * math.sin(a), d, (R * 0.36, 14, 20), GOAT if q % 4 else W.BLUE)


def goat(w):
    P = curve([at(-880, -330, -20), at(-740, -270, 80), at(-560, -270, 190), at(-430, -230, 280)], 560, 960, 25); tube_(w, P, [(0, 84), (0.4, 124), (0.8, 112), (1, 84)], "goat", 31, 18, lambda t, f, i, q: W.BLUE if i % 5 == 4 else GOAT, Y); c = P[-1] + at(56, 150, 50); f = W.unit(at(0.60, -0.22, 0.77)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    tube_(w, curve([P[-1] + at(6, 20, 0), c - u * 30 - f * 20], 520, 900, 23), [(0, 78), (1, 56)], "goat neck", 26, 18, lambda t, x, i, q: W.BLUE if i % 4 == 3 else GOAT, X); face_(w, c, f, 0.80, "goat", GOAT, STRAW, 5, 0.82)
    for m in (-1, 1):
        w.part = "goat horn"; w.rod([hold(c + s * m * (28 + 5 * i) + u * (82 + 21 * i - 1.4 * i * i) - f * (4 * i * i * 0.8 + 4), 474, 1100) for i in range(8)], 26, 26, 21, lambda i, *_: W.BLUE if i % 3 == 2 else STRAW, taper=lambda t: 1.3 - 0.9 * t); w.part = "goat ear"; w.rod([hold(c + s * m * (84 + 21 * i) + u * (20 - 9 * i), 474, 1100) for i in range(4)], 40, 15, 20, GOAT, normal=f)
    w.part = "beard"; w.rod([hold(c + f * 120 - u * (62 + 21 * i), 474, 1100) for i in range(4)], 34, 26, 20, STRAW, taper=lambda t: 1.2 - 0.8 * t)
    for x, z in ((-560, 270), (-470, 130), (-800, 90), (-760, -60)):
        w.part = "goat leg"; w.rod([v for v in [at(x, -380 - 24 * i, z) for i in range(16)] if 500 < np.linalg.norm(v) < 1105], 36, 36, 23, lambda i, *_: W.BLUE if i % 6 == 5 else GOAT if i < 11 else STRAW, taper=lambda t: 1.4 - 0.5 * t)
    w.part = "goat tail"; w.rod([hold(P[0] + at(-60 - 12 * i, 60 + 21 * i, 0), 500, 1110) for i in range(4)], 34, 20, 20, GOAT)


def stable(w):
    for i in range(300):                                                   # straw, deep, not very tidy
        a = i * W.GOLDEN; r = 30 + 820 * math.sqrt((i + 0.5) / 300); d = W.unit(at(math.cos(2.7 * i), 0.18 * math.sin(3 * i), math.sin(2.7 * i))); c = at(r * math.cos(a), -790 - 0.00012 * r * r + 34 * math.sin(1.7 * i), r * math.sin(a)); w.part = "straw"
        if np.linalg.norm(c) < 1050:
            w.rod([c + d * 25 * j for j in range(-2, 3)], 24, 18, 24, W.BLUE if i % 9 == 0 else STRAW)
    for x in range(-9, 10):                                                # the back wall, in boards
        for h in range(3):
            K = [at(92 * x, -640 + 400 * h + 27 * j, -600) for j in range(14)]; K = [v for v in K if 560 < np.linalg.norm(v) < 1108]; w.part = "board"
            if len(K) > 2 and (x + h) % 5:
                w.rod(K, 76, 16, 26, lambda i, *_, x=x: W.BLUE if i == 0 else STRAW if x % 2 else GOAT, normal=Z)
    c = at(-300, 620, -420); w.part = "lamp"
    for i, d in enumerate(W.fibonacci(40)):
        w.plate(c + d * [58, 80, 58], d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (30, 14, 30), W.BLUE if i % 3 == 0 else STRAW)
    w.rod([v for v in [c + Y * (92 + 25 * i) for i in range(12)] if np.linalg.norm(v) < 1108], 13, 13, 24, STRAW)


def build(w):
    horse(w)
    goat(w)
    stable(w)
    B.first(w, "eye", "nostril", "lip", "strap", "ear", "head", "neck", "mane", "goat eye", "goat nose", "goat horn", "goat ear", "beard", "goat head", "goat neck", "goat", "goat leg", "goat tail", "lamp", "board", "straw")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(-240, 160, 1130).tolist(), "target": at(-440, 120, 280).tolist(), "fov": 86},
    "goat": {"pos": at(-500, -260, 1040).tolist(), "target": at(-560, -300, 160).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
