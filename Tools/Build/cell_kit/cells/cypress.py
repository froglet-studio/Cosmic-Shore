"""Swamp cypresses, half drowned: trunks that open like bells at the foot, and knees that come up for air between them.

The water is still, so every foot that stands in it draws rings, and where the rings of two trees meet they pass through
each other. Under the water is one way to fly, among the roots and the knees; over it is another, among grey beards of
moss that hang from the boughs and almost touch.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "cypress"
SEED = 461
NAME = "Drowned Cypress"
DESCRIPTION = "Bell-footed trees standing in still water. Fly under the rings, weaving between the knees, then break the surface and slalom through long curtains of moss."
ORIGIN = {
    "maker": "living trees that chose to stand in water, and grew knees to breathe through",
    "today": "there is no water in a cell, only things that swim in it",
    "needs": "a surface that rings when something passes through it, so every pilot leaves a mark that spreads",
}
TREES = T.spread(12, 113, jitter=0.4)
SIZE = [1.0, 0.85, 1.05, 0.92, 1.1, 0.8, 0.96, 1.03, 0.88, 1.0, 0.94, 1.06]
DOMS = T.share([s * s for s in SIZE])
WATER = 548.0


def knee(w, d, h, r, dom, k):
    """A smooth hollow cone with a rounded top, breathing."""
    w.part = "knee"
    n = 6
    rows = max(2, round(h / 34))
    lean = T.round_about(d, k * 1.9) * 0.14 * h
    at = lambda t: d * (T.FLOOR + 3 + h * t) + lean * t * t
    f = lambda t: r * (1 - 0.72 * t ** 0.9)
    for j in range(rows):
        t0, t1 = j / rows, (j + 1) / rows
        for i in range(n):
            o = T.round_about(d, (i + 0.5 * (j % 2)) * math.tau / n + k)
            a, b = at(t0) + o * f(t0), at(t1) + o * f(t1)
            w.add((a + b) / 2, W.frame(b - a, o), (math.tau * (f(t0) + f(t1)) / 2 / n * 0.84, 5, np.linalg.norm(b - a) * 0.90), dom)
    w.plate(at(1.0) + d * 3, d, lean, (r * 0.5, 6, r * 0.5), W.BLUE)


def beard(w, c, L, dom, k):
    """A curtain of moss: strands off one twig, each thinner as it goes, all swung by the same air."""
    d = W.unit(c)
    s = T.round_about(d, k)
    f = np.cross(d, s)
    w.part = "beard"
    for i in range(6):
        l = L * (1 - 0.13 * abs(i - 2) - 0.10 * (i % 2))
        n = max(2, round(l / 48))
        for j in range(n):
            t = (j + 0.5) / n
            p = c + s * (i - 2.5) * 14 - d * (8 + l * t) + f * 9 * math.sin(3.2 * t + i * 0.7 + k)
            w.plate(p, f, W.unit(-d + s * 0.13 * (1 if (i + j) % 2 else -1)), (9.5 * (1.1 - 0.75 * t), 4, l / n * 0.93), dom)


def tree(w, d, k, s, dom):
    bark = T.after(dom)
    H = 610 * min(1, s)
    lean = T.round_about(d, k * 2.3)
    axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 18 * math.sin(math.pi * t)
    r = lambda t: s * (17 + 13 * (1 - t) + 74 * math.exp(-t * 7.5))
    w.part = "trunk"
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 18)], r, 18, 33, bark, thick=6, twist=0.35,
           flute=lambda t, a: 1 + 0.26 * math.exp(-t * 4) * math.cos(a * 9 + k), skip=lambda t, a, j, i: t > 0.30 and i % 3 == 2)
    rng = np.random.default_rng(700 + k)
    for i in range(15):                                         # level boughs, longest halfway, and what hangs from them
        t = 0.44 + 0.55 * i / 14
        o = T.round_about(d, i * 2.39996 + k)
        q = np.cross(d, o)
        L = s * (196 * (1 - 0.62 * ((t - 0.44) / 0.55) ** 1.3))
        path = [axis(t) + o * (18 + L * x) + d * (30 * x * x - 8 * x) + q * 12 * math.sin(3 * x + i) for x in np.linspace(0, 1, 6)]
        w.part = "bough"
        w.rod(path, 12, 11, 33, bark, normal=d, taper=lambda x: 1.2 - 0.7 * x)
        w.part = "spray"
        for j in range(2, 6):                                   # flat sprays of needles, combed both ways
            g = W.unit(path[j] - path[j - 1])
            for z in (-1, 1):
                for m in range(2):
                    h = W.unit(q * z + g * 0.55)
                    w.plate(path[j] - g * 16 * m + h * 33, d, h, (12.5, 3.4, 44), W.BLUE if (i * 3 + j + m + z) % 19 == 0 else dom)
        if i % 2 == 0 and i < 12:
            beard(w, path[4] - d * 7, 120 + 70 * rng.random(), T.after(dom, 2), k + i)
        if i % 5 == 1:
            w.sow(path[3] + d * 9, d, W.LEDGE)
    for j in range(7):                                          # knees round about, tallest where the water is deepest
        o = T.round_about(d, j * 2.39996 + k * 1.3)
        c = W.unit(T.ground(d, o, s * (142 + 78 * ((j * 0.618 + k * 0.3) % 1))))
        if max(float(c @ e) for i, e in enumerate(TREES) if i != k) < math.cos(0.24):
            knee(w, c, 70 + 90 * ((j * 0.38 + k * 0.21) % 1), 31, bark, j + k)
    for j in range(3):
        b = T.ground(d, T.round_about(d, j * math.tau / 3 + k + 0.4), 158 * s, 2)
        w.sow(b, b, W.BED)


def water(w):
    """Rings on the surface round every foot, broken where another tree's rings come through."""
    w.part = "ring"
    for k, d in enumerate(TREES):
        for j, rho in enumerate((0.200, 0.262, 0.330, 0.404)):
            n = round(math.tau * math.sin(rho) * WATER / 37)
            for i in range(n):
                a = i * math.tau / n
                c = W.unit(d * math.cos(rho) + T.round_about(d, a) * math.sin(rho))
                near = sorted(float(c @ e) for e in TREES)[-2:]
                if near[-1] > float(c @ d) + 1e-9 and (i // 2) % 2:   # past the middle between two trees it fades to dashes
                    continue
                if (TREES @ c).max() > math.cos(0.17):
                    continue
                t = np.cross(c, W.unit(c - d * np.dot(c, d)))
                w.plate(c * (WATER + 5 * math.cos(j * math.pi)), c + W.unit(c - d) * 0.25 * (1 if j % 2 else -1), t, (13 - 2 * j, 4, 32), W.BLUE if i % 13 == 0 else DOMS[k])


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, SIZE[k], DOMS[k])
    water(w)
    # by what a thing is, not by which tree it belongs to: bark, needles, and all that stands in the water
    detail.paint(w, trunk=W.TEAMS[1], bough=W.TEAMS[1], spray=W.TEAMS[0], ring=W.TEAMS[0], knee=W.TEAMS[2], beard=W.TEAMS[2])


D0 = TREES[4]
O0 = T.round_about(D0, 1.1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "under": {"pos": T.ground(D0, O0, 330, 62).tolist(), "target": (D0 * 500).tolist(), "fov": 92},
    "surface": {"pos": T.ground(D0, O0, 420, 230).tolist(), "target": (D0 * 640).tolist(), "fov": 90},
    "moss": {"pos": (D0 * 800 + O0 * 290).tolist(), "target": (D0 * 830).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Rootball", "membrane": "Crocodiles", "cytoplasm": ("Needles", "pillars"), "sky": "Saplings"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Papyrus", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "GiantPad", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "FrostFlower", "element": "Space", "count": 10, "cap": 15, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BarnOwl", "Time"), ("BarnOwl", "Mass"), ("TreeFrog", "Time"), ("TreeFrog", "Charge"), ("Firefly", "Time"), ("Flittermouse", "Space"), ("Peafowl", "Time"))]
HIVES = [("Bee Hive", "Time")]
