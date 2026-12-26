"""Inside an advent calendar, on the first of December, with all but one of the doors open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, mosaic, on_wall

KEY = "twentythree"
SEED = 977
NAME = "Twenty-Three Already"
DESCRIPTION = "The inside of an advent calendar, on the first of December, a little after midnight. There is a small door for every day, and there were twenty-three chocolates. The core is a mouse. It would like it to be known that the first one was already open. All that is left is the big double door at the front with the light coming round the edges, and the mouse is looking at it, and has undone one button."
ORIGIN = {
    "maker": "printed on card by a factory, one chocolate to a day",
    "today": "a cell gives everything at once; this one was meant to be given slowly",
    "needs": "doors that stay as they were left, open or shut, and tell you what somebody has done",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))


FACE = W.unit(X + UP * 0.12)
BIG = W.unit(X + UP * 0.02)
FIGURES = {"1": ("RR.", ".R.", ".R.", ".R.", "RRR"), "2": ("RRR", "..R", "RRR", "R..", "RRR"), "4": ("R.R", "R.R", "RRR", "..R", "..R")}
PICTURES = {
    "star": ("...G...", "...G...", "GGGGGGG", ".GGGGG.", "..GGG..", ".GG.GG.", ".G...G."),
    "bell": ("...J...", "..GGG..", "..GGG..", ".GGGGG.", ".GGGGG.", "GGGGGGG", "...J..."),
    "candle": ("...G...", "..GGG..", "...G...", "..JJJ..", "..JJJ..", "..JJJ..", "RRRRRRR"),
    "tree": ("...G...", "..JJJ..", "..JRJ..", ".JJJJJ.", ".JGJJJ.", "JJJJRJJ", "...R..."),
    "snowman": ("..RRR..", ".RRRRR.", "..JJJ..", "..JGJ..", ".JJJJJ.", ".JJRJJ.", ".JJJJJ."),
    "robin": ("..RRR..", ".RJRRG.", ".RGGR..", "RRGGGR.", "RRGGGR.", ".RRRR..", "..J.J.."),
    "moon": ("..GGG..", ".GG....", "GG.....", "GG.....", "GG.....", ".GG....", "..GGG.."),
    "boot": ("..JJJ..", "..RRR..", "..RRR..", "..RRR..", "..RRRR.", ".RRRRRR", ".GGGGGG"),
    "gift": (".GG.GG.", "..GGG..", "JJJGJJJ", "JJJGJJJ", "GGGGGGG", "JJJGJJJ", "JJJGJJJ"),
    "fish": ("..JJ...", ".JJJJ.J", "JGJJJJJ", "JJJJJJJ", ".JJJJ.J", "..JJ...", "......."),
    "house": ("...R...", "..RRR..", ".RRRRR.", "RRRRRRR", ".JJJJJ.", ".JGJRJ.", ".JJJRJ."),
    "heart": (".RR.RR.", "RRRRRRR", "RRRRRRR", ".RRRRR.", "..RRR..", "...R...", "......."),
}
DAYS = [(la, lo) for la, n, off in ((0.56, 7, 0.5), (0.0, 9, 0.5), (-0.56, 7, 0.5)) for lo in [math.tau * (k + off) / n for k in range(n)]]
DAYS = [(la, lo) for la, lo in DAYS if la or abs((lo + math.pi) % math.tau - math.pi) > 0.40]


def leaf(w, d, up, hinge, wide, high, swing, team):
    """One leaf of a pair of shutters, folded back into the room on its hinge."""
    s = np.cross(up, d)
    root = d * 1050 + s * hinge * wide
    go = W.unit(-s * hinge * math.cos(swing) - d * math.sin(swing))
    n = W.unit(np.cross(up, go))
    rows, cols = max(2, int(round(high / 58))), max(2, int(round(wide / 52)))
    w.part = "shutter"
    for a in range(rows):
        for b in range(cols):
            w.plate(root + go * wide * (b + 0.5) / cols * 0.97 + up * high * ((a + 0.5) / rows - 0.5), n, up, (wide / cols * 0.90, 15, high / rows * 0.94), team)


def days(w):
    """There was one behind each."""
    names = list(PICTURES)
    for k, (la, lo) in enumerate(DAYS):
        d = at(la, lo)
        v = W.unit(UP - d * float(d @ UP))
        s = np.cross(v, d)
        wide, high = 262, 262
        w.part = "picture"
        mosaic(w, on_wall(d, 1118, UP), PICTURES[names[(k * 5) % 12]], 33, TEAM, thick=17, fill=0.95)
        w.part = "frame"
        team = (GOLD, RUBY, JADE)[(k * 2) % 3]
        for e in (-1, 1):
            w.rod([W.unit(d + s * e * 0.128 + v * y) * 1090 for y in np.linspace(-0.128, 0.128, 5)], 25, 26, 66, team, normal=lambda q: W.unit(q), fill=0.95)
            w.rod([W.unit(d + v * e * 0.142 + s * x) * 1090 for x in np.linspace(-0.110, 0.110, 5)], 25, 26, 60, team, normal=lambda q: W.unit(q), fill=0.95)
        for e in (-1, 1):
            leaf(w, d, v, e, 150, 250, 1.35 + 0.5 * math.sin(k * 2.1 + e), team)
        w.part = "crumb"
        if k % 3 == 0:
            for j in range(3):
                q = d * (900 - 60 * j) + s * 60 * math.sin(k + 2 * j) + v * 50 * math.cos(k * 2 + j)
                w.plate(q, W.unit(d + s * math.sin(j)), v, (26, 22, 30), RUBY)


def last(w):
    """Not until the twenty-fourth. It says so."""
    s = np.cross(UP, BIG)
    w.part = "bigdoor"
    for a in range(-6, 7):
        for b in range(-5, 5):
            x, y = (b + 0.5) * 54, a * 54
            if y > 0 and math.hypot(x, y - 90) > 300 and y > 90:
                continue
            d = W.unit(BIG * 1080 + s * (x + (6 if x > 0 else -6)) + UP * y)
            w.plate(d * 1084, d, W.unit(UP - d * d[1]), (49, 18, 50), GOLD)
    w.part = "number"
    for e, f in ((-1, "2"), (1, "4")):
        mosaic(w, on_wall(W.unit(BIG + s * e * 0.128 + UP * 0.05), 1044, UP), FIGURES[f], 54, TEAM, thick=30, fill=0.95)
        for y in (-0.26,):
            c = W.unit(BIG + s * e * 0.045 + UP * y) * 1040
            w.ring(c, BIG, 26, 24, 13, 8, JADE, fill=0.93)
    w.part = "arch"
    path = [(-318, -372), (-318, 80)] + [(318 * -math.cos(g), 95 + 318 * math.sin(g)) for g in np.linspace(0.12, math.pi - 0.12, 13)] + [(318, 80), (318, -372)]
    w.rod([W.unit(BIG * 1080 + s * x + UP * y) * 1086 for x, y in path], 52, 40, 62, JADE, normal=lambda q: W.unit(q), fill=0.95)


def mouse(w):
    """Could manage one more."""
    side = np.cross(UP, FACE)
    w.part = "ear"
    for e in (-1, 1):
        c, n = spot(FACE, e * 0.72, 0.82, 610)
        ax = W.unit(FACE + UP * 0.1)
        for r, team in ((150, JADE), (112, JADE), (74, RUBY), (36, RUBY)):
            w.ring(c, ax, r, 34, 24, max(6, int(r / 6.2)), team, fill=0.94, face="axis" if False else "out")
        limb(w, [n * 470, n * 505], 44, JADE, 34)
    w.part = "eye"
    for e in (-1, 1):
        c, n = spot(FACE, e * 0.30, 0.42, 470)
        ball(w, c, 46, UP, RUBY, 25, 14)
        w.plate(c + n * 50 + UP * 16 - side * 12, n, UP, (20, 13, 20), GOLD)
    w.part = "nose"
    c, n = spot(FACE, 0, 0.17, 500)
    ball(w, c, 62, UP, JADE, 30, 14)
    ball(w, c + n * 74, 30, UP, RUBY, 20, 12)
    w.part = "whisker"
    for e in (-1, 1):
        for k in (-1, 0, 1):
            w.rod([c + n * 40 + side * e * 62 + UP * 12 * k, c + n * 40 + side * e * 230 + UP * (46 * k), c + n * 10 + side * e * 350 + UP * (70 * k - 26)], 9, 9, 46, GOLD, normal=n, fill=0.95)
    w.part = "paw"
    for e in (-1, 1):
        a, n = spot(FACE, e * 0.95, -0.02, 470)
        b, m = spot(FACE, e * 0.62, -0.26, 520)
        q, l = spot(FACE, e * 0.30, -0.36, 500)
        limb(w, [a, b, q], 36, JADE, 36)
        f, l = spot(FACE, e * 0.40, -0.86, 520)
        ball(w, f, 62, l, GOLD, 32, 14, tall=1.0)
        for k in (-1, 0, 1):
            ball(w, f + l * 40 + side * 38 * k + FACE * 46, 19, UP, GOLD, 16, 10)
    w.part = "button"
    for k, team in enumerate((GOLD, None, GOLD)):
        c, n = spot(FACE, 0, -0.16 - 0.22 * k, 470)
        if team:
            w.ring(c, n, 24, 26, 14, 8, team, fill=0.94)
    w.part = "tail"
    pts = []
    for t in np.linspace(0, 1, 34):
        o = W.unit(-FACE * math.cos(3.6 * t) + side * math.sin(3.6 * t) - UP * (0.75 - 0.45 * t))
        pts.append(o * (490 + 190 * t))
    limb(w, pts, 26, lambda k, n: GOLD if k % 2 else JADE, 36, lambda t: 1.25 - 0.85 * t)
    w.part = "wrapper"
    for k in range(9):
        d = at(-0.85 + 0.13 * math.sin(k * 2.3), math.tau * k / 9 + 0.35)
        u, v = W.tangent_pair(d)
        c = d * 930
        for a in range(3):
            for b in range(3):
                x, y = (a - 1) * 50, (b - 1) * 50
                w.plate(c + u * x + v * y + d * 14 * math.sin(a * 2 + b * 3 + k), W.unit(d + u * 0.35 * math.sin(a * 3 + k) + v * 0.35 * math.cos(b * 2 + k)), v, (44, 11, 44), (GOLD, RUBY, JADE)[k % 3])


def fur(d):
    q = d - FACE * float(d @ FACE)
    if d @ W.unit(FACE - UP * 0.45) > 0.80:                      # a waistcoat, under some strain
        return RUBY if abs(float(d @ np.cross(UP, FACE))) > 0.05 + 0.10 * max(0.0, -float(d[1])) else None
    return JADE if d[1] > -0.25 or int((d[1] + 1) * 9) % 2 else None


def build(w):
    mouse(w)
    last(w)
    days(w)
    s = np.cross(UP, BIG)

    def gone(d):
        x, y = float(d @ s) * 1080, float(d[1]) * 1080
        if d @ BIG > 0.7 and abs(x) < 350 and -390 < y < 440:
            return True
        return any(d @ at(la, lo) > 0.9885 for la, lo in DAYS)
    wall(w, hole=gone)
    w.part = "floor"
    floor(w, UP, FLOOR, fur)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.30, 0.29)[k % 2], math.tau * (k + 0.5) / 18)
        if d @ BIG < 0.85:
            w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "whisker", "ear", "paw", "button", "tail", "number", "bigdoor", "arch", "picture", "frame", "shutter", "wrapper", "crumb")
    room.open_starts(w)


SHOTS = {
    "whole": eye(X * 860 - Z * 330 + UP * 260, UP * 30, UP, 100),
    "mouse": eye(FACE * 980 - UP * 60, UP * 60, UP, 84),
    "last": eye(X * 470 + UP * 190 + Z * 260, X * 1060 + UP * 10, UP, 108),
    "days": eye(-X * 330 + UP * 330 - Z * 330, -X * 760 - Z * 700 + UP * 200, UP, 108),
    "one": eye(at(0.0, math.tau * 2.5 / 9) * 600, at(0.0, math.tau * 2.5 / 9) * 1100, UP, 84),
    "over": eye(-X * 700 + UP * 640, X * 300, UP, 108),
    "below": eye(-UP * 660 + X * 260, -X * 400 - UP * 800, UP, 116),
}
PARTS = {"nucleus": "Gears", "membrane": "Clockwork", "cytoplasm": ("Snowflake", "clumps"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Silkmoth", "Mass"), ("Swift", "Space"), ("Isopod", "Time"))]
HIVES = []
