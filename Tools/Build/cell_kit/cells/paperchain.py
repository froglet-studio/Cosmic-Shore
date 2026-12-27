"""You fold it, and you fold it again, and then for a moment you have to trust yourself.
"""
import math

import numpy as np

import land
import world as W

KEY = "paperchain"
SEED = 2243
NAME = "Not Along the Fold"
DESCRIPTION = "Three chains of paper people hold hands right round the core, each one cut from a single strip, so they are all the same person, back and front in turn, still bent a little at the folds. The scissors that did it are standing open, as tall as a tree. The core has been folded and snipped as well, and has come out as a snowflake. Go in and out between the people, under the arms. In one place somebody did cut along the fold, and there are two hands there with nothing in them."
ORIGIN = {
    "maker": "somebody aged six, with their tongue out",
    "today": "things here that match were each grown to match",
    "needs": "one shape, cut once, through a great many layers",
}
G0 = 452.0
H = W.frame([0.28, 0.88, 0.38], [0.93, -0.32, 0.06])
A, B, C = W.TEAMS
#  half a person, from the fold through the middle out to the fold at the fingertips. The other half is the same half.
HALF = {
    "girl": ("##......", "###.....", "###.....", "##......", "#......#", "####.###", "#######.", "####....", "####....", "#####...", "#####...", "######..", "######..", ".##.....", ".##.....", ".###...."),
    "boy": ("##......", "###.....", "###.....", "##......", "#......#", "####.###", "#######.", "####....", "####....", "####....", "####....", "####....", ".###....", ".###....", ".###....", ".####..."),
    "bear": ("..##....", "#####...", "####....", "#####...", "###.....", "#####.##", "########", "######..", "#####...", "######..", "######..", "#####...", ".####...", ".###....", ".####...", "........"),
}
SPAN = 15                                                        # squares from one middle to the next


def ring(w, kind, axis, R, S, hue, trim, count, cut=()):
    """One strip, standing on its edge round the core. Every person is a panel between two folds."""
    a, b = W.tangent_pair(axis)
    rows = HALF[kind]
    w.part = kind
    for k in range(count):
        for half in (-1, 1):
            e0 = math.tau * k / count
            e1 = e0 + half * math.pi / count
            g0, g1 = a * math.cos(e0) + b * math.sin(e0), a * math.cos(e1) + b * math.sin(e1)
            p0, p1 = g0 * (R + 30), g1 * (R - 30)                # out at the middles, in at the hands
            t = p1 - p0
            L = np.linalg.norm(t)
            t = W.unit(t)
            n = np.cross(axis, t)
            for r, row in enumerate(rows):
                for c, ch in enumerate(row):
                    if ch == ".":
                        continue
                    if c >= 6 and (k, half) in cut:
                        continue
                    if r == 1 and c == 1:
                        continue                                 # an eye
                    x = (c + 0.5) / 8 * L
                    w.plate(p0 + t * x + axis * ((7.5 - r) * S), n, axis, (L / 8 * 0.95, 6, S * 0.95), trim if r in (7, 9) and kind != "bear" or r == 6 and kind == "bear" else hue)


def scissors(w):
    """Open, handles down on the core, points in the air."""
    d = W.unit(H @ np.array((0.80, 0.52, 0.30)))
    x, y = W.tangent_pair(d)
    pivot = d * (G0 + 262)
    w.part = "scissors"
    for m in (-1, 1):
        v = W.unit(d * math.cos(0.30) + x * m * math.sin(0.30))
        s = np.cross(y, v)
        off = y * m * 7
        for i in range(9):                                       # a blade, tapering
            wide = 44 - 4.2 * i
            w.plate(pivot + off + v * (22 + 40 * i), y, v, (wide, 6, 38), W.BLUE if i % 4 else A)
        for i in range(3):
            w.plate(pivot + off - v * (22 + 34 * i), y, v, (30, 8, 32), W.BLUE)
        c = pivot + off - v * 166 - x * m * 8                    # finger holes
        for i in range(14):
            t = math.tau * (i + 0.5) / 14
            o = v * math.cos(t) * 1.25 + s * math.sin(t)
            g = W.unit(-v * math.sin(t) * 1.25 + s * math.cos(t))
            w.plate(c + o * 50, W.unit(np.cross(y, g)), g, (22, 17, 25), B)
    for i in range(8):
        t = math.tau * (i + 0.5) / 8
        o = d * math.cos(t) + x * math.sin(t)
        for m in (-1, 1):
            w.plate(pivot + o * 11 + y * m * 17, y, o, (9, 7, 18), C)


def snips(w):
    """What fell out."""
    w.part = "snip"
    rng = np.random.default_rng(SEED)
    for i, d in enumerate(W.fibonacci(150)):
        if i % 2:
            continue
        r = 540 + 420 * rng.random()
        n = W.unit(rng.normal(size=3))
        t = W.tangent_pair(n)[0]
        q = np.cross(n, t)
        s = 13 + 9 * rng.random()
        for j in range(2):                                       # little triangles and diamonds
            w.plate(d * r + t * j * s * 0.95, n, q, (s * 0.9, 4, s * (1.9 - 1.0 * j)), (A, B, C)[i // 2 % 3])


def snowflake(w):
    """The core, in a sheet of paper that has been folded in twelve and cut, on both sides."""
    w.part = "flake"
    Y = H[:, 1]
    m = 62
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = 12 * max(1, round(math.tau * r / 27 / 12))
        rho = (math.pi / 2 - abs(lat)) / (math.pi / 2)
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            a = abs(math.remainder(q, math.tau / 6)) / (math.pi / 6)          # nought along a spoke and one on the fold
            hole = (0.16 < rho < 0.30 and a > 0.34 - 1.6 * abs(rho - 0.23)) or (abs(a - 0.42) < 0.33 - 2.0 * abs(rho - 0.47) and 0.36 < rho < 0.58) \
                or (rho > 0.52 and a > 1.12 - 1.5 * abs(rho - 0.70) - 0.45 * (abs(rho - 0.70) < 0.10)) or (0.68 < rho < 0.86 and abs(a - 0.30) < 0.24 - abs(rho - 0.77)) or (rho > 0.93 and int(a * 5) % 2)
            if hole:
                continue
            d = Y * math.sin(lat) + (H[:, 0] * math.cos(q) + H[:, 2] * math.sin(q)) * math.cos(lat)
            t = H[:, 2] * math.cos(q) - H[:, 0] * math.sin(q)
            lift = 9 * (1 - a) if rho < 0.9 else 0               # the creases have not quite gone
            w.plate(d * (G0 + lift), d, t, (math.pi * G0 / m * 0.93, 6, math.tau * r / n * 0.93), A if a > 0.09 else W.BLUE)
            if (3 * i + 5 * j) % 23 == 0:
                w.sow(d * (G0 + lift + 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


AX = [W.unit(H @ np.array(v, float)) for v in ((0.10, 1.0, 0.12), (0.62, -0.10, 0.78), (0.70, 0.62, -0.36))]


def build(w):
    scissors(w)
    ring(w, "girl", AX[0], 960.0, 17.0, C, B, 24, ((5, 1), (6, -1)))
    ring(w, "boy", AX[1], 770.0, 14.0, A, C, 22)
    ring(w, "bear", AX[2], 600.0, 11.5, B, W.BLUE, 20)
    snips(w)
    snowflake(w)
    land.first(w, "girl", "boy", "bear", "scissors", "flake", "snip")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (H[:, 1] if up is None else np.asarray(up)).tolist()}


def by(axis, e, r, h, e2, r2, fov=88):
    a, b = W.tangent_pair(axis)
    p = (a * math.cos(e) + b * math.sin(e)) * r + axis * h
    return look(p, (a * math.cos(e2) + b * math.sin(e2)) * r2, fov, axis)


E = math.tau / 24
SD = W.unit(H @ np.array((0.80, 0.52, 0.30)))
SHOTS = {
    "whole": {"azimuth": 20, "elevation": 24, "radius": 1000, "distance": 1.0, "centreOrigin": True, "fov": 84},
    "girls": by(AX[0], 2.6, 700, 60, 3.05, 960),
    "cut": by(AX[0], 5.5 * E - 0.12, 690, 20, 5.5 * E, 960, 92),
    "boys": by(AX[1], 0.9, 1020, 70, 1.35, 770),
    "scissors": look(SD * 820 + W.tangent_pair(SD)[1] * 520, SD * 690, 92, SD),
    "flake": look(H[:, 1] * 900 + H[:, 0] * 160, H[:, 1] * 440, 84, H[:, 2]),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Paperdolls", "cytoplasm": ("Snowflake", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Hummingbird", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
