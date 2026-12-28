"""A flounder lying on the bottom under the core, being the bottom.

It was born with an eye on each side like anybody else. One of them moved.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flounder"
SEED = 1062
NAME = "Both Eyes on You"
DESCRIPTION = "There is nothing here but sand and pebbles. The pebbles are breathing. A flounder is lying flat under the core with every spot on its back turned to match the floor, and the only things that give it away are two eyes, both on the same side, and both of them looking up. Fly low over it from nose to tail and watch the edge ripple."
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Bigtank", "cytoplasm": ("Seabed", "layers"), "sky": "Veil"}
ORIGIN = {
    "maker": "a living flounder and the sand that it has taken the pattern from",
    "today": "a creature stands out from where it is",
    "needs": "a creature that takes its colours from the ground: it lies down, the pattern comes up through it, and a pilot finds it only when it moves",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, SKIN, FIN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


UP = W.unit(Y * 0.60 + Z * 0.80)
SIDE = np.cross(X, UP)


def on(x, v, lift=0.0):
    """A place on the floor under the core, which is a shallow bowl."""
    p = -UP * 640 + X * x + SIDE * v + UP * 0.00040 * (x * x + v * v)
    n = W.unit(UP - X * 0.0008 * x - SIDE * 0.0008 * v)
    return p + n * lift, n


def half(x):
    """How far out the body goes on either side."""
    t = (x + 860) / 1840
    return 0.0 if not 0 < t < 1 else 600 * (math.sin(math.pi * t ** 0.86) ** 0.72) + 26


BLOTS = [(-540, 80, 120), (-300, -300, 140), (-250, 300, 135), (160, -420, 120), (120, 400, 125), (420, -300, 120), (420, 330, 120), (-560, -210, 95), (0, 0, 150), (640, 380, 80)]


def fish(w):
    n = 42
    for i in range(n):
        x = -850 + 1820 * (i + 0.5) / n
        h = half(x)
        k = max(1, int(2 * h / 46))
        for q in range(k):
            v = -h + 2 * h * (q + 0.5) / k
            rise = 30 + 74 * math.sqrt(max(0.0, 1 - (v / (h + 1)) ** 2)) * min(1, h / 300)
            p, nn = on(x, v, rise)
            d = min((math.hypot(x - a, v - b) / r for a, b, r in BLOTS))
            ring = 0.72 < d < 1.05
            w.part = "ring" if ring else "blot" if d <= 0.72 else "skin"
            w.plate(p, W.unit(nn + SIDE * 0.35 * v / (h + 1)), X, (2 * h / k * 0.88, 16, 1820 / n * 0.88), SPOT if ring else W.BLUE if d <= 0.72 and (i + q) % 3 == 0 else FIN if d <= 0.3 else W.BLUE if (i * 5 + q * 3) % 13 == 0 else SKIN)
    # the fringe: one long fin down each side, going like a wave
    for m in (-1, 1):
        for i in range(64):
            x = -790 + 1540 * i / 63
            h = half(x)
            wave = 34 * math.sin(i * 0.62)
            for r in range(3):
                p, nn = on(x - 16 * r, m * (h + 34 + 50 * r), 34 + wave * (r + 1) / 3)
                if np.linalg.norm(p) > 1125:
                    continue
                g = W.unit(SIDE * m - X * 0.3 + nn * 0.10 * math.cos(i * 0.62))
                w.part = "fringe"
                w.plate(p, nn, g, (17, 16, 46), W.BLUE if r == 2 and i % 2 else FIN)
    for i in range(11):                                                    # tail
        a = -0.62 + 0.124 * i
        for r in range(5):
            L = 40 + 52 * r
            p, nn = on(-850 - L * math.cos(a), L * 1.05 * math.sin(a), 40 + 10 * math.sin(r + 0.4 * i))
            if np.linalg.norm(p) < 1128:
                w.part = "tail"
                w.plate(p, nn, W.unit(-X * math.cos(a) + SIDE * math.sin(a)), (13 + 5.2 * r, 16, 47), W.BLUE if r == 4 else FIN if i % 2 else SPOT)
    # both eyes, on two small towers
    for v, x, h_ in ((-215, 600, 2.1), (190, 650, 1.9)):
        p, nn = on(x, v, 130)
        g = W.unit(nn + X * 0.25 + Z * 0.35)
        w.part = "turret"
        for r in range(3):
            w.ring(p + g * 40 * r, g, (80 - 7 * r) * h_, 64, 28, 40, FIN if r != 1 else W.BLUE, face="out")
        w.part = "eye"
        e = p + g * 130
        s1 = W.unit(X - g * (X @ g))
        ball(w, e, (s1, np.cross(g, s1), g), (60 * h_, 60 * h_, 90), 80, (44, 18, 44), lambda q, d: SPOT if d[2] < 0.72 else W.BLUE, keep=lambda d: d[2] > -0.3)
    for i in range(9):                                                     # a mouth that went with the rest of it
        t = i / 8
        p, nn = on(890 + 60 * math.sin(math.pi * t), -190 + 350 * t, 92 - 20 * t)
        w.part = "lip"
        w.plate(p, W.unit(nn + X * 0.7), W.unit(SIDE + X * math.cos(math.pi * t)), (34, 30, 37), SPOT)


def sand(w):
    """The floor, with the same spots on it."""
    pts = W.fibonacci(1500)
    for q, d in enumerate(pts):
        c = d @ -UP
        if c < 0.50:
            continue
        x, v = (d @ X) * 1010 / max(c, 0.5) * 0.80, (d @ SIDE) * 1010 / max(c, 0.5) * 0.80
        if math.hypot(x, v) > 1000 or abs(v) < half(x) + 190 and x < 960:
            continue
        p, nn = on(x, v, -30)
        if not 500 < np.linalg.norm(p) < 1120:
            continue
        w.part = "sand"
        w.plate(p, nn, W.unit(np.cross(nn, X * math.cos(q) + SIDE * math.sin(q))), (54, 22, 54), SPOT if q % 7 == 0 else FIN if q % 11 == 0 else W.BLUE if q % 2 else SKIN)


def build(w):
    fish(w)
    sand(w)
    B.first(w, "eye", "lip", "turret", "ring", "blot", "skin", "tail", "fringe", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, -60, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(760, 40, 780).tolist(), "target": at(560, -280, -100).tolist(), "fov": 104},
    "above": {"pos": at(-240, 880, 720).tolist(), "target": at(0, -420, -200).tolist(), "fov": 108},
    "fringe": {"pos": at(-420, -420, 1000).tolist(), "target": at(40, -560, -100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flounder", "Mass"), ("Minnow", "Time"), ("Brittlestar", "Charge"), ("Seahorse", "Space"))]
HIVES = []
