"""A wandering albatross going round the core on wings so long that they nearly meet on the other side.

Underneath, on a nest like a bucket, somebody is waiting for its tea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "albatross"
SEED = 1120
NAME = "It Has Not Been Down Since Tuesday"
DESCRIPTION = "It does not flap. It leans on the wind until it is low, turns, and leans on it the other way until it is high, and that is five hundred miles. It has been right round the bottom of the world and it is only bringing home a squid. The core is what is under its wings. Fly along the feathers from the shoulder to the tip, jump the gap, and say hello to the chick, which has not moved since March."
PARTS = {"nucleus": "Shipinabottle", "membrane": "Doorstomanual", "cytoplasm": ("Quayside", "streams"), "sky": "Justacheckup"}
ORIGIN = {
    "maker": "a living albatross a long way out over a cold sea",
    "today": "a creature that flies has to beat its wings to stay up",
    "needs": "a creature that takes its height from the wind and pays for nothing, and goes round a whole cell on one breath",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, WING, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


C = at(0, 0, 70)


def ray(a, r, z=0.0):
    """Round the core from the top, a = 0, down either side to a = +-pi."""
    return C + X * math.sin(a) * r + Y * math.cos(a) * r + Z * z


def wings(w):
    for m in (-1, 1):
        def line(t):
            a = m * (0.16 + 2.42 * t)
            bump = 1 + 0.10 * math.exp(-((t - 0.24) / 0.10) ** 2)          # the wrist
            return ray(a, (905 - 20 * t) * bump, 60 - 110 * t), a
        R = W.resample(np.array([line(t)[0] for t in np.linspace(0, 0.985, 160)]), 44)
        w.part = "arm"
        w.rod(R, 64, 34, 42, lambda i, *_: W.BLUE if i % 7 == 6 else BIRD, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
        n = 62
        for i in range(n):
            t = (i + 0.5) / n
            p, a = line(t)
            inn = -W.unit(X * math.sin(a) + Y * math.cos(a))
            go = m * (X * math.cos(a) - Y * math.sin(a))
            tip = max(0.0, (t - 0.62) / 0.38)
            d = W.unit(inn * (1 - 0.72 * tip) + go * 1.05 * tip)
            L = (270 - 60 * t) * (0.75 + 0.25 * min(1, t * 8))
            s = np.cross(d, Z)
            for j in range(4):
                u = (j + 0.5) / 4
                w.part = "feather"
                w.plate(hold(p + d * (44 + L * u) + Z * (-16 - 18 * u + 7 * (i % 2)), 478, 1134), W.unit(Z + s * 0.12), d, (30 if j < 3 else 24, 24, L / 4 * 0.9), W.BLUE if j == 0 and i % 2 else WING)
        for i in range(34):                                                # the short ones over the top of them
            t = (i + 0.5) / 34 * 0.9
            p, a = line(t)
            inn = -W.unit(X * math.sin(a) + Y * math.cos(a))
            w.part = "covert"
            w.plate(hold(p + inn * 62 + Z * 26, 478, 1134), W.unit(Z + inn * 0.2), inn, (52, 16, 66), BIRD if i % 4 else W.BLUE)


def bird(w):
    b = B.Body(B.path([hold(p, 520, 1120) for p in (ray(0, 540, 60), ray(0, 640, 110), ray(0, 780, 130), ray(0.02, 900, 110), ray(0.05, 985, 100))]), [(0, 60), (0.25, 125), (0.6, 150), (0.85, 100), (1, 74)], [(0, 50), (0.3, 105), (0.65, 120), (1, 70)], back=Z)
    skin(w, b, 13, 44, 20, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else BIRD))
    for k in range(9):
        f = (k - 4) / 4
        d = W.unit(-Y + X * f * 0.75)
        for j in range(3):
            w.part = "tail"
            w.plate(hold(ray(0, 590, 40) + d * (30 + 56 * j) + Z * 10 * (k % 2), 478, 1130), Z, d, (40, 14, 52), W.BLUE if j == 2 else WING)
    h = ray(0.10, 1020, 170)
    F = W.unit(X * 0.90 + Z * 0.30 - Y * 0.32)                             # looking where it is going
    V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (84, 86, 104), 84, (34, 22, 34), lambda q, d: W.BLUE if d[2] < -0.7 else BIRD)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(h + S_ * m * 86 + V * 18 + F * 34, 480, 1138), S_ * m, F, (34, 24, 44), HORN)
    for row, dn in ((0, 20), (1, -20)):
        P = [h + F * 92 + V * dn, h + F * 215 + V * dn * 0.9, h + F * 330 + V * dn * 0.9, h + F * (378 - 50 * row) - V * (54 + 10 * row)]
        w.part = "bill"
        w.rod(W.resample(np.array([hold(p, 480, 1136) for p in B.bezier(P, 40)]), 34), 44, 34 - 6 * row, 33, HORN, normal=V, taper=lambda t: 1.1 - 0.4 * t)
    q0 = h + F * 250 - V * 60                                              # tea
    w.part = "squid"
    for j in range(4):
        w.plate(hold(q0 - Y * (10 + 38 * j) + X * 8 * j, 480, 1134), Z, -Y, (30 + 16 * (j == 1), 26, 34), WING)
    for j in range(6):
        w.part = "squid"
        w.rod([hold(q0 + X * (j - 2.5) * 20 + Y * 6 - Y * (150 + 34 * s) + X * (j - 2.5) * 12 * s, 480, 1134) for s in range(4)], 11, 11, 30, WING, normal=Z)


def nest(w):
    c = ray(math.pi, 1010, 60)
    for i in range(6):
        r = 178 - 9 * i + 14 * (i == 5)
        n = int(math.tau * r / 46)
        for q in range(n):
            a = (q + 0.5 * (i % 2)) / n * math.tau
            o = X * math.cos(a) + Z * math.sin(a)
            w.part = "nest"
            w.plate(hold(c + Y * (-40 + 42 * i) + o * r, 480, 1138), o, Y, (42, 46, 38), W.BLUE if (q + 2 * i) % 8 == 0 else HORN)
    k = c + Y * 258
    w.part = "chick"
    ball(w, k, (X, Y, Z), (112, 104, 112), 120, (38, 24, 38), lambda q, d: W.BLUE if q % 9 == 0 else BIRD)
    e = k + Y * 122 + Z * 60
    w.part = "chick head"
    ball(w, e, (X, Y, Z), (64, 60, 64), 46, (30, 20, 30), BIRD)
    for m in (-1, 1):
        w.part = "chick eye"
        w.plate(hold(e + X * m * 32 + Y * 14 + Z * 62, 480, 1138), Z, Y, (20, 18, 24), WING)
    w.part = "chick bill"
    w.rod([e + Z * (66 + 30 * s) - Y * (8 + 8 * s * s) for s in range(3)], 32, 24, 28, HORN, normal=Y, taper=lambda t: 1.1 - 0.5 * t)


def sea(w):
    for k in range(9):
        z = -620 + 118 * k
        for i in range(40):
            f = (i + 0.5) / 40 * 2 - 1
            x = f * 800
            y = -930 + 42 * math.sin(x * 0.011 + k * 1.9) + 60 * f * f
            if abs(x) < 240 and abs(z - 130) < 260 or x * x + y * y + z * z > 1115 ** 2:
                continue
            w.part = "sea"
            sl = 42 * 0.011 * math.cos(x * 0.011 + k * 1.9)
            w.plate(at(x, y, z), W.unit(Y - X * sl), W.unit(X + Y * sl), (30, 14, 36), WING if math.sin(x * 0.011 + k * 1.9) > 0.55 else W.BLUE)


def build(w):
    bird(w)
    wings(w)
    nest(w)
    sea(w)
    B.first(w, "chick eye", "chick bill", "chick head", "eye", "bill", "head", "squid", "chick", "body", "tail", "arm", "covert", "feather", "nest", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(520, 960, 980).tolist(), "target": at(140, 900, 130).tolist(), "fov": 98},
    "chick": {"pos": at(-260, -560, 1040).tolist(), "target": at(0, -740, 60).tolist(), "fov": 98},
    "along": {"pos": at(1000, 300, -660).tolist(), "target": at(300, 200, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 1.0},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Albatross", "Mass"), ("Squid", "Charge"), ("Flyingfish", "Time"), ("Krill", "Space"))]
HIVES = []
