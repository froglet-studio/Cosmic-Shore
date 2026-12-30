"""A horse jumping right over the core, with somebody very small holding on.

The fence was only supposed to be a metre.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "showjumper"
SEED = 1359
NAME = "She Had Been Told It Was the Small One"
DESCRIPTION = "It is meant to be a red one and a white one and then a turn. The pony has seen something else, over by the ice cream van, and it has gone for that instead. It isn't allowed, there are flags. It took off about a yard too early. It's got all four feet tucked up like a cat, and its ears are forward, and it is having the best day of its life. She's shut her eyes. She's holding on to the hair. Her number has come off. There is a noise that her mother makes, and she can hear it. They are all going to say that she was very brave. She'll be asked how she did it."
SUBJECT = "A pony at a gymkhana show jumping over a fence with a small girl riding it."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Trojanhorse", "cytoplasm": ("Coronation", "streams"), "sky": "Bigtop"}
ORIGIN = {
    "maker": "living ponies, and somebody to be cross with them",
    "today": "a creature that jumps things because they are there",
    "needs": "a jump that takes you clean over the heart of a place",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POLE, RIDER, PONY = W.TEAMS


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


def pony(w):
    P = curve([at(-600, 300, 0), at(-470, 540, 0), at(-180, 700, 0), at(160, 740, 0), at(430, 640, 0), at(620, 640, 10), at(800, 560, 30)], 640, 980, 27); n = len(P); W_ = [(0, 130), (0.14, 200), (0.38, 188), (0.60, 196), (0.74, 142), (0.90, 100), (1, 84)]
    b = B.Body(B.path(P), W_, [(t, r * 0.8) for t, r in W_], back=Y); skin(w, b, n, 42, 14, lambda t, f, i, q: ("pony", W.BLUE if i % 7 == 6 else PONY))
    H = curve([P[-1] + at(10, 10, 5), at(900, 450, 80), at(890, 270, 130)], 640, 1040, 25); k = len(H); V = [(0, 98), (0.4, 86), (0.75, 58), (1, 56)]
    h = B.Body(B.path(H), V, V, back=at(1, 0.5, 0)); skin(w, h, k, 30, 16, lambda t, f, i, q: ("head", W.BLUE if i in (3, 7) or (abs(f) < 0.5 and t > 0.2) else RIDER if i > k - 3 else PONY))
    for m in (-1, 1):
        w.part = "eye"; e = H[int(k * 0.32)]; w.plate(hold(e + Z * m * 94, 474, 1140), Z * m, Y, (34, 26, 34), RIDER); w.plate(hold(e + Z * m * 114, 474, 1140), Z * m, Y, (17, 17, 17), W.BLUE)
        w.part = "ear"; w.rod([hold(P[-1] + at(34 + 12 * i, 84 + 23 * i, 46 * m), 474, 1140) for i in range(4)], 34, 18, 23, lambda i, *_: W.BLUE if i == 3 else PONY, taper=lambda t: 1.1 - 0.6 * t)
        for K in ((at(430, 560, 110 * m), at(640, 330, 130 * m), at(560, 130, 150 * m), at(690, 20, 150 * m)), (at(-540, 330, 110 * m), at(-690, 90, 130 * m), at(-560, -110, 140 * m), at(-760, -250, 140 * m))):
            Q = W.resample(np.array([v + at(26 * m, -20 * m, 0) for v in K]), 25); U = [(0, 98), (0.35, 60), (0.45, 56), (0.62, 48), (0.9, 38), (1, 50)]; a = B.Body(B.path([hold(v, 540, 1060) for v in Q]), U, U, back=X)
            skin(w, a, len(Q), 27, 15, lambda t, f, i, q, L=len(Q): ("leg", RIDER if i > L - 4 else W.BLUE if i == L - 4 else PONY))
    for i in range(17):                                                    # mane and tail, all standing up
        q0 = b.at(0.64 + 0.33 * i / 16, 0, 12); w.part = "mane"; w.rod([hold(q0 + W.unit(at(-0.75, 0.75, 0.1 * math.sin(i))) * 23 * j, 474, 1140) for j in range(4 + i % 2)], 22, 26, 22, lambda j, *_: W.BLUE if j == 3 else RIDER)
    for j in range(7):
        w.part = "tail"; w.rod([hold(P[0] + at(-60 - 27 * i, 70 + (16 - 5 * j) * i * 0.8 - 1.5 * i * i, 15 * (j - 3)), 474, 1130) for i in range(12)], 17, 17, 26, lambda i, *_: W.BLUE if i % 5 == 4 else RIDER)


def rider(w):
    c = at(130, 940, 0)
    for h in range(5):                                                     # leaning forward, face in the hair
        for q in range(8):
            t = q / 8 * math.tau; r = [58, 60, 56, 52, 40][h]; p = c + at(28 * h, 27 * h, 0) + (X * math.cos(t) + Z * math.sin(t)) * r; w.part = "rider"
            w.plate(hold(p, 474, 1135), X * math.cos(t) + Z * math.sin(t), Y, (math.tau * r / 8 * 0.88, 17, 25), W.BLUE if h == 0 or (h == 2 and q in (3, 4)) else RIDER)
    hd = c + at(196, 118, 0); w.part = "hat"; ball(w, hd, (X, Y, Z), (56, 52, 52), 44, (26, 20, 26), lambda i, d: W.BLUE if i % 7 == 0 else POLE if d @ Y > -0.1 else RIDER)
    for i in range(3):
        w.plate(hold(hd + at(62 + 14 * i, 0 - 5 * i, 0), 474, 1140), Y, Z, (17, 16, 70 - 12 * i), POLE)
    for m in (-1, 1):
        w.part = "rider"; w.rod([hold(c + at(100 + 24 * i, 84 - 12 * i, m * (62 - 5 * i)), 474, 1135) for i in range(6)], 24, 22, 23, RIDER)
        w.rod([hold(at(150 + 15 * i - 5 * i * i, 900 - 27 * i, m * (120 + 24 * math.sin(i * 0.5))), 474, 1135) for i in range(6)], 36, 28, 25, lambda i, *_: W.BLUE if i > 3 else POLE)
    for m in (-1, 1):                                                      # two plaits
        w.part = "plait"; w.rod([hold(hd + at(-50 - 24 * i, 6 * math.sin(i) + 9 * i, 40 * m), 474, 1140) for i in range(5)], 19, 19, 22, lambda i, *_: W.BLUE if i == 3 else PONY)


def ring_(w):
    for z in (-170, 170):                                                  # the fence is underneath, for a much smaller horse
        for j in range(4):
            Q = [at(-640 + 32 * i, -540 - 74 * j, z) for i in range(41)]; Q = [v for v in Q if 480 < np.linalg.norm(v) < 1120]; w.part = "pole"
            w.rod(Q, 42, 42, 30, lambda i, *_: POLE if (i // 5) % 2 else W.BLUE if i % 5 == 0 else RIDER)
        for m in (-1, 1):
            w.part = "stand"
            for i in range(12):
                for q in range(3):
                    p = at(m * (700 + 44 * q), -860 + 36 * i, z)
                    if np.linalg.norm(p) < 1120 and i < 11 - 2 * q:
                        w.plate(p, Z, Y, (38, 24, 32), W.BLUE if i % 4 == 0 else POLE)
            w.part = "flag"
            for i in range(4):
                for q in range(3 - i // 2):
                    w.plate(hold(at(m * 700 + 27 * i, -400 - 25 * q, z), 474, 1120), Z, X, (22, 15, 25), RIDER if m > 0 else POLE)
    for i in range(-13, 14):
        for j in range(-12, 13):
            p = at(78 * i, -900, 78 * j); w.part = "grass"
            if np.linalg.norm(p) < 1122:
                w.plate(p, Y, X, (68, 15, 68), W.BLUE if (i + 3 * j) % 7 == 0 else POLE if (j // 3) % 2 else RIDER)
    for q in range(26):                                                    # bunting
        t = math.pi * (1.05 + 0.90 * q / 25); p = at(1010 * math.cos(t), -140 - 60 * abs(math.sin(q * math.pi / 5)), 780 * math.sin(t)); g = at(-math.sin(t), 0, math.cos(t)); w.part = "flag"
        if np.linalg.norm(p) < 1120:
            for h in range(3):
                w.plate(p - Y * 24 * h, W.unit(np.cross(Y, g)), g, (22, 14, 50 - 15 * h), W.BLUE if h == 0 else [POLE, RIDER, PONY][q % 3])


def build(w):
    pony(w)
    rider(w)
    ring_(w)
    B.first(w, "eye", "ear", "hat", "plait", "rider", "mane", "head", "tail", "leg", "pony", "flag", "pole", "stand", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "rider": {"pos": at(300, 1000, 660).tolist(), "target": at(240, 960, 0).tolist(), "fov": 84},
    "fence": {"pos": at(-700, -420, 900).tolist(), "target": at(-200, -640, 100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
