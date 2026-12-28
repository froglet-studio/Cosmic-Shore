"""One tree, and the whole cell is inside its crown.

Its roots hold the core in a closed fist, its trunk goes up on one side, and from there the boughs run out and round
until they meet on the far side. The crown is grown, not drawn: thirteen hundred places near the rim ask for a leaf and
the wood finds its own way to each, so the great limbs lie along the rim like roads and the small ones fill between.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "onetree"
SEED = 151
NAME = "One Tree"
DESCRIPTION = "A single tree grips the core and closes its crown around the whole cell. Follow a root to the trunk, climb it, then ride one bough all the way round to the far side."
ORIGIN = {
    "maker": "one living tree that had a whole cell to itself, and grew until its boughs met behind it",
    "today": "a flora has a cap on its prisms and one crystal at its heart, so none can grow to the size of a cell",
    "needs": "a giant plant that is a colony of limbs, each with a crystal of its own, sharing one trunk",
}
UP = W.unit(np.array([0.28, 0.90, 0.33]))
X, Y = W.tangent_pair(UP)


def side_of(p):
    """Which great limb, 0 to 5, owns the ground under p."""
    a = math.atan2(float(np.dot(p, Y)), float(np.dot(p, X)))
    z = float(np.dot(W.unit(p), UP))
    return int(((a + 0.5 * z) % math.tau) / math.tau * 6) % 6


def trunk_path(t):
    return UP * (T.FLOOR + 14 + 316 * t) + X * 26 * math.sin(3.4 * t) + Y * 16 * math.sin(5 * t)


def build(w):
    rng = w.rng
    w.part = "trunk"
    path = [trunk_path(t) for t in np.linspace(0, 1, 14)]
    flute = lambda t, a: 1 + 0.55 * math.exp(-t / 0.20) * max(0, math.cos(5 * a)) ** 2
    T.stem(w, path, lambda t: 84 - 22 * t + 34 * math.exp(-t / 0.10), 18, 35, lambda k, i: W.BLUE if (i * 5 + k * 3) % 16 == 0 else W.TEAMS[i // 6], thick=9, twist=1.3, stagger=0.5, flute=flute, fill=0.90,
           skip=lambda t, a, k, i: 1 <= k <= 4 and i in (2, 3, 11, 12))
    # the crown: six limbs leave the trunk and share out the rim
    goals = []
    for d in W.fibonacci(1150):
        z = float(np.dot(d, UP))
        if rng.uniform() < 0.93:
            goals.append(d * (rng.uniform(850, 1125) if z > -0.86 else rng.uniform(930, 1120)))
    goals = np.array(goals)
    who = np.array([side_of(p) for p in goals])
    head = path[-1]
    woods = []
    for s in range(6):
        a = (s + 0.5) * math.tau / 6
        o = X * math.cos(a) + Y * math.sin(a)
        start = [head + (o * 52 - UP * 20) + (o * 0.62 + UP * 0.78) * 44 * j + o * 5.5 * j * j for j in range(5)]
        woods.append(T.reach(rng, start, goals[who == s], 44, kill=1.05, hold=0.75, shy=0.72))
    w.part = "bough"
    for s, q in enumerate(woods):
        T.limbs(w, q, lambda v: 5.2 + 3.7 * v ** 0.56, W.TEAMS[s % 3], flat=0.85, fill=0.93)
    w.part = "leaf"
    count = 0
    for s, q in enumerate(woods):
        for tip, v in T.ends(q):
            up = W.unit(tip)
            for j in range(5):
                f = W.unit(v * 0.75 + T.round_about(up, j * math.tau / 5 + count) - up * 0.18)
                T.leaf(w, tip + f * 7, f, up, 58, 34, W.TEAMS[s % 3], fold=0.30, rib=W.BLUE if (j + count) % 4 == 0 else None)
            count += 1
            if count % 7 == 0:
                w.sow(tip - up * 20, -up, W.WATER)
            elif count % 7 == 3:
                w.sow(tip + v * 30 - up * 6, -up, W.LEDGE)
    # the fist: roots leave the trunk, fork, and close on the far side
    w.part = "root"
    ground_goals = np.array([d * (T.FLOOR + 10) for d in W.fibonacci(330) if np.dot(d, UP) < 0.93])
    gw = np.array([side_of(p) for p in ground_goals])
    for s in range(6):
        a = (s + 0.5) * math.tau / 6 + 0.25
        o = X * math.cos(a) + Y * math.sin(a)
        start = [T.ground(UP, o, 104 + 34 * j, 34 * math.exp(-j / 2.0) + 6) for j in range(4)]
        q = T.reach(rng, start, ground_goals[gw == s], 36, kill=1.0, hold=0.65, shy=0.8)
        for n in range(len(q.P)):                                    # a root keeps to the ground, a thick one stands higher
            q.P[n] = W.unit(q.P[n]) * max(np.linalg.norm(q.P[n]) if n < 4 else 0, 419 + 0.5 * math.hypot(36, 1.3 * (7.0 + 4.6 * q.load[n] ** 0.55)))
        T.limbs(w, q, lambda v: 7.0 + 4.6 * v ** 0.55, W.TEAMS[s % 3], flat=0.8, fill=0.92)
        for i, (tip, v) in enumerate(T.ends(q)):
            if i % 2 == 0:
                b = W.unit(tip + v * 34) * (T.FLOOR + 2)
                w.sow(b, b, W.BED)
    for j in range(4):
        o = T.round_about(UP, j * 1.7 + 0.4)
        c = trunk_path(0.35 + 0.13 * j)
        w.sow(c + o * 92, W.unit(o + UP * 0.4), W.CLIMB)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, bough=W.TEAMS[1], leaf=W.TEAMS[0], root=W.TEAMS[2], trunk=W.TEAMS[2])


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 10, "radius": 1130, "distance": 0.86, "centreOrigin": True, "fov": 48},
    "trunk": {"pos": (UP * 620 + X * 470 + Y * 160).tolist(), "target": (UP * 640).tolist(), "fov": 84},
    "bough": {"pos": (W.unit(X + UP * 0.35) * 800).tolist(), "target": (W.unit(X * 0.4 + Y + UP * 0.1) * 880).tolist(), "fov": 90},
    "fist": {"pos": (W.unit(X - UP * 0.4 + Y * .2) * 690).tolist(), "target": (W.unit(X * .4 - UP + Y * .3) * 480).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Roundtable", "membrane": "Nextplease", "cytoplasm": ("Samara", "even"), "sky": "Highplace"}
FLORA = [
    {"species": "LeafSpray", "element": "Time", "count": 14, "cap": 18, "sites": W.LEDGE, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 16, "cap": 24, "sites": W.LEDGE, "scale": 0.8},
    {"species": "GlowThreads", "element": "Time", "count": 14, "cap": 20, "sites": W.WATER, "scale": 1.2},
    {"species": "Rosette", "element": "Mass", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Space", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.7},
    {"species": "Fiddlehead", "element": "Time", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.4},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Time"), ("SugarGlider", "Space"), ("BarnOwl", "Mass"), ("Toucan", "Charge"), ("Silkmoth", "Time"), ("Beetle", "Mass"), ("Weaver", "Time"))]
HIVES = [("Bee Hive", "Mass")]
