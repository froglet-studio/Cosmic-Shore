"""A cockatoo on the edge of a wheelie bin with the lid on its way over, and the core's what somebody threw out.

There was a brick on that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cockatoobin"
SEED = 1498
NAME = "There Was a Brick on That"
DESCRIPTION = "It started with one. It was in the south, by the sea, one cockatoo had found out how you do it. You get the edge of the lid with your beak, you get your foot under, and then you walk, sideways, all the way along to the hinge, and over it goes. The one next door was watching. By the next summer they could do it in forty-four suburbs. So people put a brick on it. It pushed the brick off. They tied it with string, they put a shoe in the handle, somebody had a rubber snake, that was good for a week. It isn't hungry, there's a whole park. It's got half a pizza. It's got its crest up like a hand of bananas and it's screaming, so that everyone'll come. They come. It's all over the road, and it's looking at you over the lid as if you'd made the mess."
SUBJECT = "A sulphur-crested cockatoo opening a wheelie bin."
PARTS = {"nucleus": "Jackinthebox", "membrane": "Bottles", "cytoplasm": ("Fare", "even"), "sky": "Rooftops"}
ORIGIN = {
    "maker": "living cockatoos, and bin day",
    "today": "somebody bright with all morning",
    "needs": "the inside of a bin as big as a house",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CREST, BIN, COCKATOO = W.TEAMS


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


def bin_(w):
    for k in range(15):                                                    # square, and wider at the top
        y = -900 + 58 * k; h = 330 + 13 * k
        if y > -110:
            continue
        for m in range(4):
            n = 11
            for i in range(n):
                t = (i + 0.5) / n * 2 - 1; q = at(h * t, y, h) if m == 0 else at(h * t, y, -h) if m == 1 else at(h, y, h * t) if m == 2 else at(-h, y, h * t); o = (Z, -Z, X, -X)[m]; w.part = "bin"
                q = q * (1 if np.linalg.norm(q) > 505 else 505 / np.linalg.norm(q))
                if np.linalg.norm(q) < 1105:
                    w.plate(q, o, Y, (2 * h / n * 0.9, 4, 52), W.BLUE if k in (3, 13) or (m == 0 and i == 5 and k % 2) else BIN)
    for m in range(4):                                                     # rim
        h = 520
        for i in range(17):
            t = (i / 16) * 2 - 1; q = at(h * t, -90, h) if m == 0 else at(h * t, -90, -h) if m == 1 else at(h, -90, h * t) if m == 2 else at(-h, -90, h * t); w.part = "rim"; w.plate(q, Y, (Z, Z, X, X)[m], (58, 10, 66), W.BLUE if i % 4 == 0 else BIN)
    for m in (-1, 1):                                                      # wheels
        for i in range(16):
            a = i / 16 * math.tau; q = at(420 * m, -900 + 96 * math.sin(a), -330 + 96 * math.cos(a)); w.part = "wheel"
            if np.linalg.norm(q) < 1130:
                w.plate(q, W.unit(at(0, math.sin(a), math.cos(a))), X, (36, 16, 60), W.BLUE if i % 4 == 0 else BIN)
    ax = at(-560, -40, 0); d = W.unit(at(0.36, 1, 0)); nn = W.unit(at(-1, 0.36, 0))      # and the lid, on its way over
    for i in range(15):
        for j in range(-8, 9):
            v = ax + d * 62 * i + Z * 62 * j - nn * 0.0016 * (62 * (i - 7)) ** 2 * 0.0; w.part = "lid"
            if 520 < np.linalg.norm(v) < 1100:
                w.plate(v, nn, d, (57, 3, 57), W.BLUE if i % 14 == 0 or abs(j) == 6 else BIN)


def bird(w):
    P = curve([at(640, 20, 0), at(700, 220, 0), at(660, 440, 0), at(540, 620, 20)], 620, 860, 20); tube_(w, P, [(0, 74), (0.3, 156), (0.7, 160), (1, 112)], "bird", 31, 18, lambda t, f, i, q: W.BLUE if i % 6 == 5 else COCKATOO, Z)
    c = at(440, 740, 60); f = W.unit(at(-0.90, 0.12, 0.42)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (114, 112, 126), 220, (29, 15, 29), lambda i, d: COCKATOO)
    for i in range(6):                                                     # hooked
        w.part = "bill"; w.rod([hold(c + f * (112 + 21 * i - 2.2 * i * i) + u * (26 - 4.6 * i * i) + s * 24 * j * (1 - i / 7), 484, 1150) for j in (-1, 0, 1)], 30, 26, 24, W.BLUE, normal=f)
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.25 + f * 0.35) * 118; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (34, 24, 34), W.BLUE)
    for j in range(7):                                                     # like a hand of bananas
        V = []; p = c + u * 100 + f * (52 - 26 * j); g = W.unit(u * (1 - 0.10 * j) + f * (0.34 - 0.17 * j))
        for i in range(9 - abs(j - 2) // 2):
            V.append(p); p = p + W.unit(g + f * 0.10 * i) * 21
        w.part = "crest"; w.rod([v for v in V if np.linalg.norm(v) < 1140], 30, 26, 21, lambda i, *_: W.BLUE if i == 1 else CREST, normal=s, taper=lambda t: 1.25 - 0.8 * t)
    for m in (-1, 1):
        for i in range(12):
            for j in range(5):
                v = at(700 - 0.9 * abs(i - 5) * 4, 560 - 50 * i, m * (140 + 6 * (2 - abs(j - 2)))) + at(1, -0.2, 0) * (j - 1.5) * 42 * (1 - i / 15); w.part = "wing"
                if 484 < np.linalg.norm(v) < 1120:
                    w.plate(v, W.unit(Z * m + X * 0.2), Y, (38 * (1 - i / 18), 17, 45), W.BLUE if i % 4 == 3 else COCKATOO)
    for j in (-1, 0, 1):
        w.part = "tail"; w.rod([v for v in [at(690 + 14 * i, -20 - 24 * i, 40 * j) for i in range(13)] if np.linalg.norm(v) < 1110], 36, 18, 24, lambda i, *_: W.BLUE if i == 11 else COCKATOO, normal=X)
    for z in (-70, 80):
        w.part = "foot"; w.rod([hold(at(620 - 22 * i, 30 - 12 * i, z), 484, 1100) for i in range(5)], 42, 40, 25, lambda i, *_: W.BLUE if i == 3 else CREST)
    w.part = "reach"; R_ = curve([at(330, 750, 120), at(150, 800, 130), at(-60, 820, 60)], 600, 1000, 20); w.rod(list(R_), 1, 1, 1, CREST) if False else None


def mess(w):
    for i in range(-12, 13):
        for j in range(-9, 10):
            p = at(82 * i + 41 * (j % 2), -985, 80 * j); w.part = "road"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (76, 5, 74), W.BLUE if j == 5 and i % 3 else BIN)
    for q in range(74):                                                    # it's all over the road
        a = q * W.GOLDEN; t = (q * 0.7549) % 1; c = at(740 + 150 * math.cos(a) * (1 - 0.3 * t), -930 + 760 * t, 330 + 180 * math.sin(a)); w.part = "peel"; g = W.unit(at(math.sin(q), math.cos(2 * q), math.sin(3 * q)))
        if 500 < np.linalg.norm(c) < 1105:
            w.plate(c, g, W.unit(np.cross(g, at(0.3, 0.8, 0.5))), (44, 34, 34), W.BLUE if q % 5 == 0 else CREST)
    b = at(-500, -880, 330); w.part = "brick"                              # that didn't work
    for i in range(4):
        for j in range(2):
            w.plate(b + at(40 * (i - 1.5), 30 * j, 0), Z, X, (36, 80, 26), CREST)


def build(w):
    bird(w)
    bin_(w)
    mess(w)
    B.first(w, "eye", "bill", "crest", "foot", "head", "bird", "wing", "tail", "brick", "peel", "rim", "lid", "bin", "wheel", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 800, 1040).tolist(), "target": at(460, 720, 60).tolist(), "fov": 74},
    "inside": {"pos": at(300, 860, 860).tolist(), "target": at(0, 100, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Fox", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
