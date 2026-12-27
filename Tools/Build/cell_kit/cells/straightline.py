"""A pencil with the core inside it, stood on ruled paper with its point down, and the line it has just drawn.

The sheets are strong and nothing much holds one to the next. That is all writing is: some of them came off and stayed where they were put.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import bend, limb

KEY = "straightline"
SEED = 1451
NAME = "That Was Meant to Be Straight"
DESCRIPTION = "Somebody has ruled a line without a ruler. A pencil is a stack of sheets, each one atom thick and as strong as anything there is, and nothing much holds one sheet to the next. Press it on some paper and the bottom ones slide off and stay behind. So a drawing is a very long skid. Fly in where the pencil has lost two of its sides, go down past the core to the point, and come out along the line to where it wobbled."
ORIGIN = {
    "maker": "a pencil, a sheet of paper and an unsteady hand",
    "today": "the sheets lie where they slid and will not slide again",
    "needs": "a stack whose lowest sheet comes away when a vessel pushes it, and stays where it is left",
}
CARBON, LOOSE, PAPER = W.TEAMS
UP = W.unit([0.0, 1.0, 0.22])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
T = math.radians(20)                                                         # the pencil comes down at a slant
UP2 = W.unit(-X * math.sin(T) + UP * math.cos(T) + Z * 0.10)                 # along it, from the point to the end somebody chews
U = W.unit(X - UP2 * float(X @ UP2))
V = np.cross(U, UP2)
R = 520


def six(a):
    """How far a six sided pencil reaches in this direction, for a reach of one to its corners."""
    b = (a + math.pi / 6) % (math.pi / 3) - math.pi / 6
    return math.cos(math.pi / 6) / math.cos(math.pi / 6 - abs(b))


def barrel(w):
    """The painted part: six flat faces with a pale edge between, two of them taken off so that the core can be seen."""
    for i in range(18):
        h = -170 + 66 * i
        for f in range(6):
            a = math.pi / 3 * (f + 0.5)
            o = U * math.cos(a) + V * math.sin(a)
            t = np.cross(UP2, o)
            if float(o @ Z) > 0.62 and i > 1:                                # the faces that are off
                continue
            for j in range(-3, 4):
                p = UP2 * h + o * R * math.cos(math.pi / 6) + t * 72 * j
                if np.linalg.norm(p) > 1140 or (i < 3 and h < -170 + 150 * abs(math.sin(math.pi * (j + 0.5) / 7 + 0.3)) * (i < 2)):
                    continue
                w.part = "barrel"
                w.plate(p, o, UP2, (64, 13, 60), CARBON if abs(j) < 3 else W.BLUE)
        if i == 16:
            for r in (R * 0.80, R * 0.62, R * 0.44):                         # the end of it
                n = int(math.tau * r / 70)
                for j in range(n):
                    a = math.tau * j / n
                    o = U * math.cos(a) + V * math.sin(a)
                    p = UP2 * (h - 30) + o * r
                    if np.linalg.norm(p) < 1140:
                        w.part = "end"
                        w.plate(p, UP2, o, (60, 13, 76), PAPER if r > R * 0.5 else LOOSE)


def cone(w):
    """The wood, scalloped where the paint stops, and the black of the point."""
    rows = 13
    for i in range(rows):
        f = (i + 0.5) / rows
        h, r = -190 - 760 * f, 500 * (1 - f) + 22
        n = max(6, int(math.tau * r / 58))
        lead = f > 0.60
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = U * math.cos(a) + V * math.sin(a)
            p = UP2 * h + o * r
            if np.linalg.norm(p) < 446:
                continue
            g = W.unit(UP2 * 760 + o * 500)
            w.part = "lead" if lead else "wood"
            w.plate(p, W.unit(o * 760 - UP2 * 500), g, (math.tau * r / n * 0.90, 13, 64), W.BLUE if i == 8 else LOOSE if lead else PAPER)


def page(w):
    """Ruled paper, curved up all round, and the line: flakes of black that came away, laid like tiles by a hand that shook."""
    step = 74
    tip = -UP2 * 950
    line = []
    for q in range(120):
        x = -1000 + 17 * q
        line.append((x, float(tip @ Z) + 110 * math.sin((x - float(tip @ X)) / 150) * min(1.0, abs(x - float(tip @ X)) / 420)))
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = i * step, j * step
            d = 1100 ** 2 - x * x - z * z
            if d < 330 ** 2:
                continue
            p = X * x + Z * z - UP * math.sqrt(d)
            near = min(math.hypot(x - a, z - b) for a, b in line)
            n = -W.unit(p)
            if near > 48:
                w.part = "page"
                w.plate(p, n, X, (step * 0.62, 9, step * 0.90), W.BLUE)
            if j % 3 == 0 and near > 60:                                     # the rules, which nobody kept to
                w.part = "rule"
                e = p - Z * step * 0.5 + UP * 10
                w.plate(e, n, X, (15, 20, step * 0.94), PAPER)
    P = [X * x + Z * z - UP * (math.sqrt(max(0.0, 1100 ** 2 - x * x - z * z)) - 26) for x, z in line if 1100 ** 2 - x * x - z * z > 330 ** 2]
    P = W.resample(np.array(P), 46)
    for k in range(len(P) - 1):
        g = W.unit(P[k + 1] - P[k])
        n = -W.unit(P[k])
        s = np.cross(n, g)
        if np.linalg.norm(P[k] - tip) < 110:
            continue
        for q in range(-2, 3):
            w.part = "line"
            w.plate(P[k] + s * (30 * q) + n * (9 * ((k * 5 + q * 3) % 4)), W.unit(n + g * 0.10), W.unit(g + s * 0.12 * math.sin(k * 2.3 + q)), (27, 10, 41), LOOSE)


def flakes(w):
    """The bottom of the point, magnified: sheets one atom thick, six sided like everything carbon does, sliding off to one side."""
    for k in range(6):
        c = -UP2 * (560 + 62 * k) + X * (330 + 64 * k) * (1 if k % 2 else -1) + Z * (150 - 40 * k)
        n = W.unit(UP2 + X * 0.12 * (1 if k % 2 else -1))
        u = W.unit(X - n * float(X @ n))
        v = np.cross(n, u)
        for q in range(-3, 4):
            for r in range(-3, 4):
                if abs(q + r) > 3 - (k % 2):
                    continue
                p = c + u * 44 * (q * 1.5) + v * 44 * math.sqrt(3) * (r + q / 2)
                if not 446 < np.linalg.norm(p) < 1070:
                    continue
                for e in range(3):                                           # each hexagon is three bars; the next one has the other three
                    a = math.pi / 3 * e
                    w.part = "sheet"
                    m = p + (u * math.cos(a) + v * math.sin(a)) * 38
                    w.plate(m, n, W.unit(-u * math.sin(a) + v * math.cos(a)), (15, 11, 34), LOOSE)


def build(w):
    barrel(w)
    cone(w)
    page(w)
    flakes(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, Z, 300)
    for k, p in enumerate(e.places(26, 60, 120, low=470)):                   # crumbs of rubber, from the last attempt
        w.part = "rubber"
        q = W.unit(rng.normal(size=3))
        o = W.tangent_pair(q)[0]
        limb(w, bend([p - q * 60 + o * 14, p, p + q * 60 + o * 14], 4), (13, 19, 10), 5, 32, 10, "rubber", PAPER, band=0)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lead", "line", "wood", "barrel", "end", "sheet", "rule", "page", "rubber")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1140 - UP * 40 + X * 120, -UP * 120, 114),
    "line": eye(X * 860 - UP * 330 + Z * 260, -UP * 800 - X * 200, 100),
    "point": eye(Z * 700 - UP * 620 - X * 380, -UP2 * 700, 100),
    "inside": eye(UP2 * 930 + Z * 60, -UP2 * 300 + X * 40, 104, up=Z),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Comicpage", "cytoplasm": ("Schoolroom", "layers"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Quill", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lithops", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Silverfish", "Mass", 5), ("Zebra", "Space", 3), ("Skua", "Time", 3), ("Weevil", "Charge", 5))]
HIVES = []
