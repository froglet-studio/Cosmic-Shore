"""Dunkleosteus, a fish in an iron mask, with the core half way through its jaws.

It had no teeth. It had bone, and it sharpened the bone by shutting its mouth.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dunkleosteus"
SEED = 1162
NAME = "It Never Got Round to Teeth"
DESCRIPTION = "Teeth were coming in and everybody was getting them. It was already the biggest thing in the sea, with a head made of armour plate, so it filed the edges of its own jaw to a point and went on as before. They sharpen themselves every time it shuts its mouth. It shuts its mouth a good deal. Come in between the blades, right round the core inside the mask, and out by the tail."
PARTS = {"nucleus": "Treasurechest", "membrane": "Biggerfish", "cytoplasm": ("Cretaceous", "clumps"), "sky": "Jackolanterns"}
ORIGIN = {
    "maker": "a living armoured fish of the old seas",
    "today": "a mouth has teeth in it",
    "needs": "a hunter that never grew teeth and sharpened its own jaw instead",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BLADE, SKIN, PLATE = W.TEAMS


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


AXIS = W.unit(at(-0.80, 0.0, 0.60))                                           # the way it is facing
UP = W.unit(Y * 0.88 + W.unit(Z - AXIS * (Z @ AXIS)) * 0.47)                  # and it leans over to look at you
SIDE = W.unit(np.cross(UP, AXIS))


def mask(w):
    """The head: a helmet round the back and top of the core, and a jaw hung under it."""
    P = [AXIS * z + UP * 40 for z in (330, 60, -240, -560)]
    b = B.Body(B.path(P), [(0, 505), (0.3, 570), (0.7, 560), (1, 415)], [(0, 520), (0.3, 600), (0.7, 560), (1, 400)], back=UP)

    def look(s, f, i, q):
        if abs(f) > (1.52 if s < 0.34 else 1.75 if s < 0.5 else 2.0 if s < 0.62 else 4):
            return None
        for m in (-1, 1):
            if np.linalg.norm(b.at(s, f) - b.at(0.22, m * 0.98)) < 140:
                return None                                                # room for an eye
        seam = abs(f) < 0.09 or i in (4, 9) or (abs(abs(f) - 1.22) < 0.09 and i > 3)
        return ("mask", W.BLUE if seam else PLATE)
    skin(w, b, 15, 68, 17, look)
    for m in (-1, 1):                                                      # eyes in a ring of four bones each
        c = b.at(0.22, m * 0.98, 6); o = b.out(0.22, m * 0.98)
        s_ = W.unit(np.cross(UP, o)); v = np.cross(o, s_)
        for r, n, dom, sz, up in ((104, 12, BLADE, 50, 14), (54, 7, W.BLUE, 38, 20), (0, 1, SKIN, 58, 30)):
            for k in range(n):
                a = k / n * math.tau
                w.part = "eye"
                w.plate(c + (s_ * math.cos(a) + v * math.sin(a)) * r + o * up, o, s_ * -math.sin(a) + v * math.cos(a), (44, 26, sz), dom)


def jaws(w):
    J = lambda a, z, r=1.0: (SIDE * math.sin(a) * 560 - UP * (math.cos(a) * 640 - 30)) * r + AXIS * z      # the lower jaw, dropped open
    for j in range(9):
        z = 400 - 66 * j
        n = 17
        for i in range(n):
            a = (i + 0.5) / n * 2.5 - 1.25
            p = J(a, z - 170 * (1 - math.cos(a)) - 60, 1.0 + 0.012 * j)
            if not 480 < np.linalg.norm(p) < 1120:
                continue
            w.part = "jaw"
            w.plate(p, W.unit(SIDE * math.sin(a) / 560 - UP * math.cos(a) / 640), AXIS, (2.5 / n * 600 * 0.9, 19, 60), W.BLUE if j == 0 and i % 2 == 0 or abs(a) < 0.08 else PLATE)
    for m in (-1, 1):                                                      # and the four blades
        for up, base, long, lean in ((-1, AXIS * 410 + SIDE * m * 125 + UP * 628, 7, 0.10), (1, AXIS * 440 + SIDE * m * 140 - UP * 575, 7, 0.02)):
            for k in range(long):
                wd = 150 * (1 - k / long) ** 0.8 + 22
                p = base + UP * up * 40 * k + AXIS * 20 * lean * k - SIDE * m * 7 * k
                w.part = "blade"
                for e in (-1, 1):
                    w.plate(hold(p + SIDE * e * wd * 0.25, 478, 1120), W.unit(AXIS + SIDE * e * 0.25), UP, (wd * 0.46, 62, 37), W.BLUE if k == long - 1 else BLADE)
        for q in range(5):                                                 # an edge of bone that runs back from each
            for up, y in ((-1, 540), (1, -505)):
                a = 0.36 + 0.17 * q
                p = SIDE * m * math.sin(a) * 540 + UP * y * math.cos(a) * 1.02 + AXIS * (350 - 34 * q)
                w.part = "shear"
                w.plate(hold(p, 484, 1120), AXIS, W.unit(UP * up - SIDE * m * 0.1), (72, 26, 84 - 10 * q), BLADE if q % 2 else W.BLUE)


def tail(w):
    e = -AXIS * 560
    P = curve([e + Y * 30, at(690, 60, -400), at(900, 110, -170), at(960, 180, 130), at(860, 270, 420), at(640, 380, 680)], 600, 1030, 50)
    b = B.Body(B.path(P), [(0, 330), (0.25, 250), (0.6, 135), (1, 48)], [(0, 330), (0.25, 250), (0.6, 150), (1, 62)], back=Y)
    skin(w, b, len(P), 58, 20, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.2 and i % 2 or (i % 5 == 4 and q % 2) else SKIN))
    t = P[-1]; g = W.unit(P[-1] - P[-4])
    for d, n in ((W.unit(Y * 1.0 + g * 0.75), 9), (W.unit(-Y * 0.9 + g * 0.55), 6)):
        for r in range(4):
            o = W.unit(d + g * 0.24 * r)
            w.part = "fin"
            w.rod([hold(t + o * (40 + 40 * k), 480, 1138) for k in range(n - r)], 42, 18, 37, lambda k, *_, n=n, r=r: W.BLUE if k == n - r - 1 else BLADE, normal=np.cross(g, Y))
    i = int(len(P) * 0.30)
    for r in range(7):                                                     # a low fin on its back
        q = b.at(0.22 + 0.035 * r, 0, 24)
        w.part = "fin"
        w.rod([hold(q + W.unit(Y - g * 0.1) * 38 * k, 480, 1130) for k in range(1, 5 - abs(r - 2) // 2)], 42, 18, 35, lambda k, *_: W.BLUE if k == 0 else BLADE, normal=X)
    for m in (-1, 1):
        o = e * 0.86 + SIDE * m * 400 - Y * 230                             # and two at the sides
        for r in range(6):
            d = W.unit(SIDE * m * (1 - 0.13 * r) - Y * 0.42 - AXIS * (0.1 + 0.2 * r))
            w.part = "fin"
            w.rod([hold(o - AXIS * 36 * r + d * 40 * k, 480, 1132) for k in range(1, 10 - r)], 38, 18, 37, lambda k, *_, r=r: W.BLUE if k == 8 - r else BLADE, normal=Y)


def build(w):
    mask(w)
    jaws(w)
    tail(w)
    B.first(w, "eye", "blade", "shear", "mask", "jaw", "fin", "body")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "profile": {"pos": at(0, 160, 1168).tolist(), "target": at(60, 40, -40).tolist(), "fov": 112},
    "tail": {"pos": at(860, 560, 560).tolist(), "target": at(420, 60, -420).tolist(), "fov": 112},
    "mouth": {"pos": at(-420, -420, 990).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cephalaspis", "Mass"), ("Orthocone", "Charge"), ("Trilobite", "Time"), ("Eurypterid", "Space"))]
HIVES = []
