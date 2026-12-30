"""An oarfish going up past the core in a slow screw, nine yards of silver ribbon with a red mane.

Sailors saw one of these once and went home and told everybody. Nobody believed them, and they were nearly right.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oarfish"
SEED = 1049
NAME = "That Is Where the Stories Come From"
DESCRIPTION = "There is a fish as long as a bus and as thin as a ribbon, with a red mane down the whole of its back and a crown on its head. It lives where nobody goes, and stands upright in the water with only the mane moving. Follow the mane from the tail, twice round the core, up to the crown, and look it in the eye."
PARTS = {"nucleus": "Maypole", "membrane": "Divingboat", "cytoplasm": ("Eelgrass", "streams"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living oarfish in deep water",
    "today": "everything in a cell swims head first",
    "needs": "a rumour: a creature so rarely seen that only its passing is known, a wave going by along a fin with nothing else to show for it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SILVER, MANE, SPOT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def way(s):
    """Up from below, twice round and a bit, wider at the middle."""
    a = -1.37 + 13.45 * (1 - s)
    y = -930 + 1690 * s
    lim = math.sqrt(max(1.0, 1030.0 ** 2 - y * y))
    r = min(lim, 700 + 60 * math.sin(3.0 * s * math.pi))
    r = max(r, 160)
    return at(r * math.cos(a), y, r * math.sin(a))


def fish(w):
    _p = np.array([way(s) for s in np.linspace(0.0, 0.885, 900)])
    R = W.resample(_p, 47)
    n = len(R)
    for i in range(1, n - 1):
        g = W.unit(R[i + 1] - R[i - 1])
        out = W.unit(R[i] - Y * (R[i] @ Y))
        o = W.unit(Y - g * (Y @ g))                                        # its back, uppermost
        s_ = W.unit(np.cross(o, g))
        t = i / n
        h = 128 * min(1, 0.25 + 2.6 * t) * (1 - 0.12 * max(0, t - 0.9) * 10)
        rows = 5
        for m in (-1, 1):
            for j in range(rows):
                v = (j + 0.5) / rows * 2 - 1
                p = R[i] + o * v * h + s_ * m * 24 * math.sqrt(max(0.05, 1 - v * v))
                if not 480 < np.linalg.norm(p) < 1130:
                    continue
                w.part = "side"
                band = (2 * i + 3 * j) % 7 == 0
                w.plate(p, W.unit(s_ * m + o * v * 0.5), g, (h * 2 / rows * 0.84, 24 if band else 7, 40), SPOT if band else W.BLUE if j == 2 and i % 2 == 0 else SILVER)
        wave = 0.55 * math.sin(i * 0.55)                                   # the mane, with a wave going along it
        d = W.unit(o + s_ * wave - g * 0.25)
        for k_ in range(3):
            p = R[i] + o * (h + 16) + d * (18 + 40 * k_)
            if 480 < np.linalg.norm(p) < 1135:
                w.part = "mane"
                w.plate(p, W.unit(s_ - d * (s_ @ d)), d, (36, 22, 36), W.BLUE if k_ == 2 and i % 2 else MANE)
    return R


def face(w, R):
    g = W.unit(R[-1] - R[-4])
    o = W.unit(Y - g * (Y @ g))
    s_ = W.unit(np.cross(o, g))
    h = R[-1] + g * 50
    w.part = "head"
    ball(w, h, (s_, o, g), (84, 176, 150), 150, (43, 20, 43), lambda q, d: W.BLUE if q % 9 == 0 else SILVER)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 88 + g * 56 + o * 40
        w.ring(e, s_ * m, 64, 34, 44, 12, SPOT, face="axis")
        w.plate(e + s_ * m * 6, s_ * m, g, (54, 36, 54), W.BLUE)
        w.part = "lip"
        w.rod([h + g * (126 + 30 * math.cos(a)) - o * (52 + 34 * math.sin(a)) + s_ * m * 34 for a in np.linspace(-1.5, 1.5, 5)], 26, 40, 27, SPOT, normal=s_)
        F = B.bezier([h - o * 130 - g * 60 + s_ * m * 30, h - o * 330 + s_ * m * 160, h - o * 520 - g * 160 + s_ * m * 210], 24)
        w.part = "oar"                                                     # the two long oars it is called after
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in F]), 40), 20, 28, 35, MANE, normal=s_)
        c = hold(F[-1], 480, 1100)
        for i in range(3):
            w.plate(c - Y * 34 * i, s_, Y, (58 - 12 * abs(i - 1), 30, 31), SPOT)
    for i in range(11):                                                    # a crown of long rays
        d = W.unit(o * math.cos(0.13 * i - 0.25) - g * math.sin(0.13 * i - 0.25) + s_ * 0.22 * math.sin(i * 1.9))
        L = 330 - 13 * i
        w.part = "crown"
        w.rod([hold(h + o * 40 + d * x + g * -0.0006 * x * x, 480, 1135) for x in range(116, L, 40)], 25, 24, 36, MANE, normal=s_, taper=lambda t: 1.1 - 0.5 * t)
        q = h + o * 40 + d * L - g * 0.0006 * L * L
        if np.linalg.norm(q) < 1130:
            w.plate(q, s_, d, (42, 28, 40), SPOT)


def build(w):
    R = fish(w)
    face(w, R)
    B.first(w, "eye", "lip", "head", "crown", "oar", "mane", "side")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1165).tolist(), "target": at(0, 30, 0).tolist(), "fov": 120},
    "face": {"pos": at(740, 640, -560).tolist(), "target": at(660, 540, 60).tolist(), "fov": 96},
    "mane": {"pos": at(-820, 330, 620).tolist(), "target": at(40, -40, 0).tolist(), "fov": 108},
    "under": {"pos": at(220, -940, 520).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Time"), ("Siphon", "Space"), ("Isopod", "Mass"), ("Anglerfish", "Charge"))]
HIVES = []
