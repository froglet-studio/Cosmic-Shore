"""A cut, about four minutes old, and already being seen to.

Nobody is in charge of it. Small sticky cells arrive first and hold on to the torn sides. Threads come out of the blood itself, which had been carrying
them about dissolved for exactly this, and they join three at a time wherever they touch. Then the sticky cells pull, and the sides begin to move. The red
cells are not helping. They were passing, and they got caught, and that turns out to be what the wall is made of.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mending"
SEED = 1009
NAME = "Four Minutes Later"
DESCRIPTION = "A cut that runs right round the core, on its way to closing. Threads cross from one torn side to the other and join wherever they touch, and the red cells that were passing are caught in them like fish. Fly the bottom of the cut under the net, or climb over the side where the blood stands in stacks."
ORIGIN = {
    "maker": "blood, which carries its own mending about with it, dissolved, in case",
    "today": "a broken plant grows its prisms back, and nothing else in a cell closes a hole",
    "needs": "a wound in a wall that draws threads over itself and pulls its sides together",
}
THREAD, FLESH, RED = W.TEAMS
HALF = 205.0                                                              # from the middle of the cut to either side
FLOOR, ROOF = 760.0, 1090.0                                               # the net hangs between these; under it the way is open


# what the cut went through, from the core out: pale fat, flesh, a layer with vessels in it, flesh, and the tight pale rows under the skin
STRATA = [(W.BLUE,), (W.BLUE, W.BLUE, FLESH), (FLESH, W.BLUE), (FLESH,), (FLESH,), (RED, FLESH, THREAD, FLESH), (FLESH,), (FLESH,), (FLESH, FLESH, W.BLUE),
          (THREAD, W.BLUE), (THREAD,)]


def at(q, r, z):
    return np.array([math.cos(q) * r, math.sin(q) * r, z])


def bow(q, r):
    """How far a torn side has been drawn in. It scallops between the places where the threads pull hardest."""
    return HALF + 24 * math.sin(q * 7 + 0.6) + 14 * math.sin(q * 3 - 1.0) - 34 * min(1.0, max(0.0, (r - 800) / 300))


def disc(w, c, n, r, dom=RED):
    """A red cell: a fat rim and a dished middle."""
    n = W.unit(np.asarray(n, float))
    a, b = W.tangent_pair(n)
    k = 9
    for i in range(k):
        q = math.tau * (i + 0.5) / k
        o = a * math.cos(q) + b * math.sin(q)
        t = b * math.cos(q) - a * math.sin(q)
        w.plate(c + o * r * 0.80, n, t, (r * 0.40, r * 0.42, r * 0.60), dom)
    for i in range(3):
        q = math.tau * i / 3
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * r * 0.30, n, o, (r * 0.52, r * 0.12, r * 0.52), W.BLUE if dom == RED and i == 0 else dom)


def build(w):
    rng = w.rng
    w.part = "side"                                                       # the torn sides, a cobble of cells in courses
    for e in (-1, 1):
        for m, r in enumerate(np.arange(462, 1120, 66)):
            n = int(math.tau * r / 82)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                z = bow(q, r) + 9 * rng.normal()
                u = at(q, 1.0, 0.0)
                h = 0.02
                lean = (bow(q + h, r) - bow(q - h, r)) / (2 * h * r)
                t = np.array([-math.sin(q), math.cos(q), e * lean])
                w.part = "skin" if r > 1050 else "side"
                w.plate(at(q, r, e * z), W.unit(np.array([0, 0, -e]) + u * 0.22 * rng.normal()), t, (60, 9, math.tau * r / n * 0.92),
                        STRATA[m][i % len(STRATA[m])])
    w.part = "surface"                                                    # and the skin going away on either side, over the round of the world
    for e in (-1, 1):
        for m in range(6):
            lat = 0.235 + 0.115 * m
            n = int(math.tau * 1112 * math.cos(lat) / 116)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                u = np.array([math.cos(q) * math.cos(lat), math.sin(q) * math.cos(lat), e * math.sin(lat)])
                if m > 2 and rng.random() < 0.22 * (m - 2):               # it thins out: past here nobody was looking
                    continue
                w.plate(u * (1112 + 5 * rng.normal()), W.unit(u + 0.06 * rng.normal(size=3)), np.array([-math.sin(q), math.cos(q), 0]), (112, 9, 104),
                        W.BLUE if (i + m) % 5 == 0 else THREAD)
    w.part = "thread"
    knots = []
    ways = 40
    for i in range(ways):
        for m in range(4):
            q = math.tau * (i + 0.5 * (m % 2) + 0.25 * rng.normal()) / ways
            r = FLOOR + (ROOF - FLOOR) * (m + 0.35 + 0.3 * rng.random()) / 4
            knots.append((q, r, at(q, r, 70 * rng.uniform(-1, 1)), i, m))
    grid = {(i, m): p for _q, _r, p, i, m in knots}

    def strand(a, b, thick):
        mid = (a + b) / 2 - W.unit(a + b) * np.linalg.norm(b - a) * 0.05
        s = np.linspace(0, 1, 9)[:, None]
        w.rod((1 - s) ** 2 * a + 2 * s * (1 - s) * mid + s ** 2 * b, thick, thick, 62, THREAD, fill=0.99)

    for q, r, p, i, m in knots:
        for e in (-1, 1):                                                 # out to both torn sides, and they splay where they take hold
            for f in ((-0.030, 0.034) if m % 2 else (0.012,)):
                strand(p, at(q + f + 0.02 * rng.normal(), r + 26 * rng.normal(), e * (bow(q, r) - 8)), 11)
        if (i + m) % 2 == 0:                                              # and along to the next
            strand(p, grid[((i + 1) % ways, m)], 9)
        elif m < 3:
            strand(p, grid[(i, m + 1)], 9)
    w.part = "sticky"                                                     # what pulls: a small spiked cell at every other knot
    for q, r, p, i, m in knots[::3]:
        for o in W.fibonacci(7):
            a, _b = W.tangent_pair(o)
            w.plate(p + o * 17, a, o, (11, 11, 26), W.BLUE)
    w.part = "caught"
    for k in rng.permutation(len(knots))[:92]:
        q, r, p, i, m = knots[k]
        c = at(q + 0.05 * rng.normal(), r + 34, 118 * rng.uniform(-1, 1))
        disc(w, c, rng.normal(size=3), 36 + 8 * rng.random())
    w.part = "stack"                                                      # outside the cut the blood is standing still, and it stacks like coins
    for e in (-1, 1):
        for k in range(13):
            q0 = math.tau * (k + (0.5 if e > 0 else 0.0)) / 13
            foot = at(q0, 800, e * 290)
            tip = at(q0 + 0.85, 400 + 60 * (k % 2), e * (880 - 150 * (k % 2)))    # they all lean the way it was flowing
            mid = (foot + tip) / 2 + W.unit(foot + tip) * 150
            s = np.linspace(0, 1, 40)[:, None]
            line = np.asarray(W.resample((1 - s) ** 2 * foot + 2 * s * (1 - s) * mid + s ** 2 * tip, 62))
            for j in range(len(line) - 1):
                if 440 < np.linalg.norm(line[j]) < 1105:
                    disc(w, line[j], line[j + 1] - line[j] + 5 * rng.normal(size=3), 66 if k % 3 else 50)
    for k in range(24):
        q = math.tau * k / 24 + 0.06
        e = 1 if k % 2 else -1
        r = (560, 700)[k // 2 % 2]
        w.sow(at(q, r, e * (bow(q, r) - 16)), np.array([0, 0, -e]), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "caught", "sticky")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


SHOTS = {
    "whole": eye((60, -120, 1120), (-20, 30, 0), 104),
    "cut": eye(at(0.0, 640, 0), at(0.75, 800, 0), 104, at(0.0, 1, 0)),
    "net": eye(at(2.0, 1160, 60), at(2.6, 800, -20), 100, at(2.0, 1, 0)),
    "stacks": eye(at(1.0, 420, 1000), at(3.0, 700, 420), 96, (0, 0, 1)),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Cloudrepairs", "cytoplasm": ("Solution", "streams"), "sky": "Colony"}
FLORA = [
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Charge"), ("Axolotl", "Mass"), ("Phage", "Space"), ("Starfish", "Time"))]
HIVES = []
