"""A coccolithophore: one green cell that wears a suit of chalk wheels, with the core for the cell.

It is far too small to see. It makes a wheel inside itself, spokes and all, pushes it out through its skin and fits it over the edge of the last one.
Nobody is sure what the suit is for. When the cell has done with it the wheels come off and sink, and in a hundred thousand years there is a cliff.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "hubcaps"
SEED = 1183
NAME = "Overdressed"
DESCRIPTION = "A single cell in a suit of armour it made itself, out of wheels. Every wheel is grown inside, spokes and all, pushed out through the skin and tucked over the rim of its neighbour. Some of them are trumpets. Nobody has ever found out what the suit is for. Fly down a trumpet to the hub, along under the rims, and out by the place where one has dropped off. The rest of it is on its way to being a white cliff."
ORIGIN = {
    "maker": "a drifting cell that grows its armour inside itself and wears it outside",
    "today": "a creature's shield prisms are grown where they are worn (ECOSYSTEM 30)",
    "needs": "a shield that is grown within, passed out through the skin, and left behind for a plant to root on",
}
WHEEL, HORN, WHIP = W.TEAMS
SEE = W.unit([0.42, 0.34, 0.84])
S = W.unit(np.cross([0, 1, 0], SEE))
UP = np.cross(SEE, S)
FRONT = W.unit(SEE * 0.35 + UP * 0.93)                                       # the bare pole the two whips come out of


def basis(z, turn=0.0):
    x = W.unit(np.cross(UP, z)) if abs(UP @ z) < 0.95 else W.tangent_pair(z)[0]
    y = np.cross(z, x)
    return x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)


def rays(w, c, z, r0, r1, n, high, swirl, thick, dom, part, turn=0.0, cup=0.25, fill=0.86):
    """One shield: n long blades laid like a camera's shutter, each a little over the next, the whole a little hollow."""
    x, y = basis(z, turn)
    w.part = part
    for j in range(n):
        f = math.tau * j / n
        o = x * math.cos(f) + y * math.sin(f)
        s = np.cross(z, o)
        a = c + o * r0 + z * high
        d = W.unit(o + s * swirl - z * cup)
        m = a + d * (r1 - r0) / 2
        w.plate(m, W.unit(np.cross(d, W.unit(s - o * swirl)) + s * 0.16), d, (math.tau * (r0 + r1) / 2 / n * fill, thick, (r1 - r0) * 0.97), dom)


def wheel(w, c, z, R, turn, dom, grille):
    """Two shields on one short tube, and across the hole a grille: a cross, a ladder or a star, by the kind of wheel."""
    rays(w, c, z, R * 0.55, R, 26, 12, 0.42, 9, dom, "upper shield", turn)
    rays(w, c, z, R * 0.52, R * 0.80, 18, -20, -0.42, 8, W.BLUE, "lower shield", turn, 0.10)
    x, y = basis(z, turn)
    w.part = "hub"
    w.ring(c - z * 3, z, R * 0.47, 42, 9, 14, dom, face="out")
    w.part = "grille"
    L = R * 0.40
    if grille == 0:                                                          # a cross with bars between its arms
        for k in range(4):
            o = x * math.cos(math.pi / 2 * k) + y * math.sin(math.pi / 2 * k)
            s = np.cross(z, o)
            w.plate(c + o * L * 0.56, z, o, (13, 9, L * 0.86), W.BLUE)
            for q in (0.42, 0.72):
                w.plate(c + o * L * q + (o + s) * 0 + s * L * 0.24, z, s, (8, 7, L * 0.34), W.BLUE)
    elif grille == 1:                                                        # one bar, and ribs off it
        w.plate(c, z, x, (15, 10, L * 1.9), W.BLUE)
        for q in (-0.66, -0.33, 0, 0.33, 0.66):
            for m in (-1, 1):
                h = L * math.sqrt(1 - q * q) * 0.86
                w.plate(c + x * q * L + y * m * (h / 2 + 9), z, y, (9, 8, h * 0.86), W.BLUE)
    else:                                                                    # a star, with a knob on it
        for k in range(7):
            o = x * math.cos(math.tau * k / 7) + y * math.sin(math.tau * k / 7)
            w.plate(c + o * L * 0.62, z, o, (11, 9, L * 0.72), W.BLUE)
        for k in range(3):
            w.ring(c + z * (14 + 24 * k), z, 17 - 4 * k, 21, 9, 6, WHIP, face="out")


def trumpet(w, d, r0, long, turn):
    """A wheel whose hub went on growing: a hollow stem, and a bell on the end of it big enough to fly in at."""
    n = max(8, int(long / 34))
    x, y = basis(d, turn)
    for i in range(n):
        t = (i + 0.5) / n
        r = 40 + 14 * math.sin(math.pi * t) + 165 * max(0, (t - 0.45) / 0.55) ** 2.3
        slope = 165 * 2.3 / 0.55 * max(0, (t - 0.45) / 0.55) ** 1.3 / long
        k = 9 if t < 0.55 else 14 if t < 0.8 else 22
        along = W.unit
        w.part = "stem" if t < 0.6 else "bell"
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k + 0.5 * t
            o = x * math.cos(f) + y * math.sin(f)
            g = along(d + o * slope)
            w.plate(d * (r0 + long * t) + o * r, W.unit(o - d * slope), g, (math.tau * r / k * 0.88, 9, long / n * math.hypot(1, slope) * 0.90), HORN if i % 5 else W.BLUE)
    w.part = "lip"
    w.ring(d * (r0 + long * 1.0), d, 219, 34, 14, 26, W.BLUE, face="axis")


def suit(w):
    """The whole suit, in three layers, so that a wheel's rim lies over the next one's and neither has to be cut. One is missing."""
    P = W.fibonacci(48)
    gone = max(range(len(P)), key=lambda k: P[k] @ W.unit(SEE * 0.75 - UP * 0.25 + S * 0.60))
    level = {}
    for k, d in enumerate(P):
        if d @ FRONT > 0.955 or k == gone:
            continue
        near = sorted(range(len(P)), key=lambda q: -(P[q] @ d))[1:7]
        level[k] = min(set(range(4)) - {level.get(q) for q in near[:3 + k % 2]})
        z = W.unit(d + 0.10 * W.tangent_pair(d)[k % 2])
        wheel(w, d * (468 + 46 * level[k]), z, 150 - 6 * level[k], 0.8 * k, WHEEL, k % 3)


def horns(w):
    H = []
    for d in W.fibonacci(60):
        if d @ FRONT < 0.80 and all(d @ h < 0.70 for h in H):
            H.append(d)
    for k, d in enumerate(H):
        trumpet(w, d, 600, 310 + 200 * ((k * 0.618) % 1), k)
    return H


def whips(w):
    """Out of the bare pole: two whips to row with, and between them a spring that nobody has explained either."""
    x, y = basis(FRONT)
    for m in (-1, 1):
        P, p, d = [], FRONT * 440 + x * m * 62, W.unit(FRONT + x * m * 0.35)
        for i in range(120):
            P.append(p)
            z = W.unit(p)
            side = W.unit(x * m * 1.0 - y * 0.55 * m - z * ((x * m - y * 0.55 * m) @ z))
            far = np.linalg.norm(p)
            aim = W.unit(side + z * (1.2 if far < 760 else (930 - far) / 170) + np.cross(z, side) * 0.85 * math.sin(i / 7.5))
            d = W.unit(d + aim * 0.22)
            p = p + d * 22
        P = np.array(P)
        w.part = "whip"
        for q in range(3):                                                   # three strands laid like a rope
            Q = [P[i] + (lambda g, u: (u * math.cos(0.42 * i + q * 2.094) + np.cross(g, u) * math.sin(0.42 * i + q * 2.094)) * 25 * (1.1 - 0.7 * i / 120))(W.unit(P[i + 1] - P[i - 1]), W.tangent_pair(W.unit(P[i + 1] - P[i - 1]))[0]) for i in range(1, 119)]
            w.rod(np.array(Q), 26, 22, 34, WHIP, normal=W.unit, taper=lambda t: 1.15 - 0.6 * t, fill=0.92)
    w.part = "spring"
    Q = []
    for i in range(190):
        a, r = 0.33 * i, 58 + 10 * math.sin(i / 30)
        Q.append(FRONT * (450 + 3.3 * i) + (x * math.cos(a) + y * math.sin(a)) * r)
    w.rod(np.array(Q), 24, 20, 30, WHIP, normal=FRONT, fill=0.90)


def snow(w):
    """Wheels that have come off, on their way down to be a cliff."""
    e = setting.Empty(w, SEE, 430)
    for k, p in enumerate(e.places(44, 105, 215, high=1090)):
        z = W.unit(np.array([math.sin(2.1 * k), 0.9 * math.cos(1.3 * k), math.sin(3.7 * k + 1)]))
        R = 62 + 22 * ((k * 0.618) % 1)
        rays(w, p, z, R * 0.52, R, 15, 6, 0.42, 9, WHEEL if k % 2 else WHIP, "fallen wheel", k)
        x, y = basis(z, k)
        w.part = "fallen hub"
        w.ring(p, z, R * 0.42, 26, 8, 9, W.BLUE, face="out")
        for q in range(2):
            o = x if q else y
            w.plate(p + z * 9 * (q - 0.5), z, o, (9, 7, R * 0.72), W.BLUE)


def build(w):
    whips(w)
    horns(w)
    suit(w)
    snow(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whip", "spring", "bell", "stem", "upper shield", "hub")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(SEE * 1130 + S * 160, UP * 60, 104),
    "whips": eye(FRONT * 1080 + SEE * 420 - S * 200, FRONT * 500, 96),
    "rims": eye(W.unit(SEE + S * 0.9 - UP * 0.2) * 700, W.unit(SEE - S * 0.2 - UP * 0.3) * 520, 96),
    "back": eye(W.unit(-SEE + S * 0.4) * 1140, (0, 0, 0), 100),
}
PARTS = {"nucleus": "Shields", "membrane": "Cartwheels", "cytoplasm": ("Bolt", "layers"), "sky": "Laboratory"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Artichoke", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Charge"), ("HorseshoeCrab", "Mass"), ("Armadillo", "Space"), ("Salp", "Time"))]
HIVES = []
