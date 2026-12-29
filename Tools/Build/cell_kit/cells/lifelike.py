"""A game with no players, drawn with its whole history standing up.

There is a board of squares, and each one is alive or it is not. One with two or three live neighbours goes on living; an empty one with exactly three
comes alive; everything else dies or stays empty. Nothing more is ever said to it. Here each turn is laid on top of the last, so that a thing which
only blinks is a ladder, a thing which walks is a staircase, and what happens by accident is a ruin.
"""
import math

import numpy as np

import land
import world as W

KEY = "lifelike"
SEED = 1193
NAME = "Two or Three Neighbours"
DESCRIPTION = "Towers that nobody designed. Every floor follows from the one below by three small rules, so that things which blink make ladders and things which walk make stairs. Find the one that builds others, and follow what it lets go of."
ORIGIN = {
    "maker": "a flat colony that keeps every generation it has ever had",
    "today": "colonies grow by one rule and forget how they looked (/fauna-ladder)",
    "needs": "bodies kept in the order they were lived in",
}
H = W.frame([0.38, 0.47, 0.80], [0.9, -0.4, 0.1])
G0 = 456.0
CELL, RISE = 17.0, 19.0
SEEDS = {
    "pulsar": ["..OOO...OOO..", ".............", "O....O.O....O", "O....O.O....O", "O....O.O....O", "..OOO...OOO..", ".............", "..OOO...OOO..", "O....O.O....O", "O....O.O....O", "O....O.O....O", ".............", "..OOO...OOO.."],
    "galaxy": ["OOOOOO.OO", "OOOOOO.OO", ".......OO", "OO.....OO", "OO.....OO", "OO.....OO", "OO.......", "OO.OOOOOO", "OO.OOOOOO"],
    "ten": ["..O....O..", "OO.OOOO.OO", "..O....O.."],
    "gun": ["........................O...........", "......................O.O...........", "............OO......OO............OO", "...........O...O....OO............OO", "OO........O.....O...OO..............",
            "OO........O...O.OO....O.O...........", "..........O.....O.......O...........", "...........O...O....................", "............OO......................"],
    "accident": [".OO", "OO.", ".O."],
    "walkers": [".O.........O.", "..O.......O..", "OOO.......OOO", ".............", ".............", ".............", ".............", ".............", ".............", "OOO.......OOO", "..O.......O..", ".O.........O."],
    "ship": [".O..O", "O....", "O...O", "OOOO.", ".....", ".....", ".....", ".....", "OOOO.", "O...O", "O....", ".O..O"],
    "small": ["OOO....OO..", ".......OO..", ".........OO", ".........OO", "...........", ".OOO....O..", "OOO....O.O.", ".......O.O.", "........O.."],
}
ORDER = ("gun", "pulsar", "accident", "galaxy", "walkers", "ten", "ship", "small", "pulsar", "accident")
TURNS = {"gun": 25, "accident": 27, "pulsar": 22, "small": 13, "galaxy": 25, "ten": 27, "walkers": 26, "ship": 25}
SPOTS = [W.unit(H @ d) for d in W.fibonacci(10)]


def history(name):
    rows = SEEDS[name]
    pad = 24
    h, n = len(rows), len(rows[0])
    A = np.zeros((h + 2 * pad, n + 2 * pad), int)
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            A[pad + i, pad + j] = c == "O"
    out = [A]
    for _ in range(TURNS[name] - 1):
        N = sum(np.roll(np.roll(A, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
        A = ((N == 3) | ((N == 2) & (A == 1))).astype(int)
        out.append(A)
    return np.array(out), (pad + (h - 1) / 2, pad + (n - 1) / 2)


PAST = {n: history(n) for n in SEEDS}


def tower(w, k):
    """Each square that lived is a post as long as its life: one colour where it was born, one where it died, pale between."""
    name = ORDER[k]
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.6 * k + 0.3
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    born, died = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    A, (ci, cj) = PAST[name]
    T = len(A)
    at = lambda i, j, h: d * (G0 + 22 + h * RISE) + x * (j - cj) * CELL + y * (i - ci) * CELL
    for i, j in np.argwhere(A.any(0)):
        t0 = None
        for h in range(T + 1):
            live = h < T and A[h, i, j]
            if live and t0 is None:
                t0 = h
            elif not live and t0 is not None:
                n = h - t0
                parts = [(t0, 1, born)] if n == 1 else [(t0, 1, born), (h - 1, 1, died)]
                z = t0 + 1
                while z < h - 1:                                 # the long middles, three turns to a post
                    m = min(3, h - 1 - z)
                    parts.append((z, m, W.BLUE))
                    z += m
                for z, m, colour in parts:
                    w.part = "life"
                    p = at(i, j, z + (m - 1) / 2)
                    if G0 + 10 < np.linalg.norm(p) < 1125:
                        w.plate(p, x, d, (CELL * 0.86, CELL * 0.86, RISE * m * 0.91), colour)
                t0 = None
    w.part = "board"                                             # the empty board it all began on
    for i in range(-7, 8):
        for z, u in ((x, y), (y, x)):
            if i % 7 == 0:
                w.plate(d * (G0 + 6) + z * i * CELL * 1.15, d, u, (3, 4, CELL * 16), W.BLUE)
    w.sow(d * (G0 + 6) + x * 178, d, (W.CLIMB, W.BED, W.WATER)[k % 3])


def loose(w):
    """Walkers on their own, far from any board, each caught at four moments of its one step."""
    shapes = [[(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)], [(1, 0), (1, 2), (2, 1), (2, 2), (3, 1)], [(1, 2), (2, 0), (2, 2), (3, 1), (3, 2)], [(1, 0), (2, 1), (2, 2), (3, 0), (3, 1)]]
    n = 0
    for m, d in enumerate(W.fibonacci(54) @ H.T):
        c = d * (700 + 340 * ((m * 0.618) % 1.0))
        if any(math.acos(max(-1, min(1, d @ s))) * np.linalg.norm(c) < (330 if ORDER[k] == "gun" else 245) for k, s in enumerate(SPOTS)) and np.linalg.norm(c) < 1010:
            continue
        a, b = W.tangent_pair(d)
        x = a * math.cos(2.4 * m) + b * math.sin(2.4 * m)
        y = np.cross(d, x)
        for h in range(8):
            for i, j in shapes[h % 4]:
                w.part = "walker"
                q = h // 4
                w.plate(c + d * (h - 3.5) * 15 + x * (j + q - 1.5) * 15 + y * (i + q - 1.5) * 15, x, d, (12.5, 12.5, 12.5), W.TEAMS[(m + (h > 3)) % 3] if (i + j) % 2 else W.BLUE)
        n += 1


def ground(w):
    """The same idea with one row of squares instead of a board, let run from one end of the world to the other."""
    n, rows = 88, 49
    line = np.zeros(n, int)
    line[n // 2] = 1
    for r in range(rows):
        la = 1.30 - 2.60 * (r + 0.5) / rows
        for i in range(n):
            if math.cos(la) < 0.55 and i % 2 or math.cos(la) < 0.33 and i % 4:
                continue
            m = 1 if math.cos(la) >= 0.55 else 2 if math.cos(la) >= 0.33 else 4
            e = math.tau * (i + m / 2) / n
            if not line[i] and (i + r) % 2 and m == 1:
                continue
            d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            wide = math.tau * G0 * math.cos(la) * m / n
            w.part = "row"
            w.plate(d * (G0 - (8 if line[i] else 14)), d, t, (2.60 * G0 / rows * 0.90, 12 if line[i] else 5, wide * 0.88), W.TEAMS[r * 3 // rows] if line[i] else W.BLUE)
        line = np.roll(line, 1) ^ (line | np.roll(line, -1))
    for z in (1, -1):
        for j, r in enumerate((26, 62, 98)):
            for i in range(5 + 6 * j):
                e = math.tau * i / (5 + 6 * j)
                p = H[:, 2] * z * G0 + (H[:, 0] * math.cos(e) + H[:, 1] * math.sin(e)) * r
                w.plate(W.unit(p) * (G0 - 14), W.unit(p), np.cross(W.unit(p), H[:, 2] * z + 1e-9), (31, 5, math.tau * r / (5 + 6 * j) * 0.88), W.BLUE)
    for i, d in enumerate(W.fibonacci(44) @ H.T):
        w.sow(d * (G0 - 2), d, (W.BED, W.CLIMB, W.WATER)[i % 3])


def build(w):
    for k in range(10):
        tower(w, k)
    loose(w)
    ground(w)
    land.first(w, "life", "walker", "row", "board")


def by(k, side, out, up, aim=250.0, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.6 * k + 0.3
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    c = d * (G0 + aim)
    return {"pos": (c + x * side + y * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "gun": by(0, 90, 560, 60),
    "pulsar": by(1, 260, 330, 80),
    "accident": by(2, -300, 300, 40),
    "stairs": by(4, 330, 330, 20),
    "ship": by(6, 330, -300, 40),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Germs", "cytoplasm": ("Twouponeacross", "streams"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Firefly", "Charge", 7), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
