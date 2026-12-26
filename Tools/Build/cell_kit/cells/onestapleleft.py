"""The inside of a stapler: a long row of square arches with the core half way along, a spring shoving from behind, and the last one through the paper.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onestapleleft"
SEED = 2017
NAME = "Who Used the Last One"
DESCRIPTION = "There were two hundred of them, all in one stick, all looking the same way. The core is in the queue. There is a spring at the back, and it is leaning on everybody, and it has never once said sorry. Fly down the row from the spring end. It is all legs. It is like going under a very long table. And at the front is a big flat blade that comes down with a bang, and there is one fewer. Look, that is him out there now. He has gone in at the top and come out at the bottom and put his toes together, and he is going to hold those two bits of paper for forty years. It is a tax return. You can hear the next person coming. They are going to press it and nothing will happen, and then they will press it harder."
ORIGIN = {
    "maker": "an office",
    "today": "somebody put it back empty, and everybody knows who",
    "needs": "a road under arches with something pushing from behind, and a drop at the end of it",
}
WIRE, PAPER, WORKS = W.TEAMS
X = W.unit([-0.80, -0.12, 0.59])                                             # the way the staples are shoved
Y = W.unit(np.array([0.05, 1.0, 0.12]) - X * float(np.array([0.05, 1.0, 0.12]) @ X))
Z = np.cross(X, Y)
if Z[2] < 0:
    Z = -Z
UP = np.array([0.0, 1.0, 0.0])


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def bar(w, a, b, size, normal, colour, part, step=70.0):
    n = max(1, int(round(np.linalg.norm(b - a) / step)))
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n
        if ok(p):
            w.part = part
            w.plate(p, normal, b - a, (size[0], size[1], np.linalg.norm(b - a) / n * 0.94), colour)


def arch(w, x, y0, colour, wide=470.0, tall=880.0, fold=0.0):
    """One staple: a flat crown and two legs, or, once it has been used, two toes as well."""
    top = y0 + tall / 2
    bar(w, at(x, top, -wide), at(x, top, wide), (34, 34), Y, colour, "staple")
    for s in (-1, 1):
        bar(w, at(x, top - 22, s * wide), at(x, top - tall, s * wide), (34, 34), Z, colour, "staple")
        if fold:
            bar(w, at(x, top - tall - 20, s * wide), at(x, top - tall + 25, s * (wide - fold)), (34, 34), Y, colour, "staple")


def spring(w):
    """The pusher at the back of the queue: a square plate, and a coil behind it."""
    x0 = -640.0
    for i in range(-4, 5):
        for j in range(-4, 5):
            p = at(x0, j * 84.0, i * 84.0)
            if ok(p) and not (abs(i) < 2 and abs(j) < 2):
                w.part = "pusher"
                w.plate(p, X, Y, (79, 18, 79), W.BLUE if max(abs(i), abs(j)) == 4 else WORKS)
    a = 0.0
    while a < math.tau * 5.4:
        x = x0 - 46 - a * 12.5
        p = at(x, 215 * math.cos(a), 215 * math.sin(a))
        g = Z * math.cos(a) - Y * math.sin(a) - X * 0.058
        if ok(p):
            w.part = "spring"
            w.plate(p, Y * math.cos(a) + Z * math.sin(a), g, (30, 30, 66), WORKS)
        a += 72 / 215


def blade(w):
    """The blade that comes down at the front, half way, with a cutting edge."""
    x = 640.0
    for i in range(-5, 6):
        for j in range(0, 9):
            p = at(x, 190 + j * 84.0, i * 88.0)
            if ok(p):
                w.part = "blade"
                w.plate(p, X, Y, (83, 20, 79), W.BLUE if j == 0 else WORKS)


def paper(w):
    """Two sheets, a little apart and not quite square, one corner turned up, with the used staple through them, and lines of small print."""
    for q in range(2):
        t = 0.10 * q + 0.05
        for i in range(-7, 8):
            for j in range(-10, 11):
                u, v = i * 76.0, j * 76.0
                x, z = 640 + u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)
                lift = 0.0011 * max(0.0, u + v * 0.6 - 260) ** 2 + 24 * math.sin(v / 260)
                p = at(x, -560 - 74 * q + lift, z)
                n = W.unit(Y - X * 0.0022 * max(0.0, u + v * 0.6 - 260) * 0.8)
                if ok(p):
                    w.part = "paper"
                    w.plate(p, n, Z, (72, 9, 72), W.BLUE if (i % 3 == 0 and abs(j) < 8 and j != 5) and q == 0 else PAPER)


def tray(w):
    """The channel they slide in: two rails with teeth of light between them, and a few ribs of the lid overhead."""
    for s in (-1, 1):
        for k in range(26):
            x = -900 + 58 * k
            p = at(x, -470, s * 560)
            if ok(p) and x < 600:
                w.part = "tray"
                w.plate(p, Y, X, (96, 15, 54), W.BLUE if k % 4 == 0 else WORKS)
                if k % 2 == 0:
                    w.plate(at(x, -400, s * 610), Z, X, (104, 13, 54), WORKS)
    for x in (-420.0, -120.0, 180.0):
        for i in range(17):
            f = math.pi * (i + 0.5) / 17
            p = at(x, 520 + 240 * math.sin(f), 640 * math.cos(f))
            if ok(p):
                w.part = "lid"
                w.plate(p, Y * math.sin(f) + Z * math.cos(f), X, (100, 14, 74), PAPER if i % 4 else W.BLUE)


def build(w):
    for k in range(13):
        arch(w, -560 + 90 * k, 0.0, W.BLUE if k % 4 == 3 else WIRE)
    arch(w, 720.0, -430.0, WIRE, 300.0, 330.0, 190.0)
    spring(w)
    blade(w)
    paper(w)
    tray(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "staple", "spring", "blade", "pusher", "lid", "tray", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "row": eye(at(-560, 60, 300), at(700, -100, -60), 104),
    "used": eye(at(1060, -120, 380), at(500, -320, -60), 106),
    "whole": eye(at(420, 330, 1010), at(0, -60, 0), 112),
    "spring": eye(at(-940, 420, 430), at(-100, -20, 0), 106),
}
PARTS = {"nucleus": "Shattered", "membrane": "Strata", "cytoplasm": ("Splinter", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 3), ("Dragonfly", "Time", 4), ("Porcupine", "Charge", 2), ("Moth", "Space", 4))]
HIVES = []
