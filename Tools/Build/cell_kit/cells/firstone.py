"""Onion skin under a school microscope: long rooms laid like bricks in a bent wall, a round seed in every one, and an air bubble with a black edge.

Everybody has looked at this. It is a leaf that never saw the light, one cell thick, peeled off with tweezers and stained so that you can see it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball

KEY = "firstone"
SEED = 1619
NAME = "Draw What You See"
DESCRIPTION = "Not what you think you should see. What you see. It is raining and it is double science, and thirty people are looking at a bit of onion. It is mostly bricks. There is a dot in each of them, and the dot is where the onion keeps how to be an onion. There is also something enormous and round with a thick black edge, and half the class has drawn that instead, very carefully, and labelled it. It is a bubble. Fly along inside a row of rooms from dot to dot, and out through the bubble, since it has gone to so much trouble."
ORIGIN = {
    "maker": "half an onion, a wet Thursday and Mister Hargreaves",
    "today": "it is in focus, for once",
    "needs": "a wall one room thick, where every room holds the plan of the whole",
}
WALL, SEED_, STAIN = W.TEAMS
Z = W.unit([0.08, 0.16, 1.0])
UP = W.unit(np.array([0.0, 1.0, 0.0]) - Z * float(Z[1]))
X = np.cross(UP, Z)


def sheet(a, b, lift=0.0):
    """The skin is a piece of an onion, so it is bent: a runs along the rooms, b across them."""
    R = 800.0 + lift
    f = b / 800.0
    return X * a * (1 + 0.0 * lift) + (UP * math.sin(f) - Z * math.cos(f)) * R, W.unit(Z * math.cos(f) - UP * math.sin(f)), W.unit(UP * math.cos(f) + Z * math.sin(f))


def rooms(w):
    """Seven rows of long rooms, each row pushed half a room along, all the way from under the core round behind it to over it."""
    rng = np.random.default_rng(SEED)
    tall = 330
    for j in range(-7, 8):
        b0 = j * tall
        if abs(b0) / 800 > 2.15:
            continue
        shift = 290 * (j % 2) + 60 * math.sin(j * 2.3)
        for k in range(-2, 3):
            a0 = k * 600 + shift
            long = 574
            # walls: two long sides that bow a little, two ends that lean, and a floor with gaps in it
            for s in (-1, 1):
                for i in range(10):
                    a = a0 - long / 2 + long * (i + 0.5) / 10
                    bow = 10 * math.sin(math.pi * (i + 0.5) / 10)
                    for h in range(2):
                        p, n, t = sheet(a, b0 + s * (tall / 2 - 12 + bow * 0.0), -34 - 66 * h)
                        if np.linalg.norm(p) < 1120 and np.linalg.norm(p) > 450:
                            w.part = "wall"
                            w.plate(p, t, X, (62, 11, 52), W.BLUE if h == 0 else WALL)
            for i in range(5):
                b = b0 - tall / 2 + tall * (i + 0.5) / 5
                p, n, t = sheet(a0 - long / 2 - 4 + 26 * math.sin(math.pi * (i + 0.5) / 5), b, -66)
                if 450 < np.linalg.norm(p) < 1120:
                    w.part = "wall"
                    w.plate(p, X, t, (124, 9, 50), WALL)
            p, n, t = sheet(a0 + rng.uniform(-120, 120), b0 + rng.uniform(-40, 40), -70)
            if 500 < np.linalg.norm(p) < 1080:                               # the dot
                ball(w, p, ((n, 0.62), (X, 1.15), (t, 1.0)), 92, 40, "dot", SEED_, lambda q: False, 15, cut=lambda q: q[0] > 0.80)
                w.part = "dot"
                w.plate(p, n, X, (60, 40, 60), STAIN)


def bubble(w):
    """The thing everybody draws."""
    c = X * 470 + UP * 250 + Z * 640
    for r, (R, thick, dom) in enumerate(((300, 46, STAIN), (262, 30, STAIN), (232, 14, W.BLUE))):
        n = int(math.tau * R / 52)
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            o = X * math.cos(f) + UP * math.sin(f)
            p = c + o * R
            if np.linalg.norm(p) < 1125:
                w.part = "bubble"
                w.plate(p, o, np.cross(Z, o), (56 - 12 * r, thick, 48), dom)
    for q in W.fibonacci(70):                                                # its skin, seen only near the edge
        if 0.28 < abs(q[2]) < 0.72:
            p = c + (X * q[0] + UP * q[1] + Z * q[2] * 0.55) * 292
            if np.linalg.norm(p) < 1125:
                w.part = "skin"
                w.plate(p, W.unit(p - c), W.tangent_pair(W.unit(p - c))[0], (48, 7, 48), W.BLUE)


def pointer(w):
    """The black line in the eyepiece, a hair stuck there years ago, and the pencil labels, ruled, all going to the same side."""
    P = [X * (-1010 + 34 * i) + UP * (-330 + 9 * i) + Z * 470 for i in range(22)]
    w.part = "pointer"
    w.rod([p for p in P if np.linalg.norm(p) < 1120], 22, 22, 60, STAIN)
    for k, (y, x) in enumerate(((-520, 120), (-40, 520), (470, -160))):
        L = [X * (x - 0.0 + 40 * i) + UP * (y + 4 * i) + Z * (430 + 6 * i) for i in range(24)]
        L = [p for p in L if 470 < np.linalg.norm(p) < 1120]
        w.part = "label"
        w.rod(L, 9, 9, 60, SEED_)
        for q in range(4):
            for s in range(2):
                p = L[-1] + UP * (34 - 24 * s) - X * (30 + 48 * q)
                if np.linalg.norm(p) < 1130 and (q + s + k) % 5:
                    w.plate(p, Z, X, (13, 8, 38), SEED_)


def build(w):
    bubble(w)
    pointer(w)
    rooms(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, Z, 280)
    for k, p in enumerate(e.places(30, 30, 110, low=480)):                   # bits of stain that did not wash off
        n = W.unit(rng.normal(size=3))
        w.part = "stain"
        w.plate(p, n, W.tangent_pair(n)[0], (30, 14, 24), STAIN if k % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bubble", "dot", "wall", "pointer", "label")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1150 - X * 180, UP * 0, 114),
    "row": eye(sheet(-900, -470, -110)[0], sheet(300, -470, -90)[0], 100, up=Z),
    "bubble": eye(X * 900 + UP * 480 + Z * 460, X * 200 - Z * 260, 100),
    "above": eye(UP * 700 + Z * 760 - X * 420, -Z * 420 - UP * 120, 104),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Livingcell", "cytoplasm": ("Diatom", "even"), "sky": "Allinone"}
FLORA = [
    {"species": "Allium", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Paramecium", "Time", 4), ("Tardigrade", "Mass", 3), ("Vorticella", "Space", 4), ("Isopod", "Charge", 3))]
HIVES = []
