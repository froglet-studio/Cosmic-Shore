"""A circuit board with a world for a board: chips on legs, coils, tall round cans, and copper that never turns but by half a corner.

The board is a ball in six squares. Copper runs in buses of parallel tracks that all turn together, each bus ends on the legs of a chip,
and light runs along some of it. Above stand a second layer of small boards on pillars, with ribbon cable looping between them.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "circuit"
SEED = 421
NAME = "Mainboard"
DESCRIPTION = "A whole world wired as one machine, with chips like city blocks and copper lanes between them. Follow a bus of tracks at full speed, dive through a coil, and duck under the chips between their legs."
ORIGIN = {
    "maker": "a mat of threads that carry a signal, laid down side by side because each follows the one next to it",
    "today": "creatures sense what is near them, and nothing passes a signal along (ECOSYSTEM 41.3.3)",
    "needs": "a living line that hands a touch from one end to the other",
}
F = W.frame([0.36, 0.80, 0.48], [0.90, -0.20, -0.38])
SIDES = [(F[:, i] * s, F[:, (i + 1) % 3], F[:, (i + 2) % 3]) for i in range(3) for s in (1, -1)]
#        what stands where on a side, in a 12 by 12 grid: kind, i, j, half width i, half width j
PLANS = [
    [("chip", 6, 6, 2.0, 2.0), ("can", 1.6, 1.6, 1, 1), ("can", 1.6, 10.2, 1, 1), ("coil", 10.3, 3.4, 1, 1), ("chip", 10, 9.6, 1.2, 0.8)],
    [("chip", 3.4, 6, 1.3, 2.6), ("coil", 8.6, 2.2, 1, 1), ("can", 9.8, 6, 1, 1), ("chip", 8.8, 9.8, 1.6, 0.9), ("can", 6.4, 6, 1, 1)],
    [("coil", 6, 6, 1, 1), ("chip", 2.2, 2.4, 1.2, 1.2), ("chip", 9.8, 9.6, 1.2, 1.2), ("can", 10, 2, 1, 1), ("can", 2, 10, 1, 1)],
]


def spot(side, i, j, r=1.0):
    nn, a, b = SIDES[side]
    p, q = [math.tan((x / 12 - 0.5) * math.pi / 2) for x in (i, j)]
    return W.unit(nn + a * p + b * q) * r


def square(side, i, j):
    d = spot(side, i, j)
    a = W.unit(spot(side, i + 0.05, j) - spot(side, i - 0.05, j))
    a = W.unit(a - d * (a @ d))
    return d, a, np.cross(d, a)


BOARD, CHIP, COPPER = W.TEAMS                                     # one colour to a material


def chip(w, side, i, j, hi, hj, k):
    """A dark lid over an open room on legs, with a frame of light round the lid and its mark in one corner."""
    U = 446 * math.pi / 2 / 12
    d, a, b = square(side, i, j)
    X, Y = hi * U * 1.12, hj * U * 1.12
    base, h, thick = d * 456, 66, 34
    team, trim = CHIP, W.BLUE
    big = X > 90
    w.part = "chip"
    for z, inset in ((h, 1.0), (h + thick, 0.92)):
        nx, ny = max(2, round(2 * X / 58)), max(2, round(2 * Y / 58))
        for p in range(nx):
            for q in range(ny):
                x, y = (2 * (p + 0.5) / nx - 1) * X * inset, (2 * (q + 0.5) / ny - 1) * Y * inset
                if big and z > h and abs(x) < X * 0.34 and abs(y) < Y * 0.34:
                    continue                                     # the die window
                w.plate(base + d * z + a * x + b * y, d, b, (2 * X * inset / nx * 0.94, 7, 2 * Y * inset / ny * 0.94), team)
    for s in (-1, 1):
        for n, L, along, off in ((round(2 * X / 58) or 1, X, a, b * s * Y), (round(2 * Y / 58) or 1, Y, b, a * s * X)):
            for p in range(max(1, n)):
                x = (2 * (p + 0.5) / max(1, n) - 1) * L
                w.plate(base + d * (h + thick / 2) + along * x + off, W.unit(off), along, (thick - 8, 7, 2 * L / max(1, n) * 0.92), trim)
    w.part = "leg"
    for s in (-1, 1):
        for L, along, off, edge in ((X, a, b * s, Y), (Y, b, a * s, X)):
            n = round(2 * L / 21)
            for p in range(n):
                x = (2 * (p + 0.5) / n - 1) * L * 0.95
                foot = base + along * x + off * (edge + 30)
                knee = base + along * x + off * (edge + 20) + d * h
                w.plate((foot + knee) / 2, off, knee - foot, (10, 6, h * 0.96), W.BLUE)
                w.plate(foot + off * 12 + d * 1, d, off, (12, 5, 26), W.BLUE)
    if big:                                                      # the die: a tiny city of light in the window
        w.part = "die"
        for p in range(4):
            for q in range(4):
                x, y = (p - 1.5) * X * 0.16, (q - 1.5) * Y * 0.16
                tall = 16 + 26 * ((p * 7 + q * 5 + k) % 4) / 3
                w.plate(base + d * (h + 8 + tall / 2) + a * x + b * y, a, d, (Y * 0.11, X * 0.10, tall), COPPER if (p + q) % 2 else W.BLUE)
    w.sow(base + d * (h + thick + 8) + a * X * 0.7 + b * Y * 0.7, d, W.LEDGE)
    w.sow(base + d * (h + thick + 8) - a * X * 0.7 - b * Y * 0.7, d, W.BED)


def can(w, side, i, j, k):
    """A capacitor: a tall can, one pale stripe down it, open at the top through a cross-cut lid."""
    d, a, b = square(side, i, j)
    H, R = (300, 250, 360)[k % 3], (52, 60, 46)[k % 3]
    team = BOARD
    w.part = "can"
    m, rows = 12, round(H / 58)
    for q in range(rows + 1):
        for s in range(m):
            g = math.tau * (s + 0.5) / m
            o = a * math.cos(g) + b * math.sin(g)
            z0 = 460 + H * q / rows
            if q == rows:
                w.plate(d * (z0 + 5) + o * R * 0.80, W.unit(d + o * 0.6), np.cross(d, o), (R * 0.42, 7, math.tau * R / m * 0.78), W.BLUE)
            elif q == 0 and s % 3 == 1:
                continue
            else:
                rr = R * (0.90 if q == 1 else 1.0)
                w.plate(d * (z0 + H / rows / 2) + o * rr, o, d, (math.tau * rr / m * 0.94, 7, H / rows * 0.94), W.BLUE if s in (0, 1) else team)
    for g in (0, math.pi / 2):
        o = a * math.cos(g) + b * math.sin(g)
        for s in (-1, 1):
            w.plate(d * (460 + H + 13) + o * s * R * 0.34, d, o, (9, 6, R * 0.56), COPPER)
    w.sow(d * (460 + H + 20) + a * R * 0.9, d, W.BASKET)


def coil(w, side, i, j, k):
    """A choke: wire wound on a standing ring, with a hole a pilot fits through."""
    d, a, b = square(side, i, j)
    c = d * 612
    R, r = 104, 34
    w.part = "coil"
    g0 = 0.6 * k
    way = a * math.cos(g0) + b * math.sin(g0)
    axis = np.cross(d, way)
    turns = 30
    for t in range(turns):
        g = math.tau * t / turns
        if abs((g - 1.5 * math.pi + math.pi) % math.tau - math.pi) < 0.22:
            continue
        o = way * math.cos(g) + d * math.sin(g)
        go = d * math.cos(g) - way * math.sin(g)
        for q in range(6):
            e = math.tau * (q + 0.5) / 6
            nn = o * math.cos(e) + axis * math.sin(e)
            w.plate(c + o * R + nn * r, nn, axis * math.cos(e) - o * math.sin(e), (14 + 3 * math.cos(e), 7, r * 1.08), W.BLUE if t % 5 == 0 else COPPER)
    w.part = "leg"
    for s in (-1, 1):
        w.rod([d * 458 + way * s * 78, d * 520 + way * s * 74, d * 536 + way * s * 62], 13, 10, 38, W.BLUE)
    w.sow(c + d * (R + r + 8), d, W.CLIMB)


def keep(side):
    out = []
    for kind, i, j, hi, hj in PLANS[side % 3]:
        out.append((i, j, hi + 0.75, hj + 0.75) if kind == "chip" else (i, j, 0.95, 0.95) if kind == "can" else (i, j, 0.6, 0.6))
    return out


def tracks(w):
    """Copper: every line of the grid is walked; a bus of lines side by side takes the same half corner round whatever stands in the way."""
    w.part = "track"
    step = 0.25
    U = 446 * math.pi / 2 / 12
    for side in range(6):
        K = keep(side)
        rng = np.random.default_rng(SEED + side)
        taken = np.zeros((49, 49), bool)
        for g in range(49):
            for h in range(49):
                x, y = g * step, h * step
                taken[g, h] = any(abs(x - i) < hi and abs(y - j) < hj for i, j, hi, hj in K)
        block = taken.copy()
        for bus in range(26):
            dirn = bus % 2
            lanes = int(rng.integers(3, 7))
            s0 = int(rng.integers(1, 48 - lanes))
            team = COPPER
            for l in range(lanes):
                pos, runs, cur = s0 + l, [], []
                for t in range(49):
                    ok = None
                    for sh in ((0, 1, -1) if (bus // 2) % 2 else (0, -1, 1)):
                        n = pos + sh
                        if 0 <= n < 49:
                            cell = (t, n) if dirn == 0 else (n, t)
                            if not taken[cell]:
                                ok = n
                                break
                    if ok is None:
                        if len(cur) > 5:
                            runs.append(cur)
                        cur = []
                        continue
                    pos = ok
                    cur.append((t, pos) if dirn == 0 else (pos, t))
                if len(cur) > 5:
                    runs.append(cur)
                for run in runs:
                    for c in run:
                        taken[c] = True
                    pts = np.array([spot(side, x * step, y * step, 453) for x, y in run])
                    w.rod(pts, 7.6, 5, 50, W.BLUE if l == lanes // 2 and bus % 3 == 0 else team, normal=lambda c: c)
                    for e in (run[0], run[-1]):
                        if 1 < e[0] < 47 and 1 < e[1] < 47:
                            d, a, b = square(side, e[0] * step, e[1] * step)
                            w.plate(d * 457, d, W.unit(a + b), (15, 5, 15), W.BLUE)
        free = [(g, h) for g in range(2, 47, 4) for h in range(2, 47, 4) if not block[g, h]]
        for n, (g, h) in enumerate(free):
            if n % 9 == 3:
                d = spot(side, g * step, h * step)
                w.sow(d * 460, d, W.WATER if n % 2 else W.BED)


def cards(w):
    """Upper boards on edge connectors, and ribbon cables that loop from one to the next."""
    rng = np.random.default_rng(SEED + 77)
    S = []
    for k, d in enumerate(W.fibonacci(12)):
        d = W.unit(d + 0.1 * rng.normal(size=3))
        a = W.unit(np.cross(d, F[:, k % 3] + 0.1))
        S.append((d, a, np.cross(d, a), 900 + 60 * (k % 3)))
    for k, (d, a, b, r) in enumerate(S):
        w.part = "card"
        for p in range(5):
            for q in range(3):
                if (p, q) == (2, 1):
                    continue
                w.plate(d * r + a * (p - 2) * 50 + b * (q - 1) * 50, d, a, (47, 6, 47), BOARD)
        for p in range(9):                                       # its edge of gold fingers
            w.plate(d * r + a * (p - 4) * 26 + b * 92, d, b, (15, 6, 28), W.BLUE)
        for p, q in ((-78, -34), (-78, 30), (76, -30), (74, 34)):
            for s in (-1, 1):
                w.plate(d * (r + s * 20) + a * p + b * q, d, a, (40, 18, 54), CHIP)
        if k % 3 == 0:
            w.sow(d * (r + 32) + a * 76 - b * 30, d, W.BASKET)
    w.part = "ribbon"
    done = set()
    for k, (d, a, b, r) in enumerate(S):
        near = sorted(range(len(S)), key=lambda q: -(S[q][0] @ d))[1:3]
        for q in near:
            if (min(k, q), max(k, q)) in done or len(done) > 11:
                continue
            done.add((min(k, q), max(k, q)))
            e, r2 = S[q][0], S[q][3]
            side = W.unit(np.cross(d, e))
            way = np.cross(side, d)
            g = math.acos(np.clip(d @ e, -1, 1))
            for l in range(7):
                pts = []
                for t in np.linspace(0.18, 0.82, 17):
                    h = r + (r2 - r) * t - 150 * math.sin(math.pi * (t - 0.18) / 0.64)
                    pts.append((d * math.cos(g * t) + way * math.sin(g * t)) * h + side * (l - 3) * 11)
                w.rod(np.array(pts), 9, 4, 48, COPPER if l % 2 else W.BLUE, normal=lambda c: c)


def build(w):
    k = 0
    for side in range(6):
        for kind, i, j, hi, hj in PLANS[side % 3]:
            if kind == "chip":
                chip(w, side, i, j, hi, hj, k)
            else:
                (can if kind == "can" else coil)(w, side, i, j, k)
            k += 1
    tracks(w)
    cards(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, card=W.TEAMS[2], coil=W.TEAMS[2], chip=W.TEAMS[1], can=W.TEAMS[1], track=W.TEAMS[0], ribbon=W.TEAMS[0], die=W.TEAMS[0])
    land.first(w, "die")


def eye(side, i, j, r, i2, j2, r2, fov=88):
    p = spot(side, i, j, r)
    return {"pos": p.tolist(), "target": spot(side, i2, j2, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "chip": eye(0, 1.0, 4.4, 700, 6, 6, 540),
    "bus": eye(1, 6.5, -0.5, 560, 6.0, 5.0, 500, 92),
    "coil": eye(2, 3.4, 5.2, 640, 6, 6, 612, 84),
    "cards": eye(3, 2, 2, 1040, 7, 7, 760, 90),
}
PARTS = {"nucleus": "Gears", "membrane": "Robot", "cytoplasm": ("Assemblyline", "layers"), "sky": "Circuitboard"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.45},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Scarab", "Charge", 4), ("Swift", "Charge", 5), ("Dragonfly", "Space", 4), ("Glasscud", "Space", 3))]
HIVES = []
