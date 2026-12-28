"""A gulper eel with its mouth open round the core, and the rest of it a long thin whip with a light on the end.

The mouth is most of the animal. It fills like a parachute, and the tail is what it fishes with.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gulper"
SEED = 881
NAME = "Mostly Mouth"
DESCRIPTION = "A gulper eel is a mouth with a tail. It has opened up like an umbrella and the core has gone straight in, which it was not expecting either. Fly in over the lower jaw and round the core inside the pouch, back out past the two tiny eyes, and then follow the tail, which goes on much longer than you would think, to the light at the end."
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Biggerfish", "cytoplasm": ("Feeding", "funnel"), "sky": "Lastcollection"}
ORIGIN = {
    "maker": "a living gulper eel and very deep water",
    "today": "a creature eats one thing at a time, whatever its own size",
    "needs": "a gulp: a creature whose mouth opens round a whole patch of the cell, closes on everything in it, and lets the water out through the seams",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POUCH, JAW, LIGHT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


G = W.unit(at(0.62, 0.02, 0.78))
UP = W.unit(Y - G * (Y @ G))
SIDE = np.cross(UP, G)


def bag(e, f, out=0.0):
    """e is the angle back from the way it faces, f goes round."""
    d = G * math.cos(e) + (UP * math.cos(f) + SIDE * math.sin(f)) * math.sin(e)
    drop = max(0.0, -math.cos(f)) * math.sin(e) ** 2
    back = max(0.0, -math.cos(e))
    return d * (560 + 210 * drop + 60 * back + out)


def pouch(w):
    n = 28
    for i in range(n):
        f = math.tau * (i + 0.5) / n
        E = np.linspace(rim(f) + 0.10, 2.86, 60)
        R = W.resample(np.array([bag(e, f, 16 * (-1) ** i) for e in E]), 58)
        for j in range(1, len(R) - 1):
            g = W.unit(R[j + 1] - R[j - 1])
            o = W.unit(R[j])
            o = W.unit(o - g * (o @ g))
            e = math.acos(np.clip(W.unit(R[j]) @ G, -1, 1))
            wd = math.tau / n * np.linalg.norm(R[j]) * math.sin(e) * 0.62
            if wd < 16:
                continue
            w.part = "pouch"
            w.plate(R[j], W.unit(o + np.cross(o, g) * 0.35 * (-1) ** i), g, (min(wd, 92), 9, 50), W.BLUE if j % 6 == 5 else POUCH)


def rim(f):
    """How far back the lip is, all the way round. Furthest forward at the top and the bottom."""
    return 1.02 + 0.42 * abs(math.sin(f)) ** 1.6


def jaws(w):
    P = np.array([bag(rim(f), f, 8) for f in np.linspace(0, math.tau, 160)])
    R = W.resample(P, 48)
    for i in range(len(R) - 1):
        g = W.unit(R[(i + 1) % (len(R) - 1)] - R[i - 1 if i else len(R) - 2])
        o = W.unit(R[i] - g * (R[i] @ g))
        for t in (0, 1):
            w.part = "jaw"
            w.plate(R[i] + o * 34 * t, o, g, (62 - 22 * t, 15, 42), JAW)
        if i % 2 == 0:                                                     # very small teeth
            w.part = "tooth"
            c = np.cross(g, o)
            c = c if c @ G > 0 else -c
            w.plate(R[i] + c * 62 + o * 8, o, c, (24, 24, 44), LIGHT)
    # a very small head, right at the front of the upper jaw
    c = bag(rim(0.0) - 0.02, 0.0, 74)
    g = W.unit(G * 0.86 + UP * 0.10)
    o = W.unit(UP - g * (UP @ g))
    w.part = "head"
    ball(w, c - g * 60, (SIDE, o, g), (124, 74, 170), 110, (44, 11, 44), lambda q, d: W.BLUE if q % 8 == 0 else JAW)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + g * 42 + SIDE * m * 100 + o * 34, (SIDE, o, g), (48, 48, 48), 26, (30, 22, 30), LIGHT)
    T = np.array([bag(e, 0.0, 66) for e in np.linspace(rim(0.0) + 0.24, 2.70, 40)])
    tube(w, T[::8], [(0, 90), (0.6, 80), (1, 66)], [(0, 34), (1, 50)], 22, 38, lambda s, f, i, q: ("spine", W.BLUE if i % 4 == 3 else JAW), lo=560, thick=11)


def whip(w):
    """All the rest of it."""
    r0 = bag(2.78, 0.0, 60)
    def way(t):
        a = 0.0 + 6.9 * t
        d = -G * math.cos(a) + (SIDE * 0.92 + UP * 0.40) * math.sin(a)
        n = W.unit(UP * 0.92 - SIDE * 0.40)
        return hold(W.unit(d) * (720 + 270 * min(1, 1.8 * t)) + n * (40 - 720 * t ** 1.2 + 90 * math.sin(8 * t)), 640, 1060)
    P = [r0, (r0 + way(0.03)) / 2] + [way(t) for t in np.linspace(0.05, 1, 60)]
    tube(w, P, [(0, 74), (0.12, 52), (0.6, 27), (1, 9)], [(0, 84), (0.12, 62), (0.6, 32), (1, 9)], 104, 42,
         lambda s, f, i, q: ("tail", LIGHT if s > 0.72 and i % 2 else W.BLUE if i % 9 == 8 else JAW), lo=600, hi=1110, thick=10)
    R = W.resample(np.array(P), 60)
    for i in range(6, int(len(R) * 0.80), 2):                              # a low fin along the back
        g = W.unit(R[i + 1] - R[i - 1])
        o = W.unit(R[i] - g * (R[i] @ g))
        w.part = "fin"
        w.plate(R[i] + o * (62 + 26 * (1 - i / len(R))), np.cross(o, g), W.unit(o - g * 0.5), (30, 12, 52), POUCH)
    e = R[-1]
    w.part = "lamp"
    ball(w, hold(e, 560, 1040), (X, Y, Z), (58, 58, 58), 40, (30, 24, 30), LIGHT)
    for q, d in enumerate(W.fibonacci(18)):
        w.part = "glow"
        w.plate(hold(e, 560, 1040) + d * 104, W.tangent_pair(d)[0], d, (17, 17, 48), LIGHT)


def snack(w):
    """What it was after."""
    for k in range(9):
        c = G * (840 + 60 * math.sin(k * 2.2)) + UP * (260 * math.sin(k * 1.4) - 40) + SIDE * (330 * math.cos(k * 2.0))
        c = hold(c, 560, 1040)
        g = W.unit(G * 0.8 + SIDE * math.cos(k * 2.0) * 0.6 + UP * 0.3 * math.sin(k * 1.4))
        o = W.unit(UP - g * (UP @ g))
        for j in range(5):
            w.part = "shrimp"
            w.plate(c - g * j * 26 - o * 4 * j * j, o, W.unit(g + o * 0.30 * j), (44 - 5 * j, 30, 23), LIGHT)
        for m in (-1, 1):
            w.plate(c + g * 50 + o * 14 * m, o, W.unit(g + o * 0.3 * m), (8, 8, 56), W.BLUE)


def build(w):
    jaws(w)
    pouch(w)
    whip(w)
    snack(w)
    B.first(w, "eye", "head", "jaw", "tooth", "spine", "tail", "lamp", "shrimp", "glow", "fin", "pouch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 60, 1160).tolist(), "target": at(40, -20, 0).tolist(), "fov": 116},
    "face": {"pos": (G * 1080 + UP * 260).tolist(), "target": (UP * 60).tolist(), "fov": 100},
    "side": {"pos": at(-960, 200, 640).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "lamp": {"pos": at(-300, -1050, 380).tolist(), "target": at(0, -200, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Time"), ("Isopod", "Mass"), ("Siphon", "Charge"), ("Squid", "Space"))]
HIVES = []
