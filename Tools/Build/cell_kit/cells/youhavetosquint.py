"""A cave with a path and a handrail, and a man with a torch."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "youhavetosquint"
SEED = 3769
NAME = "You Have to Squint"
DESCRIPTION = "Mind your head there, madam. Now if you would all look along my torch. That is the camel. You have to squint. There is the hump, and there is his face. And over there we have got the wedding cake, and nobody has cut it yet, ha ha. He does that one every time. He has done it eleven times today. There is the organ, and that is the three little pigs, and this one here is Queen Victoria from the side. The core is the one that does not look like anything. It has been in here for as long as any of them. It has been a potato, and somebody's uncle, and once a small boy said that it looked like a stone, and they all laughed, and it thought that was the nicest thing that anybody had ever said."
ORIGIN = {
    "maker": "water, chalk, and a man with a torch and a family to feed",
    "today": "if you stand there long enough then it will turn into something",
    "needs": "a show cave with great dripstone shapes that almost look like things, a camel, a tall tiered cake, organ pipes, three pigs, each lit in a colour of its own, a path with a handrail winding by, a line of visitors with their heads all on one side, and a guide with a long beam of light",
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

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


GROUND = -600.0


def stone(w, c, prof, team, up=UP, pane=40):
    """A thing the water made, in rings: prof = [(height, radius)]."""
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        m = max(1, int(round((h1 - h0) / 40)))
        for i in range(m):
            t = (i + 0.5) / m
            r = r0 + (r1 - r0) * t
            w.ring(np.asarray(c, float) + up * (h0 + (h1 - h0) * t), up, r, (h1 - h0) / m * 0.90, 14, max(5, int(math.tau * r / pane)), team(h0 + (h1 - h0) * t) if callable(team) else team)


def camel(w):
    """There is the hump, and there is his face."""
    w.part = "camel"
    p, f, u, s = loose(np.array([-740.0, GROUND, 190.0]), UP, X * 0.70 - Z * 0.71)
    for x in (-100, 96):
        for e in (-1, 1):
            stone(w, p(x, 0, 46 * e), [(0, 40), (40, 24), (170, 22), (200, 34)], GOLD)
    ball(w, p(0, 260), 104, u, GOLD, 40, 14, tall=0.8)
    ball(w, p(-96, 252), 80, u, GOLD, 38, 14)
    ball(w, p(92, 256), 76, u, GOLD, 38, 14)
    stone(w, p(-6, 320), [(0, 70), (60, 48), (120, 12)], GOLD)
    limb(w, [p(140, 262), p(206, 250), p(236, 330), p(232, 410)], 38, GOLD, 38, lambda t: 1.15 - 0.4 * t)
    ball(w, p(246, 430), 42, u, GOLD, 26, 13)
    limb(w, [p(272, 426), p(340, 408)], 27, GOLD, 32, lambda t: 1.1 - 0.2 * t)
    for e in (-1, 1):
        w.plate(p(232, 482, 24 * e), f, u, (18, 12, 40), GOLD)


def cake(w):
    """Nobody has cut it yet, ha ha."""
    w.part = "cake"
    c = np.array([700.0, GROUND, 360.0])
    for j, (h, r) in enumerate(((0, 205), (118, 150), (236, 100), (354, 54))):
        stone(w, c, [(h, r), (h + 92, r)], RUBY if j % 2 == 0 else W.BLUE)
        for q in range(max(6, int(r / 11))):                     # the icing hangs down in points
            a = math.tau * q / max(6, int(r / 11))
            o = X * math.cos(a) + Z * math.sin(a)
            w.rod([c + UP * (h + 104) + o * (r + 14), c + UP * (h + 56 - 18 * (q % 2)) + o * (r + 18)], 24, 15, 48, W.BLUE if j % 2 == 0 else RUBY, normal=o, taper=lambda t: 1.1 - 0.7 * t)
        for q in range(3):
            w.ring(c + UP * (h + 108), UP, r * (0.92 - 0.27 * q), r * 0.25, 13, max(5, int(r / 11)), W.BLUE if j % 2 == 0 else RUBY, face="axis")
    stone(w, c + UP * 462, [(0, 26), (50, 18), (96, 7)], GOLD)


def organ(w):
    """There is the organ."""
    w.part = "organ"
    for k in range(17):
        lo = -math.pi / 2 + 0.088 * (k - 8)
        o = X * math.cos(lo) + Z * math.sin(lo)
        long = 620 - 44 * abs(k - 8)
        c = o * 1000 + UP * GROUND * 0.55
        stone(w, c, [(0, 20), (52, 38), (long, 38)], JADE if k % 2 else W.BLUE)


def pigs(w):
    """And that is the three little pigs."""
    w.part = "pig"
    for k, (x, z) in enumerate(((-300, -780), (-520, -640), (-690, -430))):
        c = np.array([float(x), GROUND, float(z)])
        look = -W.unit(np.array([x, 0, z]))
        p, f, u, s = loose(c, UP, look)
        stone(w, p(0, 0), [(0, 84), (44, 92), (124, 78), (170, 54)], RUBY)
        ball(w, p(10, 212), 58, u, RUBY, 32, 13)
        w.ring(p(76, 204), f, 22, 30, 15, 8, GOLD, face="axis")
        for e in (-1, 1):
            w.rod([p(8, 256, 34 * e), p(22, 306, 44 * e)], 34, 14, 50, RUBY, normal=f, taper=lambda t: 1.1 - 0.8 * t)


def queen(w):
    """Queen Victoria from the side."""
    w.part = "queen"
    p, f, u, s = loose(np.array([770.0, GROUND, -260.0]), UP, Z * 0.8 - X * 0.6)
    stone(w, p(0, 0), [(0, 190), (110, 150), (210, 92), (250, 64), (340, 90), (420, 60)], lambda h: JADE if h < 235 else RUBY)
    ball(w, p(6, 470), 62, u, GOLD, 34, 13)
    stone(w, p(-6, 524), [(0, 40), (46, 46)], GOLD)
    w.rod([p(64, 474), p(92, 462)], 20, 18, 30, GOLD, normal=u)


def drips(w):
    r = np.random.default_rng(10)
    for k, d in enumerate(W.fibonacci(240)):
        if d[1] < 0.34 or d @ Z > 0.76:
            continue
        w.part = "tooth"
        a = d * 1116
        long = r.uniform(90, 330) * (0.45 + 0.6 * d[1])
        limb(w, [a, a - UP * long], 30, (W.BLUE, JADE, W.BLUE, GOLD)[k % 4], 46, lambda t: 1.1 - 0.9 * t)


def path(w):
    """Mind your head there, madam."""
    n = 96
    for k in range(n):
        lo = math.tau * k / n
        R = 640 + 34 * math.sin(4 * lo)
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * R + UP * (GROUND + 24)
        w.part = "path"
        w.plate(c, UP, o, (math.tau * R / n * 0.94, 16, 92), W.BLUE)
        w.part = "handrail"
        if k % 3 == 0:
            w.rod([c + o * 54, c + o * 54 + UP * 78], 11, 11, 39, GOLD, normal=o)
        w.plate(c + o * 54 + UP * 86, UP, np.cross(UP, o), (13, 12, math.tau * (R + 54) / n * 0.94), GOLD)


def party(w):
    """You have to squint."""
    w.part = "people"
    coats = ((RUBY, JADE), (JADE, GOLD), (GOLD, RUBY))
    for k in range(9):
        lo = 1.02 - 0.115 * k if k < 5 else 2.0 + 0.13 * (k - 5)
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * (640 + 34 * math.sin(4 * lo)) + UP * (GROUND + 34)
        side = W.unit(np.cross(UP, o))
        up = W.unit(UP + side * 0.30 * (1 if k % 2 else -1))
        coat, legs = coats[k % 3]
        person(w, c, up, W.unit(o), coat, legs, 1.45 if k != 3 else 0.9, ((0.5, -0.4), (0.5, -0.6)))
    w.part = "guide"                                             # and the man with the torch
    c = np.array([-330.0, GROUND + 34, 590.0])
    aim = W.unit(np.array([-740.0, GROUND + 330, 190.0]) - (c + UP * 130))
    person(w, c, UP, W.unit(np.array([aim[0], 0, aim[2]])), RUBY, W.BLUE, 1.7, ((1.0, 0.4), (0.4, -0.6)))
    w.ring(c + UP * 160, UP, 24, 13, 14, 9, GOLD)
    w.part = "beam"
    for t in range(6):
        w.ring(c + UP * 128 + aim * (96 + 46 * t), aim, 13 + 9 * t, 32, 6, 8 + t, GOLD)


def lump(w):
    """The one that does not look like anything."""
    w.part = "lump"
    r = np.random.default_rng(31)
    for k, (x, y, R) in enumerate(((-0.62, 0.50, 120), (0.55, 0.66, 150), (0.86, -0.12, 105), (-0.90, -0.24, 130), (-0.08, 0.98, 110), (0.30, -0.72, 118))):
        p, o = spot(FACE, x, y, 392)
        ball(w, p, R, o, W.BLUE if k % 2 else JADE, 42, 14, skip=lambda q, o=o: q @ o < 0.30)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.19 * e, 0.12, ((15, W.BLUE, 22), (38, RUBY, 23)), lift=486)
    arc(w, FACE, UP, [(-0.10, -0.14), (0.0, -0.19), (0.12, -0.12)], 19, 16, RUBY, lift=486)


def build(w):
    lump(w)
    party(w)
    camel(w)
    cake(w)
    pigs(w)
    queen(w)
    organ(w)
    path(w)
    drips(w)
    w.part = "ground"
    for ix in range(-11, 12):
        for iz in range(-11, 12):
            c = np.array([ix * 88.0, GROUND - 12 * (1 + math.sin(ix + 2.0 * iz)), iz * 88.0])
            if 520 < np.linalg.norm(c) < 1112:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.62, base=1138, tall=92, wide=104, bump=lambda d: 22 * (math.sin(7 * d[0] + 4 * d[1]) > 0.3))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "lump", "people", "guide", "beam", "camel", "cake", "pig", "queen", "organ", "handrail", "path", "tooth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Columns", "cytoplasm": ("Blurryphotograph", "layers"), "sky": "Bonfires"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
