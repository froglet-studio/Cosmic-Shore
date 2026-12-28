"""A flying squirrel spread out flat over the core, on its way to the next tree.

It cannot fly. Nobody has told it, and it would rather you did not.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flyingsquirrel"
SEED = 1238
NAME = "Strictly Speaking, It Is Falling"
DESCRIPTION = "It has a loose skin from its wrists to its ankles, and huge eyes, and a flat tail for steering. It runs to the end of the branch, and does not stop, and holds out all four corners of itself. It goes a hundred metres like that in the dark without a sound, and turns round a tree on the way, and lands on the next one with its head already pointing up, in case an owl was watching. Come up at it from below, along the edge of the skin from hand to foot, under the core where it hangs against its stomach, and out along the tail."
PARTS = {"nucleus": "Hamsterwheel", "membrane": "Itwasbyatree", "cytoplasm": ("Offthecliff", "streams"), "sky": "Itisforthewinter"}
ORIGIN = {
    "maker": "a living flying squirrel between two old trees at night",
    "today": "a creature either has wings or stays on its branch",
    "needs": "a creature that has made one leaf of itself",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARK, SKIN, FUR = W.TEAMS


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


HAND = {m: at(m * 840, 560, 250) for m in (-1, 1)}
FOOT = {m: at(m * 700, -640, 210) for m in (-1, 1)}


def sheet(x, y):
    """The skin it holds out. x from -1 to 1 across, y from 0 at the neck to 1 at the tail. It bellies back in the middle."""
    e = 1 - 0.20 * math.sin(math.pi * y); X_ = (840 * (1 - y) + 700 * y) * e; top = 560 + 60 * (1 - abs(x)) ** 1.5; bot = -640 + 110 * (1 - abs(x))
    z = 240 - 760 * (1 - x * x * 0.92) * math.sin(math.pi * (0.10 + 0.80 * y)) ** 0.8
    return at(x * X_, top * (1 - y) + bot * y, z)


def skinflap(w):
    nx, ny = 34, 25
    for i in range(ny):
        for q in range(nx):
            x, y = (q + 0.5) / nx * 2 - 1, (i + 0.5) / ny; p = sheet(x, y); dx = sheet(x + 0.03, y) - sheet(x - 0.03, y); dy = sheet(x, y + 0.02) - sheet(x, y - 0.02); n_ = W.unit(np.cross(dx, dy))
            if not 470 < np.linalg.norm(p) < 1122:
                continue
            edge = q in (0, nx - 1) or i in (0, ny - 1); w.part = "edge" if edge else "skin"
            w.plate(p, n_, W.unit(dy), (np.linalg.norm(dx) / 0.06 * 2 / nx * 0.86, 22 if edge else 27, np.linalg.norm(dy) / 0.04 / ny * 0.86), FUR if edge else W.BLUE if q % 6 == 2 or abs(x) < 0.04 else SKIN)


def squirrel(w):
    for m in (-1, 1):
        for a, b, c, th in ((at(m * 180, 560, 330), at(m * 520, 660, 330), HAND[m], 62), (at(m * 170, -560, 330), at(m * 460, -560, 360), FOOT[m], 72)):
            T = curve([a, b, c + Z * 40], 490, 1112, 32)
            skin(w, B.Body(B.path(T), [(0, th * 1.3), (1, th * 0.66)], [(0, th * 1.2), (1, th * 0.6)], back=-Z), len(T), 33, 30, lambda s, f, i, q: ("limb", W.BLUE if i % 6 == 5 else FUR))
            o = W.unit(c - b)
            for k in range(4):                                             # fingers, all of them out
                g = W.unit(o + W.unit(np.cross(o, Z)) * (k - 1.5) * 0.42 + Z * 0.15); w.part = "finger"
                w.rod([hold(c + Z * 40 + g * (46 + 27 * j), 480, 1134) for j in range(4)], 25, 24, 25, lambda j, *_: W.BLUE if j == 3 else BARK)
    c = at(0, 690, 500); f = W.unit(at(0, -0.62, 1)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (182, 150, 140), 230, (36, 26, 36), lambda q, d: BARK if d[1] < -0.35 else FUR, keep=lambda d: d[2] > -0.5)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.62 + u * 0.22 + f * 0.76); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 160
        for r, k in ((0, 1), (32, 6)):                                     # very big eyes, for very little light
            for q in range(k):
                t = q / k * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye"
                w.plate(hold(e + n_ * 16 + g * r, 470, 1130), n_, b_ if k == 1 else g, (34, 26, 34) if k == 1 else (32, 26, 28), W.BLUE)
        for q in range(14):
            t = q / 14 * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 8 + g * 70, 470, 1130), n_, g, (29, 34, 28), BARK)
        for j in range(5):
            w.part = "ear"
            w.plate(hold(c + s * m * (128 + 12 * j) + u * (126 + 24 * j) - f * 20, 470, 1130), f, W.unit(u + s * m * 0.4), ((58, 70, 64, 46, 24)[j], 26, 26), W.BLUE if j == 1 else FUR)
        for j in range(3):
            w.part = "whisker"
            w.rod([hold(c + s * m * (74 + 30 * i) - u * (52 + (j - 1) * 12 * i * 0.6) + f * (122 - 5 * i), 470, 1130) for i in range(6)], 12, 12, 28, W.BLUE)
    w.part = "nose"
    w.plate(c + f * 156 - u * 34, f, s, (30, 28, 44), W.BLUE)
    P = curve([at(0, -540, 120), at(0, -760, 190), at(0, -930, 330), at(0, -960, 520)], 520, 1112, 30); n = len(P)  # flat, for steering
    for i, (a, b) in enumerate(zip(P, P[1:])):
        g = W.unit(b - a); nn = W.unit(np.cross(X, g)); wd = 190 * math.sin(math.pi * (0.16 + 0.76 * i / n)) ** 0.6
        for q in range(6):
            w.part = "tail"
            w.plate((a + b) / 2 + X * (q - 2.5) / 6 * 2 * wd, nn, W.unit(g + X * (q - 2.5) * 0.14), (wd / 3 * 0.86, 26, 29), W.BLUE if i % 5 == 4 else FUR)


def trees(w):
    """The one it left and the one it wants."""
    for m in (-1, 1):
        for q in range(15):
            a = m * (1.42 + 0.075 * (q - 7)); wob = 0.02 * math.sin(3 * q)
            for j in range(34):
                h = -900 + 54 * j; r = math.sqrt(max(0, 1118 ** 2 - h * h)); aa = a * 1 + wob * math.sin(0.5 * j)
                if r < 500 or (j * 3 + q * 7) % 11 == 0:
                    continue
                p = at(r * math.sin(aa), h, r * math.cos(aa) - 60); w.part = "bark"
                w.plate(hold(p, 900, 1120), -W.unit(at(p @ X, 0, p @ Z)), Y, (62, 17 if q % 3 else 26, 50), W.BLUE if q % 5 == 2 else BARK)


def build(w):
    squirrel(w)
    skinflap(w)
    trees(w)
    B.first(w, "eye", "nose", "eye ring", "whisker", "ear", "head", "finger", "limb", "tail", "edge", "skin", "bark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(130, 560, 1130).tolist(), "target": at(0, 640, 480).tolist(), "fov": 80},
    "under": {"pos": at(420, -760, 800).tolist(), "target": at(0, 60, 60).tolist(), "fov": 112},
    "back": {"pos": at(-500, 640, -880).tolist(), "target": at(0, 100, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squirrel", "Mass"), ("MoonMoth", "Charge"), ("BarnOwl", "Time"), ("Flittermouse", "Space"))]
HIVES = []
