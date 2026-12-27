"""A quagga standing over the core, with its stripes run out half way along.

Everybody thought there were some more somewhere.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "quagga"
SEED = 1351
NAME = "They Wrote Off for Another One"
DESCRIPTION = "It is a zebra at the front and somebody lost interest. There were so many of them that nobody counted. They used to stand with the ostriches, because the ostriches could see and they could hear. The last one was a mare in a zoo, in Amsterdam, and she died one August, and they were sorry, and they wrote a letter asking if somebody could please send them another. It was some time before the answer came. There weren't any. There hadn't been any for years. She'd been the only one in the whole world, all that time, eating her hay, and there had been a queue for the elephant."
SUBJECT = "A quagga, the extinct half-striped zebra; the last one died in Amsterdam zoo in 1883."
PARTS = {"nucleus": "Elephants", "membrane": "Hourglasses", "cytoplasm": ("Waiting", "even"), "sky": "Trilithons"}
ORIGIN = {
    "maker": "quaggas, from before anybody was counting",
    "today": "a creature whose pattern gives out half way",
    "needs": "a pattern that starts strongly at one end and fades to nothing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRIPE, HAY, COAT = W.TEAMS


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


def animal(w):
    P = curve([at(-720, 260, 0), at(-600, 560, 0), at(-300, 730, 0), at(60, 720, 0), at(330, 740, 0), at(560, 850, 40), at(760, 720, 90)], 640, 1010, 28); n = len(P); W_ = [(0, 170), (0.14, 235), (0.35, 225), (0.55, 215), (0.72, 175), (0.88, 125), (1, 104)]
    b = B.Body(B.path(P), W_, [(t, r * 0.8) for t, r in W_], back=Y)
    def look(t, f, i, q):
        if t > 0.46 + 0.05 * math.sin(3 * f):                              # stripes at the front, and at the back nothing
            return "body", STRIPE if i % 4 in (0, 1) else W.BLUE if i % 4 == 2 else COAT
        return "body", W.BLUE if t > 0.30 and i % 6 == 0 else COAT
    skin(w, b, n, 44, 13, look)
    H = curve([P[-1] + at(10, -20, 10), at(850, 480, 170), at(870, 300, 210)], 640, 1040, 26); k = len(H); V = [(0, 118), (0.4, 104), (0.75, 72), (1, 66)]
    h = B.Body(B.path(H), V, V, back=at(1, 0.4, 0)); skin(w, h, k, 32, 15, lambda t, f, i, q: ("head", COAT if i > k - 4 else STRIPE if i % 3 == 0 else W.BLUE if i % 3 == 1 else COAT))
    for m in (-1, 1):
        w.part = "eye"; e = H[int(k * 0.32)]
        for r, C in ((0, W.BLUE), (27, HAY)):
            for q in range(1 if r == 0 else 6):
                t = q / 6 * math.tau; w.plate(hold(e + Z * m * (108 + (12 if r == 0 else 0)) + X * r * math.cos(t) + Y * r * math.sin(t), 474, 1140), Z * m, Y, (25, 24, 25), C)
        w.part = "ear"; q0 = P[-1] + at(20, 90, 62 * m)
        for i in range(5):
            for j in (-1, 0, 1):
                if abs(j) * i < 4:
                    w.plate(hold(q0 + at(0.2, 0.94, 0.25 * m) * 25 * i + X * 24 * j, 474, 1140), Z, Y, (22, 20, 24), STRIPE if j else COAT)
        for x, y0, z, st in ((-640, 380, 120, 0), (-500, 440, 130, 0), (520, 560, 110, 1), (640, 470, 120, 1)):
            if (x in (-640, 520)) != (m > 0):
                continue
            Q = W.resample(np.array([at(x, y0, z * m), at(x * 1.06, 60, z * m * 1.1), at(x * 1.02, -330, z * m * 1.2), at(x * 1.04, -720, z * m * 1.2)]), 27); U = [(0, 116), (0.3, 72), (0.5, 60), (0.55, 64), (0.9, 38), (1, 50)]; a = B.Body(B.path([hold(v, 540, 1060) for v in Q]), U, U, back=Z)
            skin(w, a, len(Q), 28, 14, lambda t, f, i, q, L=len(Q), st=st: ("leg", W.BLUE if i > L - 3 else STRIPE if st and i < 12 and i % 4 < 2 else COAT))
    for i in range(24):                                                    # a mane like a brush, and it stops as well
        q0 = b.at(0.60 + 0.38 * i / 23, 0, 30); w.part = "mane"
        w.rod([hold(q0 + W.unit(at(-0.10, 1, 0)) * 23 * j, 474, 1140) for j in range(3)], 24, 30, 22, STRIPE if i % 3 else W.BLUE)
    w.part = "tail"
    for j in (-1, 0, 1):
        w.rod([hold(at(-800 - 5 * i + 13 * j * (i > 8), 300 - 30 * i, 14 * j), 474, 1130) for i in range(17)], 20, 20, 28, lambda i, *_: W.BLUE if i % 6 == 5 else COAT if i < 8 else HAY)


def zoo(w):
    for i in range(-13, 14):                                               # straw, and the railing with nobody at it
        for j in range(-11, 12):
            p = at(76 * i + 20 * math.sin(3.1 * j), -800 - 24 * ((i * 5 + j * 3) % 3), 76 * j); w.part = "straw"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(0.10 * math.sin(i * 2.1), 1, 0.10 * math.cos(j * 1.7))), W.unit(at(math.cos(i * 1.7 + j), 0, math.sin(i * 1.7 + j))), (34, 16, 84), W.BLUE if (i * 3 + j) % 7 == 0 else HAY)
    for i in range(-10, 11):
        Q = [at(92 * i, -760 + 30 * h, -610) for h in range(20)]; Q = [v for v in Q if np.linalg.norm(v) < 1120]; w.part = "rail"
        if len(Q) > 3:
            w.rod(Q, 17, 17, 28, lambda i_, *_: W.BLUE if i_ % 6 == 5 else HAY)
    for y in (-200, -640):
        w.part = "rail"; w.rod([v for v in (at(31 * i, y, -575) for i in range(-29, 30)) if np.linalg.norm(v) < 1120], 24, 20, 29, lambda i, *_: W.BLUE if i % 5 == 0 else HAY)
    for i in range(-3, 4):                                                 # the letter, and it has been posted
        for j in range(-2, 3):
            w.part = "letter"; d = 1 if abs(i) == 3 or abs(j) == 2 or abs(j - (2 - abs(i) * 0.9)) < 0.5 else 0
            w.plate(at(-20 + 38 * i, -640 + 38 * j, 560), W.unit(at(0, 0.3, 1)), X, (34, 18, 34), W.BLUE if d else HAY)


def build(w):
    animal(w)
    zoo(w)
    B.first(w, "eye", "ear", "mane", "head", "body", "leg", "tail", "letter", "straw", "rail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 820, 820).tolist(), "target": at(720, 620, 100).tolist(), "fov": 80},
    "stripes": {"pos": at(-300, 1000, 760).tolist(), "target": at(-100, 700, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Kestrel", "Space"))]
HIVES = []
