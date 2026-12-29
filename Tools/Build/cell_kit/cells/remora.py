"""Remoras stuck to the core, all streaming the same way.

They have not asked where it is going. It is going, and that has always been enough.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "remora"
SEED = 1074
NAME = "It Seems to Be Going Our Way"
DESCRIPTION = "A remora has a sucker on the top of its head, made out of what used to be a fin. It finds something large, sticks its head to it, and that is transport settled for the week. There are eleven of them on the core. It is not going anywhere. Nobody has liked to mention it. Fly down the stream between them, from the heads to the tails."
PARTS = {"nucleus": "Submarine", "membrane": "Riverbank", "cytoplasm": ("Coastguard", "streams"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "living remoras, and the great fish that they have mistaken this for",
    "today": "everything in a cell moves itself",
    "needs": "a creature that travels by holding on: it sticks to whatever is going past, a crystal or a vessel, and lets go when the food comes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SIDE, FIN, DISC = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


FLOW = W.unit(at(-0.34, 0.16, 0.92))


def fish(w, d, size, sway):
    """One remora: flat on the core by the top of its head, and the rest of it wherever the water puts it."""
    t0 = W.unit(FLOW - d * (FLOW @ d))
    L = 760 * size
    pts = []
    for k, (f, up) in enumerate(((0, 0), (0.18, 8), (0.36, 60), (0.56, 150), (0.76, 230), (1, 270))):
        g = W.unit(t0 * (1 - f) + FLOW * f)
        side = np.cross(g, d)
        pts.append(hold(d * (516 + up) + g * L * f + side * sway * 90 * math.sin(f * 5.2) * f, 500, 1110))
    path = B.path(np.array(pts[:1] + [hold(p, 500, 1110) for p in B.bezier(pts, 60)[1:]]))
    k = size
    b = B.Body(path, [(0, 34 * k), (0.06, 62 * k), (0.16, 80 * k), (0.34, 78 * k), (0.7, 44 * k), (0.93, 17 * k), (1, 15 * k)], [(0, 24 * k), (0.06, 44 * k), (0.16, 62 * k), (0.34, 72 * k), (0.7, 42 * k), (0.93, 18 * k), (1, 16 * k)], back=d)

    def look(s, f, i, q):
        a = abs(math.sin(f))
        return "body", W.BLUE if a > 0.80 else SIDE
    skin(w, b, int(19 * size + 3), 34, 8, look)
    c, z, o, s_ = b.frame(0.13)                                            # the sucker: slats, on the side that touches
    for j in range(9):
        u = -1 + 2 * j / 8
        cc = b.frame(0.02 + 0.026 * j)[0]
        half = 74 * k * math.sqrt(max(0.12, 1 - u * u * 0.8))
        for m in (-1, 1):
            w.part = "slat"
            w.plate(hold(cc - o * (0) + s_ * m * half * 0.52 - W.unit(cc) * (62 * k + 0), 424, 1120), W.unit(cc), s_, (15, 38, half * 0.92), DISC)
    for m in (-1, 1):
        e, z2, o2, s2 = b.frame(0.07)
        w.part = "eye"
        w.ring(e + s2 * m * (72 * k + 8) + o2 * 6, s2 * m, 21 * k, 12, 18, 18, DISC, face="axis")
        c1, z1, o1, s1 = b.frame(0.27)
        w.part = "fin"
        for j in range(4):
            g = W.unit(s1 * m * 0.9 + z1 * (0.25 + 0.30 * j) + o1 * 0.1)
            w.plate(c1 + s1 * m * 78 * k + g * (24 + 34 * k), o1, g, (24, 18, 62 * k), FIN)
    for side in (1, -1):                                                   # a long fin above and one below
        for j in range(11):
            s = 0.46 + 0.040 * j
            c1, z1, o1, s1 = b.frame(s)
            h = float(np.interp(s, [0.46, 0.52, 0.7, 0.88], [44, 66, 40, 22])) * k
            t = float(np.interp(s, [0, 0.34, 0.7, 0.93], [70, 72, 42, 18])) * k
            w.part = "fin"
            w.plate(hold(c1 + o1 * side * (t + 14 + h / 2) + z1 * 12, 430, 1135), s1, W.unit(o1 * side + z1 * 0.5), (24 * k, 18, h), FIN)
    c1, z1, o1, s1 = b.frame(1.0)
    for m in (-1, 1):
        for j in range(3):
            w.part = "tail"
            w.plate(hold(c1 + z1 * (26 + 34 * j) + o1 * m * (16 + 27 * j), 430, 1138), s1, W.unit(z1 + o1 * m * 0.75), (30 - 5 * j, 14, 44), FIN)


def build(w):
    a, b_ = W.tangent_pair(FLOW)
    n = 0
    for lat, count, ph, size in ((-0.62, 3, 0.5, 0.92), (-0.12, 4, 0.0, 1.1), (0.42, 4, 0.5, 0.86)):
        for i in range(count):
            f = (i + ph) / count * math.tau + 0.5
            r = math.sqrt(1 - lat * lat)
            d = W.unit(FLOW * lat + (a * math.cos(f) + b_ * math.sin(f)) * r)
            fish(w, d, size * (1 + 0.10 * math.sin(n * 2.3)), (-1) ** n * (0.7 + 0.3 * (n % 3)))
            n += 1
    B.first(w, "eye", "slat", "tail", "fin", "body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "heads": {"pos": at(860, 420, -420).tolist(), "target": at(100, 60, 0).tolist(), "fov": 104},
    "tails": {"pos": at(-1060, 160, 260).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": at(-160, 1080, 300).tolist(), "target": at(-160, 0, 60).tolist(), "fov": 108},
}
FLORA = [
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Remora", "Time"), ("Shark", "Space"), ("Krill", "Charge"), ("Ray", "Mass"))]
HIVES = []
