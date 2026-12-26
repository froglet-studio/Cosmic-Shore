"""A tall cave full of swiftlets, and the ladders that people climb to the nests."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "mindthebird"
SEED = 1733
NAME = "The Ladders Are Older Than He Is"
DESCRIPTION = "The birds here build with spit, which is all they have, and they build on the roof, which is as far away as they can get. It is not far enough. There is soup in it. So for five hundred years there have been ladders. They are made of cane and bamboo, and they go up into the dark further than a light goes, and they sway. The core is an egg. It is in the last nest, the one that everybody leaves, so that there will be birds next year. That is the rule, and it is older than the ladders. The man on the long one is seventy. His father took him up when he was nine, and he did not look down. He has not looked down yet. The birds click as they fly, to find out where the walls are. They click round him very politely."
ORIGIN = {
    "maker": "cane, nerve, and a rule about the last one",
    "today": "enough of a thing is left behind each time for there to be a next time",
    "needs": "long swaying ladders from floor to roof, small cup nests by the hundred, and one great nest in the middle",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def ladder(w, foot, top, bend, team, wide=58, k=0):
    """It goes up further than a light goes, and it sways."""
    foot, top = np.asarray(foot, float), np.asarray(top, float)
    side = W.unit(np.cross(top - foot, W.unit(foot + top - UP * (foot + top)[1]) if abs((foot + top)[0]) + abs((foot + top)[2]) > 1 else X))
    P = W.resample([foot + (top - foot) * t + bend * math.sin(math.pi * t) + side * 34 * math.sin(t * 9 + k) for t in np.linspace(0, 1, 26)], 50)
    w.part = "ladder"
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q, go = (a + b) / 2, W.unit(b - a)
        s = W.unit(side - go * float(side @ go))
        n = np.cross(go, s)
        for e in (-1, 1):
            w.plate(q + s * wide * e, n, go, (17, 17, 47), team)
        w.plate(q, n, s, (15, 15, 2 * wide - 24), W.BLUE if i % 5 else team)
    return P, side


def ladders(w):
    spots = ((0.62, 780, 0.30, GOLD), (2.45, 760, -0.25, GOLD), (3.30, 820, 0.35, JADE), (3.95, 740, -0.30, GOLD), (4.71, 800, 0.20, RUBY), (5.40, 750, 0.35, GOLD), (6.05, 820, -0.30, JADE), (1.05, 900, 0.10, RUBY), (2.10, 900, -0.10, JADE))
    for k, (lo, r, lean, team) in enumerate(spots):
        d = at(0, lo)
        foot = d * (r * 0.70) - UP * 830
        q = at(0, lo + lean)
        top = q * (r * 0.62) + UP * 850
        P, s = ladder(w, foot, top, d * (330 - 0.06 * r), team, 58, k)
        if k in (0, 1, 3, 5):                                   # and somebody on it
            i = int(len(P) * (0.56, 0.42, 0.70, 0.60)[k // 2 + (k == 1) * 0 + (k > 2) * 0 if k != 1 else 1])
            a = P[i]
            o = W.unit(a - UP * a[1])
            w.part = "climber"
            somebody(w, a - o * 58, o + UP * 0.2, (RUBY, JADE, GOLD, JADE)[k % 4], 1.45, (1.0, 0.7), RUBY if k % 4 else JADE)
            b = a - o * 150 - UP * 40
            turned(w, b, UP, [(0, 26), (52, 44)], lambda t, f: GOLD, course=26, pane=24, thick=10)
    w.part = "rail"                                             # poles across, to tie them to
    for y, r in ((430, 800), (-430, 800)):
        n = 40
        for i in range(n):
            g = math.tau * i / n
            g2 = math.tau * (i + 1) / n
            a, b = at(0, g) * (r + 50 * math.sin(3 * g)), at(0, g2) * (r + 50 * math.sin(3 * g2))
            w.plate((a + b) / 2 + UP * y, UP, W.unit(b - a), (30, 24, float(np.linalg.norm(b - a)) * 0.93), RUBY)


def nests(w):
    """As far away as they can get."""
    w.part = "nest"
    k = 0
    for n, d in enumerate(W.fibonacci(420)):
        if d[1] < 0.16 or d[1] > 0.93:
            continue
        clump = math.sin(5 * math.atan2(d[2], d[0]) + 3 * d[1]) + math.sin(9 * d[1])
        if clump < 0.15:
            continue
        o = W.unit(-d + UP * 0.0)
        c = d * 1072
        t = np.cross(UP, d)
        t = W.unit(t)
        v = np.cross(d, t)
        team = (JADE, RUBY, JADE, GOLD)[int(2.2 + 1.9 * math.sin(3 * math.atan2(d[2], d[0]))) % 4]
        for i in range(5):                                      # half a cup, stuck to the wall
            g = math.pi * (i + 0.5) / 5
            q = t * math.cos(g) + o * math.sin(g)
            w.plate(c + q * 34 - v * 8, W.unit(q - UP * 0.35), UP, (22, 12, 30), team)
        w.plate(c + o * 13 - v * 24, UP, o, (34, 12, 34), team)
        if k % 3 == 0:
            ball(w, c + o * 16 + v * 6, 11, UP, W.BLUE, 11, 8)
        k += 1


def birds(w):
    """They click round him very politely."""
    w.part = "bird"
    for k in range(64):
        t = k / 64
        g = math.tau * 2.6 * t
        c = at(0.52 * math.sin(g * 1.7), g + 0.4) * (690 + 110 * math.sin(g * 2.3)) + UP * 90
        c2 = at(0.52 * math.sin(g * 1.7 + 0.03), g + 0.42) * (690 + 110 * math.sin(g * 2.3 + 0.05)) + UP * 90
        if c[2] > 560 and abs(c[0]) < 330:
            continue
        f = W.unit(c2 - c)
        s = W.unit(np.cross(UP, f))
        u = np.cross(f, s)
        flap = 0.55 * math.sin(k * 2.1)
        w.plate(c, u, f, (15, 15, 46), RUBY)
        for e in (-1, 1):                                       # a bow, with nothing on the string
            w.plate(c + s * 26 * e + u * 26 * flap * 0.5, W.unit(u - s * e * flap), W.unit(s * e - f * 0.25), (22, 9, 40), RUBY)
            w.plate(c + s * 60 * e + u * 48 * flap * 0.6 - f * 18, W.unit(u - s * e * flap), W.unit(s * e - f * 0.9), (15, 9, 42), RUBY)


def egg(w):
    """The one that everybody leaves."""
    w.part = "cup"
    for j in range(6):
        t = j / 5
        r = 470 + 110 * t
        y = -300 + 200 * t
        n = int(math.tau * r / 74)
        for k in range(n):
            g = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            a = np.cross(UP, o)
            q = o * (r + 12 * math.sin(k * 2.7 + j)) + UP * (y + 12 * math.cos(k * 1.9))
            if float(np.linalg.norm(q)) < 500:
                q = W.unit(q) * 500
            w.plate(q, W.unit(o - UP * 0.6 + a * 0.2 * math.sin(k)), W.unit(a + UP * 0.30 * math.sin(k * 1.7 + j * 2)), (34, 24, 96), GOLD if (k + j) % 4 else JADE)
    w.part = "speck"
    for k, d in enumerate(W.fibonacci(70)):
        if d[1] > -0.15 and (k * 7) % 3 != 1:
            t = W.tangent_pair(d)[0]
            w.plate(d * 466, d, t, (30 + 16 * (k % 3), 16, 26 + 12 * (k % 2)), RUBY)


def build(w):
    egg(w)
    ladders(w)
    nests(w)
    birds(w)
    rock(w, lambda d: d @ W.unit(UP * 0.88 - Z * 0.36 + X * 0.30) > 0.965, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d[1] > -0.45 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.20, -0.66)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "climber", "cup", "speck", "ladder", "bird", "nest", "rail", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 20, UP * 60, UP, 124),
    "climber": eye(-X * 100 + Z * 860 + UP * 60, at(0.02, 0.66) * 780, UP, 96),
    "nests": eye(Z * 600 - X * 460 + UP * 20, UP * 700 - X * 700 - Z * 300, UP, 104),
    "up": eye(Z * 700 - X * 260 - UP * 520, UP * 900, UP, 112),
    "back": eye(X * 700 - Z * 100 + UP * 60, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Cone", "membrane": "Strata", "cytoplasm": ("Feather", "clumps"), "sky": "Neighbour"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
