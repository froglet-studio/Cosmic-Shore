"""Two hands under a trout, and the trout goes over the top of the core like a bridge.

It thinks that it's the weed.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "trout"
SEED = 1365
NAME = "He Is Only Tickling It"
DESCRIPTION = "You lie on the bank with your sleeve rolled up, and it's very cold. You put your hand in a long way behind him, and you don't do anything. Then you move one finger. He thinks it's a bit of weed. You go along underneath, just touching, just the ends of your fingers, up and down, and he likes it. He leans. He goes all dreamy and a bit cross-eyed. It takes about a quarter of an hour to get up as far as his chin. After that you're supposed to throw him out on the grass, that's what it's for, that is the whole point of learning it. She'd got as far as the chin. She was still there at tea time."
SUBJECT = "Trout tickling, catching a brown trout by hand by rubbing its belly."
PARTS = {"nucleus": "Logrollers", "membrane": "Riverbank", "cytoplasm": ("Angling", "streams"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "living trout, and a cold clear river",
    "today": "a creature that goes quiet if you are very gentle with it",
    "needs": "a river that is worth lying still beside",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAND, WEED, TROUT = W.TEAMS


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


def trout(w):
    P = curve([at(760, 60, 160), at(680, 420, 130), at(400, 680, 100), at(0, 770, 80), at(-400, 660, 60), at(-690, 380, 40), at(-790, 60, 20)], 600, 1040, 28); n = len(P); W_ = [(0, 78), (0.10, 132), (0.32, 178), (0.62, 152), (0.90, 66), (1, 62)]
    b = B.Body(B.path(P), W_, [(t, r * 0.72) for t, r in W_], back=Y); skin(w, b, n, 36, 14, lambda t, f, i, q: ("trout", HAND if abs(f) > 2.4 and i % 3 else W.BLUE if t > 0.14 and abs(f) < 1.9 and (i * 5 + q * 7) % 8 == 0 else TROUT))
    f = W.unit(P[0] - P[3]); s = Z; u = W.unit(np.cross(s, f)); u = u if u @ X > 0 else -u
    for g_, m_ in ((0.24, 4), (-0.34, 4)):                                 # a mouth, slightly open, slightly silly
        d = W.unit(f + u * g_); w.part = "jaw"
        for i in range(m_):
            for j in (-1, 0, 1):
                w.plate(hold(P[0] + d * (14 + 24 * i) + s * j * (34 - 6 * i) + u * (26 if g_ > 0 else -26), 474, 1130), W.unit(u * (1 if g_ > 0 else -1) + s * j * 0.6), f, (34 - 5 * i, 22, 23), W.BLUE if i == 3 else TROUT)
    for m in (-1, 1):
        c = b.at(0.07, 1.25 * m, 4); w.part = "eye"; o = W.unit(c - P[int(0.07 * n)])
        for r, z, C in ((0, 26, W.BLUE), (28, 16, HAND), (52, 2, HAND)):
            k = max(1, int(math.tau * r / 28)); a1 = W.unit(np.cross(o, f)); a2 = np.cross(o, a1)
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(c + o * z + (a1 * math.cos(t) + a2 * math.sin(t)) * r, 474, 1140), o, f, (25, 22, 25), C)
        for t0 in (0.22, 0.56):
            q0 = b.at(t0, 2.3 * m, 6); w.part = "fin"; g = W.unit(P[int(t0 * n) + 2] - P[int(t0 * n)])
            for j in range(4):
                w.rod([hold(q0 + W.unit(-W.unit(P[int(t0 * n)]) * 0.45 + Z * m * 0.9 + g * (0.3 + 0.2 * j)) * (8 + 24 * i), 474, 1130) for i in range(6 - j)], 23, 14, 23, lambda i, *_: W.BLUE if i > 3 else WEED)
    for j in range(8):
        q0 = b.at(0.40 + 0.022 * j, 0, 8); w.part = "fin"; w.rod([hold(q0 + (Y + (P[n // 2 + 1] - P[n // 2]) / 28 * 0.5) * 23 * i, 474, 1135) for i in range(max(2, 6 - j // 2))], 17, 23, 22, lambda i, *_: W.BLUE if i == 3 else WEED)
    g = W.unit(P[-1] - P[-3]); e = np.cross(Z, g)
    for j in range(-4, 5):
        d = W.unit(g + e * 0.17 * j); w.part = "tail"; w.rod([hold(P[-1] + d * (12 + 27 * i), 474, 1130) for i in range(6 + (abs(j) > 2))], 27, 15, 26, lambda i, *_: W.BLUE if i > 4 else TROUT, normal=Z)


def hand(w, m):
    """Palm up. One is under his chest and the other's under where his tail begins."""
    c = at(m * 560, -520, 230); up = W.unit(at(-0.10 * m, 1, 0.05)); side = X * m
    for i in range(6):                                                     # palm
        for j in range(5):
            w.part = "palm"; w.plate(hold(c + at(m * (-150 + 58 * i), -26 + 6 * abs(j - 2) + 7 * abs(i - 2.5), 54 * (j - 2)), 474, 1125), W.unit(up + Z * 0.12 * (j - 2)), X, (50, 40, 54), W.BLUE if (i + j) % 6 == 0 else HAND)
    for j in range(4):                                                     # four fingers, curling up, and the first one moving
        q0 = c + at(-m * 170, 10, 58 * (j - 1.5)); L = [10, 12, 11, 8][j]; bend = 0.13 + (0.05 if j == 0 else 0); F = [q0]
        for i in range(L):
            a = 0.15 + bend * i; F.append(F[-1] + at(-m * math.cos(a), math.sin(a) + 0.10, 0) * 25)
        w.part = "finger"; w.rod([hold(v, 474, 1125) for v in F], 47, 44, 24, lambda i, *_, L=L: W.BLUE if i in (4, 8) or i == L else HAND, taper=lambda t: 1.1 - 0.25 * t)
    T = [c + at(m * (20 - 15 * i), 34 + 24 * i, 150 - 2 * i * i) for i in range(8)]; w.part = "finger"; w.rod([hold(v, 474, 1125) for v in T], 54, 48, 24, lambda i, *_: W.BLUE if i == 4 else HAND)
    A = curve([c + at(m * 160, -30, 0), c + at(m * 300, -130, 60), c + at(m * 330, -260, 200)], 520, 1090, 28); k = len(A); V = [(0, 112), (0.4, 86), (1, 100)]
    a = B.Body(B.path(A), V, V, back=Y); skin(w, a, k, 34, 24, lambda t, f, i, q: ("arm", W.BLUE if t > 0.78 else HAND))


def river(w):
    for q in range(17):                                                    # the weed, which is what it thinks it is
        x = -880 + 110 * q; z = -330 - 60 * (q % 4); L = 15 + 5 * (q % 4)
        Q = [at(x + 46 * math.sin(0.30 * i + q) + 5 * i, -900 + 29 * i, z + 20 * math.cos(0.4 * i + q)) for i in range(L)]; Q = [v for v in Q if 500 < np.linalg.norm(v) < 1118]; w.part = "weed"
        if len(Q) > 4:
            w.rod(Q, 46, 15, 28, lambda i, *_: W.BLUE if i % 5 == 4 else WEED)
    for i in range(-13, 14):
        for j in range(-11, 12):
            h = 26 * abs(math.sin(i * 2.7 + j * 1.9)); p = at(80 * i + 30 * math.sin(j), -960 + h, 78 * j); w.part = "stone"
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(0.25 * math.sin(i * 1.7), 1, 0.25 * math.cos(j * 2.3))), X, (60 + 10 * math.sin(i + j), 26, 60), W.BLUE if (i * 3 + j * 5) % 7 == 0 else WEED)


def build(w):
    trout(w)
    for m in (-1, 1):
        hand(w, m)
    river(w)
    B.first(w, "eye", "jaw", "finger", "palm", "fin", "tail", "trout", "arm", "weed", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, 260, 840).tolist(), "target": at(700, 250, 140).tolist(), "fov": 80},
    "hands": {"pos": at(0, -260, 1130).tolist(), "target": at(-120, -480, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crayfish", "Mass"), ("Mayfly", "Time"), ("Caddis", "Charge"), ("Minnow", "Space"))]
HIVES = []
