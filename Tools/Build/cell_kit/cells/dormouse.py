"""A dormouse asleep in its nest with the core in its lap.

It went to bed in October. It was very fat, and it has been getting thinner since.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dormouse"
SEED = 1129
NAME = "Not Before the Bluebells"
DESCRIPTION = "It ate nuts until it was a ball, wove a bigger ball out of honeysuckle bark, got in, pulled its tail up over its nose and turned itself down. It is as cold as the wood is. Its heart goes once every few seconds, and if you put your ear to it you can hear it snore. The core is what is keeping it going. Fly round inside the tail, over the paws, and out past the ears, and do it quietly."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Twentymattresses", "cytoplasm": ("Larder", "clumps"), "sky": "Hehastakenhisshoesoff"}
ORIGIN = {
    "maker": "a living dormouse under the leaves in January",
    "today": "a creature is awake, or it is dead",
    "needs": "a creature that turns itself down to almost nothing for half the year, and up again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BARK, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def mouse(w):
    """A ball with a mouse round the outside of it."""
    w.part = "body"
    ball(w, at(0, -40, -40), (X, Y, Z), (690, 660, 640), 560, (74, 11, 74), lambda q, d: W.BLUE if abs(d[0]) < 0.07 or q % 13 == 0 else FUR, keep=lambda d: d[2] < 0.05)
    for q in range(60):                                                    # the edge of the fur
        a = q / 60 * math.tau
        o = X * math.cos(a) * 1.04 + Y * math.sin(a)
        if math.sin(a) > 0.72:
            continue
        w.part = "ruff"
        w.plate(hold(o * 690 + Z * (30 + 24 * (q % 2)) - Y * 40, 480, 1130), W.unit(o + Z * 0.8), W.unit(Z - o * 0.5), (64, 24, 84), FUR if q % 5 else W.BLUE)
    h = at(0, 640, 210)
    F = W.unit(at(0, -0.42, 0.91)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (300, 232, 236), 330, (50, 14, 50), lambda q, d: W.BLUE if q % 12 == 0 else FUR)
    for m in (-1, 1):
        w.part = "ear"
        ec = h + S_ * m * 236 + V * 196 - F * 20
        for j in range(4):
            n = max(1, 14 - 4 * j)
            for q in range(n):
                a = q / n * math.tau
                r = 104 - 33 * j
                w.plate(hold(ec + S_ * m * r * math.cos(a) + V * r * math.sin(a) + F * 12 * j, 480, 1138), F, S_ * -math.sin(a) * m + V * math.cos(a), (31, 20, 44), W.BLUE if j == 1 else FUR if j == 0 else BARK)
        for q in range(9):                                                 # shut
            f = (q - 4) / 4
            p = h + S_ * m * (136 + 62 * f) + V * (30 - 38 * (1 - f * f)) + F * (204 - 26 * f * m * m)
            w.part = "eye"
            w.plate(hold(p, 480, 1138), F, W.unit(S_ + V * 0.9 * f), (22, 30, 18), BARK)
            if q % 2 == 0:
                w.part = "lash"
                w.rod([hold(p - V * (18 + 22 * s) + F * (8 + 9 * s) + S_ * m * f * 8 * s, 480, 1138) for s in range(3)], 11, 11, 20, BARK, normal=F)
        for q in range(6):
            d = W.unit(S_ * m + V * (0.35 - 0.2 * q) + F * 0.25)
            P = [h + F * 232 - V * 60 + S_ * m * 50 + d * 58 * s - V * 5 * s * s for s in range(7)]
            w.part = "whisker"
            w.rod([hold(p, 480, 1138) for p in P], 14, 13, 55, W.BLUE, normal=F, taper=lambda t: 1.3 - 0.8 * t)
    w.part = "nose"
    ball(w, h + F * 252 - V * 62, (S_, V, F), (52, 40, 40), 28, (26, 20, 26), BARK)
    for m in (-1, 1):
        w.part = "paw"                                                     # held together under its chin
        c = hold(at(m * 250, 330, 440), 540, 900)
        ball(w, c, (X, Y, Z), (78, 66, 66), 46, (34, 22, 34), lambda q, d: W.BLUE if q % 7 == 0 else FUR)
        for j in range(4):
            w.rod([hold(c + at(-m * (60 + 28 * s), (j - 1.5) * 30 - 4 * s, 46 - 6 * s), 480, 1130) for s in range(3)], 24, 22, 26, BARK, normal=Z)
        c = hold(at(m * 330, -500, 330), 560, 1000)
        w.part = "foot"
        ball(w, c, (X, Y, Z), (100, 74, 110), 66, (40, 24, 40), lambda q, d: W.BLUE if q % 7 == 0 else FUR)
        for j in range(5):
            w.rod([hold(c + at((j - 2) * 38, 30 + 22 * s, 100 + 22 * s), 480, 1130) for s in range(3)], 28, 24, 28, BARK, normal=Z)


def brush(w):
    P = [at(-160, -760, 60), at(-560, -620, 300), at(-800, -180, 380), at(-790, 330, 400), at(-600, 700, 420), at(-280, 960, 330)]
    b = B.Body(B.path([hold(p, 520, 1040) for p in B.bezier(P, 60)]), [(0, 60), (0.3, 112), (0.7, 122), (0.93, 90), (1, 40)], [(0, 60), (0.3, 104), (0.7, 112), (1, 36)], back=Z)
    skin(w, b, 36, 44, 13, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 3 else FUR))
    for i in range(64):
        s = (i + 0.5) / 64
        f = i * W.GOLDEN
        o = b.out(s, f)
        g = W.unit(b.at(min(1, s + 0.01), f) - b.at(max(0, s - 0.01), f))
        w.part = "tuft"
        w.plate(hold(b.at(s, f, 32), 480, 1138), W.unit(np.cross(o, g)), W.unit(o + g * 1.2), (24, 16, 56), FUR)


def nest(w):
    """Honeysuckle bark, in strips, round and round."""
    for k in range(17):
        t = k / 16
        ax = W.unit(at(0.5 * math.sin(k * 2.1), 1, 0.45 * math.cos(k * 1.7)))
        e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1)
        y = -980 + 760 * t
        r = math.sqrt(max(0.0, (925 + 34 * (k % 3)) ** 2 - y * y))
        for run in range(1):
            pts = []
            for a in np.linspace(0, math.tau, 80):
                p = ax * y + e1 * math.cos(a) * r + e2 * math.sin(a) * r
                p = W.unit(p) * (950 + 60 * math.sin(3 * a + k))
                front = p @ Z > 250 and p @ Y > -520
                if front:
                    if len(pts) > 4:
                        w.part = "strip"
                        w.rod(W.resample(np.array(pts), 58), 50, 22, 56, lambda i, *_: W.BLUE if i % 9 == 8 else BARK, taper=lambda t: 1.0)
                    pts = []
                    continue
                pts.append(hold(p, 800, 1090))
            if len(pts) > 4:
                w.part = "strip"
                w.rod(W.resample(np.array(pts), 58), 50, 22, 56, lambda i, *_: W.BLUE if i % 9 == 8 else BARK, taper=lambda t: 1.0)


def larder(w):
    """Leaves for a lid, and the last three nuts."""
    for k in range(20):
        a = math.radians(-168 + 156 * k / 19)
        c = X * math.cos(a) * 1010 + Y * math.sin(a) * 1010 + Z * (330 + 60 * math.sin(k * 2.3))
        c = hold(c, 960, 1080)
        o = W.unit(c)
        d = W.unit(Y * (0.8 + 0.3 * math.sin(k)) + X * math.cos(a) * 0.5 + Z * 0.4 * math.sin(k * 1.7)); d = W.unit(d - o * (d @ o)); s = np.cross(d, o)
        for j in range(5):
            u = (j + 0.5) / 5
            half = 74 * math.sin(math.pi * (0.10 + 0.86 * u) ** 0.8)
            for v in (-0.5, 0.5):
                w.part = "leaf"
                w.plate(hold(c + d * (210 * u - 60) + s * v * half, 480, 1138), W.unit(o + s * v * 0.5), d, (half * 0.44, 48, 38), W.BLUE if j == 2 else LEAF)
    for x, y, z in ((90, -870, 500), (-190, -880, 440), (330, -820, 470)):
        w.part = "nut"
        ball(w, hold(at(x, y, z), 900, 1030), (X, Y, Z), (100, 108, 100), 70, (40, 46, 40), lambda q, d: W.BLUE if d[1] > 0.72 else LEAF)


def build(w):
    mouse(w)
    brush(w)
    nest(w)
    larder(w)
    B.first(w, "eye", "lash", "nose", "paw", "foot", "ear", "whisker", "head", "nut", "tail", "tuft", "ruff", "body", "leaf", "strip")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 520, 1080).tolist(), "target": at(30, 600, 200).tolist(), "fov": 98},
    "tail": {"pos": at(-1000, 200, 640).tolist(), "target": at(-200, 60, 0).tolist(), "fov": 112},
    "behind": {"pos": at(520, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CorkscrewHazel", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Owl", "Charge"), ("Moth", "Time"), ("Ladybird", "Space"))]
HIVES = []
