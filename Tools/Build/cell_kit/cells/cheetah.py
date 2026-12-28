"""A cheetah with all four feet off the ground and crossed over underneath it, and the core inside the bend.

Half of every stride is this shape. The other half is a straight line.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cheetah"
SEED = 1256
NAME = "It Has About Nine Seconds Left"
DESCRIPTION = "Its back folds up like a spring until its hind feet land in front of its front ones, and then it lets go. It does that four times a second and nobody on legs has ever gone faster. It can't roar, and it can't fight, and it can't keep this up. In about nine seconds it will have to lie down for half an hour, whatever has happened. The gazelle does not know the exact number, but it has a pretty good idea."
PARTS = {"nucleus": "Doingthehall", "membrane": "Plains", "cytoplasm": ("Halfandhalf", "streams"), "sky": "Savanna"}
ORIGIN = {
    "maker": "a living cheetah on dry grassland",
    "today": "a creature that chases",
    "needs": "a creature with one very good idea and no second one",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DUST, GRASS, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(-560, 120, -60), at(-600, 420, -40), at(-330, 690, 0), at(30, 790, 0), at(390, 680, 20), at(610, 400, 50), at(700, 300, 90)], 560, 1050, 32); n = len(P)
    spot = lambda i, q: W.BLUE if (i % 3 == 0 and (q + (i // 3) % 2) % 2 == 0) else CAT
    skin(w, B.Body(B.path(P), [(0, 150), (0.15, 190), (0.5, 136), (0.78, 200), (1, 120)], [(0, 130), (0.15, 160), (0.5, 122), (0.78, 175), (1, 110)]), n, 40, 13, lambda s, f, i, q: ("body", spot(i, q)))
    N = curve([at(640, 420, 90), at(720, 480, 220), at(730, 480, 330)], 560, 1080, 30); k = len(N)
    skin(w, B.Body(B.path(N), [(0, 128), (1, 96)], [(0, 128), (1, 96)], back=Y), k, 40, 18, lambda s, f, i, q: ("neck", spot(i, q)))
    c = at(720, 470, 450); f = W.unit(at(0.42, -0.10, 0.90)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (132, 122, 128), 150, (38, 20, 38), lambda q, d: W.BLUE if q % 5 == 0 and d[2] < 0.3 else CAT, keep=lambda d: d[2] > -0.7)
    w.part = "muzzle"
    ball(w, c + f * 118 - u * 44, (s, u, f), (70, 52, 58), 44, (32, 20, 32), lambda q, d: W.BLUE if q % 4 == 0 else CAT, keep=lambda d: d[2] > -0.2)
    w.plate(hold(c + f * 186 - u * 22, 470, 1140), f, u, (44, 24, 26), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(f * 0.80 + s * m * 0.52 + u * 0.22); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 134; w.part = "eye"
        w.plate(hold(e + n_ * 16, 470, 1140), n_, b_, (32, 26, 32), W.BLUE)
        for q in range(10):
            t = q / 10 * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 10 + g * 44, 470, 1140), n_, W.unit(g), (26, 30, 22), GRASS)
        w.part = "tear"                                                    # the line it is always about to cry down
        w.rod([hold(e + n_ * 26 - u * (52 + 26 * j) - s * m * (30 - 4 * j) + f * 10 * j, 470, 1140) for j in range(4)], 20, 22, 25, W.BLUE, normal=n_)
        for r, z in ((62, 0), (40, 18)):
            for q in range(9):
                t = math.pi * q / 8; o = c + s * m * 104 + u * 106 - f * 20; w.part = "ear"
                w.plate(hold(o + s * r * math.cos(t) + u * r * math.sin(t) + f * z * 0.4, 470, 1140), f, W.unit(s * math.cos(t) + u * math.sin(t)), (22, 20, 24), CAT if r > 50 else GRASS)
    fore = (([at(640, 280, 230), at(720, -40, 270), at(560, -400, 250), at(200, -620, 210), at(-110, -640, 190)], 0), ([at(620, 260, -150), at(740, -120, -180), at(640, -470, -190), at(330, -760, -190), at(40, -830, -190)], 1))
    hind = (([at(-580, 120, 210), at(-600, -170, 300), at(-760, -400, 330), at(-420, -640, 330), at(60, -760, 340), at(290, -770, 350)], 0), ([at(-560, 90, -200), at(-560, -190, -260), at(-740, -470, -260), at(-380, -780, -270), at(120, -900, -270)], 1))
    for limbs, top in ((fore, 112), (hind, 150)):
        for Q, far in limbs:
            L = curve(Q, 530, 1080, 30); k = len(L)
            skin(w, B.Body(B.path(L), [(0, top), (0.35, top * 0.55), (0.7, 44), (1, 46)], [(0, top), (0.35, top * 0.6), (0.7, 48), (1, 52)], back=X), k, 30, 12, lambda s_, f_, i, q: ("leg", spot(i, q) if i < k * 0.72 else CAT))
            g = W.unit(L[-1] - L[-4]); v = W.unit(np.cross(g, Z))
            for d in (-1.5, -0.5, 0.5, 1.5):
                w.part = "paw"
                w.rod([hold(L[-1] + g * (18 + 26 * j) + Z * d * (22 + 5 * j) + v * 6 * j * (1 if v @ Y < 0 else -1), 470, 1130) for j in range(4)], 21, 26, 25, lambda j, *_: W.BLUE if j == 3 else CAT, normal=v)
    T = curve([at(-560, 210, -60), at(-760, 260, -40), at(-960, 160, 120), at(-1000, -80, 330), at(-900, -240, 540), at(-800, -160, 700)], 560, 1100, 32); k = len(T)
    skin(w, B.Body(B.path(T), [(0, 58), (0.5, 44), (1, 56)], [(0, 58), (0.5, 44), (1, 56)], back=Y), k, 28, 17, lambda s_, f_, i, q: ("tail", W.BLUE if (i % 3 == 0 if i > k * 0.55 else (i + q) % 4 == 0) else CAT))


def plain(w):
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.74 + 0.04 * math.sin(6 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1146, -d, W.unit(np.cross(d, Z)), (54, 22, 58), W.BLUE if q % 9 == 0 else DUST)
    for q in range(150):                                                   # grass, lying down in the wind of it
        a = q * W.GOLDEN; h = -0.60 - 0.36 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); L = 4 + int(5 * ((q * 0.5698) % 1)); w.part = "grass"
        w.rod([hold(d * 1118 + Y * 27 * j - X * (3.4 * j * j) + Z * 4 * j * math.sin(q), 760, 1130) for j in range(L)], 40, 34, 31, lambda j, *_: W.BLUE if j == L - 1 else GRASS, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
    for q in range(26):                                                    # what it was standing on a moment ago
        t = q / 25; c = at(-260 - 640 * t, -790 + 330 * t * t + 90 * math.sin(2.1 * q), 520 * math.sin(1.9 * q) * (0.4 + 0.6 * t)); R = 34 + 62 * t; w.part = "dust"
        if not 600 < np.linalg.norm(c) < 1030:
            continue
        for i in range(16):
            a = i / 16 * math.tau * 1.5; e = X * math.cos(a) + Y * math.sin(a); w.plate(hold(c + e * R * (0.35 + 0.65 * i / 16) + Z * 9 * math.sin(3 * a), 470, 1130), Z, W.unit(np.cross(Z, e)), (22, 26, 30), W.BLUE if i % 5 == 0 else DUST)


def build(w):
    cat(w)
    plain(w)
    B.first(w, "eye", "eye ring", "tear", "muzzle", "ear", "head", "neck", "body", "paw", "leg", "tail", "dust", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 420, 1060).tolist(), "target": at(810, 540, 380).tolist(), "fov": 86},
    "feet": {"pos": at(-160, -560, 1080).tolist(), "target": at(0, -560, 160).tolist(), "fov": 104},
    "behind": {"pos": at(-1000, 420, 520).tolist(), "target": at(-300, 240, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gazelle", "Mass"), ("Vulture", "Charge"), ("Hare", "Time"), ("Zebra", "Space"))]
HIVES = []
