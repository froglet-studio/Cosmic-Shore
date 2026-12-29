"""A snail has more teeth than a shark, and wears them on its tongue.

The tongue is an endless belt. It follows the seam of a tennis ball round the core, and row after row stands on it: a low tooth in the middle, a tall
pair that arch over it until they almost meet, and thin sickles down both edges. They all lean the way the belt runs. Where the belt comes near the wall it
has been at the green film there, and has left it combed into tracks.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thousandteeth"
SEED = 797
NAME = "A Thousand Teeth"
DESCRIPTION = "A snail wears its teeth on its tongue, row behind row on an endless belt. Race down the groove under the tall pairs, all the way round without a turn back, and slip out through the slot where they do not quite meet."
ORIGIN = {
    "maker": "a grazer that lays a new row of teeth behind every row it wears away",
    "today": "grazers here eat a prism at a time and leave nothing behind them",
    "needs": "a grazer that rakes a lane through what it eats, so a pilot can fly where it has been",
}
FILM, BELT, TOOTH = W.TEAMS
F = W.frame([0.30, 0.20, 0.93], [0.88, -0.44, -0.19])
R = 790.0
STEP = 47.0


def go(p):
    return F @ np.asarray(p, float)


def seam():
    t = np.linspace(0, math.tau, 1200, endpoint=False)
    a, b = 0.76, 0.24
    p = np.stack([a * np.cos(t) + b * np.cos(3 * t), a * np.sin(t) - b * np.sin(3 * t), 2 * math.sqrt(a * b) * np.sin(2 * t)], 1)
    p = np.concatenate([p, p[:1]]) * R
    return W.resample(p, STEP)[:-1]


P = seam()
M = len(P)


def at(i):
    """The place, the way it runs, out, and across, at a fractional step along the belt."""
    k = int(math.floor(i)) % M
    f = i - math.floor(i)
    p = P[k] * (1 - f) + P[(k + 1) % M] * f
    n = W.unit(p)
    t = P[(k + 2) % M] - P[(k - 1) % M]
    t = W.unit(t - n * (t @ n))
    return n * R, t, n, np.cross(n, t)


def belt(w):
    for i in range(M):
        c, t, n, s = at(i)
        for j in range(9):
            x = (j - 4) * 47
            dip = 15 * (1 - (x / 190) ** 2)                      # a shallow trough
            w.part = "belt"
            w.plate(go(c + s * x - n * dip), go(n - s * x / 700), go(t), (44, 9, STEP * 0.92), W.BLUE if j in (0, 8) else BELT)
        if i % 3 == 0:                                           # what holds it up from below: a rib and two cords
            w.part = "rib"
            for q in range(7):
                e = math.pi * (q + 0.5) / 7
                o = s * math.cos(e) - n * math.sin(e)
                w.plate(go(c - n * 34 + s * math.cos(e) * 170 - n * math.sin(e) * 78), go(o), go(np.cross(t, o)), (15, 11, 58), W.BLUE)
        w.part = "cord"
        for m in (-1, 1):
            w.plate(go(c - n * 82 + s * m * 66), go(n), go(t), (20, 20, STEP * 0.92), BELT)


def hook(w, pts, wide, lift, t, tip):
    w.rod([go(p) for p in pts], wide, lift, 30, lambda i, n: W.BLUE if i >= n - tip else TOOTH, normal=go(t), taper=lambda u: 1.25 - 0.85 * u)


def curve(a, b, c, d, n=9):
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d


def teeth(w):
    rows = M // 2
    for r in range(rows):
        i = r * M / rows
        wear = 0.80 + 0.20 * math.cos(math.tau * r / rows)       # new teeth on one side of the world, worn ones on the other
        c, t, n, s = at(i)
        w.part = "middle"
        for m, h in ((0, 46), (-1, 30), (1, 30)):
            a = c + s * m * 25 - n * 6
            hook(w, curve(a, a + n * h * 0.8, a + n * h + t * 6, a + n * h + t * 34 * wear, 5), 15, 11, t, 1)
        for m in (-1, 1):
            c2, t2, n2, s2 = at(i + 0.35)
            w.part = "tall"
            b = c2 + s2 * m * 96
            hook(w, curve(b, b + n2 * 110 + s2 * m * 40, b + n2 * 185 - s2 * m * 10 + t2 * 20, c2 + s2 * m * 24 + n2 * 176 * wear + t2 * 58), 32, 13, t2, 2)
            w.part = "sickle"
            for q, (x, h) in enumerate(((132, 118), (160, 94), (186, 70))):
                c3, t3, n3, s3 = at(i + 0.35 - 0.28 * q)
                b = c3 + s3 * m * x
                hook(w, curve(b, b + n3 * h * 0.8 + s3 * m * 26, b + n3 * h + s3 * m * 34 + t3 * 10, b + n3 * h * 0.96 + s3 * m * 6 + t3 * 58 * wear, 7), 14, 9, t3, 1)
        if r % 7 == 3:
            m = 1 if r % 2 else -1
            w.sow(go(c + s * m * 214), go(s * m), (W.CLIMB, W.LEDGE)[r // 7 % 2])


LAPS = [M * k / 4 + M / 8 for k in range(4)]


def film(w):
    """Four stretches of green over the belt, whole at one end and combed into tracks at the other, with the scrapings coming away."""
    for k, mid in enumerate(LAPS):
        half = 11
        for i in range(-half, half + 1):
            c, t, n, s = at(mid + i)
            eaten = (i + half) / (2 * half)
            for j in range(-6, 7):
                if abs(j) > 6.4 * math.sqrt(max(0, 1 - (i / (half + 0.6)) ** 4)):
                    continue
                if eaten > 0.35 and j % 3 == 0 or eaten > 0.75 and j % 3 == 1:
                    continue
                w.part = "film"
                h = 318 - 10 * math.cos(j * 1.3)
                w.plate(go(c + s * j * 52 + n * h), go(n), go(t), (47, 10, STEP * 1.25), W.BLUE if eaten > 0.35 and j % 3 == 2 and i % 3 == 0 else FILM)
        for q in range(26):                                      # scrapings, going down the groove with the belt
            c, t, n, s = at(mid + half + 1 + q * 0.7)
            a = q * 2.4
            w.part = "scrap"
            w.plate(go(c + n * (118 + 26 * math.sin(a * 1.7) + 90 * max(0, 1 - q / 9)) + s * 34 * math.sin(a)), go(n * math.cos(a) + s * math.sin(a)), go(t + n * 0.3 * math.sin(a)), (26, 8, 36), FILM)
        c, t, n, s = at(mid - 6)
        w.sow(go(c + n * 300), go(-n), W.BASKET)


def build(w):
    belt(w)
    teeth(w)
    film(w)
    land.first(w, "tall", "middle", "sickle", "film", "belt")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


def ride(i, ahead, h, h2, side=0, fov=96):
    c, t, n, s = at(i)
    d, _, m, _ = at(i + ahead)
    return eye(c + n * h + s * side, d + m * h2, fov, n)


SHOTS = {
    "whole": eye((700, -820, 330), (0, 0, 0), 112),
    "groove": ride(LAPS[0] - 30, 7, 96, 90),
    "comb": ride(LAPS[1] + 17, -10, 250, 250, 230),
    "over": ride(LAPS[2] - 40, 8, 300, 90, 200),
    "under": ride(LAPS[3] - 26, 7, -190, -60, -120),
}
PARTS = {"nucleus": "Hippopotamus", "membrane": "Dragonsiege", "cytoplasm": ("Afterrain", "streams"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "Elkhorn", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Staghorn", "element": "Space", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glaucus", "Charge"), ("Crab", "Mass"), ("Starfish", "Space"), ("Shark", "Time"))]
HIVES = []
