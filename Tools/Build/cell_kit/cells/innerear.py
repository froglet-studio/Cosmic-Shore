"""The inside of an ear as big as a world. Two snail shells stand on it, each one tunnel split along its length by a
shelf of hairs, and round its middle run six looping canals.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "innerear"
SEED = 211
NAME = "Inner Ear"
DESCRIPTION = "Two great snail shells and six looping canals. A shelf of fine hairs splits each shell from end to end. Fly up one side of it, turn round the tip where the shelf stops, and come down the other."
ORIGIN = {
    "maker": "grown by a living giant that listens: the shell for its sounds, the loops for its balance",
    "today": "the world lays the shells; the hairs are laid too, and do not sway",
    "needs": "hairs that lean away from a passing vessel, in a wave that runs up the shell",
}
AXIS = W.unit(np.array([0.42, 0.80, 0.43]))
_x, _y = W.tangent_pair(AXIS)
SHELL, SHELF, LOOP = W.RUBY, W.GOLD, W.JADE


def snail(s):
    """The middle of one shell, foot to tip, and how wide it is there."""
    t = np.linspace(0, 1, 900)
    a = math.tau * 2.15 * t ** 0.92 * s + (0.4 if s > 0 else 2.1)
    rho, h = 424 - 330 * t, s * (606 + 420 * t)
    P = (_x * (rho * np.cos(a))[:, None] + _y * (rho * np.sin(a))[:, None]) + AXIS * h[:, None]
    q = W.resample(P, 47)
    at = np.linspace(0, 1, len(q))
    return q, 126 - 52 * at


def canal(k):
    """One loop: its middle, its plane, and the points round it, a little squashed."""
    f = math.tau * k / 6 + 0.3
    d = W.unit(_x * math.cos(f) + _y * math.sin(f) + AXIS * 0.10 * (-1) ** k)
    e = np.cross(AXIS, d)
    n = W.unit((AXIS, e + 0.35 * d, AXIS + e)[k % 3])
    u = W.unit(d - n * (d @ n))
    v = np.cross(n, u)
    a = np.linspace(0, math.tau, 400)
    P = d * 762 + (u * np.cos(a)[:, None] * 218 + v * np.sin(a)[:, None] * 236)
    return d, n, W.resample(P, 46)


SNAILS = [snail(1), snail(-1)]
CANALS = [canal(k) for k in range(6)]


def build(w):
    rng = w.rng
    seats = []
    for s, (L, R) in zip((1, -1), SNAILS):
        n = len(L) - 1
        for m in range(n):
            c, go, r = (L[m] + L[m + 1]) / 2, W.unit(L[m + 1] - L[m]), (R[m] + R[m + 1]) / 2
            up = W.unit(AXIS * s - go * (go @ AXIS * s))
            side = np.cross(go, up)
            side = side if side @ (c - AXIS * (c @ AXIS)) > 0 else -side   # away from the shell's middle
            many = max(8, round(math.tau * r / 50))
            window = m % 13 in (6, 7) and m < n - 6
            w.part = "shell"
            for q in range(many):
                f = math.tau * (q + 0.5 * (m % 2)) / many
                o = up * math.sin(f) + side * math.cos(f)
                if window and o @ side > 0.62:
                    continue
                run = (L[m + 1] - L[m]) + o * (R[m + 1] - R[m])
                bend = 1.0 + 0.5 * r / max(120, np.linalg.norm(c - AXIS * (c @ AXIS))) * (o @ side)
                if w.plate(c + o * r, o, run, (math.tau * r / many * 0.9, 9, 42 * bend), W.BLUE if m % 13 == 0 else SHELL):
                    seats.append((c + o * r, -o))
            if m > n - 5:
                continue                                       # no shelf at the tip: this is where to turn
            w.part = "shelf"
            lanes = max(2, round(2 * (r - 14) / 44))
            for q in range(lanes):
                x = (q + 0.5) / lanes * 2 - 1
                bend = 1.0 + 0.5 * r / max(120, np.linalg.norm(c - AXIS * (c @ AXIS))) * x
                w.plate(c + side * x * (r - 12), up, go, (2 * (r - 12) / lanes * 0.9, 17, 42 * bend), W.BLUE if q == 0 else SHELF)
            if m > n - 12:
                continue                                       # and no hairs just before it, so the turn is clear
            w.part = "hair"                                    # four rows of hairs, each row taller than the last
            for q in range(4):
                p = c + side * (q - 2.2) * r * 0.20
                for e in (-0.25, 0.25):
                    tall = (20 + 9 * q) * r / 110
                    w.plate(p + go * 46 * e + up * (tall / 2 + 6), side, W.unit(up + side * 0.25), (8, 6, tall), LOOP)
    w.part = "canal"
    for k, (d, nrm, L) in enumerate(CANALS):
        n = len(L) - 1
        for m in range(n):
            c, go = (L[m] + L[m + 1]) / 2, W.unit(L[m + 1] - L[m])
            t = m / n
            swell = 26 * math.exp(-((t - 0.72) / 0.07) ** 2)   # the bulb each canal has near one end
            r = 74 + swell
            out = np.cross(go, nrm)
            out = out if out @ (c - d * 762) > 0 else -out
            for q in range(10):
                f = math.tau * (q + 0.5 * (m % 2)) / 10
                o = out * math.cos(f) + nrm * math.sin(f)
                if m % 9 in (3, 4) and o @ nrm > 0.55 or m % 9 in (7, 8) and o @ nrm < -0.55:
                    continue
                bend = 1 + r / 227 * (o @ out)
                if w.plate(c + o * r, o, go, (math.tau * r / 10 * 0.88, 9, 41 * bend), W.BLUE if m % 9 == 0 else LOOP):
                    seats.append((c + o * r, -o))
            if swell > 14:
                w.plate(c - out * (r - 34), out, go, (30, 40, 24), SHELF)
        w.part = "canal"
    for s, (L, R) in zip((1, -1), SNAILS):
        w.part = "mouth"
        w.ring(L[0] - W.unit(L[1] - L[0]) * 14, W.unit(L[1] - L[0]), R[0] + 5, 20, 18, 24, W.BLUE)
    w.part = "ground"                                          # the skin of the middle ear: long swirls between the shells and the loops
    for x in W.fibonacci(1300):
        z = x @ AXIS
        lon = math.atan2(x @ _y, x @ _x)
        swirl = math.sin(3 * lon + 9 * z)
        along = W.unit(np.cross(AXIS, x) + AXIS * 0.5 - x * (0.5 * z)) if abs(z) < 0.98 else W.tangent_pair(x)[0]
        r = 476 + 14 * swirl
        w.plate(x * r, x, along, (40, 15 if swirl > 0 else 10, 45), W.BLUE if abs(swirl) < 0.16 else SHELF if swirl > 0 else SHELL)
        if swirl > 0.93:
            w.sow(x * (r + 6), x, (W.BED, W.LEDGE)[int(abs(lon) * 10) % 2])
    P = np.array([p for p, _ in seats])
    order = rng.permutation(len(seats))
    for i, j in enumerate(Q.spaced(P[order], 170, 90)):
        p, n = seats[order[j]]
        w.sow(p + n * 6, n, (W.CLIMB, W.BASKET)[i % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_L = SNAILS[0][0]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1010, "distance": 0.96, "centreOrigin": True, "fov": 48},
    "gallery": eye(_L[8] + AXIS * 52, _L[13] + AXIS * 44, 94),
    "tip": eye(_L[-11] + AXIS * 30, _L[-5] + AXIS * 10, 96),
    "loop": eye(CANALS[1][2][6], CANALS[1][2][11], 94),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Slowtown", "cytoplasm": ("Helix", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.7},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.2},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Time"), ("Copepod", "Space"), ("Spore", "Mass"), ("FanWorm", "Space"), ("Wisp", "Charge"), ("Glasscud", "Time"))]
HIVES = []
