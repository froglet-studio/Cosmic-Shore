"""One lime tree, turned on a lathe, and every doll cut from the wood that came out of the one before.

The rule is that the smallest is made first, since she is the only one who cannot be opened. Here she is the size of a world
and has the core inside her after all.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "nestingdolls"
SEED = 1211
NAME = "Nesting Dolls"
DESCRIPTION = "Wooden dolls, one inside the next, all cut from a single tree. The two biggest have been opened, and stand round her like bowls. She is still shut, apart from one small door behind. The rest of the family is standing round to watch."
ORIGIN = {
    "maker": "a turner, and one lime tree",
    "today": "a membrane is the outside of a cell and there is one of it",
    "needs": "a cell with a cell inside it, each with its own wall to open before you reach the next",
}
U = W.unit(np.array([-0.14, 0.98, 0.12]))
G = W.unit(np.array([0.35, 0.0, 0.94]) - U * (np.array([0.35, 0.0, 0.94]) @ U))
S = np.cross(U, G)
_Z = [-1.00, -0.99, -0.86, -0.55, -0.20, 0.15, 0.45, 0.66, 0.76, 0.88, 1.04, 1.22, 1.38, 1.50, 1.565, 1.58]
_R = [0.02, 0.60, 0.80, 0.955, 1.00, 0.955, 0.83, 0.655, 0.565, 0.60, 0.655, 0.645, 0.545, 0.36, 0.16, 0.02]
_L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_Z), np.diff(_R)))])
_L = _L / _L[-1]


def prof(v):
    """(radius, height) of a doll of size 1, by length along her side."""
    return float(np.interp(v, _L, _R)), float(np.interp(v, _L, _Z))


def paint(coat, scarf, skin):
    """Who wears what: a coat with a flower on it, a scarf, a face."""
    def dom(a, h):
        x = abs((a + math.pi) % math.tau - math.pi)             # 0 in front
        s = (a + math.pi) % math.tau - math.pi
        if h > 0.80:                                            # the head
            f = (x / 0.92) ** 2 + ((h - 1.10) / 0.27) ** 2
            if f > 1:
                return scarf
            if h > 1.26 or (h > 1.17 and x > 0.55):             # a parting of hair
                return coat
            if (x - 0.36) ** 2 / 0.012 + (h - 1.13) ** 2 / 0.0022 < 1:
                return coat                                     # eyes
            if x < 0.17 and abs(h - 0.945 - 0.25 * x * x) < 0.022:
                return coat                                     # and a mouth
            return skin
        if h > 0.62:
            return scarf
        if h < -0.86 or abs(h + 0.02) < 0.035:
            return scarf                                        # hem, and the joint at her waist
        for cs, ch, r in ((0.0, 0.33, 0.21), (0.0, -0.46, 0.30), (0.95, -0.34, 0.20), (-0.95, -0.34, 0.20), (math.pi, -0.30, 0.30)):
            dx, dy = (s - cs + math.pi) % math.tau - math.pi, h - ch
            q = math.hypot(dx * 0.9, dy)
            if q < r * 0.30:
                return scarf
            if q < r and math.cos(5 * math.atan2(dy, dx) - math.pi / 2) > -0.15 + 0.5 * (q / r - 0.6):
                return skin
        return coat
    return dom


def doll(w, c, size, n, m, coat, scarf, skin, v0=0.0, v1=1.0, door=None, tilt=None, thick=9.0, up=None, front=None):
    up = U if up is None else up
    front = G if front is None else front
    side = np.cross(up, front)
    who = paint(coat, scarf, skin)
    vs = np.linspace(v0, v1, m + 1)
    An = [math.tau * i / n for i in range(n + 1)]

    def f(a, v):
        r, h = prof(v)
        p = (front * math.cos(a) + side * math.sin(a)) * r * size + up * h * size
        return c + (tilt(p) if tilt else p)
    T.sheet(w, f, An, vs, lambda i, j: who((An[i] + An[i + 1]) / 2, prof((vs[j] + vs[j + 1]) / 2)[1]), thick=thick,
            skip=(lambda i, j: door((An[i] + An[i + 1]) / 2, prof((vs[j] + vs[j + 1]) / 2)[1])) if door else None)


def build(w):
    a, b, c = W.TEAMS
    waist = float(np.interp(0.02, _Z, _L))
    w.part = "inner"                                            # shut, with a door behind
    doll(w, U * 0, 520, 72, 60, a, b, c, door=lambda q, h: abs(q - math.pi) < 0.24 and -0.30 < h < 0.22)
    # the next two are bowls: their lids have been put down somewhere nobody can now remember
    w.part = "middle"
    doll(w, U * 0, 650, 64, 22, b, c, a, v0=0.02, v1=waist)
    w.part = "outer"                                            # and of the biggest only a bowl
    doll(w, U * 0, 800, 64, 20, c, a, b, v0=0.03, v1=waist)
    w.part = "rim"
    for size, dom in ((650, c), (800, a)):
        r = prof(waist)[0] * size + 6
        w.rod(W.resample([(G * math.cos(q) + S * math.sin(q)) * r + U * (0.02 * size + 16) for q in np.linspace(0, math.tau, 90)], 38), 34, 18, 38, dom, normal=lambda p: U)
    w.part = "family"                                           # smaller and smaller, in a ring, all looking in
    for i in range(9):
        q = 0.42 + i * math.tau / 9.8
        size = 118 - 8.5 * i
        o = G * math.cos(q) + S * math.sin(q)
        p = o * 985 + U * (150 + 30 * math.sin(i * 1.7))
        k = (a, b, c)[i % 3], (b, c, a)[i % 3], (c, a, b)[i % 3]
        doll(w, p, size, 18, 17, *k, v0=0.03, v1=0.97, thick=6, front=-o)
    for i, d in enumerate(T.spread(26, 1211, jitter=0.4)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)
    for i in range(12):                                         # shavings and moss between the shells
        q = i * math.tau / 12
        o = G * math.cos(q) + S * math.sin(q)
        p = o * 706 - U * 60
        w.sow(p, U, W.WATER)


SHOTS = {
    "whole": {"pos": (G * 1060 + U * 380 + S * 160).tolist(), "target": (U * 140).tolist(), "fov": 104},
    "face": {"pos": (G * 960 + U * 560 - S * 160).tolist(), "target": (U * 530).tolist(), "fov": 84},
    "between": {"pos": (S * 715 + U * 90 + G * 120).tolist(), "target": (S * 540 + G * 520 - U * 60).tolist(), "fov": 104},
    "family": {"pos": (S * 830 + U * 330 - G * 560).tolist(), "target": (S * 900 + U * 190 + G * 300).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Veins", "cytoplasm": ("Splinter", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Mass"), ("Beetle", "Space"), ("Wisp", "Charge"), ("LeafInsect", "Mass"), ("Gecko", "Space"))]
HIVES = []
