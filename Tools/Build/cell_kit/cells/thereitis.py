"""An inner tube held under water in a washing-up bowl, with the core in the middle of the ring, and one line of bubbles coming up from the hole.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "thereitis"
SEED = 1979
NAME = "There, That Is It, Hold It There"
DESCRIPTION = "Somebody has got their sleeves rolled up and somebody else is turning. It goes under a bit at a time, all the way round, and nobody says anything, because you have to watch. The core is in the middle of the tube. It is very quiet in here. There are old patches on it from other summers, and some of those are yours. Nothing. Nothing. A bit more. And there it is, one thin line of bubbles, as straight as a string, coming out of a place where you can see nothing at all. Fly up it. Put your finger on it. No, there. That is it, hold it there, do not let go, where is the chalk. Nobody has got the chalk."
ORIGIN = {
    "maker": "one thorn, which is still in the tyre",
    "today": "everybody else has gone on ahead",
    "needs": "a road round the inside of a ring, with one very small way out",
}
TUBE, WATER, PATCH = W.TEAMS
AX = W.unit([0.30, 0.52, 0.80])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
R0, R1 = 690.0, 178.0
HOLE = math.radians(212)


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=450, hi=1130):
    return lo < np.linalg.norm(p) < hi


def skin(a, f, r=R1):
    """A point of the tube at the angle `a` round the ring and `f` round its thickness, and which way is out there."""
    d = at(a, 1.0) * math.cos(f) + AX * math.sin(f)
    return at(a, R0) + d * r, d


def tube(w):
    """The tube, with a seam round the inside and a long window cut in the side towards the first view."""
    m = 62
    for i in range(m):
        a = math.tau * i / m
        for j in range(15):
            f = math.tau * (j + 0.5 * (i % 2)) / 15
            p, d = skin(a, f)
            if 0.55 < a < 2.35 and math.sin(f) > 0.38:                       # the window
                continue
            if ok(p):
                rr = R0 + R1 * math.cos(f)
                w.part = "tube"
                w.plate(p, d, np.cross(AX, at(a, 1.0)), (math.tau * R1 / 15 * 0.92, 6, math.tau * rr / m * 0.94), W.BLUE if i % 6 == 3 or j == 7 else TUBE)
    for a, f0, wide, long in ((3.05, 1.0, 5, 6), (5.35, 1.35, 5, 5), (0.15, 1.7, 4, 4), (4.35, 0.75, 4, 6)):      # patches, each with a thin edge
        for i in range(long):
            for j in range(wide):
                x, y = (i - (long - 1) / 2) / (long / 2), (j - (wide - 1) / 2) / (wide / 2)
                if x * x + y * y > 0.95:
                    continue
                aa, f = a + (i - (long - 1) / 2) * 0.073, f0 + (j - (wide - 1) / 2) * 0.27
                p, d = skin(aa, f, R1 + 32)
                if ok(p):
                    w.part = "patch"
                    w.plate(p, d, np.cross(AX, at(aa, 1.0)), (51, 24, 52), PATCH)
    a = 1.45 + math.pi                                                        # the valve, poking in through the ring
    for i in range(4):
        for e in range(7):
            f = math.tau * e / 7
            u, v = at(a + math.pi / 2, 1.0), AX
            d = u * math.cos(f) + v * math.sin(f)
            p = at(a, R0 + R1 + 30 + 52 * i) + d * (38 - 5 * i)
            if ok(p):
                w.part = "valve"
                w.plate(p, d, at(a, 1.0), (30, 11, 48), PATCH if i > 1 else W.BLUE)


def bubbles(w):
    """The line of bubbles: tight and small at the hole, then bigger and wobbling, and rings where they get to the top."""
    rng = np.random.default_rng(SEED)
    p0, d0 = skin(HOLE, 1.35, R1 + 14)
    q, k = p0.copy(), 0
    while q[1] < 760 and k < 70:
        R = 13 + 0.026 * (q[1] - p0[1])
        side = np.array([math.sin(k * 1.9), 0, math.cos(k * 1.9)]) * R * 0.7
        c = q + side + d0 * 90 * (1 - math.exp(-k / 3))
        for d in W.fibonacci(10 if R < 26 else 18):
            if ok(c + d * R):
                w.part = "bubble"
                w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * (0.95 if R < 26 else 0.68),) * 1 + (17,) + (R * (0.95 if R < 26 else 0.68),), PATCH if k % 3 else W.BLUE)
        q = q + UP * (2.7 * R + 6)
        k += 1
    for k in range(200):                                                     # small ones stuck to the rubber
        a, f = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        p, d = skin(a, f, R1 + 26)
        if ok(p):
            z = rng.uniform(13, 24)
            w.part = "stuck"
            w.plate(p, d, W.tangent_pair(d)[0], (z, 17, z), PATCH)


def water(w):
    """The top of the water, seen from under it, in rings that spread from the bubbles; and the bowl below."""
    p0, d0 = skin(HOLE, 1.35, R1 + 14)
    cx, cz = p0[0] + d0[0] * 90, p0[2] + d0[2] * 90
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = i * 72.0, j * 72.0
            r = math.hypot(x - cx, z - cz)
            if r < 60:
                continue
            y = 800 - 0.00034 * (x * x + z * z) + 26 * math.cos(r / 40) * math.exp(-r / 420)
            sl = -26 / 40 * math.sin(r / 40) * math.exp(-r / 420)
            p = np.array([x, y, z])
            if ok(p, 700) and z < 560:
                n = W.unit([-sl * (x - cx) / r + 0.00068 * x, 1.0, -sl * (z - cz) / r + 0.00068 * z])
                u = W.unit(np.array([1.0, 0, 0]) - n * n[0])
                w.part = "top"
                w.plate(p, n, u, (67, 7, 67), W.BLUE if math.cos(r / 40) > 0.35 else WATER)
    for i in range(7):
        t = i / 6
        r, y = 500 + 330 * math.sin(math.pi / 2 * t), -960 + 470 * (1 - math.cos(math.pi / 2 * t))
        m = int(math.tau * r / 86)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            if math.sin(a) > 0.30 and i > 2:
                continue
            p = np.array([math.cos(a) * r, y, math.sin(a) * r])
            g = np.array([math.cos(a), 0, math.sin(a)])
            if ok(p):
                w.part = "bowl"
                w.plate(p, W.unit(g * (t + 0.1) - UP * (1.1 - t)), np.array([-math.sin(a), 0, math.cos(a)]), (74, 8, math.tau * r / m * 0.93), W.BLUE if i == 6 or j % 6 == 0 else WATER)


def build(w):
    bubbles(w)
    tube(w)
    water(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bubble", "patch", "valve", "stuck", "tube", "top", "bowl")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 80, 1130], [0, 0, 0], 116),
    "hole": eye(at(HOLE - 0.15, 1000, 480), at(HOLE, 760, 120), 98),
    "window": eye(at(1.2, 330, 1010), at(1.6, 640, 100), 100),
    "above": eye([-560, 380, 900], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Web", "membrane": "Telegraph", "cytoplasm": ("Bathtime", "even"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 2), ("Polliwog", "Charge", 5), ("Koi", "Mass", 2), ("Swallow", "Space", 3))]
HIVES = []
