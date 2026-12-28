"""A cricket with its wings up, singing, and the core between them where the sound is.

One wing has a file on it and the other has a scraper. The clear panes in the wings are what ring. It is only the males.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cricket"
SEED = 739
NAME = "All Night, Every Night"
DESCRIPTION = "A cricket has put up its wings and started, and the core is the note. It can be heard two fields away. Its feelers go right round the cell and back. Fly in through the clear panes of one wing and out through the other, over the knees, and along a feeler to the very end. It stops if you come too near, and then it starts again."
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Nobodysawathing", "cytoplasm": ("Rally", "even"), "sky": "Hehastakenhisshoesoff"}
ORIGIN = {
    "maker": "a living cricket and a warm night",
    "today": "the cell has no sound that a creature makes on purpose",
    "needs": "a singer: a creature that stands in one place, rings, is heard by its own kind from across the cell, and goes quiet when anything big comes close",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, GRASS, CRICKET = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def wing(w, m):
    """A leaded window: an edge, the long veins, a harp of slanting ones, and one round pane."""
    a = math.radians(33)
    u, v = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
    c = at(70, 40, 0)
    out = W.unit(Z * m)
    def p(x, y):
        """Wing numbers to the world: x along it, -1 root to 1 tip, y across it."""
        q = c + u * 690 * x + v * 450 * y
        r = math.hypot(x, y)
        return hold(q + out * (560 - 170 * r * r - 60 * x), 500, 1110)
    def line(name, pts, wd, dom):
        w.part = name
        P = W.resample(np.array([p(*k) for k in pts]), 44)
        w.rod(P, wd, 24, 44, dom, normal=out)
    line("rim", [(math.cos(t), math.sin(t) * (0.92 + 0.10 * math.cos(t))) for t in np.linspace(math.pi * 1.04, -math.pi * 0.98, 60)], 42, WING)
    for k, (y0, y1) in enumerate(((0.05, 0.46), (0.0, -0.10), (-0.06, -0.62))):
        line("vein", [(x, y0 + (y1 - y0) * math.sin((x + 1) * 0.8)) for x in np.linspace(-0.93, 0.80, 24)], 30, WING)
    for k in range(5):                                                     # the harp
        x = -0.62 + 0.17 * k
        line("harp", [(x + 0.16 * t, 0.10 + 0.05 * k - t * (0.62 + 0.05 * k)) for t in np.linspace(0, 1, 10)], 22, W.BLUE)
    line("mirror", [(0.40 + 0.21 * math.cos(t), 0.20 + 0.30 * math.sin(t)) for t in np.linspace(0, math.tau * 0.97, 30)], 34, WING)
    line("mirror", [(0.40 + 0.21 * math.cos(2.2 + 0.8 * t), 0.20 + 0.30 * math.sin(2.2 + 4.0 * t)) for t in np.linspace(0, 1, 8)], 18, W.BLUE)
    for k in range(9):
        x = -0.45 + 0.155 * k
        for y0, y1 in ((0.50, 0.93), (-0.62, -0.93)):
            top = 0.92 * math.sqrt(max(0, 1 - x * x))
            y1_ = math.copysign(top, y1)
            y0_ = y0 * math.sin((x + 1) * 0.8) if y0 < 0 else 0.05 + 0.41 * math.sin((x + 1) * 0.8)
            if abs(y1_) - abs(y0_) > 0.12:
                line("pane", [(x, y0_ + (y1_ - y0_) * t) for t in np.linspace(0.10, 0.90, 5)], 18, W.BLUE if k % 2 else WING)


def cricket(w):
    b = tube(w, (at(-700, -500, 0), at(-460, -640, 0), at(160, -760, 0), at(720, -640, 0)), [(0, 176), (0.2, 190), (0.5, 184), (1, 70)], [(0, 150), (0.2, 158), (0.5, 140), (1, 56)], 27, 46,
             lambda s, f, i, q: ("collar", W.BLUE if i in (1, 6) else CRICKET) if s < 0.27 else ("belly", WING if i % 3 == 0 else CRICKET) if abs(f) > 1.7 else ("back", W.BLUE if i % 3 == 0 else CRICKET), lo=480, thick=21)
    h = at(-840, -400, 0)
    g = W.unit(-X * 0.86 - Y * 0.30)
    up = W.unit(Y - g * (Y @ g))
    w.part = "head"
    ball(w, h, (Z, up, g), (166, 160, 138), 190, (39, 18, 40), lambda q, d: W.BLUE if abs(d[0]) < 0.12 else CRICKET, lambda d: d[2] > -0.72)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + Z * m * 136 + up * 62 + g * 30, (Z, up, g), (52, 62, 56), 34, (30, 14, 30), GRASS)
        w.part = "palp"
        w.rod([hold(h + g * 110 + Z * m * 54 - up * (90 + e) + g * 10, 480, 1130) for e in (0, 34, 68, 100)], 20, 18, 32, WING, normal=g)
        w.part = "feeler"                                                  # right round the world
        F = [h + g * 128 + up * 66 + Z * m * 52]
        for t in np.linspace(0, 1, 60):
            f = -0.10 + 4.1 * t
            F.append((-X * math.cos(f) + Y * math.sin(f)) * (1015 + 30 * math.sin(5 * t)) + Z * m * (90 + 330 * math.sin(math.pi * min(1, t * 1.1)) ** 1.0))
        P = W.resample(np.array([hold(q, 900, 1090) for q in F]), 40)
        w.rod(P, 20, 18, 40, CRICKET, normal=lambda q: q, taper=lambda t: 1.35 - 0.75 * t)
        # the jumping leg
        hip, knee, foot = at(60, -720, m * 200), at(560, 60, m * 690), at(800, -760, m * 330)
        thigh = B.Body(B.path(B.bezier([hip, at(230, -520, m * 480), knee], 30), 24), [(0, 74), (0.3, 122), (0.7, 74), (1, 42)], [(0, 74), (0.3, 122), (0.7, 74), (1, 42)], back=X)
        skin(w, thigh, 17, 42, 19, lambda s, f, i, q: ("thigh", W.BLUE if (i + abs(q - 5)) % 4 == 0 else CRICKET))
        w.part = "knee"
        ball(w, knee + Y * 18, (X, Y, Z), (54, 54, 54), 30, (30, 14, 30), WING)
        shin = tube(w, (knee + X * 30, at(760, -160, m * 640), foot), [(0, 38), (1, 24)], [(0, 38), (1, 24)], 19, 32, lambda s, f, i, q: ("shin", CRICKET))
        w.part = "spine"
        for j in range(7):
            s = 0.28 + 0.10 * j
            p, z_, u_, v_ = shin.frame(s)
            for t in (-1, 1):
                d = W.unit(X * 0.9 + Z * t * 0.7 + z_ * 0.5)
                w.plate(hold(p + d * 62, 480, 1130), v_, d, (15, 14, 48), WING)
        w.part = "shin"
        w.rod([hold(foot + (X * 0.8 - Y * 0.5) * e, 480, 1130) for e in (30, 70, 110)], 26, 22, 38, CRICKET, normal=Y)
        for hipx, kx, fx in ((-560, -680, -560), (-330, -240, -330)):      # the four others
            tube(w, (at(hipx, -640, m * 170), at(kx, -520, m * 460), at(kx, -640, m * 640), at(fx, -860, m * 560)), [(0, 46), (0.45, 36), (1, 20)], [(0, 46), (0.45, 36), (1, 20)], 15, 32, lambda s, f, i, q: ("leg", W.BLUE if i == 7 else CRICKET))
        w.part = "cercus"
        e = b.path(1.0)
        w.rod([hold(p, 480, 1130) for p in B.bezier([e + Z * m * 40, e + X * 150 + Z * m * 90, e + X * 250 + Y * 90 + Z * m * 200], 8)], 20, 18, 42, WING, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def grass(w):
    """Blades, bent over by the dew."""
    for k in range(22):
        f = math.tau * k / 22 + 0.17
        r = 500 + 60 * math.sin(k * 2.1)
        if abs(math.sin(f)) < 0.25 and math.cos(f) > 0:
            continue
        d = X * math.sin(f) + Z * math.cos(f)
        side = np.cross(Y, d) * (1 if k % 2 else -1)
        L = 0.55 + 0.45 * abs(math.sin(k * 1.7))
        P = B.bezier([d * r - Y * 960, d * 860 - Y * 560, d * 900 - Y * (560 - 520 * L) + side * 60, d * (760 + 60 * math.sin(k)) - Y * (430 - 560 * L) + side * 330], 30)
        P = W.resample(np.array([hold(p, 640, 1085) for p in P]), 50)
        w.part = "grass"
        w.rod(P, 58, 20, 50, W.BLUE if k % 6 == 0 else GRASS, normal=d, taper=lambda t: 1.15 - 0.9 * t ** 1.6)


def build(w):
    wing(w, 1)
    wing(w, -1)
    cricket(w)
    grass(w)
    B.first(w, "eye", "palp", "mirror", "rim", "vein", "harp", "pane", "knee", "spine", "head", "collar", "thigh", "shin", "feeler", "cercus", "leg", "belly", "back", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1160).tolist(), "target": at(0, -10, 0).tolist(), "fov": 112},
    "quarter": {"pos": at(-820, 260, 780).tolist(), "target": at(0, -60, 0).tolist(), "fov": 108},
    "head": {"pos": at(-1010, -180, 560).tolist(), "target": at(-600, -440, 0).tolist(), "fov": 92},
    "through": {"pos": at(200, 560, 960).tolist(), "target": at(80, 0, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Grasshopper", "Mass"), ("Grasshopper", "Time"), ("Firefly", "Charge"), ("Mouse", "Space"))]
HIVES = []
