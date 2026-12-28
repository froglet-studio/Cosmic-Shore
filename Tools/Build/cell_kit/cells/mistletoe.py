"""Poplars in winter, bare and upswept, and in every one the round green globes that did not lose their leaves.

Mistletoe does one thing: at the end of each year every shoot stops and makes two. It has no up, so it does this in all
directions at once, and a plant that only ever doubles comes out a perfect globe. The poplars go the other way: every
branch turns to the sky as soon as it can.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "mistletoe"
SEED = 509
NAME = "Mistletoe"
DESCRIPTION = "Bare poplars reach up like brushes, hung with great globes of mistletoe. Climb between the upswept boughs and weave from globe to globe, through the forks if you dare."
ORIGIN = {
    "maker": "living guests on living trees, planted by birds that wiped their beaks",
    "today": "WeaverBird and Toucan eat from plants and leave nothing behind",
    "needs": "a plant that roots only on another plant, dropped there by a bird that fed on the last one",
}
TREES = T.spread(12, 157, jitter=0.35)



def globe(w, c, R, k, dom, berry):
    """Seven shoots from one heart; each fork turns a quarter from the one before."""
    rng = np.random.default_rng(1500 + k)
    lens = np.array([0.34, 0.26, 0.22, 0.18]) * R
    todo = [(c + d * 9, d, T.round_about(d, i), 0) for i, d in enumerate(T.spread(6, 200 + k, jitter=0.3))]
    while todo:
        p, g, s, n = todo.pop()
        e = p + g * lens[n]
        w.part = "shoot"
        t = (11, 8.5, 6.5, 5)[n]
        w.add((p + e) / 2, W.frame(g, s), (t, t, lens[n] * 0.86), dom)
        s = W.unit(np.cross(g, s))
        if n == 3:
            w.part = "leaf"                                     # two blunt leaves, like a propeller
            for q in (-1, 1):
                h = W.unit(g * 0.75 + s * q)
                w.plate(e + h * 17, np.cross(h, s), h, (13, 4.5, 31), W.BLUE if rng.random() < 0.02 else dom)
            if rng.random() < 0.42:
                w.part = "berry"
                w.plate(e + g * 27, g, s, (12, 12, 12), berry)
            continue
        for q in (-1, 1):
            todo.append((e, W.unit(g + s * q * 0.66), s, n + 1))


def poplar(w, d, k):
    A = W.TEAMS[k % 3]
    B, C = T.after(A), T.after(A, 2)
    rng = np.random.default_rng(1300 + k)
    H = 650 - 50 * (k % 3)
    lean = T.round_about(d, k * 2.2)
    axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 20 * math.sin(2.6 * t)
    w.part = "trunk"
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 18)], lambda t: 27 * (1 - t) ** 0.8 + 4 + 14 * math.exp(-t * 14), 6, 40, A, thick=7, stagger=0.5)
    for i in range(24):                                         # boughs leave wide and turn up at once
        t = 0.13 + 0.74 * i / 24
        o = T.round_about(d, i * 2.39996 + k)
        out = (150 * math.sin(math.pi * (0.16 + 0.70 * t))) * (0.85 + 0.3 * rng.random())
        rise = min(260, (1 - t) * H * 0.62 + 40)
        p = lambda x: axis(t) + o * (10 + out * math.sin(min(1, x * 1.15) * math.pi / 2)) + d * rise * x ** 1.9
        w.part = "bough"
        w.rod([p(x) for x in np.linspace(0, 1, 11)], 14 * (1.1 - 0.6 * t), 13 * (1.1 - 0.6 * t), 34, A, normal=o, fill=0.92, taper=lambda x: 1.2 - 0.85 * x)
        w.part = "twig"
        for j in range(5):
            x = 0.36 + 0.14 * j
            g = W.unit(T.round_about(d, i * 2.4 + j * 2.4) * 0.8 + d * 1.2)
            w.plate(p(x) + g * 24, o, g, (4.5, 4.5, 46), A)
        if i % 5 == 0:
            w.sow(p(0.4) + d * 8, d, W.LEDGE)
    for q in range(1, 4):                                       # each tree carries three guests, at three heights
        t = 0.20 + 0.24 * q
        o = T.round_about(d, q * 2.39996 * 1.6 + k * 1.1)
        R = 112 - 9 * abs(q - 2) + 8 * math.sin(k + q)
        globe(w, axis(t) + o * (142 + 14 * math.sin(q * 2 + k)), R, k * 5 + q, B, C)
    w.part = "root"
    for j in range(6):
        o = T.round_about(d, j * math.tau / 6 + k)
        w.rod([T.ground(d, o, 26 + 88 * t, 4 + 16 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 11, 8, 23, A, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        b = T.ground(d, T.round_about(d, (j + 0.5) * math.tau / 6 + k), 132, 2)
        w.sow(b, b, W.BED)


def fallen(w):
    """Globes that came down in the wind and rolled, and berries round them."""
    dirs = [d for d in T.spread(80, 43, jitter=0.5) if (TREES @ d).max() < math.cos(0.33)][:6]
    for k, d in enumerate(dirs):
        C = W.TEAMS[k % 3]
        B = T.after(C)
        globe(w, d * (T.FLOOR + 84), 76, 90 + k, C, B)
        w.part = "berry"
        for i in range(9):
            o = T.round_about(d, i * 2.39996)
            c = T.ground(d, o, 84 + 9 * i, 11)
            for z in range(3):
                g = T.round_about(d, z * math.tau / 3 + i)
                w.plate(c + g * 6, W.unit(g + d * 0.5), np.cross(d, g), (15, 6, 12), C)


def build(w):
    for k, d in enumerate(TREES):
        poplar(w, d, k)
    fallen(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, leaf=W.TEAMS[0], shoot=W.TEAMS[2], berry=W.TEAMS[2], trunk=W.TEAMS[1], bough=W.TEAMS[1], twig=W.TEAMS[1], root=W.TEAMS[1])


D0 = TREES[2]
O0 = T.round_about(D0, 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 760 + O0 * 480).tolist(), "target": (D0 * 750).tolist(), "fov": 86},
    "globe": {"pos": (D0 * 850 + O0 * 330).tolist(), "target": (D0 * 780 + O0 * 60).tolist(), "fov": 80},
    "up": {"pos": (D0 * 540 + O0 * 170).tolist(), "target": (D0 * 960).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Probablysour", "membrane": "Snowdome", "cytoplasm": ("Cordial", "even"), "sky": "Saplings"}
FLORA = [
    {"species": "FrostFlower", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 0.9},
    {"species": "GreatCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Edelweiss", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BarnOwl", "Time"), ("BarnOwl", "Space"), ("WeaverBird", "Time"), ("WeaverBird", "Charge"), ("SugarGlider", "Mass"), ("Stag", "Time"), ("Silkmoth", "Charge"))]
HIVES = [("Bee Hive", "Time")]
