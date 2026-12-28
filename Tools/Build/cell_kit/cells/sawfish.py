"""A sawfish going over the core, with a saw on the front of it as long as a door.

It is a ray, really, that has gone into carpentry.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sawfish"
SEED = 1060
NAME = "It Does Not Do Hedges"
DESCRIPTION = "Somebody has put a saw on the front of a fish. It swings it from side to side through a shoal, and then goes back to see what it has. The saw can also feel a heart beating under the sand. Fly along the saw between the teeth, over the flat head, and down the long tail, and mind the end if it turns round."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Alwaysabigger", "cytoplasm": ("Seabed", "even"), "sky": "Didntfeelathing"}
ORIGIN = {
    "maker": "a living sawfish and the mullet that it goes through",
    "today": "what a creature finds things with and what it hunts with are two different parts of it",
    "needs": "one tool that does everything: a long blade that feels for a heartbeat in the dark, and is also the thing that happens next",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, FISH, TOOTH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


N0 = W.unit(Z - Y * 0.15)                                                  # its belly, turned to whoever is below


def spine(t):
    """From the tip of the tail to the tip of the saw."""
    k = np.array([(-1040, 190), (-840, 470), (-540, 650), (-200, 745), (160, 760), (480, 690), (750, 560), (930, 330), (1010, 40)], float)
    s = np.linspace(0, 1, len(k))
    return at(float(np.interp(t, s, k[:, 0])), float(np.interp(t, s, k[:, 1])), 60 + 130 * t)


PTS = np.array([spine(t) for t in np.linspace(0, 1, 80)])
for _ in range(10):
    PTS[1:-1] = (PTS[:-2] + 2 * PTS[1:-1] + PTS[2:]) / 4


def spot(s):
    i = min(78.999, max(0.0, s * 79))
    a = int(i)
    p = PTS[a] * (1 - i + a) + PTS[a + 1] * (i - a)
    g = W.unit(PTS[min(79, a + 2)] - PTS[max(0, a - 1)])
    n = W.unit(N0 - g * (N0 @ g))
    return p, g, n, np.cross(g, n)


HALF = [(0, 16), (0.10, 34), (0.24, 62), (0.36, 104), (0.46, 176), (0.56, 210), (0.63, 176), (0.68, 104), (0.72, 78), (1.0, 56)]


def beast(w):
    ks, kh = zip(*HALF)
    n = 62
    for i in range(n):
        s = (i + 0.5) / n
        p, g, nn, v = spot(s)
        half = float(np.interp(s, ks, kh))
        long = np.linalg.norm(spot((i + 1) / n)[0] - spot(i / n)[0]) * 0.90
        blade = s > 0.70
        m = max(2, int(2 * half / 40))
        for side in (1, -1):                                               # belly and back
            for q in range(m):
                u = -1 + 2 * (q + 0.5) / m
                bulge = (16 if blade else 20 + 0.30 * half) * math.sqrt(max(0.05, 1 - u * u))
                w.part = "saw" if blade else "belly" if side > 0 else "back"
                w.plate(p + v * u * half + nn * side * bulge, W.unit(nn * side + v * u * (0.0 if blade else 0.5)), g, (2 * half / m * 0.88, 14, long), W.BLUE if (i + 2 * q) % (4 if blade else 11) == 0 else SKIN)
        if blade and i % 2 == 0:                                           # the teeth, in pairs, no two the same length
            for x in (-1, 1):
                d = W.unit(v * x + g * 0.12)
                L = 128 - 40 * (s - 0.7) / 0.3 + 10 * (-1) ** i
                w.part = "tooth"
                w.plate(hold(p + v * x * (half + 10) + d * L * 0.5, 480, 1150), nn, d, (40, 30, L * 0.92), TOOTH)
    # broad fins, like a ray's
    for s0, s1, reach in ((0.44, 0.60, 330), (0.28, 0.37, 200)):
        for x in (-1, 1):
            for j in range(6):
                t = j / 5
                s = s1 + (s0 - s1) * t
                p, g, nn, v = spot(s)
                half = float(np.interp(s, ks, kh))
                L = reach * (1 - 0.75 * t)
                k = max(1, int(L / 46))
                for q in range(k):
                    a = (q + 0.5) / k
                    e = p + v * x * (half + 12 + a * L) - g * a * L * 0.55 + nn * 16 * a
                    if 480 < np.linalg.norm(e) < 1130:
                        w.part = "fin"
                        w.plate(e, nn, W.unit(v * x - g * 0.5), (np.linalg.norm(spot(s0)[0] - spot(s1)[0]) / 5 * 0.86, 18, L / k * 1.0), W.BLUE if q == k - 1 else SKIN)
    # two tall fins on its back and the long end of the tail
    for s, L in ((0.40, 210), (0.17, 180)):
        p, g, nn, v = spot(s)
        for j in range(4):
            w.part = "sail"
            w.rod([hold(p - nn * (44 + a) - g * (36 * j + a * 0.55), 480, 1130) for a in range(10, int(L * (1 - 0.18 * j)), 42)], 34, 18, 38, TOOTH, normal=v)
    for x, L in ((1, 260), (-1, 130)):
        p, g, nn, v = spot(0.015)
        w.part = "sail"
        for j in range(2):
            w.rod([hold(p + W.unit(v * x - g * 0.7) * a - g * 34 * j, 480, 1135) for a in range(20, L - 40 * j, 42)], 42, 22, 38, TOOTH, normal=nn, taper=lambda t: 1.2 - 0.7 * t)
    # underneath: a mouth, ten gills, two nostrils. It looks delighted.
    p, g, nn, v = spot(0.625)
    for i in range(9):
        a = -1.05 + 2.1 * i / 8
        w.part = "mouth"
        w.plate(p + nn * 84 + v * math.sin(a) * 92 - g * (math.cos(a) * 62 - 46), nn, W.unit(v * math.cos(a) + g * math.sin(a)), (24, 20, 25), TOOTH)
    for x in (-1, 1):
        w.part = "mouth"
        w.ring(p + nn * 76 + v * x * 74 + g * 74, nn, 22, 16, 20, 14, TOOTH, face="axis")
        for i in range(5):
            q, g2, n2, v2 = spot(0.575 - 0.014 * i)
            w.part = "gill"
            w.plate(q + n2 * 88 + v2 * x * (104 - 5 * i), n2, W.unit(v2 * x + g2 * 0.3), (12, 20, 62), TOOTH)


def mullet(w):
    """A shoal, coming apart in front of the saw."""
    rng = np.random.default_rng(11)
    c0 = at(420, -560, 200)
    n = 0
    while n < 64:
        v = rng.normal(0, 1, 3)
        p = c0 + X * v[0] * 330 + Y * v[1] * 200 + Z * v[2] * 270
        L = np.linalg.norm(p)
        if not 540 < L < 1070:
            continue
        away = W.unit(p - at(1000, 120, 180))
        g = W.unit(away * 0.8 - X * 0.6 + rng.normal(0, 0.18, 3))
        s_ = W.unit(np.cross(g, Y))
        o = np.cross(s_, g)
        w.part = "mullet"
        w.plate(p, s_, g, (40, 28, 84), FISH)
        w.plate(p + g * 58, s_, g, (28, 24, 26), W.BLUE)
        for m in (-1, 1):
            w.plate(p - g * 60 + o * m * 15, s_, W.unit(-g + o * m * 0.8), (15, 13, 40), FISH)
        n += 1


def build(w):
    beast(w)
    mullet(w)
    B.first(w, "mouth", "gill", "tooth", "saw", "belly", "back", "fin", "sail", "mullet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 80, 0).tolist(), "fov": 120},
    "saw": {"pos": at(720, 260, 960).tolist(), "target": at(800, 420, 160).tolist(), "fov": 104},
    "belly": {"pos": at(120, 160, 900).tolist(), "target": at(80, 700, 100).tolist(), "fov": 108},
    "tail": {"pos": at(-960, 300, 620).tolist(), "target": at(100, 480, 60).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sawfish", "Time"), ("Minnow", "Charge"), ("Crab", "Mass"), ("Heron", "Space"))]
HIVES = []
