"""A ribbon worm that has been startled, and the core with everything the worm threw at it.

It keeps this folded up inside itself. There is nearly as much of it as there is of the worm.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ribbonworm"
SEED = 1175
NAME = "You Made It Jump"
DESCRIPTION = "It is a flat soft thing with no eyes to speak of, and it has nothing to fight with, so it keeps a sort of tree rolled up inside its face. If you make it jump, the whole tree comes out at once, sticky, and branches as it comes, and branches again, until you are inside it. Then it sucks it all back in like spaghetti. It would rather you had knocked. Come along the worm to its mouth and out through the branches, all the way round the core to the last twig."
PARTS = {"nucleus": "Tractor", "membrane": "Itwaslikethat", "cytoplasm": ("Seabed", "even"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living ribbon worm on a reef",
    "today": "you can see how much of a creature there is",
    "needs": "a creature that keeps a sticky tree inside its face",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
REEF, WORM, TREE = W.TEAMS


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


POLE = W.unit(at(0.80, 0.05, 0.60))                                        # where it hits
U_ = W.unit(np.cross(Y, POLE)); V_ = np.cross(POLE, U_)


def on(th, az, r):
    return (POLE * math.cos(th) + (U_ * math.cos(az) + V_ * math.sin(az)) * math.sin(th)) * r


def tree(w):
    """The proboscis: five stems that split, and split again, over the whole of the core."""
    span = ((0.13, 0.42), (0.42, 0.82), (0.82, 1.30), (1.30, 2.30))
    wide = (52, 36, 24, 18)
    todo = [(k * math.tau / 5 + 0.3, 0, 0.13) for k in range(5)]
    while todo:
        az, gen, t0 = todo.pop(0)
        t1 = span[gen][1] + 0.16 * math.sin(7.3 * az + 2.1 * gen)
        for m in (-1, 1) if gen < 3 else (0,):
            step = (math.tau / 5 / 2 ** gen / 4) * (1 + 0.25 * math.sin(11 * az + m)) if gen < 3 else 0.0
            end = az + m * step + (0.22 * math.sin(17 * az) if gen == 3 else 0)
            n = max(4, int((t1 - t0) * 500 / 29))
            Q = []
            for i in range(n + 1):
                x = i / n
                a = az + (end - az) * (1 - (1 - x) ** 2) + 0.05 * math.sin(9 * x + 5 * az) * x * (1 - x) * 4
                Q.append(on(t0 + (t1 - t0) * x, a, 484 + 34 * math.sin(3 * a + 4 * (t0 + (t1 - t0) * x)) ** 2 + (70 * x * x if gen == 3 else 0)))
            w.part = "tree %d" % gen
            w.rod(Q, wide[gen], wide[gen] * 0.95, 27, lambda j, *_, g=gen, n=n: W.BLUE if j % 6 == 5 or (g == 3 and j > n - 3) else TREE, normal=W.unit(Q[0]), taper=lambda x: 1.1 - 0.25 * x)
            if gen < 3:
                todo.append((end, gen + 1, t1))


def worm(w):
    M = POLE * 690
    P = curve([M, POLE * 830 + Y * 60, at(860, 330, 330), at(560, 720, 60), at(20, 880, -160), at(-520, 700, -330), at(-840, 260, -330), at(-900, -240, -200), at(-640, -620, 60), at(-160, -820, 260), at(380, -800, 200), at(760, -560, -120), at(720, -180, -560), at(330, 40, -860), at(-160, 80, -900)], 690, 1020, 34)
    n = len(P)
    path = B.path(P)
    for i in range(n - 1):
        s = (i + 0.5) / n
        c = (P[i] + P[i + 1]) / 2; g = W.unit(P[i + 1] - P[i]); up = W.unit(c); up = W.unit(up - g * (up @ g)); sd = np.cross(g, up)
        wd = float(np.interp(s, [0, 0.02, 0.06, 0.5, 0.95, 1], [84, 118, 128, 118, 60, 16])) * (1 + 0.12 * math.sin(i * 0.55))
        for q in range(6):                                                 # flat, and soft at the edges
            a = (q + 0.5) / 6 * math.tau
            o = up * math.cos(a) * 1.5 + sd * math.sin(a) * 0.8
            p = c + up * math.cos(a) * wd * 0.42 + sd * math.sin(a) * wd * 0.95
            w.part = "worm"
            stripe = q in (0, 5) and i % 7 < 5
            w.plate(hold(p, 480, 1130), W.unit(o), g, (wd * 0.92, 14, 31), W.BLUE if i % 7 == 6 else REEF if stripe else WORM)
    for m in range(14):                                                    # its lips, turned right back
        a = m / 14 * math.tau
        d = U_ * math.cos(a) + V_ * math.sin(a)
        w.part = "lip"
        for k in range(2):
            w.plate(POLE * (676 + 20 * k) + d * (98 + 34 * k), W.unit(-POLE + d * 0.6), d, (math.tau * (98 + 34 * k) / 14 * 0.86, 22, 36), W.BLUE if k else WORM)
    w.part = "stem"
    for m in range(9):                                                     # the stem comes out in a thick rope
        a = m / 9 * math.tau
        T = [POLE * (660 - 30 * j) + (U_ * math.cos(a + 0.22 * j) + V_ * math.sin(a + 0.22 * j)) * (46 + 1.6 * j * j) for j in range(5)]
        w.rod(T, 30, 24, 29, lambda j, *_: W.BLUE if j == 2 else TREE, normal=U_ * math.cos(a) + V_ * math.sin(a))


def reef(w):
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.70:
            continue
        p = d * (1080 + 24 * math.sin(q * 2.2))
        w.part = "floor"
        w.plate(p, -d, W.unit(np.cross(d, X)), (68, 14, 68), W.BLUE if q % 6 == 0 else REEF)
    for q in range(16):                                                    # sponges like chimneys
        a = q * W.GOLDEN; r = 420 + 420 * ((q * 0.7549) % 1)
        c = at(r * math.cos(a), 0, r * math.sin(a)); c = c - Y * math.sqrt(1070 ** 2 - r * r)
        g = W.unit(-W.unit(c) + Y * 0.8); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
        for k in range(3 + q % 4):
            R = 50 + 5 * k
            for i in range(7):
                b_ = (i + 0.5 * (k % 2)) / 7 * math.tau
                o = u * math.cos(b_) + v * math.sin(b_)
                p = c + g * (30 + 44 * k) + o * R
                if np.min(np.linalg.norm(P_SAFE - p, axis=1)) > 165 and np.linalg.norm(p) < 1125:
                    w.part = "sponge"
                    w.plate(p, o, g, (math.tau * R / 7 * 0.86, 13, 40), W.BLUE if k == 2 + q % 4 else REEF)


P_SAFE = curve([at(-900, -240, -200), at(-640, -620, 60), at(-160, -820, 260), at(380, -800, 200), at(760, -560, -120), at(720, -180, -560)], 690, 1020, 60)


def build(w):
    worm(w)
    tree(w)
    reef(w)
    B.first(w, "stem", "tree 0", "tree 1", "tree 2", "tree 3", "lip", "worm", "sponge", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "mouth": {"pos": at(420, 520, 940).tolist(), "target": at(420, 30, 300).tolist(), "fov": 104},
    "far": {"pos": at(-640, 60, 800).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "over": {"pos": at(-260, 1060, 360).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Mass"), ("Minnow", "Charge"), ("Seahorse", "Time"), ("Turtle", "Space"))]
HIVES = []
