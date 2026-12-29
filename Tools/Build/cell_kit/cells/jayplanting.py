"""A jay standing over the core with an acorn in its beak, and three hundred and sixty more of them under the grass.

It knows where they all are. It looks at the grass. It knows where most of them are.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jayplanting"
SEED = 1567
NAME = "He Has Put Five Thousand of Them Somewhere"
DESCRIPTION = "It's got one in its beak and there's four more down its throat. It's got a lump. It looks about, and it goes behind a tussock and it pushes it in, and it bangs it down, and it gets a leaf and puts the leaf on. And it has another look about, and it moves it. That's in case you were watching. It does that all October, it's five thousand, it'll carry them half a mile. And then it's January and it's snowing, and it comes down out of a tree and lands, and takes two hops, and digs, and there's an acorn. It does that five thousand times. Nobody knows how it does it. It's got a head the size of a walnut. It does forget some. It forgot one by the gate, in about sixteen hundred, and you've got to go round it to get to the church. They're all like that. There isn't an oak wood anywhere that wasn't somebody saying, now, where did I put it."
SUBJECT = "Eurasian jay burying acorns, scatter hoarding, planting oak trees, Garrulus glandarius"
PARTS = {"nucleus": "Itsabottletop", "membrane": "Itwasbyatree", "cytoplasm": ("Acorn", "even"), "sky": "Waders"}
ORIGIN = {
    "maker": "living jays, and an oak wood that isn't there yet",
    "today": "somebody with a very good memory",
    "needs": "a rough field in Sussex, in October",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, ACORN, JAY = W.TEAMS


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


def jay(w):
    P = curve([at(-560, 430, 0), at(-330, 640, 0), at(-20, 730, 20), at(290, 700, 60), at(470, 610, 110)], 620, 790, 20); tube_(w, P, [(0, 72), (0.3, 168), (0.65, 190), (0.9, 142), (1, 106)], "jay", 35, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else JAY, Y)
    c = at(590, 560, 230); f = W.unit(at(0.52, -0.42, 0.74)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (136, 128, 142), 260, (31, 15, 31), lambda i, d: W.BLUE if (abs(d[0]) < 0.5 and d[1] > 0.62 and i % 2) or i % 17 == 0 else JAY)
    for q in (-1, 1):
        w.part = "bill"; w.rod([hold(c + f * (138 + 19 * i) + u * q * (22 - 1 * i) - u * 8, 484, 1150) for i in range(5)], 48 if q > 0 else 40, 24, 19, lambda i, *_: W.BLUE if i == 4 else ACORN, normal=u, taper=lambda t: 1.2 - 0.6 * t)
        o = W.unit(s * q * 0.78 + u * 0.30 + f * 0.52); w.part = "eye"; w.plate(c + o * 142, o, u, (50, 22, 50), ACORN); w.plate(c + o * 164, o, u, (24, 17, 24), W.BLUE)
        w.part = "stripe"; w.rod([c + f * (104 - 9 * i) + s * q * (92 + 7 * i) - u * (46 + 20 * i) for i in range(5)], 38, 22, 21, ACORN, normal=W.unit(s * q + f * 0.3))
        J = [P[int(len(P) * 0.72)] + Z * q * 178 - Y * 20, P[int(len(P) * 0.45)] + Z * q * 196 - Y * 70, P[int(len(P) * 0.2)] + Z * q * 170 - Y * 90]; J = curve(J, 560, 900, 22)
        for i in range(len(J)):                                            # barred, in blue
            for k in range(6):
                v = J[i] - Y * (26 * k - 40) - X * 8 * k; w.part = "wing"
                if 510 < np.linalg.norm(v) < 1100:
                    w.plate(v, Z * q, X, (24, 16, 20), W.BLUE if i % 2 == 0 and k < 4 else JAY if k < 4 else ACORN)
        A = curve([at(30 + 60 * q, 560, 130 * q), at(280 * q + 260 if q > 0 else -540, 440 if q > 0 else 380, 170 * q), at(610 if q > 0 else -640, 100, 190 * q), at(640 if q > 0 else -600, -320, 180 * q), at(620 if q > 0 else -620, -640, 200 * q)], 520, 930, 24); w.part = "leg"; w.rod(list(A), 56, 52, 24, lambda i, *_: W.BLUE if i % 5 == 4 else ACORN, taper=lambda t: 1.4 - 0.5 * t); e = A[-1]
        for b in (-0.5, 0.1, 0.7, 3.2):
            w.part = "toe"; w.rod([e + at(math.cos(b), -0.12, math.sin(b)) * 27 * i for i in range(1, 6)], 30, 24, 27, lambda i, *_: W.BLUE if i == 4 else ACORN)
    a_ = c + f * 268 - u * 8; w.part = "nut"; ball(w, hold(a_, 484, 1080), (s, u, f), (40, 56, 40), 44, (24, 14, 24), lambda i, d: W.BLUE if d[1] > 0.35 else ACORN)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([v for v in [at(-600 - 36 * i, 380 - 17 * i, 24 * j * (1 + 0.14 * i)) for i in range(9)] if np.linalg.norm(v) < 1105], 26, 16, 38, lambda i, *_: W.BLUE if i % 4 == 3 else JAY, normal=Y)


def field(w):
    for i in range(300):
        a = i * W.GOLDEN; r = 770 * math.sqrt((i + 0.5) / 300); p = at(r * math.cos(a), -740 + 10 * math.sin(4 * a), r * math.sin(a)); b = 2.2 * a; w.part = "grass"
        if np.linalg.norm(p) < 1092:
            w.rod([p + at(0.5 * math.cos(b) * 9 * j * j / 3, 24 * j, 0.5 * math.sin(b) * 9 * j * j / 3) for j in range(3)], 34, 13, 25, lambda j, *_: W.BLUE if j == 2 and i % 3 == 0 else GRASS, taper=lambda t: 1.2 - 0.6 * t)
    for i in range(72):                                                    # it does forget some
        a = i * W.GOLDEN + 0.4; r = 700 * math.sqrt((i + 0.5) / 72); y = -850 - 40 * ((i * 0.7549) % 1); p = at(r * math.cos(a), y, r * math.sin(a)); w.part = "buried"
        if np.linalg.norm(p) < 1085:
            for j in range(3):
                for m in range(6):
                    e = m / 6 * math.tau + 0.5 * j; rr = (22, 26, 15)[j]; o = at(math.cos(e), 0, math.sin(e)); w.plate(p + o * rr + Y * (22 - 22 * j), W.unit(o + Y * (0.5 - 0.5 * j)), Y, (24, 12, 20), W.BLUE if j == 0 else ACORN)
        if i % 6 == 0 and np.linalg.norm(p) < 1000:                        # an oak wood that isn't there yet
            w.part = "oakling"; V = [p + Y * (60 + 34 * j) for j in range(9)]; w.rod(V, 16, 16, 34, GRASS)
            for m in range(5):
                e = m * W.GOLDEN; q = V[-1] - Y * 26 * m + at(math.cos(e), 0.3, math.sin(e)) * 42; w.plate(q, W.unit(Y + at(math.cos(e), 0, math.sin(e)) * 0.4), at(math.cos(e), 0.2, math.sin(e)), (34, 12, 62), W.BLUE if m == 0 else GRASS)


def build(w):
    jay(w)
    field(w)
    B.first(w, "eye", "nut", "bill", "stripe", "head", "toe", "leg", "wing", "tail", "jay", "oakling", "buried", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 460, 1110).tolist(), "target": at(620, 520, 280).tolist(), "fov": 80},
    "under": {"pos": at(-420, -900, 640).tolist(), "target": at(0, -800, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Beetle", "Time"), ("Hare", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
