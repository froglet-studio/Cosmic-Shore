"""The spring after a fire: a hundred year wood standing dead and pale, and the ground under it all in flower.

What burns is the soft of a tree, so what stands is shells: open down one side, broken at the top, some with an ember
still in the heart. The standing dead are all gold, the fallen all
blue, and what flowers is violet, so new growth is told from old at any distance.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "afterfire"
SEED = 141
NAME = "After the Fire"
DESCRIPTION = "A burnt forest stands hollow over a floor of new flowers. Climb inside the open trunks, but mind the embers that still glow at their hearts."
ORIGIN = {
    "maker": "a fire that ate the soft of a forest and left the shells, and plants whose seed waits in the ground for that",
    "today": "a withered flora leaves its braids as spent mass; seeds land near a parent and never wait for a change",
    "needs": "seed that sleeps in the shore of a cell until a great deal of mass is lost there, then comes up all at once",
}
SNAGS = T.spread(26, 5, jitter=0.7)
LOGS = T.spread(13, 15, jitter=0.4)


def snag(w, d, k, rng):
    dead = W.TEAMS[k % 3]
    H = (560, 380, 620, 450, 300)[k % 5]
    r = 17 + H * 0.040
    split = k % 3 == 1                                             # lightning went down this one: open from end to end
    lean = T.round_about(d, k * 1.9)
    p = lambda t: d * (T.FLOOR + 3 + H * t) + lean * (0.09 * H * t * t + 7 * math.sin(6 * t + k))
    path = [p(t) for t in np.linspace(0, 1, 20)]
    burn = (k * 1.3) % math.tau
    n = 8
    jag = [0.66 + 0.34 * abs(math.sin(i * 2.3 + k)) for i in range(n)]

    def skip(t, a, row, i):
        off = abs((a - burn - 0.9 * t + math.pi) % math.tau - math.pi)
        wide = 0.95 * math.exp(-((t - 0.16) / 0.20) ** 2) + 0.62 * math.exp(-((t - 0.70) / 0.16) ** 2)
        if split and off < 0.62:
            return True
        return off < wide or t > jag[i] or (row * 3 + i * 7 + k) % 19 == 0
    w.part = "shell"
    T.stem(w, path, lambda t: r * (1 - 0.56 * t + 0.75 * math.exp(-t / 0.06)), n, 38, lambda row, i: W.BLUE if (row * 2 + i * 5 + k) % 13 == 0 else dead, thick=4, twist=0.9, stagger=0.5, skip=skip, fill=0.90)
    w.part = "stub"
    for j in range(7):
        t = 0.34 + 0.09 * j
        c = p(t)
        o = T.round_about(d, j * W.GOLDEN + k)
        g = W.unit(o + d * (0.05 + 0.3 * (j % 2)))
        L = (118 - 9 * j) * (0.65 + 0.35 * math.sin(j * 2 + k))
        m = c + g * (r * (1 - 0.56 * t) + 4)
        w.rod([m + g * L * x - d * 24 * x * x for x in np.linspace(0, 1, 5)], 9, 8, 22, dead, taper=lambda x: 1.2 - 0.8 * x)
    if k % 2 == 0:                                                # the heart still burns
        w.part = "ember"
        for j in range(7):
            c = p(0.07 + 0.035 * j)
            o = T.round_about(d, j * 2.4)
            w.plate(c + o * r * 0.34, o, W.unit(d + o * 0.3), (6, 5, 15), dead, W.DANGER)
    w.part = "root"
    for j in range(7):
        o = T.round_about(d, j * math.tau / 7 + k)
        w.rod([T.ground(d, W.unit(o + np.cross(d, o) * 0.2 * math.sin(5 * t + j)), r * 1.6 + 92 * t, 3 + 25 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 12, 9, 21, dead, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
    o = T.round_about(d, burn)
    w.sow(p(0.52) - o * (r + 6), W.unit(d * 0.4 - o), W.CLIMB)


def log(w, d, k):
    """A trunk that fell, open along the top, with its plate of roots."""
    o = T.round_about(d, k * 2.1)
    L = 330 + 60 * math.sin(k)
    r = 30
    path = [T.ground(d, o, L * (t - 0.5), r + 13) for t in np.linspace(0, 1, 16)]
    skip = lambda t, a, row, i: (i == (row // 3 + k) % 8) or (i + 2 * row + k) % 11 == 0
    w.part = "log"
    T.stem(w, path, lambda t: r * (1.1 - 0.3 * t), 8, 36, lambda row, i: W.TEAMS[k % 3], thick=6, skip=skip, fill=0.9)
    w.part = "plate"
    c, g = path[0], W.unit(path[0] - path[1])
    for j in range(9):
        q = T.round_about(g, j * math.tau / 9)
        w.rod([c + q * (r * 0.8 + 62 * t) + g * (12 + 16 * t * t) for t in (0, 0.33, 0.66, 1)], 8, 7, 20, W.TEAMS[k % 3], taper=lambda t: 1.2 - 0.8 * t)
    m = path[8]
    w.sow(m + W.unit(m) * (r + 7), W.unit(m), W.LEDGE)


def fireweed(w, foot, d, h, dom, k):
    """A spike of flower: leaves below, bells in fours, buds at the tip."""
    w.rod([foot + d * h * t for t in np.linspace(0, 1, 4)], 3.4, 3.4, h / 3.2, dom)
    rows = 7
    for j in range(rows):
        t = 0.34 + 0.62 * j / (rows - 1)
        s = h * 0.135 * (1.25 - 0.95 * (t - 0.34) / 0.62)
        for i in range(3 if j < rows - 1 else 1):
            o = T.round_about(d, i * math.tau / 3 + j * 1.05 + k)
            g = W.unit(o + d * 0.45)
            w.plate(foot + d * h * t + g * s * (0.95 if j < rows - 1 else 0.1), W.unit(d - o * 0.45), g, (s * 1.05, 2.2, s * 1.35), dom if j < rows - 1 else W.BLUE)
    for i in range(3):
        o = T.round_about(d, i * math.tau / 3 + k)
        g = W.unit(o + d * 0.9)
        w.plate(foot + d * h * 0.12 + g * h * 0.2, W.unit(d - o * 0.9), g, (h * 0.07, 2.2, h * 0.31), dom)


def build(w):
    for k, d in enumerate(SNAGS):
        snag(w, d, k, w.rng)
    for k, d in enumerate(LOGS):
        log(w, d, k)
    w.part = "fireweed"
    n = 0
    for k, d in enumerate(T.spread(72, 25, jitter=0.9)):            # it comes up in drifts, tallest in the middle
        dom = W.TEAMS[(int(np.argmax(SNAGS @ d)) + 1 + k % 2) % 3]
        for j in range(3):
            o = T.round_about(d, j * 2.2 + k)
            foot = T.ground(d, o, 5 + 38 * j, 2)
            fireweed(w, foot, W.unit(W.unit(foot) + o * 0.10 * j), 150 - 30 * j + 30 * math.sin(k * 1.7), dom, k + j)
            n += 1
        if k % 2 == 0:
            b = T.ground(d, T.round_about(d, k + 3.6), 62, 2)
            w.sow(b, b, W.BED)
    detail.paint(w, shell=W.TEAMS[2], stub=W.TEAMS[2], root=W.TEAMS[2], ember=W.TEAMS[2], log=W.TEAMS[0], plate=W.TEAMS[0], fireweed=W.TEAMS[1])


A = SNAGS[4]
UA, VA = W.tangent_pair(A)
B = SNAGS[2]
UB = T.round_about(B, 2 * 1.3 + 0.14)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 1.02, "centreOrigin": True, "fov": 88},
    "shell": {"pos": (B * 560 + UB * 170).tolist(), "target": (B * 610).tolist(), "fov": 84},
    "flowers": {"pos": (W.unit(A + UA * 0.5) * 505).tolist(), "target": (W.unit(A + VA * .3) * 540).tolist(), "fov": 88},
    "over": {"pos": (W.unit(A + UA * .5 + VA * .3) * 900).tolist(), "target": (A * 560).tolist(), "fov": 80},
}
PARTS = {"nucleus": "Vultures", "membrane": "Spillikins", "cytoplasm": ("Cinders", "fountain"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Morel", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.5},
    {"species": "Fiddlehead", "element": "Time", "count": 18, "cap": 28, "sites": W.BED, "scale": 1.3},
    {"species": "PixieCup", "element": "Time", "count": 12, "cap": 22, "sites": W.LEDGE, "scale": 1.5},
    {"species": "Thistledown", "element": "Space", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.0},
    {"species": "ShelfStair", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Beetle", "Time"), ("Beetle", "Charge"), ("Hummingbird", "Space"), ("Rootvole", "Mass"), ("Wisp", "Time"))]
HIVES = [("Bee Hive", "Charge")]
