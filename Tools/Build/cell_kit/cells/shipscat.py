"""A ship's cat on a plank in the middle of the sea, with the core for the lifebelt it's sitting in.

This is its third ship. The first two were on different sides.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "shipscat"
SEED = 1304
NAME = "Nobody Would Have Him on a Fourth One"
DESCRIPTION = "There were two thousand men on the big ship and when it went down they found a cat on a plank. So they took him on board and gave him a name. Five months later that one went down, and there he was. They put him on the aircraft carrier, which was famous for being lucky. It lasted three weeks. He was sitting on a bit of a motor launch and the man who picked him up said that he was angry but quite all right. After that they gave him a job on land. He lived in a sailors' home in Belfast, by the fire, and nobody there could be sure that it was true."
PARTS = {"nucleus": "Runcible", "membrane": "Krakenattack", "cytoplasm": ("Sawmill", "streams"), "sky": "Threeriddles"}
ORIGIN = {
    "maker": "a living cat a long way from land",
    "today": "a creature that is always the one that gets out",
    "needs": "something floating that you can get up on to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, WOOD, CAT = W.TEAMS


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


def sea_y(x, z):
    return -560 + 90 * math.sin(x * 0.0062 + 0.8) + 60 * math.sin(z * 0.0080 + x * 0.003)


def cat(w):
    P = curve([at(640, -330, -40), at(810, -20, -70), at(740, 380, -40), at(500, 650, 20), at(270, 770, 80)], 680, 1000, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 200), (0.25, 226), (0.55, 172), (0.82, 142), (1, 130)], [(0, 190), (0.25, 210), (0.55, 152), (0.82, 130), (1, 124)], back=W.unit(at(1, 0.4, 0)))
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.2 and s > 0.4 else W.BLUE if (i % 4 == 0 and abs(f) < 1.5) else CAT))
    c = at(110, 830, 170); f = W.unit(at(-0.30, -0.20, 0.93)); u = W.unit(at(-0.06, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (196, 164, 160), 330, (37, 23, 37), lambda q, d: W.BLUE if d[2] > 0.72 and d[1] < -0.22 else CAT)
    for m in (-1, 1):
        n_ = W.unit(f * 0.84 + s * m * 0.50 + u * 0.10); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); o = c + n_ * 168 + u * 10
        ball_ = (a_, b_, n_); w.part = "eye"
        ball(w, hold(o, 474, 1140), ball_, (56, 50, 26), 26, (26, 20, 26), SEA)
        for i in (-1, 0, 1):
            w.part = "slit"
            w.plate(hold(o + n_ * 48 + b_ * 23 * i, 474, 1145), n_, b_, (15, 20, 22), WOOD)
        for q in range(12):
            t = q / 12 * math.tau; w.part = "lid"
            w.plate(hold(o + n_ * 6 + a_ * math.cos(t) * 78 + b_ * math.sin(t) * (66 if math.sin(t) < 0 else 54), 474, 1142), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (18, 20, 34), WOOD)
        for i in range(6):                                                 # ears, back
            h = 1 - i / 6.3; g = W.unit(u * 0.85 + s * m * 0.60 - f * 0.12); w.part = "ear"
            for j in (-1, 0, 1):
                w.plate(hold(c + s * m * 104 + u * 128 + g * 27 * i + s * j * 42 * h, 474, 1150), W.unit(f + s * j * 0.4), g, (40 * h + 6, 22, 26), W.BLUE if j == 0 else CAT)
        for k_ in range(3):
            w.part = "whisker"; g = W.unit(s * m + u * (0.28 * (1 - k_)) + f * 0.25)
            w.rod([hold(c + f * 150 + s * m * 74 - u * (58 + 16 * k_) + g * (20 + 27 * i), 474, 1145) for i in range(7)], 11, 12, 27, W.BLUE)
        A = curve([at(520, 330, 130 + 80 * m), at(500, 40, 250 + 80 * m), at(480, -240, 270 + 80 * m), at(440, -400, 280 + 80 * m)], 520, 1080, 28); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 86), (0.5, 60), (1, 58)], [(0, 76), (0.5, 54), (1, 56)], back=Z), k, 32, 19, lambda s_, f_, i, q: ("leg", W.BLUE if i % 4 == 0 or s_ > 0.8 else CAT))
    w.part = "nose"
    for i in (-1, 0, 1):
        w.plate(hold(c + f * 172 + s * 22 * i - u * (32 + 10 * (i == 0)), 474, 1148), f, s, (20, 24, 20), WOOD)
    T = curve([at(700, -400, -160), at(860, -330, -330), at(700, -250, -560), at(330, -200, -720), at(-60, -260, -760)], 640, 1080, 28); w.part = "tail"        # wrapped round the back, out of the wet
    skin(w, B.Body(B.path(T), [(0, 66), (1, 44)], [(0, 66), (1, 44)], back=Y), len(T), 30, 19, lambda s_, f_, i, q: ("tail", W.BLUE if i % 4 == 0 else CAT))


def raft(w):
    """A bit of a ship, and the number off the side of it."""
    for j in range(-4, 5):
        L = 13 + (j * 5) % 4; off = 40 * math.sin(j * 2.1)
        for i in range(-L, L + 1):
            p = at(58 * i + off, -474 - 28 * abs(math.sin(j)) + 0.10 * 58 * i, 92 * j + 90)
            if not 480 < np.linalg.norm(p) < 1120:
                continue
            w.part = "plank"
            w.plate(p, W.unit(at(-0.10, 1, 0)), X, (43, 32, 27), W.BLUE if abs(i) == L or (i + 2 * j) % 9 == 0 else WOOD)
    for x in (-430, 330):
        for j in range(-9, 10):
            w.part = "beam"
            w.plate(hold(at(x, -560 + 0.10 * x, 48 * j + 90), 600, 1120), Y, Z, (46, 38, 45), W.BLUE if j % 6 == 0 else WOOD)
    for r in range(4):                                                     # the lifebelt, round the core, in its stripes
        k = 58; e = r / 4 * math.tau
        for q in range(k):
            a = q / k * math.tau; o = at(math.cos(a), 0.10 * math.cos(a), math.sin(a)); d = W.unit(o * math.cos(e) + Y * math.sin(e)); w.part = "belt"
            w.plate(o * 512 + d * 34 - Y * 330, d, at(-math.sin(a), 0, math.cos(a)), (30, 18, 27), W.BLUE if (q // 7) % 2 else WOOD)


def sea(w):
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 62 * (i + 0.5 * (j % 2)), 62 * j; y = sea_y(x, z) - 110; p = at(x, y, z); r = np.linalg.norm(p)
            if r > 1120 or r < 660:
                continue
            gx = (sea_y(x + 5, z) - sea_y(x - 5, z)) / 10; gz = (sea_y(x, z + 5) - sea_y(x, z - 5)) / 10; w.part = "sea"
            w.plate(p, W.unit(at(-gx, 1, -gz)), W.unit(at(1, gx, 0)), (56, 26, 56), W.BLUE if y > -560 or (i * 5 + j * 3) % 17 == 0 else SEA)
    for q in range(3):                                                     # and what is left of the third one, going down
        for i in range(9):
            for h in range(7):
                p = at(-300 - 60 * i + 70 * q * 0, -240 + 50 * h + 34 * i, -700 - 40 * q); r = np.linalg.norm(p)
                if 640 < r < 1120 and h * 50 < 330 - 26 * abs(i - 2):
                    w.part = "ship"
                    if q in (0, 2) or i in (0, 8):
                        w.plate(p, Z, X, (29, 22, 24), W.BLUE if h % 3 == 1 and i % 2 else WOOD)


def build(w):
    cat(w)
    raft(w)
    sea(w)
    B.first(w, "slit", "eye", "lid", "nose", "ear", "whisker", "head", "leg", "tail", "body", "belt", "beam", "plank", "ship", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 820, 1100).tolist(), "target": at(110, 780, 170).tolist(), "fov": 76},
    "belt": {"pos": at(-420, 60, 1060).tolist(), "target": at(0, -380, 200).tolist(), "fov": 92},
    "behind": {"pos": at(420, 520, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Mouse", "Time"), ("Wisp", "Charge"), ("Albatross", "Space"))]
HIVES = []
