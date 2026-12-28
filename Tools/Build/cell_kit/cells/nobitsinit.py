"""A juicer: half an orange coming down on the ribbed dome that the core sits in, the ring of teeth that keeps the pips, the moat of juice, and the drops thrown out.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nobitsinit"
SEED = 2293
NAME = "With Bits In"
DESCRIPTION = "Lean on it. The core is under the pointed thing in the middle, the glass one, with ribs, that looks like a church. Half an orange is coming down on it, and it is going to be turned, first that way, and then this way, by somebody still in a dressing gown. There are eleven rooms in it. Every room is full of tiny bags and every bag has a drop in it, and you can fly up into them before the roof of the church does. The juice goes down the outside in between the ribs. The pips cannot get past the teeth, look at them all in a row there with their tails up. It stings if you have cut yourself. Five of these for one small glass, and he drank it standing up, in one go. No, not the smooth one. With bits in."
ORIGIN = {
    "maker": "a hillside near Valencia, and a very small kitchen in Paris",
    "today": "seven in the morning, bare feet",
    "needs": "something soft with rooms full of water, and a hard thing with corners to turn it on",
}
FRUIT, GLASS, DROP = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
C = np.array([60.0, 640.0, -20.0])                                           # the middle of the cut face, up above
D = W.unit([0.16, -0.96, 0.22])                                              # the way that the cut face looks, down and a little out
U, V = W.tangent_pair(D)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def rh(f):
    return np.array([math.cos(f), 0.0, math.sin(f)])


def dome(w):
    """The dome of glass over the core: sixteen ribs coming to a point, a groove between each; and its skirt, the teeth, the moat and the lip."""
    K = 16
    for k in range(K):
        for i in range(12):
            t = (i + 0.5) / 12
            f = math.tau * k / K + 0.25 * t
            r, y = 505 * math.cos(t * 1.50) ** 0.8, -170 + 690 * math.sin(t * 1.50)
            r2, y2 = 505 * math.cos((t + 0.02) * 1.50) ** 0.8, -170 + 690 * math.sin((t + 0.02) * 1.50)
            if i > 7 and k % 2:
                continue
            m = np.linalg.norm([r, y])
            if m < 470:
                r, y, r2, y2 = (q * 470 / m for q in (r, y, r2, y2))
            p, q = rh(f) * r + UP * y, rh(f + 0.005) * r2 + UP * y2
            g = W.unit(q - p)
            side = np.cross(g, rh(f))
            for e in (-1, 1):
                a = W.unit(np.cross(side, g)) * (1 if float(np.cross(side, g) @ p) > 0 else -1)
                c = p + side * e * 19 + a * 16
                if ok(c):
                    w.part = "rib"
                    w.plate(c, a + side * e * 0.75, g, (40, 13, 58), W.BLUE if k % 4 == 0 else GLASS)
    for i in range(3):                                                       # the skirt
        r, y = 560 + 74 * i, -235 - 62 * i
        m = int(math.tau * r / 86)
        for j in range(m):
            f = math.tau * j / m
            p = rh(f) * r + UP * y
            if ok(p):
                w.part = "skirt"
                w.plate(p, UP * 0.8 + rh(f) * 0.6, rh(f) * 0.8 - UP * 0.6, (math.tau * r / m * 0.92, 13, 88), W.BLUE if (i + j) % 5 == 0 else GLASS)
    for j in range(44):                                                      # the teeth
        f = math.tau * j / 44
        for i in range(3):
            p = rh(f) * (790 + 6 * i) + UP * (-392 + 52 * i)
            if ok(p):
                w.part = "tooth"
                w.plate(p, rh(f), UP, (50 - 12 * i, 20, 48), W.BLUE if i == 2 else GLASS)
    for i in range(4):                                                       # the wall of the dish, with a spout
        for j in range(60):
            f = math.tau * j / 60
            out = 70 * math.exp(-((f - 1.2) / 0.2) ** 2)
            p = rh(f) * (950 + 12 * i + out * i / 3) + UP * (-540 + 78 * i)
            if ok(p, 446, 1165):
                w.part = "dish"
                w.plate(p, rh(f), UP, (math.tau * 950 / 60 * 0.92, 13, 72), W.BLUE if i == 3 else GLASS)


def orange(w):
    """Half an orange: the peel with its pores, the white, and eleven rooms with thin walls and little bags that point to the middle."""
    R = 400.0
    rows = 7
    for i in range(rows):
        t = (i + 0.5) / rows * 1.42
        r = R * math.cos(t)
        m = max(6, int(math.tau * r / 80))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = U * math.cos(f) + V * math.sin(f)
            n = d * math.cos(t) - D * math.sin(t)
            p = C + n * R
            if ok(p):
                w.part = "peel"
                w.plate(p, n, d * math.sin(t) + D * math.cos(t), (math.tau * r / m * 0.93, 16, R * 1.42 / rows * 0.92), FRUIT if (i * 5 + j * 3) % 11 else W.BLUE)
    for j in range(38):                                                      # the white, at the cut
        f = math.tau * j / 38
        d = U * math.cos(f) + V * math.sin(f)
        p = C + d * 372 + D * 10
        if ok(p):
            w.part = "white"
            w.plate(p, D, d, (56, 14, 40), W.BLUE)
    for k in range(11):
        f0 = math.tau * k / 11
        for i in range(6):
            d = U * math.cos(f0) + V * math.sin(f0)
            p = C + d * (60 + 52 * i) + D * 14
            if ok(p):
                w.part = "white"
                w.plate(p, D, d, (13, 26, 49), W.BLUE)
        for i in range(4):
            r = 118 + 68 * i
            n = (1, 2, 3, 4)[i]
            for j in range(n):
                f = f0 + math.tau / 11 * (j + 0.5 + 0.5 * 0) / n
                f = f0 + math.tau / 11 * (0.12 + 0.76 * (j + 0.5) / n)
                d = U * math.cos(f) + V * math.sin(f)
                p = C + d * r + D * (6 + 10 * ((i + j) % 2))
                if ok(p):
                    w.part = "bag"
                    w.plate(p, D + d * 0.15, d, (max(20, math.tau * r / 11 * 0.70 / n), 24, 60), FRUIT)


def juice(w):
    """The juice: running down between the ribs, lying in the dish with pips in it, and flying off the edge of the orange in drops with tails."""
    rng = np.random.default_rng(SEED)
    for k in range(16):
        for i in range(8):
            t = 0.72 - 0.085 * i
            f = math.tau * (k + 0.5) / 16 + 0.25 * t
            r, y = 505 * math.cos(t * 1.50) ** 0.8, -170 + 690 * math.sin(t * 1.50)
            p = rh(f) * r + UP * y
            p = p * max(1.0, 466 / np.linalg.norm(p))
            if ok(p) and rng.random() < 0.72:
                w.part = "run"
                w.plate(p, p, UP - rh(f) * 0.4, (30, 14, 62), DROP)
    for i in range(240):
        f, r = i * 2.39996, 300 + 39 * math.sqrt(i)
        p = rh(f) * r + UP * (-600 + 12 * math.sin(r / 34))
        if ok(p, 600) and r < 920:
            w.part = "pool"
            w.plate(p, UP + rh(f) * 0.2 * math.cos(r / 34), rh(f), (62, 11, 62), W.BLUE if int(r / 70) % 3 == 0 else DROP)
    for i in range(9):
        f = 0.6 + 0.63 * i
        c = rh(f) * 735 + UP * -430
        for j in range(3):
            p = c + (rh(f + 1.2) * 0.5 + UP * 0.8) * (j - 1) * 34
            if ok(p):
                w.part = "pip"
                w.plate(p, rh(f), rh(f + 1.2) * 0.5 + UP * 0.8, ((30, 40, 18)[j], 24, 34), W.BLUE)
    for k in range(70):
        f = rng.uniform(0, math.tau)
        t = rng.uniform(0.1, 1)
        d = U * math.cos(f) + V * math.sin(f)
        tw = np.cross(D, d)
        p = C + d * (430 + 420 * t) + tw * 260 * t + UP * (90 * t - 560 * t * t)
        g = d * 0.8 + tw * 0.7 + UP * (0.2 - 1.6 * t)
        if ok(p, 600):
            w.part = "drop"
            w.plate(p, W.tangent_pair(W.unit(g))[0], g, (28, 24, 40), DROP)
            q = p - W.unit(g) * 48
            if ok(q, 600):
                w.plate(q, W.tangent_pair(W.unit(g))[0], g, (12, 12, 44), W.BLUE)


def build(w):
    dome(w)
    orange(w)
    juice(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bag", "white", "peel", "rib", "tooth", "skirt", "dish", "pip", "run", "pool", "drop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([240, 130, 1090], [20, 120, 0], 116),
    "orange": eye([420, 60, 800], [80, 600, 0], 104),
    "dish": eye([-760, -60, 700], [40, -330, 40], 108),
    "above": eye([-500, 960, 260], [60, 60, 0], 112),
}
PARTS = {"nucleus": "Burger", "membrane": "Mindbelow", "cytoplasm": ("Slicing", "streams"), "sky": "Asagreed"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 3), ("Beetle", "Charge", 4), ("Gecko", "Time", 3), ("Hippo", "Mass", 1))]
HIVES = []
