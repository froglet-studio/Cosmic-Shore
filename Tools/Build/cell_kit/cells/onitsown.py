"""A spring that walks downstairs: a great arch of rings over the core, one end still on its step and the other just landing on the next, and the stairs going on down.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onitsown"
SEED = 2167
NAME = "Do Not Help It"
DESCRIPTION = "You only have to start it. You take the top off and put it down on the next stair, and then you must not help, and the whole of the rest of it stands up, and thinks, and goes over the top of itself after it, one ring at a time, with a noise like money. The core is under the arch. It has been told that it will miss. Fly in at one end and round through every ring, all the way over, and come out where it is landing. That is a gold ring and then a gold ring and then a gold ring. It does not want anything. It is only falling very politely. Eleven more stairs, and then the cat, and then somebody has to carry it back up, and by Sunday it will have one bend in it that will never come out."
ORIGIN = {
    "maker": "a man on a ship, who knocked a spring off a shelf and watched where it went",
    "today": "Boxing Day, and there are thirteen stairs",
    "needs": "a tunnel made of nothing but hoops, going up and over and down",
}
STAIR, CARPET, RING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Z = W.unit([0.24, 0.10, 0.96])                                               # across the stairs
Y = W.unit(UP - Z * float(UP @ Z))
X = np.cross(Y, Z)                                                           # down the stairs


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def spring(w):
    """The rings: a heap at each end, packed close, and wide apart over the top, every one leaning the way it is going."""
    stops = []
    for i in range(6):                                                       # still standing on the step above
        stops.append((np.array([-640.0, -262 + 38 * i]), math.pi / 2))
    path = []
    for t in np.linspace(0, 1, 200):
        f = math.pi * (1 - t)
        path.append((645 * math.cos(f), -40 + 740 * math.sin(f) ** 0.92 - 300 * t ** 2.2))
    path = np.array(path)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at_s = 30.0
    while at_s < s[-1]:
        q = np.array([np.interp(at_s, s, path[:, k]) for k in (0, 1)])
        h = np.array([np.interp(at_s + 15, s, path[:, k]) for k in (0, 1)]) - np.array([np.interp(at_s - 15, s, path[:, k]) for k in (0, 1)])
        stops.append((q, math.atan2(h[1], h[0])))
        at_s += 42 + 36 * math.sin(math.pi * at_s / s[-1]) ** 2
    for i in range(5):                                                       # already down
        stops.append((np.array([650.0, -400 - 38 * i]), -math.pi / 2))
    for n, (q, f) in enumerate(stops):
        h = X * math.cos(f) + Y * math.sin(f)
        u = np.cross(Z, h)
        c = at(q[0], q[1], 0)
        r = 172.0
        m = 18
        for j in range(m):
            g = math.tau * (j + 0.5 * (n % 2)) / m
            d = Z * math.cos(g) + u * math.sin(g)
            p = c + d * r + h * 10 * math.cos(g)
            if ok(p, 452):
                w.part = "ring"
                w.plate(p, d, np.cross(h, d), (24, 22, math.tau * r / m * 0.93), W.BLUE if n % 8 == 7 else RING)


def stairs(w):
    """The stairs: treads and risers, with a runner of carpet up the middle held by rods, and posts at one side."""
    # one even flight: each tread 430 deep and 300 lower than the last
    treads = [(-1075 + 430 * k, -645 + 430 * k, 0 - 300 * k) for k in range(5)]
    for k, (a, b, y) in enumerate(treads):
        for i in range(6):
            x = a + (b - a) * (i + 0.5) / 6
            for j in range(-13, 14):
                z = j * 74.0
                p = at(x, y, z)
                if ok(p):
                    mid = abs(j) < 4
                    w.part = "carpet" if mid else "tread"
                    w.plate(p, Y, X, (69, 14, 67), (W.BLUE if abs(j) == 3 else CARPET) if mid else STAIR)
        for i in range(4):
            for j in range(-13, 14):
                p = at(b + 4, y - 37 - 74 * i, j * 74.0)
                if ok(p):
                    mid = abs(j) < 4
                    w.part = "carpet" if mid else "riser"
                    w.plate(p, X, Y, (69, 14, 69), (W.BLUE if abs(j) == 3 else CARPET) if mid else (W.BLUE if i == 0 else STAIR))
        for i in (1, 4):                                                     # the posts, turned, with a bulge
            x = a + (b - a) * (i + 0.5) / 6
            for z in (-880, 880):
                for h in range(9):
                    c = at(x, y + 44 + 66 * h, z)
                    r = 22 + 15 * math.sin(math.pi * (h + 0.5) / 9 * 2) ** 2
                    for s in range(4):
                        g = math.tau * s / 4 + 0.4
                        d = X * math.cos(g) + Z * math.sin(g)
                        p = c + d * r
                        if ok(p):
                            w.part = "post"
                            w.plate(p, d, Y, (r * 1.6, 13, 61), CARPET if h % 4 else W.BLUE)
    for z in (-880, 880):                                                    # and the rail
        pts = [at(x, 640 - 0.698 * (x + 860), z) for x in np.linspace(-1000, 1000, 40)]
        w.part = "rail"
        w.rod([p for p in pts if ok(p, 470, 1130)], 80, 30, 66, STAIR)


def build(w):
    spring(w)
    stairs(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ring", "carpet", "post", "rail", "tread", "riser")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(330, 330, 1040), at(0, 60, 0), 114),
    "through": eye(at(-250, 700, 60), at(300, 640, 0), 100),
    "landing": eye(at(1040, 60, 360), at(420, 60, 0), 106),
    "top": eye(at(-860, 700, 330), at(60, 100, 0), 106),
}
PARTS = {"nucleus": "Allthewayround", "membrane": "Spacestation", "cytoplasm": ("Bounce", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Gecko", "Charge", 3), ("Raccoon", "Mass", 2), ("Moth", "Space", 4))]
HIVES = []
