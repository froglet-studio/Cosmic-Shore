"""The inside of a sweet jar with its lid off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "sweettooth"
SEED = 317
NAME = "Sweet Tooth"
DESCRIPTION = "The inside of a sweet jar with its lid off. Fly round the swirl of a lollipop, through the hole in a doughnut, and down the middle of a wrapped toffee with its ends undone. The gingerbread men are standing very still, and they know why the lid is off."
ORIGIN = {
    "maker": "filled for a birthday that is not until Saturday",
    "today": "what a pilot takes in a cell is counted; here somebody has counted already",
    "needs": "a cell that notices what is missing and lets everybody in it know",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.44, 0.80, -0.41]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def gingerbread(w, d, face, team):
    """A gingerbread man: two flat faces with a way between them, and icing round his edge."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z

    def inside(x, y):
        x = abs(x)
        cap = lambda ax, ay, bx, by, r: math.hypot(x - ax - (bx - ax) * (t := max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))), y - ay - (by - ay) * t) - r
        return min(math.hypot(x, y - 322) - 78, cap(0, 190, 0, 160, 76), cap(40, 224, 146, 200, 38), cap(38, 150, 66, 46, 42))
    w.part = "gingerbread"
    for i in range(9):
        for j in range(-4, 5):
            x, y = j * 46.0, 26 + i * 47.0
            if inside(x, y) < -12:
                for e in (-1, 1):
                    w.plate(p(x, y, e * 30), face * e, d, (43, 13, 44), team)
    w.part = "icing"
    rim = [[(84 * math.cos(a), 322 + 84 * math.sin(a)) for a in np.linspace(-0.9, math.pi + 0.9, 40)]]
    for e in (-1, 1):
        rim.append([(e * x, y) for x, y in ((62, 262), (150, 242), (182, 226), (188, 200), (176, 172), (146, 160), (84, 168), (80, 140), (98, 78), (112, 40), (98, 8), (62, 4), (30, 22), (6, 92))])
    for r in rim:
        w.rod([p(x, y) for x, y in r], 15, 78, 36, W.BLUE, normal=face, fill=0.95)
    for e in (-1, 1):
        w.plate(p(e * 30, 340, 42), face, d, (22, 12, 26), W.BLUE)
    w.rod([p(38 * math.sin(a), 318 - 34 * math.cos(a), 42) for a in np.linspace(-1.1, 1.1, 12)], 11, 11, 20, W.BLUE, normal=face)
    for y, c in ((222, RUBY), (172, JADE), (122, RUBY)):
        w.add(p(0, y, 46), W.frame(face, d), (30, 30, 20), c)


def lollipop(w, d, face, team):
    """A lollipop: one ribbon of two colours wound flat, with a gap between the turns."""
    side = np.cross(d, face)
    c = d * (FLOOR + 380)
    w.part = "lollipop"
    for k, colour in enumerate((team, W.BLUE)):
        pts = [c + (side * math.cos(t + k * math.pi) + d * math.sin(t + k * math.pi)) * (14 + 9.6 * t) for t in np.linspace(0.9, 4.0 * math.pi, 150)]
        w.rod(pts, 46, 17, 36, colour, normal=lambda p: W.unit(p - c), fill=0.95)
    w.ring(c, face, 158, 56, 20, 26, team, fill=0.95)
    w.part = "stick"
    w.rod([d * (FLOOR + 4), d * (FLOOR + 208)], 17, 17, 42, W.BLUE, normal=face, fill=0.95)


def cane(w, d, face):
    """A candy cane as tall as a crane, striped all the way up."""
    pts = [d * (FLOOR + 4 + h) for h in np.linspace(0, 330, 12)] + [d * (FLOOR + 334 + 74 * math.sin(a)) + face * (74 - 74 * math.cos(a)) for a in np.linspace(0.15, math.pi, 16)] + [d * (FLOOR + 290) + face * 148]
    side = np.cross(d, face)
    w.part = "cane"
    q = np.array(pts)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    n = int(round(s[-1] / 33))
    for j in range(n):
        a, b = (np.array([np.interp(s[-1] * x / n, s, q[:, k]) for k in range(3)]) for x in (j, j + 1))
        go = W.unit(b - a)
        x = np.cross(side, go)
        for i in range(6):
            f = math.tau * i / 6
            o = x * math.cos(f) + side * math.sin(f)
            w.plate((a + b) / 2 + o * 27, o, go, (28, 11, 31), W.BLUE if (j + i / 2) % 4 < 1.5 else RUBY)


def cupcake(w, d, team):
    """A cupcake in a pleated paper case, with icing piped round and a cherry."""
    x, y = W.tangent_pair(d)
    w.part = "cupcake"
    for i in range(20):
        f = math.tau * i / 20
        o = x * math.cos(f) + y * math.sin(f)
        w.rod([d * (FLOOR + 4) + o * 84, d * (FLOOR + 116) + o * 122], 32, 12, 54, W.BLUE if i % 2 else JADE, normal=o, fill=0.94)
    pts = [d * (FLOOR + 132 + 108 * t) + (x * math.cos(22 * t) + y * math.sin(22 * t)) * (108 * (1 - t) ** 0.8 + 12) for t in np.linspace(0, 1, 120)]
    w.rod(pts, 46, 34, 44, team, normal=lambda p: d, taper=lambda t: 1 - 0.45 * t, fill=0.95)
    w.part = "cherry"
    hull(w, d * (FLOOR + 282), d, x, [(-34, 14, 14, 0), (0, 36, 36, 0), (34, 14, 14, 0)], RUBY if team == GOLD else GOLD, 32, 8)
    w.rod([d * (FLOOR + 316), d * (FLOOR + 352) + x * 14, d * (FLOOR + 376) + x * 40], 8, 8, 24, W.BLUE, normal=y)


def toffee(w, c, go, team):
    """A toffee in its wrapper, hollow, with both twists undone."""
    go = W.unit(go)
    w.part = "toffee"
    turned(w, c - go * 178, go, [(0, 92), (62, 30), (82, 34), (106, 72), (178, 88), (250, 72), (274, 34), (294, 30), (356, 92)],
           lambda t, f: W.BLUE if 0.42 < t < 0.58 else team, course=39, pane=38, thick=11)


def doughnut(w, c, axis, team):
    """An iced doughnut, plain underneath."""
    u, v = W.tangent_pair(axis)
    w.part = "doughnut"
    for i in range(7):
        f = math.tau * (i + 0.5) / 7
        r, h = 104 + 46 * math.cos(f), 46 * math.sin(f)
        n = max(8, int(round(math.tau * r / 45)))
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(c + o * r + axis * h, o * math.cos(f) + axis * math.sin(f), np.cross(axis, o), (39, 11, math.tau * r / n * 0.93), team if math.sin(f) > 0.1 else GOLD)
    for j in range(12):
        g = math.tau * j / 12 + 0.2
        o = u * math.cos(g) + v * math.sin(g)
        w.plate(c + o * (104 + 24 * (j % 3 - 1)) + axis * 62, axis, W.unit(np.cross(axis, o) + o * (j % 3 - 1)), (9, 9, 26), W.BLUE)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
MOUTH = 0.46
MEN = choose(5, 1.0, lambda d: True, 300)
LOLLIES = choose(6, 0.80, lambda d: rest(d, 0.62, MEN), 1400)
CAKES = choose(5, 0.80, lambda d: rest(d, 0.66, MEN) and rest(d, 0.56, LOLLIES), 2100)
CANES = choose(9, 0.46, lambda d: rest(d, 0.56, MEN, CAKES) and rest(d, 0.46, LOLLIES), 2700)
TOFFEES = choose(10, 0.55, lambda d: d @ AXIS < 0.84 and rest(d, 0.36, MEN, LOLLIES), 1500)
RINGS = choose(9, 0.50, lambda d: d @ AXIS < 0.84 and rest(d, 0.46, TOFFEES) and rest(d, 0.30, MEN, LOLLIES, CANES), 1900)


def build(w):
    for i, d in enumerate(MEN):
        gingerbread(w, d, line(d, (0.4, 4.97, 1.83, 1.05, 1.7)[i]), GOLD)
    for i, d in enumerate(LOLLIES):
        lollipop(w, d, line(d, i * 1.7), (RUBY, JADE)[i % 2])
    for i, d in enumerate(CAKES):
        cupcake(w, d, (GOLD, RUBY)[i % 2])
    for i, d in enumerate(CANES):
        cane(w, d, line(d, i * 2.1))
    for i, d in enumerate(TOFFEES):
        toffee(w, d * (900 + 36 * (i % 3)), line(d, i * 1.3) + d * 0.3 * (i % 3 - 1), (JADE, GOLD, RUBY)[i % 3])
    for i, d in enumerate(RINGS):
        doughnut(w, d * (880 + 40 * (i % 3)), W.unit(d + 0.8 * line(d, i * 1.7)), (RUBY, JADE)[i % 2])
    w.part = "mouth"                                           # the rim of the jar, and the thread its lid screws on to
    for k, (a, c, s) in enumerate(((MOUTH, GOLD, 50), (MOUTH + 0.10, W.BLUE, 30), (MOUTH + 0.17, W.BLUE, 30))):
        w.ring(AXIS * (WALL - 24) * math.cos(a), AXIS, (WALL - 24) * math.sin(a), s, 26, 44 + 6 * k, c, fill=0.95)
    w.part = "glass"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 124)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if angle(d, AXIS) > MOUTH + 0.05:
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.36, MEN) and rest(d, 0.30, CAKES) and rest(d, 0.18, LOLLIES, CANES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if angle(x, AXIS) > MOUTH + 0.25][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(MEN[0], 0.52, 740, 540, 650, 0),
    "man": front(MEN[2], 1.83, 720, 420, 660, 0),
    "lollipop": front(LOLLIES[3], 4.71, 780, 420, 760, 0),
    "cake": front(CAKES[0], 3.5, 720, 400, 600, 0),
    "toffee": eye(TOFFEES[0] * 560, TOFFEES[0] * 900, line(TOFFEES[0], 1.0), 90),
    "doughnut": eye(RINGS[0] * 540, RINGS[0] * 880, line(RINGS[0], 1.0), 84),
}
PARTS = {"nucleus": "Bakes", "cytoplasm": ("Laundry", "clumps"), "sky": "Laboratory"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GreatCap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "Morel", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Time"), ("Firefly", "Space"), ("Silkmoth", "Time"), ("Harvestman", "Charge"))]
HIVES = []
