"""A coelacanth, which was supposed to have died with the dinosaurs, wrapped once round the core.

Nobody had told it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "coelacanth"
SEED = 997
NAME = "We Thought You Were Dead"
DESCRIPTION = "This fish was known from stones, and everybody agreed it had been gone for a very long time. Then somebody caught one. It moves its fins in pairs, crosswise, the way you move your arms and legs when you walk. Fly along its back from the nose, under a fin like an arm, round the core, and out over the tail."
PARTS = {"nucleus": "Submarine", "membrane": "Dinosaurs", "cytoplasm": ("Longago", "even"), "sky": "Longnecks"}
ORIGIN = {
    "maker": "a living coelacanth, one of the oldest shapes there is",
    "today": "a kind of creature that dies out of a cell is gone from it",
    "needs": "a survivor: a kind that everybody has stopped counting, living on in the deepest part of a cell and coming back up when there is room",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCALE, FIN, SPOT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def body(w):
    # tail first: away to the right and behind, the head coming round to the front left
    P = [at(-900, -260, 60), at(-880, 330, 160), at(-440, 800, 220), at(180, 850, 260), at(620, 620, 330), at(690, 270, 460)]
    b = tube(w, P, [(0, 24), (0.2, 70), (0.5, 128), (0.78, 142), (1, 138)], [(0, 60), (0.2, 118), (0.5, 196), (0.78, 212), (1, 190)], 32, 52,
             lambda s, f, i, q: ("pale", W.BLUE) if (i * 7 + q * 5) % 17 in (0, 4) else ("body", SPOT if (i * 5 + q * 3) % 9 == 1 else SCALE), lo=560, hi=1125, thick=10)
    return b


def lobe(w, r, d, up, k, n=9):
    """A fleshy arm, and then a fan on the end of it."""
    d = W.unit(d)
    up = W.unit(up - d * (up @ d))
    s_ = np.cross(d, up)
    c = r + d * 150 * k
    tube(w, (hold(r, 500, 1125), hold(r + d * 80 * k, 500, 1125), hold(c, 500, 1125)), [(0, 46 * k), (1, 34 * k)], [(0, 66 * k), (1, 56 * k)], 5, 34 * k ** 0.5, lambda s, f, i, q: ("arm", SCALE), back=up, lo=500, hi=1125)
    for i in range(n):
        a = -1.05 + 2.1 * i / (n - 1)
        v = W.unit(d * math.cos(a) + up * math.sin(a))
        L = 200 - 44 * abs(i - n // 2) / (n / 2)
        w.part = "fin"
        w.rod([hold(c + v * x * k, 470, 1125) for x in np.linspace(40, L, 6)], 27 * k, 17, 33 * k, FIN if i % 3 else W.BLUE, normal=s_, taper=lambda t: 0.75 + 0.75 * t)


def fish(w):
    b = body(w)
    c, z, o, s_ = b.frame(1.0)
    # the head: big plates, a heavy jaw, and an eye that shines
    h = b.path(1.0) + z * 84
    w.part = "head"
    ball(w, h, (s_, o, z), (146, 186, 176), 150, (58, 24, 58), lambda q, d: FIN if d @ o < -0.30 else W.BLUE if q % 9 == 0 else SCALE)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 142 + z * 66 + o * 56
        w.ring(e, W.unit(s_ * m + z * 0.4), 62, 32, 44, 12, SPOT, face="axis")
        w.plate(e + s_ * m * 6, W.unit(s_ * m + z * 0.4), z, (46, 26, 46), W.BLUE)
        w.part = "jaw"
        J = [h + z * 196 * math.cos(a) + s_ * m * 168 * math.sin(a) - o * (52 + 16 * math.cos(a)) for i, a in enumerate(np.linspace(0.12, 1.45, 6))]
        w.rod(J, 50, 50, 44, SPOT, normal=o)
    for s, f, d, k in ((0.80, 1.75, lambda c, z, o, s_: s_ * 0.75 - o * 0.75 - z * 0.25, 1.25), (0.80, -1.75, lambda c, z, o, s_: -s_ * 0.75 - o * 0.75 - z * 0.25, 1.1),
                       (0.48, 2.45, lambda c, z, o, s_: s_ * 0.45 - o * 0.85 - z * 0.20, 0.95), (0.48, -2.45, lambda c, z, o, s_: -s_ * 0.35 - o * 0.9 + z * 0.1, 0.8),
                       (0.40, 0.0, lambda c, z, o, s_: o - z * 0.55, 1.05), (0.24, math.pi, lambda c, z, o, s_: -o - z * 0.55, 0.95)):
        F = b.frame(s)
        lobe(w, b.at(s, f, 4), d(*F), F[1], k)
    for i in range(9):                                                     # the one ordinary fin, up like a sail
        s = 0.56 + 0.022 * i
        _c, z_, o_, sd = b.frame(s)
        v = W.unit(o_ - z_ * (0.15 + 0.06 * (8 - i)))
        w.part = "sail"
        w.rod([hold(b.at(s, 0, 6) + v * L, 500, 1125) for L in np.linspace(0, 190 - 7 * abs(i - 5), 6)], 22, 17, 33, SPOT if i % 2 else W.BLUE, normal=sd)
    c, z, o, s_ = b.frame(0.03)                                            # a tail in three parts
    for i in range(17):
        a = -1.25 + 2.5 * i / 16
        v = W.unit(-z * math.cos(a) + o * math.sin(a))
        small = abs(i - 8) < 2
        w.part = "tail"
        r0 = b.path(0.13) if not small else c
        w.rod([hold(r0 + v * L, 500, 1125) for L in np.linspace(90, 250 if not small else 210, 6)], 34, 17, 32, FIN if i % 4 else W.BLUE, normal=s_, taper=lambda t: 0.6 + 0.7 * t)


def stone(w):
    """The one everybody knew: its bones, pressed flat in a slab, underneath."""
    c = at(-40, -800, 60)
    g = W.unit(at(1.0, 0.05, 0.0))
    n_ = W.unit(at(0, 0.80, 0.60) - g * (at(0, 0.80, 0.60) @ g))
    u = np.cross(n_, g)
    for i in range(-5, 6):
        for j in range(-3, 4):
            p = c + g * i * 104 + u * (j * 96 + 40 * (i % 2)) - n_ * 40
            if 560 < np.linalg.norm(p) < 1120 and abs(i) + abs(j) < 8:
                w.part = "slab"
                w.plate(p, W.unit(n_ + g * 0.06 * math.sin(i * 3 + j)), g, (88, 26, 96), FIN if (i + 2 * j) % 6 else W.BLUE)
    for i in range(17):
        p = c + g * (400 - 48 * i) + n_ * 36
        h_ = 124 * math.sin(math.pi * min(1, (i + 2.5) / 17)) ** 0.8
        w.part = "bone"
        w.plate(p, n_, g, (34, 90, 38), SPOT)
        for m in (-1, 1):
            v = W.unit(u * m - g * 0.5)
            w.rod([p + v * L for L in np.linspace(26, max(50, h_), 4)], 24, 50, max(18, h_ / 4), SPOT, normal=n_)


def build(w):
    fish(w)
    stone(w)
    B.first(w, "eye", "jaw", "sail", "head", "fin", "arm", "tail", "bone", "body", "pale", "slab")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(40, 180, 1160).tolist(), "target": at(0, 40, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 330, 1080).tolist(), "target": at(760, 160, 330).tolist(), "fov": 92},
    "back": {"pos": at(-560, 380, 900).tolist(), "target": at(100, 500, 100).tolist(), "fov": 106},
    "stone": {"pos": at(120, -160, 900).tolist(), "target": at(-40, -760, 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Space"), ("Isopod", "Mass"), ("Krill", "Time"), ("Siphon", "Charge"))]
HIVES = []
