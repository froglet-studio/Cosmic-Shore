"""The town from above, late, when only the chimneys are still busy.

Every house was built up to the one next to it, so there is a road for cats all the way round the world and never two roofs at one height. The
colour of the tiles is the clay that was nearest, and so it goes by districts.
"""
import math

import numpy as np

import land
import world as W

KEY = "rooftops"
SEED = 1087
NAME = "Mind the Chimneys"
DESCRIPTION = "Steep tiled roofs crowd right round the world, with lit attic windows, washing across the alleys and smoke going up from every other chimney. Skim the ridges, drop into a street, and climb a church spire to see how far the town goes."
ORIGIN = {
    "maker": "hermits that only ever build on to the neighbour's shell",
    "today": "colonies here share one body and not a wall (/fauna-ladder)",
    "needs": "a town that has grown and was never planned",
}
H = W.frame([0.60, 0.33, 0.73], [0.7, -0.6, -0.2])
G0 = 456.0
rng = np.random.default_rng(SEED)
P0 = W.unit(W.fibonacci(84) @ H.T + 0.030 * rng.normal(size=(84, 3)))
CHURCH = (6, 23, 39, 55, 74)
DISTRICT = [W.unit(H @ np.array(v, float)) for v in ((1, .2, .3), (-.4, .9, .2), (-.5, -.7, .5), (.2, .1, -1), (.1, -.9, -.4), (.1, .5, .9))]
MOON = W.unit(H @ np.array([0.35, 0.8, 0.45]))


def roof(w, c, x, y, d, wide, long, h, pitch, tiles, trim, rows):
    """Two slopes of tiles, a ridge, and the walls that carry them. `x` runs across the house and `y` along the ridge."""
    rise = wide / 2 * pitch
    n = max(2, round(long / 31))
    for z in (1, -1):
        slope = W.unit(x * z * (wide / 2) - d * rise)            # down the roof
        out = W.unit(d * (wide / 2) + x * z * rise)
        run = math.hypot(wide / 2, rise) + 9
        for j in range(rows):
            for i in range(n):
                t = (j + 0.5) / rows
                m = c + d * (h + rise) + slope * run * t + out * (4 + 1.5 * (rows - j)) + y * ((i + 0.5) / n - 0.5) * (long + 8)
                w.part = "tile"
                w.plate(m, out + slope * 0.10, y, (run / rows * 0.93, 5, (long + 8) / n * 0.93), tiles if (i + 2 * j) % 7 else trim)
        w.part = "wall"
        for i in range(n):
            q = ((i + 0.5) / n - 0.5) * long
            w.plate(c + x * z * (wide / 2 - 7) + y * q + d * h / 2, x * z, d, (long / n * 0.88, 6, h * 0.93), W.BLUE)
            if h > 34 and (i + (z > 0)) % 2:
                w.part = "window"
                w.plate(c + x * z * (wide / 2 - 1.5) + y * q + d * h * 0.62, x * z, d, (11, 4, 16), trim)
                w.part = "wall"
    w.part = "ridge"
    w.rod([c + d * (h + rise + 12) - y * (long / 2 + 3), c + d * (h + rise + 12) + y * (long / 2 + 3)], 11, 6, 21, trim, normal=d, fill=0.92)
    w.part = "gable"
    for z in (1, -1):
        for j in range(3):                                       # the end wall steps in as it goes up
            g = (h + rise * 0.82) * (j + 0.5) / 3
            half = wide / 2 - 9 if g < h else (wide / 2 - 9) * (1 - (g - h) / rise)
            if half > 5:
                w.plate(c + y * z * (long / 2 - 5) + d * g, y * z, x, ((h + rise * 0.82) / 3 * 0.93, 6, 2 * half * 0.93), W.BLUE)
        if h > 26:
            w.part = "window"
            w.plate(c + y * z * (long / 2 + 1.5) + d * (h + rise * 0.18), y * z, d, (12, 4, 17), trim)
            w.part = "gable"
    return rise


def chimney(w, p, d, x, y, tall, trim, pots):
    w.part = "stack"
    for o, u in ((x, y), (-x, y), (y, x), (-y, x)):
        w.plate(p + d * tall / 2 + o * 7, o, d, (10, 4, tall * 0.94), W.BLUE)
    w.plate(p + d * (tall + 3), d, x, (22, 5, 22), trim)
    w.part = "pot"
    for i in range(pots):
        w.plate(p + d * (tall + 13) + y * (i - (pots - 1) / 2) * 10, x, d, (6, 6, 12), trim)
    return p + d * (tall + 22)


def smoke(w, p, d, k, team):
    """One thread going up, straight at first; then it finds the wind."""
    a, b = W.tangent_pair(d)
    go = W.unit(a * math.cos(0.8 + 0.35 * math.sin(k)) + b * math.sin(0.8 + 0.35 * math.sin(k)))
    s = np.cross(d, go)
    pts = []
    for t in np.linspace(0, 1, 60):
        pts.append(p + d * (300 * t ** 0.85) + go * 210 * t ** 2 + s * (6 + 38 * t) * math.sin(8.5 * t + k) + go * (4 + 22 * t) * math.cos(8.5 * t + k))
    w.part = "smoke"
    w.rod(np.array(pts), 21, 8, 29, lambda i, n: W.BLUE if i % 5 == 1 else team, normal=lambda q: go, fill=0.88, taper=lambda t: 0.55 + 1.5 * t - 0.9 * t ** 3)


def church(w, d, k, tiles, trim):
    a, b = W.tangent_pair(d)
    x, y = a * math.cos(k) + b * math.sin(k), b * math.cos(k) - a * math.sin(k)
    c = d * (G0 - 6)
    roof(w, c - y * 46, x, y, d, 62, 96, 78, 1.25, tiles, trim, 4)
    t = c + y * 34
    w.part = "tower"
    for j in range(6):                                           # the tower, open at the bells
        h = 18 + 36 * j
        if j == 4:
            for u in (-1, 1):
                for v in (-1, 1):
                    w.plate(t + (x * u + y * v) * 19 + d * h, x, d, (8, 8, 35), W.BLUE)
            w.part = "bell"
            for i in range(6):
                e = math.tau * i / 6
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(t + d * (h - 2) + o * 8.5, W.unit(o - 0.35 * d), d, (8, 4, 18), trim)
            w.part = "tower"
            continue
        for o, u in ((x, y), (-x, y), (y, x), (-y, x)):
            w.plate(t + o * 23 + d * h, o, d, (38, 6, 34), W.BLUE)
            if j == 3:
                w.part = "clock"
                for i in range(8):
                    e = math.tau * i / 8
                    v = u * math.cos(e) + d * math.sin(e)
                    w.plate(t + o * 29 + d * h + v * 13, o, v, (5, 4, 7), trim)
                w.plate(t + o * 29 + d * h + d * 5, o, d, (3, 4, 9), trim)
                w.part = "tower"
    w.part = "spire"
    for j in range(7):
        n = 8 if j < 3 else 6 if j < 5 else 4
        r = 31 * (1 - (j + 0.5) / 7.3)
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(t + d * (226 + 33 * j) + o * r, W.unit(o + 0.13 * d), W.unit(d - 0.13 * o), (math.tau * r / n * 0.84, 5, 31), tiles if j % 3 else trim)
    w.part = "cock"
    w.plate(t + d * 480, x, d, (4, 4, 34), W.BLUE)
    w.plate(t + d * 484 + y * 12, x, y, (15, 4, 24), trim)
    w.plate(t + d * 492 - y * 10, x, y + d, (9, 4, 16), trim)


def town(w):
    tops = []
    for k, d in enumerate(P0):
        q = int(np.argmax([d @ v for v in DISTRICT]))
        tiles, trim = W.TEAMS[q % 3], W.TEAMS[(q + 1) % 3]
        a, b = W.tangent_pair(d)
        near = np.sort(np.arccos(np.clip(P0 @ d, -1, 1)))[1:5] * G0
        if k in CHURCH:
            church(w, d, k, tiles, trim)
            continue
        t = 0.9 * k + (0 if k % 3 else math.pi / 2)
        x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        room = min(near[0], 150.0)
        wide, long = room * 0.60, room * 0.84
        h = 34 + 78 * ((k * 0.618) % 1.0) + (34 if k % 9 == 0 else 0)
        c = d * (G0 - 8)
        pitch = 1.0 + 0.35 * math.sin(3 * k)
        rise = roof(w, c, x, y, d, wide, long, h, pitch, tiles, trim, 3)
        if k % 2 == 0:                                           # an attic window standing out of the slope
            w.part = "dormer"
            z = 1 if k % 4 else -1
            m = c + d * (h + rise * 0.52) + x * z * (wide * 0.36)
            w.plate(m + d * 7, x * z, d, (18, 9, 20), W.BLUE)
            w.part = "window"
            w.plate(m + d * 8 + x * z * 7, x * z, d, (11, 4, 13), trim)
            w.part = "dormer"
            for s in (1, -1):
                w.plate(m + d * 23 + y * s * 6.5 + x * z * 2, W.unit(d + 0.8 * s * y), x, (15, 4, 24), tiles)
        side = 1 if k % 2 else -1
        top = chimney(w, c + d * (h + rise * 0.35) + y * side * long * 0.30 + x * wide * 0.17, d, x, y, rise * 0.75 + 30, trim, 1 + k % 3)
        tops.append(top)
        if k % 6 == 1:
            smoke(w, top, d, k, trim)
        if k % 3 == 0:
            w.sow(c + d * (h + rise + 18) - y * side * long * 0.3, d, (W.LEDGE, W.CLIMB)[(k // 3) % 2])
        elif k % 7 == 1:
            w.sow(d * G0 + x * (wide * 0.5 + 18), d, (W.BED, W.WATER)[k % 2])
    return tops


def lines(w, tops):
    """Washing from chimney to chimney, and wires, and birds on the wires."""
    T = np.array(tops)
    used = 0
    for i in range(0, len(T), 2):
        gap = np.linalg.norm(T - T[i], axis=1)
        j = int(np.argsort(gap)[1 + i % 2])
        if gap[j] > 175 or gap[j] < 50:
            continue
        p, q = T[i] - W.unit(T[i]) * 12, T[j] - W.unit(T[j]) * 12
        u = W.unit(p + q)
        go = W.unit(q - p)
        L = np.linalg.norm(q - p)
        sag = lambda t: p + (q - p) * t - u * 0.08 * L * 4 * t * (1 - t)
        w.part = "line"
        w.rod(np.array([sag(t) for t in np.linspace(0.10, 0.90, 30)]), 3, 3, 21, W.BLUE, normal=u, fill=0.94)
        n = int(L / 21)
        w.part = "washing"
        for m in range(2, n - 1):
            t = m / n
            if used % 3 == 2:                                    # some of the lines have only birds
                w.plate(sag(t) + u * 7, u, go + 0.2 * u, (6, 7, 11), W.TEAMS[(m + used) % 3])
                continue
            tall = (25, 16, 30, 20)[(m + i) % 4]
            w.plate(sag(t) - u * (tall / 2 + 5), np.cross(go, u) + 0.3 * u * math.sin(m), u, (15, 3, tall), W.TEAMS[(m * 2 + i) % 3] if (m + i) % 3 else W.BLUE)
        used += 1


def ground(w):
    for i, d in enumerate(W.fibonacci(1150) @ H.T):
        if (P0 @ d).max() > math.cos(34 / G0):
            continue
        a = W.tangent_pair(d)[0]
        w.part = "street"
        w.plate(d * (G0 - 13), d, a, (33, 6, 33), W.BLUE)
    for m, d in enumerate(W.fibonacci(34) @ H.T):                # and one or two people who should be in bed, on bicycles or brooms or kites
        a, b = W.tangent_pair(d)
        c = d * (830 + 190 * ((m * 0.618) % 1.0))
        go = a * math.cos(2.4 * m) + b * math.sin(2.4 * m)
        s = np.cross(d, go)
        w.part = "bird"
        w.plate(c, d, go, (11, 9, 34), W.BLUE)
        for z in (1, -1):
            v = W.unit(s * z + d * (0.55 * math.sin(1.9 * m)) - go * 0.25)
            w.plate(c + v * 24, np.cross(v, go), v, (17, 4, 36), W.TEAMS[m % 3])
            v2 = W.unit(s * z - d * 0.35 - go * 0.6)
            w.plate(c + v * 42 + v2 * 17, np.cross(v2, go), v2, (11, 4, 30), W.TEAMS[m % 3])


def moon(w):
    """A thin moon caught over the steepest street, with its dark side just showing."""
    d = MOON
    a, b = W.tangent_pair(d)
    c = d * 900
    x, y = W.unit(d + 0.5 * a), b
    y = W.unit(y - x * (y @ x))
    n = np.cross(x, y)
    w.part = "moon"
    for j in range(4):
        for i in range(30):
            e = math.pi * (0.14 + 1.72 * (i + 0.5) / 30)
            wide = 66 * math.sin(math.pi * (i + 0.5) / 30) ** 0.8
            r = 178 - wide * (j + 0.5) / 4
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * r + n * 13 * math.sin(math.pi * (j + 0.5) / 4), n, np.cross(n, o), (wide / 4 * 0.88, 9, 1.72 * math.pi * r / 30 * 0.90), W.TEAMS[(j == 0) + 0])
    for i in range(18):
        e = math.pi * (-0.13 + 0.26 * (i + 0.5) / 18)
        w.plate(c + (x * math.cos(e) + y * math.sin(e)) * 178, n, np.cross(n, x * math.cos(e) + y * math.sin(e)), (5, 7, 7), W.BLUE)


def build(w):
    tops = town(w)
    moon(w)
    lines(w, tops)
    ground(w)
    land.first(w, "moon", "stack", "pot", "window", "clock", "bell", "dormer", "tile", "ridge", "spire", "tower", "wall", "gable", "washing", "line", "smoke")


def by(i, x, y, h, th=80, fov=88):
    d = P0[i]
    a, b = W.tangent_pair(d)
    return {"pos": (d * (G0 + h) + a * x + b * y).tolist(), "target": (d * (G0 + th)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 26, "radius": 880, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "church": by(CHURCH[1], 270, 190, 270, 200),
    "ridges": by(30, 230, 150, 210, 110),
    "street": by(50, 170, -90, 130, 110, 98),
    "moon": {"pos": (MOON * 760 + W.tangent_pair(MOON)[0] * 470 - W.tangent_pair(MOON)[1] * 150).tolist(), "target": (MOON * 850).tolist(), "fov": 84, "up": MOON.tolist()},
    "smoke": by(CHURCH[2], -250, 230, 330, 260),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Walkingthedog", "cytoplasm": ("Sherd", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Silkmoth", "Space", 5), ("Firefly", "Charge", 6), ("Beetle", "Mass", 4))]
HIVES = []
