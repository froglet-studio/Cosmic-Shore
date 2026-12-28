"""A peregrine coming straight down on the core with its wings shut, and the air getting out of the way.

This is the fastest anybody has ever gone without paying for it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "peregrine"
SEED = 1231
NAME = "Do Not Look Up"
DESCRIPTION = "It goes up until it is a dot, and picks one, and turns over, and shuts its wings, and falls. It does not flap. It makes itself into the shape of a drop and goes on getting faster until it is doing two hundred miles an hour, with a small bone in each nostril to stop the wind blowing it up like a paper bag. The pigeon will hear about it afterwards. Come up from under the core and meet it, round one shoulder, up its back between the wings, off the end of its tail, and turn over, and come down the way it did."
PARTS = {"nucleus": "Dirigible", "membrane": "Airport", "cytoplasm": ("Raceday", "streams"), "sky": "Hewasageneral"}
ORIGIN = {
    "maker": "a living peregrine over a cliff",
    "today": "a creature flies by pushing",
    "needs": "a creature whose way of flying is to fall better than anything else",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WIND, BREAST, SLATE = W.TEAMS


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


F = W.unit(at(0.86, -0.49, 0.10)); S = W.unit(at(0, 0, 1) - F * (at(0, 0, 1) @ F)); V = np.cross(S, F); V = V if V @ Y > 0 else -V
O = at(170, 610, 300); K = 1.15


def on(s, v, f):
    """A place on the bird, by its own side, back and forward."""
    return O + (S * s + V * v + F * f) * K


def bird(w):
    front = -V
    P = curve([on(0, 0, -330), on(0, 0, -170), on(0, 0, 0), on(0, 0, 150), on(0, 0, 250)], 470, 1100, 32)
    r = [(0, 62), (0.3, 150), (0.62, 200), (0.85, 168), (1, 130)]
    skin(w, B.Body(B.path(P), r, r, back=front), len(P), 38, 20, lambda s, f, i, q: ("chest", (W.BLUE if i % 4 == 1 else BREAST) if abs(f) < 1.6 else SLATE))
    c = on(0, 0, 330); w.part = "head"
    ball(w, c, (S, front, F), (134, 132, 140), 150, (34, 22, 34), lambda q, d: BREAST if d[2] < 0.1 and abs(d[0]) < 0.55 and d[1] > 0.2 else SLATE, keep=lambda d: 470 < np.linalg.norm(c + S * d[0] * 134 + front * d[1] * 132 + F * d[2] * 140))
    for m in (-1, 1):
        n_ = W.unit(S * m * 0.95 + V * 0.22 + F * 0.12); u = W.unit(np.cross(n_, F)); v = np.cross(n_, u); e = c + n_ * 152
        w.part = "eye"
        w.plate(hold(e, 470, 1130), n_, u, (60, 30, 60), W.BLUE)
        for q in range(11):
            a = q / 11 * math.tau; g = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e - n_ * 6 + g * 58, 470, 1130), n_, g, (32, 34, 30), WIND)
        for j in range(4):                                                 # the black moustache
            w.part = "moustache"
            w.plate(hold(c + W.unit(S * m * 0.90 + front * (0.25 + 0.24 * j) + F * (0.32 - 0.06 * j)) * 154, 470, 1130), S * m, front, (62 - 9 * j, 28, 36), W.BLUE)
        # a shut wing: long, bent at the wrist, and held against its side
        Q = curve([on(m * 120, 40, 190), on(m * 196, 10, 90), on(m * 206, 20, -60), on(m * 176, 60, -240), on(m * 140, 90, -430), on(m * 110, 120, -620)], 484, 1112, 32); n = len(Q)
        for j, (a, b) in enumerate(zip(Q, Q[1:])):
            t = j / n; g = W.unit(b - a); wd = 250 * math.sin(math.pi * (0.22 + 0.765 * t)) ** 1.0; nn = W.unit(S * m - g * (S * m @ g)); i_ = np.cross(nn, g)
            for k in range(5):
                p = (a + b) / 2 + i_ * wd * ((k + 0.5) / 5 - 0.5) + nn * 14
                if 480 < np.linalg.norm(p) < 1124:
                    w.part = "wing"
                    w.plate(p, nn, g, (wd / 5 * 0.86, 24, 30), W.BLUE if k == 4 or j % 5 == 4 else SLATE)
    for j in range(5):                                                     # the bill, shut and hooked
        w.part = "bill"
        w.plate(hold(c + F * (150 + 27 * j - 3 * j * j) + front * (10 + 5 * j + 5 * j * j), 470, 1130), front, F, (96 - 17 * j, 74 - 11 * j, 28), W.BLUE if j == 4 else WIND)
    for q in range(5):
        for j in range(5):
            w.part = "tail"
            w.plate(hold(on((q - 2) * (20 + 5 * j), 0, -350 - 36 * j), 480, 1126), front, F, (19 + 4 * j, 24, 33), W.BLUE if j % 2 else SLATE)
        if q in (1, 3):
            w.part = "foot"
            w.rod([on((q - 2) * 40, 0, -120 - 30 * j) + front * (150 - 16 * j) for j in range(4)], 34, 30, 28, WIND)


def wind(w):
    """The air, all of it going the other way, and parting round the bird and round the core."""
    for k in range(64):
        a = k * W.GOLDEN; r = 250 + 800 * math.sqrt((k * 0.7549) % 1); o = (S * math.cos(a) + V * math.sin(a)) * r
        pts = []
        for x in np.linspace(-1080, 1080, 60):
            p = F * x + o; d = np.linalg.norm(p); p = p * (1 + 0.45 * (560 / max(d, 300)) ** 3)
            q = p - O; ax = q @ F; off = q - F * ax; h = np.linalg.norm(off) + 1e-6
            if -700 < ax < 520:
                p = p + off / h * 210 * (240 / max(240, h)) ** 2
            pts.append(p)
        for j, (p, q) in enumerate(zip(pts, pts[1:])):
            u = W.unit(q - p)
            if (j + 5 * k) % 13 > 4 or not 540 < np.linalg.norm(p) < 1116 or (p @ Z > 480 and abs(p @ X) < 620):
                continue
            w.part = "wind"
            w.plate((p + q) / 2, W.unit(W.unit(p) - u * (W.unit(p) @ u)), u, (22, 30, 37), W.BLUE if (j + 5 * k) % 13 == 0 else WIND)


def cliff(w):
    for q, d in enumerate(W.fibonacci(2600)):
        a = math.atan2(d @ X, d @ Z)
        if d @ Y > -0.62 + 0.10 * math.sin(3 * a) + 0.05 * math.sin(7 * a) or (d @ Z > 0.5 and d @ Y > -0.80):
            continue
        k = int((d @ Y + 1) * 13); w.part = "cliff"
        w.plate(d * (1112 - 20 * (k % 3)), -d, W.unit(np.cross(d, X)), (60, 13, 60), W.BLUE if q % 7 == 0 else BREAST)


def build(w):
    bird(w)
    wind(w)
    cliff(w)
    B.first(w, "eye", "moustache", "bill", "head", "foot", "chest", "wing", "tail", "wind", "cliff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 330, 960).tolist(), "target": at(420, 440, 320).tolist(), "fov": 88},
    "below": {"pos": at(160, -820, 700).tolist(), "target": at(0, 240, 60).tolist(), "fov": 112},
    "behind": {"pos": at(-560, 640, -780).tolist(), "target": at(20, 560, 60).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Saxifrage", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hobby", "Mass"), ("Starling", "Charge"), ("Swift", "Time"), ("Tern", "Space"))]
HIVES = []
