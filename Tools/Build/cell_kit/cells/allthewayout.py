"""The tight bit, about two hours in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "allthewayout"
SEED = 3863
NAME = "Now Breathe All the Way Out"
DESCRIPTION = "There is a big room on the other side. Everybody says so. There is a floor in it like glass, and a pillar, and nobody has been there except for nine people and a dog. But first there is this. You lie down, and you put one arm in front of you and one arm behind. You turn your head to the side, because it does not go through the front way. You push with your toes. You go in as far as your chest, and then you stop, and your chest will not. And somebody behind you says, very calmly, now breathe all the way out. So you do. And you are about an inch thinner than you were, and you go through. The core is the rock that sticks down in the middle. It has been told that it is in the way. It has been breathing in for a million years, trying to help."
ORIGIN = {
    "maker": "water, a crack, and somebody who said it goes",
    "today": "if you let all of your breath go then you can get into the next room",
    "needs": "long flat shelves of rock one over another with only a narrow gap between, people in helmets lying flat in every gap in a line, with an arm out in front and a beam of light, boots sticking out of a hole, a rope, and one room at the back with a shining floor and a pillar",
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


GAPS = (-520.0, -300.0, -80.0, 140.0, 360.0, 580.0)


def top_of(y, lo):
    return y + 22 * math.sin(3 * lo + 0.01 * y) + 12 * math.sin(7 * lo)


def shelves(w):
    """You turn your head to the side."""
    w.part = "bed_"
    for j, y in enumerate(GAPS):
        for R in (690.0, 785.0, 880.0, 975.0):
            if R * R + y * y > 1085 ** 2:
                continue
            n = int(math.tau * R / 100)
            for k in range(n):
                lo = math.tau * (k + 0.5 * (int(R) % 2)) / n
                o = X * math.cos(lo) + Z * math.sin(lo)
                c = o * R + UP * top_of(y, lo)
                if o @ Z > 0.88 and abs(y) < 420 or o @ Z < -0.74 and abs(y) < 420:
                    continue
                if not 590 < np.linalg.norm(c) < 1105:
                    continue
                edge = R < 700
                w.plate(c, UP, o, (math.tau * R / n * 0.94, 60 if edge else 26, 90), (JADE if (k // 3 + j) % 9 == 0 else W.BLUE) if edge else W.BLUE)


def caver(w, c, go, k, coat, hat, light=True):
    """One arm in front of you and one arm behind."""
    p0, f, u, s = loose(c, UP, go)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "caver"
    limb(w, [p(-30, 18), p(26, 20)], 18 * k, coat, 20 * k)
    ball(w, p(50, 24), 15 * k, u, GOLD if hat != GOLD else JADE, 12 * k, 9)
    for y, r in ((34, 17), (43, 10)):
        w.ring(p(50, y), u, r * k, 11 * k, 11, 9, hat)
    limb(w, [p(20, 18, 17), p(56, 12, 26), p(92, 10, 20)], 7 * k, coat, 20 * k)
    limb(w, [p(12, 18, -18), p(-34, 10, -27)], 7 * k, coat, 22 * k)
    for e in (-1, 1):
        limb(w, [p(-34, 16, 9 * e), p(-66, 14 + 6 * e, 14 * e), p(-102, 12, 13 * e)], 9 * k, W.BLUE, 22 * k)
        w.plate(p(-114, 15, 13 * e), -f, u, (17 * k, 13 * k, 32 * k), hat)
    if light:
        w.part = "beam"
        for t in range(3):
            w.ring(p(84 + 34 * t, 36), f, (9 + 7 * t) * k, 26 * k, 6, 7 + 2 * t, GOLD)


def party(w):
    """Somebody behind you says, very calmly."""
    n = 0
    for j, y in enumerate(GAPS[:-1]):
        way = 1 if j % 2 else -1
        m = 9 if abs(y) < 350 else 7
        R = min(735.0, math.sqrt(1050 ** 2 - y * y))
        for k in range(m):
            lo = math.tau * (k + 0.3 * j) / m + 0.2
            o = X * math.cos(lo) + Z * math.sin(lo)
            if o @ Z > 0.50 or o @ Z < -0.62:
                continue
            coat, hat = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[n % 3]
            caver(w, o * R + UP * (top_of(y, lo) + 38), np.cross(UP, o) * way, 1.42, coat, hat, n % 2 == 0)
            n += 1


def big_room(w):
    """There is a floor in it like glass, and a pillar."""
    w.part = "pillar"
    for h in range(19):
        y = -470 + 52 * h
        r = 46 + 62 * abs((h - 9) / 9.0) ** 2
        w.ring(np.array([0, y, -830.0]), UP, r, 47, 16, max(8, int(r * 0.17)), GOLD if h % 3 else RUBY)
    w.part = "mirror"
    for ix in range(-6, 7):
        for iz in range(5):
            c = np.array([ix * 84.0, -505.0, -620 - 84.0 * iz])
            if np.linalg.norm(c) < 1100 and abs(c[0]) + abs(c[2] + 830) > 95:
                w.plate(c, UP, X, (79, 13, 79), JADE if (ix + iz) % 2 else W.BLUE)
    w.part = "caver"
    for x, coat in ((-230, RUBY), (250, JADE)):
        person(w, np.array([float(x), -492.0, -700.0]), UP, W.unit(np.array([-x, 0, -200.0])), coat, GOLD, 1.6, ((0.4, 1.2), (0.4, 1.2)))


def rock(w):
    """Trying to help."""
    w.part = "cheek"
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        p, o = spot(FACE, 0.44 * e, -0.16, 420)
        ball(w, p, 96, o, RUBY, 36, 14, skip=lambda q, o=o: q @ o < 0.25)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.12 * e, 0.20), (0.21 * e, 0.16), (0.30 * e, 0.20)], 25, 18, RUBY, lift=488)
    w.ring(spot(FACE, 0, -0.17, 486)[0], FACE, 21, 21, 17, 8, RUBY)
    w.part = "rope"
    pts = [at(0.30 + 0.06 * math.sin(5 * t), math.pi / 2 + t) * 500 for t in np.linspace(0.75, math.tau - 0.75, 48)]
    w.rod(pts, 20, 16, 50, GOLD, normal=lambda q: W.unit(q))


def build(w):
    rock(w)
    party(w)
    big_room(w)
    shelves(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "cheek", "rope", "caver", "beam", "pillar", "mirror")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Strata", "cytoplasm": ("Drop", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "WhipSpider", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
