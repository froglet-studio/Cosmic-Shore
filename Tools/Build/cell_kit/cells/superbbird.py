"""A bird of paradise in the middle of his dance, when there is no bird left, only a black oval with a smile on it.

The smile is his chest. The eyes are on the top of his head. The core is in the middle, where the nose would be.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "superbbird"
SEED = 1087
NAME = "There Was a Bird Here a Minute Ago"
DESCRIPTION = "He is a small black bird. He clicks twice, throws a cape up over his head, and turns into a smile. It is a wide blue smile on a black oval, with two eyes over it, and it goes snap, snap, snap round the lady in a half circle, bouncing. She has a look at it. The core is where its nose would be. Fly along the smile from one corner to the other."
PARTS = {"nucleus": "Bellowscamera", "membrane": "Theatre", "cytoplasm": ("Sweethearts", "layers"), "sky": "Peacocks"}
ORIGIN = {
    "maker": "a living bird of paradise and the log that he keeps clean",
    "today": "a creature has the shape that it has",
    "needs": "a creature that puts on another shape to be looked at, and takes it off again when nobody is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAPE, SMILE, LOG = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    r2 = x * x + y * y
    n = W.unit(at(-0.00124 * x, -0.00124 * y, 1.0))
    return at(x, y, -600 + 0.00062 * r2) + n * up, n


def brim(a):
    """Wide, flat on the top, and round underneath."""
    c, s = math.cos(a), math.sin(a)
    if s > 0:
        return 1 / (abs(c / 1040) ** 2.6 + abs(s / 860) ** 2.6) ** (1 / 2.6)
    return 1 / math.sqrt((c / 1040) ** 2 + (s / 800) ** 2)


def smile(x):
    """The line of its middle."""
    return -640 + 0.00062 * x * x


def cape(w):
    N = 46
    for i in range(N):                                                     # long feathers, all from behind the core
        a = (i + 0.5) / N * math.tau
        top = brim(a) * (1 + 0.018 * (-1) ** i)
        r = 420
        j = 0
        while r < top - 14:
            x, y = r * math.cos(a), r * math.sin(a)
            wide = math.tau * r / N * 0.88
            p, n = on(x, y, 14 * (i % 2))
            band = abs(y - smile(x)) < 128 * (1 - (abs(x) / 1010) ** 4) and abs(x) < 940 and y < 60
            if not band and 480 < np.linalg.norm(p) < 1130:
                q, _ = on(x * 1.03, y * 1.03, 14 * (i % 2))
                w.part = "cape"
                w.plate(p, n, W.unit(q - p), (wide, 7, 42), W.BLUE if r > top - 60 and i % 2 else CAPE)
            r += 47
            j += 1


def grin(w):
    for i in range(41):
        x = -920 + 46 * i
        half = 118 * (1 - (abs(x) / 1010) ** 4)
        n = max(1, int(2 * half / 42))
        for k in range(n):
            y = smile(x) + (-half + 2 * half * (k + 0.5) / n)
            p, nn = on(x, y, 52 - 14 * abs(k - (n - 1) / 2))
            if not 500 < np.linalg.norm(p) < 1130:
                continue
            q, _ = on(x + 20, smile(x + 20) + (y - smile(x)), 52)
            w.part = "smile"
            w.plate(p, W.unit(nn + W.unit(np.cross(nn, q - p)) * 0.30 * (k - (n - 1) / 2)), W.unit(q - p), (2 * half / n * 0.90, 40, 41), W.BLUE if k == n - 1 else SMILE)
    for m in (-1, 1):                                                      # not eyes
        p, nn = on(m * 330, 700, 50)
        w.part = "spot"
        for r, k in ((104, 0), (62, 18), (22, 32)):
            w.ring(p + nn * k, nn, r, 28 if r > 40 else 16, 34 if r > 40 else 20, 26, SMILE if r != 56 else W.BLUE, face="axis")


def himself(w):
    """A beak, straight up, and two feet, off the ground."""
    p, nn = on(0, 800, 70)
    w.part = "beak"
    for m in (-1, 1):
        w.rod([hold(p + Y * L + Z * (0.0010 * L * L + 16 * m), 500, 1135) for L in (0, 40, 80, 120, 160, 200)], 38, 24, 36, LOG, normal=Z * m, taper=lambda t: 1.2 - 0.9 * t)
    for m in (-1, 1):
        P = [at(m * 150, -700, -120), at(m * 190, -790, 10), at(m * 210, -800, 130)]
        w.part = "leg"
        w.rod(W.resample(np.array(B.bezier(P, 20)), 36), 40, 40, 34, LOG, normal=X)
        for j in range(4):
            f = (-0.7, 0.0, 0.7, math.pi)[j]
            d = W.unit(Z * math.cos(f) + X * math.sin(f) - Y * 0.35)
            w.part = "toe"
            w.rod([hold(P[-1] + d * L, 500, 1130) for L in (38, 74, 110)], 24, 20, 32, LOG, normal=Y, taper=lambda t: 1.1 - 0.4 * t)


def log(w):
    """Kept clean. He was up early with a leaf."""
    P = [hold(at(*p), 800, 1020) for p in ((-860, -640, 260), (-430, -930, 330), (60, -990, 330), (520, -900, 330), (880, -580, 250))]
    b = B.Body(B.path(np.array([hold(p, 800, 1010) for p in B.bezier(P, 60)])), 106, 104, back=Y)
    skin(w, b, 35, 52, 14, lambda s, f, i, q: ("log", W.BLUE if (i * 2 + 3 * q) % 13 == 0 else LOG))
    for s, m in ((0.0, -1), (1.0, 1)):
        c, z, o, s_ = b.frame(s)
        for r in (30, 72):
            w.part = "cut end"
            w.ring(c + z * m * 14, z * m, r, 38, 38, 20, W.BLUE if r == 30 else LOG, face="axis")


def herself(w):
    c = at(660, -560, 470)
    F = W.unit(at(-0.80, 0.22, -0.40))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)
    w.part = "lady"
    ball(w, c, (S_, U, F), (78, 88, 128), 92, (36, 17, 36), lambda q, d: W.BLUE if d[1] < -0.2 and q % 3 == 0 else CAPE)
    h = c + F * 130 + U * 104
    ball(w, h, (S_, U, F), (54, 54, 62), 36, (30, 18, 30), CAPE)
    w.part = "lady's beak"
    w.rod([h + F * L for L in (72, 104, 136)], 28, 24, 30, LOG, normal=U, taper=lambda t: 1.1 - 0.7 * t)
    for m in (-1, 1):
        w.part = "lady's eye"
        w.ring(h + S_ * m * 56 + F * 20 + U * 14, S_ * m, 17, 10, 16, 20, LOG, face="axis")
        w.part = "lady's leg"
        w.rod([c + S_ * m * 38 - Y * L for L in (100, 134, 168)], 22, 22, 32, LOG, normal=F)
    for j in range(5):
        for m in (-1, 1):
            w.part = "lady"
            w.plate(hold(c - F * (146 + 34 * j) + S_ * m * 17 - U * 8 * j, 500, 1130), U, F, (30, 13, 32), CAPE)


def build(w):
    grin(w)
    himself(w)
    herself(w)
    log(w)
    cape(w)
    B.first(w, "spot", "smile", "beak", "toe", "leg", "lady's eye", "lady's beak", "lady's leg", "lady", "log", "cut end", "cape")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "smile": {"pos": at(-560, -260, 860).tolist(), "target": at(-120, -360, -200).tolist(), "fov": 110},
    "lady": {"pos": at(900, -240, 960).tolist(), "target": at(200, -300, 0).tolist(), "fov": 110},
    "above": {"pos": at(120, 960, 520).tolist(), "target": at(0, 200, -200).tolist(), "fov": 112},
}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Quetzal", "Space"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
