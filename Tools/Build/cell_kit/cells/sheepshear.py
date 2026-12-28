"""A sheep sitting on its bottom being shorn, and the fleece has come off it in one piece and gone right round the core.

There's a good deal less of it than you'd have thought.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepshear"
SEED = 1521
NAME = "There Was Somebody Thin in There"
DESCRIPTION = "You sit it up on its bottom like somebody in a barber's. And it gives up. It's got four feet and none of them's on the floor, so there's nothing to be done, and it leans back on the man's knees and looks at the ceiling. He goes down the front, and round, and it all comes away in one go like a coat with the lining showing. It's cream inside. It's very clean in there. It takes him two minutes and he doesn't look up. And then he lets go, and something gets up that nobody's seen since last June. It's got a neck. It's half the size and it's pink, and it goes out of the door sideways, it jumps over nothing at all. And its lamb's outside, and its lamb looks at it, and shouts, and goes straight past it to look for its mother."
SUBJECT = "A sheep being shorn, its fleece coming off in one piece."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Onetopofanother", "cytoplasm": ("Sheepcount", "even"), "sky": "Shafts"}
ORIGIN = {
    "maker": "living sheep, and a pair of clippers",
    "today": "somebody thin who's been in there since last June",
    "needs": "a shearing shed in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, BOARD, WOOL = W.TEAMS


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


def sheep(w):
    P = curve([at(500, -560, -40), at(690, -420, -30), at(770, -120, -10), at(730, 180, 20), at(640, 420, 60)], 640, 860, 21); tube_(w, P, [(0, 150), (0.25, 186), (0.7, 152), (1, 104)], "sheep", 33, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else SKIN, Z)
    c = at(560, 590, 130); f = W.unit(at(-0.42, 0.42, 0.80)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (106, 104, 118), 170, (30, 15, 30), lambda i, d: W.BLUE if i % 13 == 0 else WOOL if d[1] > 0.45 else SKIN)   # it looks at the ceiling
    tube_(w, [c + f * (92 + 21 * i) - u * (12 + 3 * i) for i in range(8)], [(0, 76), (0.7, 58), (1, 50)], "muzzle", 26, 14, lambda t, f1, i, q: W.BLUE if i == 7 else SKIN, u)
    for m in (-1, 1):
        o = W.unit(s * m * 0.78 + u * 0.36 + f * 0.5); w.part = "eye"; w.plate(c + o * 124, o, u, (40, 22, 34), WOOL); w.plate(c + o * 144, o, u, (13, 17, 24), W.BLUE); w.part = "ear"; w.rod([c + s * m * (108 + 22 * i) + u * (34 - 5 * i) - f * 10 for i in range(6)], 54, 20, 22, lambda i, *_: W.BLUE if i == 5 else SKIN, normal=f, taper=lambda t: 1.25 - 0.8 * t)
        w.part = "nostril"; w.plate(c + f * 258 - u * 34 + s * m * 20, f, u, (15, 18, 20), W.BLUE)
    for K in ([(680, 200, 130), (540, 190, 330), (400, 40, 430)], [(660, 260, -90), (500, 330, 70), (330, 370, 270)], [(690, -400, 140), (560, -430, 370), (330, -340, 480)], [(560, -500, -160), (420, -560, 100), (220, -470, 330)]):   # none of them's on the floor
        A = curve([at(*p) for p in K], 520, 900, 20); tube_(w, A, [(0, 76), (0.5, 46), (1, 38)], "leg", 24, 14, lambda t, f1, i, q: W.BLUE if t > 0.9 or i % 7 == 6 else SKIN, Y)


def fleece(w):
    n = 74                                                                 # in one piece
    for i in range(n):
        t = i / (n - 1); a = math.radians(-52 - 262 * t); r = 590 + 130 * t + 26 * math.sin(7 * t); wd = 330 * math.sin(math.pi * min(1, 0.22 + 0.8 * t)) ** 0.7 + 40; m = max(3, int(2 * wd / 62))
        for j in range(m):
            z = (j + 0.5) / m * 2 * wd - wd; e = abs(z) / wd; p = ring(a, r + 60 * e * e + 13 * math.sin(3 * i + 5 * j), z); w.part = "fleece"; g = ring(a + math.pi / 2, 1)
            if 500 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(ring(a, 1) - Z * 0.4 * e * math.copysign(1, z)), g, (54, 30, math.radians(262) / n * r * 0.86), W.BLUE if (3 * i + 7 * j) % 13 == 0 else WOOL)
                if (i + 2 * j) % 3 == 0:                                   # curls, on the outside
                    for k in range(5):
                        b = k * 1.25; q = p + ring(a, 1) * 34 + (g * math.cos(b) + Z * math.sin(b)) * 17; w.part = "curl"
                        if np.linalg.norm(q) < 1110:
                            w.plate(q, ring(a, 1), g * math.cos(b) + Z * math.sin(b), (15, 24, 14), W.BLUE if k == 0 and i % 2 else WOOL)


def shed(w):
    for i in range(-13, 14):
        for j in range(-6, 7):
            p = at(80 * i, -880, 142 * j + 71 * (i % 2)); w.part = "board"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, Z, (72, 12, 134), W.BLUE if (i * 3 + j * 5) % 11 == 0 else BOARD)
    for x in (-900, 900):
        w.part = "post"; w.rod([v for v in [at(x, -860 + 42 * i, -260) for i in range(36)] if np.linalg.norm(v) < 1090], 70, 40, 42, lambda i, *_: W.BLUE if i % 6 == 5 else BOARD)
    c = at(-520, -715, 430); f = W.unit(at(0.7, 0, 0.7))
    w.part = "lamb"; ball(w, c, (X, Y, Z), (92, 74, 70), 90, (27, 18, 27), lambda i, d: W.BLUE if i % 8 == 0 else WOOL); h = c + at(104, 72, 40); ball(w, h, (X, Y, Z), (44, 42, 42), 34, (22, 15, 22), lambda i, d: SKIN)
    for x in (-50, 50):
        for z in (-32, 32):
            w.part = "lamb"; w.rod([v for v in [c + at(x, -74 - 17 * i, z) for i in range(3)] if np.linalg.norm(v) < 1110] or [c + at(x, -74, z)] * 2, 20, 20, 16, SKIN)


def build(w):
    sheep(w)
    fleece(w)
    shed(w)
    B.first(w, "nostril", "eye", "ear", "muzzle", "head", "leg", "sheep", "lamb", "curl", "fleece", "post", "board")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 860, 1010).tolist(), "target": at(540, 600, 190).tolist(), "fov": 74},
    "fleece": {"pos": at(-760, -420, 900).tolist(), "target": at(-480, -420, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Hare", "Space"))]
HIVES = []
