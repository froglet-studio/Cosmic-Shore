"""Pipes that will not touch one another: each takes a step, turns when it must, and never goes where another has been.

They all live on one square lattice, so two pipes can pass as close as they like and still leave the same gap. Every bend is a quarter circle.
"""
import math

import numpy as np

import land
import world as W

KEY = "pipework"
SEED = 971
NAME = "Pipework"
DESCRIPTION = "Eight great pipes wander round the core, turning square corners and never once touching. Climb in where one has come apart, ride it round the bends, and mind the steam."
ORIGIN = {
    "maker": "a hollow creature that only grows forward, into whatever room is left",
    "today": "roots and vines here stop when they meet something (ECOSYSTEM 9)",
    "needs": "a growth that turns instead of stopping",
}
H = W.frame([0.41, 0.47, 0.78], [0.9, -0.35, 0.1])
STEP, G0 = 146.0, 456.0
LOW, HIGH = 560.0, 1085.0
FACES = [np.array(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def walks():
    """Eight paths over the lattice, longest first, no place used twice."""
    rng = np.random.default_rng(SEED)
    n = int(HIGH / STEP) + 1
    free = {(x, y, z) for x in range(-n, n + 1) for y in range(-n, n + 1) for z in range(-n, n + 1)
            if LOW < STEP * math.sqrt((x + .5) ** 2 + (y + .5) ** 2 + (z + .5) ** 2) < HIGH - 40}
    out = []
    starts = [W.unit(d) * 760 for d in W.fibonacci(8)]
    for k in range(8):
        best = []
        for _ in range(60):                                      # many tries, keep the longest that turns often enough
            left = set(free)
            s = min(left, key=lambda c: float(np.linalg.norm((np.array(c) + .5) * STEP - starts[k])) + rng.uniform(0, 90))
            path, go = [s], None
            left.discard(s)
            run = 0
            while len(path) < 25:
                here = np.array(path[-1])
                ways = [f for f in FACES if tuple(here + f) in left and (go is None or not np.array_equal(f, -go))]
                if not ways:
                    break
                keep = [f for f in ways if go is not None and np.array_equal(f, go)]
                if keep and run < 4 and rng.random() < 0.62:
                    f = keep[0]
                    run += 1
                else:
                    turn = [f for f in ways if go is None or not np.array_equal(f, go)] or ways
                    f = turn[rng.integers(len(turn))]
                    run = 0
                go = f
                path.append(tuple(int(v) for v in here + f))
                left.discard(path[-1])
            if len(path) > len(best):
                best = path
        out.append(best)
        free -= set(best)
    return out


PATHS = walks()


def line(path):
    """The path in the cell, its corners rounded to quarter circles."""
    P = [H @ ((np.array(c) + 0.5) * STEP) for c in path]
    pts = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = W.unit(b - a), W.unit(c - b)
        if u @ v > 0.9:
            pts.append(b)
            continue
        r = STEP * 0.5
        m = b - u * r + v * r
        pts += [m - v * r * math.cos(t) + u * r * math.sin(t) for t in np.linspace(0, math.pi / 2, 9)]
    return np.array(pts + [P[-1]])


def ring(w, c, go, R, n, size, team, part, turn=0.0):
    a, b = W.tangent_pair(go)
    w.part = part
    for i in range(n):
        e = math.tau * i / n + turn
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * R, o, np.cross(go, o), (size[0], size[1], math.tau * R / n * 0.90), team)


def pipe(w, k):
    path = PATHS[k]
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    big = 1.0 if k % 3 == 0 else 0.78
    R = 46.0 * big
    p = line(path)
    n = len(path)
    gone = {n // 2, n // 2 + 1} if k % 2 == 0 else {n // 3}      # where it has come apart
    seg = W.resample(p, 39)
    total = len(seg) - 1
    lost = [int(total * (g + 0.2) / n) for g in gone]
    w.part = "pipe"
    land.tube(w, p, lambda f: R, 8 if big == 1 else 7, 39,
              lambda j, i, m: None if any(abs(j - x) < 2 for x in lost) else W.BLUE if j % 5 == 0 else team, 8, 0.90, 0.95)
    for x in lost:                                               # torn ends, splayed
        for s, g in ((x - 2, 1), (x + 2, -1)):
            if 0 < s < total:
                go = W.unit(seg[s + 1] - seg[s])
                c = seg[s + (g > 0)] + go * g * 16
                a, b = W.tangent_pair(go)
                w.part = "torn"
                for i in range(7):
                    e = math.tau * i / 7
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(c + o * (R + 9), o - go * g * 0.6, go * g + o * 0.6, (18, 7, 26 + 9 * (i % 3)), trim)
    for j in range(0, n - 1, 3):                                 # flanges, bolted
        a, b = (H @ ((np.array(path[j + s]) + 0.5) * STEP) for s in (0, 1))
        if j in gone or j + 1 in gone:
            continue
        ring(w, (a + b) / 2, W.unit(b - a), R + 9, 9, (15, 11), trim, "flange")
    for end, j, j2 in ((p[0], 0, 1), (p[-1], -1, -2)):           # the ends open like horns
        go = W.unit(end - p[j2])
        a, b = W.tangent_pair(go)
        w.part = "horn"
        for q in range(2):
            for i in range(9):
                e = math.tau * (i + 0.5 * q) / 9
                o = a * math.cos(e) + b * math.sin(e)
                r = R + 6 + 17 * q
                w.plate(end + go * (12 + 19 * q) + o * r, o - go * 0.7, go + o * 0.7, (math.tau * r / 9 * 0.88, 7, 23), team)
        w.sow(end + go * 46, W.unit(go + 1e-6), (W.BASKET, W.LEDGE)[k % 2])


def fittings(w):
    """Valves with their wheels, gauges with their needles, and one leak to each pipe."""
    for k, path in enumerate(PATHS):
        team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        R = 46.0 * (1.0 if k % 3 == 0 else 0.76)
        used = 0
        taken = {c for q in PATHS for c in q}
        for j in range(4, len(path) - 4, 3):
            here = np.array(path[j])
            go = np.array(path[j + 1]) - here
            if not np.array_equal(go, here - np.array(path[j - 1])):
                continue
            side = next((f for f in FACES if abs(int(f @ go)) == 0 and tuple(here + f) not in taken), None)
            if side is None:
                continue
            c, g, o = H @ ((here + 0.5) * STEP), W.unit(H @ go), W.unit(H @ side)
            t = np.cross(g, o)
            if used % 3 == 0:
                w.part = "valve"
                w.rod([c + o * (R + 6), c + o * (R + 58)], 13, 13, 26, W.BLUE, normal=lambda _c: g, fill=0.95)
                ring(w, c + o * (R + 62), o, 40, 12, (10, 11), third, "valve")
                for i in range(4):
                    e = math.tau * i / 4 + 0.4
                    x = g * math.cos(e) + t * math.sin(e)
                    w.plate(c + o * (R + 62) + x * 20, o, x, (8, 8, 25), third)
            elif used % 3 == 1:
                w.part = "gauge"
                w.rod([c + o * (R + 5), c + o * (R + 26)], 10, 10, 20, W.BLUE, normal=lambda _c: g)
                m = c + o * (R + 58)
                ring(w, m, t, 34, 12, (12, 9), trim, "gauge")
                for i in range(6):
                    e = math.tau * i / 6
                    x = g * math.cos(e) + o * math.sin(e)
                    w.plate(m - t * 5 + x * 15, t, x, (15, 5, 25), W.BLUE)
                x = g * math.cos(0.9 + k) + o * math.sin(0.9 + k)
                w.plate(m + t * 6 + x * 10, t, x, (5, 6, 32), third)
            else:
                w.part = "steam"
                for s in range(3):
                    w.rod([c + o * (R + 8 + 150 * q) + (g * math.cos(5 * q + 2.1 * s) + t * math.sin(5 * q + 2.1 * s)) * (4 + 34 * q) for q in np.linspace(0, 1, 16)], 13, 6, 27, W.BLUE if s else trim, normal=lambda _c: g, fill=0.72, taper=lambda f: 0.6 + 0.9 * f)
            used += 1


def floor(w):
    """Chequer plate, bolted down, with drains."""
    D = np.array([W.unit(H @ d) for d in W.fibonacci(10)])
    for i, p in enumerate(W.fibonacci(1000)):
        t = float(np.arccos(np.clip(D @ p, -1, 1)).min()) * G0
        k = int(np.argmax(D @ p))
        g = W.unit(np.cross(p, D[k]) + 1e-6)
        if t < 40:
            continue
        w.part = "drain" if t < 86 else "floor"
        w.plate(p * (G0 - 7), p, g, (34, 6, 38), W.TEAMS[k % 3] if t < 86 else W.BLUE)
        if t > 86 and i % 4 == 0:                                # the raised lozenges a boot can grip
            w.part = "grip"
            u = np.cross(p, g)
            for s in (-1, 1):
                w.plate(p * G0 + g * s * 9, p, g + u * s, (6, 6, 19), W.TEAMS[k % 3] if i % 24 == 0 else W.BLUE)
        elif t > 86 and i % 19 == 5:
            w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[i // 19 % 3])


def build(w):
    for k in range(8):
        pipe(w, k)
    fittings(w)
    floor(w)
    land.first(w, "flange", "valve", "gauge", "torn", "horn", "pipe", "steam", "drain", "grip")


def by(k, f, out, up, fov=88):
    """Beside pipe k, at the fraction f of its way, `out` units off toward the open middle of the room."""
    p = line(PATHS[k])
    i = int(f * (len(p) - 2))
    c, go = p[i], W.unit(p[i + 1] - p[i])
    d = W.unit(c)
    s = W.unit(np.cross(go, d) + 1e-3 * d)
    return {"pos": (c + s * out + d * up).tolist(), "target": (c + go * 60).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "bend": by(0, 0.3, 330, 120),
    "broken": by(6, 0.5, -300, 130),
    "valve": by(3, 0.6, 310, 90),
    "end": by(4, 0.02, 300, 130),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Churchorgan", "cytoplasm": ("Bolt", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "AirPlant", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Calla", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Firefly", "Charge", 6), ("Swallow", "Space", 5), ("Jerboa", "Time", 5), ("Hummingbird", "Charge", 4))]
HIVES = []
