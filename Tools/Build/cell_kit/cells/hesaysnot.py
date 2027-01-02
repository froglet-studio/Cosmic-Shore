"""An X-ray of a small boy's chest and stomach, with the core in the stomach where the marble is, and one or two other things.

Bone stops the rays and shows white. Metal stops them altogether. The soft parts let them through, and are drawn as hardly there.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "hesaysnot"
SEED = 1627
NAME = "He Says He Did Not"
DESCRIPTION = "He says he did not swallow anything. He has said so to his mum, and to the lady at the desk, and to the doctor, who said that is fine, just hold still a moment and breathe in. That is his ribs. That is his backbone, very good. That round thing in the middle is a marble. That is a key. Those are three coins, and the doctor would say about thirty pence. Fly in between two ribs, go down the way that everything else went, and see if you can find the front door key, because nobody can get back into the house."
ORIGIN = {
    "maker": "a boy of four, over about a week",
    "today": "he is holding his breath, as asked",
    "needs": "a cage of curved bone that light goes through and secrets do not",
}
BONE, SOFT, METAL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])


def inside(p, lo=430, hi=1130):
    return lo < np.linalg.norm(p) < hi


def strip(w, P, wide, thick, step, dom, normal=None, every=0):
    """A bone: flat plates end to end along a line, facing away from the middle of the chest unless told otherwise."""
    L = W.resample(np.array(P), step)
    for i in range(len(L) - 1):
        p = (L[i] + L[i + 1]) / 2
        if not inside(p):
            continue
        g = W.unit(L[i + 1] - L[i])
        n = normal if normal is not None else np.array([p[0], 0.15 * p[1], p[2]])
        n = W.unit(n - g * float(n @ g))
        w.plate(p, n, g, (wide, thick, step * 0.93), W.BLUE if every and i % every == every - 1 else dom)


def ribs(w):
    """Ten pairs. Each leaves the backbone going up a little, comes round the side falling, and turns up again to the front."""
    for k in range(10):
        y = 760 - 150 * k
        wide = 560 + 330 * math.sin(math.pi * min(1.0, (k + 1.6) / 8.5)) ** 0.8
        deep = 0.80 * wide
        reach = 0.90 if k < 7 else 0.78 - 0.12 * (k - 7)
        for s in (-1, 1):
            P = []
            for i in range(60):
                t = i / 59 * reach
                a = math.pi * t
                fall = -190 * math.sin(math.pi * min(1.0, t * 0.80)) + 70 * max(0.0, t - 0.7) / 0.3
                P.append(X * s * (52 + wide * math.sin(a) ** 0.85) + UP * (y + fall) + Z * (-deep * math.cos(a) * 0.98))
            w.part = "rib"
            strip(w, P, 58, 8, 62, BONE, every=0)
            w.part = "marrow"
            strip(w, [p * 1.0 + W.unit(np.array([p[0], 0, p[2]])) * 27 for p in P], 17, 9, 62, W.BLUE)


def spine(w):
    """The backbone behind, each piece with its two wings and its spike; the breastbone in front; collar bones over the top."""
    for k in range(17):
        y = 900 - 112 * k
        c = UP * y + Z * (-690 - 60 * math.sin(y / 420))
        if inside(c):
            w.part = "spine"
            w.plate(c, Z, UP, (124, 26, 78), BONE)
            w.plate(c + Z * 28, Z, UP, (84, 12, 40), W.BLUE)
            for s in (-1, 1):
                p = c + X * s * 108 - Z * 12
                if inside(p):
                    w.plate(p, W.unit(UP + X * s * 0.25), X, (30, 26, 84), BONE)
    for k in range(6):
        p = UP * (610 - 92 * k) + Z * (790 - 6 * k)
        if inside(p):
            w.part = "breast"
            w.plate(p, Z, UP, (104 - 6 * k, 9, 84), BONE)
    for s in (-1, 1):
        P = [X * s * (70 + 640 * t) + UP * (820 + 60 * math.sin(math.pi * 1.6 * t)) + Z * (560 - 420 * t) for t in np.linspace(0, 1, 30)]
        w.part = "collar"
        strip(w, P, 46, 12, 58, BONE, normal=UP)


def pipe_line():
    return [UP * y + Z * (-150 + 120 * math.sin((1090 - y) / 330)) + X * 90 * math.sin((1090 - y) / 300) for y in np.linspace(1090, 500, 40)]


def soft(w):
    """The way down, and the stomach round the core, as rings with a lot of nothing between them."""
    P = W.resample(np.array(pipe_line()), 66)
    for i in range(len(P) - 1):
        w.part = "pipe"
        w.ring(P[i], W.unit(P[i + 1] - P[i]), 104 + 10 * math.sin(i * 1.7), 11, 34, 12, SOFT if i % 3 else W.BLUE)
    ax = W.unit([0.52, -0.72, 0.30])                                         # the stomach leans, as they do
    u, v = W.tangent_pair(ax)
    for i in range(13):
        h = -500 + 84 * i
        t = (i - 6) / 6.6
        R = 575 * math.sqrt(max(0.02, 1 - t * t)) + 26 * math.sin(i * 2.1)
        n = max(8, int(math.tau * R / 70))
        for j in range(n):
            f = math.tau * j / n
            fold = 26 * math.sin(5 * f + i * 0.4)
            o = u * math.cos(f) + v * math.sin(f)
            p = ax * h + o * (R + fold)
            if o[2] > 0.30 or not inside(p, 445):
                continue
            w.part = "stomach"
            w.plate(p, o, W.unit(np.cross(ax, o)), (30, 20, 62), SOFT)


def swallowed(w):
    """What the marble has for company: a key, three coins, and a toy car that has lost a wheel."""
    c, a, b = np.array([330.0, 60.0, 480.0]), W.unit([0.55, -0.80, 0.0]), W.unit([0.80, 0.55, 0.0])
    w.part = "key"
    w.ring(c - a * 200, Z, 108, 32, 60, 36, METAL)
    w.ring(c - a * 200, Z, 64, 11, 16, 26, W.BLUE)
    for i in range(6):
        w.plate(c + a * (-78 + 62 * i), Z, a, (46, 60, 58), METAL)
    for i, m in enumerate((118, 74, 126)):
        w.plate(c + a * (150 + 48 * i) + b * (18 + m / 2), Z, b, (36, 60, m), METAL)
    for k, (c, n) in enumerate(((np.array([-420.0, -190, 420]), [0.2, 0.3, 0.9]), (np.array([-250.0, -470, 330]), [-0.3, 0.1, 0.9]), (np.array([140.0, -560, 330]), [0.4, 0.5, 0.8]))):
        n = W.unit(n)
        w.part = "coin"
        for R, wide in ((104 - 14 * k, 36), (62 - 10 * k, 30)):
            w.ring(c, n, R, 30 if R > 70 else 10, wide, 24, METAL if R > 70 else W.BLUE)
    c = np.array([-330.0, 330.0, 420.0])
    a, b = W.unit([0.94, 0.30, 0.0]), W.unit([-0.30, 0.94, 0.0])
    w.part = "car"
    for i in range(5):
        for q in (-1, 1):
            w.plate(c + a * (-128 + 64 * i) + Z * 34 * q, b, a, (60, 40, 60), METAL)
    for i in (1, 2, 3):
        w.plate(c + a * (-128 + 64 * i) + b * 58, b, a, (92, 46 if i == 2 else 32, 58), W.BLUE if i == 2 else METAL)
    for x in (-92, 92):
        w.ring(c + a * x - b * 48 + Z * 84, Z, 32, 9, 18, 16, METAL)


def build(w):
    swallowed(w)
    ribs(w)
    spine(w)
    soft(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "key", "coin", "car", "rib", "spine", "breast", "collar", "stomach", "pipe", "marrow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, 1165], [0, 20, 0], 116),
    "key": eye([640, 60, 960], [160, 0, 300], 104),
    "down": eye([120, 1090, 120], [0, 0, 60], 100, up=Z),
    "behind": eye([-560, 180, -960], [0, 40, 0], 110),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Whaleinside", "cytoplasm": ("Tomb", "layers"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "LeafSpray", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Skua", "Space", 3), ("Polliwog", "Time", 4), ("Phage", "Charge", 4))]
HIVES = []
