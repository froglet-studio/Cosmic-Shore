"""It is a machine for finding out what a thing is by shining at it and looking at the shadow.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "photograph51"
SEED = 2719
NAME = "It Is Only a Smudge in the Shape of an X"
DESCRIPTION = "There is a damp thread in the middle of the dark, finer than a hair, and a thin beam goes into it and is thrown out all round in cones. Where they land on the film there are spots, and the spots make a cross, with a gap on each arm where the fourth one ought to be. She sat and looked at it. A cross means that it winds, like a stair. The big black smears at top and bottom are how far apart the steps are. The missing ones mean that there are two. It took sixty hours to take, and she wrote the number on it, which was fifty one."
SUBJECT = "The X-ray photograph of DNA, Photograph 51, a cross of spots from a double helix, taken by Rosalind Franklin."
ORIGIN = {
    "maker": "a thin beam, and sixty hours",
    "today": "drying",
    "needs": "somebody who can read a cross",
}
FILM, BENCH, DARKENED = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
N = W.unit([0.0, 0.10, -1.0])                                                # the film hangs behind, looking at you
X = np.array([1.0, 0.0, 0.0])
Y = np.cross(N, X)
BACK = np.array([0.0, 60.0, 560.0])


def film(w):
    """The film: a round sheet, and what landed on it."""
    step = 41.0
    for i in range(-23, 24):
        for j in range(-23, 24):
            x, y = step * i, step * j
            r = math.hypot(x, y)
            if r > 900:
                continue
            f = abs(math.atan2(abs(x), abs(y)))                              # from straight up
            arm = math.exp(-((f - 0.70) / 0.17) ** 2)
            layer = r / 168.0
            near = round(layer)
            spot = math.exp(-((layer - near) / 0.31) ** 2) if near in (1, 2, 3, 5) else 0          # the fourth one is not there
            smear = math.exp(-((r - 780) / 74) ** 2) * math.exp(-(f / 0.36) ** 2)
            ring = 0.5 * math.exp(-((r - 760) / 40) ** 2) * math.exp(-((f - math.pi / 2) / 0.30) ** 2)
            v = max(arm * spot, smear, ring)
            p = BACK + X * x + Y * y + N * (0.00030 * r * r)
            if r < 66:                                                       # the hole in the middle, for the beam that did nothing
                continue
            if not fits(p, 470, 1125):
                continue
            n = W.unit(N - (X * x + Y * y) * 0.00052)
            if v > 0.30:
                w.part = "spot"
                w.plate(p + n * 26, n, X, (37, 14 + 34 * min(1, v), 37), DARKENED)
            else:
                w.part = "film"
                w.plate(p, n, X, (37, 8, 37), W.BLUE if (r > 850 or v > 0.10) else FILM)
    for i in range(64):
        f = math.tau * i / 64
        o = X * math.cos(f) + Y * math.sin(f)
        p = BACK + o * 925 + N * 225
        if fits(p, far=1140):
            w.part = "rim"
            w.plate(p, o, np.cross(N, o), (40, 14, 84), W.BLUE)


def thread(w):
    """The damp thread, close to: two rails and the steps between, and every step the same way apart."""
    for i in range(-24, 25):
        y = 42.0 * i
        f = math.tau * i / 14
        for s, lag in ((1, 0.0), (-1, 0.0)):
            o = np.array([math.cos(f + lag), 0, math.sin(f + lag)]) * s
            p = np.array([0, y, 0]) + o * 492
            g = f + math.tau / 28
            t = W.unit(np.array([-o[2], 0, o[0]]) * math.tau * 492 / 14 + UP * 42)
            if fits(p, 480, 1130) and p[2] < 440:
                w.part = "rail"
                w.plate(p, o, t, (46, 15, 205), W.BLUE if i % 7 == 0 else BENCH)
                w.part = "step"
                for k in range(2):
                    q = p - o * (6 + 22 * k)
                    if fits(q, 462):
                        w.plate(q + UP * 34, UP, o, (30, 11, 20), DARKENED if (i + k) % 2 else FILM)


def beam(w):
    """In it comes from the front, and out it goes in cones."""
    for i in range(17):
        p = np.array([0, 30.0, -1120 + 38.0 * i])
        if fits(p, 480, 1140):
            w.part = "beam"
            w.plate(p, X, [0, 0, 1], (17, 17, 33), DARKENED)
    for s in (-1, 1):
        for q in (-1, 1):
            for m in (1, 2, 3, 5):
                r = 168.0 * m
                to = BACK + X * s * r * math.sin(0.70) + Y * q * r * math.cos(0.70)
                d = W.unit(to - np.array([0, 20.0, -460]) * 0)
                for k in range(7):
                    p = to * (0.985 - 0.045 * k) if False else to - d * (70 + 52.0 * k)
                    if fits(p, 470):
                        w.part = "cone"
                        w.plate(p, W.tangent_pair(d)[0], d, (9, 9, 38), DARKENED)


def bench(w):
    """A bench, a camera the size of a jam jar, a mug, and a number on a label."""
    for i in range(-14, 15):
        for j in range(-6, 3):
            p = np.array([62.0 * i + 31 * (j % 2), -720.0, 62.0 * j - 200])
            if fits(p, 480, 1125):
                w.part = "bench"
                w.plate(p, UP, [1, 0, 0], (55, 14, 56), BENCH if (i + 2 * j) % 5 else W.BLUE)
    c = np.array([-430.0, -610.0, -470.0])
    for k in range(6):
        for i in range(18):
            f = math.tau * i / 18
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "camera"
            if not (k in (2, 3) and o[2] < -0.93):
                w.plate(c + o * 92 + UP * (34 * k - 84), o, np.cross(UP, o), (29, 12, 28), W.BLUE if k in (0, 5) else FILM)
    for i in range(7):
        w.part = "camera"
        w.plate(c + np.array([0, 0, -112.0 - 24 * i]) + UP * 2, UP, [0, 0, 1], (27, 27, 20), W.BLUE if i % 2 else BENCH)
    m = np.array([420.0, -650.0, -440.0])
    for k in range(4):
        for i in range(12):
            f = math.tau * i / 12
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "mug"
            w.plate(m + o * 52 + UP * (28 * k - 38), o, np.cross(UP, o), (23, 10, 23), W.BLUE if k == 3 else FILM)
    for i in range(7):
        f = -1.3 + 2.6 * i / 6
        w.part = "mug"
        w.plate(m + np.array([52 + 40 * math.cos(f), 34 * math.sin(f), 0]), [0, 0, -1], [-math.sin(f), math.cos(f), 0], (12, 12, 17), FILM)
    digits = ("XXX..X.", "X...XX.", "XXX..X.", "..X..X.", "XXX.XXX")
    at, up = np.array([0.0, -560.0, -640.0]), W.unit([0, 1, 0.35])
    n = np.cross(X, up)
    n = n if n[2] < 0 else -n
    T.mosaic(w, lambda x, y: (at + X * x + up * y + n * 16, n, up), digits, 34, {"X": DARKENED}, 18)
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.part = "label"
            w.plate(at + X * 46 * i + up * 46 * j - n * 6, n, X, (41, 9, 41), W.BLUE)


def drying(w):
    """The other fifty, on a line, and none of them quite."""
    for i in range(27):
        f = math.pi * (0.92 + 1.16 * i / 26)
        if abs(f - 1.5 * math.pi) < 0.30:
            continue
        o = np.array([math.cos(f), 0, math.sin(f)])
        t = np.array([-o[2], 0, o[0]])
        c = o * 860 + UP * (430 - 60 * math.sin(math.pi * ((i * 3) % 9) / 9))
        if np.linalg.norm(c - [-330, 520, -940]) < 420:
            continue                                                         # not in front of the first picture
        lean = W.unit(-o + 0.16 * math.sin(2.3 * i) * t)
        for a in range(-1, 2):
            for b in range(-1, 2):
                p = c + t * 27 * a + UP * 27 * b
                if fits(p, far=1130):
                    w.part = "print"
                    w.plate(p, lean, UP, (24, 8, 24), DARKENED if (abs(a) == 1 and abs(b) == 1 and i % 3) else FILM if i % 3 else W.BLUE)
        w.part = "peg"
        w.plate(c + UP * 52, lean, UP, (10, 16, 26), BENCH)
        w.plate(c + UP * 62 + t * 45, UP, t, (7, 7, 84), W.BLUE)


def build(w):
    thread(w)
    beam(w)
    bench(w)
    drying(w)
    film(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "label", "camera", "mug", "peg", "print", "spot", "beam", "cone", "step", "rail", "film", "rim", "bench")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 520, -940], [30, 40, 260], 108),
    "cross": eye([-260, 560, -300], [30, 120, 700], 112),
    "label": eye([160, -380, -1010], [-30, -580, -500], 96),
    "thread": eye([-900, -80, -520], [-200, 0, -200], 100),
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Chromosomes", "cytoplasm": ("Pencil", "layers"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Mouse", "Mass", 3), ("Lantern", "Charge", 4), ("Kitten", "Time", 3))]
HIVES = []
