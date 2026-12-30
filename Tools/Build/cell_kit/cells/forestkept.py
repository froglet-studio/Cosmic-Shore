"""An aeroplane that came down in a forest eighty years ago, and what the forest has done with it since.

It never reached the ground. The trees took it in their arms and went on growing, so it is higher now than on the day it
fell. One wing went on without it. A trunk has come up through the floor of the cabin and out of a window.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "forestkept"
SEED = 953
NAME = "What the Forest Kept"
DESCRIPTION = "An aeroplane came down here a long time ago and never reached the ground. The trees caught it and went on growing. Fly in through the broken tail and up the cabin to the nose, past the tree that has grown through the floor, and then go and find the other wing."
ORIGIN = {
    "maker": "a living forest, and something that fell into it",
    "today": "a plant stops at a prism that belongs to somebody",
    "needs": "trees that lift what lands in them, and grow through it instead of round it",
}
HOLD = W.unit(np.array([0.35, 0.30, 0.89]))                      # over this ground it hangs
GO = W.unit(np.cross(HOLD, np.array([0.2, 1.0, 0.1])))
GO = W.unit(GO + HOLD * 0.16)                                    # nose a little up
SIDE = W.unit(np.cross(HOLD, GO))
UP = np.cross(GO, SIDE)
MID = HOLD * 830
R = 84


def hull(w, dom, trim):
    """A cabin with a row of windows, open behind where the tail tore off."""
    def f(a, v):
        r = R * (1.0 if v < 0.72 else math.sqrt(max(0.02, 1 - ((v - 0.72) / 0.285) ** 2)))
        return MID + GO * (-390 + 800 * v) + (SIDE * math.cos(a) + UP * math.sin(a) * 1.12) * r
    n, m = 18, 20
    us = [math.tau * (i + 0.5) / n for i in range(n + 1)]

    def gone(i, j):
        if j < 2 and (i * 7 + j * 3) % 5 < 3 - j:
            return True                                         # the torn edge
        if i in (0, 8) and j % 2 == 0 and 3 < j < 15:
            return True                                         # windows, both sides
        if i in (12, 13) and 8 <= j <= 9:
            return True                                         # where the tree came in
        if i in (3, 4) and 11 <= j <= 12:
            return True                                         # and where it went out
        return i in (3, 4, 5) and j in (16, 17)                  # the cockpit
    w.part = "hull"
    T.sheet(w, f, us, np.linspace(0, 1, m + 1), lambda i, j: trim if i in (1, 7) else dom, skip=gone, thick=15)
    w.part = "frame"
    for v in (0.02, 0.18, 0.34, 0.50, 0.66):
        w.ring(MID + GO * (-390 + 800 * v), GO, R - 14, 9, 8, 16, trim)


def wing(w, root, out, fwd, up, L, dom, trim, torn):
    """A flat box of panels with its ribs showing at the broken end."""
    f = lambda s: (lambda u, v: root + out * L * v + fwd * (u - 0.40) * (190 - 95 * v) + up * (s * 15 * math.sin(math.pi * (0.12 + 0.76 * u)) + 0.06 * L * v))
    for s in (-1, 1):
        w.part = "wing"
        T.sheet(w, f(s), np.linspace(0, 1, 6), np.linspace(0, 1, 13), dom, thick=12, skip=lambda i, j: (torn and j < 3 and (i + j) % 2 == 0) or (i * 5 + j * 7) % 19 == 3)
    w.part = "frame"
    for j in range(2 if torn else 0):
        w.rod([root - out * (22 + 40 * j) + fwd * z for z in (-60, 0, 60)], 8, 8, 40, trim)
    c = root + out * L * 0.36 + fwd * 95 + up * 6                # an engine, and what is left of its propeller
    w.part = "engine"
    T.turned(w, c - fwd * 20, fwd, lambda v: (34 * (0.65 + 0.5 * math.sin(math.pi * (0.1 + 0.62 * v))), 96 * v), 10, 4, trim, thick=7)
    for z in range(3):
        a = z * math.tau / 3 + 0.4
        o = out * math.cos(a) + up * math.sin(a)
        for q in range(2 if z == 1 else 3):
            w.plate(c + fwd * 92 + o * (26 + 34 * q), fwd + np.cross(fwd, o) * 0.5, o, (19 - 3 * q, 5, 32), trim)


def tree(w, d, H, dom, leafy, k, lean=None):
    lean = T.round_about(d, k * 2.0) * 34 if lean is None else lean
    at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * t ** 1.5
    w.part = "trunk"
    T.stem(w, [at(t) for t in np.linspace(0, 1, 18)], lambda t: 27 - 13 * t + 13 * math.exp(-10 * t), 6, 34, dom, thick=8, stagger=0.5)
    goals = []
    c = at(1.0) + d * 40
    x, y = W.tangent_pair(d)
    for i in range(24):
        a, r = i * W.GOLDEN + k, 185 * math.sqrt((i + 0.5) / 24)
        goals.append(c + (x * math.cos(a) + y * math.sin(a)) * r + d * (95 * (1 - (r / 185) ** 2) - 36))
    goals = [g for g in goals if np.linalg.norm(g) < 1120 and not near_plane(g)]
    if not goals:
        return
    wood = T.reach(w.rng, [at(0.74), at(0.82)], goals, 36, kill=1.0, hold=0.5)
    w.part = "limb"
    T.limbs(w, wood, lambda load: 7 + 2.6 * math.sqrt(load), dom)
    w.part = "leaf"
    for j, (p, g) in enumerate(T.ends(wood)):
        for z in range(3):
            o = W.unit(T.round_about(d, z * math.tau / 3 + j) + g * 0.7 + d * 0.2)
            T.leaf(w, p + o * 6, o, d, 62, 40, leafy, fold=0.3, thick=4)


def near_plane(p, room=70):
    q = p - MID
    along, side, up = q @ GO, q @ SIDE, q @ UP
    return (-430 < along < 440 and math.hypot(side, up) < R + room) or (-40 < along < 220 and 0 < side < 480 and abs(up - 10) < 70)


def build(w):
    metal, trim = W.TEAMS[0], W.TEAMS[1]
    hull(w, metal, trim)
    wing(w, MID + SIDE * (R + 12) + GO * 90 - UP * 20, SIDE, GO, UP, 400, metal, trim, False)
    # the tail, a little way behind and hanging
    t0 = MID - GO * 560 - UP * 70 + SIDE * 60
    a, b = W.unit(GO + UP * 0.5), W.unit(UP - GO * 0.5)
    w.part = "tail"
    T.turned(w, t0, a, lambda v: (22 + 50 * v, -110 + 200 * v), 12, 6, metal, thick=13, skip=lambda i, j: j == 5 and i % 3 == 0)
    fin = lambda o, L: (lambda u, v: t0 - a * 110 + a * (u * (120 - 45 * v) - 24 * v) + o * (28 + L * v))
    for o, L in ((b, 135), (SIDE, 130), (-SIDE, 130)):
        T.sheet(w, fin(o, L), np.linspace(0, 1, 4), np.linspace(0, 1, 5), trim, thick=8)
    # the other wing, standing on its end on the far side of the wood
    far = W.unit(-HOLD * 0.35 - SIDE * 0.9 + GO * 0.25)
    s = T.round_about(far, 0.7)
    wing(w, far * 1010, W.unit(-far + s * 0.12), np.cross(far, s), s, 470, metal, trim, True)
    # the tree that grew through it: up by the floor hatch, out by the roof
    foot = W.unit(MID - UP * 420 + GO * 40)
    p = lambda t: foot * (T.FLOOR + 5) * (1 - t) + (MID + UP * 215 + GO * 80) * t + UP * 0
    w.part = "through"
    T.stem(w, [p(t) for t in np.linspace(0, 1, 22)], lambda t: 23 - 9 * t + 10 * math.exp(-10 * t), 6, 32, W.TEAMS[2], thick=7, stagger=0.5)
    top = p(1.0)
    w.part = "leaf"
    for j in range(16):
        o = W.unit(T.round_about(HOLD, j * W.GOLDEN) + HOLD * (0.9 - 0.09 * j))
        w.rod([top + o * q for q in (12, 42, 72)], 8, 8, 28, W.TEAMS[2])
        T.leaf(w, top + o * 88, o, HOLD, 62, 42, W.TEAMS[2], thick=4)
    feet = [d for d in T.spread(24, 953, jitter=0.4) if d @ foot < 0.95 and d @ far < 0.93]
    for i, d in enumerate(feet):
        under = near_plane(d * 850, 130)
        if not under and d @ HOLD > 0.66:
            continue                                            # it broke these on the way in, and there is room to see it
        dom = W.TEAMS[1 + i % 2]                                # nothing that grows wears the colour of the metal
        # those beneath it stop at its belly and hold it; the rest go past
        tree(w, d, 270 if under else (520, 430, 580, 470)[i % 4], dom, W.TEAMS[2 - i % 2] if i % 4 < 2 else dom, i)
        for j in range(2):
            c = T.ground(d, T.round_about(d, i + j * math.pi), 104, 2)
            w.sow(c, c, W.BED)
    # vines from the hull and the standing wing
    w.part = "vine"
    for j in range(9):
        c = MID + GO * (-300 + 72 * j) + SIDE * (60 if j % 2 else -60) - UP * 82
        L = 110 + 60 * math.sin(j * 2.1)
        e = lambda t: c - UP * (12 + L * t) + SIDE * 14 * math.sin(4 * t + j)
        w.rod([e(t) for t in np.linspace(0, 1, 6)], 7, 6, 28, W.TEAMS[2])
        w.sow(e(1.0), -UP, W.WATER)
        for z in range(3):
            T.leaf(w, e(0.35 + 0.3 * z), W.unit(SIDE * (1 if z % 2 else -1) - UP * 0.5), GO, 38, 26, W.TEAMS[2])


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "plane": {"pos": (MID - SIDE * 470 + UP * 130 + GO * 150).tolist(), "target": (MID + SIDE * 90 + GO * 30).tolist(), "fov": 98},
    "cabin": {"pos": (MID - GO * 520 + UP * 20).tolist(), "target": (MID + GO * 200).tolist(), "fov": 84},
    "below": {"pos": (HOLD * 540 - GO * 330 + SIDE * 120).tolist(), "target": (MID + SIDE * 60).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Cucumberslices", "membrane": "Shutitquickly", "cytoplasm": ("Airshow", "streams"), "sky": "Pigsmight"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "Monstera", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Orchid", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Charge"), ("Flittermouse", "Mass"), ("Gecko", "Space"), ("Butterfly", "Time"), ("LeafInsect", "Space"), ("Raccoon", "Mass"))]
HIVES = [("Bee Hive", "Time")]
