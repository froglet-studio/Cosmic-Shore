"""Twenty-four caves as big as cathedrals, dug by hand, that nobody ever mentioned."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, angle, line

KEY = "wroteitdown"
SEED = 3011
NAME = "Nobody Wrote It Down"
DESCRIPTION = "There was a pond in the village, and it had no bottom, everybody knew that. Then a man bought a pump. He pumped for seventeen days. It was not a pond. It was a hall, with four great pillars, and a stair going down into it, and the whole of the wall was covered in lines. They are all the same. They go this way for a bit, and then there is a row that goes that way, and there is not a hand's breadth anywhere that they left plain. A thousand people must have dug it, for years. It is a million cartloads. And nobody has said so. There are some very good books from that time, and they tell you what the emperor had for lunch, and there is not one word. There is a horse, and a fish, and a bird, high up on the one side. That is all that they said about it."
ORIGIN = {
    "maker": "a thousand people with a chisel each, who did not think that anybody would ask",
    "today": "the biggest things that people do are sometimes the ones that they forget to tell you",
    "needs": "a square hall cut deep into rock with every bit of its walls in slanting lines, this way and then that way, four pillars shaped like a fish's tail, a stair in the corner, and a horse, a fish and a bird",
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

FACE = W.unit(Z + UP * 0.06)


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

HORSE = ("......RR.....", "....RRRRR....", "...RR.RR.....", "R..RRRR......", "RRRRRRRRRR...", ".RRRRRRRRRRR.", ".RRRRRRRRR.R.", ".RR.....RR..R", "RR.......RR..", "R.........R..")
FISH = ("..JJJJJ....J", ".JJJJJJJJ.JJ", "JJ.JJ.JJJJJ.", "JJJJJ.JJJJJ.", ".JJJJJJJJ.JJ", "..JJJJJ....J")
BIRD = ("GGG......GGG", ".GGGG..GGGG.", "..GGGGGGGG..", "....GGGG....", ".GGGGGG.....", "GG.GGGG.....", "....GGG.....", "...G.G......")
PIECES = [(HORSE, -1.12, 0.50, 0.052), (FISH, 1.16, 0.56, 0.052), (BIRD, 1.30, -0.12, 0.050)]


def carved(d):
    """High up on the one side."""
    for rows, x, y, px in PIECES:
        c = W.unit(seen(x, y, 1040, zoom=0.72)[0])
        if angle(d, c) < 0.30:
            return True
    return False


def lines(w):
    """This way for a bit, and then that way."""
    w.part = "line"
    rows = 36
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * 1090 / 37)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.80 or carved(d):
                continue
            east = W.unit(np.cross(UP, d)) if abs(d[1]) < 0.999 else X
            north = np.cross(d, east)
            lean = 0.62 if a % 2 else -0.62
            block = int(math.floor(math.atan2(d[2], d[0]) / math.tau * 14)) * 5 + a // 6
            team = (W.BLUE, W.BLUE, GOLD, W.BLUE, RUBY, W.BLUE, W.BLUE, JADE)[block % 8] if a % 6 not in (0,) else W.BLUE
            w.plate(d * (1112 - 14 * (a % 2)), d, W.unit(north * math.cos(lean) + east * math.sin(lean)), (15, 20, 100), team)


def tails(w):
    """Four great pillars."""
    w.part = "tail pillar"
    for x, z, turn in ((620, 60, 0.4), (-620, 60, math.pi - 0.4), (560, -640, 1.1), (-560, -640, math.pi - 1.1)):
        end = math.sqrt(1090 ** 2 - x * x - z * z)
        nose = X * math.cos(turn) - Z * math.sin(turn)          # round at the one side, and coming to an edge at the other
        s = np.cross(UP, nose)
        outline = [nose * 60 * math.cos(b) + s * 62 * math.sin(b) for b in np.linspace(-1.5, 1.5, 6)]
        tip = -nose * 150
        shape = [tip] + [tip + (outline[0] - tip) * 0.5] + outline + [tip + (outline[-1] - tip) * 0.5]
        n = int(2 * end / 52)
        for j in range(n):
            y = -end + 52 * (j + 0.5)
            wide = 1 + 0.55 * abs(y / end) ** 3
            for i in range(len(shape)):
                p, q = shape[i] * wide, shape[(i + 1) % len(shape)] * wide
                m = (p + q) / 2
                go = W.unit(q - p)
                o = W.unit(np.cross(go, UP))
                o = o if o @ m > 0 else -o
                long = np.linalg.norm(q - p)
                for t in np.linspace(-0.5, 0.5, max(1, int(long / 24)) * 2 + 1)[1::2]:
                    w.plate(np.array([x, y, z]) + m + go * long * t, o, W.unit(UP + go * (0.55 if j % 2 else -0.55)), (13, 14, 54), (RUBY, GOLD, W.BLUE)[(j // 3) % 3])


def stair(w):
    """Going down into it."""
    w.part = "stair"
    for k in range(34):
        f = 2.35 + 0.052 * k
        y = 600 - 33 * k
        r = math.sqrt(1035 ** 2 - y * y)
        o = Z * math.cos(f) + X * math.sin(f)
        w.plate(o * (r - 60) + UP * y, UP, o, (56, 18, 130), JADE)
    w.part = "digger"
    for k in (5, 12, 19, 26):
        f = 2.35 + 0.052 * k
        y = 600 - 33 * k
        r = math.sqrt(1035 ** 2 - y * y)
        o = Z * math.cos(f) + X * math.sin(f)
        person(w, o * (r - 70) + UP * (y + 12), UP, np.cross(o, UP), GOLD, arms=((0.8, 1.0), (0.8, 1.0)))


def pictures(w):
    for rows, x, y, px in PIECES:
        w.part = "carving"
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != ".":
                    p, one, right, up, look = seen(x + (i - (len(row) - 1) / 2) * px, y + ((len(rows) - 1) / 2 - j) * px, 1030, zoom=0.72)
                    w.plate(p, look, W.unit(up), (px * 0.94 * one * np.linalg.norm(right), 26, px * 0.94 * one * np.linalg.norm(up)), TEAM[c])


def build(w):
    pictures(w)
    tails(w)
    stair(w)
    lines(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: (JADE, GOLD, RUBY)[(int((math.asin(np.clip(d[1], -1, 1)) + 2) * 7) + int((math.atan2(d[2], d[0]) + 4) * 3)) % 3] if int((math.asin(np.clip(d[1], -1, 1)) + 2) * 14) % 2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        d = at((0.4, -0.4)[k % 2], math.tau * (k + 0.25) / 24)
        if d @ Z < 0.72:
            w.sow(d * 1070, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "carving", "digger", "stair", "tail pillar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Script", "cytoplasm": ("Grain", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Koi", "element": "Time", "count": 2},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Crane", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
