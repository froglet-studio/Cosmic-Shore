"""Leafcutter ants coming home round and round the core, each with a piece of leaf held up like a sail.

They do not eat it. It goes on the garden at the bottom, and they eat what grows there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leafcutter"
SEED = 919
NAME = "They Do Not Eat It"
DESCRIPTION = "Leafcutter ants are farmers. They cut up a tree and carry it home a piece at a time, and none of them eats a bite of it. The road goes twice round the core and down to the garden, which is a mushroom, and which is what all of this is for. Join the line, fly along it under the leaves, and mind the little ones who ride on top."
PARTS = {"nucleus": "Picnic", "membrane": "Antnest", "cytoplasm": ("Foragers", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "living leafcutter ants and the fungus they grow",
    "today": "a creature eats the plant it finds",
    "needs": "farming: creatures that cut prisms from one plant and carry them to feed another, which is the only thing they eat",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, FUNGUS, ANT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def little_ant(w, c, g, o, k, dom, feet=None, spread=1.0):
    """An ant: c its waist, g the way it looks, o the way its back faces, k its size."""
    s_ = np.cross(o, g)
    for part, x, r, L, n in (("ant chest", 40, 42, 74, 14), ("ant head", 158, 70, 60, 20), ("ant tail", -134, 80, 104, 26)):
        w.part = part
        ball(w, c + g * x * k, (s_, o, g), (r * k, r * k, L * k), n, (60 * k, 26 * k, 60 * k), lambda q, d: dom)
    for m in (-1, 1):
        for j, x in enumerate((86, 40, -4)):
            r = c + g * x * k + s_ * m * 36 * k
            f = feet(m, j) if feet else r + (s_ * m * 170 * spread + g * (110 - 115 * j) - o * 80) * k
            P = B.bezier([r, r + (s_ * m * 80 + o * 80) * k, f + o * 60 * k, f], 14)
            w.part = "ant leg"
            w.rod(W.resample(np.array([hold(q, 480, 1130) for q in P]), 34), 19 * k, 17 * k, 33, dom, normal=g)
        w.part = "ant feeler"
        r = c + (g * 206 + s_ * m * 26) * k
        w.rod(W.resample(np.array([hold(q, 480, 1130) for q in B.bezier([r, r + (s_ * m * 64 + o * 60) * k, r + (s_ * m * 80 + g * 110 + o * 10) * k], 10)]), 30), 14 * k, 13 * k, 28, W.BLUE, normal=o)


TURNS = 1.85


def road(t):
    a = 0.55 + math.tau * TURNS * t
    y = 660 - 1010 * t
    r = 800 + 40 * math.sin(3 * a) - 90 * abs(t - 0.45)
    return hold(at(r * math.cos(a), y, r * math.sin(a)), 640, 960)


def way(w):
    """Worn smooth."""
    R = W.resample(np.array([road(t) for t in np.linspace(0, 1, 400)]), 58)
    for i in range(1, len(R) - 1):
        g = W.unit(R[i + 1] - R[i - 1])
        o = W.unit(Y - g * (Y @ g))
        s_ = np.cross(o, g)
        for j in (-1, 0, 1):
            if j and (i * 3 + j) % 7 == 0:
                continue
            w.part = "road"
            w.plate(R[i] - o * (62 + 9 * abs(j)) + s_ * j * 52, o + s_ * j * 0.2, g, (46, 12, 50), ANT if j and i % 9 == 4 else W.BLUE)


def ants(w):
    n = 11
    for q in range(n):
        t = 0.03 + 0.90 * q / (n - 1)
        p = road(t)
        g = W.unit(road(t + 0.004) - road(t - 0.004))
        o = W.unit(Y - g * (Y @ g))
        s_ = np.cross(o, g)
        k = 0.80
        little_ant(w, p, g, o, k, ANT, feet=lambda m, j: p + (s_ * m * 150 + g * (120 - 115 * j)) * k - o * 46, spread=1.0)
        # the leaf: a big piece with a round cut edge, held up over the back
        lean = W.unit(o * 0.92 - g * 0.36 + s_ * 0.22 * math.sin(q * 2.1))
        f = W.unit(g - lean * (g @ lean))
        f = W.unit(f + s_ * 0.5 * math.sin(q * 1.3))
        f = W.unit(f - lean * (f @ lean))
        c = p + g * 96 + o * 40
        H = 262 + 34 * math.sin(q * 1.7)
        for i in range(7):
            for j in range(7):
                x, y = (j - 3) * 48, 40 + i * 46
                if (x / 158) ** 2 + ((y - H * 0.56) / (H * 0.62)) ** 2 > 1.0 or (x - 130) ** 2 + (y - 250) ** 2 < 84 ** 2:
                    continue
                w.part = "leaf"
                e = c + f * x + lean * y + np.cross(f, lean) * 0.0014 * x * x
                if 560 < np.linalg.norm(e) < 1120:
                    w.plate(e, np.cross(f, lean), lean, (41, 19, 39), W.BLUE if j == 3 or (i + abs(j - 3)) % 4 == 3 else LEAF)
        if q % 4 == 1:                                                     # a little one, riding, keeping the flies off
            r = c + lean * (H + 42) - f * 10
            if np.linalg.norm(r) < 1040:
                little_ant(w, r, f, lean, 0.24, FUNGUS)


def garden(w):
    """The fungus: a grey sponge of folds, with the crop on it in little knobs."""
    for q, d in enumerate(W.fibonacci(1000)):
        if d @ Y > -0.44:
            continue
        a, b = W.tangent_pair(d)
        fold = math.sin(9 * d @ X + 2.4 * math.sin(6 * d @ Z)) * math.cos(8 * d @ Z + 1.9 * math.sin(5 * d @ X))
        r = 880 + 80 * fold
        w.part = "garden"
        if fold < -0.62:
            continue                                                       # a way in
        w.plate(d * r, W.unit(d + a * 0.8 * fold), b, (80, 13, 80), FUNGUS if q % 6 else W.BLUE)
        if q % 7 == 0 and fold > 0:
            w.part = "crop"
            ball(w, d * (r - 74), (X, Y, Z), (27, 27, 27), 9, (33, 20, 33), LEAF)


def build(w):
    ants(w)
    way(w)
    garden(w)
    B.first(w, "ant head", "ant chest", "ant tail", "leaf", "ant leg", "ant feeler", "garden", "crop", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 380, 1090).tolist(), "target": at(0, -20, 0).tolist(), "fov": 118},
    "line": {"pos": at(-760, 620, 640).tolist(), "target": at(-100, 180, 420).tolist(), "fov": 98},
    "garden": {"pos": at(620, -240, 900).tolist(), "target": at(0, -520, 0).tolist(), "fov": 106},
    "above": {"pos": at(200, 1090, 300).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PixieCup", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Space"), ("Weevil", "Mass"), ("Beetle", "Charge"))]
HIVES = []
