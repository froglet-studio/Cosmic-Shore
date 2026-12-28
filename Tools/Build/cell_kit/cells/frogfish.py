"""A frogfish sitting on a ledge on its hands, pretending to be a sponge, with its rod out over the core.

The thing on the end of the line is part of its own face.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogfish"
SEED = 1019
NAME = "Pretend to Be a Sponge"
DESCRIPTION = "A frogfish does not swim if it can help it. It walks on fins that are nearly hands, sits down among the sponges until it looks like one, and then goes fishing with a rod that grows out of its forehead. The bait is made of itself too. Fly under the rod past the bait, round the core, and see how near you can get to the mouth."
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Nearlyhadit", "cytoplasm": ("Eelgrass", "clumps"), "sky": "Divers"}
ORIGIN = {
    "maker": "a living frogfish and a shelf of living sponges",
    "today": "what a creature looks like is what it is",
    "needs": "a likeness: a creature that takes on the form of the plant it sits beside, and is passed over by everything until it moves",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPONGE, HIDE, BAIT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



C = at(640, 60, 350)


def lump(d):
    """How far out its skin is, along d: a bag with a face at the front."""
    x, y, z = d @ X, d @ Y, d @ Z
    return 1.0 + 0.05 * math.sin(7 * x + 2) * math.sin(6 * y) + 0.05 * math.sin(9 * z + 4 * y)


def frog(w):
    g = W.unit(at(-0.50, 0.30, 0.62))                                      # it looks up at its own bait
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    n = 640
    for q, d in enumerate(W.fibonacci(n)):
        k = lump(d)
        p = C + s_ * d[0] * 262 * k + o * d[1] * 280 * k + g * d[2] * 280 * k
        dd = W.unit(s_ * d[0] / 232 + o * d[1] / 262 + g * d[2] / 262)
        # the mouth: wide, turned down, right across the front
        u, v = d[0], d[1]
        lip = d[2] > 0.25 and abs(v + 0.02 - 0.55 * (0.36 - u * u)) < 0.085 and abs(u) < 0.80
        if not 520 < np.linalg.norm(p) < 1125 or lip:
            continue
        w.part = "hide"
        w.plate(p, dd, W.unit(o - dd * (o @ dd)), (43, 13, 43), W.BLUE if q % 13 == 0 else HIDE)
        if q % 4 == 0 and d[2] < 0.35:                                                     # warts and tassels
            w.part = "wart"
            w.plate(hold(p + dd * 34, 500, 1135), W.unit(np.cross(dd, X)), dd, (24, 24, 40), BAIT if q % 3 else W.BLUE)
    for i in range(21):                                                    # lips
        u = -0.80 + 1.6 * i / 20
        v = 0.55 * (0.36 - u * u) - 0.02
        for m in (-1, 1):
            vv = v + m * 0.085
            zz = math.sqrt(max(0.02, 1 - u * u - vv * vv))
            p = C + s_ * u * 270 + o * vv * 288 + g * zz * 296
            w.part = "lip"
            w.plate(hold(p, 500, 1125), W.unit(g * zz + s_ * u + o * m * 0.8), s_, (25, 60, 24), BAIT)
    for m in (-1, 1):
        e = C + s_ * m * 142 + o * 212 + g * 176
        ax = W.unit(s_ * m * 0.55 + o * 0.25 + g * 0.8)
        w.part = "eye"
        w.ring(e, ax, 58, 32, 40, 12, BAIT, face="axis")
        w.plate(e + ax * 8, ax, s_, (46, 32, 46), W.BLUE)
        # hands to sit on
        r = C + s_ * m * 190 - o * 130 + g * 70
        f = C + s_ * m * 262 - o * 300 + g * 150
        w.part = "arm"
        w.rod([hold(r + (f - r) * t, 500, 1125) for t in (0.15, 0.45, 0.75, 1.0)], 92, 76, 52, HIDE, normal=g, taper=lambda t: 1.1 - 0.35 * t)
        for i in range(5):
            d = W.unit(s_ * (0.36 * (i - 2) + 0.25 * m) + g * 0.8 - o * 0.42)
            w.part = "hand"
            w.rod([hold(f + d * L, 500, 1125) for L in (34, 68, 102, 130)], 28, 22, 30, HIDE if i % 2 else BAIT, normal=o)
    for i in range(9):                                                     # the tail, and the sail on its back
        d = W.unit(-g + o * (0.18 * (i - 4)) + s_ * -0.25)
        w.part = "tail"
        w.rod([hold(C + d * L, 500, 1130) for L in (276, 318, 360, 400)], 36, 18, 38, HIDE if i % 3 else W.BLUE, normal=s_)
        d = W.unit(o * math.cos(0.17 * i) - g * math.sin(0.17 * i))
        w.rod([hold(C + d * L, 500, 1130) for L in (290, 326, 362)], 30, 18, 33, HIDE if i % 3 else W.BLUE, normal=s_)
    # the rod, right over the core, and what is on the end
    P = B.bezier([C + o * 268 + g * 110, at(430, 860, 440), at(-60, 1000, 420), at(-430, 760, 420)], 60)
    R = W.resample(np.array([hold(p, 520, 1120) for p in P]), 44)
    w.part = "rod"
    w.rod(R, 40, 52, 40, BAIT, normal=Z, taper=lambda t: 1.3 - 0.7 * t)
    L_ = [R[-1] - Y * x + X * 14 * math.sin(x / 40) for x in (10, 50, 90, 130, 170)]
    w.part = "line"
    w.rod(L_, 14, 14, 36, W.BLUE, normal=Z)
    c = L_[-1] - Y * 70                                                    # a very good shrimp
    for i in range(9):
        a = -0.9 + 0.30 * i
        p = c + at(-105 * math.cos(a), 105 * math.sin(a), 0)
        t = at(105 * math.sin(a), 105 * math.cos(a), 0)
        w.part = "shrimp"
        w.plate(p, W.unit(at(-math.cos(a), math.sin(a), 0)), W.unit(t), (70 - 5 * abs(i - 5), 50 - 3 * abs(i - 5), 29), BAIT if i % 3 else W.BLUE)
        if i % 2 == 0:
            for m in (-1, 1):
                w.rod([p + W.unit(at(0.8 * math.cos(a), -0.8 * math.sin(a), 0.55 * m)) * x for x in (40, 72, 100)], 13, 13, 28, SPONGE, normal=Z)
    for m in (-1, 1):
        w.rod([c + at(-40 - x * 0.9, 100 + 0.35 * x, m * 0.4 * x) for x in (20, 60, 100, 140)], 13, 13, 36, SPONGE, normal=Y)


def sponge(w, c, up, h, r, n):
    """A barrel with a hole in the top."""
    up = W.unit(up)
    a, b = W.tangent_pair(up)
    rows = max(3, int(h / 58))
    for j in range(rows):
        t = (j + 0.5) / rows
        rr = r * (0.72 + 0.42 * math.sin(math.pi * (0.15 + 0.62 * t)))
        for q in range(n):
            f = math.tau * (q + 0.5 * (j % 2)) / n
            d = a * math.cos(f) + b * math.sin(f)
            p = c + up * h * t + d * rr * (1 + 0.07 * (-1) ** q)
            if not 500 < np.linalg.norm(p) < 1130:
                continue
            w.part = "sponge"
            w.plate(p, d, up, (math.tau * rr / n * 0.82, 8, h / rows * 0.90), W.BLUE if (q + 2 * j) % 7 == 0 else SPONGE)


def shelf(w):
    for i, (x, y, z, h, r) in enumerate(((760, -500, 420, 190, 100), (430, -560, 470, 180, 110), (-60, -860, 330, 270, 150), (-500, -740, 260, 380, 150), (-800, -520, 60, 330, 110), (330, -880, -60, 290, 150), (-330, -850, -360, 300, 150))):
        sponge(w, at(x, y, z), at(x * 0.0004, 1, z * 0.0002), h, r, 13)
    for i in range(60):
        a = i * 2.39996
        r = 860 * math.sqrt((i + 0.5) / 60)
        p = at(r * math.cos(a), -math.sqrt(1060 ** 2 - r * r), r * math.sin(a))
        w.part = "floor"
        w.plate(p, W.unit(p), X, (120, 9, 100), W.BLUE if i % 3 else SPONGE)


def build(w):
    frog(w)
    shelf(w)
    B.first(w, "eye", "lip", "rod", "line", "shrimp", "hand", "arm", "tail", "hide", "wart", "sponge", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 100, 1165).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 420, 1060).tolist(), "target": at(560, 130, 380).tolist(), "fov": 92},
    "bait": {"pos": at(-820, 640, 480).tolist(), "target": at(-80, 460, 340).tolist(), "fov": 104},
    "under": {"pos": at(-560, -360, 860).tolist(), "target": at(160, -60, 100).tolist(), "fov": 106},
}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Mass"), ("MantisShrimp", "Charge"), ("Copepod", "Time"), ("Seahorse", "Space"))]
HIVES = []
