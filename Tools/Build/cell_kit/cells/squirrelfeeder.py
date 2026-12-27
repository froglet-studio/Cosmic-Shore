"""A bird feeder that no squirrel can get into, with a squirrel in it.

The core's the nuts.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirrelfeeder"
SEED = 1469
NAME = "It Says Squirrel-Proof on the Box"
DESCRIPTION = "It was thirty pounds. It's got a cage round it, and a dome on top so that they slide off, and there's grease on the pole. It took it eleven minutes. It sat on the fence for ten of them with its chin on its hands. Then it went along the washing line, and dropped, and it's hanging on by its back feet, they turn right round, and it's got its whole arm in up to the shoulder. The birds are in a row on the gutter. There's a man at the kitchen window with a tea towel. He's going to put chilli on them next, birds don't mind chilli. And then a spring, and then a thing that spins. He isn't winning. If you asked him he'd say he hated them. He goes out every morning to see how it did it."
SUBJECT = "A squirrel raiding a squirrel-proof bird feeder."
PARTS = {"nucleus": "PuzzleBall", "membrane": "Weathercocks", "cytoplasm": ("Oakfall", "even"), "sky": "Hamlet"}
ORIGIN = {
    "maker": "living squirrels, and somebody at the kitchen window",
    "today": "a lock with somebody clever looking at it",
    "needs": "a bird table as big as a lighthouse",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, CAGE, SQUIRREL = W.TEAMS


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


def feeder(w):
    for q in range(20):                                                    # the squirrel-proof bit
        a = q / 20 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "cage"; w.rod([o * 500 + Y * 30 * i for i in range(-17, 18)], 20, 20, 30, lambda i, *_: W.BLUE if i % 7 == 3 else CAGE)
    for y in (-420, -210, 210, 420):
        n = 60
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "hoop"; w.plate(o * 534 + Y * y, o, Y, (math.tau * 534 / n * 0.92, 18, 26), W.BLUE if i % 10 == 0 else CAGE)
    for k in range(9):                                                     # the bit they slide off
        r = 700 * math.sin(math.pi / 2 * (k + 1) / 9.5); y = 560 + 230 * math.cos(math.pi / 2 * (k + 1) / 9.5); n = max(8, int(math.tau * r / 62))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "dome"; w.plate(at(r * math.cos(a), y, r * math.sin(a)), W.unit(at(math.cos(a) * r / 700, 0.9, math.sin(a) * r / 700)), at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.88, 14, 70), W.BLUE if k % 3 == 2 else BIRD)
    w.part = "wire"; w.rod([at(0, 812 + 25 * i, 0) for i in range(12)], 24, 24, 25, lambda i, *_: W.BLUE if i % 4 == 0 else CAGE)
    for k in range(4):                                                     # and a tray, for what he drops
        r = 480 + 62 * k; n = int(math.tau * r / 64)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "tray"; w.plate(at(r * math.cos(a), -590 + 5 * k * k, r * math.sin(a)), Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.88, 14, 54), W.BLUE if (i + k) % 9 == 0 else CAGE)


def squirrel(w):
    P = curve([at(420, 690, 330), at(610, 500, 330), at(700, 220, 300), at(690, -80, 270), at(610, -300, 270)], 640, 880, 21); tube_(w, P, [(0, 118), (0.3, 146), (0.7, 112), (1, 84)], "squirrel", 29, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else SQUIRREL, Z)
    c = at(590, -400, 370); s, u, f = W.unit(at(0.75, 0.15, -0.55)), W.unit(at(0.10, -0.85, 0.10)), None; s = W.unit(s - u * (s @ u)); f = np.cross(s, u); f = f if f @ Z > 0 else -f; w.part = "head"; ball(w, c, (s, u, f), (150, 146, 170), 330, (28, 15, 28), lambda i, d: W.BLUE if i % 13 == 0 else SQUIRREL)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.78 + u * 0.32 + f * 0.52) * 164; w.part = "eye"; w.plate(hold(e, 474, 1145), W.unit(e - c), u, (46, 24, 46), BIRD); w.plate(hold(e + W.unit(e - c) * 19, 474, 1145), W.unit(e - c), u, (20, 17, 20), W.BLUE); w.part = "ear"; g = W.unit(u * 0.9 + s * m * 0.5); w.rod([hold(c + g * (140 + 24 * i), 474, 1145) for i in range(5)], 48, 18, 23, lambda i, *_: W.BLUE if i == 3 else SQUIRREL, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        w.part = "tooth"; w.rod([hold(c + f * 178 + s * m * 14 - u * (28 + 17 * j), 474, 1145) for j in range(2)], 24, 24, 17, W.BLUE)
        A = curve([at(650, -170, 330 + 60 * m), at(520, -60 - 130 * (m > 0), 480), at(330, 20 - 170 * (m > 0), 470)], 500, 760, 21); w.part = "arm"; w.rod(list(A), 58, 52, 21, lambda i, *_: W.BLUE if i % 5 == 4 else SQUIRREL)   # up to the shoulder
        for j in range(4):
            w.part = "claw"; w.rod([hold(A[-1] + at(-21 * i, (j - 1.5) * 17 * (0.4 + 0.3 * i), 4), 480, 1100) for i in range(1, 4)], 14, 16, 20, BIRD)
        L = curve([at(470, 660, 330 + 90 * m), at(620, 790, 260 + 110 * m), at(430, 860, 200 + 110 * m)], 640, 1040, 21); w.part = "arm"; w.rod(list(L), 74, 60, 21, lambda i, *_: W.BLUE if i % 5 == 4 else SQUIRREL)
        for j in range(4):
            w.part = "claw"; w.rod([hold(L[-1] + at(-21 * i, -6 * i, (j - 1.5) * 20), 480, 1110) for i in range(1, 4)], 16, 16, 20, BIRD)
    T = curve([at(300, 760, 420), at(20, 900, 420), at(-330, 850, 420), at(-600, 640, 420), at(-700, 360, 400), at(-590, 140, 420), at(-480, 260, 480)], 640, 1010, 21)
    for i, p in enumerate(T):                                              # waving about
        g = W.unit(T[min(i + 1, len(T) - 1)] - T[max(0, i - 1)]); d = W.unit(np.cross(g, Z)); t = i / len(T); wd = 190 * math.sin(math.pi * min(1, 0.22 + 0.72 * t)) ** 0.7
        for j in range(-3, 4):
            v = p + d * j * wd / 7 - g * abs(j) * 9
            if np.linalg.norm(v) < 1125:
                w.part = "tail"; w.plate(v, Z, W.unit(g - d * 0.25 * np.sign(j)), (wd / 7 * 0.86, 20 - 2 * abs(j), 20), W.BLUE if abs(j) == 3 and i % 2 else SQUIRREL)


def birds(w):
    for q in range(7):                                                     # in a row, on the gutter
        c = at(-850 + 66 * q, -500 - 30 * abs(q - 3) * 0, 560 - 10 * q) * 1.0; c = hold(at(-900 + 88 * q, -640, 300), 560, 1040); w.part = "bird"; ball(w, c, (X, Y, Z), (38, 44, 40), 40, (22, 14, 22), lambda i, d: BIRD); h = c + at(12, 58, 12); ball(w, h, (X, Y, Z), (24, 23, 24), 18, (18, 13, 18), lambda i, d: BIRD); w.part = "beak"; w.rod([h + at(30 + 13 * i, 0, 10) for i in range(2)], 12, 12, 13, W.BLUE)
    w.part = "gutter"; w.rod([hold(at(-1000 + 40 * i, -712, 300), 560, 1100) for i in range(20)], 44, 26, 40, lambda i, *_: W.BLUE if i % 5 == 0 else CAGE, normal=Y)


def build(w):
    squirrel(w)
    birds(w)
    feeder(w)
    B.first(w, "eye", "tooth", "claw", "ear", "head", "arm", "tail", "squirrel", "beak", "bird", "gutter", "cage", "hoop", "wire", "dome", "tray")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, -420, 1040).tolist(), "target": at(580, -330, 370).tolist(), "fov": 76},
    "birds": {"pos": at(-560, -480, 1040).tolist(), "target": at(-600, -600, 300).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Kestrel", "Charge"), ("Butterfly", "Space"))]
HIVES = []
