"""A pack rat who has just swapped something, sitting on everything it has ever swapped, with the core in its arms.

It always leaves you something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "packrat"
SEED = 1361
NAME = "It Left You a Stick"
DESCRIPTION = "It was taking a stick home, and it was a very good stick, and then it saw your watch. It can't carry two things. So it put the stick down, just where the watch had been, and it went home with the watch. That's how you get robbed by a pack rat, you get up in the morning and somebody has paid. It's got a bottle top, and a spoon, and a bone, and a set of teeth, and a policeman's badge. They all go on the heap, and it lives in the heap, and its grandmother did, and it all sets hard like toffee. There is one that's been going for fifty thousand years. You could ask for the watch back. You'd need something better."
SUBJECT = "A pack rat, a wood rat or trade rat, on its midden of collected objects, which leaves one thing when it takes another."
PARTS = {"nucleus": "Cheeseboard", "membrane": "Keys", "cytoplasm": ("Pockets", "even"), "sky": "Notafool"}
ORIGIN = {
    "maker": "living pack rats, and things left lying about",
    "today": "a creature that takes one thing and leaves another",
    "needs": "a heap that has something of everybody's in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREASURE, HEAP, RAT = W.TEAMS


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


def rat(w):
    P = curve([at(0, -760, -300), at(0, -480, -480), at(0, -100, -560), at(0, 260, -540), at(0, 540, -400), at(0, 680, -220)], 560, 1000, 27); n = len(P); W_ = [(0, 300), (0.25, 440), (0.55, 380), (0.82, 260), (1, 170)]
    b = B.Body(B.path(P), W_, [(s, r * 0.7) for s, r in W_], back=at(0, 0, -1)); skin(w, b, n, 54, 4.5, lambda s, f, i, q: ("body", W.BLUE if (i * 3 + q) % 13 == 0 else RAT))
    c = at(0, 740, 90); f = W.unit(at(0, -0.30, 1)); u = W.unit(Y - f * (Y @ f)); w.part = "head"
    ball(w, c, (X, u, f), (190, 168, 200), 290, (37, 5, 37), lambda i, d: W.BLUE if i % 12 == 0 else RAT)
    for i in range(7):
        r = 112 - 13 * i
        for q in range(max(6, 11 - i)):
            k = max(6, 11 - i); t = q / k * math.tau; o = X * math.cos(t) + u * math.sin(t) * 0.86; w.part = "nose"
            w.plate(hold(c + f * (180 + 27 * i) - u * (30 + 3 * i) + o * r, 474, 1140), W.unit(o + f * 0.35), f, (math.tau * r / k * 0.88, 12, 25), TREASURE if i == 6 else W.BLUE if i == 3 else RAT)
    for m in (-1, 1):
        for r, C in ((0, W.BLUE), (28, TREASURE), (54, HEAP)):              # shiny eyes, for shiny things
            k = max(1, int(math.tau * r / 29))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"; w.plate(hold(c + X * m * 104 + f * 176 + u * 66 + (X * math.cos(t) + u * math.sin(t)) * r + f * (22 - 0.008 * r * r), 474, 1145), W.unit(f + X * m * 0.4), u, (26, 24, 26), C)
        e = c + X * m * 200 + u * 176 - f * 40                             # big ears
        for r in (0, 28, 56, 84):
            k = max(1, int(math.tau * r / 30))
            for q in range(k):
                t = q / k * math.tau; p = e + X * m * r * math.cos(t) + u * r * math.sin(t) - f * 0.004 * r * r; w.part = "ear"
                if np.linalg.norm(p) < 1135:
                    w.plate(p, f, u, (27, 18, 27), RAT if r == 84 else HEAP)
        for j in range(5):
            a0 = 0.30 - 0.18 * j; w.part = "whisker"; w.rod([hold(c + f * 300 + X * m * (70 + 27 * i) + u * (27 * i * math.sin(a0) - 40) - f * 0.7 * i * i, 474, 1140) for i in range(12)], 11, 11, 26, W.BLUE)
        A = curve([at(m * 280, 500, -250), at(m * 600, 330, -80), at(m * 690, 20, 150), at(m * 540, -200, 330), at(m * 350, -300, 420)], 540, 1060, 27); k = len(A)
        V = [(0, 130), (0.4, 92), (0.8, 70), (1, 62)]; a = B.Body(B.path(A), V, V, back=at(m, 0, 0)); skin(w, a, k, 33, 4.5, lambda s, f_, i, q: ("arm", W.BLUE if i % 6 == 5 else RAT))
        for j in range(4):
            w.part = "hand"; w.rod([hold(A[-1] + Y * (54 - 34 * j) + at(-m * (26 + 24 * i), 0, 30 + 9 * i - 3 * i * i), 452, 1130) for i in range(5)], 25, 24, 24, lambda i, *_: W.BLUE if i == 4 else RAT)
    T = curve([at(260, -700, -330), at(700, -640, -240), at(900, -420, 60), at(820, -330, 380), at(600, -440, 640)], 560, 1080, 27); w.part = "tail"
    w.rod(T, 54, 15, 26, lambda i, *_: W.BLUE if i % 4 == 3 else RAT, taper=lambda t: 1.2 - 0.7 * t)


def lay(x, z, dy=0):
    return at(x, -400 - 0.36 * math.hypot(x, z) + dy, z)


def heap(w):
    for q in range(330):                                                   # sticks, mostly
        a = q * W.GOLDEN; r = 300 + 720 * math.sqrt((q * 0.7549) % 1); y = -560 - 0.36 * r - 60 * ((q * 0.5698) % 1) + 120; g = W.unit(at(math.cos(2.3 * q), 0.25 * math.sin(1.7 * q), math.sin(2.3 * q))); c = at(r * math.cos(a), y, r * math.sin(a)); L = 3 + q % 4; w.part = "stick"
        Q = [c + g * 27 * (i - L / 2) for i in range(L)]
        if all(485 < np.linalg.norm(v) < 1115 for v in Q):
            w.rod(Q, 32, 40, 26, lambda i, *_: W.BLUE if i == 0 else HEAP)
    c = lay(-420, 640, 40)                                                 # the watch
    for r, C in ((0, W.BLUE), (30, TREASURE), (58, TREASURE), (84, HEAP), (108, TREASURE)):
        k = max(1, int(math.tau * r / 32))
        for q in range(k):
            t = q / k * math.tau; w.part = "swag"; w.plate(hold(c + (X * math.cos(t) + W.unit(at(0, 0.8, -0.6)) * math.sin(t)) * r, 474, 1130), W.unit(at(0, 0.6, 0.8)), X, (28, 56, 28), C)
    for i in range(9):
        w.part = "swag"; w.plate(hold(c + at(-130 - 25 * i, -10 - 2.6 * i * i, 0), 474, 1130), W.unit(at(0, 0.6, 0.8)), X, (54, 62, 22), W.BLUE if i % 3 == 2 else TREASURE)
    c = lay(330, 700, 60)                                                  # a spoon
    for i in range(13):
        w.plate(hold(c + at(24 * i - 100, 13 * i, -20), 474, 1130), W.unit(at(-0.3, 0.7, 0.7)), W.unit(at(24, 13, 0)), (20 if i < 10 else 62, 56, 23), W.BLUE if i == 9 else TREASURE)
    for q in range(20):                                                    # bottle tops
        a = 0.4 + q * W.GOLDEN; r = 520 + 440 * ((q * 0.7549) % 1); c = lay(r * math.cos(a), r * math.sin(a), 46); n = W.unit(at(0.5 * math.sin(3 * q), 1, 0.5 * math.cos(3 * q))); e = W.unit(np.cross(n, X)); g = np.cross(n, e); w.part = "top"
        if np.linalg.norm(c) < 1090:
            for i in range(8):
                t = i / 8 * math.tau; o = e * math.cos(t) + g * math.sin(t); w.plate(hold(c + o * 40, 474, 1130), o, n, (29, 30, 25), W.BLUE if i % 4 == 0 else TREASURE)
            w.plate(hold(c + n * 14, 474, 1130), n, e, (46, 40, 46), TREASURE)
    c = lay(0, 850, 80)                                                    # somebody's teeth
    for m in (0, 1):
        for i in range(11):
            t = math.pi * i / 10; w.part = "teeth"; p = c + at(92 * math.cos(t), 44 * m, 74 * math.sin(t))
            w.plate(hold(p, 474, 1130), W.unit(at(math.cos(t), 0, math.sin(t))), Y, (23, 20, 28), W.BLUE if i % 5 == 0 else TREASURE); w.plate(hold(p + Y * (30 if m else -30), 474, 1130), W.unit(at(math.cos(t), 0, math.sin(t))), Y, (26, 24, 22), HEAP)
    for i in range(18):                                                    # and the stick, which was a very good stick
        w.part = "good"; w.plate(hold(at(-780 + 27 * i, -330 + 7 * math.sin(i * 0.7) + 16 * i, 560), 474, 1130), Z, X, (30, 28, 25), W.BLUE if i % 6 == 5 else HEAP)


def build(w):
    rat(w)
    heap(w)
    B.first(w, "eye", "nose", "ear", "whisker", "hand", "head", "arm", "tail", "swag", "teeth", "good", "top", "body", "stick")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 840, 1080).tolist(), "target": at(0, 720, 250).tolist(), "fov": 80},
    "swag": {"pos": at(-160, -360, 1130).tolist(), "target": at(-200, -640, 600).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Gecko", "Space"))]
HIVES = []
