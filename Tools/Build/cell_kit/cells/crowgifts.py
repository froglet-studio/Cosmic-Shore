"""A crow on a bird table with something in its beak for the girl who puts the peanuts out, and the core on the tray.

It has thought about this. It has washed it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowgifts"
SEED = 1306
NAME = "It Left Her Half a Heart"
DESCRIPTION = "She was four and she used to drop her lunch. The crows worked that out. When she was eight she started doing it on purpose, every morning, peanuts on the tray and water in the bird bath. And then there were things on the tray when the peanuts were gone. An earring. A paper clip. A bit of blue glass, and a very small light bulb. She keeps them in a box with rows in it, with the dates on, and you're not to touch. Her favourite is a metal heart. The other half of it says friends, probably, and somebody else has got it."
PARTS = {"nucleus": "Piggybank", "membrane": "Giantskitchen", "cytoplasm": ("Migration", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "living crows in somebody's garden",
    "today": "a creature that says thank you",
    "needs": "somewhere to leave a thing for somebody",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, TREASURE, CROW = W.TEAMS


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


def crow(w):
    P = curve([at(840, 260, -90), at(740, 470, -60), at(570, 660, -10), at(380, 780, 50), at(250, 830, 90)], 660, 1000, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 84), (0.30, 160), (0.65, 168), (0.88, 136), (1, 122)], [(0, 76), (0.30, 146), (0.65, 152), (0.88, 130), (1, 118)], back=W.unit(at(0.6, 1, 0)))
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (2 * i + 3 * q) % 13 == 0 else CROW))
    c = at(140, 850, 150); f = W.unit(at(-0.90, -0.28, 0.36)); u = W.unit(at(-0.25, 1, 0.1)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (140, 138, 160), 270, (36, 22, 36), lambda q, d: W.BLUE if q % 11 == 0 else CROW)
    for i in range(10):                                                    # a big straight bill, a little open
        h = 1 - i / 11.5; w.part = "bill"
        for j in (-1, 0, 1):
            w.plate(hold(c + f * (146 + 27 * i) + u * (26 - 0.9 * i * i * 0.5) + s * j * 36 * h, 474, 1145), W.unit(u + s * j * 0.9), f, (38 * h + 5, 25, 26), W.BLUE if j == 0 and i % 3 == 0 else CROW)
        if i < 9:
            w.plate(hold(c + f * (142 + 27 * i) - u * (46 + 2.0 * i), 474, 1145), u, f, (62 * h, 25, 26), W.BLUE if i == 8 else CROW)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.88 + f * 0.42 + u * 0.22); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 138, 474, 1140), (a_, b_, n_), (36, 36, 24), 18, (24, 20, 24), TREASURE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 142 + (a_ * math.cos(t) + b_ * math.sin(t)) * 56, 474, 1142), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (17, 18, 32), W.BLUE)
        for row in range(3):
            for j in range(9 - row):
                q0 = b.at(0.84 - 0.06 * j - 0.04 * row, m * (0.95 + 0.22 * row), 28); g = W.unit(at(0.72, -0.68, 0.10 * m)); L = [12, 7, 3][row]; w.part = "wing"
                w.rod([hold(q0 + g * (10 + 31 * i), 500, 1138) for i in range(L)], 33, 15, 31, lambda i, *_, L=L: W.BLUE if i == L - 1 else CROW, normal=W.unit(at(0.5, 0.3, 0.8 * m)))
        K = [at(560, 440, 80 * m + 30), at(500, 220, 100 * m + 60), at(500, -40, 110 * m + 70), at(500, -250, 110 * m + 70)]; w.part = "leg"
        w.rod([hold(p, 520, 1130) for p in W.resample(np.array(K), 28)], 32, 34, 28, lambda i, *_: W.BLUE if i % 4 == 3 else CROW)
        for d in (-0.5, 0, 0.5, math.pi):
            w.part = "toe"
            w.rod([hold(at(500, -286, 110 * m + 70) + at(-math.cos(d), -0.05, math.sin(d)) * (24 + 26 * j), 478, 1130) for j in range(4)], 20, 24, 26, lambda j, *_: W.BLUE if j == 3 else CROW)
    for j in range(7):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.42, -0.90, 0.13 * (j - 3))) * (24 + 32 * i) + Z * 22 * (j - 3), 560, 1140) for i in range(9)], 32, 16, 32, lambda i, *_: W.BLUE if i == 8 else CROW, normal=W.unit(at(1, 0.4, 0)))
    o = c + f * 408 - u * 150; g = W.unit(at(0.25, 0, 1)); a_ = np.cross(Y, g)                 # half a heart, on a bit of chain
    H = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, math.pi, 15)]
    for k_ in (1.0, 0.70, 0.40):
        Q = [o + a_ * -x * 8.6 * k_ + Y * y * 8.6 * k_ for x, y in H]
        for p, q in zip(Q, Q[1:]):
            if np.linalg.norm(q - p) > 7:
                w.part = "heart"
                w.plate(hold((p + q) / 2, 478, 1140), g, W.unit(q - p), (24, 34 if k_ == 1 else 24, np.linalg.norm(q - p) * 0.9), W.BLUE if k_ == 1.0 else TREASURE)
    for i in range(8):                                                     # it comes to in the middle, in a zigzag
        w.part = "break"
        w.plate(hold(o + a_ * (14 if i % 2 else -6) + Y * (58 - 26 * i), 478, 1140), g, W.unit(Y + a_ * (0.8 if i % 2 else -0.8)), (13, 34, 25), W.BLUE)


def table(w):
    for i in range(-14, 15):
        for j in range(-8, 9):
            x, z = 58 * i, 58 * j; p = at(x, -540, z + 40); edge = abs(i) == 14 or abs(j) == 8
            w.part = "tray" if not edge else "lip"
            if np.linalg.norm(p) > 1120:
                continue
            w.plate(p, Y, X, (54, 15, 54), W.BLUE if edge or (j % 4 == 0 and i % 3 == 0) else TABLE)
            if edge:
                w.plate(p + Y * 46, X if abs(i) == 14 else Z, Y, (54, 34, 40), TREASURE)
    for h in range(16):
        for q in range(10):
            t = q / 10 * math.tau; o = at(math.cos(t), 0, math.sin(t)); p = at(0, -584 - 37 * h, 40) + o * 82; w.part = "post"
            if np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (25, 30, 35), W.BLUE if (h + q) % 7 == 0 else TREASURE)
    for q in range(4):                                                     # the braces
        t = q / 4 * math.tau + math.pi / 4; o = at(math.cos(t), 0, math.sin(t)); w.part = "brace"
        w.rod([at(0, -860, 40) + o * (104 + 31 * i) + Y * 31 * i for i in range(9)], 38, 38, 42, lambda i, *_: W.BLUE if i % 4 == 3 else TREASURE)


def treasures(w):
    f = Y
    def ringlet(c, r, C, up=Y, tall=46, wide=30):
        a_ = W.unit(np.cross(up, X + Z * 0.3)); b_ = np.cross(up, a_); k = max(7, int(math.tau * r / 27))
        for q in range(k):
            t = q / k * math.tau; w.part = "gift"
            w.plate(c + (a_ * math.cos(t) + b_ * math.sin(t)) * r, up, -a_ * math.sin(t) + b_ * math.cos(t), (wide, tall, math.tau * r / k * 0.9), W.BLUE if q % 5 == 0 else C)
    y = -486
    ringlet(at(-640, y + 46, 200), 74, TREASURE, W.unit(at(0.2, 0.5, 1)))   # an earring, a button, a bead, a cog, a key
    ringlet(at(-420, y, 330), 60, TREASURE); ringlet(at(-420, y, 330), 26, TREASURE)
    ringlet(at(60, y, 400), 72, TREASURE); ringlet(at(60, y, 400), 34, TREASURE)
    ringlet(at(290, y, 330), 46, TREASURE)
    for i in range(7):
        w.part = "gift"
        w.plate(at(350 + 28 * i, y, 330), Y, X, (22, 30, 25), W.BLUE if i == 6 else TREASURE)
        if i in (4, 6):
            w.plate(at(350 + 28 * i, y, 372), Y, Z, (20, 30, 28), TREASURE)
    for k_, L in ((0, 9), (1, 7), (2, 5)):                                 # a paper clip
        for m in (-1, 1):
            for i in range(L):
                w.part = "gift"
                w.plate(at(-250 + 26 * (i - L / 2) + 13 * k_, y, 210 + m * (62 - 20 * k_) + 190), Y, X, (13, 28, 24), TREASURE if (m > 0 or k_) else W.BLUE)
    w.part = "bulb"                                                        # and a very small light bulb
    ball(w, at(-690, y + 74, -170), (X, Y, Z), (76, 92, 76), 80, (30, 20, 30), lambda q, d: W.BLUE if q % 6 == 0 else TREASURE)
    for q in range(46):                                                    # peanuts
        a = q * W.GOLDEN; r = 470 + 330 * ((q * 0.7549) % 1); p = at(r * math.cos(a) * 1.0, y - 6, 40 + 0.52 * r * math.sin(a)); w.part = "nut"
        if p[0] ** 2 < 780 ** 2:
            for m in (-1, 1):
                w.plate(p + at(math.cos(q * 1.3), 0, math.sin(q * 1.3)) * 15 * m, Y, at(math.cos(q * 1.3), 0, math.sin(q * 1.3)), (25, 30, 25), TABLE)


def build(w):
    crow(w)
    table(w)
    treasures(w)
    B.first(w, "eye", "ring", "break", "heart", "bill", "head", "toe", "leg", "tail", "wing", "body", "gift", "bulb", "lip", "tray", "nut", "post", "brace")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 800, 920).tolist(), "target": at(40, 790, 140).tolist(), "fov": 80},
    "tray": {"pos": at(-120, -60, 1130).tolist(), "target": at(-100, -480, 220).tolist(), "fov": 92},
    "behind": {"pos": at(420, 520, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Squirrel", "Space"))]
HIVES = []
