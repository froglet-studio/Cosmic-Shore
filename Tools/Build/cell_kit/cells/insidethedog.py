"""The electric motor out of a toy dog: three coils of copper wire on a shaft, with the core for the shaft, spinning between two magnets.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "insidethedog"
SEED = 1973
NAME = "It Walks, It Yaps, It Falls Over"
DESCRIPTION = "It takes four steps, and yaps twice, and turns upside down, and lands on its feet, and somebody aged three has been laughing at it since breakfast. This is what does it. The core is the middle of the shaft. There are three coils of copper wire on it and two magnets that never touch it, and it is all pulling and pushing and always just about to arrive. Every time it gets there somebody swaps it round. Those are the two little brushes at the end, with sparks coming off. Go in between a coil and a magnet and fly the way it turns. Four steps. Yap, yap. Over it goes. There were batteries in the box. That was a mistake."
ORIGIN = {
    "maker": "a dog with a zip in it",
    "today": "it is ten past eight in the morning on the twenty-fifth",
    "needs": "a road that goes round for ever and is always about to get there",
}
IRON, MAGNET, COPPER = W.TEAMS
AX = W.unit([0.52, 0.18, 0.83])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
POLES = [math.radians(90 + 120 * k + 14) for k in range(3)]


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=448, hi=1130):
    return lo < np.linalg.norm(p) < hi


def coils(w):
    """On each of the three arms, five layers of wire: rounded oblongs lying one on the next, each turn a separate strand."""
    for a in POLES:
        o, g = at(a, 1.0), at(a + math.pi / 2, 1.0)
        for i in range(8):
            r = 488 + 27 * i
            for q in range(2):
                X, Z = 176 + 30 * q + 5 * i, 268 + 30 * q
                P = []
                for f in np.linspace(0, math.tau, 121):
                    c, s = math.cos(f), math.sin(f)
                    P.append(o * r + g * X * math.copysign(abs(c) ** 0.45, c) + AX * Z * math.copysign(abs(s) ** 0.45, s))
                P = np.array(P)
                ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
                n = 20
                for k in range(n):
                    p0, p1 = (np.array([np.interp((k + e) / n * ln[-1], ln, P[:, x]) for x in range(3)]) for e in (0, 1))
                    p, d = (p0 + p1) / 2, p1 - p0
                    if ok(p):
                        gg = W.unit(d)
                        w.part = "coil"
                        w.plate(p, W.unit(np.cross(gg, o)), gg, (21, 15, np.linalg.norm(d) * 0.94), W.BLUE if (i + q) % 5 == 4 else COPPER)


def armature(w):
    """The iron: a wide curved shoe on the end of every arm, made of thin sheets one behind another."""
    for a in POLES:
        for i in range(-5, 6):
            for j in range(-4, 5):
                b = a + i * 0.088
                p = at(b, 748, j * 72.0)
                if ok(p):
                    w.part = "shoe"
                    w.plate(p, at(b, 1.0), np.cross(AX, at(b, 1.0)), (62, 24, 61), W.BLUE if j % 4 == 2 else IRON)
    for h in (430, 505, 580, 655, 730, 805, 880, -430, -505, -580, -655, -730, -805):      # the shaft, both ways
        for e in range(8):
            f = math.tau * e / 8
            p = at(f, 58 if abs(h) < 700 or h < 0 else 44, h)
            if ok(p):
                w.part = "shaft"
                w.plate(p, at(f, 1.0), AX, (42, 11, 70), IRON)


def magnets(w):
    """Two curved magnets, thick, one each side, in a thin tin can with a long window in it."""
    for s, colour in ((0.10, MAGNET), (0.10 + math.pi, MAGNET)):
        for i in range(-7, 8):
            for j in range(-5, 6):
                a = s + i * 0.092
                for q, r in enumerate((842, 902)):
                    if q == 0 and abs(i) > 6:
                        continue
                    p = at(a, r, j * 77.0)
                    if ok(p) and not (q and abs(i) < 7 and abs(j) < 5 and (i + j) % 2):
                        w.part = "magnet"
                        w.plate(p, at(a, 1.0), AX, (r * 0.092 * 0.92, 18, 72), W.BLUE if q == 0 and (j == 0) else colour)
    for k in range(9):                                                       # its pull, drawn as lines from one to the other
        h = -340 + 85 * k
        for side in (1, -1):
            last = None
            for t in np.linspace(0, 1, 15):
                a = 0.10 + side * (0.72 + (math.pi - 1.44) * t)
                r = 905 + 120 * math.sin(math.pi * t)
                q = at(a, r, h)
                if last is not None:
                    p, d = (q + last) / 2, q - last
                    if ok(p) and k % 2 == 0:
                        w.part = "pull"
                        g = W.unit(d)
                        w.plate(p, W.unit(p - AX * float(p @ AX)), g, (13, 7, np.linalg.norm(d) * 0.72), W.BLUE)
                last = q


def brushes(w):
    """The end that swaps it over: a small drum in three pieces, two copper springs leaning on it, and sparks."""
    rng = np.random.default_rng(SEED)
    for k in range(3):
        for i in range(5):
            for j in range(2):
                a = POLES[k] + (i - 2) * 0.36
                p = at(a, 128, 600 + 70 * j)
                if ok(p):
                    w.part = "drum"
                    w.plate(p, at(a, 1.0), AX, (42, 16, 66), COPPER)
    for s in (-1, 1):
        for i in range(10):
            t = i / 9
            p = S * s * (158 + 26 * math.sin(math.pi * t)) + T * (-190 + 400 * t) + AX * 640
            if ok(p):
                w.part = "brush"
                w.plate(p, S, T, (74, 12, 42), COPPER if i % 4 else W.BLUE)
        for k in range(34):
            d = W.unit(S * s * 0.7 + T * 0.9 + rng.normal(size=3) * 0.55)
            p = S * s * 160 + T * 40 + AX * 640 + d * rng.uniform(40, 260)
            if ok(p):
                z = rng.uniform(26, 58)
                w.part = "spark"
                w.plate(p, W.tangent_pair(d)[0], d, (9, 9, z), COPPER if k % 2 else W.BLUE)
    for s, colour in ((-1, MAGNET), (1, IRON)):                              # the two wires, off to the batteries
        last = None
        for t in np.linspace(0, 1, 30):
            q = S * s * (190 + 330 * t + 60 * math.sin(5 * t)) + T * (-190 - 560 * t + 50 * math.sin(7 * t)) + AX * (660 - 260 * t)
            if last is not None:
                p, d = (q + last) / 2, q - last
                g = W.unit(d)
                for e in range(4):
                    u, v = W.tangent_pair(g)
                    o = u * math.cos(math.tau * e / 4) + v * math.sin(math.tau * e / 4)
                    if ok(p + o * 15):
                        w.part = "lead"
                        w.plate(p + o * 15, o, g, (22, 7, np.linalg.norm(d) * 0.94), colour)
            last = q


def build(w):
    coils(w)
    brushes(w)
    armature(w)
    magnets(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coil", "drum", "brush", "shoe", "shaft", "magnet", "spark", "lead", "pull")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 960 - S * 480 + UP * 240, UP * 0, 116),
    "brushes": eye(AX * 1020 + S * 380 + T * 60, AX * 560, 100),
    "gap": eye(at(1.3, 860, 620), at(0.9, 600, 0), 106),
    "back": eye(-AX * 980 + S * 420 + UP * 260, UP * 0, 114),
}
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Robot", "cytoplasm": ("Bone", "layers"), "sky": "Attic"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Grasshopper", "Time", 4), ("Hummingbird", "Space", 3), ("Weevil", "Charge", 4))]
HIVES = []
