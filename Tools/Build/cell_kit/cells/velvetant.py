"""A velvet ant walking over the core, in a fur coat, in the desert, at noon.

It isn't an ant, and you should not stroke it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "velvetant"
SEED = 1251
NAME = "Please Do Not Stroke It"
DESCRIPTION = "It looks like something that has come off a hat. It is really a wasp who has never had any wings, and she has the longest sting for her size of anybody, nearly as long as she is. She squeaks when she is cross. Her coat is too hard to bite and too thick to sting, and people who study insects have bent their pins on it. She is looking for a bee's front door, so that she can leave an egg behind it. Go in under her chin, along between her knees, and out behind, quickly, on the side where the sting isn't."
PARTS = {"nucleus": "DesertRose", "membrane": "Caravan", "cytoplasm": ("Mirage", "even"), "sky": "Dandelions"}
ORIGIN = {
    "maker": "a living velvet ant on hot sand, and the bees that live under it",
    "today": "a soft creature is a harmless one",
    "needs": "a soft creature that it is a mistake to touch",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, LEG, VELVET = W.TEAMS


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


def pile(w, P, wide, tall, back, n_, band):
    """Fur, in ranks, each rank lying over the next one's feet."""
    b = B.Body(B.path(list(P)), wide, tall, back=back); k = len(P); cs = [np.interp(np.linspace(0, 1, k), [a for a, _ in t], [v for _, v in t]) for t in (wide, tall)]
    skin(w, b, k, 40, 14, lambda s, f, i, q: (n_ + " skin", LEG))
    for i in range(1, k - 1):
        g = W.unit(P[i + 1] - P[i - 1]); u = W.unit(back - g * (back @ g)); s = np.cross(u, g); c = max(8, int(math.tau * (cs[0][i] + cs[1][i]) / 2 / 46))
        for q in range(c):
            a = (q + 0.5 * (i % 2)) / c * math.tau; o = s * math.cos(a) * cs[0][i] + u * math.sin(a) * cs[1][i]; e = W.unit(s * math.cos(a) / cs[0][i] + u * math.sin(a) / cs[1][i]); d = W.unit(e * 0.85 - g * 0.75); w.part = n_
            w.rod([hold(P[i] + o + e * 12 + d * (14 + 30 * j), 466, 1130) for j in range(3)], 34, 17, 30, lambda j, *_, i=i: LEG if band(i / k) else W.BLUE if j == 2 and (i + q) % 3 == 0 else VELVET, normal=W.unit(np.cross(d, np.cross(e, d))), taper=lambda t: 1.1 - 0.5 * t)


def wasp(w):
    P = curve([at(-130, 700, 150), at(-360, 690, 110), at(-640, 540, 60), at(-830, 260, 20), at(-880, -20, 0)], 560, 1000, 36)
    pile(w, P, [(0, 56), (0.12, 130), (0.45, 218), (0.8, 160), (1, 46)], [(0, 56), (0.12, 130), (0.45, 206), (0.8, 150), (1, 46)], Y - 0.4 * X, "coat", lambda t: 0.40 < t < 0.55)
    Q = curve([at(-100, 700, 160), at(110, 725, 190), at(330, 660, 240), at(420, 610, 270)], 560, 1000, 34)
    pile(w, Q, [(0, 60), (0.25, 150), (0.7, 158), (1, 80)], [(0, 60), (0.25, 140), (0.7, 146), (1, 78)], Y + 0.4 * X, "collar", lambda t: t < 0.14)
    e = P[-1]; g = W.unit(P[-1] - P[-4]); w.part = "sting"                  # and here it is
    w.rod([hold(e + g * (20 + 30 * j) + X * 3.4 * j * j + Z * 6 * j, 466, 1130) for j in range(14)], 30, 28, 30, lambda j, *_: W.BLUE if j > 9 or j % 3 == 2 else LEG, taper=lambda t: 1.2 - 0.85 * t)
    c = at(560, 560, 360); f = W.unit(at(0.62, -0.42, 0.66)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (142, 132, 112), 170, (36, 24, 36), lambda q, d: VELVET if d[1] > 0.42 else LEG, keep=lambda d: d[2] > -0.75)
    for m in (-1, 1):
        n_ = W.unit(f * 0.58 + s * m * 0.80 + u * 0.10); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); o = c + n_ * 134; w.part = "eye"
        ball(w, hold(o, 474, 1126), (a_, b_, n_), (42, 58, 34), 20, (24, 20, 24), W.BLUE, keep=lambda d: d[2] > 0)
        w.part = "jaw"
        w.rod([hold(c + f * (110 + 24 * j) + s * m * (70 - 1.5 * j * j - 4 * j) - u * (66 + 12 * j), 470, 1130) for j in range(5)], 34, 30, 27, lambda j, *_: W.BLUE if j == 4 else LEG)
        A = curve([c + f * 110 + s * m * 34 + u * 20, c + f * 190 + s * m * 120 + u * 110, c + f * 270 + s * m * 190 + u * 30, c + f * 260 + s * m * 210 - u * 110], 474, 1128, 28); w.part = "feeler"
        w.rod(A, 32, 30, 27, lambda j, *_: W.BLUE if j % 3 == 2 else LEG)
        for x0, x1, x2, y2, z1 in ((300, 700, 840, -330, 330), (150, 380, 400, -520, 520), (0, -460, -640, -430, 450)):   # knees up
            z1 = z1 * m + 120; T = [at(x0, 610, 190 + m * 110), at((x0 + x1) / 2, 640 if m > 0 else 600, 120 + z1 * 0.6), at(x1, 330, z1 * 1.08), at((x1 + x2) / 2, -60, z1 * 1.16), at(x2, y2, z1 * 0.96)]
            L = curve(T, 500, 1085, 32); k = len(L)
            skin(w, B.Body(B.path(L), [(0, 46), (0.3, 54), (0.55, 34), (1, 24)], [(0, 46), (0.3, 54), (0.55, 34), (1, 24)], back=Y), k, 32, 24, lambda s_, f_, i, q: ("leg", W.BLUE if i % 6 == 5 else LEG))
            for j in range(3):
                h = W.unit(L[-1] - L[-3] + 26 * (X * (j - 1) + Z * 0.3 * m)); w.part = "claw"
                w.rod([hold(L[-1] + h * (18 + 24 * i), 470, 1130) for i in range(3)], 24, 22, 24, lambda i, *_: W.BLUE if i == 2 else LEG)


def sand(w):
    doors = [W.unit(at(*v)) for v in ((0.42, -0.80, 0.42), (-0.52, -0.78, 0.35), (0.05, -0.93, -0.35), (0.60, -0.72, -0.30), (-0.62, -0.66, -0.42))]
    for q, d in enumerate(W.fibonacci(3000)):
        if d @ Y > -0.55 + 0.04 * math.sin(5 * math.atan2(d @ X, d @ Z)) or any(np.linalg.norm(d - e) < 0.075 for e in doors):
            continue
        near = min(np.linalg.norm(d - e) for e in doors); w.part = "sand"
        w.plate(d * (1140 - 95 * math.exp(-(near / 0.15) ** 2) - 9 * math.sin(30 * (d @ X) + 5 * (d @ Z))), -d, W.unit(np.cross(d, X)), (54, 30, 54), W.BLUE if q % 9 == 0 else SAND)
    for q, d in enumerate(doors[:4]):                                      # somebody at each front door
        u = -d; a = W.unit(np.cross(u, X)); b = np.cross(u, a); c = d * 985; w.part = "bee"
        ball(w, c, (a, u, b), (46, 50, 46), 34, (26, 20, 26), lambda i, e: LEG if abs(e[1]) < 0.25 else SAND)
        for m in (-1, 1):
            w.part = "bee eye"
            w.plate(c + W.unit(a * m + u * 0.7) * 54, W.unit(a * m + u * 0.7), b, (28, 24, 28), W.BLUE)
            w.part = "bee feeler"
            w.rod([c + u * (56 + 22 * i) + a * m * (20 + 14 * i) for i in range(4)], 17, 17, 22, LEG)


def build(w):
    wasp(w)
    sand(w)
    B.first(w, "eye", "jaw", "feeler", "head", "sting", "claw", "leg", "coat skin", "collar skin", "coat", "collar", "bee eye", "bee", "bee feeler", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 420, 1000).tolist(), "target": at(540, 480, 320).tolist(), "fov": 92},
    "coat": {"pos": at(-700, 820, 760).tolist(), "target": at(-420, 520, 60).tolist(), "fov": 96},
    "under": {"pos": at(260, -760, 820).tolist(), "target": at(0, 120, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Deathstalker", "Charge"), ("Gecko", "Time"), ("Wasp", "Space"))]
HIVES = []
