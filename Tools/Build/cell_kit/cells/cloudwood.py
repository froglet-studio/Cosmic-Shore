"""An elfin wood just under a sea of cloud, where nothing is ever dry.

The trees are low, so bent that a bough of one rests on the next, and carry more moss than leaf. A pilot has three
storeys: the crooked arches, the lit gap over them, and the cloud, which is one sheet of rollers with holes torn in it
where the tallest crowns come through.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "cloudwood"
SEED = 161
NAME = "Cloud Wood"
DESCRIPTION = "Crooked, moss hung trees lean on each other under a rolling sheet of cloud. Duck through the arches, or climb out of a hole in the cloud and skim the top."
ORIGIN = {
    "maker": "living trees that drink cloud, so slow and so wet that whatever they touch they join",
    "today": "MossCampion and BeardLichen grow on a braid that is there; a cell has no weather, only its membrane",
    "needs": "a cloud: cytoplasm that gathers in a sheet at one height, thins where plants drink it and parts for a vessel",
}
TREES = T.spread(24, 21, jitter=0.6)
CLOUD = 905.0
HOLES = [k for k in range(len(TREES)) if k % 4 == 0]


def crooked(d, k):
    """A trunk that has changed its mind several times."""
    H = 455 if k in HOLES else (250, 300, 215)[k % 3]
    a, b = T.round_about(d, k * 2.4), T.round_about(d, k * 2.4 + 1.6)
    return H, lambda t: d * (T.FLOOR + 4 + H * t) + a * (56 * math.sin(2.7 * t) + 24 * math.sin(7 * t + k)) * min(1, 3 * t) + b * 34 * math.sin(5 * t + 2 * k) * min(1, 3 * t)


def moss(w, c, up, go, r, dom, k):
    """A cushion on the upper side of a bough and a beard under it."""
    s = np.cross(go, up)
    for m in (-1, 1):
        w.plate(c + W.unit(up + s * m * 0.75) * (r + 3.5), W.unit(up + s * m * 0.75), go, (r * 1.25 + 4, 5, 17), W.BLUE if (k + m) % 5 == 0 else dom)
    if k % 2:
        L = 22 + 20 * abs(math.sin(k * 1.7))
        w.plate(c - up * (r + 3 + L / 2), s if k % 4 == 1 else go, -up, (7, 1.8, L), dom)
        if k % 4 == 1:
            w.plate(c - up * (r + 5 + L * 1.32), go, -up, (4, 1.6, L * 0.55), W.BLUE)


def tree(w, d, k, dom, rng):
    H, p = crooked(d, k)
    r = 17 + 0.02 * H
    path = [p(t) for t in np.linspace(0, 1, 22)]
    w.part = "trunk"
    T.stem(w, path, lambda t: r * (1.05 - 0.50 * t + 0.7 * math.exp(-t / 0.07)), 7, 27, lambda q, i: W.BLUE if (3 * i + q) % 11 == 0 else dom, thick=5.5, twist=2.2, stagger=0.5)
    w.part = "bough"
    order = np.argsort(-(TREES @ d))[1:4]
    for j, other in enumerate(order):                                # each bough rests on a neighbour's shoulder
        if other < k and k in np.argsort(-(TREES @ TREES[other]))[1:4]:
            continue
        a = p(0.62 + 0.10 * j)
        _h, q = crooked(TREES[other], other)
        b = q(0.55)
        lift = 40 + 24 * math.sin(k + j)
        s = W.unit(np.cross(a, b))
        f = lambda t: a + (b - a) * t + W.unit(a + b) * (lift * 4 * t * (1 - t) + 17 * math.sin(9 * t + k)) + s * 26 * math.sin(6 * t + j) * math.sin(math.pi * t)
        arm = W.resample([f(t) for t in np.linspace(0.05, 0.95, 40)], 24)
        n = len(arm) - 1
        two = W.TEAMS[other % 3]
        for i in range(n):
            go = W.unit(arm[i + 1] - arm[i])
            c = (arm[i] + arm[i + 1]) / 2
            t = i / n
            wide = 15 - 14 * t * (1 - t)
            own = dom if t < 0.5 else two
            w.part = "bough"
            w.add(c, W.frame(go, c), (wide, wide * 0.85, 21.5), own)
            w.part = "moss"
            up = W.unit(W.unit(c) - go * np.dot(W.unit(c), go))
            moss(w, c, up, go, wide / 2, own, i + k)
        c = arm[n // 2]
        w.sow(c + W.unit(c) * 14, W.unit(c), W.LEDGE)
        w.sow(arm[n // 3] - W.unit(c) * 12, W.unit(c), W.WATER)
    w.part = "crown"
    top = p(1.0)
    m = 30 if k in HOLES else 22
    goals = [top + W.unit(d * rng.uniform(-0.05, 0.75) + T.round_about(d, rng.uniform(0, math.tau))) * rng.uniform(40, 150 if k in HOLES else 125) for _ in range(m)]
    q = T.reach(rng, [p(0.93), top], goals, 23, kill=0.9, hold=0.3, shy=0.75)
    T.limbs(w, q, lambda v: 4.0 + 2.6 * v ** 0.55, dom)
    for i, (tip, v) in enumerate(T.ends(q)):
        for j in range(4):
            o = T.round_about(d, j * math.tau / 4 + i)
            g = W.unit(o + v * 0.4 + d * 0.15)
            w.plate(tip + g * 14, W.unit(d + o * 0.3), g, (14, 2.4, 20), W.BLUE if (i + j) % 8 == 0 else dom)
    w.part = "root"
    for j in range(8):
        o = T.round_about(d, j * math.tau / 8 + k)
        s = np.cross(d, o)
        w.rod([T.ground(d, W.unit(o + s * 0.3 * math.sin(5 * t + j)), r * 1.3 + 105 * t, 4 + 26 * (1 - t) ** 2 + 6 * math.sin(6 * t + j) ** 2) for t in np.linspace(0, 1, 7)], 11, 9, 20, dom, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
        if j % 3 == 1:
            b = T.ground(d, W.unit(o + s * 0.4), r + 104, 2)
            w.sow(b, b, W.BED)


def roll(d):
    return math.sin(5.2 * d[0] + 2.1 * d[1]) + 0.8 * math.sin(6.4 * d[1] - 3.0 * d[2] + 1) + 0.6 * math.sin(8.5 * d[2] + 4 * d[0])


def cloud(w):
    """Rollers in rows: each row a lip curling over, thick where the roll is high, nothing where it is low."""
    w.part = "cloud"
    lift = lambda d: CLOUD + 34 * roll(d)
    bank = lambda d: W.TEAMS[(int(np.argmax(TREES @ d)) + 2) % 3]      # never the colour of the tree under it
    for i, d in enumerate(W.fibonacci(4300)):
        h = roll(d)
        if h < 0.05 or any(np.dot(d, TREES[k]) > 0.972 for k in HOLES):
            continue
        u, v = W.tangent_pair(d)                                    # each scrap lies along the slope of its roller
        slope = u * (lift(W.unit(d + u * 0.03)) - lift(d)) + v * (lift(W.unit(d + v * 0.03)) - lift(d))
        slope /= 0.03 * CLOUD
        f = W.unit(d - slope * 2.2)
        go = np.cross(d, W.unit(slope))
        size = min(1.0, 0.42 + 0.42 * h)
        w.plate(d * lift(d), f, go, (44 * size, 4 + 7 * size, 50 * size), bank(d) if h > 0.35 or i % 2 else W.BLUE)
        if h > 1.25 and i % 2:                                      # the tops pile up
            w.plate(d * (lift(d) + 24), W.unit(d + slope), go, (26, 9, 30), W.BLUE if i % 4 == 1 else bank(d))


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3], w.rng)
    cloud(w)
    pale, moss, wood = W.TEAMS
    # the cloud is cyan with violet banks in it, and every tree one brown
    detail.paint(w, cloud=lambda p, i: moss if math.sin(p[0] / 260) + math.sin(p[1] / 260 + 1) + math.sin(p[2] / 260 + 2) > 0.45 else pale, moss=moss, crown=moss, trunk=wood, bough=wood, root=wood)


A = TREES[HOLES[1]]
UA, VA = W.tangent_pair(A)
B = TREES[5]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "arches": {"pos": (W.unit(B + T.round_about(B, 1) * .42) * 600).tolist(), "target": (W.unit(B - T.round_about(B, 1) * .2) * 640).tolist(), "fov": 90},
    "gap": {"pos": (W.unit(B + T.round_about(B, 2) * .6) * 790).tolist(), "target": (W.unit(B - T.round_about(B, 2) * .4) * 790).tolist(), "fov": 88},
    "hole": {"pos": (W.unit(A + UA * .42) * 1060).tolist(), "target": (A * 860).tolist(), "fov": 78},
}
PARTS = {"nucleus": "Henlegs", "membrane": "Onestickplease", "cytoplasm": ("Airdrop", "layers"), "sky": "Umbrellas"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 22, "cap": 32, "sites": W.WATER, "scale": 0.8},
    {"species": "MossCampion", "element": "Time", "count": 18, "cap": 26, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Rosette", "element": "Space", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Time", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.6},
    {"species": "Fiddlehead", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.1},
    {"species": "GhostBells", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.2},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("Toucan", "Mass"), ("Hummingbird", "Charge"), ("Silkmoth", "Time"), ("Glasscud", "Time"), ("Wisp", "Charge"))]
HIVES = []
