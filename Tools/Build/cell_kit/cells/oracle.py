"""An octopus over two glass boxes, with an arm in one of them, and the core between the two.

There's a mussel in both. Everybody in Germany is watching.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oracle"
SEED = 1299
NAME = "There Was a Mussel in Both of Them"
DESCRIPTION = "They put a mussel in each box, and a flag on each box, and whichever one he ate first was going to win. He got the first one right. He got all of them right. He did eight in a row. By then it was live on the television, and one side had promised him a medal and the other side had sent in recipes. There was a man in Spain who wanted to buy him. He retired after the final and didn't give any interviews. He had only ever thought that it was lunch."
PARTS = {"nucleus": "Nowtherace", "membrane": "Seaserpent", "cytoplasm": ("Eightarms", "even"), "sky": "Domes"}
ORIGIN = {
    "maker": "a living octopus in a tank with something to choose",
    "today": "a creature that chooses, and gets it right",
    "needs": "two things that are the same with a different sign on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, WATER, OCTOPUS = W.TEAMS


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


def boxes(w):
    for m in (-1, 1):
        c = at(m * 690, -330, 170); r = 205
        def q_(a, b_, n_):
            return c + a + b_ + n_
        for ax, bx, nx in ((X, Y, Z), (X, Y, -Z), (Z, Y, X), (Z, Y, -X), (X, Z, -Y), (X, Z, Y)):
            if m > 0 and nx @ Y > 0.5:                                     # this lid is off
                continue
            for i in range(-4, 5):
                for j in range(-4, 5):
                    edge = max(abs(i), abs(j)) == 4; face = nx @ Z > 0.5
                    if not edge and not (face and abs(i) <= 2 and abs(j) <= 2) and (i + j) % 2:
                        continue
                    p = c + ax * 47 * i + bx * 47 * j + nx * r; w.part = "frame" if edge else "flag" if face and abs(i) <= 3 and abs(j) <= 3 else "glass"
                    if not 474 < np.linalg.norm(p) < 1140 or (not edge and not face):
                        continue
                    sign = (j % 2 == 0) if m > 0 else (abs(i) == abs(j))   # stripes on one and a cross on the other
                    w.plate(p, nx, ax, (44, 26 if edge else 18, 44), W.BLUE if edge else OCTOPUS if sign else GLASS)
        for s_ in (-1, 1):                                                 # what is in it
            for i in range(-3, 4):
                h = math.cos(i / 3.6 * math.pi / 2); w.part = "mussel"
                for j in (-1, 0, 1):
                    w.plate(c + at(30 * i, -118 + s_ * 26 + s_ * 10 * h * (1 - abs(j)), 34 * j * h), W.unit(Y * s_ + Z * j * 0.5), X, (30 * h + 6, 18, 28), W.BLUE if j == 0 else WATER)
    for i in range(-4, 5):                                                 # the lid, on its way somewhere
        for j in range(-4, 5):
            f = W.unit(at(0.75, 0.55, 0.25)); a_ = W.unit(np.cross(f, Z)); b_ = np.cross(f, a_); p = at(940, 190, 150) + a_ * 43 * i + b_ * 43 * j; w.part = "lid"
            if np.linalg.norm(p) < 1135 and (max(abs(i), abs(j)) == 4 or (i + j) % 2 == 0):
                w.plate(p, f, a_, (40, 20, 40), W.BLUE if max(abs(i), abs(j)) == 4 else GLASS)


def octopus(w):
    M = curve([at(-150, 640, 60), at(-210, 800, -20), at(-330, 930, -120), at(-470, 960, -200)], 640, 1040, 30); n = len(M)
    b = B.Body(B.path(M), [(0, 130), (0.35, 175), (0.7, 205), (1, 120)], [(0, 130), (0.35, 150), (0.7, 170), (1, 90)], back=Z)
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("mantle", W.BLUE if (2 * i + 3 * q) % 9 == 0 else OCTOPUS))
    c = at(-60, 700, 190); f = W.unit(at(0.18, -0.25, 1)); u = W.unit(at(0.1, 1, 0.2)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (170, 120, 120), 230, (37, 23, 37), lambda q, d: W.BLUE if q % 11 == 0 else OCTOPUS)
    for m in (-1, 1):                                                      # eyes on lumps, with a slot across
        o = c + s * m * 118 + u * 88 + f * 60; n_ = W.unit(f * 0.85 + s * m * 0.35 + u * 0.2); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "lump"
        ball(w, o, (a_, b_, n_), (66, 60, 56), 60, (28, 20, 28), lambda q, d: OCTOPUS)
        for i in range(-2, 3):
            w.part = "slot"
            w.plate(hold(o + n_ * 78 + a_ * 21 * i, 474, 1145), n_, a_, (20, 24, 20), WATER)
        for q in range(12):
            t = q / 12 * math.tau; w.part = "ring"
            w.plate(hold(o + n_ * 70 + a_ * math.cos(t) * 62 + b_ * math.sin(t) * 40, 474, 1145), n_, W.unit(-a_ * math.sin(t) * 62 + b_ * math.cos(t) * 40), (16, 18, 28), W.BLUE)
    arms = [[(140, 640, 210), (430, 640, 290), (690, 400, 270), (740, 60, 190), (690, -190, 170), (690, -370, 170)],
            [(150, 620, 120), (520, 700, 90), (850, 520, 40), (1010, 230, 60), (1000, -20, 110)],
            [(60, 600, 20), (420, 660, -260), (720, 420, -380), (800, -60, -330), (620, -480, -300), (420, -640, -200)],
            [(-60, 600, -60), (-40, 560, -480), (40, 160, -760), (100, -360, -740), (-60, -760, -480)],
            [(-190, 600, 0), (-560, 560, -260), (-820, 200, -330), (-840, -260, -270), (-620, -660, -200)],
            [(-240, 620, 120), (-640, 640, 60), (-930, 340, 60), (-990, -60, 130), (-1010, -340, 170), (-900, -600, 200)],
            [(-240, 620, 220), (-540, 560, 330), (-700, 260, 330), (-660, 40, 270), (-560, -40, 300)],
            [(-10, 590, 300), (60, 520, 470), (230, 390, 560), (430, 230, 560), (560, 60, 500), (640, 0, 440)]]
    for k_, C in enumerate(arms):
        A = curve([at(*p) for p in C], 545, 1090, 27); n = len(A)
        S_ = [W.unit(np.cross(A[min(n - 1, i + 1)] - A[max(0, i - 1)], A[i])) for i in range(n)]
        skin(w, B.Body(B.path(A), [(0, 78), (0.5, 46), (1, 17)], [(0, 70), (0.5, 42), (1, 17)], back=Y), n, 27, 17, lambda s_, f_, i, q: ("arm", W.BLUE if i % 5 == 4 or q in (0, 1) else OCTOPUS))
        for i in range(1, n - 2, 2):                                       # suckers, on the side toward the core
            r = 66 - 48 * i / n + 14; d = -W.unit(A[i])
            for m in (-1, 1):
                w.part = "sucker"
                w.plate(hold(A[i] + d * r + S_[i] * m * 15, 474, 1130), d, W.unit(A[i + 1] - A[i]), (24 - 6 * i / n, 30, 25 - 6 * i / n), WATER)


def tank(w):
    for q, d in enumerate(W.fibonacci(1500)):                              # gravel
        if d @ Y > -0.62:
            continue
        w.part = "gravel"; r = (q * 0.7549) % 1
        w.plate(d * (1120 - 44 * r), W.unit(-d + 0.4 * at(math.sin(q * 2.1), 0, math.cos(q * 1.7))), W.unit(np.cross(d, X)), (34 + 24 * r, 26, 38 + 14 * r), W.BLUE if q % 7 == 0 else GLASS if q % 3 else WATER)
    for q in range(5):                                                     # a pump, bubbling
        for i in range(12):
            a = i * 1.1 + q; p = at(-760 + 380 * q + 26 * math.sin(a), -700 + 128 * i, -640 + 30 * math.cos(a)); r = 13 + 1.5 * i; w.part = "bubble"
            if 640 < np.linalg.norm(p) < 1120:
                for j in range(5):
                    t = j / 5 * math.tau
                    w.plate(p + (X * math.cos(t) + Y * math.sin(t)) * r, Z, at(-math.sin(t), math.cos(t), 0), (13, 18, r * 1.0), WATER)


def build(w):
    octopus(w)
    boxes(w)
    tank(w)
    B.first(w, "slot", "ring", "lump", "sucker", "head", "arm", "mantle", "frame", "flag", "mussel", "lid", "gravel", "bubble")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 760, 1080).tolist(), "target": at(-60, 700, 190).tolist(), "fov": 80},
    "box": {"pos": at(760, 120, 1000).tolist(), "target": at(690, -260, 170).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Octopus", "Charge"), ("Seahorse", "Space"))]
HIVES = []
