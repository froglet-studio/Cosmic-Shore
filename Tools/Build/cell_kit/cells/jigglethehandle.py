"""The inside of a toilet cistern: the core is the float ball on the end of its arm, the water is coming back up, and the valve is thinking about shutting.

The whole machine knows one thing, which is how high the ball is. It has worked, nearly, since 1861.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "jigglethehandle"
SEED = 1747
NAME = "Jiggle the Handle"
DESCRIPTION = "It is still running. It is three in the morning and everybody in the house can hear it, and everybody is lying there waiting for somebody else to go. You take off the lid, which is heavier than you would think, and you look in. The core is the ball that floats. When the water comes up the ball comes up, and when the ball is up it stops. That is the whole of the idea. Fly down the pipe in the middle with the water, up past the flap and its chain, and give the ball a little push. There. Listen. No. Wait."
ORIGIN = {
    "maker": "a plumber, and then another plumber",
    "today": "it is three in the morning and it is still running",
    "needs": "a core that can only say when, and a room that fills up until it does",
}
IRON, WATER, RUBBER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = W.unit([0.96, 0.0, -0.28])
Z = np.cross(X, UP)
if Z[2] < 0:
    Z = -Z


def P3(x, y, z):
    return X * x + UP * y + Z * z


def ok(p, lo=452, hi=1125):
    return lo < np.linalg.norm(p) < hi


def tank(w):
    """The china box with no lid and no front: a back, two sides and a floor, in big square tiles with rounded corners."""
    HX, HZ, LO, HI = 830.0, -560.0, -640.0, 420.0
    for i in range(-8, 9):
        for j in range(11):
            p = P3(i * 98, LO + 50 + 98 * j, HZ - 50 * (1 - abs(i) / 8.0))
            if ok(p):
                w.part = "china"
                w.plate(p, Z, UP, (90, 12, 90), W.BLUE)
        for k in range(9):
            p = P3(i * 98, LO, HZ + 60 + 98 * k)
            if ok(p):
                w.part = "china"
                w.plate(p, UP, X, (90, 12, 90), W.BLUE)
    for s in (-1, 1):
        for k in range(7):
            for j in range(11):
                p = P3(s * HX, LO + 50 + 98 * j, HZ + 60 + 98 * k)
                if ok(p):
                    w.part = "china"
                    w.plate(p, X, UP, (90, 12, 90), W.BLUE)


def tubes(w):
    """The pipe that fills it, with the valve on top; the wide pipe that empties it, with its flap, its chain and its handle."""
    def pipe(c0, c1, r, m, dom, band=5):
        n = max(1, int(np.linalg.norm(c1 - c0) / 58))
        a = W.unit(c1 - c0)
        for i in range(n):
            p = c0 + (c1 - c0) * (i + 0.5) / n
            if ok(p, 452 + r * 0.3, 1125 - r):
                w.ring(p, a, r, 18, 53, m, W.BLUE if i % band == band - 1 else dom)
    w.part = "riser"
    pipe(P3(640, -620, -60), P3(640, 330, -60), 92, 13, IRON)
    w.part = "valve"
    for i, r in enumerate((140, 172, 172, 130, 84)):
        w.ring(P3(640, 360 + 44 * i, -60), UP, r, 30, 41, int(r / 6), IRON if i % 2 == 0 else W.BLUE)
    w.part = "arm"                                                           # from the valve to the ball, a long bent rod
    A = [P3(620, 400, -60), P3(430, 500, 0), P3(230, 560, 30), P3(20, 480, 40)]
    L = W.resample(np.array([A[0] * (1 - t) ** 3 + 3 * A[1] * t * (1 - t) ** 2 + 3 * A[2] * t * t * (1 - t) + A[3] * t ** 3 for t in np.linspace(0, 1, 30)]), 56)
    for i in range(len(L) - 1):
        p = (L[i] + L[i + 1]) / 2
        if ok(p):
            w.ring(p, W.unit(L[i + 1] - L[i]), 40, 24, 51, 7, IRON)
    w.part = "over"                                                          # the overflow
    pipe(P3(-660, -560, -120), P3(-660, 280, -120), 112, 15, IRON, 4)
    w.part = "flap"
    c = P3(-300, -590, 90)
    for r in (80, 150, 214):
        w.ring(c, W.unit(UP + X * 0.55), r, 50, 16, int(r / 8), RUBBER if r != 128 else W.BLUE, face="axis")
    w.ring(c - UP * 34, UP, 236, 24, 44, 30, IRON)
    top = P3(-330, 440, 210)
    n = 13
    for i in range(n):                                                       # the chain, too long, as they all are
        t = (i + 0.5) / n
        p = c + (top - c) * t + P3(-130 * math.sin(math.pi * t), 0, 70 * math.sin(math.pi * t)) + UP * 46
        ax = Z if i % 2 else X
        if ok(p):
            w.part = "chain"
            w.ring(p, ax, 48, 20, 22, 9, RUBBER)
    for i in range(11):                                                      # the lever that the handle works
        p = P3(-350 - 48 * i, 470 - 10 * i, 220 + 8 * i)
        if ok(p):
            w.part = "lever"
            w.plate(p, UP, X, (84, 34, 45), RUBBER if i % 3 else W.BLUE)


def water(w):
    """The water: a top that swings up at the ball, rough where the jet comes in, and the jet, and the hole that it leaves by."""
    def h(x, z):
        r = math.hypot(x, z)
        return -300 + 46 * math.sin(x / 110 + 1) * math.cos(z / 130) + 34 * math.sin(r / 46) * math.exp(-((r - 520) / 260) ** 2) - 260 * math.exp(-((x + 300) ** 2 + (z - 90) ** 2) / 150 ** 2)
    for i in range(-10, 11):
        for j in range(-6, 9):
            x, z = i * 76.0 + 38 * (j % 2), j * 70.0
            p = P3(x, h(x, z), z)
            if abs(x) > 790 or not ok(p, 462):
                continue
            gx = P3(1, (h(x + 4, z) - h(x - 4, z)) / 8, 0)
            gz = P3(0, (h(x, z + 4) - h(x, z - 4)) / 8, 1)
            n = W.unit(np.cross(gz, gx))
            w.part = "water"
            w.plate(p, n, W.unit(gx), (66, 12, 70), W.BLUE if h(x, z) > -262 else WATER)
    rng = np.random.default_rng(SEED)
    for k in range(9):                                                       # the jet from the valve, in ropes
        a = math.tau * k / 9
        P = [P3(640 + 70 * math.cos(a) - 90 * t, 330 - 640 * t ** 1.25, 70 + 60 * math.sin(a) + 190 * t + 20 * math.sin(9 * t + k)) for t in np.linspace(0, 1, 24)]
        P = [p for p in P if ok(p)]
        if len(P) > 4:
            w.part = "jet"
            w.rod(P, 34, 18, 52, WATER if k % 3 else W.BLUE)
    for k in range(46):                                                      # spray and bubbles
        p = P3(520 + rng.normal() * 130, -260 + abs(rng.normal()) * 170, 70 + rng.normal() * 150)
        if ok(p, 480):
            w.part = "spray"
            w.plate(p, W.unit(rng.normal(size=3)), W.tangent_pair(UP)[0], (24, 20, 26), WATER if k % 2 else W.BLUE)


def build(w):
    tubes(w)
    water(w)
    tank(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arm", "valve", "chain", "flap", "lever", "riser", "over", "jet", "water", "china", "spray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(P3(-560, -160, 860), P3(-280, -330, 0), 104),
    "above": eye(P3(-160, 1060, 340), P3(0, 0, -60), 108),
    "valve": eye(P3(900, 120, 640), P3(420, 200, -120), 104),
    "flap": eye(P3(-60, 330, 1100), P3(0, -60, 0), 114),
}
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Crewoftwelve", "cytoplasm": ("Bailing", "funnel"), "sky": "Allatsea"}
FLORA = [
    {"species": "Fuchsia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Pike", "Charge", 2), ("Polliwog", "Time", 4), ("Crocodile", "Mass", 1), ("WaterStrider", "Space", 4))]
HIVES = []
