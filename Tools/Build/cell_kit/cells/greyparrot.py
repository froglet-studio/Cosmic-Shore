"""A grey parrot with a tray of coloured things in front of it, and the core for the one it's been asked about.

It knows. It wants a nut first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "greyparrot"
SEED = 1302
NAME = "What Is Different, It Said, Colour"
DESCRIPTION = "She got him in a pet shop, and she asked the man to pick, so nobody could say that she'd got a clever one. She'd hold up two things and say what's the same, and he said shape. What's different. Colour. If he got bored he gave her all of the wrong ones, one after another, and that takes some doing. He asked what colour he was himself, and they told him, and he only had to be told six times. At night she put him in his cage and he always said the same thing. You be good, see you tomorrow."
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Birdcages", "cytoplasm": ("Tropical", "even"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "a living parrot at a table with somebody it likes",
    "today": "a creature that answers back",
    "needs": "a question with the answer in plain sight",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREY, TRAY, SCARLET = W.TEAMS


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


def parrot(w):
    P = curve([at(700, -160, -60), at(760, 180, -60), at(700, 500, -20), at(520, 720, 30), at(300, 830, 80)], 660, 1010, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 90), (0.30, 180), (0.62, 190), (0.85, 152), (1, 130)], [(0, 80), (0.30, 164), (0.62, 172), (0.85, 146), (1, 126)], back=W.unit(at(1, 0.3, 0)))
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 5 == 0 else GREY))
    c = at(170, 850, 140); f = W.unit(at(-0.86, -0.22, 0.46)); u = W.unit(at(-0.2, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (156, 160, 172), 330, (36, 22, 36), lambda q, d: W.BLUE if q % 5 == 0 else GREY)
    for i in range(9):                                                     # the big hook
        a = 0.15 + 0.23 * i; p = c + f * (120 + 130 * math.sin(a)) + u * (30 + 74 * math.cos(a) - 34 - 13 * i); g = W.unit(f * math.cos(a) - u * math.sin(a) * 0.9); w.part = "beak"; h = 66 * (1 - i / 9.8)
        for j in (-1, 0, 1):
            w.plate(hold(p + s * j * h * 0.62, 474, 1145), W.unit(np.cross(g, s) * -1 + s * j * 0.8), g, (h * 0.62 + 5, 24, 28), W.BLUE if j == 0 else TRAY)
    for i in range(4):
        w.part = "jaw"
        w.plate(hold(c + f * (134 + 22 * i) - u * (108 - 4 * i), 474, 1145), u, f, (74 - 13 * i, 24, 22), TRAY)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.86 + f * 0.46 + u * 0.22); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_)
        for r in range(3):                                                 # a pale face, with a pale eye in it
            k = (1, 8, 15)[r]
            for q in range(k):
                t = q / k * math.tau; w.part = "eye" if r < 2 else "ring"
                w.plate(hold(c + n_ * (168 - 3 * r) + (a_ * math.cos(t) + b_ * math.sin(t)) * 37 * r, 474, 1140), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)) if r else a_, (28 if r else 26, 22, 30), TRAY if r == 0 else W.BLUE if r == 1 else TRAY)
        for row in range(4):
            for j in range(8 - row):
                q0 = b.at(0.80 - 0.062 * j - 0.03 * row, m * (0.95 + 0.17 * row), 28); g = W.unit(at(0.30, -0.95, 0.05 * m)); L = [11, 7, 4, 2][row]; w.part = "wing"
                w.rod([hold(q0 + g * (10 + 31 * i), 500, 1138) for i in range(L)], 34, 15, 31, lambda i, *_, L=L: W.BLUE if i == L - 1 else GREY, normal=W.unit(at(0.6, 0.1, 0.8 * m)))
        K = [at(600, 90, 90 * m + 40), at(540, -180, 110 * m + 60), at(520, -330, 120 * m + 60)]; w.part = "leg"
        w.rod([hold(p, 520, 1130) for p in W.resample(np.array(K), 28)], 44, 44, 28, lambda i, *_: W.BLUE if i % 4 == 3 else GREY)
        for d in (-0.5, 0.5, 2.6, 3.7):
            w.part = "toe"
            w.rod([hold(at(520, -372, 120 * m + 60) + at(-math.cos(d), -0.08, math.sin(d)) * (26 + 27 * j), 490, 1130) for j in range(4)], 25, 26, 27, lambda j, *_: W.BLUE if j == 3 else TRAY)
    for j in range(9):                                                     # the tail, which is the only red thing it's got
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.10 + 0.04 * abs(j - 4), -1, 0.14 * (j - 4))) * (30 + 33 * i) + Z * 27 * (j - 4), 560, 1138) for i in range(12)], 42, 36, 33, lambda i, *_: W.BLUE if i == 11 else SCARLET, normal=X)


def thing(w, c, kind, r, C):
    """A ring, a square, a three-cornered one, a key or a cork."""
    f = W.unit(at(0, 0.45, 1)); a_ = X; b_ = np.cross(f, X); k = {"ring": 0, "square": 4, "three": 3}.get(kind, 5); w.part = "thing"
    if k == 0:
        for q in range(14):
            t = q / 14 * math.tau
            w.plate(c + (a_ * math.cos(t) + b_ * math.sin(t)) * r, f, -a_ * math.sin(t) + b_ * math.cos(t), (36, 46, r * 0.42), W.BLUE if q % 7 == 0 else C)
        return
    V = [a_ * math.cos(math.pi / 2 + q / k * math.tau + (math.pi / 4 if k == 4 else 0)) + b_ * math.sin(math.pi / 2 + q / k * math.tau + (math.pi / 4 if k == 4 else 0)) for q in range(k)]
    for q in range(k):
        for e in range(3):                                                 # each one is filled in, ring in ring
            A, Z_ = c + V[q] * r * (1.1 - 0.36 * e), c + V[(q + 1) % k] * r * (1.1 - 0.36 * e); m = max(1, int(np.linalg.norm(Z_ - A) / 30))
            for i in range(m):
                w.plate(A + (Z_ - A) * (i + 0.5) / m, f, W.unit(Z_ - A), (26, 44 if e == 0 else 34, np.linalg.norm(Z_ - A) / m * 0.94), W.BLUE if e == 0 and i == 0 else C)


def tray(w):
    f = W.unit(at(0, 0.94, 0.34)); a_ = X; b_ = np.cross(f, X)
    for i in range(-16, 17):
        for j in range(-9, 10):
            x, y = 52 * i, 52 * j; p = at(-80, -640, 170) + a_ * x + b_ * y
            if (x / 860) ** 2 + (y / 500) ** 2 > 1 or not 474 < np.linalg.norm(p) < 1125:
                continue
            e = (x / 860) ** 2 + (y / 500) ** 2 > 0.80; w.part = "rim" if e else "tray"
            w.plate(p + f * (26 if e else 0), f, X, (48, 40 if e else 15, 48), (W.BLUE if (i + j) % 2 else SCARLET) if e else TRAY)
    for q, (x, y, kind, r, C) in enumerate(((-560, 60, "square", 92, SCARLET), (-330, 250, "ring", 82, GREY), (-330, -190, "three", 100, GREY), (-60, 120, "square", 84, GREY), (180, 270, "three", 96, SCARLET), (230, -110, "ring", 86, SCARLET), (-70, -270, "five", 84, SCARLET), (470, 120, "square", 84, SCARLET))):
        p = at(-80, -640, 170) + a_ * x - b_ * y + f * 96
        if np.linalg.norm(p) > 474 + r:
            thing(w, p, kind, r, C)
    for q in range(5):                                                     # and the ones it's asked about, going up past the core
        a = 2.75 - 0.40 * q; p = at(math.cos(a), math.sin(a), 0.22) * (760 + 20 * (q % 2)); thing(w, p, ("ring", "three", "square", "five", "ring")[q], 78, SCARLET if q % 2 else TRAY)


def build(w):
    parrot(w)
    tray(w)
    B.first(w, "eye", "ring", "beak", "jaw", "head", "toe", "leg", "tail", "wing", "body", "thing", "rim", "tray")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-460, 860, 860).tolist(), "target": at(100, 810, 130).tolist(), "fov": 80},
    "tray": {"pos": at(-120, 60, 1120).tolist(), "target": at(-100, -620, 200).tolist(), "fov": 92},
    "behind": {"pos": at(420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Palm", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Space"))]
HIVES = []
