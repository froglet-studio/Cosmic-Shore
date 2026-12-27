"""A fondue: the core in a round pot over a little flame, and eight long forks with bread on the end coming up out of it, each pulling a rope of cheese that will not let go.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "itwillnotletgo"
SEED = 2477
NAME = "If You Drop It You Have to Sing"
DESCRIPTION = "There are eight of you and one pot. It was a wedding present and it comes out every eleven years. The core is down in the middle of the cheese and it is very hot and it does not let go of anything. Everybody has a fork as long as an arm, with a coloured end, so that there is no arguing about whose is whose, and there is a great deal of arguing about whose is whose. Fly up a rope. It is as thick as a leg at the bottom and it goes to a hair, and then somebody winds it. Go under and see the flame, it is only a small one. Up there one fork has no bread on it at all. He is looking at the ceiling. He is hoping that nobody counts. There are rules, there have been rules for hundreds of years, up in the snow. If you drop it you have to sing."
ORIGIN = {
    "maker": "somebody snowed in with old bread, old cheese and a bottle",
    "today": "the second bottle",
    "needs": "one pot, eight forks, and nobody in a hurry",
}
CHEESE, POT, FORK = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


def bowl(y):
    """How wide the pot is at a height."""
    return float(np.interp(y, [-560, -520, -400, -200, 0, 90], [190, 330, 500, 600, 610, 585]))


def pot(w):
    ys = np.linspace(-555, 90, 13)
    for i in range(12):
        y0, y1 = ys[i], ys[i + 1]
        r0, r1 = bowl(y0), bowl(y1)
        r, y = (r0 + r1) / 2, (y0 + y1) / 2
        n = max(12, int(math.tau * r / 80))
        for j in range(n):
            e, g = ring(math.tau * (j + 0.5 * (i % 2)) / n)
            p = e * r + UP * y
            along = e * (r1 - r0) + UP * (y1 - y0)
            heart = i in (6, 7, 8) and j % 8 == 3
            if ok(p, 455):
                w.part = "pot"
                w.plate(p, np.cross(g, along), along, (math.tau * r / n * 0.94, 13, np.linalg.norm(along) * 0.93), CHEESE if heart else W.BLUE if i == 11 or (i == 9 and j % 2) else POT)
    for j in range(48):                                                      # a rolled lip
        e, g = ring(math.tau * j / 48)
        w.part = "lip"
        w.plate(e * 604 + UP * 112, UP + e * 0.4, g, (52, 24, 74), W.BLUE)
    e, g = ring(2.6)                                                         # one fat handle
    w.part = "handle"
    w.rod([e * t + UP * (20 + 60 * ((t - 620) / 420) ** 2) for t in np.linspace(625, 1060, 9)], 88, 54, 58, POT)


def cheese(w):
    """The top of it, between the core and the pot, in slow swirls, with a bubble here and there, and what has gone over the side."""
    for k, r in enumerate((470, 520, 566)):
        n = int(math.tau * r / 62)
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            e, g = ring(f)
            y = 16 + 15 * math.sin(3 * f + k * 1.2)
            w.part = "cheese"
            w.plate(e * r + UP * y, UP + e * 0.2 * math.cos(3 * f), g, (46, 20, 58), W.BLUE if math.sin(4 * f + 1.6 * k) > 0.75 else CHEESE)
    for f, L in ((0.55, 330), (3.7, 230), (5.0, 420)):
        e, g = ring(f)
        for s in (-1, 0, 1):
            pts = [e * (bowl(y) + 24) + g * 34 * s + UP * y for y in np.linspace(118, 118 - L * (1 - 0.28 * abs(s)), 9)]
            w.part = "drip"
            w.rod(pts, 36, 24, 48, W.BLUE if s == 1 else CHEESE)
        q = e * (bowl(118 - L) + 30) + UP * (100 - L)
        for d in W.fibonacci(10):
            w.part = "drip"
            w.plate(q + d * 34, d, W.tangent_pair(d)[0], (32, 11, 32), CHEESE)


SPOTS = [(0.15, 860, 640), (0.98, 700, 800), (1.72, 930, 470), (2.5, 640, 860), (3.32, 900, 560), (4.05, 700, 830), (4.85, 960, 380), (5.6, 760, 740)]


def forks(w):
    for k, (f, r, y) in enumerate(SPOTS):
        e, g = ring(f)
        c = e * r + UP * y
        n = np.linalg.norm(c)
        c = c * min(1, 985 / n)
        root = e * 520 + UP * 40 + g * 40 * (-1) ** k
        h = W.unit(e * 0.55 + g * 0.75 * (-1) ** k + UP * 0.5)
        empty = k == 5
        if not empty:                                                        # bread: a rough cube, brown at one side
            x, z = W.tangent_pair(h)
            x, z = x * math.cos(k) + z * math.sin(k), z * math.cos(k) - x * math.sin(k)
            for a, b, q in ((h, x, z), (x, z, h), (z, h, x)):
                for s in (-1, 1):
                    for u in (-0.5, 0.5):
                        for v in (-0.5, 0.5):
                            w.part = "bread"
                            w.plate(c + a * s * 66 + b * u * 66 + q * v * 66, a, b, (61, 15, 61), POT if a is h and s > 0 else CHEESE if a is h else W.BLUE)
        end = c - h * (76 if not empty else 0)
        if not empty:                                                        # the rope: heavy at the bottom, a hair at the top
            mid = (root + end) / 2 - UP * 70 - e * 20
            pts = [root * (1 - t) ** 2 + mid * 2 * t * (1 - t) + end * t * t for t in np.linspace(0, 1, 40)]
            L = np.linalg.norm(end - root)
            m = max(4, int(L / 44))
            for i in range(m):
                t = (i + 0.5) / m
                a, b = pts[int(i / m * 39)], pts[int((i + 1) / m * 39)]
                d0 = W.unit(b - a)
                o, q = W.tangent_pair(d0)
                rr = 62 * (1 - t) ** 2.2 + 13
                for j in range(5):
                    q0 = math.tau * j / 5 + i * 0.35
                    d = o * math.cos(q0) + q * math.sin(q0)
                    p = (a + b) / 2 + d * rr
                    if ok(p):
                        w.part = "rope"
                        w.plate(p, d, d0, (rr * 1.32, 9, np.linalg.norm(b - a) * 0.95), W.BLUE if j == 0 else CHEESE)
        x, _ = W.tangent_pair(h)                                             # the fork: three prongs, a shank, a coloured end
        t1 = 0
        for t in np.linspace(100, 430, 40):
            if ok(c + h * t, 446, 1120):
                t1 = t
        w.part = "fork"
        w.rod([c + h * t for t in np.linspace(120, t1, 7)], 21, 21, 48, FORK)
        for s in (-1, 0, 1):
            w.rod([c + h * 124 + x * 22 * s, c + h * 84 + x * 26 * s] + ([c + h * 10 + x * 26 * s] if empty else []), 14, 14, 38, FORK)
        if t1 > 220:
            w.part = "end"
            w.rod([c + h * t for t in np.linspace(max(190, t1 - 130), t1 + 14, 4)], 44, 44, 44, (W.BLUE, FORK)[k % 2])
        if empty:                                                            # and there it goes
            q = e * 610 + UP * 300 - g * 60
            for a in np.vstack([np.eye(3), -np.eye(3)]):
                b = W.tangent_pair(a)[0]
                w.part = "bread"
                w.plate(q + a * 44, a, b, (78, 15, 78), W.BLUE if a[1] <= 0 else POT)
            for t in (70, 120, 170):
                w.part = "fall"
                w.plate(q + UP * t + g * 14, g, UP, (12, 10, 36), W.BLUE)


def stove(w):
    """Three legs, a ring, and one small flame in a tin."""
    for k in range(3):
        e, g = ring(math.tau * k / 3 + 0.6)
        w.part = "leg"
        w.rod([p for p in (e * 470 - UP * 470, e * 560 - UP * 620, e * 610 - UP * 800, e * 690 - UP * 900) if ok(p)], 46, 36, 62, FORK)
    for j in range(40):
        e, g = ring(math.tau * j / 40)
        w.part = "leg"
        w.plate(e * 560 - UP * 655, e, g, (40, 24, 82), W.BLUE if j % 5 == 0 else FORK)
    for i in range(3):
        for j in range(14):
            e, g = ring(math.tau * j / 14)
            w.part = "tin"
            w.plate(e * 118 + UP * (-985 + 44 * i), e, UP, (49, 13, 41), W.BLUE if i == 1 else POT)
    for s in range(7):
        f = math.tau * s / 7
        pts = [UP * (-860 + 260 * t) + (ring(f + 1.5 * t)[0]) * (84 * math.sin(math.pi * min(1, 0.22 + 0.78 * t)) + 5) for t in np.linspace(0, 1, 9)]
        w.part = "flame"
        w.rod(pts, 34, 12, 38, CHEESE if s % 2 else W.BLUE)
    for i in range(-7, 8):                                                   # the cloth
        for j in range(-7, 8):
            p = np.array([i * 92.0, -1012 + 0.00033 * (i * i + j * j) * 92 ** 2 * 0.4, j * 92.0])
            if ok(p) and math.hypot(i, j) < 6.4:
                w.part = "cloth"
                w.plate(p, UP, [1, 0, 0], (86, 12, 86), W.BLUE if (i + j) % 2 else FORK)


def build(w):
    pot(w)
    cheese(w)
    forks(w)
    stove(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bread", "fork", "end", "lip", "rope", "pot", "handle", "drip", "cheese", "leg", "tin", "flame", "cloth", "fall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(ring(2.12)[0] * 1090 + UP * 300, [0, 130, 0], 114),
    "above": eye(ring(4.4)[0] * 420 + UP * 1040, [0, 60, 0], 112),
    "rope": eye(ring(5.2)[0] * 800 + UP * 330, ring(6.0)[0] * 480 + UP * 330, 104),
    "under": eye(ring(0.2)[0] * 880 - UP * 690, [0, -330, 0], 110),
}
PARTS = {"nucleus": "Cheeseboard", "membrane": "Flames", "cytoplasm": ("Sherd", "streams"), "sky": "Candlelight"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Hedgehog", "Time", 2))]
HIVES = []
