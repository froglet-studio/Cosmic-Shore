"""A dartboard with the core for the bull: twenty wedges in rings standing at different depths, the wires, three darts in and one still in the air with its wake.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "needdoubletop"
SEED = 2211
NAME = "And It Has Gone Very Quiet"
DESCRIPTION = "All he needs is the thin one at the top. The core is the bull, and nobody wants it, not tonight. There are twenty slices and somebody very cunning has put the small numbers on both sides of the big ones, so that if you are nearly good you do very badly indeed. Two of them are in. They are touching. They hum. The third one has left his hand, it is just there, look, it is nose down and wagging its tail, and it will be another tenth of a second. Fly along beside it. You can get between the wires, if you keep your wings in. The whole of the back room has stopped with its glasses half way up. There is a dog who has seen all this before. It was the other man's birthday. And it has gone very quiet."
ORIGIN = {
    "maker": "the bottom of a barrel, and some soldiers who were bored of the wood",
    "today": "Thursday, the Red Lion, away",
    "needs": "rings and slices round one middle, and something thin and fast that has not arrived",
}
DARK, PALE, DART = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([-0.38, 0.08, 0.92])                                              # out of the board, towards whoever throws
Y = W.unit(UP - A * float(UP @ A))
X = np.cross(Y, A)


def at(x, y, a):
    return X * x + Y * y + A * a


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def board(w):
    """The board: twenty slices, each its own height, the two thin rings standing proud, and the wire over it all."""
    rows = [(490, 0), (556, 0), (622, 1), (690, 0), (756, 0), (822, 0), (888, 0), (948, 1), (1024, 2)]
    for s in range(20):
        f0 = math.tau * s / 20 + math.pi / 2
        lift = 30 * math.sin(s * 2.4)
        for r, kind in rows:
            n = 3 if r > 600 else 2
            for j in range(n):
                f = f0 + (j - (n - 1) / 2) * math.tau / 20 / n * 0.95
                d = X * math.cos(f) + Y * math.sin(f)
                a = -40 + (54 if kind == 1 else lift if kind == 0 else -20)
                p = d * r + A * a
                if ok(p):
                    even = s % 2 == 0
                    w.part = "ring" if kind == 1 else "slice"
                    colour = (DART if even else W.BLUE) if kind == 1 else W.BLUE if kind == 2 else (DARK if even else PALE)
                    w.plate(p, A, d, (math.tau * r / 20 / n * 0.89, 30 if kind == 1 else 13, 40 if kind == 1 else 60), colour)
        f = f0 + math.tau / 40
        d = X * math.cos(f) + Y * math.sin(f)
        for i in range(8):                                                   # the wires between the slices
            p = d * (480 + 66 * i) + A * 34
            if ok(p):
                w.part = "wire"
                w.plate(p, A, d, (12, 40, 62), PALE)
    for r in (1090,):                                                        # the edge, deep, like a cheese
        for j in range(64):
            f = math.tau * j / 64
            d = X * math.cos(f) + Y * math.sin(f)
            for k in range(3):
                p = d * r + A * (-60 - 76 * k)
                if ok(p):
                    w.part = "edge"
                    w.plate(p, d, A, (math.tau * r / 64 * 0.93, 14, 71), W.BLUE if k == 0 else DARK)
    for j in range(20):                                                      # behind: the hair of the board, cut ends in tufts
        f = math.tau * (j + 0.5) / 20
        for i in range(4):
            d = X * math.cos(f) + Y * math.sin(f)
            p = d * (520 + 150 * i) - A * 190
            if ok(p):
                w.part = "back"
                w.plate(p, A, d, (62 + 26 * i, 14, 128), PALE if (i + j) % 2 else W.BLUE)


def dart(w, tip, g, size, wake=False):
    """A dart: point, a fat barrel cut with grooves, a thin shaft and four flights."""
    g = W.unit(g)
    a, b = W.tangent_pair(g)
    for i in range(3):
        p = tip - g * (24 + 48 * i) * size
        if ok(p):
            w.part = "point"
            w.plate(p, a, g, ((9 + 5 * i) * size, (9 + 5 * i) * size, 44 * size), W.BLUE)
    for i in range(6):
        c = tip - g * (170 + 44 * i) * size
        r = (24 + 11 * math.sin(math.pi * (i + 0.5) / 6)) * size
        for j in range(6):
            f = math.tau * j / 6
            d = a * math.cos(f) + b * math.sin(f)
            p = c + d * r
            if ok(p):
                w.part = "dart"
                w.plate(p, d, g, (r * 0.96, 14, 36 * size), DART if i % 2 else PALE)
    for i in range(4):
        p = tip - g * (450 + 50 * i) * size
        if ok(p):
            w.part = "dart"
            w.plate(p, a, g, (20 * size, 20 * size, 46 * size), DART)
    for k in range(4):
        d = a * math.cos(math.pi * k / 2 + 0.4) + b * math.sin(math.pi * k / 2 + 0.4)
        for i in range(3):
            for j in range(3):
                if (i, j) in ((0, 2), (2, 2)):
                    continue
                p = tip - g * (500 + 62 * i) * size + d * (44 + 56 * j) * size
                if ok(p):
                    w.part = "flight"
                    w.plate(p, np.cross(g, d), g, (52 * size, 12, 57 * size), DART)
    if wake:
        for k in range(26):
            s = 720 + 34 * k
            r = 60 + 5 * k
            f = k * 0.7
            for e in (0, math.pi):
                p = tip - g * s * size + (a * math.cos(f + e) + b * math.sin(f + e)) * r
                if ok(p):
                    w.part = "wake"
                    w.plate(p, a, g + (b * math.cos(f + e) - a * math.sin(f + e)) * 0.5, (14, 12, 52), W.BLUE)


def build(w):
    top = X * -28 + Y * 948 + A * 30
    dart(w, at(-120, 632, 44), -A * 0.93 - Y * 0.10 + X * 0.16, 1.0)
    dart(w, at(60, 626, 44), -A * 0.95 - Y * 0.06 - X * 0.20, 1.0)
    dart(w, at(560, -330, 30), -A * 0.90 - Y * 0.30 - X * 0.18, 1.0)
    dart(w, at(-330, 800, 330), -A * 0.42 + Y * 0.05 + X * 0.80, 1.05, True)
    board(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "point", "dart", "flight", "wake", "ring", "wire", "slice", "edge", "back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(160, 60, 1120), at(0, 20, 0), 114),
    "beside": eye(at(-1010, 760, 520), at(-60, 640, 60), 100),
    "slices": eye(at(860, -330, 480), at(260, -60, 0), 106),
    "back": eye(at(-200, 200, -1080), at(0, 0, 0), 110),
}
PARTS = {"nucleus": "Knifewheel", "membrane": "Departmentstore", "cytoplasm": ("Filament", "disc"), "sky": "Window"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 4), ("Hedgehog", "Mass", 2), ("Firefly", "Charge", 4), ("Hare", "Time", 3))]
HIVES = []
