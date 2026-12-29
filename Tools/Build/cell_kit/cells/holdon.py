"""How a gecko walks on glass: no glue and no suckers, only hairs that split until each tip is small enough to cling.

One foot has hold of the core. Five toes come down round it from the palm, wide apart, and under each one hang rows of flaps with a fringe
of hairs. Every hair is a trunk that forks, and each fork forks again into a spray of flat tips, and the tips are what holds on.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "holdon"
SEED = 743
NAME = "Hold On"
DESCRIPTION = "A gecko's foot has hold of the core. Slip in between two toes and fly up the underside of one, through a hanging forest of hairs that fork and fork again, then out over its spotted back."
ORIGIN = {
    "maker": "a climber as big as the cell, which set one foot down here on its way somewhere else",
    "today": "a frilled lizard here walks on the ground alone; no creature holds on to a wall or a core",
    "needs": "a climber whose toes peel off from the tip, one flap at a time, and set down again further on",
}
SKIN, HAIR, TIP = W.TEAMS
F = W.frame([0.20, 0.90, 0.40], [0.93, -0.28, 0.16])
TOES = [math.radians(d) for d in (0, 63, 128, -63, -128)]
REACH = [(0.30, 2.28), (0.30, 2.20), (0.30, 1.98), (0.30, 2.14), (0.30, 1.90)]        # polar angle where each toe starts and ends
DEEP, END = 62.0, 474.0


def toe(i, q):
    """Along toe i, q from 0 at the palm to 1 at the tip: polar angle, turn, sole's distance from the middle, half its width."""
    t0, t1 = REACH[i]
    a = TOES[i] + 0.10 * math.sin(3.4 * q + 1.9 * i)
    r = 872 + 78 * math.sin(math.pi * min(1, q * 1.12)) - 62 * max(0, q - 0.86) / 0.14
    half = np.interp(q, (0, 0.18, 0.42, 0.70, 0.86, 0.95, 1), (84, 74, 96, 172, 168, 118, 48))
    return t0 + (t1 - t0) * q, a, r, float(half)


def along(i, q):
    t, a, _r, _h = toe(i, q)
    return F @ np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)])


def frame_at(i, q):
    d, go = along(i, q), W.unit(along(i, min(1, q + 0.004)) - along(i, max(0, q - 0.004)))
    return d, go, np.cross(d, go)


def on(i, q, x, r):
    d, _go, side = frame_at(i, q)
    return W.unit(d + side * x / r) * r


def back(w, i):
    """Scales in bricks over the top of the toe, with the pale spots a gecko has."""
    long = (REACH[i][1] - REACH[i][0]) * 930
    rows = round(long / 40)
    for k in range(rows):
        q = (k + 0.5) / rows
        _t, _a, r, h = toe(i, q)
        ring = lambda u, p: on(i, p, h * math.sin(u), r + DEEP * (1.25 - 0.2 * p) * math.cos(u))
        n = max(4, round(math.pi * (h + DEEP) / 2 / 38))
        for j in range(n):
            u = math.pi * ((j + 0.5 + 0.25 * (k % 2 * 2 - 1)) / n - 0.5)
            c = ring(u, q)
            across, go = ring(u + 0.05, q) - ring(u - 0.05, q), frame_at(i, q)[1]
            spot = math.sin(k * 0.72 + 1.3 * i) + 1.05 * math.cos(3.1 * u + (k // 9) * 1.9 + i) > 1.42
            w.part = "spot" if spot else "scale"
            wide = np.linalg.norm(across) / 0.1 * math.pi / n
            w.plate(c, np.cross(across, go), go, (wide * 0.90, 6, 37), W.BLUE if spot else SKIN)
        if k % 5 == 2:
            c = on(i, q, 0, r + DEEP * 1.25 + 9)
            w.sow(c, W.unit(c), (W.BED, W.LEDGE)[(k // 5 + i) % 2])


def claw(w, i):
    w.part = "claw"
    d, go, _side = frame_at(i, 1)
    pts = [on(i, 1, 0, 0.1 + toe(i, 1)[2] + 24) + go * (12 + 150 * p) + d * (52 * math.sin(p * 2.7) - 74 * p * p) for p in np.linspace(0, 1, 9)]
    w.rod(pts, 34, 26, 24, W.BLUE, taper=lambda p: 1.1 - 0.85 * p)


def hair(w, root, i, k, rng):
    """One hair: a trunk that leans towards the tip of the toe, three forks, and three flat tips on each."""
    d = W.unit(root)
    a, b = W.tangent_pair(d)
    long = np.linalg.norm(root) - END
    lean = frame_at(i, 0.5)[1]
    lean = W.unit(lean - d * (lean @ d))
    trunk = [root - d * long * p + lean * 26 * math.sin(p * 4.2) for p in np.linspace(0, 0.50, 6)]
    w.part = "trunk"
    w.rod(trunk, 17, 15, 48, HAIR, taper=lambda p: 1.1 - 0.35 * p)
    for m in range(3):
        e = math.tau * m / 3 + k * 1.1
        o = a * math.cos(e) + b * math.sin(e)
        fork = [trunk[-1] - d * long * 0.29 * p + o * 47 * p ** 0.8 for p in np.linspace(0.12, 1, 5)]
        w.part = "fork"
        w.rod(fork, 11, 10, 38, HAIR)
        for n in range(3):
            g = e + (n - 1) * 1.15
            s = a * math.cos(g) + b * math.sin(g)
            end = fork[-1] - d * long * 0.17 + s * 33
            w.part = "twig"
            w.rod([fork[-1] - d * 5 + s * 5, end], 6, 6, 60, HAIR)
            w.part = "tip"
            w.plate(end - d * 10 + s * 7, W.unit(d + s * 0.35), s, (22, 9, 24), TIP)


def sole(w, i):
    """The flaps, one behind another like roof tiles hung upside down, and the hairs that hang from their edges."""
    rng = np.random.default_rng(SEED + i)
    rows = 9 if REACH[i][1] > 2.1 else 8
    for k in range(rows):
        q = 0.24 + 0.71 * k / (rows - 1)
        _t, _a, r, h = toe(i, q)
        d, go, _side = frame_at(i, q)
        n = max(3, round(2 * h / 44))
        w.part = "flap"
        for j in range(n):
            x = h * 0.94 * (2 * (j + 0.5) / n - 1)
            c, u = on(i, q, x, r), None
            u = W.unit(c)
            slope = W.unit(go * 0.80 - u * 0.62)
            for m in range(3):
                w.plate(c + slope * (22 + 44 * m), np.cross(slope, np.cross(u, go)), slope, (2 * h * 0.94 / n * 0.90, 9 - 2 * m, 41), TIP if m == 2 else SKIN)
        many = max(1, round(2 * h / 86))
        for j in range(many):
            x = h * 0.80 * (2 * (j + 0.5) / many - 1) + (16 if k % 2 else -16)
            c = on(i, q, x, r)
            hair(w, c + (go * 0.80 - W.unit(c) * 0.62) * 118 - W.unit(c) * 12, i, k * 7 + j, rng)
        if k % 2 == 0:
            c = on(i, q, 0, r - 6)
            w.sow(c - go * 30, -W.unit(c), W.CLIMB)


def palm(w):
    """Where the toes meet, and the leg, which goes off along the wall and is lost to sight in hoops."""
    w.part = "palm"
    for k in range(7):                                          # a domed cap in rings, and webs of skin between the toes
        t = 0.025 + 0.047 * k
        n = max(3, round(math.tau * math.sin(t) * 960 / 48))
        for j in range(n):
            a = math.tau * (j + 0.5 * (k % 2)) / n
            c, on_ = polar(t, a, 985 - 210 * t * t), polar(t + 0.01, a, 985 - 210 * (t + 0.01) ** 2)
            w.plate(c, np.cross(np.cross(c, on_), on_ - c), on_ - c, (math.tau * math.sin(t) * 960 / n * 0.90, 7, 41), SKIN)
    for i in range(5):
        a0, a1 = sorted(TOES)[i], sorted(TOES)[(i + 1) % 5] + (math.tau if i == 4 else 0)
        for k in range(5):
            t = 0.355 + 0.045 * k
            half = (a1 - a0) / 2 - 104 / (960 * math.sin(t))
            n = round(2 * half * math.sin(t) * 950 / 46 * (1 - 0.13 * k))
            for j in range(n):
                a = (a0 + a1) / 2 + half * (2 * (j + 0.5) / n - 1)
                if abs(a - (a0 + a1) / 2) < half * 0.23 * k:     # each web is cut away in a curve
                    continue
                c, on_ = polar(t, a, 950 - 60 * t), polar(t + 0.01, a, 950 - 60 * t)
                w.plate(c, c, on_ - c, (2 * half * math.sin(t) * 950 / n * 0.90, 6, 38), SKIN)
    away = math.pi + 0.03
    path = np.array([F @ np.array([math.sin(t) * math.cos(away), math.sin(t) * math.sin(away), math.cos(t)]) * (992 + 66 * math.sin(min(t, 1.5))) for t in np.linspace(0.16, 1.86, 40)])
    path = W.resample(path, 47)
    for k in range(1, len(path) - 1):
        share = k / len(path)
        if share > 0.58 and k % 2 or share > 0.80 and k % 3:
            continue
        t = W.unit(path[k + 1] - path[k - 1])
        u = W.unit(path[k] - t * (path[k] @ t))
        v = np.cross(t, u)
        rad = 86 + 18 * math.sin(3 * share)
        n = 13
        w.part = "leg"
        for j in range(n):
            e = math.tau * (j + 0.5 * (k % 2)) / n
            o = u * math.cos(e) + v * math.sin(e)
            spot = (k * 3 + j * 5) % 23 == 0
            w.plate(path[k] + o * rad, o, t, (math.tau * rad / n * 0.90, 6, 42), W.BLUE if spot else SKIN)
        if k % 7 == 3:
            w.sow(path[k] - u * (rad + 8), -u, W.BASKET)


def build(w):
    for i in range(5):
        back(w, i)
        sole(w, i)
        claw(w, i)
    palm(w)
    land.first(w, "claw", "flap", "trunk", "fork")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


def polar(t, a, r):
    return F @ np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]) * r


SHOTS = {
    "whole": eye(polar(1.28, 0.52, 1172), polar(1.28, 0.52, 100), 104, F[:, 2]),
    "under": eye(polar(2.25, 0.0, 640), on(0, 0.45, 0, 740), 98, along(0, 0.9)),
    "between": eye(polar(0.95, 0.55, 700), on(1, 0.75, 0, 700), 96, F[:, 2]),
    "tips": eye(on(0, 0.66, 150, 560), on(0, 0.95, -20, 560), 98, along(0, 0.7)),
    "back": eye(on(1, 0.22, 60, 1130), on(1, 0.85, 0, 960), 96, along(1, 0.3)),
}
PARTS = {"nucleus": "Movealongplease", "membrane": "Lethairdown", "cytoplasm": ("Suntrap", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 4, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lacewing", "Space"), ("Isopod", "Mass"), ("Spore", "Mass"), ("Glasscud", "Time"), ("Ladybird", "Charge"))]
HIVES = []
