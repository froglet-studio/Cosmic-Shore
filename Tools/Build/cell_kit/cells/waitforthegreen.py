"""A bulb waking: a tulip bulb in the ground, cut through, with next spring already folded up inside it, leaf round leaf round one flower the size of a grain, and roots just let down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "waitforthegreen"
SEED = 2658
NAME = "It Has Counted the Cold Nights"
DESCRIPTION = "It is all in there already. It has been in there since July. If you cut it in half you can see it, the leaves, and the stalk, and one flower as big as a grain of rice, with all its petals on. It will not come out because it is warm. That would be silly, it is warm in September. It has to have been cold first, and for long enough, and it has been counting, one night, two nights, three nights. It has got to a hundred and nine. Somebody has planted it upside down, and it has seen to that as well."
ORIGIN = {
    "maker": "last summer, which put everything away before it went",
    "today": "the hundred and ninth night",
    "needs": "cold, and enough of it, and to be able to count",
}
SHOOT, SOIL, SKIN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
DOOR = W.unit([-0.16, 0.10, -0.98])


def body(r, h):
    """The shape of it: fat at the bottom, a neck, and a point. h goes from -1 to 1."""
    return r * (math.sqrt(max(0.0, 1 - h * h)) if h < 0.1 else math.cos((h - 0.1) * 1.72) ** 1.25 * 0.995)


def layers(w):
    """The coats: thick white ones, one inside another, cut down the front, and a brown paper one outside that is coming off."""
    for m, (r, thick) in enumerate(((560, 30), (680, 30), (800, 30), (890, 8))):
        rows = int(r / 38)
        for j in range(rows):
            h = -0.93 + 1.80 * (j + 0.5) / rows
            rr = body(r, h)
            y = r * h * (0.92 if h < 0 else 1.24) - 60
            if rr < 40:
                continue
            n = max(5, int(math.tau * rr / 92))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = np.array([math.sin(f), 0, -math.cos(f)])
                gap = (0.72, 0.92, 1.10, 1.45)[m]
                if abs((f + math.pi) % math.tau - math.pi) < gap + (0.13 * math.sin(j * 2.2) if m == 3 else 0):
                    continue
                if m == 3 and (i * 5 + j * 3) % 9 == 0:
                    continue
                p = o * rr + UP * y
                h2 = h + 0.03
                slope = (body(r, h2) - rr) / (0.03 * r * (0.92 if h < 0 else 1.24))
                if 455 < np.linalg.norm(p) < 1120:
                    w.part = "paper" if m == 3 else "coats"
                    w.plate(p, o - UP * slope, UP + o * slope, (math.tau * rr / n * 0.92, thick, 78), SKIN if m == 3 else W.BLUE if (i + j) % 5 else SKIN)


def spring(w):
    """Next spring, folded up: three leaves wrapped round one flower, which is the core, and the green coming through at the top."""
    for k in range(3):
        mid = math.tau * k / 3 + math.pi + 0.35
        for j in range(12):
            t = j / 11
            r = 462 * math.cos(max(0, t - 0.10) * 1.42) ** 0.8 + 16 + 12 * k
            y = -200 + 1180 * t
            half = 0.62 * (1 - t) ** 0.55 + 0.03
            n = max(1, int(2 * half * r / 50))
            for i in range(n):
                f = mid + half * ((i + 0.5) / n * 2 - 1)
                o = np.array([math.sin(f), 0, -math.cos(f)])
                p = o * r + UP * y
                if np.linalg.norm(p) < 452:
                    p = W.unit(p) * (456 + 14 * k)
                if np.linalg.norm(p) < 1130:
                    w.part = "leaves"
                    w.plate(p, o + UP * 0.5 * t, UP - o * 0.5 * t, (2 * half * r / n * 0.90, 20, 88), SHOOT if i or j % 3 else W.BLUE)


def roots(w):
    """The plate at the bottom, and the roots, just let down."""
    for i in range(48):
        f, u = i * W.GOLDEN, (i + 0.5) / 48
        r = 300 * math.sqrt(u)
        w.part = "plate"
        w.plate([r * math.cos(f), -650 + 0.0006 * r * r, r * math.sin(f)], UP, [math.cos(f), 0, math.sin(f)], (62, 34, 62), SOIL)
    for i in range(24):
        f = i * W.GOLDEN
        r = 70 + 220 * ((i * 0.7549) % 1)
        long = 210 + 190 * ((i * 0.5698) % 1)
        pts = []
        for t in np.linspace(0, 1, 9):
            q = np.array([(r + 230 * t * t) * math.cos(f + 0.4 * t), -690 - long * t, (r + 230 * t * t) * math.sin(f + 0.4 * t)]) + np.array([math.sin(t * 9 + i), 0, math.cos(t * 7 + i)]) * 16
            if np.linalg.norm(q) < 1125:
                pts.append(q)
        if len(pts) > 1:
            w.part = "roots"
            w.rod(pts, 17, 17, 50, SHOOT if i % 3 == 0 else W.BLUE)


def counting(w):
    """The nights, scratched on the dark all round the back, in fives, and it has got to a hundred and nine."""
    for m in range(109):
        g, k = divmod(m, 5)
        row, col = divmod(g, 8)
        f = -1.45 + 0.365 * col + 0.19 * (row % 2) + (0.052 * k if k < 4 else 0.078)
        y = 420 - 330 * row
        r = math.sqrt(1085 ** 2 - y * y)
        o = np.array([math.sin(f), 0, math.cos(f)])
        side = np.array([math.cos(f), 0, -math.sin(f)])
        w.part = "nights"
        w.plate(o * r + UP * y, o, UP if k < 4 else UP * 0.62 + side, (17, 15, 165 if k < 4 else 262), SOIL if k < 4 else SKIN)
    for i in range(64):                                                      # the ground
        d = W.fibonacci(64)[i]
        if d[1] > 0.30 or abs(d @ DOOR) > 0.75:
            continue
        c = d * (960 + 120 * ((i * 0.7549) % 1))
        s = 36 + 34 * ((i * 0.5698) % 1)
        w.part = "soil"
        w.plate(c, W.fibonacci(64)[(i * 23) % 64], W.tangent_pair(W.fibonacci(64)[(i * 23) % 64])[0], (s, s * 0.8, s * 1.2), SOIL)


def build(w):
    spring(w)
    layers(w)
    roots(w)
    counting(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leaves", "plate", "roots", "nights", "coats", "paper", "soil")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-190, 150, -1140], [0, -10, 0], 112),
    "in": eye([-120, 160, -780], [60, 60, 500], 106),
    "tip": eye([-540, 960, -360], [0, 420, 60], 102),
    "roots": eye([560, -840, -520], [0, -600, 0], 104),
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Flowerbed", "cytoplasm": ("Bulbfield", "layers"), "sky": "Moonring"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 4), ("Beetle", "Time", 3), ("Moth", "Space", 3), ("Gecko", "Charge", 3))]
HIVES = []
