"""A hoopoe on the edge of a hole in a tree, with his crest up and the core sitting on the eggs inside.

The nest smells dreadful, on purpose. He comes with a grub and does not stay.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hoopoe"
SEED = 977
NAME = "Nobody Has Cleaned in There"
DESCRIPTION = "A hoopoe has a crown, a long curved bill and the worst kept house in the wood. The smell keeps everybody else away, so nobody has ever cleaned it. The core lives in the hollow of the tree, and he has come to the door with something to eat. Fly in at the door past the bill, round the core inside the trunk, and out through a split in the bark."
PARTS = {"nucleus": "Ballelephant", "membrane": "Firebird", "cytoplasm": ("Feather", "funnel"), "sky": "Woodland"}
ORIGIN = {
    "maker": "a living hoopoe and an old hollow tree",
    "today": "a nest is guarded by whoever is in it",
    "needs": "a smell: a creature that makes the air round its nest so unpleasant that bigger ones turn back, and that it can switch off when the young have gone",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARK, WING, CROWN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


DOOR = W.unit(at(-0.10, 0.02, 1.0))


def tree(w):
    n = 34
    for i in range(n):
        f = math.tau * i / n
        r0 = 590 + 34 * math.cos(5 * f + 0.6)
        for j in range(26):
            y = -1000 + 80 * j + 22 * math.sin(i * 2.1)
            r = r0 + 0.00012 * max(0.0, -y - 300) ** 2 + 0.00008 * max(0.0, y - 300) ** 2
            p = at(r * math.sin(f + 0.00022 * y), y, r * math.cos(f + 0.00022 * y))
            if np.linalg.norm(p) > 1110:
                continue
            front = math.cos(f) > 0
            q = math.hypot((r * math.sin(f + 0.00022 * y) + 60) / 430, (y - 10) / 470)
            if front and q < 1.0:
                continue
            if (abs(f - math.pi) < 0.5 or i in (6, 27)) and 3 < j < 23:   # split right down the back
                continue
            lip = front and q < 1.24
            w.part = "lip" if lip else "bark"
            out = at(math.sin(f), 0, math.cos(f))
            w.plate(p + out * (10 * (i % 2) + (18 if lip else 0)), W.unit(out + at(math.cos(f), 0, -math.sin(f)) * 0.35 * (-1) ** i), Y, (math.tau * r / n * 0.72, 44 if lip else 8, 71), WING if lip else W.BLUE if (i * 3 + j) % 8 == 0 else BARK)


def bird(w):
    up = W.unit(at(0.22, 0.97, 0.05))
    P = (at(860, -500, 420), at(790, -330, 540), at(690, -90, 620), at(600, 110, 660), at(540, 240, 660))
    b = tube(w, P, [(0, 48), (0.3, 130), (0.6, 146), (0.85, 94), (1, 76)], [(0, 48), (0.3, 136), (0.6, 152), (0.85, 100), (1, 80)], 18, 40,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 11 == 0 else CROWN), lo=560, hi=1125)
    h = at(490, 330, 660)
    g = W.unit(at(-0.93, -0.16, 0.10))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (88, 92, 108), 100, (34, 16, 34), CROWN)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 94 + g * 38 + o * 12
        w.plate(e, s_ * m, g, (30, 20, 30), WING)
        w.ring(e, s_ * m, 34, 18, 16, 9, W.BLUE, face="axis")
    for m in (1, -1):                                                      # long, and curved down
        w.part = "bill"
        w.rod([h + g * (118 + L) + o * (m * 11 - 0.00125 * L * L) for L in (0, 38, 76, 114, 152, 190, 228, 262)], 28, 17, 36, WING, normal=o, taper=lambda t: 1.5 - 0.8 * t)
    e = h + g * 386 - o * 104                                              # what he has brought
    w.part = "grub"
    for i in range(7):
        a = -1.1 + 0.42 * i
        w.plate(e + o * 62 * math.cos(a) * -1 + s_ * 74 * math.sin(a), W.unit(g + o * 0.2), W.unit(s_ * math.cos(a) + o * math.sin(a)), (30, 30, 27), BARK)
    for i in range(13):                                                    # the crown
        a = -0.62 + 2.35 * i / 12
        d = W.unit(o * math.cos(a) - g * math.sin(a))
        r = 110
        L = 300 - 16 * abs(i - 6)
        for j in range(6):
            x = r + L * (j + 0.5) / 6
            p = h + d * x + s_ * 9 * (-1) ** i
            if np.linalg.norm(p) < 1125:
                w.part = "crest"
                w.plate(p, s_, d, (19 + 8.5 * j, 30, L / 6 * 0.88), WING if j == 5 else W.BLUE if j == 4 else CROWN)
    for m, lo, hi, z in ((1, -0.35, 1.05, 60), (-1, 0.75, 1.95, -70)):       # broad round wings, barred
        base = b.at(0.66, m * 1.2, 0)
        for i in range(10):
            a = lo + (hi - lo) * i / 9
            d = W.unit(at(math.cos(a), math.sin(a), 0.16 * m))
            for j in range(10):
                p = base + d * (74 + 46 * j) + Z * (z * 0.4 + 8 * (-1) ** i)
                if not 540 < np.linalg.norm(p) < 1120:
                    break
                w.part = "wing"
                w.plate(p, W.unit(Z + X * 0.1), d, (22 + 6.4 * j, 34, 40), WING if j % 3 else W.BLUE)
    e = b.path(0.0)
    for i in range(6):                                                     # the tail, with one bar
        d = W.unit(at(0.32, -0.92, -0.10) + X * 0.13 * (i - 2.5))
        w.part = "tail"
        w.rod([hold(e + d * L, 560, 1122) for L in (24, 64, 104, 144, 184)], 34, 12, 37, WING if i % 2 else W.BLUE, normal=Z)
    for m in (-1, 1):                                                      # hanging on to the edge
        r = b.at(0.36, m * 2.5, 0)
        f = at(420, -270 + 60 * m, 600)
        w.part = "leg"
        w.rod([r + (f - r) * x for x in np.linspace(0.1, 1, 6)], 26, 24, 32, BARK, normal=Z)
        for j in (-1, 0, 1):
            w.rod([f + W.unit(at(-0.8, 0.45 * j, 0.1)) * L for L in (22, 50, 76)], 17, 16, 26, BARK, normal=Z)


def young(w):
    """Three bills over the sill."""
    for i, x in enumerate((-290, -120, 60)):
        c = at(x, -400 + 26 * (i % 2), 500)
        g = W.unit(at(0.42 - 0.12 * i, 0.72, 0.42))
        a, s_ = W.tangent_pair(g)
        w.part = "chick"
        ball(w, c, (a, s_, g), (62, 62, 70), 40, (32, 15, 32), CROWN)
        for m in (-1, 1):
            w.part = "gape"
            v = W.unit(np.cross(g, X))
            w.rod([c + g * (76 + L) + v * m * (14 + 0.42 * L) for L in (0, 32, 64, 92)], 44, 14, 30, WING, normal=v, taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    bird(w)
    young(w)
    tree(w)
    B.first(w, "eye", "bill", "grub", "head", "gape", "chick", "crest", "body", "leg", "wing", "tail", "lip", "bark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(60, 90, 1165).tolist(), "target": at(80, 10, 0).tolist(), "fov": 120},
    "face": {"pos": at(150, 330, 1090).tolist(), "target": at(480, 300, 560).tolist(), "fov": 88},
    "inside": {"pos": at(-60, 460, 330).tolist(), "target": at(60, -100, 560).tolist(), "fov": 116},
    "behind": {"pos": at(-860, 380, -640).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WeaverBird", "Space"), ("Beetle", "Mass"), ("MoleCricket", "Time"), ("Ladybird", "Charge"))]
HIVES = []
