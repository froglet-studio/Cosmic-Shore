"""Five motorways at five heights, corkscrew ramps between them, and everybody trying to get home.

No two roads share a height, so none of them ever has to stop for another. That is all a junction is: a knot nobody can pull tight.
"""
import math

import numpy as np

import land
import world as W

KEY = "rushhour"
SEED = 953
NAME = "Rush Hour"
DESCRIPTION = "Five motorways cross and cross again round one world, with corkscrew ramps from each to the next. Fly between the lanes, under the signs and down the middle of a ramp. The traffic is not moving, so you may as well."
ORIGIN = {
    "maker": "creatures that all want to be somewhere else at the same moment",
    "today": "every creature flies its own way and leaves no road (ECOSYSTEM 20)",
    "needs": "paths that wear into place where many go",
}
H = W.frame([0.27, -0.66, 0.70], [0.9, 0.3, 0.2])
G0 = 456.0
LEVEL = [560, 665, 770, 875, 980]
AXES = [W.unit(H @ np.array(v, float)) for v in ([0.2, 0.1, 1.0], [1.0, 0.3, -0.2], [-0.4, 1.0, 0.2], [0.8, -0.7, 0.5], [-0.7, -0.5, 0.7])]
HALF = 56.0


def road(k, e):
    """A place on road k at angle e: a great circle that wanders from side to side."""
    n = AXES[k]
    a, b = W.tangent_pair(n)
    d = W.unit(a * math.cos(e) + b * math.sin(e) + n * 0.20 * math.sin(3 * e + k))
    return d * (LEVEL[k] + 13 * math.sin(2 * e + k))


def frame_at(k, e):
    up = W.unit(road(k, e))
    go = W.unit(road(k, e + 0.004) - road(k, e - 0.004))
    side = np.cross(up, go)
    bank = 0.24 * math.sin(3 * e + k)                            # leaned into the bend, as a road is
    return W.unit(up * math.cos(bank) + side * math.sin(bank)), go, W.unit(side * math.cos(bank) - up * math.sin(bank))


def motorway(w, k):
    team = W.TEAMS[k % 3]
    pts = np.array([road(k, e) for e in np.linspace(0, math.tau, 721)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    n = round(s[-1] / 58)
    at = np.interp((np.arange(n) + 0.5) / n * s[-1], s, np.linspace(0, math.tau, 721))
    L = s[-1] / n
    for i, e in enumerate(at):
        up, go, side = frame_at(k, e)
        c = road(k, e)
        w.part = "deck"
        for g in (-1, 1):
            w.plate(c + side * g * 29, up, go, (51, 7, L * 0.95), W.BLUE)
        w.part = "line"
        if i % 2:
            w.plate(c + up * 2, up, go, (5, 10, L * 0.7), team)
        w.part = "rail"
        for g in (-1, 1):
            w.plate(c + side * g * (HALF + 2) + up * 9, side, go, (12, 6, L * 0.95), team)
    m = 7 + k
    for i in range(m):                                           # a gantry over the road with a sign for each way
        e = math.tau * (i + 0.37) / m
        up, go, side = frame_at(k, e)
        c = road(k, e)
        w.part = "gantry"
        for g in (-1, 1):
            w.rod([c + side * g * (HALF + 16) - up * 8, c + side * g * (HALF + 16) + up * 78], 10, 10, 44, W.BLUE, normal=lambda _c: go, fill=0.97)
        w.rod([c - side * (HALF + 24) + up * 86, c + side * (HALF + 24) + up * 86], 10, 10, 48, W.BLUE, normal=lambda _c: go, fill=0.97)
        w.part = "sign"
        trim = W.TEAMS[(k + 1) % 3]
        for g in (-1, 1):
            q = c + side * g * 33 + up * 66 - go * 8 * g
            w.plate(q, go, side, (30, 6, 50), team)
            f = -go * g
            for h in (-1, 1):                                    # an arrow
                w.plate(q + f * 6 + up * 5 + side * h * 6, go, W.unit(up * -1 + side * h), (6, 5, 17), trim)
            w.plate(q + f * 6 - up * 4, go, up, (6, 5, 16), trim)
    if k < 2:                                                    # the two low roads stand on piers; the rest hang on their own turning
        for i in range(11):
            e = math.tau * (i + 0.8) / 11
            c = road(k, e)
            up, go, side = frame_at(k, e)
            d = W.unit(c)
            w.part = "pier"
            w.rod([d * G0, c - d * 14], 24, 15, 50, W.BLUE, normal=lambda _c, go=go: go, fill=0.96)
            w.plate(c - up * 13, up, side, (22, 9, 92), team)


def car(w, c, up, go, side, team, trim, kind):
    """kind 0 a car, 1 a van, 2 a lorry with its load."""
    long, tall = ((44, 11), (50, 26), (56, 14))[kind]
    w.part = "car"
    w.plate(c + up * (9 + tall / 2), up, go, (24, tall, long), team)
    if kind == 0:
        w.plate(c + up * 25 - go * 3, up, go, (19, 9, 22), W.BLUE)
    if kind == 2:
        w.plate(c + up * 32 - go * 74, up, go, (28, 34, 82), trim)
        w.plate(c + up * 29 + go * 12, up, go, (23, 14, 22), W.BLUE)
    w.part = "lamp"
    for g in (-1, 1):
        w.plate(c + up * 13 + side * g * 8 + go * (long / 2 + 3), go, side, (6, 5, 7), trim)


def traffic(w):
    for k in range(5):
        around = math.tau * LEVEL[k]
        for g in (-1, 1):                                        # two ways, one lane each, bunched the way traffic bunches
            n = int(around / 172)
            for i in range(n):
                e = math.tau * (i + 0.30 * math.sin(5 * math.tau * i / n + k) + 0.25 * g) / n
                if (i * 7 + k * 3 + g) % 9 == 0:
                    continue
                up, go, side = frame_at(k, e)
                kind = (0, 0, 1, 0, 2, 0, 0)[(i + 2 * k + g) % 7]
                j = i + k + (g > 0)
                car(w, road(k, e) + side * g * 30, up, go * g, side, W.TEAMS[j % 3], W.TEAMS[(j + 1) % 3], kind)


def ramps(w):
    """Corkscrews: a turn and a half from the edge of one road up to the edge of the next."""
    for k in range(4):
        for s in range(2):
            best = None
            for e in np.linspace(math.pi * s, math.pi * (s + 1), 120):           # where the next road up passes nearly overhead
                d = W.unit(road(k, e))
                n = AXES[k + 1]
                off = abs(math.asin(max(-1, min(1, float(d @ n)))))
                if best is None or off < best[0]:
                    best = (off, e)
            e = best[1]
            up, go, side = frame_at(k, e)
            c = W.unit(W.unit(road(k, e)) + (side * 0.24 + go * 0.18) * (1 if s else -1))
            a, b = W.tangent_pair(c)
            team = W.TEAMS[(k + s) % 3]
            turns, R = 1.6, 92.0
            pts = np.array([c * (LEVEL[k] + 14 + (LEVEL[k + 1] - LEVEL[k] - 14) * q) + (a * math.cos(math.tau * turns * q) + b * math.sin(math.tau * turns * q)) * (R + 40 * (2 * q - 1) ** 4) for q in np.linspace(0, 1, 120)])
            p = W.resample(pts, 37)
            for i in range(len(p) - 1):
                m, f = (p[i] + p[i + 1]) / 2, W.unit(p[i + 1] - p[i])
                o = W.unit(m - c * (m @ c))
                u = W.unit(np.cross(f, o))
                u = W.unit((u if u @ c > 0 else -u) - 0.22 * o)
                L = np.linalg.norm(p[i + 1] - p[i])
                w.part = "ramp"
                w.plate(m, u, f, (46, 7, L * 0.95), W.BLUE if i % 4 else team)
                w.part = "rail"
                w.plate(m + W.unit(np.cross(f, u) * np.sign(np.cross(f, u) @ o)) * 27 + u * 8, o, f, (15, 6, L * 0.95), team)


def city(w):
    """What the roads go over: blocks of low houses with lit windows, and a park where a pilot can rest."""
    F = np.array(W.fibonacci(30))
    E = np.array([W.unit(road(k, e)) for k in range(2) for e in np.linspace(0, math.tau, 200)])
    for i, p in enumerate(W.fibonacci(900)):
        dots = F @ p
        o = np.argsort(-dots)
        edge = (dots[o[0]] - dots[o[1]]) / np.linalg.norm(F[o[0]] - F[o[1]]) * G0
        k = int(o[0])
        g = W.unit(np.cross(F[k], [0.3, math.sin(k), math.cos(k)]))
        g = W.unit(g - p * (g @ p))
        w.part = "street"
        w.plate(p * (G0 - 8), p, g, (34, 6, 40), W.BLUE if edge > 12 else W.TEAMS[k % 3])
        if edge < 20:
            continue
        if k % 4 == 0:
            if i % 5 == 0:
                w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[i // 5 % 3])
            continue
        if i % 3 == 0:
            tall = 18 + 26 * ((i * 0.618) % 1)
            w.part = "house"
            w.plate(p * (G0 + tall / 2 - 2), p, g, (27, tall, 31), W.BLUE if i % 2 else W.TEAMS[(k + 1) % 3])
            w.plate(p * (G0 + tall + 4), p, g, (19, 7, 22), W.TEAMS[(k + 2) % 3])


def build(w):
    for k in range(5):
        motorway(w, k)
    ramps(w)
    traffic(w)
    city(w)
    land.first(w, "car", "lamp", "sign", "deck", "line", "rail", "ramp", "gantry", "pier", "house")


def by(k, e, p, q, h, fov=88):
    up, go, side = frame_at(k, e)
    c = road(k, e)
    return {"pos": (c - go * p + side * q + up * h).tolist(), "target": (c + go * 120).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 58},
    "lane": by(2, 0.9, 190, 0, 46, 92),
    "over": by(1, 2.6, 160, 210, 150, 90),
    "gantry": by(3, 4.3, 250, -40, 90, 86),
    "low": by(0, 5.4, 170, 190, 90, 92),
}
PARTS = {"nucleus": "Traffic", "membrane": "Middleoftheroad", "cytoplasm": ("Lamplight", "streams"), "sky": "Robots"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 6), ("Beetle", "Mass", 6), ("Hare", "Time", 4), ("Jerboa", "Time", 4))]
HIVES = []
