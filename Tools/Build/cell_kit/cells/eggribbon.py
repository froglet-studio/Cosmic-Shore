"""One egg ribbon, laid in a single unbroken spiral from pole to pole: a ruffled wall with a winding hall beside it.

A sea slug sets its eggs in a ribbon glued along one edge. The foot of this one runs on the shore of the core and its
free edge ripples far out, so the hall between two turns swells and narrows as it goes. The eggs sit in rows in the skin.
"""
import math

import numpy as np

import world as W

KEY = "eggribbon"
SEED = 13
NAME = "Egg Ribbon"
DESCRIPTION = "A sea slug laid one ruffled ribbon of eggs round the core, from one pole to the other. Follow the winding hall between its turns, or slip through a tear into the next."
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Insidethefridge", "cytoplasm": ("Swarm", "knot"), "sky": "Slowcoaches"}
ORIGIN = {
    "maker": "a giant Spanish Dancer that crawled once from pole to pole, laying as it went",
    "today": "builder colonies lay mass along a plan as they travel (BUILDERS_AND_THIEVES 2); a plant seeds where it stands",
    "needs": "a creature that lays: as it crawls it leaves a ribbon of small crystals that hatch into its young",
}
TURNS = 5.6
FOOT, HIGH = 428.0, 470.0
ROWS = 12
AXIS = W.unit(np.array([0.36, 0.84, 0.40]))
_U, _V = W.tangent_pair(AXIS)


def ribbon(t, v):
    """t runs the length, pole to pole; v from the glued foot to the free edge."""
    th = 0.30 + (math.pi - 0.60) * t
    a = TURNS * math.tau * t
    swell = math.sin(math.pi * min(1, max(0, t))) ** 0.45
    s = a * (0.35 + 0.65 * math.sin(th)) * 7.4                  # ruffles keep one size along the ribbon
    wave = math.sin(s + 0.7 * math.sin(s * 0.31)) + 0.30 * math.sin(2.0 * s + 1.1)
    th += (wave * 0.092 * v ** 1.5 + 0.022 * math.sin(s * 3.1) * v ** 4)
    a += 0.05 * math.cos(s) * v * v
    r = FOOT + HIGH * (0.52 + 0.48 * swell) * v
    return r * (AXIS * math.cos(th) + (_U * math.cos(a) + _V * math.sin(a)) * math.sin(th))


def stations(step):
    """Even steps along the ribbon, measured half way up it."""
    T = np.linspace(0, 1, 9000)
    p = np.array([ribbon(t, 0.0) * 1.5 for t in T])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.interp(np.linspace(0, d[-1], int(d[-1] / step)), d, T)


def build(w):
    S = stations(46)
    n = len(S)
    for i in range(1, n - 1):
        t, dt = S[i], (S[i + 1] - S[i - 1]) / 4
        torn = i % 47                                           # a tear every so often, a door into the next hall
        third = (i // 47) % 3
        for j in range(ROWS):
            if torn < 5 and 3 <= j <= 7 and abs(torn - 2) + abs(j - 5) < 4:
                continue
            v, dv = (j + 0.5) / ROWS, 0.5 / ROWS
            p = ribbon(t, v)
            x, y = ribbon(t + dt, v) - ribbon(t - dt, v), ribbon(t, v + dv) - ribbon(t, v - dv)
            nn = W.unit(np.cross(x, y))
            band = 3 if j == ROWS - 1 else (0 if j < 5 else 1 if j < 8 else 2)
            w.part = "skin"
            w.plate(p, nn, y, (np.linalg.norm(x) * 0.86, 2.6, np.linalg.norm(y) * 0.86), W.BLUE if band == 3 else W.TEAMS[(band + third) % 3])
            if j in (2, 5, 8) and i % 2 == 0:                   # an egg in the skin, standing out on both sides
                w.part = "egg"
                for m in (-1, 1):
                    w.add(p + nn * m * 9, W.frame(W.unit(y) + W.unit(x), nn), (11, 11, 11), W.BLUE)
        if i % 9 == 4:
            nn = W.unit(np.cross(ribbon(t + dt, 0.5) - ribbon(t - dt, 0.5), ribbon(t, 0.6) - ribbon(t, 0.4)))
            m = 1 if i % 2 else -1
            w.sow(ribbon(t, 0.42) + nn * m * 8, nn * m, W.WATER)
            w.sow(ribbon(t, 1.0) * 1.008, ribbon(t, 1.0), W.LEDGE)
    for k in range(70):                                         # the floor of the hall
        t = 0.06 + 0.88 * (k + 0.5) / 70
        half = 0.5 / TURNS
        a = ribbon(t, 0.0)
        b = ribbon(min(0.999, t + half * 2), 0.0)
        c = W.unit(a + b)
        w.sow(c * 424, c, (W.BED, W.BED, W.BASKET)[k % 3])
    w.part = "pole"                                             # the first turn starts and the last one ends in a tight curl
    for m in (0, 1):
        for q in range(26):
            a = q * 0.42
            r = 16 + 3.6 * q
            th = r / 470 if m == 0 else math.pi - r / 470
            d = AXIS * math.cos(th) + (_U * math.cos(a) + _V * math.sin(a)) * math.sin(th)
            w.plate(d * (452 + 1.5 * q), np.cross(d, W.unit(np.cross(AXIS, d) + 1e-6)), d, (min(20, r * 0.36), 3, 44 + q), W.TEAMS[q // 9 % 3])


def hall(t, r=640, ahead=0.035, fov=86):
    h = 0.5 / TURNS
    mid = lambda q: W.unit(ribbon(q - h, 0) + ribbon(q + h, 0)) * r
    return {"pos": mid(t).tolist(), "target": mid(t + ahead).tolist(), "fov": fov}


SHOTS = {
    "whole": {"pos": (AXIS * 700 + _U * 1750 + _V * 700).tolist(), "target": [0.0, 0.0, 0.0], "fov": 50},
    "hall": hall(0.46),
    "pole": {"pos": (AXIS * 1650 + _U * 420).tolist(), "target": (AXIS * 200).tolist(), "fov": 58},
    "edge": hall(0.60, 930, 0.05, 74),
}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.6},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.4},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.5},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": "SpanishDancer", "element": e, "count": 4, "spec": "spanish_dancer"} for e in ("Time", "Space")] + [
    {"species": s, "element": e, "count": 4} for s, e in (
        ("Salp", "Time"), ("Ray", "Time"), ("Copepod", "Charge"), ("Clawfish", "Mass"))]
HIVES = []
