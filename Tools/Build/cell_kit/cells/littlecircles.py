"""Inside a hole punch: two steel punches coming down through a sheet of paper, a spring on each, and a drawer deep in little paper circles.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "littlecircles"
SEED = 2137
NAME = "Where All the Little Circles Go"
DESCRIPTION = "They go here. You knew that. You have known since you were five that if you open the bottom of a hole punch it snows. The core is a circle that got turned round on the way down, and is taking its time. Two steel posts come through the ceiling, hollow at the end like a biscuit cutter, each in its own spring, and between them is this morning's page with two holes in it that were words a minute ago. Below that it is circles all the way down, every page anybody ever kept. Fly in at one of the holes. Come out of the other. There is a small rubber door at the bottom, and it has not been shut properly. It is only a matter of who picks it up next, and over whose carpet."
ORIGIN = {
    "maker": "a man in Bonn who wanted to keep his letters in order",
    "today": "eleven pages, all at once, which is two more than it says on the lid",
    "needs": "two posts, a sheet with two holes in it, and a floor deep in something light",
}
PAPER, STEEL, SPRING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.10, 0.98, 0.16])
X = W.unit(np.array([0.93, 0.0, -0.36]) - Y * float(np.array([0.93, 0.0, -0.36]) @ Y))
Z = np.cross(X, Y)
SHEET = 250.0                                                                # how high the page lies
HOLES = (-600.0, 600.0)


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def page(w):
    """The page: flat, ruled, with two round holes, each edge ragged by a hair where the steel went through."""
    for i in range(-15, 16):
        for j in range(-9, 10):
            x, z = i * 72.0, j * 72.0
            if min(math.hypot(x - h, z) for h in HOLES) < 212:
                continue
            p = at(x, SHEET - 0.00006 * x * x, z)
            if ok(p):
                w.part = "page"
                w.plate(p, Y, X, (67, 12, 67), W.BLUE if j % 3 == 0 else PAPER)
    for h in HOLES:
        for k in range(20):
            f = math.tau * k / 20
            d = X * math.cos(f) + Z * math.sin(f)
            p = at(h, SHEET - 22, 0) + d * 186
            if ok(p):
                w.part = "page"
                w.plate(p, Y + d * 0.7, d, (52, 11, 40), PAPER)


def punches(w):
    """The posts, hollow at the bottom, a spring round each, and the bar that pushes them both."""
    for h in HOLES:
        for r, lo, hi, m in ((128, -40, 640, 13),):
            for i in range(int((hi - lo) / 72)):
                for j in range(m):
                    f = math.tau * j / m
                    d = X * math.cos(f) + Z * math.sin(f)
                    y = lo + 72 * i + (26 * math.cos(2 * f) if i == 0 else 0)
                    p = at(h, y, 0) + d * r
                    if ok(p):
                        w.part = "punch"
                        w.plate(p, d, Y, (math.tau * r / m * 0.93, 16, 67), W.BLUE if j % 6 == 0 else STEEL)
        pts = [at(h, 330 + 330 * k / 110, 0) + (X * math.cos(math.tau * 5 * k / 110) + Z * math.sin(math.tau * 5 * k / 110)) * 196 for k in range(111)]
        w.part = "spring"
        w.rod([p for p in pts if ok(p, 470, 1140)], 40, 34, 58, SPRING)
    for i in range(-10, 11):
        for s in (-1, 1):
            p = at(i * 70, 712 + 40 * math.cos(i / 10 * math.pi / 2), s * 105)
            if ok(p):
                w.part = "bar"
                w.plate(p, Y + Z * s * 0.45, X, (150, 20, 65), STEEL)


def circle(w, c, n, r, colour):
    """One little circle: a rim of eight and a middle."""
    a, b = W.tangent_pair(n)
    w.part = "circle"
    w.plate(c, n, a, (r * 0.96, 12, r * 0.96), colour)
    for j in range(8):
        f = math.tau * j / 8
        d = a * math.cos(f) + b * math.sin(f)
        w.plate(c + d * r * 0.86, n, d, (r * 0.62, 12, r * 0.34), colour)


def drawer(w):
    """The drawer: a heap of circles, a few still coming down, and the walls of the tray with the door ajar."""
    rng = np.random.default_rng(SEED)
    put = []
    for t in range(9000):
        if len(put) > 112:
            break
        x, z = rng.uniform(-860, 860), rng.uniform(-560, 560)
        top = -360 - 250 * (abs(abs(x) - 560) / 560) ** 1.4 - 0.16 * abs(z)
        y = rng.uniform(-800, top) if len(put) < 88 else rng.uniform(-300, 90)
        if len(put) >= 88:
            x, z = rng.choice(HOLES) + rng.normal() * 110, rng.normal() * 120
        c = at(x, y, z)
        if not 545 < np.linalg.norm(c) < 1060 or any(np.linalg.norm(c - q) < 150 for q in put):
            continue
        put.append(c)
        n = W.unit(rng.normal(size=3) + Y * (1.1 if y < top else 0))
        circle(w, c, n, 88, (PAPER, SPRING, W.BLUE)[(len(put) * 7) % 10 // 4])
    for i in range(-12, 13):
        for s in (-1, 1):
            for k in range(5):
                p = at(i * 75, -840 + 72 * k, s * (640 + 14 * k))
                if ok(p):
                    w.part = "tray"
                    w.plate(p, Z * s, X, (70, 12, 67), W.BLUE if k == 4 else STEEL)


def build(w):
    punches(w)
    page(w)
    drawer(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spring", "punch", "circle", "bar", "page", "tray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(120, -40, 1110), at(0, -20, 0), 114),
    "hole": eye(at(-1050, -120, 260), at(-420, 60, -20), 104),
    "above": eye(at(330, 640, 800), at(-60, 60, 0), 108),
    "snow": eye(at(380, -480, 900), at(300, -330, 0), 100),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Buildingsite", "cytoplasm": ("Folding", "layers"), "sky": "Robots"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Moth", "Space", 4), ("Hare", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
