"""A ukulele in the middle of a strum: a small round-shouldered body with the core in its sound hole, four strings bowed out over it and each shaking its own way, a short neck with a hand making the only chord it knows, four pegs, and a flower stuck behind them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fourstrings"
SEED = 2523
NAME = "My Dog Has Fleas"
DESCRIPTION = "It has four strings and it is always a bit out. That is how it is meant to sound. The core is in the hole, and the strings go over the hole, and somebody has just been across all four of them with a thumb, so not one of them is where it is. Fly along a string and see. The hand up at the top is making the easy chord, the one with one finger, and the other three fingers are only there to look as if they are helping. You tune it by singing my dog has fleas. The dog has had the drops. Go in behind and look at the struts; there is hardly anything holding it together, it is mostly the noise. Everybody can play one song on it. It is always that song. The flower is from the holiday."
ORIGIN = {
    "maker": "somebody who had room for a guitar in their heart but not in their luggage",
    "today": "the last evening, on a balcony, all four strings going",
    "needs": "a hole for the sound to come out of, and one finger",
}
WOOD, HAND, STRING = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
FRONT, BACK = -190, 330


def half(y):
    """Half the width of the body at a height: a wide lower part, a waist and a smaller upper part."""
    if y < -870 or y > 640:
        return 0.0
    low = 760 * math.sqrt(max(0, 1 - ((y + 330) / 540) ** 2)) if y < 210 else 0
    high = 600 * math.sqrt(max(0, 1 - ((y - 325) / 315) ** 2)) if y > 10 else 0
    return (low ** 5 + high ** 5) ** 0.2


def outline(n=112):
    """The body's edge all the way round, evenly stepped."""
    ys = np.concatenate([np.linspace(-869, -860, 12), np.linspace(-859, 630, 700), np.linspace(630.5, 639.9, 12)])
    right = [np.array([half(y), y]) for y in ys]
    pts = np.array(right + [np.array([-p[0], p[1]]) for p in right[::-1]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    at = np.linspace(0, L[-1], n, endpoint=False)
    return np.stack([np.interp(at, L, pts[:, k]) for k in range(2)], axis=1), L[-1] / n


def body(w):
    edge, far = outline()
    n = len(edge)
    for i in range(n):                                                       # the bent sides, and the white line round the top
        p, q = edge[i], edge[(i + 1) % n]
        t = W.unit(np.array([*(q - edge[i - 1]), 0.0]))
        d = np.array([t[1], -t[0], 0])
        for k in range(6):
            z = FRONT + (k + 0.5) * (BACK - FRONT) / 6
            c = np.array([p[0], p[1], z])
            if 440 < np.linalg.norm(c) < 1150 and not (k in (2, 3) and i % 9 == 4):
                w.part = "side"
                w.plate(c, d, t, (82, 11, far * 0.93), STRING if k else W.BLUE)
    for y in np.arange(-838, 620, 57):                                       # the front, in long boards with the hole in it
        h = half(y) - 14
        for x in np.arange(-742, 760, 57):
            r = math.hypot(x, y)
            if abs(x) + 26 > h or r < 492:
                continue
            w.part = "front"
            w.plate([x, y, FRONT + 8], [0, 0, -1], [0, 1, 0], (54, 17, 54), WOOD)
    for r, c in ((462, W.BLUE), (486, STRING)):                              # rings round the hole
        m = int(math.tau * r / 46)
        for j in range(m):
            a = math.tau * j / m
            w.part = "rose"
            w.plate([r * math.cos(a), r * math.sin(a), FRONT - 8], [0, 0, -1], [math.cos(a), math.sin(a), 0], (42, 20, 19), c if j % 3 or c == W.BLUE else W.BLUE)
    for y in (-640, -520, 470):                                              # struts inside
        h = half(y) - 40
        w.part = "strut"
        w.rod([np.array([x, y, FRONT + 52]) for x in np.linspace(-h, h, 12)], 24, 40, 70, W.BLUE)
    for a in np.linspace(-0.5, 0.5, 5):
        w.part = "strut"
        w.rod([np.array([math.sin(a) * s, -math.cos(a) * s, BACK - 24]) for s in np.linspace(440, 800, 6)], 20, 30, 70, W.BLUE)


def string(k, t, shake=True):
    """A place on string k. t is 0 at the bridge and 1 at the nut."""
    y = -700 + 1690 * t
    x = (k - 1.5) * (62 - 16 * t)
    lift = 300 * math.exp(-(y / 430) ** 2)
    z = FRONT - 62 - lift
    if shake:
        e = (1, 2, 3, 2)[k]
        x += (30, 24, 20, 26)[k] * math.sin(math.pi * e * min(1, t / 0.83)) * (-1) ** k * (t < 0.83)
    return np.array([x, y, z])


def strings(w):
    for k in range(4):
        w.part = "string"
        w.rod([string(k, t) for t in np.linspace(0, 1, 44)], (19, 15, 13, 17)[k], (19, 15, 13, 17)[k], 37, STRING)
        w.part = "blur"                                                      # where it was a moment ago
        for i, t in enumerate(np.linspace(0.06, 0.80, 34)):
            a, b = string(k, t), string(k, t, False)
            p = b - (a - b) * 0.9
            if abs((a - b)[0]) > 10 and i % 3:
                w.plate(p, [0, 0, -1], string(k, t + 0.01) - string(k, t - 0.01), (7, 7, 30), W.BLUE)
    w.part = "bridge"
    for i in range(9):
        w.plate([(i - 4) * 50, -716, FRONT - 28], [0, 0, -1], [1, 0, 0], (66 - 4 * abs(i - 4), 50, 48), HAND)
    for k in range(4):
        w.plate(string(k, 0) + np.array([0, -12, -8]), [0, 0, -1], UP, (24, 34, 24), W.BLUE)


def neck(w):
    for i, y in enumerate(np.arange(664, 990, 41)):
        half_w = 122 - 18 * (y - 650) / 340
        for a in np.linspace(0, math.pi, 7):                                 # a round back
            d = np.array([math.cos(a), 0, math.sin(a)])
            w.part = "neck"
            w.plate(np.array([0, y, FRONT + 18]) + d * [half_w, 1, 78], [d[0] * 0.7, 0, d[2]], UP, (50, 14, 38), WOOD)
        w.part = "fret"
        for q in range(3):
            w.plate([(q - 1) * half_w * 0.64, y, FRONT], [0, 0, -1], UP, (half_w * 0.62, 14, 34), HAND if i % 2 else W.BLUE)
    for j in range(4):                                                       # the head, with its pegs
        y = 1010 + 31 * j
        for q in range(4):
            w.part = "head"
            w.plate([(q - 1.5) * (54 + 3 * j), y, FRONT + 22 + 9 * j], [0, -0.28, -1], UP, (50, 24, 29), WOOD)
    for k in range(4):
        s = -1 if k < 2 else 1
        y = 1012 + 62 * (k % 2)
        for d in W.fibonacci(12):
            c = np.array([s * 176, y, FRONT + 50])
            w.part = "peg"
            w.plate(c + d * 27, d, W.tangent_pair(d)[0], (28, 10, 28), W.BLUE)
        w.rod([np.array([s * 122, y, FRONT + 40]), np.array([s * 146, y, FRONT + 46])], 14, 14, 24, W.BLUE)


def flower(w):
    c = np.array([-236.0, 930.0, FRONT - 110])
    n = W.unit([-0.35, 0.12, -1])
    a, b = W.tangent_pair(n)
    for i in range(5):
        f = math.tau * i / 5
        d = a * math.cos(f) + b * math.sin(f)
        s = np.cross(n, d)
        for r in range(4):
            for q in (-1, 0, 1):
                p = c + d * (46 + 34 * r) + s * q * (13, 24, 30, 20)[r] * 1.25 + n * (6 + 13 * r - 7 * abs(q))
                w.part = "flower"
                w.plate(p, n - d * 0.25 + s * q * 0.2, d, ((13, 24, 30, 20)[r] * 1.2, 10, 32), HAND if r else W.BLUE)
    w.part = "flower"
    w.rod([c + n * 14, c + n * 58 + UP * 8, c + n * 104 + UP * 26], 16, 16, 24, STRING)


def finger(w, pts, wide, name, nail=True):
    pts = [np.array(p, float) for p in pts]
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(3, int(L[-1] / 34))
    at = np.linspace(0, L[-1], m + 1)
    line = [np.array([np.interp(s, L, [p[k] for p in pts]) for k in range(3)]) for s in at]
    for i in range(m):
        p, g = (line[i] + line[i + 1]) / 2, W.unit(line[i + 1] - line[i])
        a, b = W.tangent_pair(g)
        r = wide * (1 - 0.22 * (i / m) ** 2)
        for j in range(7):
            f = math.tau * j / 7
            d = a * math.cos(f) + b * math.sin(f)
            w.part = name
            w.plate(p + d * r, d, g, (r * 0.84, 10, 32), HAND)
    g = W.unit(line[-1] - line[-2])
    for d in W.fibonacci(14):
        if d @ g > 0.1:
            w.plate(line[-1] + d * wide * 0.78, d, W.tangent_pair(d)[0], (wide * 0.62, 10, wide * 0.62), W.BLUE if d[2] < -0.5 and nail else HAND)


def hands(w):
    for i, (y, ex) in enumerate(((914, -26), (842, 60), (770, 78), (700, 92))):      # four fingers come round the neck from the right
        tip = [ex, y - 6, FRONT - (30 if i == 0 else 92)]
        finger(w, [[330, y - 70, 90], [282, y - 26, -80], [200, y, FRONT - 104 - 8 * i], tip], 31, "chord hand")
    finger(w, [[330, 640, 130], [170, 690, 150], [20, 742, 128], [-140, 800, 60]], 36, "chord hand")
    for u in np.linspace(0, 1, 6):                                           # the back of the hand, and the wrist going off
        for v in range(6):
            p = np.array([372 + 40 * math.sin(v * 0.6), 560 + 60 * v, 120 - 26 * v + 40]) + np.array([64 * u, -44 * u, 74 * u])
            if np.linalg.norm(p) < 1140:
                w.part = "chord hand"
                w.plate(p, [0.8, 0.1, -0.5], UP, (60, 12, 56), HAND)
    c = np.array([-150.0, -330.0, -560.0])                                   # and the thumb that has just gone across
    finger(w, [c + [-330, -330, -60], c + [-190, -130, -40], c + [-60, -40, 0], c + [70, -36, 46]], 52, "thumb")
    for k in range(3):                                                       # with the air it moved
        w.part = "swish"
        q = [c + np.array([-20 - 40 * k + 130 * math.sin(t) * 0.4, 90 + 330 * t / 1.6 + 26 * k, -20 + 34 * k]) for t in np.linspace(0, 1.6, 9)]
        w.rod([p for p in q if np.linalg.norm(p) > 470], 9, 20, 36, W.BLUE)


def build(w):
    strings(w)
    body(w)
    neck(w)
    flower(w)
    hands(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1010), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "string", "flower", "thumb", "chord hand", "rose", "side", "front", "bridge", "neck", "fret", "head", "peg", "strut", "blur", "swish")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([210, 250, -1090], [0, 130, 0], 106),
    "chord": eye([-300, 760, -780], [60, 800, -130], 82),
    "along": eye([-90, -900, -560], [30, 0, -420], 100),
    "behind": eye([420, -260, 1040], [-40, -60, 0], 98),
}
PARTS = {"nucleus": "Helikesit", "membrane": "Symphony", "cytoplasm": ("Recital", "beads"), "sky": "Phonographs"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Charge", 3), ("Moth", "Space", 4), ("Crab", "Mass", 3), ("Tern", "Time", 3))]
HIVES = []
