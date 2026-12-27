"""The end of a ballpoint pen, writing: the core is the ball. Ink comes down five channels behind it, and paper goes past below.

The ball does not let ink out. It rolls, and carries it round: wet side to the paper, dry side back to the ink.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "runningout"
SEED = 1637
NAME = "Has Anyone Got a Pen"
DESCRIPTION = "It was going so well. It has been in a coat pocket, a car door and the bottom of a bag, it has been chewed, and it has written two miles of shopping lists and one letter that mattered. The core is the ball. It is held in a brass cup and it has never once stopped rolling, and every turn it takes a little ink down with it and leaves it on the page. Come up one of the channels, over the ball and out along the line that it has just written. There is about a word and a half left."
ORIGIN = {
    "maker": "a brass works, and whoever borrowed it",
    "today": "it is in the middle of a word",
    "needs": "a ball that carries what it is sitting in to what it is touching",
}
BRASS, INK, PAPER = W.TEAMS
A = W.unit([0.42, 0.88, 0.22])                                               # up the pen
DOWN = np.array([0.0, -1.0, 0.0])
S = W.unit(np.cross(A, [0.0, 0.0, 1.0]))
T = np.cross(S, A)
FRONT = np.array([0.0, 0.0, 1.0])


def turn(a):
    return S * math.cos(a) + T * math.sin(a)


def cup(w):
    """The brass: a lip turned in under the ball's widest place, then a cone that opens up the pen. The near third is cut away."""
    prof = [(-150, 520), (-80, 545), (0, 560), (80, 600), (165, 650), (255, 700), (345, 745), (435, 780), (525, 800), (615, 806), (705, 806), (795, 790)]
    for i in range(len(prof) - 1):
        (h0, r0), (h1, r1) = prof[i], prof[i + 1]
        h, r = (h0 + h1) / 2, (r0 + r1) / 2
        g = W.unit(np.array([h1 - h0, r1 - r0], float))
        m = int(math.tau * r / 84)
        for j in range(m):
            o = turn(math.tau * (j + 0.5 * (i % 2)) / m)
            if float(o @ FRONT) > 0.60 + 0.08 * math.sin(i * 1.4):
                continue
            p = A * h + o * r
            if 450 < np.linalg.norm(p) < 1130:
                al = A * g[0] + o * g[1]
                w.part = "lip" if i < 2 else "cup"
                w.plate(p, np.cross(al, np.cross(A, o)), al, (76, 34 if i < 2 else 16, math.hypot(h1 - h0, r1 - r0) * 0.92), W.BLUE if i in (2, 6, 9) else BRASS)


def channels(w):
    """Five grooves cut in the seat so that the ink can get by, each a half pipe with ink running down it."""
    rng = np.random.default_rng(SEED)
    for k in range(5):
        a = math.tau * k / 5 + 0.95
        o = turn(a)
        if float(o @ FRONT) > 0.75:
            continue
        for i in range(9):
            h = 250 + 74 * i
            c = A * h + o * (470 - 14 * i)
            if not 450 < np.linalg.norm(c) < 1110:
                continue
            for q in range(7):
                f = math.pi * (q - 3) / 5.2
                x = o * math.cos(f) + np.cross(A, o) * math.sin(f)
                w.part = "groove"
                w.plate(c + x * 118, x, A, (62, 10, 66), W.BLUE if q % 3 else BRASS)
        for s in range(3):                                                   # the ink itself, twisting as it goes
            P = [A * (930 - 700 * t) + o * (400 + 60 * t) + (o * math.cos(5 * t + s * 2.1) + np.cross(A, o) * math.sin(5 * t + s * 2.1)) * 52 for t in np.linspace(0, 1, 40)]
            P = W.resample(np.array(P), 54)
            for i in range(len(P) - 1):
                p = (P[i] + P[i + 1]) / 2
                if 455 < np.linalg.norm(p) < 1110 and rng.random() < 0.94:
                    g = W.unit(P[i + 1] - P[i])
                    n = W.unit(o - g * float(o @ g))
                    w.part = "ink"
                    w.plate(p, n, g, (40, 24, 50), INK)


def film(w):
    """What the ball is carrying: thick beads on the side coming down, a few dry flecks on the side going back."""
    roll = np.array([0.0, 0.0, 1.0])
    for i in range(34):
        a = math.tau * i / 34
        d = np.array([math.cos(a), math.sin(a), 0.0])
        wet = d[0] > -0.15
        for q in range(-3, 4):
            if not wet and (i + q) % 3:
                continue
            f = q * 0.17
            x = d * math.cos(f) + roll * math.sin(f)
            w.part = "film"
            w.plate(x * 452, x, np.cross(roll, d), (62, 20 if wet else 8, 70), INK if wet else W.BLUE)


def page(w):
    """Paper from very close is not flat. It is a felt of flat fibres, and the ink has gone down between them."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(120):
        x, z = rng.uniform(-900, 900), rng.uniform(-800, 860)
        if math.hypot(x, z) > 980:
            continue
        a = rng.uniform(0, math.pi)
        y = -600 - 26 * (k % 5)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        side = np.array([-d[2], 0.0, d[0]])
        ln, bend = rng.uniform(260, 620), rng.uniform(-90, 90)
        P = [np.array([x, y, z]) + d * ln * t + side * bend * (1 - 4 * t * t) + np.array([0, 16 * math.sin(6 * t + k), 0]) for t in np.linspace(-0.5, 0.5, 14)]
        L = W.resample(np.array(P), 72)
        for i in range(len(L) - 1):
            p = (L[i] + L[i + 1]) / 2
            if 480 < np.linalg.norm(p) < 1140:
                line = abs(p[2] + 60 * math.sin(p[0] / 170)) < 120 and p[0] < 60     # the line it has written
                w.part = "wet" if line else "fibre"
                w.plate(p, -DOWN, W.unit(L[i + 1] - L[i]), (44, 12, 68), INK if line else (PAPER if k % 3 else W.BLUE))


def build(w):
    film(w)
    page(w)
    cup(w)
    channels(w)
    rng = np.random.default_rng(SEED + 2)
    for k in range(20):                                                      # a wet trail of beads standing on the line
        x = -60 - 46 * k
        p = np.array([x, -556 + 10 * math.sin(k), -60 * math.sin(x / 170) + rng.uniform(-60, 60)])
        if np.linalg.norm(p) < 1120:
            w.part = "bead"
            w.plate(p, -DOWN, W.X if hasattr(W, "X") else S, (48, 26, 48), INK)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "film", "ink", "lip", "cup", "wet", "bead", "fibre", "groove")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 1, 0)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, -60, 1160], [30, 20, 0], 114),
    "line": eye([-1040, -330, 340], [0, -260, 0], 104),
    "channel": eye(A * 1010 + FRONT * 260, [0, 0, 0], 100, S),
    "page": eye([760, -420, 720], [-100, -200, 0], 104),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Marblerun", "cytoplasm": ("Scriptorium", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Honesty", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cuttlefish", "Space", 3), ("Silverfish", "Time", 4), ("Midge", "Charge", 5), ("Platypus", "Mass", 1))]
HIVES = []
