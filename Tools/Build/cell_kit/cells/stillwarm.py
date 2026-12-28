"""It is a leaf that has been dead for three hundred million years, and it is still warm from the sun.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stillwarm"
SEED = 2728
NAME = "There Was Summer in It and They Have Only Now Let It Out"
DESCRIPTION = "It was a fern as high as a house, and there were dragonflies as big as gulls, and nobody had learned yet how to eat wood. So it fell in the bog, and the next one fell on it. Then there was mud, and a sea, and a mile of rock. The green went, and the water was pressed out, and it lay there and was black. Somebody has just split a piece of it with a spade. There is the leaf, with all its ribs. He puts the other half on the fire, and out comes an afternoon."
SUBJECT = "A fossil fern leaf in a lump of coal, burning on a fire, from a carboniferous swamp forest."
ORIGIN = {
    "maker": "a warm wet summer, before there was anybody to say so",
    "today": "on the fire",
    "needs": "a spade",
}
FERN, COAL, SUN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def slab(w, s):
    """One half of the piece that he split, with the leaf on it. The other half has the same leaf, the other way round."""
    hinge = np.array([0.0, 60.0, 560.0])
    out = W.unit([0.84 * s, 0.05, -0.54])
    up = W.unit([0.10 * s, 1.0, 0.0])
    n = W.unit(np.cross(out, up)) * (1 if s < 0 else -1)
    n = n if n @ np.array([-s, 0, -0.4]) > 0 else -n
    put = lambda a, b, h=0.0: hinge + out * a + up * b + n * h
    for i in range(17):
        for j in range(-10, 11):
            a, b = 90 + 53.0 * i, 53.0 * j
            edge = 505 + 42 * math.sin(0.9 * i + s) + 26 * math.sin(2.3 * i)
            if abs(b) > edge or a > 850 + 46 * math.sin(0.8 * j):
                continue
            for layer in range(2):
                p = put(a, b, -26 * layer - 5 * math.sin(0.7 * i + 1.1 * j))
                if fits(p, 455, 1130):
                    w.part = "slab" if layer == 0 else "back"
                    if layer and (i + j) % 2:
                        continue
                    w.plate(p, W.unit(n + 0.07 * math.sin(1.7 * i + j) * out), up, (48, 8, 48), COAL if abs(b) > edge - 60 or i in (0, 16) or layer else W.BLUE)
    stem = lambda t: (150 + 620 * t, -330 + 660 * t - 190 * math.sin(math.pi * t) * 0.6)
    for k in range(21):                                                      # the leaf, with all its ribs
        t = k / 20
        (a0, b0), (a1, b1) = stem(t), stem(min(1, t + 0.05) if t < 1 else 1.05)
        p, q = put(a0, b0, 20), put(a1, b1, 20)
        d = W.unit(q - p)
        w.part = "leaf"
        if fits(p, 455, 1130):
            w.plate(p, n, d, (20, 24, 40), SUN)
        for e in (-1, 1):
            side = W.unit(np.cross(n, d) * e + 0.55 * d)
            long = 330 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.9
            for m in range(int(long / 30)):
                c = p + side * (24 + 30 * m)
                if fits(c, 455, 1130):
                    w.plate(c, n, side, (26 - 14 * m * 30 / long, 20, 27), FERN)
                    if m % 2 == 0 and m * 30 < long - 60:
                        for g in (-1, 1):
                            h = c + np.cross(n, side) * 19 * g + side * 10
                            if fits(h, 455, 1130):
                                w.plate(h, n, W.unit(np.cross(n, side) * g + 0.8 * side), (12, 15, 21), FERN)


def fire(w):
    """And out of the other bit, an afternoon."""
    c = np.array([0.0, -700.0, -330.0])
    for i in range(26):
        f = i * W.GOLDEN
        r = 210 * math.sqrt((i + 0.5) / 26)
        q = W.fibonacci(26)[i]
        w.part = "lump"
        w.plate(c + np.array([r * math.cos(f), 20 * math.sin(3 * i), r * math.sin(f) * 0.7]), q, W.tangent_pair(q)[0], (64, 44, 56), COAL if i % 4 else W.BLUE)
    for k in range(15):                                                      # flames
        f = math.tau * k / 15
        r = 70 + 90 * (k % 2)
        tall = 7 - 2 * (k % 3)
        for i in range(tall):
            t = i / tall
            p = c + np.array([(r + 26 * math.sin(3 * t + k)) * math.cos(f), 62 + 38 * i, (r + 26 * math.sin(3 * t + k)) * math.sin(f) * 0.7])
            if fits(p, 455):
                w.part = "flame"
                w.plate(p, [math.cos(f), 0, math.sin(f)], W.unit([0.3 * math.cos(3 * t + k), 1, 0]), (40 * (1 - t) + 8, 12, 36), SUN if i else W.BLUE)
    for i in range(-3, 4):                                                   # the grate
        for z in (-190, 170):
            w.part = "grate"
            w.plate(c + np.array([80.0 * i, -36, z * 1.0]), [0, 0, -1], UP, (14, 14, 92), W.BLUE)
    for i in range(-5, 6):
        for z in (-190, 170):
            w.part = "grate"
            w.plate(c + np.array([52.0 * i, 14, z * 1.0]), [0, 0, -1], [1, 0, 0], (14, 14, 48), W.BLUE)


def afternoon(w):
    """The afternoon itself, overhead: a low sun, and the fern it was, as high as a house, and somebody going by as big as a gull."""
    c = np.array([-330.0, 800.0, 200.0])
    for i, q in enumerate(W.fibonacci(80)):
        w.part = "sun"
        w.plate(c + q * 100, q, W.tangent_pair(q)[0], (33, 13, 33), SUN)
    for m in range(3):
        for i in range(22):
            f = math.tau * (i + 0.5 * (m % 2)) / 22
            a, b = W.tangent_pair(W.unit(c))
            p = c + (a * math.cos(f) + b * math.sin(f)) * (160 + 58 * m)
            if fits(p, 470, 1130):
                w.part = "ray"
                w.plate(p, W.unit(c), a * math.cos(f) + b * math.sin(f), (11, 9, 44), SUN)
    for x, z, tall in ((350.0, 330.0, 520), (560.0, 60.0, 400), (120.0, 560.0, 440)):
        foot = np.array([x, 420.0, z])
        for i in range(int(tall / 34)):
            p = foot + UP * 34 * i + np.array([14 * math.sin(0.3 * i), 0, 0])
            for e in range(5):
                g = math.tau * e / 5 + 0.3 * i
                o = np.array([math.cos(g), 0, math.sin(g)])
                if fits(p + o * 22, 470, 1130):
                    w.part = "trunk"
                    w.plate(p + o * 22, o, UP, (22, 10, 30), COAL if i % 2 else W.BLUE)
        top = foot + UP * tall
        top = top * min(1, 1000 / np.linalg.norm(top))
        for k in range(9):
            g = math.tau * k / 9
            o = np.array([math.cos(g), 0, math.sin(g)])
            for i in range(7):
                p = top + o * (30 + 34 * i) + UP * (40 * math.sin(0.55 * i) - 5.0 * i * i * 0.7)
                if fits(p, 470, 1135):
                    w.part = "crown"
                    w.plate(p, W.unit(UP + 0.2 * i * o), o, (40 - 4.6 * i, 9, 31), FERN)
    c = np.array([-560.0, 420.0, -640.0])                                    # the dragonfly
    d = W.unit([0.9, 0.15, -0.35])
    s = W.unit(np.cross(UP, d))
    for i in range(9):
        w.part = "dragonfly"
        w.plate(c - d * 25 * i, UP, d, (24 if i in (1, 2) else 12, 20 if i in (1, 2) else 11, 23), SUN)
    for e in (-1, 1):
        for g in (0.22, -0.20):
            q = W.unit(s * e + d * g)
            for i in range(5):
                w.part = "wing"
                w.plate(c - d * 34 + q * (28 + 33 * i) + UP * 5, UP, q, (30 - 2.5 * abs(i - 2), 5, 30), W.BLUE)


def seam(w):
    """Where it came from: a mile of rock, and one thin black line."""
    for a in range(11):
        y = -300 - 62.0 * a
        r = math.sqrt(max(1, 1060 ** 2 - y * y)) - 40
        n = int(math.tau * r / 96)
        for i in range(n):
            f = math.tau * (i + 0.5 * (a % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if o[2] < -0.50:
                continue
            p = o * (r - 14 * ((i * 7 + a * 3) % 3)) + UP * y
            if fits(p, far=1130):
                black = a in (4, 5)
                w.part = "rock"
                w.plate(p, -o, np.cross(UP, o), (56, 7, 90), COAL if black else FERN if a in (1, 8) else W.BLUE)


def build(w):
    fire(w)
    for s in (-1, 1):
        slab(w, s)
    afternoon(w)
    seam(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leaf", "flame", "lump", "grate", "sun", "ray", "dragonfly", "wing", "slab", "back", "crown", "trunk", "rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 90, -1110], [0, 0, 0], 112),
    "leaf": eye([-420, 120, -640], [560, 0, 160], 100),
    "fire": eye([240, -430, -960], [0, -620, -300], 96),
    "afternoon": eye([60, 520, -760], [60, 760, 260], 112),
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Ammonites", "cytoplasm": ("Fossils", "layers"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Dragonfly", "Space", 4), ("Arthropleura", "Mass", 2), ("Cockroach", "Time", 4), ("Lantern", "Charge", 3))]
HIVES = []
