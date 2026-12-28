"""An ant milking a greenfly on a rose stem, with the core for the drop.

She strokes it on the back and it says when. She has two hundred of them and she knows them all.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "aphidfarm"
SEED = 1296
NAME = "She Has Two Hundred Head"
DESCRIPTION = "They have been farmers for a good deal longer than we have. She takes them out to the best leaf in the morning. She strokes one on the back, like you'd knock at a door, and it gives her a drop of something sweet, and she says thank you and goes on to the next. If a ladybird comes there's trouble. In the winter she takes their eggs indoors and keeps them with her own, and in spring she carries them out again, one at a time, and puts them back on the roses. The gardener has got views about this."
PARTS = {"nucleus": "Youmissedabit", "membrane": "Thirdonedown", "cytoplasm": ("Valentine", "even"), "sky": "Andthenthemouse"}
ORIGIN = {
    "maker": "living ants and living greenfly on a rose",
    "today": "a creature that keeps other creatures",
    "needs": "a herd that somebody looks after",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HERD, ROSE, ANT = W.TEAMS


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


def aphid(w, c, g, u, r, tag="aphid"):
    """A fat green pear on six thin legs, with two little exhausts."""
    g = W.unit(g); u = W.unit(u - g * (u @ g)); s = np.cross(u, g); big = r > 130
    P = np.array([c - g * r * 1.35, c - g * r * 0.6, c + g * r * 0.3, c + g * r * 1.0, c + g * r * 1.4]); P = W.resample(P, 36 if big else 28); b = B.Body(B.path(P), [(0, r * 0.25), (0.25, r * 0.85), (0.5, r * 0.95), (0.8, r * 0.55), (1, r * 0.30)], [(0, r * 0.25), (0.25, r * 0.80), (0.5, r * 0.86), (0.8, r * 0.52), (1, r * 0.30)], back=u)
    skin(w, b, len(P), 40 if big else 32, 19, lambda s_, f_, i, q: (tag, W.BLUE if i % 4 == 0 else HERD))
    for m in (-1, 1):
        w.part = tag + "eye"
        w.plate(hold(b.at(0.93, m * 1.0, 16), 474, 1140), b.out(0.93, m * 1.0), g, (r * 0.20 + 8, 24, r * 0.20 + 8), ANT)
        w.part = tag + "horn"
        w.rod([hold(b.at(0.97, m * 0.45, 14) + W.unit(u * 0.45 + s * m * 0.5 - g * 0.55 * (j > 1) + g * 0.3) * 25 * j, 474, 1145) for j in range(9 if big else 4)], 11, 13, 25, lambda j, *_: W.BLUE if j % 3 == 2 else HERD)
        w.part = tag + "pipe"
        w.rod([hold(b.at(0.17, m * 0.65, 8) + W.unit(u * 0.8 - g * 0.6 + s * m * 0.2) * (8 + 23 * j), 474, 1145) for j in range(3 if big else 2)], 22 if big else 15, 22 if big else 15, 23, lambda j, *_: W.BLUE)
        for z in (0.40, 0.58, 0.76):
            q0 = b.at(z, m * 1.45, 20); L = 5 if big else 2; w.part = tag + "leg"
            w.rod([hold(q0 + s * m * (4 + 23 * j) - u * (12 * j) + g * (z - 0.58) * (60 + 80 * j), 474, 1140) for j in range(L)], 13, 14, 27, lambda j, *_, L=L: W.BLUE if j == L - 1 else HERD)


def ant(w):
    """The farmer."""
    A = [at(-880, 180, -120), at(-640, 610, -30), at(-380, 800, 60), at(-120, 830, 180)]
    def seg(p, q, r0, r1, r2, tag):
        P = W.resample(np.array([p, p + (q - p) * 0.5 + W.unit(p) * 14, q]), 28); b = B.Body(B.path(P), [(0, r0), (0.45, r1), (1, r2)], [(0, r0), (0.45, r1 * 0.92), (1, r2)], back=W.unit(p + q))
        skin(w, b, len(P), 34, 19, lambda s_, f_, i, q_: (tag, W.BLUE if (i % 5 == 4) else ANT)); return b
    seg(at(-930, 60, -150), at(-760, 480, -70), 50, 152, 46, "gaster")
    for t in (0.3, 0.7):
        w.part = "waist"
        ball(w, at(-745, 500, -60) + (at(-620, 610, -20) - at(-745, 500, -60)) * t, (X, Y, Z), (34, 40, 34), 20, (26, 20, 26), lambda q, d: ANT)
    th = seg(at(-620, 620, -20), at(-330, 800, 70), 46, 86, 50, "thorax")
    c = at(-170, 800, 220); f = W.unit(at(0.62, -0.50, 0.60)); u = W.unit(at(0.2, 0.8, 0.45)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (124, 100, 136), 210, (36, 24, 36), lambda q, d: W.BLUE if q % 12 == 0 else ANT)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.88 + f * 0.30 + u * 0.36); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 116, 474, 1140), (a_, b_, n_), (38, 46, 26), 22, (25, 20, 25), HERD)
        w.part = "jaw"
        w.rod([hold(c + f * (128 + 23 * i) + s * m * (60 - 2.6 * i * i) - u * 34, 474, 1148) for i in range(5)], 32, 30, 24, lambda i, *_: W.BLUE if i == 4 else ANT, taper=lambda t: 1.1 - 0.5 * t)
        F = W.resample(np.array([c + f * 104 + s * m * 48 + u * 44, c + f * 170 + s * m * 130 + u * 150, c + f * 330 + s * m * 120 + u * 90, c + f * 470 + s * m * 60 - u * 60]), 27); w.part = "feeler"
        w.rod([hold(p, 474, 1148) for p in F], 21, 22, 27, lambda i, *_: W.BLUE if i % 4 == 3 else ANT)      # one on each side, stroking
        for z, (kx, ky), (ex, ey) in ((0.15, (-0.7, 0.9), (-1.0, -0.6)), (0.5, (0.1, 1.0), (-0.3, -0.9)), (0.85, (0.8, 0.8), (0.9, -0.5))):
            q0 = th.at(z, m * 1.7, 0); K = q0 + at(kx * 60, 110 * ky, m * 150); E = q0 + at(ex * 110, -250, m * 260 - 30); L = W.resample(np.array([q0, K, (K + E) / 2 + at(0, 20, m * 40), E, E + at(30, -40, 30 * m)]), 28); w.part = "leg"
            w.rod([hold(p, 474, 1135) for p in L], 24, 24, 28, lambda i, *_: W.BLUE if i % 5 == 4 else ANT, taper=lambda t: 1.2 - 0.5 * t)


def rose(w):
    """The stem goes all the way round, with thorns. There is a bud coming."""
    A = curve([at(-1010, -300, 20), at(-600, -720, 60), at(0, -850, 60), at(560, -720, 30), at(860, -260, -30), at(900, 260, -80), at(660, 700, -120), at(420, 880, -140)], 840, 1040, 32); n = len(A)
    b = B.Body(B.path(A), [(0, 84), (0.6, 66), (1, 46)], [(0, 84), (0.6, 66), (1, 46)], back=Z)
    skin(w, b, n, 34, 19, lambda s, f, i, q: ("stem", W.BLUE if q % 5 == 0 else ROSE))
    for i in range(3, n - 4, 5):
        f_ = i * 1.9; s_ = i / (n - 1); o = b.out(s_, f_); g = W.unit(A[i + 1] - A[i]); w.part = "thorn"
        w.rod([hold(b.at(s_, f_, 10) + o * 26 * j - g * 5 * j * j, 640, 1140) for j in range(3)], 40, 26, 26, lambda j, *_: W.BLUE if j == 2 else ROSE, taper=lambda t: 1.1 - 0.8 * t)
    o = A[-1]; g = W.unit(A[-1] - A[-4])
    for r in range(5):                                                     # the bud
        for q in range(9):
            t = (q + 0.5 * (r % 2)) / 9 * math.tau; a_ = W.unit(np.cross(g, Z)); b_ = np.cross(g, a_); e = a_ * math.cos(t) + b_ * math.sin(t); w.part = "bud"
            w.plate(hold(o + g * (24 + 38 * r) + e * (88 * math.sin(math.pi * (0.22 + 0.68 * r / 4))), 640, 1140), W.unit(e + g * (0.5 if r > 2 else -0.2)), g, (60 * math.sin(math.pi * (0.22 + 0.68 * r / 4)), 22, 42), W.BLUE if r == 0 else ROSE)
    for k_, (i, out) in enumerate(((int(n * 0.16), at(-0.6, -0.4, 0.7)), (int(n * 0.50), at(0.7, 0.2, -0.7)), (int(n * 0.70), at(0.5, 0.2, 0.8)), (int(n * 0.34), at(0.0, 0.1, -1)))):
        g = W.unit(out); d = W.unit(A[i]); e = W.unit(np.cross(d, g)); L = 9
        for j in range(L):                                                 # leaves with saw edges
            h = math.sin(math.pi * (0.10 + 0.86 * j / (L - 1))) ** 0.8; p = A[i] + g * (80 + 33 * j)
            w.part = "leaf"
            w.plate(hold(p, 640, 1130), d, g, (20, 24, 32), W.BLUE)
            for m in (-1, 1):
                for v in range(1 + (h > 0.6)):
                    w.plate(hold(p + e * m * (34 + 46 * v) * (0.6 + 0.4 * h) + d * 9 * (v + 1) + g * 6 * (v + 1), 640, 1132), W.unit(d - e * m * 0.3), W.unit(g + e * m * 0.35), (42 * h, 18, 30), ROSE)
    return A, b


def build(w):
    ant(w)
    A, b = rose(w)
    n = len(A)
    aphid(w, at(570, 260, 330), at(0.25, -0.95, 0.05), at(-0.25, 0.1, 1) * 1.0, 165, "cow")          # the one being milked, tail up to the core
    for q in range(17):
        i = int(n * (0.10 + 0.80 * q / 16)); f_ = [2.6, 3.6, 0.6, 3.1, -0.6][q % 5]; s_ = i / (n - 1); r = 50 + 22 * ((q * 0.7549) % 1); o = b.out(s_, f_); g = W.unit(A[min(n - 1, i + 1)] - A[i]) * (1 if q % 4 else -1)
        c = b.at(s_, f_, r * 0.9 + 34)
        if 474 + r < np.linalg.norm(c) < 1110 - r * 0.6:
            aphid(w, c, g, o, r)
    B.first(w, "eye", "cowpipe", "coweye", "cowhorn", "cowleg", "cow", "feeler", "jaw", "head", "waist", "leg", "thorax", "gaster", "aphidleg", "aphideye", "aphid", "aphidpipe", "aphidhorn", "thorn", "bud", "stem", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 760, 1000).tolist(), "target": at(-140, 760, 240).tolist(), "fov": 92},
    "cow": {"pos": at(900, 60, 760).tolist(), "target": at(560, 240, 300).tolist(), "fov": 92},
    "herd": {"pos": at(-200, -520, 1040).tolist(), "target": at(0, -700, 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Rose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Ladybird", "Time"), ("Bee", "Charge"), ("Lacewing", "Space"))]
HIVES = []
