"""A kakapo in the bowl that it has dug, blown up like a ball, booming, with the core for the breath it has taken.

It can be heard three miles off. There is nobody three miles off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kakapo"
SEED = 1081
NAME = "Can Anybody Hear Me"
DESCRIPTION = "It is a parrot, it weighs as much as a cat, and it cannot fly. It walks up a hill, digs a bowl to sit in, blows itself up until it is round, and booms, once every two seconds, all night, for three months. There are not many of them left. The core is the breath it is holding. Fly in past the edge of the feathers and out along the sound."
PARTS = {"nucleus": "Balloons", "membrane": "Watchers", "cytoplasm": ("Secondserve", "layers"), "sky": "Homewiththeshopping"}
ORIGIN = {
    "maker": "a living kakapo and the hill that it walked up",
    "today": "a call reaches as far as the caller can",
    "needs": "a creature that uses the ground to be louder: it digs a bowl, and the shape of the bowl carries the sound where it could never go",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, SOUND, BOWL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def bird(w):
    for q, d in enumerate(W.fibonacci(760)):                               # a ball, open in front
        x, y, z = d @ X, d @ Y, d @ Z
        a = math.atan2(y + 0.10, x)
        if z > 0.30 and math.hypot(x, y + 0.10) < 0.80:
            continue
        if y > 0.88:
            continue
        rim = z > 0.12 and math.hypot(x, y + 0.10) < 0.96
        r = 520 + 40 * abs(x) + 30 * max(0, -y)
        g = W.unit(-Y - d * (-Y @ d))
        w.part = "ruff" if rim else "feather"
        w.plate(d * r, W.unit(d + Y * 0.20), g, (52, 30 if rim else 7, 58), W.BLUE if q % (3 if rim else 8) == 0 else GREEN)
    for m in (-1, 1):                                                      # wings, held out a little, not of any use
        for row in range(7):
            for j in range(3 + row % 2):
                t = row / 6
                p = at(m * (600 + 150 * t + 14 * j), 250 - 560 * t + 0 * j, -20 + 62 * (j - 1.5) - 40 * t)
                w.part = "wing"
                w.plate(hold(p, 500, 1100), W.unit(at(m, 0.25, 0.25)), W.unit(at(m * 0.28, -1, 0)), (54, 20, 84), W.BLUE if row == 6 else GREEN)
    h = at(0, 735, 130)
    F = W.unit(at(0.0, -0.22, 1))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)

    def look(q, d):
        return BOWL if d[2] > 0.42 and math.hypot(d[0], d[1] + 0.05) < 0.86 and q % 2 == 0 else W.BLUE if q % 9 == 0 else GREEN
    w.part = "head"
    ball(w, h, (S_, U, F), (236, 200, 196), 215, (46, 12, 46), look)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(F * 0.88 + S_ * m * 0.46 + U * 0.05)
        e = h + S_ * m * 118 + U * 34 + F * 186
        w.ring(e, n_, 56, 26, 28, 28, BOWL, face="axis")
        w.ring(e + n_ * 10, n_, 20, 18, 18, 30, W.BLUE, face="axis")
        for j in range(8):                                                 # whiskers, for finding the way in the dark
            f = -1.5 + 0.34 * j
            d = W.unit(S_ * m * math.cos(f) + U * math.sin(f) + F * 0.55)
            w.part = "whisker"
            w.rod([hold(h + S_ * m * 60 - U * 40 + F * 190 + d * L, 480, 1130) for L in (56, 92, 128)], 11, 12, 34, BOWL, normal=F)
    tube(w, [h + F * 190 - U * 6, h + F * 268 - U * 30, h + F * 276 - U * 110], [(0, 62), (0.6, 48), (1, 14)], [(0, 58), (0.6, 44), (1, 14)], 8, 30, lambda s, f, i, q: ("beak", SOUND), back=U, lo=480, hi=1130, thick=20)
    for m in (-1, 1):
        for j in range(4):
            f = (-0.75, -0.15, 0.45, 2.8)[j]
            root = at(m * 250, -640, 210)
            d = W.unit(Z * math.cos(f) + X * m * math.sin(f) - Y * 0.12)
            w.part = "toe"
            w.rod([hold(root + d * L, 500, 1130) for L in (34, 74, 114, 150)], 42, 34, 36, SOUND, normal=Y, taper=lambda t: 1.1 - 0.4 * t)


def bowl(w):
    """Dug with its own feet, and swept."""
    for row in range(8):
        r = 170 + 104 * row
        y = -905 + 0.00030 * r * r * 1.1
        n = max(8, int(math.tau * r / 104))
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            p = at(r * math.cos(a), y + 7 * math.sin(4 * a + row), r * math.sin(a))
            if not 560 < np.linalg.norm(p) < 1128:
                continue
            if abs(math.atan2(math.cos(a), math.sin(a))) < 0.16 and row > 3:   # one path in
                continue
            nn = W.unit(at(-0.00066 * r * math.cos(a), 1, -0.00066 * r * math.sin(a)))
            w.part = "bank" if row > 5 else "bowl"
            w.plate(p, nn, W.unit(np.cross(nn, at(math.cos(a), 0, math.sin(a)))), (92, 18 if row > 5 else 6, 90), W.BLUE if (i + row) % 7 == 0 else BOWL)


def boom(w):
    """Rings of it, going out from the front and over the top."""
    for k in range(4):
        z = 330 + 135 * k
        r = 560 + 118 * k
        if math.hypot(z, r) > 1120:
            r = math.sqrt(1112 ** 2 - z * z)
        n = 64
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau
            if math.sin(a) < -0.62 or math.sin(a) > 0.60 or i % 8 == 7:
                continue
            p = at(r * math.cos(a), r * math.sin(a), z)
            w.part = "boom"
            t = W.unit(at(-math.sin(a), math.cos(a), 0))
            w.plate(p, W.unit(p), t, (44 - 5 * k, 46, math.tau * r / n * 0.82), W.BLUE if k == 3 else SOUND)


def build(w):
    bird(w)
    bowl(w)
    boom(w)
    B.first(w, "eye", "beak", "whisker", "head", "ruff", "toe", "boom", "wing", "feather", "bank", "bowl")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(340, 620, 980).tolist(), "target": at(0, 560, 0).tolist(), "fov": 102},
    "sound": {"pos": at(-980, 60, 560).tolist(), "target": at(0, 0, 300).tolist(), "fov": 112},
    "bowl": {"pos": at(420, -420, 1010).tolist(), "target": at(0, -600, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Moth", "Time"), ("Beetle", "Mass"), ("VelvetWorm", "Charge"))]
HIVES = []
