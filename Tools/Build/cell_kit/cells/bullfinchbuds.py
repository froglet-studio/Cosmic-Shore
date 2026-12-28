"""Two bullfinches in a cherry tree, one each side of the core, going along the twigs and eating every bud.

They've started at the end.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bullfinchbuds"
SEED = 1541
NAME = "There Was Going to Be Blossom"
DESCRIPTION = "He's got no neck. He's got a black cap and a front like a plum, and he's about as wide as he's tall, and he's sat in the cherry tree eating it. He doesn't rush. He has one bud, and he turns it round in his beak, and the brown bits fall off, and he has the middle, and he has the next one. It's thirty a minute. She's doing the other branch. They don't say much, there's a sort of a creak, like a gate a long way off, and that's to find out if the other one's still there. And there's an old man at the window with his tea going cold. It's a very old tree. He was going to have a cherry pie. In the time of Henry the Eighth you'd have got a penny for one. He's got a penny. He's been stood there for twenty minutes, and he's put it back in his pocket. It's the front on it. You don't see that."
SUBJECT = "A pair of bullfinches eating the buds off a cherry tree."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Fourseasons", "cytoplasm": ("Folding", "lotus"), "sky": "Ithastolookright"}
ORIGIN = {
    "maker": "living bullfinches, and a cherry tree in bud",
    "today": "somebody who's only having the middles",
    "needs": "an old man's garden, in March",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAP, BOUGH, FRONT = W.TEAMS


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


def songbird(w, K, radii, hc, hf, k, col, bill, tag="bird"):
    """a bird in profile: K its back to its neck, hc the head, hf where it looks"""
    P = curve([at(*p) for p in K], 560, 1000, 20); tube_(w, P, radii, tag, 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else col(t, f, i, q), Z)
    c = at(*hc); f = W.unit(at(*hf)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (k, k * 0.96, k * 1.08), 210, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 14 == 0 else col(1, 0, 1, 1))
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.30 + f * 0.40) * k * 1.04; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 38), bill); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    return P, c, f, s, u


def finch(w, m, tag):
    K = [at(890 * m, -190, 60), at(850 * m, 30, 80), at(770 * m, 210, 110), at(690 * m, 330, 140)]; P = curve(K, 640, 980, 20); tube_(w, P, [(0, 80), (0.35, 196), (0.7, 186), (1, 128)], tag, 33, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 or t < 0.14 else CAP if math.cos(f) > 0.45 else FRONT, X * m)
    c = at(650 * m, 420, 160); f = W.unit(at(-0.78 * m, -0.22, 0.58)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (142, 132, 138), 250, (31, 15, 31), lambda i, d: W.BLUE if i % 15 == 0 else CAP if d[1] > 0.12 or d[2] > 0.72 else FRONT)
    for q in (-1, 1):
        for i in range(4):
            w.part = "bill"; w.plate(c + f * (138 + 19 * i) + u * (q * (22 - 2 * i) - 18 - (9 * i if q > 0 else 0)), u * q, f, (82 - 16 * i, 32, 18), W.BLUE if i == 3 else CAP)
        o = W.unit(s * q + u * 0.22 + f * 0.62); w.part = "eye"; w.plate(c + o * 150, o, u, (44, 22, 44), W.BLUE); w.plate(c + o * 172, o, u, (20, 17, 20), CAP)
    b = c + f * 218 - u * 26; w.part = "bit"; ball(w, b, (s, u, f), (30, 38, 30), 22, (22, 15, 22), lambda i, d: BOUGH)
    for i in range(10):                                                    # wings, folded
        for j in range(4):
            v = at((950 - 4 * i + 0 * j) * m, 190 - 40 * i, 190 - 48 * j); w.part = "wing"
            if np.linalg.norm(v) < 1100:
                w.plate(v, W.unit(X * m + Z * 0.5), Y, (42, 14, 36), W.BLUE if i == 3 or i == 9 else CAP)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([v for v in [at((880 + 12 * i) * m, -270 - 34 * i, 50 + 30 * j) for i in range(11)] if np.linalg.norm(v) < 1110], 28, 15, 34, lambda i, *_: W.BLUE if i == 10 else CAP, normal=X)
    for z in (40, 150):
        w.part = "foot"; w.rod([at((760 - 30 * i) * m, -20 - 26 * i, z) for i in range(5)], 24, 24, 38, lambda i, *_: W.BLUE if i == 4 else CAP)


def tree(w):
    P = curve([at(-160, -1010, -200), at(-60, -780, -120), at(30, -620, 0), at(330, -500, 100), at(610, -240, 110), at(660, -100, 100)], 560, 1040, 24); R = curve([at(30, -620, 0), at(-330, -520, 100), at(-610, -240, 110), at(-660, -100, 100)], 560, 1040, 24); S = curve([at(-60, -760, -140), at(-420, -400, -480), at(-520, 100, -560), at(-300, 620, -560), at(100, 860, -300), at(320, 800, 100)], 600, 1040, 24)
    for k, (Q, a, b) in enumerate(((P, 170, 60), (R, 110, 60), (S, 100, 40))):
        L = len(Q); w.part = "bough"; w.rod(list(Q), a, a, 24, lambda i, *_: W.BLUE if i % 7 == 6 else BOUGH, taper=lambda t, a=a, b=b: 1 - (1 - b / a) * t)
        for q in range(4 + 3 * k, L, 3 if k < 2 else 2):                   # and every bud
            v = Q[q]; e = 2.4 * q + k; o = W.unit(v / np.linalg.norm(v) * 0.9 + at(math.cos(e), math.sin(e), 0.7 * math.sin(2 * e))); T = [v + o * (56 + 27 * i) for i in range(6)]; T = [p for p in T if 500 < np.linalg.norm(p) < 1090]; w.part = "twig"
            if len(T) > 3:
                w.rod(T, 22, 20, 27, lambda i, *_: BOUGH)
                for i, p in enumerate(T[1:]):
                    g = W.unit(np.cross(o, Z)) * (1 if i % 2 else -1); w.part = "bud"
                    if (3 * q + i) % 4 or k == 2:
                        w.plate(p + g * 30, Z, W.unit(g + o), (28, 28, 38), W.BLUE if i % 3 == 2 else FRONT)
                w.part = "bud"; w.plate(T[-1] + o * 36, Z, o, (32, 32, 40), W.BLUE if q % 2 else FRONT)


def lawn(w):
    for i in range(300):
        a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 300); p = at(r * math.cos(a), -850 + 0.02 * r, r * math.sin(a)); b = 2.1 * a; w.part = "lawn"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(at(0.3 * math.cos(b), 1, 0.3 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (34, 10, 72), W.BLUE if i % 7 == 0 else BOUGH)


def build(w):
    finch(w, 1, "finch")
    finch(w, -1, "finch")
    tree(w)
    lawn(w)
    B.first(w, "eye", "bill", "bit", "head", "wing", "tail", "foot", "finch", "bud", "bough", "twig", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(280, 560, 1080).tolist(), "target": at(620, 360, 140).tolist(), "fov": 78},
    "buds": {"pos": at(-560, 840, 760).tolist(), "target": at(-120, 620, -200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Crocus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Moth", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
