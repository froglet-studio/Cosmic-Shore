"""The inside of a jam jar, at a picnic, with the lid on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, mosaic, on_wall, stare, turned

KEY = "onlystrawberry"
SEED = 1279
NAME = "It Was Only Strawberry"
DESCRIPTION = "The inside of a jam jar, at a picnic, with the lid on. The core is a wasp. He has been in a great many jars, and his rule is to look at the lid on the way in, and he did, and it was off. It is on now. There are seven holes in it, done with a fork by somebody kind. There is a spoon, which is no help. The label is on the outside, so that in here it says something foreign. There is a face at the glass, with an eye on it as big as a pond, and it has been there for some time. He would sting it, but it is on the other side. What he would like to make clear is that it was only strawberry. He does not even care for strawberry."
ORIGIN = {
    "maker": "a picnic, and a boy with a fork",
    "today": "a cell takes things in at its wall and does not always let them out",
    "needs": "glass to see through, a lid with holes in to leave by, and a very large eye",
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
LABEL = ('R...R..RRR..RRR..', 'RR.RR.R...R..R...', 'R.R.R.RRRRR..R...', 'R...R.R...R..R..R', 'R...R.R...R...RR.')
PEER = W.unit(X * 0.80 + Z * 0.55 + UP * 0.10)                    # the face at the glass
HOLES = [(0.0, 0.0)] + [(250 * math.cos(math.tau * k / 6), 250 * math.sin(math.tau * k / 6)) for k in range(6)]


def wasp(w):
    """He looked at the lid on the way in."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.16, [(22, RUBY, 36), (62, W.BLUE, 36), (100, W.BLUE, 32), (134, RUBY, 28)], lid=0.22, colour=RUBY)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.26, -0.36), (0.0, -0.26), (0.26, -0.36)], 30, 30, RUBY, lift=498)
    for e in (-1, 1):
        limb(w, [spot(FACE, 0.20 * e, -0.48, 480)[0], spot(FACE, 0.17 * e, -0.58, 580)[0], spot(FACE, 0.03 * e, -0.58, 610)[0]], 30, RUBY, 34, lambda t: 1.1 - 0.6 * t)
    w.part = "feeler"
    for e in (-1, 1):
        a = spot(FACE, 0.20 * e, 0.72, 480)[0]
        limb(w, [a, a + UP * 190 + side * e * 60 + FACE * 90, a + UP * 250 + side * e * 220 + FACE * 190], 24, lambda k, n: RUBY if k % 2 else GOLD, 38)
        ball(w, a + UP * 256 + side * e * 250 + FACE * 200, 36, UP, RUBY, 22, 13)
    w.part = "wing"
    for e in (-1, 1):
        for up, long, wide in ((0.52, 560, 130), (-0.05, 420, 100)):
            root = side * e * 470 - FACE * 170 + UP * (120 + 160 * up)
            go = W.unit(side * e * 0.55 + UP * up - FACE * 0.72)
            n = W.unit(np.cross(go, np.cross(UP, go)) * 0.5 + side * e * 0.6)
            n = W.unit(n - go * float(n @ go))
            v = np.cross(n, go)
            for a in range(int(long / 62)):
                t = (a + 0.5) / int(long / 62)
                b = wide * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.7
                for j in (-1, 0, 1):
                    q = root + go * long * t + v * j * b * 0.68
                    if 430 < np.linalg.norm(q) < 1080:
                        w.plate(q, n, go, (b * 0.62, 10, 56), JADE)
    w.part = "leg"
    for e in (-1, 1):
        for k in range(3):
            a = W.unit(side * e * 0.8 - UP * 0.65 + FACE * (0.5 - 0.5 * k)) * 480
            limb(w, [a, a * 1.32 + UP * 60, a * 1.42 - UP * 190 + FACE * 30], 21, lambda i, n: GOLD if i % 3 else RUBY, 40, lambda t: 1.15 - 0.55 * t)


def jar(w):
    w.part = "lid"
    y = 760
    for r in range(7):
        rad = 40 + 105 * r
        many = max(5, int(round(math.tau * rad / 74)))
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            q = np.array((rad * math.cos(g), y + 26 - 0.00009 * rad * rad, rad * math.sin(g)))
            if any(math.hypot(q[0] - a, q[2] - b) < 74 for a, b in HOLES):
                continue
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(q, UP, o, (math.tau * rad / many * 0.94, 16, 98), GOLD)
    for a, b in HOLES:                                          # done with a fork
        c = X * a + Z * b + UP * (y + 6)
        for k in range(7):
            g = math.tau * k / 7
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(c + o * 74 - UP * 22, W.unit(o + UP * 0.4), W.unit(UP - o * 0.4), (50, 11, 58), RUBY)
    w.part = "thread"
    for a in range(3):                                          # it screws
        pts = [X * 765 * math.cos(t) + Z * 765 * math.sin(t) + UP * (700 - 74 * a - 46 * t / math.tau) for t in np.linspace(0, math.tau, 56)]
        w.rod(pts, 30, 30, 78, W.BLUE, normal=lambda q: W.unit(q * np.array([1, 0, 1])), fill=0.94)
    w.part = "glass"
    prof = np.array([(500, 775), (420, 860), (300, 930), (-560, 930), (-660, 860), (-700, 700)], float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
    for a in range(18):
        s0 = walk[-1] * (a + 0.5) / 18
        h, r = (float(np.interp(s0, walk, prof[:, j])) for j in (0, 1))
        for k in range(40):
            g = math.tau * (k + 0.5) / 40
            o = X * math.cos(g) + Z * math.sin(g)
            q = o * r + UP * h
            d = W.unit(q)
            if d @ PEER > 0.905 or k % 5 == 4:                  # clean there. It has been breathed on
                continue
            w.plate(q, o, UP, (math.tau * r / 40 * 0.88, 9, walk[-1] / 18 * 0.86), W.BLUE)
    w.part = "label"
    m = W.unit(-X * 0.85 + Z * 0.52)
    v = np.cross(UP, m)
    for y0, row in enumerate(LABEL):
        for x0, ch in enumerate(row):
            z = (x0 - (len(row) - 1) / 2) * 42
            g = z / 905
            o = m * math.cos(g) + v * math.sin(g)
            w.plate(o * 905 + UP * (84 - 42 * y0), o, UP, (39, 14, 39), RUBY if ch == "R" else GOLD)
    w.part = "jam"
    for k, (r, team) in enumerate(((690, RUBY), (610, RUBY), (520, RUBY), (425, RUBY), (325, RUBY), (220, RUBY))):
        many = int(round(math.tau * r / 92))
        for j in range(many):
            g = math.tau * (j + 0.5 * (k % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r - UP * (690 - 22 * math.sin(3 * g + k)), UP, o, (math.tau * r / many * 0.93, 24, 86), team)
    for k in range(7):                                          # whole fruit. It said so on the front
        g = math.tau * k * 0.5698 + 0.4
        c = (X * math.cos(g) + Z * math.sin(g)) * (430 + 190 * ((k * 0.7549) % 1)) - UP * 610
        turned(w, c - UP * 70, UP, [(0, 8), (22, 44), (70, 74), (112, 66), (128, 26)], lambda t, f: RUBY, course=27, pane=32, thick=13)
        for j in range(5):
            o = X * math.cos(math.tau * j / 5) + Z * math.sin(math.tau * j / 5)
            w.plate(c + UP * 64 + o * 34, W.unit(UP + o * 0.4), o, (22, 10, 50), JADE)
    w.part = "spoon"                                            # no help
    a, b = -X * 330 - UP * 560 + Z * 560, -X * 560 + UP * 560 + Z * 470
    w.rod([a + (b - a) * t for t in np.linspace(0.22, 1, 9)], 44, 18, 92, W.BLUE, normal=lambda q: W.unit(q * np.array([1, 0, 1])), fill=0.95)
    go = W.unit(b - a)
    n = W.unit(W.unit(a * np.array([1, 0, 1])) - go * float(W.unit(a * np.array([1, 0, 1])) @ go))
    s = np.cross(n, go)
    for i in range(-2, 3):
        for j in range(-3, 4):
            if (i / 2.4) ** 2 + (j / 3.4) ** 2 < 1:
                w.plate(a + go * (90 + 46 * j) + s * 42 * i - n * 7 * (6 - i * i), W.unit(n + s * 0.2 * i), go, (39, 14, 43), W.BLUE)


def peer(w):
    """Somebody kind."""
    w.part = "boy"
    place = on_wall(PEER, 1120, UP)
    for r, team, wide in ((40, RUBY, 74), (104, JADE, 50), (156, W.BLUE, 48), (206, W.BLUE, 46), (252, GOLD, 40)):
        many = max(6, int(round(math.tau * r / 54)))
        for k in range(many):
            g = math.tau * (k + 0.5) / many
            q, n, _ = place(r * math.cos(g), r * math.sin(g) * 0.86)
            q2, _, _ = place((r + 9) * math.cos(g), (r + 9) * math.sin(g) * 0.86)
            w.plate(q, n, q2 - q, (math.tau * r / many * 0.90, 18, wide), team)
    for k in range(-4, 5):                                      # an eyebrow, going up
        q, n, u = place(50 * k, 330 - 4 * k * k)
        w.plate(q, n, u, (47, 22, 44), RUBY)
    for k in range(-7, 8):
        for j in range(3):
            q, n, u = place(54 * k * (1 - 0.04 * j), -300 - 52 * j - 0.8 * k * k)
            if np.linalg.norm(q) < 1170:
                w.plate(q, n, u, (50, 18, 48), GOLD if (k * 5 + j * 3) % 7 else RUBY)      # jam, probably


def build(w):
    wasp(w)
    jar(w)
    peer(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE >= 0 and int((d[1] + 1) * 5.4) % 2 == 0 else (JADE if d @ FACE < 0 else RUBY))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        o = at(0, math.tau * (k + 0.25) / 18)
        w.sow(o * 900 + UP * (-420 if k % 2 else 240), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "feeler", "leg", "wing", "spoon", "label", "boy", "lid", "thread", "jam", "glass")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 880 - X * 60 + UP * 60, UP * 0, UP, 120),
    "wasp": eye(FACE * 850 + X * 40, UP * 40, UP, 106),
    "boy": eye(-X * 130 + Z * 830 + UP * 30, PEER * 1100, UP, 78),
    "label": eye(X * 150 + Z * 830, -X * 800 + Z * 490, UP, 78),
    "lid": eye(-UP * 160 + Z * 780, UP * 760 + Z * 100, UP, 104),
    "back": eye(-Z * 840 - X * 100 + UP * 120, -UP * 40, UP, 118),
}
PARTS = {"nucleus": "Husk", "membrane": "Snails", "cytoplasm": ("Glowflies", "clumps"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Horsefly", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
