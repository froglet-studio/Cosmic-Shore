"""A paper nest built round the core: five round combs, one under another, in a torn envelope of striped paper.

Every load of chewed wood was a different colour, so the envelope is marbled in bands that follow the way it was laid.
It is torn open down one side, and between the combs is a flat round hall, five floors of them, with cells overhead.
"""
import math

import numpy as np

import room
import world as W

KEY = "papernest"
SEED = 88
NAME = "Paper Nest"
DESCRIPTION = "Hornets have papered in the core. Fly the round halls between their combs, look up into cells with grubs still in them, and leave by the great tear or the door in the floor."
ORIGIN = {
    "maker": "a living nest of paper hornets that hung its combs from the core and wrapped them against the cold",
    "today": "two bee hives build comb in cells (Combwild); no builder makes a wall round what it built",
    "needs": "a hive that lays an outer wall in thin mass once its comb is big enough, and mends a hole shot in it",
}
UP = W.unit(np.array([0.16, 0.96, -0.23]))
_F, _S = W.tangent_pair(UP)
FLOORS = [(360, 690), (180, 800), (0, 850), (-180, 800), (-360, 680)]


def around(a):
    return _F * math.cos(a) + _S * math.sin(a)


def combs(w):
    pitch = 71.0
    for n, (h, reach) in enumerate(FLOORS):
        inner = math.sqrt(max(0.0, 452 ** 2 - h * h))
        w.part = "comb"
        cells = []
        m = int(reach / pitch) + 2
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                x, y = pitch * (i + j / 2), pitch * j * math.sqrt(3) / 2
                r, a = math.hypot(x, y), math.atan2(y, x)
                edge = reach * (1 + 0.05 * math.sin(5 * a + n) + 0.03 * math.sin(11 * a))
                if inner + 34 < r < edge:
                    cells.append((x, y, r, a))
        have = {(round(x), round(y)) for x, y, _, _ in cells}
        for x, y, r, a in cells:
            c = _F * x + _S * y + UP * (h + 18 * (r / reach) ** 2 * (-1))
            dom = W.TEAMS[int(r / 143 + n) % 3]                   # each ring of cells was added at one time
            deep = 40 - 12 * (r / reach) ** 3
            for q in range(6):                                   # a wall belongs to two cells: only one of them lays it
                b = q * math.pi / 3
                nx, ny = x + pitch * math.cos(b), y + pitch * math.sin(b)
                if (round(nx), round(ny)) in have and q >= 3:
                    continue
                o = _F * math.cos(b) + _S * math.sin(b)
                w.plate(c + o * pitch / 2 - UP * deep / 2, o, np.cross(UP, o), (deep, 3.5, pitch * 0.50), dom)
            key = int(abs(x * 7 + y * 13)) % 11
            if key < 4:                                          # a silk cap over a sleeping grub, or the grub itself
                w.plate(c - UP * (deep + 3), -UP, _F, (36, 6, 36), W.BLUE)
            elif key < 6:
                w.add(c - UP * deep * 0.55, W.frame(UP, _F), (20, 20, 27), W.TEAMS[(int(r / 143 + n) + 1) % 3])
            if key % 3 == 0:
                w.plate(c + UP * 3, UP, around(a), (pitch * 0.72, 4, pitch * 0.72), W.TEAMS[(int(r / 143 + n) + 1) % 3])
        w.part = "post"                                          # twisted paper posts hold each floor to the next
        if n < 4:
            for k in range(7):
                a = (k + 0.5 * (n % 2)) * math.tau / 7
                r = (reach + FLOORS[n + 1][1]) / 2 * (0.80 if k % 2 else 0.66)
                foot = around(a) * r + UP * (h - 48)
                for q in range(3):
                    line = [foot - UP * 118 * t + (around(q * 2.094 + 3.4 * t)) * (15 + 13 * abs(2 * t - 1) ** 2) for t in np.linspace(0, 1, 8)]
                    w.rod(line, 11, 8, 26, W.TEAMS[q], normal=around(a))
                if k % 2:
                    w.sow(foot - UP * 60 + around(a) * 40, around(a), W.WATER)


def wall(a, th, out=0.0):
    r = 975 + 55 * math.cos(th) + 16 * math.sin(3 * a + 2 * th) + out
    return (UP * math.cos(th) * 1.03 + around(a) * math.sin(th)) * r


def torn(a, th):
    x = (a + math.pi) % math.tau - math.pi
    great = math.hypot(x / 0.78, (th - 1.45) / 0.86) + 0.10 * math.sin(9 * math.atan2(th - 1.45, x)) + 0.05 * math.sin(23 * x)
    y = (a - 3.0 + math.pi) % math.tau - math.pi
    small = math.hypot(y / 0.40, (th - 1.15) / 0.38) + 0.10 * math.sin(7 * math.atan2(th - 1.15, y))
    return great < 1 or small < 1


def envelope(w):
    """Shingles of paper, each a scallop laid over the one below, banded by every mouthful."""
    w.part = "paper"
    rows = 46
    for j in range(rows):
        th = 0.13 + (2.66 - 0.13) * (j + 0.5) / rows
        n = max(8, int(math.tau * math.sin(th) * 1000 / 58))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            if torn(a, th):
                continue
            scallop = 0.5 + 0.5 * math.cos(a * 11 + 1.7 * math.sin(j // 6 * 2.3))
            lift = 5.0 * ((j + 2.2 * scallop) % 6)               # the free lower edge of a shingle stands off the wall
            p = wall(a, th, lift)
            x, y = wall(a + math.pi / n, th) - wall(a - math.pi / n, th), wall(a, th + 0.028) - wall(a, th - 0.028)
            band = int((j + 2.2 * scallop + 1.2 * math.sin(4 * a)) / 2.0 + 40)
            w.plate(p, np.cross(x, y), x, (np.linalg.norm(y) * 0.86, 4, np.linalg.norm(x) * 0.88), W.BLUE if band % 7 == 3 else W.TEAMS[band % 3])
            if j % 9 == 4 and k % 9 == 2:
                w.sow(p * 1.015, p, W.LEDGE)
    w.part = "curl"                                              # torn paper curls back round the hole
    for k in range(64):
        b = k * math.tau / 64
        s = 1.05 - 0.10 * math.sin(9 * b)
        a, th = 0.78 * s * math.cos(b), 1.45 + 0.86 * s * math.sin(b)
        p = wall(a, th)
        o = W.unit(p)
        away = W.unit(wall(a * 1.1, 1.45 + (th - 1.45) * 1.1) - p)
        for q in range(3):
            t = 0.5 + 0.75 * q
            e = p + o * (14 + 26 * math.sin(t)) + away * (26 * (1 - math.cos(t)) - 6)
            w.plate(e, o * math.cos(t) - away * math.sin(t), o * math.sin(t) + away * math.cos(t) * 0.9, (54, 4, 24), W.TEAMS[(k // 4 + q) % 3] if q < 2 else W.BLUE)
    w.part = "stem"
    for q in range(5):                                           # and the whole hangs by one thick stalk
        w.rod([UP * r + around(q * 1.2566 + r / 70) * (34 + 22 * abs(r - 1080) / 80) for r in np.linspace(1006, 1150, 12)], 18, 12, 27, W.TEAMS[q % 3], normal=UP + _F)


def hornets(w):
    w.part = "hornet"
    rng = np.random.default_rng(SEED)
    for k in range(18):                                          # guards on the paper, wings folded
        a, th = rng.uniform(0.9, 5.4), rng.uniform(0.6, 2.4)
        if torn(a, th):
            continue
        p = wall(a, th, 48)
        o = W.unit(p)
        go = W.unit(np.cross(o, rng.normal(size=3)))
        s = np.cross(go, o)
        for i, (x, wide) in enumerate(((44, 20), (20, 25), (-8, 19), (-24, 26), (-42, 23), (-58, 14))):
            w.plate(p + go * x, o, go, (wide, wide * 0.8, 15), W.BLUE if i % 2 else W.TEAMS[k % 3])
        w.plate(p - go * 76, o, go, (5, 5, 18), W.TEAMS[k % 3], W.DANGER)
        for m in (-1, 1):
            w.plate(p - go * 14 + s * m * 26 + o * 12, o + s * m * 0.3, -go + s * m * 0.5, (15, 2.5, 62), W.TEAMS[(k + 1) % 3])
            for i in range(3):
                w.plate(p + go * (24 - 14 * i) + s * m * 24 - o * 13, go, s * m * 0.9 - o * 0.7 + go * (0.5 - 0.5 * i), (4, 4, 36), W.TEAMS[(k + 2) % 3])


def ground(w):
    """The top of the core where the first stalk was glued, and pulp smeared outward from it in tongues."""
    w.part = "pulp"
    for j in range(1, 19):
        th = math.pi * j / 19
        n = int(math.tau * math.sin(th) * 430 / 50)
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            d = UP * math.cos(th) + around(a) * math.sin(th)
            if (k + 2 * j) % 7 == 0:
                w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[(j + k) % 3])
                continue
            tongue = int(j / 2.2 + 1.3 * math.sin(3 * a) + 20)
            w.plate(d * 436, d + UP * 0.25, around(a + 1.571), (17, 4, 35), W.BLUE if tongue % 5 == 0 else W.TEAMS[tongue % 3])


def build(w):
    combs(w)
    envelope(w)
    hornets(w)
    ground(w)
    room.open_starts(w)                                          # a few small windows, so every pilot starts in clear air


SHOTS = {
    "whole": {"pos": (around(0.55) * 2150 + UP * 330).tolist(), "target": [0.0, 0.0, 0.0], "fov": 54},
    "tear": {"pos": (around(0.0) * 1330 - UP * 60).tolist(), "target": (around(0.15) * 300).tolist(), "fov": 74},
    "hall": {"pos": (around(1.7) * 640 + UP * 62).tolist(), "target": (around(2.7) * 640 + UP * 95).tolist(), "fov": 92},
    "under": {"pos": (-UP * 760 + around(0.2) * 520).tolist(), "target": (-UP * 360 + around(1.6) * 330).tolist(), "fov": 86},
}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Trumpet", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Beetle", "Time"), ("Wisp", "Charge"), ("Spore", "Time"), ("Weaver", "Mass"), ("Silkmoth", "Space"))]
HIVES = []
