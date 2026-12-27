"""A tuba: one pipe that begins no wider than a finger and goes round the core, and round again, getting fatter, through four valves, and opens at the top in a bell as wide as a door.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "ownseat"
SEED = 2243
NAME = "It Has Its Own Seat on the Bus"
DESCRIPTION = "Oom. Wait for it. Pah. No, that is somebody else, you only do the oom. The core sits in the middle of sixteen feet of pipe, with its cheeks out. It goes in at a cup no bigger than an egg, and round, and down through the four pistons where it can be sent the long way if the tune wants to go lower, and round again, and it gets wider all the time, so slowly that you never see it, until it is a room, and then it opens, and it is the whole sky. Fly in at the big end, against the wind, and see how far you get. Nobody chose it. All the trumpets had gone, and he was tall. He is thirty-four now and he carries it up the stairs himself. It has its own seat on the bus. And when it stops, everyone suddenly notices that there was a floor."
ORIGIN = {
    "maker": "two men from Prussia, with a great deal of brass and a bandstand to fill",
    "today": "the slow one, bar forty, and here it comes",
    "needs": "a pipe that keeps on getting wider, wound up small enough to be hugged",
}
BRASS, VALVE, BELL = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
F = W.unit([0.30, 0.02, 0.95])                                               # towards the one who looks
Y = W.unit(UP * 0.97 + np.cross(UP, F) * 0.24)                               # it leans on a shoulder
Y = W.unit(Y - F * float(Y @ F))
X = np.cross(Y, F)


def at(x, y, z):
    return X * x + Y * y + F * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def smooth(pts, n):
    """A round line through the points, evenly spaced."""
    P = np.array(pts, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, 30, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    out = np.array(out + [P[-1]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    s = np.linspace(0, L[-1], n)
    return np.stack([np.interp(s, L, out[:, k]) for k in range(3)], axis=1), L[-1]


def pipe(w, pts, r0, r1, part, colour, ring=9, step=70, wide=False):
    _, long = smooth(pts, 3)
    P, _ = smooth(pts, int(long / step) + 1)
    a = None
    for i in range(len(P) - 1):
        p, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        a = W.tangent_pair(g)[0] if a is None else W.unit(a - g * float(a @ g))
        b = np.cross(g, a)
        t = i / max(1, len(P) - 2)
        r = r0 + (r1 - r0) * t
        m = max(5, int(math.tau * r / 66))
        band = i % ring == ring - 1
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            c = p + d * (r + (7 if band else 0))
            if ok(c):
                w.part = part
                w.plate(c, d, g, (math.tau * r / m * 0.92, 27 if colour == VALVE else 6.5, step * 0.92), W.BLUE if band else colour)


def oval(rx, ry, z0, z1, f0, f1, n):
    return [at(rx * math.cos(f) , ry * math.sin(f), z0 + (z1 - z0) * i / (n - 1)) for i, f in enumerate(np.linspace(f0, f1, n))]


def horn(w):
    # the small end: the cup, and the lead pipe going in
    lead = [at(-330, 330, 960), at(-250, 250, 800), at(-120, 190, 690), at(60, 60, 620), at(170, -130, 600)]
    pipe(w, lead, 30, 34, "lead", BRASS, 5)
    cup = W.unit(lead[0] - lead[1])
    a, b = W.tangent_pair(cup)
    for i, r in enumerate((40, 62, 84)):
        for j in range(8):
            f = math.tau * j / 8
            d = a * math.cos(f) + b * math.sin(f)
            p = lead[0] + cup * (30 + 40 * i) + d * r
            if ok(p):
                w.part = "cup"
                w.plate(p, d - cup * 0.5, cup + d * 0.5, (r * 0.72, 15, 40), W.BLUE if i == 2 else BRASS)
    # the four pistons, with their loops, low in front
    for k in range(4):
        x = 200 - 118 * k
        for i in range(6):
            for j in range(6):
                f = math.tau * j / 6
                d = X * math.cos(f) + F * math.sin(f)
                p = at(x, -190 - 66 * i + 18 * (k % 2), 640) + d * 46
                if ok(p):
                    w.part = "valve"
                    w.plate(p, d, Y, (45, 19, 60), W.BLUE if i in (0, 5) else VALVE)
        press = (0, 74, 0, 40)[k]
        for i in range(3):
            p = at(x, -120 + 40 * i - press + 18 * (k % 2), 640)
            if ok(p):
                w.part = "key"
                w.plate(p, Y, X, (18, 36, 18) if i < 2 else (78, 18, 78), W.BLUE if i == 2 else VALVE)
        deep = 170 + 46 * k
        loop = [at(x, -330, 700), at(x - 10, -330 - deep * 0.4, 790), at(x - 14, -330 - deep, 780), at(x - 10, -400 - deep, 690), at(x, -470, 640)]
        pipe(w, loop, 26, 26, "slide", VALVE, 4, 52)
    # the long way round, twice, getting wider
    big = oval(560, 640, 500, 330, -1.1, math.tau - 1.4, 12) + oval(690, 760, 200, -170, math.tau - 1.0, 2 * math.tau - 1.75, 13)
    pipe(w, big, 42, 128, "pipe", BRASS, 8)
    # the last of it, up the side, and out
    up = [big[-1], at(230, -700, -330), at(500, -430, -390), at(520, -60, -380), at(420, 260, -330), at(330, 470, -270)]
    pipe(w, up, 130, 176, "bow", BRASS, 7)
    c0, g = at(330, 470, -270), W.unit(at(330, 470, -270) - at(430, 230, -335))
    a, b = W.tangent_pair(g)
    for i in range(9):
        t = i / 8
        r = 180 + 40 * t + 260 * t ** 3.2
        c = c0 + g * (48 + 300 * t ** 0.9)
        slope = (40 + 832 * t ** 2.2) / 290
        m = int(math.tau * r / 72)
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = a * math.cos(f) + b * math.sin(f)
            p = c + d * r
            if ok(p, 446, 1160):
                w.part = "bell"
                w.plate(p, d - g * slope, g + d * slope, (math.tau * r / m * 0.92, 13, 62), W.BLUE if i == 8 or (i > 3 and j % 6 == 0) else BELL)


def notes(w):
    """The sound: slow wide rings going up out of the bell, and the bandstand's boards below."""
    c0 = at(330, 470, -270)
    for k in range(3):
        c = at(150 - 210 * k, 760 - 130 * k, 60 + 260 * k)
        g = W.unit(at(-0.55, 0.45, 0.75))
        a, b = W.tangent_pair(g)
        r = 150 + 60 * k
        n = int(math.tau * r / 60)
        for j in range(n):
            f = math.tau * j / n
            d = a * math.cos(f) + b * math.sin(f)
            p = c + d * r
            if ok(p, 640) and j % 5:
                w.part = "sound"
                w.plate(p, g, np.cross(g, d), (24, 13, 54), BELL)
    for i in range(-9, 10):
        for j in range(-6, 7):
            p = np.array([i * 76.0, -900 - 26 * math.cos(j * 0.4), j * 122.0 + (61 if i % 2 else 0)])
            if ok(p, 700):
                w.part = "board"
                w.plate(p, UP, [0, 0, 1], (70, 13, 116), W.BLUE if i % 3 == 0 else BELL)


def build(w):
    horn(w)
    notes(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cup", "lead", "key", "valve", "bell", "bow", "pipe", "slide", "sound", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-420, 60, -1040), at(60, 20, 0), 112),
    "front": eye(at(120, 40, 1130), at(0, 40, 0), 114),
    "bell": eye(at(-260, 1010, 400), at(260, 420, -240), 104),
    "valves": eye(at(-560, -330, 930), at(40, -260, 560), 100),
}
PARTS = {"nucleus": "Marchingband", "membrane": "Churchorgan", "cytoplasm": ("Ring", "layers"), "sky": "Tube"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 2), ("Starling", "Time", 4), ("Beetle", "Charge", 4), ("Hare", "Space", 3))]
HIVES = []
