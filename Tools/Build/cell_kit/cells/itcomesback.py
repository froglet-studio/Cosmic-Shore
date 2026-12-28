"""A boomerang on its way round: one throw drawn in nine places along its loop round the core, standing up at first and lying flat by the end, only the last one painted, with the wind it makes and the red sand below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "itcomesback"
SEED = 2333
NAME = "Do Not Take Your Eye Off It"
DESCRIPTION = "Everybody thinks that you throw it and it comes back. It does not come back, it goes round. The core is only the place that it is going round. It left the hand standing straight up, like a plate on a shelf, and each time that it turns, the arm on top is going faster than the arm underneath, so it leans, and because it is spinning it does not fall over, it turns left. Fly along inside its loop, there it is, there, there, there, nine times. By now it is lying down flat and thinking of landing. It sounds like a big bird that is in no hurry. He has got both his hands out, one on top of the other, like a crocodile. And his cousin has just asked him something. Do not look round. Do not take your eye off it."
ORIGIN = {
    "maker": "the elbow of a tree, chosen while it was still growing",
    "today": "evening, no wind to speak of, and the first star",
    "needs": "a bent thing with one side rounder than the other, and room for it to change its mind",
}
PAINT, SAND, WIND = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
N = W.unit([-0.20, 0.95, 0.24])
U, V = W.tangent_pair(N)
COUNT = 9


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def path(s):
    """The loop, s from 0 to 1: out low, high at the far side, and in again lower and smaller, hovering."""
    f = 0.35 + 5.75 * s
    r = 800 - 90 * s + 60 * math.sin(math.pi * s)
    return (U * math.cos(f) + V * math.sin(f)) * r + N * (-190 + 560 * math.sin(math.pi * s ** 0.9))


def stick(w, c, n, g, size, part, now):
    """A boomerang flat to n with its elbow towards g: two arms, each a row of plates rounded on top, with the dots and bands of paint."""
    n = W.unit(n)
    g = W.unit(g - n * float(g @ n))
    s = np.cross(n, g)
    for e in (-1, 1):
        d0 = W.unit(-g * 0.62 + s * e * 0.80)
        m = 8
        for i in range(m):
            t = (i + 0.4) / m
            bend = d0 * 330 + g * 40 * math.pi * math.cos(math.pi * t)
            p = c + g * 70 * size + d0 * 330 * size * t + g * 40 * size * math.sin(math.pi * t)
            q = np.cross(n, W.unit(bend))
            wide = (74 - 26 * t) * size
            for j in ((-1, 1) if now else (0,)):
                a = p + q * j * wide * 0.27
                if ok(a, 446, 1165):
                    w.part = part
                    w.plate(a, n + q * j * 0.30, bend, (wide * (0.50 if now else 0.92), (26 if now else 13) * size, 330 * size / m * 0.90), (W.BLUE if i in (2, 5) else PAINT) if now else W.BLUE if i in (6, 7) else WIND)
    for j in ((-1, 0, 1) if now else (0,)):
        a = c + g * (106 * size) + s * j * 40 * size
        if ok(a, 446, 1165):
            w.part = part
            w.plate(a, n, s, (62 * size, (20 if now else 11) * size, (38 if now else 92) * size), PAINT if now else WIND)


def build(w):
    rng = np.random.default_rng(SEED)
    for k in range(COUNT):
        s = k / (COUNT - 1)
        c = path(s)
        g = W.unit(path(min(1, s + 0.01)) - path(max(0, s - 0.01)))
        out = W.unit(c - N * float(c @ N))
        lean = 0.16 + 1.40 * s ** 0.8                                        # upright at the start, flat at the end
        n = -out * math.cos(lean) + N * math.sin(lean)
        n = W.unit(n - g * float(n @ g))
        a = 2.45 * k + 1.0                                                          # and spinning
        e = g * math.cos(a) + np.cross(n, g) * math.sin(a)
        now = k in (COUNT - 1,)
        stick(w, c, n, e, 1.55 if now else 1.25, "boomerang" if now else "before", now)
        if not now:                                                          # the hum: a curl of wind round each place that it was
            for i in range(9):
                h = a + 2.2 + 0.13 * i
                r = 372
                d = g * math.cos(h) + np.cross(n, g) * math.sin(h)
                p = c + d * r
                if ok(p):
                    w.part = "hum"
                    w.plate(p, n, np.cross(n, d), (6 + 1.8 * i, 10, 45), WIND if k % 2 else PAINT)
    pts = [path(t) for t in np.linspace(0, 1, 150)]                          # the way it went, a fine broken line
    run = []
    for i, p in enumerate(pts):
        if i % 5 < 3:
            q = pts[min(i + 1, 149)]
            if ok(p) and np.linalg.norm(q - p) > 1:
                w.part = "way"
                w.plate(p, N, q - p, (11, 11, np.linalg.norm(q - p) * 0.9), W.BLUE)
    for i in range(-12, 13):                                                 # the ground, blown in long ridges, with a dry creek through it
        for j in range(-12, 13):
            x, z = i * 80.0, j * 80.0
            r2 = x * x + z * z
            creek = abs(x - 210 * math.sin(z / 260)) < 95
            y = -840 + 34 * math.sin((x + 0.6 * z) / 74) + 0.00014 * r2 - (64 if creek else 0)
            p = np.array([x, y, z])
            if ok(p, 700):
                sl = 34 / 74 * math.cos((x + 0.6 * z) / 74)
                w.part = "creek" if creek else "sand"
                w.plate(p, UP - np.array([1, 0, 0.6]) * (0 if creek else sl), [0.6, 0, -1], (75, 6, 75), W.BLUE if creek else SAND)
    for k in range(9):                                                       # tufts of grass that prick, in rings with nothing in the middle
        f, r = k * 2.4 + 0.4, 330 + 52 * k
        q = np.array([r * math.cos(f), -800 + 0.00014 * r * r, r * math.sin(f)])
        for i in range(17):
            h = math.tau * i / 17
            d = np.array([math.cos(h), 0, math.sin(h)])
            g = W.unit(UP + d * rng.uniform(0.3, 0.9))
            for b in range(2):
                p = q + d * 62 + g * (28 + 50 * b)
                if ok(p, 600):
                    w.part = "grass"
                    w.plate(p, np.cross(g, d), g, (13 - 4 * b, 10, 48), WIND)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "boomerang", "before", "way", "hum", "sand", "creek", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_e = path(1.0)
_q = W.unit(_e * [1, 0, 1])
SHOTS = {
    "whole": eye(_q * 1060 + UP * 330, UP * -40, 116),
    "last": eye(_e * 1.18 + N * 330 + np.cross(N, _q) * 330, _e, 100),
    "above": eye(N * 1090, [0, 0, 0], 114),
    "far": eye(-_q * 1060 - UP * 60, [0, 60, 0], 114),
}
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Herds", "cytoplasm": ("Dart", "streams"), "sky": "Highwatermark"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Gecko", "Time", 3), ("Beetle", "Charge", 4), ("Hedgehog", "Mass", 2))]
HIVES = []
