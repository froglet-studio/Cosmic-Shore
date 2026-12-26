"""A cave that was shut up by some mud a very long time ago, with everybody still in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, hull, line

KEY = "nobodyopenedthedoor"
SEED = 3539
NAME = "Nobody Had Knocked for Five Million Years"
DESCRIPTION = "They were only going to put up a power station. They drilled a hole to see if the ground was firm, and the drill went down, and then it went down rather quickly. So a man went after it on a wire. The air was bad and it was as warm as a bath. He put his light on. There was a spider with no eyes, and it stopped, and it put up one foot, as if to say, did somebody come in? It had all been shut since before there were any people to shut it. No sun, no rain, not a crumb from outside. There is a skin on the water, like the skin on milk, that lives on bad eggs, and they eat that, and then they eat one another, in a small way. They are all as white as paper. The core is the wood louse who was next to the door when it shut. He had been about to go out. He has forgotten what for."
ORIGIN = {
    "maker": "a hole, a lot of mud, and a smell of eggs",
    "today": "if the way out is shut then a whole world will make do with what there is in the cupboard",
    "needs": "a low warm cave shut in by thick mud with one round drill hole and a line of light, wrinkled mats of skin floating on the water, pale spiders and leeches and long scorpions of water that have no eyes, and one man on a wire with a lamp",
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


WATER = -430.0


def mats(w):
    # Like the skin on milk.
    r = np.random.default_rng(6)
    w.part = "water"
    for i in range(14):
        rad = 90 + 74 * i
        n = max(6, int(math.tau * rad / 84))
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            c = np.array([rad * math.cos(f), WATER - 60, rad * math.sin(f)])
            if W.unit(c) @ Z < 0.82 and np.linalg.norm(c) < 1110 and np.linalg.norm(c) > 470:
                w.plate(c, UP, W.unit(np.array([math.cos(f), 0, math.sin(f)])), (78, 12, 68), JADE if (i * 3 + k) % 7 == 0 else W.BLUE)
    w.part = "mat"
    for x, z, big in ((-520, 420, 190), (500, 440, 170), (-700, -60, 200), (720, -80, 190), (-330, -680, 190), (340, -690, 180)):
        for i in range(5):
            rad = big * (i + 0.4) / 5
            n = max(4, int(math.tau * rad / 46))
            for k in range(n):
                f = math.tau * (k + 0.5 * (i % 2)) / n
                edge = 1 + 0.16 * math.sin(3 * f + x)
                y = WATER - 34 + 15 * math.sin(rad / 16 + 2 * math.sin(3 * f))
                w.plate(np.array([x + rad * edge * math.cos(f), y, z + rad * edge * math.sin(f)]), W.unit(UP + 0.35 * math.cos(rad / 16) * np.array([math.cos(f), 0, math.sin(f)])), np.array([-math.sin(f), 0, math.cos(f)]), (big / 5 * 0.90, 11, 42), GOLD if i % 2 == 0 else W.BLUE)


def spider(w, d, r, k, coat, turn):
    # It put up one foot, as if to say, did somebody come in?
    u, v = W.tangent_pair(d)
    f = u * math.cos(turn) + v * math.sin(turn)
    p, f, up, s = loose(d * r, -d, f)
    w.part = "spider"
    ball(w, p(-42 * k, 34 * k), 40 * k, up, coat, 24 * k, 10)
    ball(w, p(18 * k, 30 * k), 25 * k, up, coat, 19 * k, 9)
    w.part = "leg"
    for e in (-1, 1):
        for j in range(4):
            a = 0.95 - 0.62 * j
            o = f * math.sin(a) + s * e * math.cos(a)
            raised = j == 0 and e == 1
            pts = [p(18 * k, 32 * k) + o * 26 * k, p(18 * k, 32 * k) + o * 88 * k + up * 52 * k, p(18 * k, 32 * k) + o * (150 if not raised else 130) * k + up * (-24 if not raised else 130) * k]
            w.rod(pts, 11 * k, 10 * k, 40 * k, coat, normal=np.cross(o, up))


def leech(w, c, go, k, coat):
    w.part = "leech"
    s = W.unit(np.cross(UP, go))
    pts = [c + go * 46 * k * t + s * 26 * k * math.sin(1.3 * t) + UP * 14 * k * math.cos(1.1 * t) for t in range(-4, 5)]
    limb(w, pts, 19 * k, coat, 30 * k, lambda t: 0.45 + 1.0 * math.sin(math.pi * min(1, 0.1 + 0.8 * t)))


def scorpion(w, c, go, up, k, coat):
    p, f, u, s = loose(c, up, go)
    w.part = "water scorpion"
    hull(w, c, f, u, [(-100 * k, 8 * k, 12 * k, 0), (-30 * k, 16 * k, 34 * k, 0), (50 * k, 14 * k, 28 * k, 0), (84 * k, 8 * k, 12 * k, 0)], coat, 27 * k, 9)
    for e in (-1, 1):
        w.rod([p(56 * k, 0, 24 * e * k), p(104 * k, 6 * k, 70 * e * k), p(150 * k, 6 * k, 34 * e * k)], 14 * k, 12 * k, 40 * k, coat, normal=u)
        for a in (0, -50):
            w.rod([p(a * k, 0, 30 * e * k), p((a - 24) * k, 16 * k, 84 * e * k), p((a - 44) * k, -14 * k, 128 * e * k)], 8 * k, 8 * k, 40 * k, coat, normal=u)
    w.rod([p(-104 * k, 0), p(-220 * k, 4 * k)], 7 * k, 7 * k, 40 * k, coat, normal=u)


def cave(w):
    hole = W.unit(UP + X * 0.42 + Z * 0.20)
    w.part = "mud"
    courses(w, lambda d, i, k: GOLD if d[1] > 0.74 and i % 2 else RUBY if abs(d[1] - 0.66 - 0.05 * math.sin(5 * math.atan2(d[0], d[2]))) < 0.035 else W.BLUE, lo=-0.75, base=1130,
            hole=lambda d: angle(d, hole) < 0.10, bump=lambda d: (70 if d[1] > 0.70 else 0) + 24 * math.sin(6 * d[0]) * math.sin(5 * d[2] + 1))
    w.part = "drill hole"
    for j in range(4):
        w.ring(hole * (1010 + 44 * j), hole, 104, 38, 14, 14, JADE if j % 2 == 0 else W.BLUE, fill=0.93)
    w.part = "wire"
    man = np.array([430.0, 150, 420])
    w.rod([hole * 1000, man + UP * 200], 9, 9, 70, W.BLUE, normal=Z)
    w.part = "man"
    person(w, man, UP, W.unit(-X * 0.5 + Z), RUBY, W.BLUE, 1.9, arms=((0.9, 0.4), (0.2, 1.9)))
    ball(w, man + UP * 176, 26, UP, GOLD, 18, 8, skip=lambda o: o[1] < 0)
    w.part = "beam"
    q = man + UP * 150 + W.unit(-X * 0.5 + Z) * 60
    for a in range(5):
        t = 60 + 62 * a
        w.ring(q + W.unit(-X * 0.95 - UP * 0.25 + Z * 0.35) * t, W.unit(-X * 0.95 - UP * 0.25 + Z * 0.35), 14 + 11 * a, 20, 8, max(6, 4 + 2 * a), GOLD, fill=0.7)


def build(w):
    for i, (x, y, z, k, t) in enumerate(((-0.80, 0.30, 0.42, 1.5, 0.6), (0.78, 0.36, -0.05, 1.4, 2.0), (-0.70, 0.30, -0.42, 1.5, 4.0), (0.30, 0.42, -0.85, 1.5, 1.0), (-0.25, 0.72, -0.62, 1.3, 3.0), (0.92, -0.02, 0.30, 1.2, 5.2))):
        spider(w, W.unit(np.array([x, y, z])), 1070 if y < 0.66 else 1010, k, (JADE, RUBY)[i % 2], t)
    for i, (x, z, a) in enumerate(((-300, 600, 0.4), (320, 620, 2.4), (-620, 150, 1.4), (590, 170, 1.8), (0, -860, 0.0))):
        leech(w, np.array([x, WATER + 10.0, z]), X * math.cos(a) + Z * math.sin(a), 1.25, RUBY)
    scorpion(w, np.array([-520.0, WATER + 24, 420]), W.unit(X + Z * 0.5), UP, 1.3, JADE)
    scorpion(w, np.array([500.0, WATER + 24, 440]), W.unit(-X + Z * 0.4), UP, 1.2, JADE)
    scorpion(w, np.array([-330.0, WATER + 24, -680]), W.unit(X), UP, 1.3, JADE)
    w.part = "plate"                                            # he had been about to go out
    for j in range(7):
        a = -1.05 + 0.35 * j
        axis = W.unit(Z * math.cos(a) + UP * math.sin(a + 0.35))
        for k in range(15):
            f = -1.25 + 2.5 * (k + 0.5) / 15
            d = W.unit(axis * math.cos(f) + X * math.sin(f))
            if d @ UP > -0.55:
                w.plate(d * (470 + 10 * (j % 2)), d, W.unit(np.cross(d, axis)), (118, 22, 72), RUBY if j % 2 else W.BLUE)
    w.part = "feeler"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.24 * e, -0.05, 470)[0], np.array([230.0 * e, -10, 620]), np.array([360.0 * e, 90, 660])], 18, 16, 54, GOLD, normal=UP)
    cave(w)
    mats(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < -0.50 and math.sin(22 * math.atan2(d[0], d[2])) > 0.2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "beam", "spider", "leg", "leech", "water scorpion", "feeler", "drill hole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Roots", "cytoplasm": ("Spore", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "WhipSpider", "element": "Mass", "count": 4},
    {"species": "Olm", "element": "Time", "count": 3},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
    {"species": "Harvestman", "element": "Mass", "count": 3},
]
HIVES = []
