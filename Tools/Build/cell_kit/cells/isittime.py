"""A cave under a hill, where a king and his knights have been asleep until they are needed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "isittime"
SEED = 1049
NAME = "Is It Time"
DESCRIPTION = "There is a cave under the hill, and a king is asleep in it, with all his knights, until the country needs him most. The core is the king. His beard has grown three times round him and started on the furniture. There is a horn on the wall that will wake them. Everybody who has ever found the way in has blown it, and the king has opened one eye and said, is it time, and been told that it was only about the weather, or a football match, or somebody who wanted to know what was down here. He has not been cross once. He turns over. It is a long time to be ready."
ORIGIN = {
    "maker": "a story, which has never yet needed them to get up",
    "today": "a cell is awake whenever anybody is in it; this one asks first",
    "needs": "twelve who sleep in a ring, and a thing to blow that you had better mean",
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

FACE = W.unit(Z + UP * 0.22)
FLAG = -600.0


def king(w):
    """One eye."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    c, n = spot(FACE, -0.30, 0.20, 474)
    ball(w, c, 56, UP, W.BLUE, 27, 14)
    w.plate(c + n * 60, n, UP, (34, 14, 34), JADE)
    for k in range(5):                                          # and the other
        q, m = spot(FACE, 0.18 + 0.065 * k, 0.20 - 0.035 * math.sin(math.pi * k / 4), 476)
        w.plate(q, m, W.unit(np.cross(UP, m)), (18, 20, 29), RUBY)
    w.part = "brow"
    for e in (-1, 1):
        for k in range(5):
            q, m = spot(FACE, e * (0.10 + 0.105 * k), 0.43 + (0.05 if e < 0 else -0.02) + 0.03 * math.sin(k * 0.9), 484)
            w.plate(q, W.unit(m + UP * 0.3), W.unit(np.cross(UP, m)), (40, 24, 44), W.BLUE)
    w.part = "nose"
    a, _ = spot(FACE, 0, 0.26, 470)
    b, n = spot(FACE, 0, 0.02, 530)
    limb(w, [a, b], 34, GOLD, 32, lambda t: 0.7 + 0.45 * t)
    ball(w, b, 44, UP, GOLD, 25, 13)
    w.part = "crown"
    for k in range(38):
        lo = math.tau * k / 38
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(2):
            w.plate(o * 342 + UP * (368 + 52 * j), o, UP, (math.tau * 342 / 38 * 0.93, 20, 48), GOLD if j else RUBY)
        if k % 38 // 1 % 5 < 3 and k < 35:
            h = (1, 2, 1)[k % 5]
            for j in range(h + 1):
                w.plate(o * (346 + 8 * j) + UP * (472 + 50 * j), W.unit(o - UP * 0.1), UP, (52 * (1 - 0.18 * j), 18, 47), GOLD)
            if k % 5 == 1:
                ball(w, o * 366 + UP * 642, 24, UP, RUBY if k % 2 else JADE, 16, 11)


def beard(w):
    """It has started on the furniture."""
    side = np.cross(UP, FACE)
    w.part = "tash"
    for e in (-1, 1):
        for k in range(8):
            q, m = spot(FACE, e * (0.05 + 0.075 * k), -0.12 - 0.022 * k + 0.010 * max(0, k - 4) ** 1.6, 496)
            w.plate(q, m, W.unit(np.cross(UP, m) - UP * e * 0.2), (58 - 4 * k, 26, 36), W.BLUE)
    w.part = "beard"
    pts = []
    for t in np.linspace(0, 1, 260):                            # three times round, and off across the floor
        lo = math.pi / 2 + math.tau * 3.05 * t
        la = -0.26 - 0.72 * t
        r = 500 + 40 * t
        pts.append(at(la, lo) * r)
    a = pts[-1]
    pts += [a * np.array([1.18, 1.10, 1.18]), a * np.array([1.6, 0, 1.6]) + UP * (FLAG + 34), a * np.array([2.0, 0, 2.0]) + UP * (FLAG + 34) + np.cross(UP, W.unit(a)) * 90, a * np.array([2.3, 0, 2.3]) + UP * (FLAG + 34) + np.cross(UP, W.unit(a)) * 260]
    path = W.resample(pts, 50)
    n = len(path)
    for k, (p, q) in enumerate(zip(path, path[1:])):
        go = W.unit(q - p)
        m = (p + q) / 2
        o = W.unit(m) if k < n * 0.88 else UP
        t = W.unit(np.cross(go, o))
        o = W.unit(np.cross(t, go))
        for j in (-1, 0, 1):
            w.plate(m + t * j * 34 + o * (9 if j == 0 else 0), W.unit(o + t * 0.3 * j), W.unit(go + t * 0.10 * math.sin(k * 0.9 + j)), (32, 17, 47), JADE if j == 0 else W.BLUE)


def knight(w, lo, k):
    """Any minute now. It has been any minute now since 542."""
    o = X * math.cos(lo) + Z * math.sin(lo)
    c = o * 800 + UP * (FLAG + 150)
    p, f, u, s = loose(c, UP, np.cross(UP, o))
    team = (JADE, RUBY, GOLD)[k % 3]
    trim = (GOLD, JADE, RUBY)[k % 3]
    w.part = "slab"
    for a in range(5):
        for b in (-1, 1):
            w.plate(p((a - 2) * 74, -56, b * 48), u, f, (90, 17, 69), W.BLUE)
            if a % 2 == 0:
                w.plate(p((a - 2) * 74, -100, b * 78), W.unit(s * b), u, (62, 17, 66), RUBY)
    b = Big(w, c, 1.45)
    w.part = "knight"
    limb(b, [p(-54, -8), p(0, 0), p(44, -4)], 31, team, 20, lambda t: 0.80 + 0.35 * t)
    for e in (-1, 1):
        limb(b, [p(-58, -14, e * 15), p(-128, -18, e * 17)], 14, team, 20)
        b.rod([p(-134, -20, e * 17), p(-138, 20, e * 19)], 19, 17, 22, trim, normal=f, fill=0.94)
        limb(b, [p(34, 6, e * 34), p(4, 24, e * 40), p(-10, 38, e * 9)], 10, team, 17)
    w.part = "helm"
    ball(b, p(82, 2), 28, f, trim, 16, 11, skip=lambda q, u=u, f=f: float(q @ u) > 0.55 and abs(float(q @ f)) < 0.45)
    for j in (-1, 0, 1):
        b.plate(p(82 + 13 * j, 29), u, s, (8, 9, 36), JADE if trim != JADE else GOLD)
    w.part = "sword"
    b.rod([p(20, 50), p(-116, 44)], 13, 9, 23, JADE if team != JADE else GOLD, normal=u, fill=0.96)
    b.rod([p(18, 52, -26), p(18, 52, 26)], 11, 11, 18, GOLD if team != GOLD else RUBY, normal=u, fill=0.94)
    b.rod([p(28, 52), p(52, 52)], 11, 11, 13, RUBY, normal=u, fill=0.92)
    w.part = "shield"                                           # hung up behind
    d = at(0.02, lo)
    A = {0: ("GGGGG", "GJJJG", "GJGJG", "GJJJG", ".GJG.", "..G.."), 1: ("RRJRR", "RRJRR", "JJJJJ", "RRJRR", ".RJR.", "..J.."), 2: ("JGJGJ", "GJGJG", "JGJGJ", "GJGJG", ".GJG.", "..G.."), 3: ("RRRRR", "GRRRG", "GGRGG", "RGGGR", ".RGR.", "..R..")}[k % 4]
    mosaic(w, on_wall(d, 1080, UP), A, 50, TEAM, thick=20, fill=0.94)


def horn(w):
    """You had better mean it."""
    d = W.unit(-Z + UP * 0.52)
    c = d * 850
    p, f, u, s = loose(c, UP, X)
    w.part = "horn"
    limb(w, [p(-250, 96), p(-170, -10), p(-40, -60), p(110, -30), p(230, 70)], 74, lambda k, n: RUBY if k % 5 == 2 else GOLD, 38, lambda t: 1.15 - 0.95 * t)
    w.ring(p(-262, 116), W.unit(p(-262, 116) - p(-206, 34)), 98, 32, 20, 18, JADE, fill=0.95)
    w.part = "strap"
    for x in (-150, 150):
        q = p(x, 10)
        top = q + UP * 60
        while np.linalg.norm(top) < 1085:
            top = top + UP * 12
        w.rod([q + UP * (34 if x > 0 else 74), top], 17, 12, 48, RUBY, normal=f, fill=0.95)
    w.part = "notice"
    L = {"O": ("XXX", "X.X", "X.X", "X.X", "XXX"), "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X"), "L": ("X..", "X..", "X..", "X..", "XXX"), "Y": ("X.X", "X.X", ".X.", ".X.", ".X."), "I": ("X",) * 5, "F": ("XXX", "X..", "XX.", "X..", "X..")}
    for r, word in enumerate(("ONLY", "IF")):
        rows = tuple(".".join(L[ch][q] for ch in word) for q in range(5))
        mosaic(w, on_wall(at(-0.26 - 0.22 * r, -math.pi / 2), 1080, UP), rows, 42, {"X": JADE}, thick=20, fill=0.95)


def hall(w):
    """Dry, on the whole."""
    w.part = "flag"
    for a in range(7):
        r = 480.0 + 66 * a
        n = int(round(math.tau * r / 74))
        for k in range(n):
            lo = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(lo) + Z * math.sin(lo)
            w.plate(o * r + UP * FLAG, UP, o, (math.tau * r / n * 0.93, 15, 61), RUBY if a == 6 or (a == 2 and k % 2) else W.BLUE)
    w.part = "root"                                             # of the oak on the top of the hill
    for k in range(9):
        lo = math.tau * k / 9 + 0.2
        pts = []
        for t in np.linspace(0, 1, 9):
            pts.append(at(1.42 - (0.62 + 0.20 * math.sin(k * 2.3)) * t, lo + 0.30 * math.sin(3.4 * t + k)) * (1070 - 90 * t * (1 + math.sin(k * 1.7) * 0.6)))
        limb(w, pts, 36, GOLD if k % 3 == 0 else JADE, 50, lambda t: 1.25 - 1.0 * t)
    w.part = "torch"
    for k in range(6):
        lo = math.tau * (k + 0.5) / 6 + 0.0
        d = at(0.34, lo)
        c = d * 985
        w.rod([c - UP * 104, c], 21, 21, 48, RUBY, normal=d, fill=0.95)
        turned(w, c + UP * 4, UP, [(0, 14), (22, 36), (54, 28), (122, 4)], lambda t, q: GOLD, course=24, pane=23, thick=12)


def robe(d):
    if d[1] < -0.30:
        return RUBY
    if d @ FACE < 0.10:
        return None
    for e in (-1, 1):
        if d @ spot(FACE, e * 0.48, -0.02, 1)[1] > 0.985:
            return RUBY
    return GOLD if d[1] > -0.1 and d @ FACE > 0.45 else None


def build(w):
    king(w)
    beard(w)
    for k in range(10):
        lo = math.pi / 2 + math.tau * (k + 0.5) / 10
        knight(w, lo, k)
    horn(w)
    hall(w)
    wall(w, hole=lambda d: d[1] < -0.62 or d @ W.unit(Z * 0.62 + UP * 0.80 + X * 0.1) > 0.985)
    w.part = "floor"
    floor(w, UP, FLOOR, robe)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and d[1] > -0.2:
            w.sow(d * (FLOOR - 8), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.62, -0.42)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "brow", "crown", "tash", "beard", "sword", "helm", "knight", "horn", "notice", "shield", "slab", "strap", "torch", "root", "flag")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 860 + UP * 420 - X * 300, UP * -30, UP, 108),
    "king": eye(FACE * 960, UP * 60, UP, 88),
    "knights": eye(X * 560 + Z * 420 - UP * 230, X * 640 - Z * 420 - UP * 420, UP, 104),
    "horn": eye(-Z * 460 + UP * 230 + X * 60, -Z * 1000 + UP * 250, UP, 108),
    "one": eye(at(-0.20, math.pi / 2 + math.tau * 2.5 / 10) * 560 + UP * 40, at(-0.50, math.pi / 2 + math.tau * 2.5 / 10) * 900, UP, 84),
    "roof": eye(-X * 560 - UP * 330 + Z * 200, UP * 900 + X * 200, UP, 108),
    "above": eye(UP * 860 + Z * 200, -UP * 200, Z, 104),
}
PARTS = {"nucleus": "Rootball", "membrane": "Moons", "cytoplasm": ("Coronation", "clumps"), "sky": "Clockface"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Firefly", "Charge"), ("Olm", "Space"), ("Harvestman", "Time"))]
HIVES = []
