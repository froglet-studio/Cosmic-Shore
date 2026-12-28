"""Somebody has pulled the plug: a sea draining through six holes, with everything that was floating on it.

Water keeps its turning as it goes in, so the nearer the hole the faster it must spin, and the surface dips where it hurries. That is the whole
shape: a wide slow dish, a throat that is nearly a pipe, and the foam drawn out into threads that wind tighter all the way down.
"""
import math

import numpy as np

import land
import world as W

KEY = "plughole"
SEED = 1021
NAME = "Down the Plughole"
DESCRIPTION = "Six whirlpools drain the sea into the core, with sailing ships going round in them. Ride the slow rim, overtake the ships, and let go down the throat before the water does."
ORIGIN = {
    "maker": "a drinker that pulls the whole sea past its mouth",
    "today": "the currents of a cell carry its motes and nothing larger (Docs/CELL_PARTS.md)",
    "needs": "a current that can turn a prism",
}
H = W.frame([0.48, 0.36, 0.80], [0.8, -0.6, 0.0])
G0, TOP = 456.0, 1055.0
HOLES = [W.unit(H @ np.array(d, float)) for d in ((1, 0.12, 0), (-1, 0.1, 0.12), (0.1, 1, -0.1), (0, -1, 0.14), (0.12, 0, 1), (0, 0.1, -1))]


def wide(r):
    """How far from its middle the water stands at the height r."""
    f = np.clip((r - G0) / (TOP - G0), 0, 1.2)
    return 40 + 60 * f + 215 * f ** 3.4


def swirl(k, e0, r0, r1, turns, n=160, off=0.0):
    """A thread of water from the height r0 down to r1. It turns faster as it nears the middle."""
    d = HOLES[k]
    a, b = W.tangent_pair(d)
    hand = 1 if k % 2 else -1
    r = np.linspace(r0, r1, n)
    R = wide(r) + off
    rate = 1 / (R + 30)
    e = e0 + hand * math.tau * turns * np.r_[0, np.cumsum(rate[1:])] / rate.sum()
    return d * r[:, None] + (a * np.cos(e)[:, None] + b * np.sin(e)[:, None]) * R[:, None], e


def funnel(w, k):
    d = HOLES[k]
    a, b = W.tangent_pair(d)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    out = lambda q: W.unit(q - d * (q @ d))
    n = 13
    for i in range(n):
        p, _ = swirl(k, math.tau * i / n, TOP - 6 * (i % 3), G0 + 26, 2.3)
        foam = i % 4 == 0
        w.part = "foam" if foam else "water"
        w.rod(p, 21 if foam else 27, 6, 30, team if foam else W.BLUE, normal=lambda q: out(q) - 0.45 * d, fill=0.93, taper=lambda t: 1.15 - 0.62 * t)
    for i in range(12):                                          # the slow water outside the rim, coming in
        q = np.linspace(0, 1, 60)
        R = wide(TOP) + 24 + 215 * q
        e = math.tau * (i + 0.5) / 12 - (1 if k % 2 else -1) * 0.95 * q
        p = d * np.sqrt(np.maximum(0, (TOP + 6 - 8 * q) ** 2 - R ** 2))[:, None] + (a * np.cos(e)[:, None] + b * np.sin(e)[:, None]) * R[:, None]
        p = p[np.max(np.array(HOLES) @ W.unit(p).T, axis=0) <= (W.unit(p) @ d) + 0.05]
        if len(p) > 12:
            w.part = "drift"
            w.rod(p, 19, 5, 33, team if i % 4 == 0 else W.BLUE, normal=lambda c: c, fill=0.80, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "drain"                                             # the plughole itself, a grate with six bars
    for R, wd in ((44, 13), (66, 17), (92, 11)):
        ring = [W.unit(d * G0 + (a * math.cos(e) + b * math.sin(e)) * R) * (G0 + 10) for e in np.linspace(0, math.tau, 70)]
        w.rod(ring, wd, 10, 24, other if R == 66 else W.BLUE, normal=lambda q: q, fill=0.93)
    for i in range(6):
        e = math.tau * i / 6
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (G0 + 6) + o * 20, d, o, (9, 10, 30), W.BLUE)
    if k % 2 == 0:                                               # the plug, on its chain, being carried round
        c = d * 770 + (a * math.cos(k) + b * math.sin(k)) * 20
        w.part = "plug"
        for R, h, m in ((34, 0, 12), (28, 13, 10)):
            for i in range(m):
                e = math.tau * i / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(c + o * R + d * h, o - 0.3 * d, d, (math.tau * R / m * 0.88, 6, 13), other)
        for h, s in ((-8, 40), (21, 30)):
            w.plate(c + d * h, d, a, (s, 5, s), other)
        w.part = "chain"
        for i in range(13):
            q = c + d * (34 + 15 * i) + a * 9 * math.sin(0.5 * i)
            w.plate(q, a if i % 2 else b, d, (10, 4, 14), W.BLUE)


def ship(w, c, go, up, k, f, whole=True):
    """A small ship under sail: a hull of planks, two masts, square sails that are full of the wrong wind."""
    go = W.unit(go)
    s = W.unit(np.cross(up, go))
    up = np.cross(go, s)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "hull"
    n = 7
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1
        beam = 19 * (1 - abs(t) ** 2.4) + 3
        lift = 7 * t * t
        for z in (1, -1):
            for h, q, lean in ((-3, 0.62, 0.9), (9, 1.0, 0.25)):
                nn = W.unit(s * z - up * lean + go * 0.5 * t * abs(t))
                w.plate(c + (go * t * 58 + s * z * beam * q + up * (h + lift)) * f, nn, go, (13 * f, 5 * f, 15.4 * f), W.BLUE if h < 0 else team)
        if abs(t) < 0.8:
            w.plate(c + (go * t * 58 + up * (7 + lift)) * f, up, go, (beam * 1.25 * f, 3 * f, 15 * f), W.BLUE)
    w.part = "mast"
    for x, tall in ((22, 82), (-20, 70)):
        w.rod([c + (go * x + up * 10) * f, c + (go * x + up * tall) * f], 4.5 * f, 4.5 * f, 36 * f, W.BLUE, normal=s, fill=0.95)
        w.part = "sail"
        for h, wd in ((30, 48), (52, 40), (70, 30)):
            if h > tall - 8:
                continue
            for z in (1, -1):
                w.plate(c + (go * (x + 9) + s * z * wd / 4 + up * h) * f, W.unit(go - 0.35 * z * s), up, (wd / 2 * 0.95 * f, 3.5 * f, 18 * f), other)
        w.part = "mast"
    w.plate(c + (go * 74 + up * 19) * f, up, go + 0.3 * up, (4 * f, 4 * f, 36 * f), W.BLUE)


def flotsam(w):
    """What is going round: four ships to a hole, deeper is smaller and further over, and barrels and planks between."""
    for k, d in enumerate(HOLES):
        for i, r in enumerate((1040, 985, 905, 800)):
            p, _ = swirl(k, 1.1 * k + 2.2 * i, TOP, G0 + 40, 2.3, 300, -17)
            j = int(np.argmin(np.abs(p @ d - r)))
            j = min(max(j, 1), len(p) - 2)
            c = p[j]
            go = p[j + 1] - p[j - 1]
            o = W.unit(c - d * (c @ d))
            up = W.unit(d * (0.85 - 0.16 * i) - o * (0.5 + 0.22 * i))
            ship(w, c + up * 9, go, up, k + i, (1.0, 0.92, 0.78, 0.6)[i])
        for i in range(9):
            p, _ = swirl(k, 0.8 + 2.4 * i, TOP, G0 + 40, 2.3, 200, -14)
            j = 14 + (i * 23) % 150
            c, go = p[j], W.unit(p[j + 1] - p[j - 1])
            o = W.unit(c - d * (c @ d))
            if i % 2:
                w.part = "barrel"
                x, y = W.tangent_pair(go)
                for s in range(7):
                    e = math.tau * s / 7
                    q = x * math.cos(e) + y * math.sin(e)
                    w.plate(c + q * 9, q, go, (7, 3, 24), W.TEAMS[(i + k) % 3])
            else:
                w.part = "plank"
                w.plate(c, -o + 0.6 * d, go + 0.4 * o, (9, 4, 38), W.TEAMS[(i + k) % 3])


def bed(w):
    """The bottom, drying: ripples that bend toward the nearest hole, shells and pools."""
    V, _ = land.ball(6)
    c = np.array(HOLES)
    turns = [1.9 if k % 2 else -1.9 for k in range(6)]
    turned = np.array([land.wind(v, c, turns, 0.42) for v in V])
    f = (turned @ H[:, 0]) * 17 + (turned @ H[:, 1]) * 9 + 0.5 * land.noise(SEED, 3.0)(V)
    clear = np.arccos(np.clip((V @ c.T).max(1), -1, 1)) * G0 > 106
    for at in np.arange(-22, 22, 0.9):
        for run in land.lines(np.asarray(f), at, where=clear):
            if land.span(run) * G0 > 60:
                w.part = "bed"
                w.rod(run * (G0 - 5), 15, 7, 31, W.BLUE, normal=lambda q: q, fill=0.92)
    for i, d in enumerate(W.fibonacci(90) @ H.T):
        if math.acos(min(1, (c @ d).max())) * G0 < 130:
            continue
        a, b = W.tangent_pair(d)
        if i % 3 == 0:
            w.sow(d * (G0 + 2), d, (W.BED, W.WATER, W.CLIMB)[(i // 3) % 3])
        elif i % 3 == 1:                                         # a scallop, half open
            w.part = "shell"
            for z in (1, -1):
                for j in range(6):
                    e = math.pi * (j + 0.5) / 6
                    o = a * math.cos(e) + (b * 0.75 + d * 0.62 * z) * math.sin(e)
                    w.plate(d * (G0 + 12) + d * 5 * z + o * 24, np.cross(o, a if abs(o @ a) < 0.7 else b), o, (6.5, 3, 24), W.TEAMS[(i // 3) % 3])


def build(w):
    for k in range(6):
        funnel(w, k)
    flotsam(w)
    bed(w)
    land.first(w, "hull", "sail", "mast", "plug", "barrel", "plank", "chain", "foam", "drain", "water", "drift", "shell")


def by(k, x, y, r, tr, fov=88):
    d = HOLES[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * x + b * y).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": (a if math.hypot(x, y) < 150 else d).tolist()}


SHOTS = {
    "whole": {"pos": (W.unit(HOLES[0] + HOLES[2] + HOLES[4]) * 1010).tolist(), "target": [0, 0, 0], "fov": 84, "up": HOLES[4].tolist()},
    "rim": by(0, 130, 60, 1090, 760, 92),
    "side": by(2, 400, 210, 740, 790),
    "throat": by(3, 20, 10, 880, 470, 96),
    "low": by(4, 250, -190, 540, 620, 92),
}
PARTS = {"nucleus": "Oilrig", "membrane": "Greatwave", "cytoplasm": ("Minnow", "streams"), "sky": "Culvert"}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 6), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Spoonbill", "Space", 3))]
HIVES = []
