"""Launch day, six times over: six rockets on six pads round one world, each at its own second of the count.

A rocket is a pipe of rings with a few great engines at the foot, and it stands beside a tower that holds it with arms. One stands with its
arms still closed, one has let go, one is a little way up on a column of fire, and one has already dropped its first stage.
"""
import math

import numpy as np

import land
import world as W

KEY = "countdown"
SEED = 673
NAME = "Countdown"
DESCRIPTION = "Six rockets stand round the world, each at its own second of the count. Climb the inside of one from engine to nose, slip between two stages as they part, and mind the fire."
ORIGIN = {
    "maker": "seeds so heavy that only fire will lift them, and a tree that holds each one upright until it is ready",
    "today": "seeds drift or fall, and none leaves its cell under its own power (ECOSYSTEM 41.3)",
    "needs": "a seed that spends its own mass to climb",
}
F = W.frame([0.5, 0.5, 0.707], [0.7, -0.7, 0.1])
PADS = [F[:, 0], F[:, 1], F[:, 2], -F[:, 0], -F[:, 1], -F[:, 2]]
#        how far it has risen, how far its stages have parted, how open the arms are
COUNT = [(0, 0, 0.0), (0, 0, 0.5), (0, 0, 1.0), (62, 0, 1.0), (125, 0, 1.0), (92, 74, 1.0)]
R = 58.0


def ringed(w, base, d, x, y, r, m, tall, teams, thick=8, skip=()):
    for i in range(m):
        if i in skip:
            continue
        o = x * math.cos(math.tau * (i + 0.5) / m) + y * math.sin(math.tau * (i + 0.5) / m)
        w.plate(base + o * r, o, d, (2 * r * math.tan(math.pi / m) * 0.94, thick, tall), teams(i))


def rocket(w, k):
    d = PADS[k]
    x, y = W.tangent_pair(d)
    rise, part, _open = COUNT[k]
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    z = 516.0 + rise
    small = 0.86 if rise > 50 else 1.0                           # the ones in flight are shorter, to have sky over them
    way = lambda e: x * math.cos(e) + y * math.sin(e)
    w.part = "engine"
    for q in range(5):                                           # five bells, one in the middle
        c = way(math.tau * q / 4 + math.pi / 4) * (39 if q < 4 else 0)
        land.tube(w, [d * z + c, d * (z - 40) + c], lambda f: 6 + 8 * math.sqrt(f), 6, 20, lambda _k, _i, _n: trim, 4)
    w.part = "stage"
    rows, H = 5, 47 * small
    for j in range(rows):
        ringed(w, d * (z + 8 + H * (j + 0.5)), d, x, y, R, 12, H * 0.95, lambda i, j=j: W.BLUE if j == 3 or (j == 0 and i % 2) else team, skip=(0, 1) if j == 2 else ())
    for q in range(4):                                           # fins
        o = way(math.tau * q / 4)
        for j, (wide, h) in enumerate(((62, 0), (46, 1), (26, 2))):
            w.plate(d * (z + 6 + 34 * h) + o * (R + 7 + wide / 2), np.cross(o, d), d, (wide, 8, 32), trim)
    top = z + 8 + H * rows
    if part:                                                     # the two stages, parting, with the sparks of it between
        for i in range(10):
            o = way(math.tau * i / 10)
            w.part = "spark"
            w.plate(d * (top + 20 + 26 * (i % 3)) + o * (R + 14 + 9 * (i % 2)), o, W.unit(o + d * 0.3), (8, 6, 22), W.TEAMS[2])
    else:                                                        # or the open lattice that joins them
        w.part = "lattice"
        for i in range(12):
            a, b = way(math.tau * i / 12), way(math.tau * (i + (1 if i % 2 else -1) * 0.8) / 12)
            w.plate(d * (top + 17) + (a + b) / 2 * (R - 4), a, d * 32 + (b - a) * R * 0.8, (7, 6, 32), trim)
    z = top + 34 + part
    r2 = 45.0
    w.part = "stage"
    rows, H = 3, 44 * small
    for j in range(rows):
        ringed(w, d * (z + H * (j + 0.5)), d, x, y, r2, 10, H * 0.95, lambda i, j=j: W.BLUE if j == 1 else team, skip=(3, 4) if j == 0 else ())
    z += H * rows
    w.part = "nose"
    for j, (a, b, m, tall) in enumerate(((r2, 40, 10, 26), (40, 30, 8, 28), (30, 17, 7, 28), (17, 6, 5, 28))):
        land.tube(w, [d * z, d * (z + tall)], lambda f, a=a, b=b: a + (b - a) * f, m, 30, lambda _k, _i, _n: trim, 7)
        z += tall
    w.plate(d * (z + 20), x, d, (6, 6, 36), W.BLUE)
    w.sow(d * (z + 42), d, W.BASKET)
    if rise:                                                     # what holds it up
        w.part = "fire"
        for q, (r, m, n) in enumerate(((13, 5, W.BLUE), (30, 8, W.TEAMS[2]), (49, 11, W.TEAMS[2]))):
            pts = [d * (466 + (z0 - 466) * f) for z0 in (510 + rise - 44,) for f in np.linspace(1, 0, 9)]
            if np.linalg.norm(pts[0]) - 466 > 26:
                land.tube(w, pts, lambda f, r=r: r * (0.8 + 0.5 * f), m, 34, lambda j, i, _n, n=n: n if (i + j) % 3 else None, 5)
    w.part = "cloud"                                             # and the smoke it makes, rolling out along the ground
    if k:
        for j in range(3 if rise else 2):
            g = 0.29 + 0.115 * j
            m = round(math.tau * 460 * math.sin(g) / 58)
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                puff = math.sin(5 * e + j) + 0.6 * math.sin(9 * e + 2 * j)
                if puff < -0.2:
                    continue
                c = W.unit(d * math.cos(g) + way(e) * math.sin(g))
                for h in range(3):                               # each puff is a small arch, open below
                    a = math.pi * (h + 0.5) / 3
                    out = W.unit(way(e) - c * (way(e) @ c))
                    w.plate(c * (470 + 27 * math.sin(a) * (1 + 0.4 * puff)) + out * 29 * math.cos(a), c * math.sin(a) + out * math.cos(a), np.cross(c, out), (28, 7, 44), W.TEAMS[(k + 2) % 3] if h == 1 else W.BLUE)


def gantry(w, k):
    """The tower beside it: four posts, crossed bracing, a platform at each arm, and arms that swing."""
    d = PADS[k]
    x, y = W.tangent_pair(d)
    team = W.TEAMS[(k + 2) % 3]
    c, S, top = x * 176, 34, 1010
    p = lambda a, b, z: d * z + c + x * a * S + y * b * S
    w.part = "tower"
    rows = 11
    H = (top - 462) / rows
    for j in range(rows):
        z = 462 + H * j
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            w.plate(p(a, b, z + H / 2), x, d, (11, 11, H * 0.95), team)
        for q, ((a, b), (e, f)) in enumerate((((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)), ((-1, 1), (1, 1)))):
            lo, hi = p(a * 0.92, b * 0.92, z + 7), p(e * 0.92, f * 0.92, z + H - 7)
            if j % 2:
                lo, hi = p(e * 0.92, f * 0.92, z + 7), p(a * 0.92, b * 0.92, z + H - 7)
            w.plate((lo + hi) / 2 + (x * (a + e) + y * (b + f)) / 2 * 5, x * (a + e) + y * (b + f), hi - lo, (7, 6, np.linalg.norm(hi - lo) * 0.86), W.BLUE)
    w.part = "arm"
    for q, z in enumerate((620, 742, 880)):
        turn = COUNT[k][2] * 1.25
        go = -x * math.cos(turn) + y * math.sin(turn)
        side = np.cross(d, go)
        n = 2
        for s in (-1, 1):
            root = d * z + c - x * (S + 8)
            w.rod([root + side * s * 11, root + side * s * 11 + go * 66], 8, 14, 34, team, normal=lambda _c: d)
        w.plate(d * z + c, d, x, (2 * S - 24, 6, 2 * S - 24), team)
        w.sow(d * (z + 6) + c, d, (W.LEDGE, W.CLIMB)[q % 2])
    w.plate(d * (top + 40), d, x, (6, 6, 6), team)
    w.plate(d * (top + 34) + c, x, d, (9, 9, 64), W.BLUE)


def ground(w):
    """Six round pads with a trench under each, joined by the wide roads the rockets came in on."""
    for k, d in enumerate(PADS):
        x, y = W.tangent_pair(d)
        way = lambda e: x * math.cos(e) + y * math.sin(e)
        w.part = "pad"
        for j in range(5):
            r = 76 + 34 * j
            m = round(math.tau * r / 46)
            for i in range(m):
                o = way(math.tau * (i + 0.5 * (j % 2)) / m)
                c = W.unit(d * 455 + o * r)
                w.plate(c * 456, c, np.cross(c, o), (31, 6, math.tau * r / m * 0.93), W.TEAMS[k % 3] if j in (0, 4) else W.BLUE)
        for i in (2, 5):
            c = W.unit(d * 455 + way(math.tau * i / 7) * 150)
            w.sow(c * 461, c, W.BED if i == 2 else W.LEDGE)
        w.part = "road"
        for q in range(k + 1, 6):
            e = PADS[q]
            if d @ e < -0.5:
                continue
            for s in (-1, 1):
                pts = []
                side = W.unit(np.cross(d, e))
                for f in np.linspace(0.32, 0.68, 12):
                    pts.append(W.unit(d * math.cos(f * math.pi / 2) + e * math.sin(f * math.pi / 2)) * 454 + side * s * 26)
                w.rod(np.array(pts), 44, 6, 48, W.TEAMS[(k + q) % 3] if s > 0 else W.BLUE, normal=lambda c: c)
            m = W.unit(d + e)
            w.sow(m * 460, m, W.WATER)


def satellites(w):
    """What the earlier launches carried up: eight craft on stiff wings, each with a dish turned to the ground, strung on one thin orbit."""
    for k in range(8):
        d = F @ W.unit(np.array([1 if k & 1 else -1, 1 if k & 2 else -1, 1 if k & 4 else -1], float))
        x, y = W.tangent_pair(d)
        e = 0.9 * k
        x, y = x * math.cos(e) + y * math.sin(e), y * math.cos(e) - x * math.sin(e)
        c, team, trim = d * (850 + 45 * (k % 3)), W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "craft"
        for i in range(6):
            o = y * math.cos(math.tau * i / 6) + d * math.sin(math.tau * i / 6)
            for s in (-1, 1):
                w.plate(c + o * 30 + x * 27 * s, o, x, (31, 7, 50), team)
        w.part = "wing"
        for s in (-1, 1):
            w.plate(c + y * s * 52, d, y, (8, 8, 34), trim)
            for q in range(4):
                for r in (-1, 1):
                    w.plate(c + y * s * (92 + 47 * q) + x * r * 25, d + 0.35 * x, y, (46, 5, 44), W.BLUE if (q + (r > 0)) % 2 else trim)
        w.part = "craft"
        land.tube(w, [c - d * 44, c - d * 58, c - d * 84], lambda f: 10 + 46 * f ** 0.7, 10, 20, lambda _j, _i, _n: trim, 5)
        w.sow(c + d * 44, d, W.BASKET)


def build(w):
    for k in range(6):
        rocket(w, k)
        gantry(w, k)
    satellites(w)
    ground(w)
    land.first(w, "stage", "nose", "engine", "arm")


def by(k, a, b, z, tz, fov=86):
    d = PADS[k]
    x, y = W.tangent_pair(d)
    return {"pos": (d * z + x * a + y * b).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "waiting": by(0, 260, 470, 620, 730, 84),
    "lift": by(4, -330, 330, 560, 720, 90),
    "parting": by(5, -240, -260, 860, 850, 88),
    "inside": by(2, 12, 6, 560, 1000, 100),
}
PARTS = {"nucleus": "Moonbase", "membrane": "Starbursts", "cytoplasm": ("Fireworks", "streams"), "sky": "Knockingoff"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "AirPlant", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Osprey", "Charge", 3), ("Spoonbill", "Space", 4), ("Crab", "Mass", 4), ("Swallow", "Time", 5), ("Firefly", "Charge", 5), ("Hare", "Mass", 4))]
HIVES = []
