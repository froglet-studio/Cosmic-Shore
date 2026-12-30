"""An elephant shrew on its own road, with its nose over the core.

It is not an elephant, and it turns out that it is not a shrew.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantshrew"
SEED = 1150
NAME = "It Likes to Keep the Road Clear"
DESCRIPTION = "It is very small and it runs very fast, and it can only run that fast if there is nothing on the road. So it made a road. It goes round every morning and moves the leaves, one at a time, with its hands and its nose. This morning there was the core. It has stopped. It is feeling all over it with its nose, to see which end to push. Come down the road as it would, flat out, under its chin, and go round the core on the clean side."
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Circusparade", "cytoplasm": ("Tracks", "layers"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living elephant shrew in dry woodland",
    "today": "a creature goes where there is a way, and does not make one",
    "needs": "a creature with roads of its own, that goes round them every morning to see that they are clear",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAVES, LEG, COAT = W.TEAMS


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


def ground(x, z):
    return -700 - 0.00018 * (x * x + z * z)


def road_z(x):
    """Where the road is. It bends round under the core."""
    return 330 * math.cos(x * 0.0021)


def floor(w):
    for i in range(-15, 16):
        for e in range(-2, 3):                                             # the road: bare, and very clean
            x = i * 70
            z = road_z(x) + e * 66
            g = W.unit(at(70, 0, road_z(x + 70) - road_z(x)))
            p = at(x, ground(x, z), z)
            if np.linalg.norm(p) < 1115:
                w.part = "road"
                w.plate(p, Y, g, (60, 16, 64), W.BLUE)
    n = 330
    for i in range(n):                                                     # and everything that was on it
        a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / n)
        x, z = r * math.cos(a), r * math.sin(a)
        off = abs(z - road_z(x))
        if off < 215:
            z = road_z(x) + math.copysign(225 + 40 * ((i * 0.7549) % 1), z - road_z(x))
            off = 240
        bank = 95 * math.exp(-((off - 250) / 90) ** 2)
        y = ground(x, z) + bank * (0.4 + 0.9 * ((i * 0.618) % 1))
        c = at(x, y, z)
        if not 640 < np.linalg.norm(c) < 1100:
            continue
        g = W.unit(at(math.cos(i * 2.4), 0.3 * math.sin(i * 1.3), math.sin(i * 2.4)))
        n_ = W.unit(Y + 0.6 * at(math.sin(i * 3.1), 0, math.cos(i * 4.7))); n_ = W.unit(n_ - g * (n_ @ g)); sd = np.cross(n_, g)
        for j, wd in enumerate((44, 78, 60, 26)):
            for m in (-1, 1):
                w.part = "leaf"
                w.plate(hold(c + g * (j - 1.5) * 40 + sd * m * wd / 4, 480, 1134), W.unit(n_ + sd * m * 0.35), g, (wd / 2, 14, 36), W.BLUE if i % 9 == 0 else LEAVES)


def shrew(w):
    P = curve([at(-890, -150, 40), at(-800, 60, 30), at(-640, 180, 60), at(-520, 330, 120)], 560, 1000)
    b = B.Body(B.path(P), [(0, 130), (0.3, 250), (0.65, 215), (1, 130)], [(0, 130), (0.3, 250), (0.65, 215), (1, 125)], back=W.unit(at(-0.5, 0.86, 0)))
    skin(w, b, len(P), 50, 20, lambda s, f, i, q: ("body", LEG if (s < 0.30 and abs(f) < 1.5) else W.BLUE if abs(f) > 2.3 or (i * 3 + q * 2) % 13 == 0 else COAT))
    h = at(-450, 500, 190)
    F = W.unit(at(0.80, 0.16, 0.42)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (205, 200, 215), 230, (48, 24, 48), lambda q, d: W.BLUE if q % 9 == 0 else COAT)
    N = curve([h + F * 170, at(-130, 690, 270), at(160, 650, 300), at(420, 450, 310), at(560, 180, 330), at(500, -60, 390)], 540, 1050, 36)
    t_ = B.Body(B.path(N), [(0, 130), (0.25, 78), (0.8, 46), (1, 56)], [(0, 100), (0.25, 62), (0.8, 40), (1, 48)], back=Y)
    skin(w, t_, len(N), 38, 18, lambda s, f, i, q: ("nose", LEG if s > 0.94 else W.BLUE if i % 6 == 5 else COAT))
    for k in range(12):                                                    # whiskers
        a = k / 12 * math.tau; s = 0.16 + 0.05 * (k % 3)
        o = t_.out(s, a); r = t_.at(s, a, 10)
        w.part = "whisker"
        w.rod([hold(r + o * (20 + 40 * j) + F * 12 * j - Y * 3 * j * j, 480, 1134) for j in range(3)], 14, 14, 39, W.BLUE, normal=F)
    for m in (-1, 1):
        o = W.unit(S_ * m * 0.86 + V * 0.30 + F * 0.42)
        c = h + S_ * m * 176 + V * 54 + F * 100
        w.part = "eye"
        w.plate(hold(c + o * 16, 480, 1138), o, V, (150, 26, 150), W.BLUE)  # a white ring round it
        w.plate(hold(c + o * 40, 480, 1138), o, V, (100, 28, 100), LEG)
        w.plate(hold(c + o * 62 + V * 18, 480, 1138), o, V, (32, 18, 32), W.BLUE)
        r = h + S_ * m * 130 + V * 150 - F * 80; d = W.unit(V * 0.9 + S_ * m * 0.6 - F * 0.3); u = W.unit(F + S_ * m * 0.4 - d * ((F + S_ * m * 0.4) @ d)); e_ = np.cross(d, u)
        for j in range(5):                                                 # ears like two petals
            wd = (120, 190, 204, 160, 84)[j]
            for v in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(r + d * (20 + 44 * j) + e_ * v * wd / 3 + u * abs(v) * 14, 480, 1138), W.unit(u - e_ * v * 0.35), d, (wd / 3 * 0.92, 24, 40), W.BLUE if v == 0 else LEG)
    for pts, r, hind in (([at(-880, -190, 170), at(-740, -390, 250), at(-900, -560, 230), at(-840, -690, 260)], 74, 1), ([at(-900, -190, -90), at(-770, -400, -150), at(-900, -560, -140), at(-820, -690, -130)], 74, 1), ([at(-590, 60, 210), at(-570, -200, 280), at(-600, -430, 290), at(-560, -680, 330)], 46, 0), ([at(-580, 60, -60), at(-560, -200, -110), at(-600, -430, -120), at(-560, -670, -110)], 46, 0)):
        R = curve(pts, 520, 1060)
        w.part = "leg"
        w.rod(R, r, r * 0.9, 38, lambda i, *_: W.BLUE if i % 5 == 4 else LEG, normal=Z, taper=lambda t: 1.35 - 0.7 * t)
        L = 5 if hind else 3
        for k in range(3):                                                 # long feet, for running
            w.part = "foot"
            w.rod([hold(R[-1] + at(20 + 34 * j, 4, (k - 1) * (22 + 6 * j)), 480, 1130) for j in range(L)], 24, 24, 33, lambda j, *_: W.BLUE if j == L - 2 else LEG, normal=Y)
    T = curve([at(-930, -160, 10), at(-1040, -260, -160), at(-960, -420, -380), at(-740, -520, -600), at(-460, -500, -800)], 600, 1100)
    w.part = "tail"
    w.rod(T, 46, 40, 38, lambda i, *_: W.BLUE if i % 4 == 3 else LEG, normal=Y, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    shrew(w)
    floor(w)
    B.first(w, "eye", "whisker", "ear", "nose", "head", "foot", "leg", "tail", "body", "road", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(-60, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 560, 1000).tolist(), "target": at(-400, 480, 220).tolist(), "fov": 88},
    "road": {"pos": at(1000, -420, 120).tolist(), "target": at(-200, -160, 220).tolist(), "fov": 104},
    "nose": {"pos": at(560, 760, -520).tolist(), "target": at(-60, 320, 180).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Ant", "Charge"), ("Beetle", "Time"), ("Grasshopper", "Space"))]
HIVES = []
