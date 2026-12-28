"""A sow standing up in the dock with six piglets along the rail, and the core on trial between her feet.

They had got her a lawyer.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigtrial"
SEED = 1314
NAME = "The Piglets Were Let Off"
DESCRIPTION = "It was all done properly. There was a judge, and witnesses, and somebody to write it down, and the pig was kept in the prison beforehand, at the same rate per day as everybody else. She was asked if she had anything to say. It went against her. The six piglets had been there as well, and nobody could say that they hadn't, but it was held that they were very young, and their mother had set them a bad example. So they were let off. This was in France, in 1457. It is all still written down."
SUBJECT = "A sow and her six piglets on trial in a court of law, the medieval animal trial of Savigny, France, 1457."
PARTS = {"nucleus": "Theysaidwhen", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Pigsmight"}
ORIGIN = {
    "maker": "a living sow and her piglets, and somebody who takes things too seriously",
    "today": "a creature that can be blamed for something",
    "needs": "a place where it is decided what happens to a creature",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WIG, DOCK, PIG = W.TEAMS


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


def snout(w, c, f, u, r, part="snout"):
    s = np.cross(u, f)
    for R in (r, r * 0.62, r * 0.24):
        k = max(3, int(math.tau * R / (r * 0.36)))
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) + u * math.sin(t) * 0.82; hole = abs(R - r * 0.62) < 1 and abs(math.sin(t)) < 0.62; w.part = part
            w.plate(hold(c + o * R + f * (0 if not hole else 4), 474, 1150), f, -s * math.sin(t) + u * math.cos(t), (r * 0.34, 22, math.tau * R / k * 0.9), W.BLUE if hole or R == r else PIG)


def sow(w):
    c = at(0, 690, 200); f, u, s = W.unit(at(0, -0.16, 1)), W.unit(at(0, 1, 0.16)), X
    for d in W.fibonacci(400):
        p = c + s * d[0] * 238 + u * d[1] * 214 + f * d[2] * 190; n = W.unit(s * d[0] / 238 + u * d[1] / 214 + f * d[2] / 190); w.part = "head"
        w.plate(hold(p, 474, 1140), n, W.unit(np.cross(n, u)), (37, 22, 37), W.BLUE if (d[1] < -0.72) else PIG)
    for i in range(4):
        r = 122 - 6 * i; k = 18; w.part = "muzzle"
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) + u * math.sin(t) * 0.86
            w.plate(hold(c - u * 46 + f * (176 + 27 * i) + o * r, 474, 1140), o, f, (math.tau * r / k * 0.9, 21, 26), W.BLUE if i == 1 else PIG)
    snout(w, c - u * 46 + f * 276, f, u, 104)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.45 + f * 0.86 + u * 0.2); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); p = c + s * m * 122 + u * 74 + f * 152; w.part = "eye"
        w.plate(hold(p + n_ * 16, 474, 1150), n_, b_, (27, 24, 27), W.BLUE)
        for R, C, K in ((32, WIG, 9), (56, W.BLUE, 13)):
            for q in range(K):
                t = q / K * math.tau; w.part = "ring"
                w.plate(hold(p + n_ * 8 + (a_ * math.cos(t) + b_ * math.sin(t)) * R, 474, 1150), n_, -a_ * math.sin(t) + b_ * math.cos(t), (18, 22, math.tau * R / K * 0.88), C)
        for h in range(8):                                                 # ears that come down over everything
            hw = [2, 3, 3, 3, 2, 2, 1, 0][h]; q0 = c + s * m * (150 + 27 * h) + u * (188 - 2.2 * h * h - 6 * h) + f * (40 + 13 * h)
            for j in range(-hw, hw + 1):
                w.part = "ear"
                w.plate(hold(q0 + W.unit(np.cross(W.unit(s * m - u * 0.15 * h), W.unit(f + u * 0.4))) * 31 * j, 474, 1140), W.unit(f + u * 0.4), W.unit(s * m - u * 0.15 * h), (29, 20, 29), W.BLUE if abs(j) == hw and h > 2 else PIG)
        A = curve([at(m * 280, 500, 90), at(m * 470, 260, 210), at(m * 540, -40, 330), at(m * 500, -290, 430)], 500, 1080, 30)
        skin(w, B.Body(B.path(A), [(0, 128), (0.6, 92), (1, 72)], [(0, 128), (0.6, 92), (1, 72)], back=Z), len(A), 38, 18, lambda s_, f_, i, q: ("leg", W.BLUE if (3 * i + 5 * q) % 14 == 0 else PIG))
        for j in (-1, 1):
            for h in range(3):
                w.part = "trotter"
                w.plate(hold(at(m * 496 + 33 * j, -326 - 24 * h, 470 + 6 * h), 474, 1130), W.unit(at(0.25 * j, 0, 1)), Y, (52 - 7 * h, 40, 23), WIG)
    P = curve([at(0, 610, -40), at(0, 640, -260), at(0, 520, -500), at(0, 280, -700), at(0, -10, -800)], 640, 1060, 32); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 200), (0.4, 262), (0.8, 236), (1, 150)], [(0, 190), (0.4, 240), (0.8, 220), (1, 150)], back=Y), n, 44, 22, lambda s_, f_, i, q: ("body", W.BLUE if (3 * i + 5 * q) % 13 == 0 else PIG))
    for i in range(22):                                                    # a curl on the end
        t = i * 0.62; w.part = "curl"
        w.plate(hold(at(46 * math.cos(t), -60 + 44 * math.sin(t), -890 - 7.5 * i), 474, 1130), at(math.cos(t), math.sin(t), 0), at(-math.sin(t), math.cos(t), -0.25), (22, 20, 27), W.BLUE if i % 4 == 0 else PIG)


def dock(w):
    y0, x0, z0 = -400, 640, 470
    for i in range(-14, 15):                                               # a rail to stand up at, with spindles under it
        for m in (-1, 1):
            for p, g in ((at(45 * i, y0, z0 * m), X), (at(x0 * m, y0, 45 * i * z0 / x0), Z)):
                ln = 45 if g is X else 45 * z0 / x0
                if np.linalg.norm(p) < 1120:
                    w.part = "rail"
                    w.plate(p, Y, g, (66, 26, ln * 0.92), W.BLUE if i % 5 == 0 else WIG)
                    w.plate(p - Y * 330, Y, g, (66, 26, ln * 0.92), WIG)
                if i % 2 == 0:
                    for h in range(9):
                        q = p - Y * (40 + 31 * h); w.part = "spindle"; b = 24 + 13 * math.sin((h + 0.5) / 9 * math.pi * 3) ** 2
                        if np.linalg.norm(q) < 1110:
                            w.plate(q, W.unit(np.cross(g, Y)), Y, (b, b, 29), W.BLUE if h == 4 else DOCK)
    for i in range(-9, 10):
        for j in range(-7, 8):
            p = at(66 * i, y0 - 372, 64 * j)
            if np.linalg.norm(p) < 1120:
                w.part = "floor"
                w.plate(p, Y, X, (58, 22, 60), W.BLUE if (i + j) % 5 == 0 else WIG if (i + j) % 2 else DOCK)


def piglets(w):
    for q in range(6):                                                     # six of them, looking over the edge
        x = -345 + 138 * q; c = at(x, -330 + 12 * math.sin(q * 2.2), 488); f = W.unit(at(0.25 * math.sin(q * 1.9), 0.10, 1)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "piglet"
        ball(w, c, (s, u, f), (54, 52, 48), 34, (28, 20, 28), lambda i, d: PIG)
        for j in range(5):
            t = j / 5 * math.tau; w.part = "button"
            w.plate(hold(c + f * 62 - u * 8 + (s * math.cos(t) + u * math.sin(t)) * 18, 474, 1130), f, -s * math.sin(t) + u * math.cos(t), (15, 24, 20), W.BLUE)
        for m in (-1, 1):
            w.part = "piglet eye"
            w.plate(hold(c + s * m * 27 + u * 24 + f * 50, 474, 1130), f, u, (17, 22, 17), WIG)
            w.part = "piglet ear"
            for h in range(2):
                w.plate(hold(c + s * m * (44 + 18 * h) + u * (50 + 12 * h) + f * 8, 474, 1130), f, W.unit(s * m + u), (32 - 10 * h, 18, 24), W.BLUE if h else PIG)
            for h in range(2):
                w.part = "piglet foot"
                w.plate(hold(c + s * m * 28 - u * 52 + f * (34 + 22 * h), 474, 1130), u, f, (22, 20, 21), W.BLUE if h else PIG)


def judge(w):
    o = at(-800, 60, 120); f = W.unit(at(0.72, 0, 0.70)); s = np.cross(Y, f)          # up on a high desk, in a wig
    for h in range(10):
        for i in range(-3, 4):
            w.part = "desk"
            for z, n_ in ((60, f), (-60, -f)):
                w.plate(hold(o + s * 45 * i + f * z - Y * (60 + 40 * h), 474, 1130), n_, Y, (41, 22, 37), W.BLUE if h in (0, 5) or i in (-3, 3) else WIG)
    for i in range(-4, 5):
        for j in (-1, 0, 1):
            w.part = "desk"
            w.plate(hold(o + s * 44 * i + f * 50 * j - Y * 26, 474, 1130), Y, s, (46, 22, 41), WIG)
    c = o + Y * 210 - f * 20; w.part = "judge"
    ball(w, c, (s, Y, f), (74, 84, 72), 78, (27, 20, 27), lambda i, d: W.BLUE if d[2] > 0.25 else WIG)
    for h in range(9):                                                     # rolls of it, all the way down
        for i in range(12):
            t = i / 12 * math.tau; d = s * math.cos(t) + f * math.sin(t)
            if math.sin(t) > 0.35 and h < 7:
                continue
            w.part = "wig"
            w.plate(hold(c + d * (100 + 6 * math.sin(h * 1.9) + (12 if h < 3 else 0)) + Y * (84 - 34 * (8 - h)) , 474, 1140), d, np.cross(Y, d), (28, 32, 46), W.BLUE if (h + i) % 4 == 0 else WIG)
    for i in range(6):
        t = i / 6 * math.tau; w.part = "wig"
        w.plate(hold(c + Y * 104 + (s * math.cos(t) + f * math.sin(t)) * 48, 474, 1140), Y, -s * math.sin(t) + f * math.cos(t), (46, 28, 44), WIG)
    for m in (-1, 1):
        w.part = "frown"
        w.plate(hold(c + s * m * 30 + Y * 16 + f * 82, 474, 1140), f, s, (17, 24, 17), PIG)
        w.plate(hold(c + s * m * 32 + Y * 42 + f * 82, 474, 1140), f, W.unit(s - Y * m * 0.35), (14, 24, 36), WIG)
    for i in range(-1, 2):
        w.plate(hold(c - Y * (32 + 5 * abs(i)) + s * 22 * i + f * 80, 474, 1140), f, s, (12, 24, 19), PIG)
    w.part = "gavel"
    w.rod([hold(o + s * 120 + f * 60 + Y * (14 + 24 * i) + f * 9 * i, 474, 1130) for i in range(5)], 18, 20, 24, WIG)
    for i in range(-2, 3):
        w.plate(hold(o + s * (120 + 25 * i) + f * 110 + Y * 142, 474, 1130), Y, s, (54, 54, 23), W.BLUE if abs(i) == 2 else WIG)


def build(w):
    sow(w)
    piglets(w)
    judge(w)
    dock(w)
    B.first(w, "eye", "ring", "snout", "muzzle", "ear", "head", "button", "piglet eye", "piglet ear", "piglet foot", "piglet", "frown", "wig", "judge", "gavel", "trotter", "leg", "curl", "body", "desk", "rail", "spindle", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(280, 700, 1090).tolist(), "target": at(0, 650, 240).tolist(), "fov": 80},
    "piglets": {"pos": at(120, -180, 1130).tolist(), "target": at(0, -350, 480).tolist(), "fov": 84},
    "judge": {"pos": at(-420, 420, 1040).tolist(), "target": at(-790, 140, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 560, -900).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Warthog", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
