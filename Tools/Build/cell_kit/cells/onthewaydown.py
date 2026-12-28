"""A Prince Rupert's drop: a tear of glass with a long thin tail, squeezed hard on the outside and pulled tight inside, with a hammer bouncing off the fat end while somebody nips the tail.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onthewaydown"
SEED = 2677
NAME = "It Will Be Glass by the Time It Stops"
DESCRIPTION = "You drip hot glass into a bucket. That is all. The outside goes hard at once, and then the inside wants to go smaller, and it cannot, because the outside will not let it. So there it is, a tear with a tail, and it is holding on to itself with everything it has got. You can hit it with a hammer. You can hit it as hard as you like. The hammer comes off worse. But it has got a tail as thin as a hair, and if you nip that, just the end, just between your nails, the whole thing goes, from the tail to the nose, faster than a bullet, and all you have is sugar."
ORIGIN = {
    "maker": "somebody who dripped hot glass into a bucket, to see",
    "today": "the hammer has come down twice, and now somebody has got hold of the tail",
    "needs": "nobody to nip it",
}
GLASS, TIGHT, HAMMER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
NEAR = W.unit([-0.16, 0.10, -0.98])


def tail(t):
    """The tail, thin as a hair, going up and round and back: t from 0 at the drop to 1 at the end."""
    f = 0.5 * math.pi + 2.9 * t
    r = 560 + 330 * t - 60 * math.sin(math.pi * t)
    return np.array([r * math.cos(f) * 0.98, 500 + 330 * t - 720 * t ** 2.2 + 120 * math.sin(math.pi * t), 110 * math.sin(3.2 * t) - 60 * t + 40])


def drop(w):
    """The drop: a clear skin that is being squeezed, with the front let out, and the lines of the squeeze going round in it."""
    for j in range(17):
        h = -0.95 + 0.118 * j
        t = (h + 0.95) / 1.9
        r = 520 * math.sqrt(max(0.01, 1 - (h * 1.02) ** 2)) * (1 if h < 0.2 else 1 - 0.35 * ((h - 0.2) / 0.75) ** 1.5)
        y = -40 + 560 * h
        n = max(5, int(math.tau * r / 84))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            q = o * r + UP * y
            if np.linalg.norm(q) < 462:
                q = W.unit(q) * 462
            if W.unit(q) @ NEAR > 0.52:
                continue
            w.part = "glass"
            w.plate(q, W.unit([o[0], h, o[2]]), UP + o * -h, (math.tau * r / n * 0.9, 10, 74), GLASS if (i + j) % 5 else W.BLUE)
    for m in range(4):                                                       # holding on to itself with everything it has got
        r = 588 + 44 * m
        axis = W.unit([math.sin(m * 1.3) * 0.7, 1, math.cos(m * 1.9) * 0.7])
        a, b = W.tangent_pair(axis)
        n = 34
        for i in range(n):
            f = math.tau * i / n
            if (i + m) % 6 == 0:
                continue
            o = a * math.cos(f) + b * math.sin(f)
            q = o * r - UP * 40
            if W.unit(q) @ NEAR > 0.70:
                continue
            w.part = "squeeze"
            w.plate(q, o, np.cross(axis, o), (19, 15, math.tau * r / n * 0.86), TIGHT)
    for i in range(26):                                                      # and all of it pointing in
        d = W.fibonacci(26)[i]
        if d @ NEAR > 0.6 or d[1] > 0.75:
            continue
        a, b = W.tangent_pair(d)
        for e in range(3):
            f = math.tau * e / 3 + i
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "arrows"
            w.plate(d * 800 + o * 21, o, d + o * -0.42, (30, 13, 66), TIGHT)
        w.plate(d * 880, a, d, (15, 15, 84), TIGHT)


def string(w):
    pts = [tail(t) for t in np.linspace(0, 1, 46)]
    pts = [p if np.linalg.norm(p) > 500 else W.unit(p) * 500 for p in pts]
    for j in range(len(pts) - 1):
        d = pts[j + 1] - pts[j]
        c = (pts[j] + pts[j + 1]) / 2
        s = 46 * (1 - j / 45) ** 1.3 + 13
        if np.linalg.norm(c) < 1125:
            w.part = "tail"
            w.plate(c, NEAR, d, (s, s, np.linalg.norm(d) * 0.92), GLASS if j % 4 else W.BLUE)
    end = pts[-1]
    for e in (-1, 1):                                                        # two nails
        for k in range(5):
            c = end + np.array([-12.0 + 9 * k, (30 + 21 * k) * e, -34 - 24 * k])
            if np.linalg.norm(c) < 1130:
                w.part = "nails"
                w.plate(c, UP * e + np.array([-0.25, 0, 0]), [0.3, 0.35 * e, -1], (64 + 5 * k, 20, 30), HAMMER if k else W.BLUE)


def bits(w):
    """And what you get."""
    for i in range(130):
        t = 0.62 + 0.38 * ((i * 0.7549) % 1)
        d = W.fibonacci(130)[(i * 47) % 130]
        c = tail(t) + d * (70 + 120 * ((i * 0.5698) % 1))
        if 460 < np.linalg.norm(c) < 1120:
            w.part = "sugar"
            w.plate(c, d, W.tangent_pair(d)[0], (17, 11, 21), GLASS if i % 3 else W.BLUE)


def hammer(w):
    """The hammer, coming off worse."""
    head = np.array([590.0, -560, -360])
    look = W.unit([-0.72, 0.60, 0.34])
    side = W.unit(np.cross(look, UP))
    up = np.cross(side, look)
    for j in range(5):
        r = 96 if j in (0, 1) else 74
        for i in range(8):
            f = math.tau * (i + 0.5 * (j % 2)) / 8
            o = side * math.cos(f) + up * math.sin(f)
            c = head + look * (80 - 56 * j) + o * r
            if 450 < np.linalg.norm(c) < 1130:
                w.part = "hammer"
                w.plate(c, o, look, (math.tau * r / 8 * 0.88, 28, 52), HAMMER if (i + j) % 6 else W.BLUE)
    for i in range(9):
        r = 72 * math.sqrt((i + 0.5) / 9)
        f = i * W.GOLDEN
        w.plate(head + look * 116 + (side * math.cos(f) + up * math.sin(f)) * r, look, up, (44, 16, 44), HAMMER)
    grip = W.unit([0.42, -0.10, -0.90])
    for k in range(9):
        c = head - look * 40 + grip * (120 + 62 * k)
        if np.linalg.norm(c) < 1130:
            w.part = "handle"
            w.plate(c, up, grip, (46, 34, 56), W.BLUE if k % 3 else HAMMER)
    for i in range(16):                                                      # clang
        f = math.tau * i / 16
        o = side * math.cos(f) + up * math.sin(f)
        for k in range(2 + i % 2):
            c = head + look * 150 + (o + look * 0.35) * (120 + 62 * k)
            if 560 < np.linalg.norm(c) < 1130:
                w.part = "clang"
                w.plate(c, up, o + look * 0.35, (15, 12, 46), HAMMER)


def build(w):
    hammer(w)
    string(w)
    drop(w)
    bits(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nails", "hammer", "clang", "tail", "handle", "arrows", "squeeze", "glass", "sugar")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([230, -480, -1040], [110, -110, -40], 112),
    "front": eye([-150, 190, -1140], [-20, 0, 0], 118),
    "tail": eye([-1010, 330, -520], [-420, 330, 0], 104),
    "above": eye([360, 1040, -330], [0, 100, 0], 106),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Palazzo", "cytoplasm": ("Splinter", "even"), "sky": "Recitals"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Moth", "Space", 4), ("Gecko", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
