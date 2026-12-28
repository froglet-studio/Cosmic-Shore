"""Two cranes dancing in the snow, one on each side of the core, with their necks back and their wings up.

They've been married for eleven years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cranedance"
SEED = 1387
NAME = "They Did This at Their Wedding"
DESCRIPTION = "It's nineteen below and they're standing in a river, because that's warmer. One of them bows. It hasn't meant to start anything. The other one bows, and then it goes up in the air, straight up, with its legs hanging down, and comes back, and picks up a bit of stick and throws it over its shoulder. Now they're both off. They leap about, and they put their heads right back and shout, him once and her twice, and it comes out as smoke. They learned it when they were three, everybody was doing it, they tried it with a few different people. They've got nothing to prove. It isn't even spring. There are about forty others in the field, and one of the young ones has put its foot out, to see if it goes like that."
SUBJECT = "A pair of red-crowned cranes dancing in the snow."
PARTS = {"nucleus": "Castanets", "membrane": "Iusuallycutitup", "cytoplasm": ("Snowday", "even"), "sky": "Itwilltakethetuba"}
ORIGIN = {
    "maker": "living cranes, and a field with snow on it",
    "today": "two creatures that dance when they needn't",
    "needs": "a white field that somebody has been dancing in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, BLACK, CRANE = W.TEAMS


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


def crane(w, m):
    P = curve([at(m * 820, -110, -20), at(m * 730, 70, 10), at(m * 640, 260, 30)], 600, 1000, 25); n = len(P); W_ = [(0, 74), (0.4, 136), (1, 92)]
    b = B.Body(B.path(P), W_, W_, back=X * m); skin(w, b, n, 34, 14, lambda t, f, i, q: ("crane", W.BLUE if i % 5 == 4 else CRANE))
    N = curve([P[-1], at(m * 520, 430, 90), at(m * 540, 590, 130), at(m * 660, 720, 130)], 560, 1080, 24); k = len(N); V = [(0, 84), (0.35, 52), (1, 42)]; a = B.Body(B.path(N), V, V, back=Z); skin(w, a, k, 24, 16, lambda t, f, i, q: ("neck", W.BLUE if i % 5 == 4 else CRANE if t < 0.25 else BLACK))
    f = W.unit(at(m * 0.16, 0.97, 0.18)); c = N[-1] + f * 40; w.part = "head"; ball(w, c, (X, Z, f), (56, 54, 68), 40, (27, 18, 27), lambda i, d: W.BLUE if i % 8 == 0 else CRANE)
    for g_ in (-0.09, 0.13):                                               # shouting
        w.part = "bill"; w.rod([hold(c + W.unit(f - X * m * g_) * (66 + 23 * i), 474, 1140) for i in range(7)], 24, 22, 22, lambda i, *_: W.BLUE if i == 6 else BLACK, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "cap"; w.plate(hold(c - X * m * 58 + f * 10, 474, 1140), -X * m, f, (40, 26, 44), SNOW); w.part = "eye"; w.plate(hold(c + Z * 60 + f * 14, 474, 1140), Z, X, (24, 24, 24), W.BLUE)
    for s_, lift in ((1, 0.0), (-1, 0.12)):                                 # wings, straight up behind it
        root = b.at(0.66, 0.0, 10) + Z * 74 * s_; A = curve([root, root + at(m * 130, 200, 50 * s_), root + at(m * 260, 330, 80 * s_)], 560, 1080, 24); w.part = "arm"; w.rod(A, 52, 34, 23, lambda i, *_: W.BLUE if i % 5 == 4 else CRANE, normal=Z)
        J = len(A) + 7
        for j in range(J):
            t = j / (J - 1); q0 = A[min(len(A) - 1, int(t * J * 0.82))]; ang = 0.30 + 1.45 * t + lift; d = W.unit(at(m * math.sin(ang), -math.cos(ang), 0.10 * s_)); L = int(8 + 3 * math.sin(math.pi * t)); w.part = "wing"
            w.rod([hold(q0 + d * (18 + 25 * i), 480, 1122) for i in range(L)], 26, 13, 24, lambda i, *_, L=L, t=t: W.BLUE if i == L - 2 else BLACK if t < 0.42 and i > 3 else CRANE, normal=Z)
    for z, K in ((60, [at(m * 760, -190, 60), at(m * 690, -430, 90), at(m * 740, -640, 100), at(m * 720, -790, 110)]), (-50, [at(m * 800, -190, -50), at(m * 960, -330, -40), at(m * 860, -500, -30), at(m * 900, -590, -20)])):
        Q = curve(K, 560, 1105, 25); w.part = "leg"; w.rod(Q, 32, 32, 24, lambda i, *_: W.BLUE if i % 6 == 5 else BLACK)
        for a_ in (-0.8, 0, 0.8):
            w.part = "toe"; w.rod([hold(Q[-1] + at(-m * math.cos(a_), -0.12, math.sin(a_)) * (18 + 22 * i), 480, 1118) for i in range(4)], 19, 19, 21, BLACK)
    for h in range(5):                                                     # and it comes out as smoke
        d = c + at(-m * (110 + 62 * h), 150 - 7 * h, 60 + 10 * h); r = 24 + 12 * h
        for q in range(6):
            t = q / 6 * math.tau + h; w.part = "breath"; p = d + at(math.cos(t), 0, math.sin(t)) * r
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(math.cos(t), 0.4, math.sin(t))), Y, (22, 16, 24), W.BLUE if q % 3 == 0 else SNOW)


def field(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 76 * i + 38 * (j % 2), 76 * j; p = at(x, -850 + 22 * math.sin(0.6 * i) * math.cos(0.5 * j), z); w.part = "snow"
            if np.linalg.norm(p) < 1118:
                w.plate(p, Y, X, (69, 15, 69), W.BLUE if (i * 2 + j) % 7 == 0 else SNOW)
    for q in range(40):                                                    # footprints: they've been round a few times
        a = q / 40 * math.tau * 2; r = 330 + 90 * math.sin(3 * a) + 3 * q; c = at(r * math.cos(a), -822, r * math.sin(a)); w.part = "print"
        for t in (-0.6, 0, 0.6):
            d = at(math.cos(a + 1.5 + t), 0, math.sin(a + 1.5 + t)); w.plate(c + d * 24, Y, d, (11, 18, 30), W.BLUE if t else BLACK)
    for q in range(9):                                                     # the others
        a = math.pi * (1.08 + 0.84 * q / 8); c = at(800 * math.cos(a), -760, 740 * math.sin(a)); w.part = "other"
        w.rod([c + Y * 24 * h for h in range(6)], 14, 14, 22, BLACK)
        for h in range(4):
            for t in np.arange(6) / 6 * math.tau:
                o = at(math.cos(t), 0, math.sin(t)); w.plate(hold(c + Y * (150 + 34 * h) + o * [30, 50, 48, 28][h], 500, 1115), o, Y, (34, 14, 31), W.BLUE if h == 2 else CRANE)
        w.rod([hold(c + at(8 * h, 290 + 23 * h, 0), 500, 1115) for h in range(5)], 24, 22, 22, lambda h, *_: BLACK if h < 3 else SNOW)


def build(w):
    for m in (-1, 1):
        crane(w, m)
    field(w)
    B.first(w, "eye", "cap", "bill", "head", "neck", "crane", "arm", "wing", "leg", "toe", "breath", "other", "print", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(160, 780, 1080).tolist(), "target": at(620, 640, 130).tolist(), "fov": 76},
    "others": {"pos": at(0, -420, 900).tolist(), "target": at(0, -660, -400).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Swallow", "Space"))]
HIVES = []
