"""Willows whose branches all fall back to the ground, so every tree is a room with a curtain for a wall.

A weeping willow grows up only to fall: each spring's shoots are too long to hold themselves and hang to the floor. From
outside it is a dome of falling strands; from inside, a hall round one trunk with the light coming through the walls.
The strands part here and there, which is where a pilot goes in.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "willows"
SEED = 211
NAME = "Weeping Willows"
DESCRIPTION = "Ten willows let their branches fall to the ground, and each one makes a hidden room. Part the curtain, circle the trunk inside, and burst out through the far side."
ORIGIN = {
    "maker": "living trees whose shoots grow longer than they can hold up, and root again where they touch the ground",
    "today": "Willow grows one hanging tree from a crystal at any PlantScale",
    "needs": "a tree whose falling strands take root at their tips, so one willow walks across a cell and leaves rooms behind",
}
TREES = T.spread(10, 31, jitter=0.25)


def strand(w, top, foot, bulge, o, dom, k):
    """One shoot: over the shoulder of the dome, then straight down to the floor, with paired leaves that hang."""
    p = lambda t: top + (foot - top) * t + o * bulge * math.sin(math.pi * t) + np.cross(o, W.unit(top)) * 9 * math.sin(6 * t + k)
    path = W.resample([p(t) for t in np.linspace(0, 1, 24)], 41)
    n = len(path) - 1
    for j in range(n):
        a, b = path[j], path[j + 1]
        go = W.unit(b - a)
        f = 1 - 0.55 * j / n
        w.part = "strand"
        w.add((a + b) / 2, W.frame(b - a, o), (6.0 * f + 1, 4.0, np.linalg.norm(b - a) * 0.90), dom)
        w.part = "leaf"
        s = W.unit(np.cross(go, o))
        for m in (-1, 1):
            if (j + (m > 0) + k) % 2:
                h = W.unit(go + s * m * 0.42 + o * 0.12)
                w.plate(b + s * m * 6.5 + h * 17, W.unit(o - h * np.dot(o, h)), h, (9.5, 2.0, 33), W.BLUE if (j * 3 + k) % 13 == 0 else dom)


def tree(w, d, k, dom):
    H = 520 + 45 * math.sin(k * 2.3)
    R = 215 + 22 * math.cos(k * 1.7)
    lean = T.round_about(d, k * 2.4)
    axis = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 26 * math.sin(math.pi * t)
    w.part = "bark"
    T.stem(w, [axis(t) for t in np.linspace(0, 0.66, 12)], lambda t: 34 - 13 * t + 20 * math.exp(-t * 7), 9, 34, lambda j, i: W.BLUE if (i * 2 + j) % 17 == 0 else dom,
           thick=6, twist=1.1, furrow=0.13, stagger=0.5)
    fork = axis(0.64)
    door = (k * 1.9) % math.tau
    n = 9
    for i in range(n):                                          # the boughs, out from the fork like the ribs of an umbrella
        a = i * math.tau / n + k
        o = T.round_about(d, a)
        q = lambda t: fork + o * R * 0.80 * t ** 1.15 + d * (H * 0.34 * math.sin(t * 1.75))
        w.part = "bough"
        w.rod([q(t) for t in np.linspace(0, 1, 12)], 15, 12, 33, dom, normal=np.cross(d, o), taper=lambda t: 1.2 - 0.75 * t)
        w.sow(q(0.55) + d * 13, d, W.LEDGE)
        for s in range(5):
            t = 0.46 + 0.54 * s / 4
            b = a + (s - 2) * 0.135
            apart = abs((b - door + math.pi) % math.tau - math.pi)
            if apart < 0.27 or abs(apart - math.pi) < 0.24:     # a way in, and a way out on the far side
                continue
            u = T.round_about(d, b)
            foot = T.ground(d, u, R * (0.94 + 0.13 * math.sin(5 * b + k)) * (0.62 + 0.38 * t), 14 + 60 * (0.5 + 0.5 * math.sin(3 * b + 2 * k)))
            strand(w, q(t) + u * 8, foot, 34 + 44 * t, u, dom, i * 5 + s)
    w.part = "root"
    for i in range(7):
        o = T.round_about(d, i * math.tau / 7 + k * 0.7)
        w.rod([T.ground(d, o, 38 + 105 * t, 4 + 26 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 11, 8, 22, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        b = T.ground(d, T.round_about(d, i * math.tau / 7 + k * 0.7 + 0.45), 118, 2)
        w.sow(b, b, W.BED)
    for t in (0.22, 0.42):
        o = T.round_about(d, k + 7 * t)
        w.sow(axis(t) + o * 44, W.unit(o + d * 0.4), W.CLIMB)
    for m in (0.35, -0.35):
        b = T.ground(d, T.round_about(d, door + m), R * 1.25, 2)
        w.sow(b, b, W.WATER)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3] if k < 9 else W.BLUE)
    w.part = "ripple"
    for k, d in enumerate(TREES):                               # rings on the water the willows stand round
        j = np.argsort(-(TREES @ d))[1:3]
        c = W.unit(d + TREES[j].sum(0))
        for r in (30, 58, 88):
            m = max(8, int(r / 4.2))
            for i in range(m):
                a, b = (T.ground(c, T.round_about(c, (i + s) * math.tau / m), r, 3) for s in (0.1, 0.9))
                w.add((a + b) / 2, W.frame(b - a, c), (4.5, 3, np.linalg.norm(b - a)), W.TEAMS[(k + r) % 3])
        w.sow(c * (T.FLOOR + 2), c, W.WATER)


D0 = TREES[1]
O0 = T.round_about(D0, 1.9)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 22, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "room": {"pos": (D0 * 600 - O0 * 130).tolist(), "target": (D0 * 660 + O0 * 120).tolist(), "fov": 96},
    "door": {"pos": (D0 * 640 + O0 * 470).tolist(), "target": (D0 * 640).tolist(), "fov": 78},
    "above": {"pos": (D0 * 1130 + O0 * 300).tolist(), "target": (D0 * 760).tolist(), "fov": 80},
}
PARTS = {"nucleus": "Tyreswing", "membrane": "Stringsattached", "cytoplasm": ("Lilypond", "streams"), "sky": "Swinging"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.9},
    {"species": "Cattail", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.0},
    {"species": "Clover", "element": "Mass", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "GhostBells", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.2},
    {"species": "Ivy", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GlowThreads", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Time"), ("Heron", "Mass"), ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("TreeFrog", "Charge"), ("Tadpole", "Time"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
