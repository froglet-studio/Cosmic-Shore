"""The cave where nightmares go to school, on the day of the practical."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "boocomma"
SEED = 1979
NAME = "Boo, If That Is All Right"
DESCRIPTION = "You have to be frightening in three ways to pass. There is a noise, and there is a shape, and then there is one of your own. The big ones have all done theirs. There was one that was teeth. There was one that was only a door, a bit open, and two of the examiners had to go and sit down. The core is the last to go. It has got horns, and it has been told that they are coming along nicely. It has done its noise and somebody clapped. It did the shape, and it was a bunny, but it was a dark one. Now it has to do one of its own. It has thought about it for weeks. It takes a breath. It says, what if you had a party, and you waited, and it got to four o'clock, and nobody came. It has gone completely quiet at the back. The one that is teeth is crying."
ORIGIN = {
    "maker": "a school, three examiners, and a very small voice",
    "today": "what is frightening is not always what has the teeth",
    "needs": "a small horned nightmare in the middle with a crowd of shadows, teeth, eyes and a door ajar on the benches round it",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def last(w):
    """It takes a breath."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.08, ((30, JADE, 54), (78, W.BLUE, 36), (106, GOLD, 22)))
        limb(w, [dirn(0.12 * e, 0.54) * 490, dirn(0.32 * e, 0.46) * 494, dirn(0.52 * e, 0.32) * 486], 15, GOLD, 38)
        limb(w, [dirn(0.44 * e, 0.90) * 440, dirn(0.60 * e, 0.98) * 540, dirn(0.62 * e, 1.14) * 620, dirn(0.44 * e, 1.24) * 670], 46, lambda k, n: GOLD if k % 2 else JADE, 38, lambda t: 1.15 - 0.85 * t)   # coming along nicely
        for i in range(3):
            w.plate(dirn((0.48 + 0.10 * i) * e, -0.22) * 480, dirn(0.55 * e, -0.22), W.unit(UP + s * 0.4 * e), (14, 18, 44), JADE)
        limb(w, [dirn(0.86 * e, -0.30) * 460, dirn(0.72 * e, -0.44) * 560, dirn(0.24 * e, -0.50) * 590], 32, RUBY, 38)
        ball(w, dirn(0.20 * e, -0.50) * 594, 40, UP, RUBY, 25, 11)
    w.ring(dirn(0, -0.24) * 484, dirn(0, -0.24), 26, 26, 20, 9, JADE, fill=0.93)
    w.plate(dirn(0.10, -0.17) * 498, dirn(0.10, -0.17), UP, (18, 14, 30), W.BLUE)                  # one tooth
    w.part = "tail"
    P = [-Z * 450 - UP * 200, -Z * 580 - UP * 260, -Z * 680 - UP * 160 + X * 60, -Z * 700 + UP * 10 + X * 120]
    limb(w, P, 24, RUBY, 36, lambda t: 1.2 - 0.6 * t)
    w.plate(P[-1] + UP * 50, Z, UP, (90, 18, 60), GOLD)
    w.plate(P[-1] + UP * 100, Z, UP, (44, 18, 46), GOLD)


def bench(w, la, lo, wide, r):
    w.part = "bench"
    y = math.sin(la) * r
    q = math.cos(la) * r
    n = max(3, int(wide * q / 74))
    for i in range(n):
        o = at(0, lo + wide * ((i + 0.5) / n - 0.5))
        for j in (0, 1):
            w.plate(o * (q - 34 + 74 * j) + UP * y, UP, np.cross(UP, o), (70, 24, wide * q / n * 0.94), W.BLUE)


def big_ones(w):
    """The big ones have all done theirs."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return loose(c, UP, W.unit(-c + UP * c[1] + Z * 420))
    w.part = "teeth"                                            # and it is crying
    p, f, u, s = spot(0.0, 0.50, 870)
    for e in (-1, 1):
        for i in range(11):
            g = math.pi * (i + 0.5) / 11
            c = p(20 * math.sin(g), e * (28 + 84 * math.sin(g)), 176 * math.cos(g))
            n = W.unit(f + s * math.cos(g) * 0.3)
            w.plate(c + u * e * 22, n, W.unit(s * math.sin(g) - u * e * math.cos(g) * 0.5), (40, 34, 50), RUBY)
            w.plate(c - u * e * 18, n, u, (32, 18, 42), W.BLUE)
            w.plate(c - u * e * 50, n, u, (17, 16, 24), W.BLUE)
    for e in (-1, 1):
        ball(w, p(10, 176, 70 * e), 40, UP, RUBY, 24, 10)
        w.ring(p(50, 180, 70 * e), f, 12, 17, 9, 7, GOLD, fill=0.93)
        for j in range(3):
            w.plate(p(56, 126 - 44 * j, 84 * e), f, u, (14, 10, 27), JADE)
    bench(w, -0.20, 0.50, 0.46, 900)
    w.part = "door"                                             # only a door, a bit open
    p, f, u, s = spot(0.02, 2.66, 880)
    for e in (-1, 1):
        for j in range(6):
            w.plate(p(0, 58 * j - 140, 98 * e), f, u, (32, 34, 55), GOLD)
    for j in range(5):
        w.plate(p(0, 200, 50 * (j - 2)), f, s, (32, 34, 47), GOLD)
    go = W.unit(-s * 0.72 + f * 0.70)
    for i in range(4):
        for j in range(6):
            w.plate(p(4, 57 * j - 144, 80) + go * (22 + 42 * i), W.unit(np.cross(go, u)), u, (39, 16, 53), JADE)
    ball(w, p(4, -10, 80) + go * 150 + np.cross(go, u) * -20, 13, UP, GOLD, 12, 8)
    for y, z in ((90, -40), (20, -10), (-50, -46)):             # there are things in there
        for e in (-1, 1):
            w.plate(p(-30, y, z + 17 * e), f, W.unit(u + s * 0.5 * e), (13, 9, 24), RUBY)
    bench(w, -0.20, 2.66, 0.40, 900)
    w.part = "eyes"                                             # a great many eyes
    p, f, u, s = spot(-0.44, 1.02, 880)
    ball(w, p(0, 0), 100, UP, JADE, 38, 13)
    for i, d in enumerate(W.fibonacci(22)):
        if d @ f < -0.1:
            continue
        r = 13 + 13 * abs(math.sin(i * 1.9))
        ball(w, p(0, 0) + d * 114, r, d, W.BLUE, 13, 7)
        w.plate(p(0, 0) + d * (120 + r), d, UP, (r * 0.7, 8, r * 0.7), RUBY)
    w.part = "stairs"                                           # the one where there is a stair too many
    p, f, u, s = spot(-0.46, 2.12, 890)
    for i in range(6):
        for z in (-1, 0, 1):
            w.plate(p(70 - 42 * i, -90 + 38 * i, 58 * z), u, s, (42, 18, 55), RUBY)
            w.plate(p(92 - 42 * i, -110 + 38 * i, 58 * z), f, s, (32, 12, 55), GOLD)
    w.part = "long"                                             # something with long arms
    for lo, team in ((3.55, JADE), (4.71, RUBY), (5.90, GOLD)):
        p, f, u, s = spot(0.06, lo, 900)
        limb(w, [p(0, -200), p(0, -60), p(0, 90), p(10, 170)], 52, team, 42, lambda t: 1.35 - 0.7 * t)
        ball(w, p(16, 214), 54, UP, team, 30, 11)
        for e in (-1, 1):
            w.ring(p(66, 224, 23 * e), f, 11, 18, 10, 7, GOLD if team != GOLD else JADE, fill=0.93)
            limb(w, [p(4, 130, 40 * e), p(20, 90, 140 * e), p(60, -20, 190 * e), p(96, -130, 170 * e)], 15, team, 34)
            for j in (-1, 0, 1):
                limb(w, [p(96, -130, 170 * e), p(112, -190, (170 + 24 * j) * e)], 7, team, 26)
        for j in range(5):
            w.plate(p(66, 180, 14 * (j - 2)), f, UP, (11, 9, 21), W.BLUE)
        bench(w, -0.26, lo, 0.40, 930)
    w.part = "sheet"                                            # and a row of small ones, for the experience
    for i in range(17):
        lo = math.pi / 2 + math.tau * (i + 0.5) / 17
        if abs(math.sin((lo - math.pi / 2) / 2)) < 0.12:
            continue
        p, f, u, s = spot(0.46, lo, 960)
        team = (JADE, GOLD, RUBY)[i % 3]
        turned(w, p(0, -62), UP, [(0, 62), (50, 46), (92, 38), (120, 6)], lambda t, q, team=team: team, course=29, pane=32, thick=9)
        for e in (-1, 1):
            w.plate(p(50, 18, 15 * e), f, UP, (13, 9, 22), RUBY if team != RUBY else GOLD)
        w.plate(p(54, -10), f, UP, (18, 9, 14), RUBY if team != RUBY else GOLD)
        bench(w, 0.40, lo, 0.32, 975)


def examiners(w):
    """Two of them had to go and sit down."""
    w.part = "desk"
    for i in range(3):
        c = UP * -640 + Z * 430 + X * (230 * i - 230)
        box(w, c, X, UP, Z, (190, 90, 90), GOLD)
        w.part = "card"
        w.plate(c + UP * 78 + Z * 20, W.unit(Z + UP * 0.2), UP, (74, 10, 66), W.BLUE)
        w.plate(c + UP * 78 + Z * 30, W.unit(Z + UP * 0.2), UP, (14 if i != 1 else 40, 8, 44), RUBY)
        w.part = "desk"


def build(w):
    last(w)
    big_ones(w)
    examiners(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if abs(d[1]) < 0.62 else JADE if d[1] < 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tail", "teeth", "door", "eyes", "stairs", "long", "sheet", "desk", "card", "bench", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "teeth": eye(at(0.0, 1.20) * 900, at(-0.10, 0.60) * 880, UP, 92),
    "door": eye(at(0.0, 1.94) * 900, at(-0.10, 2.54) * 880, UP, 92),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Paperdolls", "cytoplasm": ("Haunting", "clumps"), "sky": "Overhang"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Draco", "element": "Mass", "count": 2},
]
HIVES = []
