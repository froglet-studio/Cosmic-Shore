"""Hills cut into rice terraces from the foot to the top: every wall follows one height all the way round, and holds a sheet of water.

A terrace is a contour line made real. The rice stands in rows that copy the wall below it, so the whole country is drawn in one kind of line.
"""
import math

import numpy as np

import land
import world as W

KEY = "paddies"
SEED = 809
NAME = "Rice Terraces"
DESCRIPTION = "Whole hills cut into steps of still water, each wall following one height all the way round. Fly along a terrace between the rows of rice, climb wall by wall, and round the huts on top."
ORIGIN = {
    "maker": "many small diggers, each keeping the water it was given and passing on the rest",
    "today": "nothing living here ever shapes the ground it stands on (ECOSYSTEM 41.3)",
    "needs": "a ground that remembers work",
}
STEP, FLOOR, LEVELS = 45.0, 455.0, 8
H = W.frame([0.3, 0.7, 0.65], [0.8, -0.4, 0.1])
HILLS = [(W.unit(H @ np.array(v, float)), h, r) for v, h, r in (
    ((1, 0.2, 0.3), 8.4, 0.62), ((-0.5, 0.8, 0.35), 7.4, 0.56), ((-0.55, -0.75, 0.1), 8.0, 0.60), ((0.25, -0.35, 0.95), 6.4, 0.46), ((0.2, 0.45, -0.95), 7.6, 0.55), ((-0.95, 0.1, -0.45), 5.4, 0.40))]
SWAY = land.noise(5, 5.0)


def height(d):
    """How many terraces up a place is, as a smooth number."""
    d = np.asarray(d, float)
    out = np.zeros(d.shape[:-1])
    for p, h, r in HILLS:
        a = np.arccos(np.clip(d @ p, -1, 1))
        out = np.maximum(out, h * np.clip(1 - a / (r * 1.25), 0, None) ** 0.9)
    return out + 0.42 * SWAY(d) * np.clip(out, 0, 1.6) / 1.6


V, _F = land.ball(6)
FIELD = height(V)


def level(h):
    return FLOOR + STEP * max(0, min(LEVELS, math.floor(h)))


def walls(w):
    for j in range(1, LEVELS + 1):
        for run in land.lines(FIELD, j):
            L = land.span(run) * (FLOOR + STEP * j)
            if L < 170:
                continue
            c, go, wide = land.even(run, max(5, round(L / 50)))
            for i in range(len(c)):
                d = c[i]
                g = W.unit(go[i] - d * (go[i] @ d))
                out = np.cross(d, g)
                if height(d + out * 0.02) > height(d - out * 0.02):
                    out = -out
                r = FLOOR + STEP * j
                w.part = "wall"
                w.plate(d * (r - STEP * 0.5) - out * 4, out, g, (STEP * 0.66, 8, wide[i] * r * 0.86), W.TEAMS[1] if j % 2 == 1 else W.BLUE)
                w.part = "bund"                                  # the lip that keeps the water in, and is also the path
                w.plate(d * (r + 6) - out * 6, d, g, (15, 9, wide[i] * r * 0.94), W.TEAMS[0])
                if i % 13 == 6:
                    w.sow(d * (r + 12) - out * 6, d, (W.BED, W.LEDGE)[j % 2])


def rice(w):
    """Rows of shoots, each row the same line a little higher up the hill. Every terrace is at its own point in the year."""
    w.part = "rice"
    for j in range(0, LEVELS):
        for q in (0.34, 0.62):
            for run in land.lines(FIELD, j + q):
                r = FLOOR + STEP * j
                L = land.span(run) * r
                if L < 200 or (j == 0 and q > 0.5):
                    continue
                c, go, wide = land.even(run, max(6, round(L / 23)))
                tall = (13, 22, 29, 17)[(3 * j) % 4]
                for i in range(len(c)):
                    d = c[i]
                    if i % 9 == 0:
                        continue
                    g = W.unit(go[i] - d * (go[i] @ d))
                    up = W.unit(d + 0.3 * g * math.sin(0.5 * i) + 0.22 * np.cross(d, g) * math.cos(0.9 * i))
                    w.plate(d * (r + 7 + tall / 2), np.cross(up, g), up, (8, 5, tall), W.TEAMS[2] if tall > 18 else W.TEAMS[0])


def water(w):
    w.part = "water"
    for p in W.fibonacci(900):
        h = float(height(p))
        f = h - math.floor(h)
        if h > 0.2 and (f < 0.12 or f > 0.88):
            continue                                             # room for the wall
        r = level(h)
        a, _b = W.tangent_pair(p)
        w.plate(p * (r - 3), p, a, (43 * r / 455 * 0.95, 5, 43 * r / 455 * 0.95), W.BLUE)
        if h < 0.2 and int(p[0] * 1000) % 9 == 0:
            w.sow(p * (r + 4), p, W.WATER)


def hut(w, d, r, e, s, team, trim):
    """A house on stilts under a steep thatch, open at both ends."""
    a, b = W.tangent_pair(d)
    x = a * math.cos(e) + b * math.sin(e)
    y = np.cross(d, x)
    c = d * r
    w.part = "hut"
    for g in (-1, 1):
        for q in (-1, 1):
            w.rod([c + x * g * 40 * s + y * q * 27 * s - d * 12, c + x * g * 40 * s + y * q * 27 * s + d * 66 * s], 8, 8, 42, trim)
    for q in (-1, 0, 1):
        w.plate(c + d * 34 * s + y * q * 22 * s, d, x, (20 * s, 6, 88 * s), trim)
    for t in range(3):                                           # thatch, course over course
        for q in (-1, 1):
            u = W.unit(y * q * 0.62 - d * 0.78)
            n = np.cross(x, u) * q
            m = c + d * (132 * s) + u * (16 + 29 * t) * s + n * 3 * (2 - t)
            for g in (-1, 0, 1):
                w.plate(m + x * g * (31 + 2 * t) * s, n, x, (27 * s, 7, (29 + 2 * t) * s), team if (t + g) % 2 else W.TEAMS[2])
    w.rod([c + d * 138 * s - x * 62 * s, c + d * 138 * s + x * 62 * s], 11, 9, 42 * s, trim)
    w.sow(c + d * 150 * s, d, W.BASKET)


def build(w):
    walls(w)
    water(w)
    rice(w)
    for k, (p, h, r) in enumerate(HILLS):
        hut(w, p, level(float(height(p))) + 6, 1.3 * k, 1.0, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3])
        a, b = W.tangent_pair(p)
        for i in range(2):
            e = 2.0 * k + 2.4 * i
            d = W.unit(p + (a * math.cos(e) + b * math.sin(e)) * r * (0.45 + 0.28 * i))
            hut(w, d, level(float(height(d))) + 6, e, 0.8, W.TEAMS[(k + i) % 3], W.TEAMS[(k + i + 1) % 3])
            w.sow(W.unit(d + 0.07 * a) * (level(float(height(d))) + 6), d, W.CLIMB)
    land.first(w, "hut", "bund", "wall", "rice")


def by(k, e, away, up, target, fov=90):
    p, h, r = HILLS[k]
    a, b = W.tangent_pair(p)
    d = W.unit(p + (a * math.cos(e) + b * math.sin(e)) * away)
    return {"pos": (d * (level(float(height(d))) + up)).tolist(), "target": (p * target).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "hill": by(0, 0.4, 0.85, 230, 660, 80),
    "terrace": by(1, 0.7, 0.4, 75, 690, 96),
    "above": by(2, 4.0, 0.5, 430, 620, 88),
    "valley": by(4, 1.2, 0.72, 70, 720, 92),
}
PARTS = {"nucleus": "Rootball", "membrane": "Fronds", "cytoplasm": ("Drop", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 6), ("Crane", "Space", 4), ("Hippo", "Mass", 3), ("Firefly", "Charge", 6), ("Swallow", "Time", 5), ("Spoonbill", "Space", 3))]
HIVES = []
