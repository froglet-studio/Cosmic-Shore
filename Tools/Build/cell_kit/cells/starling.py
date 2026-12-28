"""A starling on the edge of a sheet of music, singing it back, with the core lying in the curl of the page.

There is one note that it does its own way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "starling"
SEED = 1297
NAME = "It Prefers It Like That"
DESCRIPTION = "He was in a shop in Vienna and somebody was whistling his tune, and it was a bird. He had only finished it that spring and hardly anybody had heard it. It had got one note sharp and held on to another a bit too long. He wrote that down in his book, next to the price, and he wrote, that was beautiful. It lived in his house for three years. When it died he had everybody round in their best clothes, and they sang, and he read out a poem. He didn't do that for a lot of people."
PARTS = {"nucleus": "Almosthamlet", "membrane": "Symphony", "cytoplasm": ("Sonata", "even"), "sky": "Wildflowers"}
ORIGIN = {
    "maker": "a living starling learning a tune",
    "today": "a creature that sings back what it hears",
    "needs": "a tune that comes back a little bit different",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAGE, INK, BIRD = W.TEAMS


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


def sheet(u, v):
    """The page, u along the tune and v across it, curling up at both ends."""
    a = -math.pi / 2 + 1.18 * u; R = 700 + 62 * abs(u) ** 3
    return at(-R * 1.05 * math.cos(a) * -1, R * math.sin(a), 430 * v)


def page(w):
    k, m = 46, 17
    for i in range(k):
        u = 2 * (i + 0.5) / k - 1; T = W.unit(sheet(u + 0.02, 0) - sheet(u - 0.02, 0)); n_ = W.unit(np.cross(T, Z)); n_ = n_ if n_ @ -sheet(u, 0) > 0 else -n_
        for j in range(m):
            v = 2 * (j + 0.5) / m - 1; w.part = "page"
            w.plate(sheet(u, v), n_, T, (31, 17, 46), PAGE)
        for g in range(2):                                                 # two staves of five lines
            for l in range(5):
                w.part = "line"
                w.plate(sheet(u, -0.78 + 0.92 * g + 0.155 * l) + n_ * 30, n_, T, (35, 15, 13), W.BLUE)


def notes(w):
    tune = [(0, 2), (1, 2), (2, 3), (3, 3), (4, 2), (5, 1), (6, 4), (7, 3), (8, 2), (9, 2), (10, 1), (11, 0)]
    for g in range(2):
        for q, h in tune:
            u = -0.86 + q * 0.156; v = -0.78 + 0.92 * g + 0.155 * (4 - h); wrong = g == 1 and q == 7; p = sheet(u, v); T = W.unit(sheet(u + 0.02, 0) - sheet(u - 0.02, 0)); n_ = W.unit(np.cross(T, Z)); n_ = n_ if n_ @ -p > 0 else -n_
            C = BIRD if wrong else INK; w.part = "note"; k = 1.45 if wrong else 1
            for a in range(8):
                t = a / 8 * math.tau
                w.plate(p + n_ * 58 + (T * math.cos(t) * 1.25 + Z * math.sin(t)) * 26 * k, n_, W.unit(-T * math.sin(t) * 1.25 + Z * math.cos(t)), (20 * k, 24, 21 * k), C)
            w.plate(p + n_ * 58, n_, T, (26 * k, 24, 20 * k), W.BLUE if wrong else C)
            for a in range(5):                                             # its stem stands up off the page
                w.part = "stem"
                w.plate(p + n_ * (84 + 27 * a) + T * 32 * k, T, n_, (15, 14, 25), C)
            for a in range(2 + (q % 3 == 1)):
                w.plate(p + n_ * (196 - 26 * a) + T * (56 * k), n_, T, (24, 15, 24), C)


def bird(w):
    P = curve([at(660, 380, -30), at(600, 560, -10), at(440, 730, 20), at(260, 800, 50), at(110, 800, 80)], 640, 1010, 26); n = len(P)
    b = B.Body(B.path(P), [(0, 74), (0.35, 150), (0.70, 146), (1, 108)], [(0, 66), (0.35, 142), (0.70, 138), (1, 104)], back=W.unit(at(0.5, 1, 0)))
    skin(w, b, n, 37, 19, lambda s, f, i, q: ("body", INK if (3 * i + 2 * q) % 11 == 0 else W.BLUE if (2 * i + 3 * q) % 9 == 0 else BIRD))      # spots
    c = at(40, 800, 110); f = W.unit(at(-0.90, 0.28, 0.32)); u = W.unit(at(0.28, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (116, 112, 130), 200, (34, 22, 34), lambda q, d: W.BLUE if q % 7 == 0 else BIRD)
    for m in (-1, 1):                                                      # wide open
        g = W.unit(f + u * m * 0.30); w.part = "bill"
        w.rod([hold(c + f * 108 + u * m * 24 + g * (14 + 27 * i), 474, 1145) for i in range(8)], 44, 26, 27, lambda i, *_: W.BLUE if i == 7 else INK, normal=u, taper=lambda t: 1.1 - 0.75 * t)
        n_ = W.unit(s * m * 0.93 + f * 0.30 + u * 0.12); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 108 + u * 24, 474, 1140), (a_, b_, n_), (32, 32, 24), 14, (24, 20, 24), PAGE)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 110 + u * 24 + (a_ * math.cos(t) + b_ * math.sin(t)) * 50, 474, 1140), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (18, 18, 30), W.BLUE)
        for row in range(3):                                               # its wings, down and shaking
            for j in range(9 - 2 * row):
                q0 = b.at(0.80 - 0.055 * j - 0.06 * row, m * (1.10 + 0.10 * row), 30 + 23 * row); g = W.unit(at(0.72, -0.60, 0.30 * m)); L = [10, 6, 3][row]; w.part = "wing"
                w.rod([hold(q0 + g * (12 + 30 * i) + W.unit(at(0.6, 0.7, 0)) * -9 * j, 500, 1140) for i in range(L)], 33, 16, 30, lambda i, *_, L=L, row=row: W.BLUE if i == L - 1 else BIRD if row != 1 else INK, normal=Z * m)
        K = [b.at(0.42, m * 2.2, 0), b.at(0.42, m * 2.2, 0) + at(40, -80, 20 * m), at(700, 175, 70 * m)]; w.part = "leg"
        w.rod([hold(p, 500, 1130) for p in W.resample(np.array(K), 26)], 24, 24, 26, lambda i, *_: W.BLUE if i % 4 == 3 else INK)
    for j in range(7):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.50 + 0.05 * abs(j - 3), -0.85, 0.09 * (j - 3))) * (26 + 31 * i) + Z * 20 * (j - 3), 560, 1140) for i in range(9)], 28, 16, 31, lambda i, *_: W.BLUE if i == 8 else BIRD, normal=X)


def song(w):
    """What comes out: the same dots, in the air, and one of them higher than it should be."""
    c = at(-90, 850, 150)
    for q in range(9):
        t = q / 8; p = c + at(-120 - 720 * t, 90 * math.sin(2.6 * t) - 560 * t * t, 60 + 130 * t); wrong = q == 6; C = BIRD if wrong else INK; r = 24 + 5 * q
        if wrong:
            p = p * 1.09
        for a in range(9):
            e = a / 9 * math.tau; w.part = "sung"
            w.plate(hold(p + (X * math.cos(e) * 1.2 + Y * math.sin(e)) * r * 1.2, 520, 1130), Z, at(-1.2 * math.sin(e), math.cos(e), 0), (r * 0.8, 24, r * 0.95), C)
        for a in range(2 + q // 3):
            w.plate(hold(p + X * r * 1.5 + Y * (r + 14 + 30 * a), 520, 1140), X, Y, (20, 20, 28), W.BLUE)


def build(w):
    bird(w)
    song(w)
    page(w)
    notes(w)
    B.first(w, "eye", "ring", "bill", "head", "leg", "tail", "wing", "body", "sung", "note", "stem", "line", "page")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-120, 860, 980).tolist(), "target": at(80, 740, 90).tolist(), "fov": 92},
    "page": {"pos": at(0, 140, 1090).tolist(), "target": at(0, -560, 0).tolist(), "fov": 108},
    "behind": {"pos": at(420, 520, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Wisp", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
