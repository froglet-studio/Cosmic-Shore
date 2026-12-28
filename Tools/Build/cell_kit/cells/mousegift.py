"""A cat walking over the core on somebody's bed, at ten to five in the morning, with a mouse.

It's a present.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mousegift"
SEED = 1426
NAME = "You Can Have the First Bite"
DESCRIPTION = "You're asleep. That's part of the trouble. It's been watching you for eleven years and you've never caught anything, not once, and it's worried. You go out all day and you come back with a bag. So it's brought you one. It's gone and got it specially, and it's carried it in through the flap and up all the stairs, making that noise, the one with its mouth full, and in a minute it's going to put it down on your chest where you'll find it. It isn't completely dead. That's so that you can have a go. Don't shout. It'll only think that you don't like that kind and get you a different one. Say thank you and put it under a flower pot. It'd do the same for its own children, if somebody hadn't seen to that."
SUBJECT = "A cat bringing a mouse home as a present to its sleeping owner."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Talltale", "cytoplasm": ("Crumbs", "even"), "sky": "Bedroom"}
ORIGIN = {
    "maker": "living cats, and somebody who can't look after themselves",
    "today": "a present that nobody wanted, given for a very good reason",
    "needs": "a bedroom, at the wrong time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOUSE, QUILT, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(-600, 380, -60), at(-440, 610, -40), at(-60, 690, 0), at(300, 700, 30), at(540, 640, 70)], 610, 900, 24); tube_(w, P, [(0, 92), (0.3, 132), (0.6, 124), (0.85, 128), (1, 96)], "cat", 34, 12, lambda t, f, i, q: QUILT if i % 4 == 3 and abs(f) < 1.9 else CAT)
    N = curve([P[-1], at(670, 640, 150), at(740, 610, 230)], 700, 1020, 22); tube_(w, N, [(0, 92), (1, 72)], "neck", 28, 15, lambda t, f, i, q: CAT)
    c = at(790, 590, 310); f = W.unit(at(0.10, -0.14, 0.98)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (138, 120, 116), 130, (32, 17, 32), lambda i, d: QUILT if d[1] > 0.45 and abs(d[0]) % 0.3 < 0.10 else CAT)
    for m in (-1, 1):
        for k in range(5):
            for q in range(-(4 - k), 5 - k, 2):
                w.part = "ear"; w.plate(hold(c + s * m * (86 + 6 * k) + s * q * 11 + u * (112 + 21 * k) - f * 4, 474, 1145), f, u, (21, 17, 20), MOUSE if q == 0 and k < 3 else CAT)
        o = W.unit(f + s * m * 0.42 + u * 0.2); e = c + W.unit(s * m * 0.42 + u * 0.24 + f * 0.86) * 128; t = W.unit(np.cross(Y, o)); b = np.cross(o, t); w.part = "eye"; w.plate(hold(e, 474, 1145), o, b, (13, 28, 38), W.BLUE)
        for r in (-1, 1):
            w.plate(hold(e + t * 20 * r, 474, 1145), o, b, (20, 24, 34), MOUSE)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + f * (122 - 6 * i) + s * m * (48 + 24 * i) + u * (-34 + (j - 1) * (14 + 5 * i)), 474, 1145) for i in range(7)], 10, 12, 21, MOUSE)
    w.part = "nose"; w.plate(hold(c + f * 134 - u * 16, 474, 1145), f, u, (24, 22, 18), QUILT); w.part = "muzzle"
    for m in (-1, 1):
        w.plate(hold(c + f * 126 + s * m * 25 - u * 42, 474, 1145), W.unit(f + s * m * 0.3), u, (42, 26, 34), MOUSE)
    q0 = c + f * 100 - u * 172                                              # the mouse, by the middle
    M = [q0 + s * (30 * i) - u * (0.62 * (i * 5) ** 2 / 3 * 0.35) + f * 8 for i in range(-4, 5)]
    for i, v in enumerate(M):
        r = (18, 34, 44, 48, 46, 42, 40, 30, 18)[i]
        for q in range(8):
            a = q / 8 * math.tau; g = W.unit(M[min(8, i + 1)] - M[max(0, i - 1)]); n1 = np.cross(g, f); o = n1 * math.cos(a) + f * math.sin(a); w.part = "mouse"; w.plate(hold(v + o * r, 474, 1145), W.unit(o), g, (r * 0.74, 14, 27), W.BLUE if i == 5 and q % 2 else MOUSE)
    g = W.unit(M[-1] - M[-3])
    for m in (-1, 1):
        w.part = "mouse ear"; w.plate(hold(M[7] + np.cross(g, f) * -34 * 0 + u * 42 + f * m * 26, 474, 1145), W.unit(f), u, (32, 15, 32), CAT); w.part = "mouse leg"; w.rod([hold(M[2 if m < 0 else 6] - u * (44 + 16 * i) + f * 10, 474, 1145) for i in range(3)], 12, 13, 15, QUILT)
    w.part = "mouse tail"; w.rod([hold(M[0] - g * 0 - s * (24 + 13 * i) - u * (20 + 22 * i) + s * 1.6 * i * i, 474, 1145) for i in range(9)], 13, 14, 22, QUILT)
    for K in ([P[-2] + Z * 60, at(530, 400, 170), at(545, 150, 190), at(530, -130, 190), at(540, -350, 200)], [P[-3] - Z * 70, at(560, 400, -120), at(690, 220, -90), at(620, 40, -40), at(700, -80, 0)],
              [P[1] + Z * 70, at(-590, 260, 140), at(-520, 30, 150), at(-600, -170, 150), at(-545, -350, 170)], [P[1] - Z * 80, at(-540, 240, -160), at(-480, 20, -170), at(-560, -170, -170), at(-500, -350, -170)]):
        Q = leg_(w, K, [(0, 92), (0.35, 58), (0.8, 42), (1, 52)], "leg", CAT, MOUSE, 28, 13)
    T = curve([P[0], at(-720, 470, -60), at(-790, 680, -50), at(-700, 850, -30), at(-610, 900, 0)], 640, 1060, 23); tube_(w, T, [(0, 46), (0.5, 38), (1, 28)], "tail", 26, 15, lambda t, f, i, q: MOUSE if t > 0.88 else QUILT if i % 4 == 3 else CAT)


def bed(w):
    for i in range(-14, 15):                                               # a quilt, with somebody under it
        for j in range(-12, 13):
            x, z = 68 * i, 70 * j; body = 150 * math.exp(-((z - 40) / 190) ** 2) * (1 - 0.4 * abs(math.sin(0.004 * x))); p = at(x, -640 + body - 0.00022 * (x * x + z * z), z); w.part = "quilt"
            if 500 < np.linalg.norm(p) < 1105:
                sl = -2 * (z - 40) / 190 ** 2 * body; w.plate(p, W.unit(at(0, 1, -sl)), X, (62, 18, 64), W.BLUE if (i + j) % 7 == 0 else MOUSE if (i // 2 + j // 2) % 4 == 0 else QUILT)
    c = at(-880, -500, 110); w.part = "sleeper"; f = W.unit(at(-0.2, 0.8, 0.55)); s = W.unit(np.cross(X, f)); u = np.cross(f, s); ball(w, c, (s, u, f), (92, 108, 88), 84, (32, 17, 32), lambda i, d: QUILT if d[1] < -0.35 or d[2] < -0.1 else MOUSE)
    for i in range(-7, 8):                                                 # the end of the bed
        h = 5 + int(3 * math.cos(0.22 * i)); w.part = "board"; w.rod([v for v in [at(74 * i, -560 + 27 * j - 0.3 * i * i, -760) for j in range(2 * h)] if np.linalg.norm(v) < 1105], 40, 30, 27, lambda j, *_: W.BLUE if j % 5 == 4 else QUILT)


def build(w):
    cat(w)
    bed(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "mouse ear", "mouse leg", "mouse tail", "mouse", "ear", "head", "neck", "leg", "cat", "tail", "sleeper", "quilt", "board")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 560, 1040).tolist(), "target": at(780, 560, 300).tolist(), "fov": 74},
    "sleeper": {"pos": at(-560, -260, 980).tolist(), "target": at(-760, -480, 120).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Beetle", "Space"))]
HIVES = []
