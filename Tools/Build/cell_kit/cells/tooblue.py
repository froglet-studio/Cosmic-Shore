"""A globe artichoke that was left a week too long and has flowered: rows of thick scales with a thorn on each, pressed tight below and folding open above, the core for the heart, and out of the top a blue brush of a thousand florets with three bees face down in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "tooblue"
SEED = 2557
NAME = "You Were Supposed to Eat It Sooner"
DESCRIPTION = "It is a thistle. Nobody tells you that. You are given a thistle on a plate with a bowl of butter, and you pull it to pieces with your fingers and scrape each bit on your teeth, and it takes an hour, and at the end there is more on the plate than there was when you started. The good part is the heart, and the core has that. Go in between the scales; every one has a thorn at the tip and it is not a joke. Leave it on the plant for one week too long and this is what it was trying to do the whole time. A thousand little flowers, all in one brush, and so blue that the bees come in head first and stay there. That one has been asleep since yesterday. You were supposed to eat it sooner. It is much happier."
ORIGIN = {
    "maker": "a thistle that somebody was proud of and then forgot about",
    "today": "the week after it was at its best, by one way of looking at it",
    "needs": "a row of fat scales, a heart, and people who went on holiday",
}
SCALE, BRUSH, BEE = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])


def scale(w, a, base, lean, size, i):
    """One scale: a thick pointed spoon, standing on the bud and bending out at its tip, with a rib and a thorn."""
    o = np.array([math.cos(a), 0, math.sin(a)])
    s = np.array([-math.sin(a), 0, math.cos(a)])
    p = W.unit(o * math.cos(base) + UP * math.sin(base)) * 512
    up = W.unit(UP * math.cos(base) - o * math.sin(base))
    out = W.unit(p)
    n = 9
    for k in range(n):
        t = k / (n - 1)
        b = lean * t ** 1.7
        d = up * math.cos(b) + out * math.sin(b)
        nrm = out * math.cos(b) - up * math.sin(b)
        wide = size * 0.44 * math.sin(math.pi * (0.24 + 0.72 * t)) ** 0.85
        m = 1 if wide < 36 else 3 if wide < 100 else 5
        for q in range(m):
            v = (q - (m - 1) / 2) / max(1, m) * 2
            c = p + s * v * wide - nrm * 30 * v * v + nrm * 5
            if not 446 < np.linalg.norm(c) < 1130:
                continue
            w.part = "scale"
            edge = abs(v) > 0.62 or t > 0.86
            w.plate(c, nrm + s * v * 0.42, d, (wide * 2 / m * 0.95, 13, size / n * 0.94), BEE if t > 0.80 else W.BLUE if edge and m > 1 else SCALE)
        p = p + d * size / n
    w.part = "thorn"
    w.rod([p - d * 4, p + d * 30, p + d * 66 + UP * 6], 13, 13, 26, BEE)


def bud(w):
    i = 0
    for r in range(8):
        base = -1.12 + 0.205 * r
        m = (7, 10, 12, 13, 13, 12, 11, 10)[r]
        for j in range(m):
            a = math.tau * (j + 0.5 * (r % 2)) / m + 0.1 * r
            lean = 0.12 + 0.10 * r + (0.46 if r > 4 else 0) + 0.10 * math.sin(i * 2.3)
            scale(w, a, base, lean, (190, 215, 240, 262, 282, 300, 318, 330)[r], i)
            i += 1


def brush(w):
    """The florets: thin tubes that lean out at the edge, each split at its end into a small star with a pin through it."""
    n = 176
    for i in range(n):
        q = math.sqrt((i + 0.5) / n)
        a = i * W.GOLDEN
        o = np.array([math.cos(a), 0, math.sin(a)])
        lean = 0.92 * q ** 1.5
        foot = W.unit(UP + o * q * 0.82) * 470
        d = W.unit(UP * math.cos(lean) + o * math.sin(lean))
        long = 430 - 60 * q + 46 * math.sin(i * 2.7)
        pts = [foot + d * long * t + o * 70 * q * t * t for t in np.linspace(0, 1, 9)]
        pts = [p for p in pts if np.linalg.norm(p) < 1060]
        if len(pts) < 4:
            continue
        w.part = "floret"
        w.rod(pts[:-1], 13, 13, 58, BRUSH if i % 5 else W.BLUE)
        e = pts[-1]
        x, y = W.tangent_pair(d)
        for k in range(5):
            f = math.tau * k / 5 + i
            v = x * math.cos(f) + y * math.sin(f)
            w.part = "star"
            w.plate(e + v * 17 + d * 8, d - v * 0.5, v + d * 0.7, (11, 6, 36), BRUSH)
        w.part = "pin"
        w.rod([e, e + d * 34, e + d * 70], 7, 7, 30, W.BLUE)


def bee(w, at, head, i):
    """Head down in the brush, legs held in, wings folded flat along the back."""
    g = W.unit(head)
    u = W.unit(np.array(at, float) - g * (np.array(at, float) @ g))
    s = np.cross(g, u)
    c = np.array(at, float)
    for k, (z, r) in enumerate(((78, 30), (44, 44), (0, 50), (-34, 52), (-64, 48), (-92, 38), (-114, 22))):
        for j in range(11):
            f = math.tau * j / 11
            d = u * math.cos(f) + s * math.sin(f)
            w.part = "bee"
            w.plate(c + g * z + d * r, d, g, (math.tau * r / 11 * 0.92, 13, 30), W.BLUE if k in (3, 5) else BEE)
    for e in (-1, 1):
        for k in range(4):
            w.part = "wing"
            w.plate(c - g * (18 + 33 * k) + u * (64 + 5 * k) + s * e * (20 + 13 * k), u + s * e * 0.25, -g + s * e * 0.35, ((30, 44, 46, 30)[k], 6, 34), W.BLUE)
        for k in range(3):
            q = c + g * (36 - 26 * k) + s * e * 44 - u * 14
            w.part = "leg"
            w.rod([q, q + s * e * 40 - u * 8, q + s * e * 60 - u * 40], 9, 9, 28, BEE)


def stem(w):
    """The stalk, ribbed, with two long grey cut leaves that hang and turn over."""
    for r in range(10):
        y = -500 - 60 * r
        rad = 92 - 2 * r + 34 * max(0, 1 - r / 2.5)
        for j in range(12):
            f = math.tau * j / 12
            d = np.array([math.cos(f), 0, math.sin(f)])
            if np.linalg.norm([rad, y]) < 1120:
                w.part = "stem"
                w.plate(d * (rad + (9 if j % 2 else 0)) + UP * y, d, UP, (math.tau * rad / 12 * 0.9, 15, 56), W.BLUE if j % 4 == 0 else SCALE)
    for k in range(4):
        a = 0.5 + k * math.tau / 4 + 0.25 * (k % 2)
        o = np.array([math.cos(a), 0, math.sin(a)])
        s = np.array([-math.sin(a), 0, math.cos(a)])
        L = [o * (100 + 790 * t) + UP * (-720 - 60 * (k % 2) + 330 * math.sin(2.5 * t) - 330 * t * t) + s * 90 * math.sin(2 * t + k) for t in np.linspace(0, 1, 21)]
        for i in range(1, 20):
            p, g = L[i], W.unit(L[i + 1] - L[i - 1])
            if not 470 < np.linalg.norm(p) < 1130:
                continue
            n = W.unit(np.cross(g, s))
            n = n if n[1] > 0 else -n
            b = np.cross(g, n)
            far = np.linalg.norm(L[i + 1] - L[i])
            w.part = "rib"
            w.plate(p, n, g, (24, 24, far * 0.94), W.BLUE)
            if i % 2:                                                        # the cut lobes, in pairs
                wide = 150 * math.sin(math.pi * (0.12 + 0.86 * i / 20)) ** 0.8
                for e in (-1, 1):
                    for q in range(3):
                        c = p + b * e * (26 + wide * (q + 0.5) / 3) + g * 14 * q + n * (9 * q - 5 * q * q)
                        if np.linalg.norm(c) < 1130:
                            w.part = "leaf"
                            w.plate(c, n + b * e * 0.1 * q, b * e + g * 0.4, ((58, 48, 27)[q], 12, wide / 3 * 0.95), SCALE if q < 2 else BEE)


def build(w):
    bee(w, (150, 880, -300), (-0.25, -0.75, 0.35), 0)
    bee(w, (-330, 840, 130), (0.5, -0.8, 0.1), 1)
    bee(w, (300, 850, 330), (-0.4, -0.8, -0.35), 2)
    bud(w)
    brush(w)
    stem(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bee", "wing", "scale", "thorn", "floret", "stem", "rib", "leaf", "star", "pin", "leg")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([170, 220, -1130], [0, 60, 0], 100),
    "bees": eye([360, 1000, -470], [-20, 760, 40], 96),
    "scales": eye([-880, 40, -420], [0, 40, 0], 90),
    "below": eye([420, -820, -500], [0, -160, 0], 104),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Cactushotel", "cytoplasm": ("Slicing", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 4), ("Moth", "Space", 4), ("Hedgehog", "Charge", 2), ("Hare", "Time", 2))]
HIVES = []
