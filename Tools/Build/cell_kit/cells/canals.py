"""A town with canals for streets: tall narrow houses shoulder to shoulder on both banks, humped bridges, and long black boats.

The canals are rings that cross, so the town has no edge. Each bank is one row of houses under stepped gables, no two the same height and every canal in its own colour, with
a door on the water and a room inside every one. Bridges are true arches, high enough to go under.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "canals"
SEED = 547
NAME = "Canal Town"
DESCRIPTION = "Three canals run right round a town of tall narrow houses. Keep low and shoot the bridges, dodge the boats, then pull up over the gables and look down on the lamps."
ORIGIN = {
    "maker": "small lodgers that build against each other because the water's edge is the only place worth having",
    "today": "creatures settle where there is room, and nothing is worth crowding round (ECOSYSTEM 41.3.3)",
    "needs": "a thing that flows past, and is only good from its bank",
}
F = W.frame([0.34, 0.86, 0.38], [0.90, -0.22, -0.31])
AXES = [F[:, 1], W.unit(F[:, 0] + 0.10 * F[:, 1]), W.unit(F[:, 2] - 0.12 * F[:, 0])]
WATER, HALF = 462.0, 62.0


def on(k, t):
    u, v = W.tangent_pair(AXES[k])
    d = u * math.cos(t) + v * math.sin(t)
    return d, W.unit(np.cross(AXES[k], d)), AXES[k]


def near_other(k, d, gap):
    return any(abs(math.asin(np.clip(AXES[q] @ d, -1, 1))) * WATER < gap for q in range(3) if q != k)


def water(w):
    """Long ripples down the middle of each canal, bent a little, bright at the edges."""
    w.part = "water"
    for k in range(3):
        n = 60
        for lane in range(4):
            for i in range(n):
                t = math.tau * (i + 0.5 * (lane % 2)) / n
                d, go, ax = on(k, t)
                if k and near_other(k, d, HALF) and any(abs(AXES[q] @ d) * WATER < HALF for q in range(k)):
                    continue
                s = (lane - 1.5) * 27 + 5 * math.sin(6 * t + lane)
                c = W.unit(d * WATER + ax * s) * (WATER + 3 * math.sin(11 * t + 2 * lane))
                w.plate(c, W.unit(c + go * 60 * math.sin(11 * t + 2 * lane)), go, (22, 6, math.tau * WATER / n * 0.90), W.BLUE if lane in (1, 2) else W.TEAMS[2])


def house(w, c, up, front, side, wide, deep, high, team, trim, rng):
    """A tall box with a stepped gable, a door, rows of windows, and a hoist beam. Hollow, and open at the back."""
    w.part = "house"
    floors = max(2, round(high / 52))
    fh = high / floors
    for q in range(floors):
        z = fh * (q + 0.5)
        for s in (-1, 1):                                        # the front: piers and a sill, so the windows are holes
            w.plate(c + up * z + front * deep / 2 + side * s * (wide / 2 - 7), front, up, (12, 7, fh * 0.95), team)
        if q:
            w.plate(c + up * z + front * deep / 2, front, up, (5, 5, fh * 0.60), W.BLUE)
            w.plate(c + up * (fh * q + 6) + front * (deep / 2 + 3), front, side, (11, 7, wide * 0.60), trim)
        for s in (-1, 1):
            w.plate(c + up * z + side * s * wide / 2, side, up, (deep * 0.90, 7, fh * 0.95), team)
    w.part = "gable"
    for j, (f, h) in enumerate(((0.92, 17), (0.62, 17), (0.32, 20))):
        w.plate(c + up * (high + 8 + 18 * j) + front * deep / 2, front, side, (h, 8, wide * f), trim)
    for s in (-1, 1):
        n = W.unit(up * 0.62 + side * s)
        go = np.cross(front, n)
        w.plate(c + up * (high + 27) + side * s * wide * 0.27 - front * 4, n, front, (wide * 0.74, 7, deep * 0.92), W.BLUE)
    if rng.random() < 0.4:
        w.part = "hoist"
        w.plate(c + up * (high + 30) + front * (deep / 2 + 17), up, front, (7, 7, 28), trim)
        w.plate(c + up * (high + 8) + front * (deep / 2 + 27), front, up, (4, 4, 34), W.BLUE)
    if rng.random() < 0.45:
        w.part = "chimney"
        w.plate(c + up * (high + 62) + side * wide * 0.22 - front * deep * 0.2, front, up, (13, 13, 34), team)


def rows(w):
    rng = np.random.default_rng(SEED)
    for k in range(3):
        for bank in (-1, 1):
            t = 0.02
            n = 0
            while t < math.tau - 0.09:
                wide = float(rng.uniform(46, 64))
                R = WATER
                step = (wide + 5) / R
                tm = t + step / 2
                d, go, ax = on(k, tm)
                off = HALF + 58
                c = W.unit(d * WATER + ax * bank * off)
                t += step
                if near_other(k, c, HALF + 62):
                    continue
                front = W.unit(-ax * bank - c * (-ax * bank @ c))
                side = np.cross(c, front)
                high = float(rng.choice([108, 134, 158, 188, 214])) * (1.25 if n % 9 == 4 else 1)
                house(w, c * (WATER + 6), c, front, side, wide, 62, high, W.TEAMS[k], W.TEAMS[(k + 1) % 3], rng)
                if n % 5 == 0:
                    w.sow(c * (WATER + high + 40), c, W.BASKET)
                if n % 4 == 1:
                    w.sow(c * (WATER + 74) + front * 38, front, (W.LEDGE, W.CLIMB)[(n // 4) % 2])
                n += 1
            w.part = "quay"                                      # the edge of the bank, in long stones
            m = 58
            for i in range(m):
                d, go, ax = on(k, math.tau * (i + 0.5) / m)
                c = W.unit(d * WATER + ax * bank * (HALF + 10))
                if near_other(k, c, HALF + 6):
                    continue
                w.plate(c * (WATER + 9), c, go, (22, 10, math.tau * WATER / m * 0.93), W.BLUE)


def bridge(w, k, t, n):
    """A hump of voussoirs from bank to bank, a deck in steps, two parapets, and a lamp at the crown."""
    d, go, ax = on(k, t)
    A, B = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
    base = d * (WATER + 8)
    R = HALF + 16
    m = 11
    w.part = "bridge"
    for i in range(m):
        e = math.pi * (i + 0.5) / m
        v = ax * math.cos(e) + d * math.sin(e) * 1.12
        tn = W.unit(-ax * math.sin(e) + d * math.cos(e) * 1.12)
        w.plate(base + v * R, np.cross(tn, go), tn, (68, 11, math.pi * R / m * 1.02), A if i % 2 else B)
    for i in range(9):
        f = (i + 0.5) / 9 * 2 - 1
        z = R * 1.12 + 18 - 46 * f * f
        c = base + ax * f * (R + 44) + d * z
        w.plate(c, W.unit(d + ax * f * 0.62), go, (22, 7, 76), W.BLUE)
        for s in (-1, 1):
            w.plate(c + go * s * 40 + d * 13, go, W.unit(ax - d * f * 0.62), (24, 7, 25), A)
    w.part = "lamp"
    for s in (-1, 1):
        p = base + d * (R * 1.12 + 40) + go * s * 40
        w.rod([p, p + d * 42], 6, 6, 42, W.BLUE)
        for i in range(4):
            e = math.tau * i / 4
            v = ax * math.cos(e) + go * math.sin(e)
            w.plate(p + d * 55 + v * 9, v, d, (15, 4, 20), B)
        w.plate(p + d * 69, d, ax, (22, 6, 22), A)


def boat(w, k, t, s, n):
    """A long dark hull that turns up at both ends, with a crest at the bow and a hooped shelter."""
    d, go, ax = on(k, t)
    c = W.unit(d * WATER + ax * s) * (WATER + 13)
    A, B = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
    w.part = "boat"
    L = 172
    for i in range(7):
        f = (i + 0.5) / 7 * 2 - 1
        half = 21 * (1 - f * f) ** 0.6 + 2
        lift = 34 * abs(f) ** 3
        tilt = W.unit(go + d * 1.2 * f * abs(f))
        p = c + go * f * L / 2 + d * lift
        w.plate(p, np.cross(ax, tilt) * -1, tilt, (half * 1.5, 6, 25), A)
        for q in (-1, 1):
            w.plate(p + ax * q * half + d * 9, W.unit(ax * q - d * 0.3), tilt, (18, 6, 25), A)
    w.plate(c + go * (L / 2 + 8) + d * 56, ax, W.unit(d + go * 0.3), (12, 6, 44), B)
    for q in range(3):
        w.plate(c + go * (L / 2 + 20) + d * (46 + 13 * q), ax, go, (6, 5, 17), B)
    for q in range(3):
        for i in range(5):
            e = math.pi * (i + 0.5) / 5
            v = ax * math.cos(e) + d * math.sin(e)
            w.plate(c + go * (-34 + 20 * q) + d * 14 + v * 23, v, go, (15, 5, 18), B)


def ground(w):
    """The squares between the canals: paving, wells and a clock tower in each."""
    room = detail.Room(w)
    n = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                d = W.unit(F @ np.array([sx, sy, sz], float))
                a, b = W.tangent_pair(d)
                A, B, C = W.BLUE, W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
                w.part = "tower"
                H = (320, 250, 380, 280)[n % 4]
                rows_ = round(H / 46)
                for q in range(rows_):
                    for i in range(4):
                        e = math.tau * i / 4
                        v, t = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
                        z = 462 + H * (q + 0.5) / rows_
                        if q == rows_ - 1:                       # the belfry: open, on four corners
                            w.plate(d * z + v * 34 + t * 34, v, d, (13, 13, 42), A)
                            continue
                        if q == 0 and i % 2 == 0:
                            continue
                        w.plate(d * z + v * 36, v, d, (66, 8, H / rows_ * 0.95), A if q % 3 else B)
                        if q == rows_ - 2:
                            for g in range(8):
                                y = math.tau * g / 8
                                w.plate(d * z + v * 45 + (t * math.cos(y) + d * math.sin(y)) * 17, v, t * math.cos(y) + d * math.sin(y), (7, 5, 11), C)
                for i in range(4):
                    e = math.tau * i / 4
                    v, t = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
                    for q, (r0, r1) in enumerate(((46, 25), (25, 4))):
                        ln = v * (r1 - r0) + d * 50
                        w.plate(d * (462 + H + 26 + 50 * q) + v * (r0 + r1) / 2, np.cross(t, ln), ln, ((r0 + r1) * 0.93, 7, 52), C)
                w.part = "square"
                for q, r in enumerate((70, 104, 138)):
                    m = 4 * (q + 3)
                    for i in range(m):
                        e = math.tau * (i + 0.5) / m
                        v = a * math.cos(e) + b * math.sin(e)
                        c = W.unit(d * 456 + v * r)
                        if room.free(c * 456, 15, 1):
                            w.plate(c * 456, c, np.cross(c, v), (30, 6, math.tau * r / m * 0.90), W.BLUE if q % 2 else B)
                w.sow(W.unit(d + 0.23 * a) * 462, d, W.BED)
                w.sow(W.unit(d - 0.23 * b) * 462, d, W.WATER)
                n += 1


def around(w):
    """It has just struck noon, in every tower at once and nearly together."""
    e = setting.Empty(w)
    for k, p in enumerate(e.places(30, 135, 290)):
        up = W.unit(p)
        swing = W.tangent_pair(up)[0] * math.cos(k) + W.tangent_pair(up)[1] * math.sin(k)
        setting.bell(w, p, up, swing * (0.7 + 0.5 * math.sin(2.3 * k)), 120 + 34 * ((k * 0.618) % 1), W.TEAMS[2], W.TEAMS[k % 2])


def build(w):
    water(w)
    rows(w)
    n = 0
    for k in range(3):
        for i in range(8):
            t = math.tau * (i + 0.5) / 8 + 0.09 * k
            d, _g, _a = on(k, t)
            if near_other(k, d, HALF + 70):
                continue
            bridge(w, k, t, n)
            n += 1
        for i in range(7):
            t = math.tau * (i + 0.21) / 7 + 0.3 * k
            d, _g, _a = on(k, t)
            if near_other(k, d, 60) and k:
                continue
            boat(w, k, t, 24 if i % 2 else -24, i + k)
    ground(w)
    around(w)


def shot(k, t, s, z, ahead, z2, fov=92):
    d, go, ax = on(k, t)
    d2, _g, _a = on(k, t + ahead)
    return {"pos": (d * (WATER + z) + ax * s).tolist(), "target": (d2 * (WATER + z2)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "canal": shot(0, 0.75, 0, 58, 0.5, 40),
    "bridge": shot(1, 0.10, -14, 34, 0.45, 60, 88),
    "roofs": shot(2, 1.0, 200, 420, 0.4, 60, 84),
    "square": shot(0, 0.5, 330, 330, 0.5, 100, 80),
}
PARTS = {"nucleus": "Meander", "membrane": "Rooftops", "cytoplasm": ("Puddle", "layers"), "sky": "Donotlookround"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Gull", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
