"""A hotel with forty rooms, and it is made of the river."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "backintheriver"
SEED = 3929
NAME = "Then It Goes Back in the River"
DESCRIPTION = "They cut the river up in March. They keep it in a shed all summer with a blanket on. Then in November they build a hotel out of it, with a front door, and a chapel, and a bar, and the glasses are ice too, so there is no washing up. The beds are ice. You get a deerskin and a bag, and they tell you to take everything off except for your hat. It is minus five in the room and it is minus thirty in the car park, so you see that it is quite cosy. You lie there and you look at your breath. And nobody makes any noise at all, because the walls drink it. The core is a drop of water. It has been a wardrobe, and a swan, and a stair, and last year it was somebody's bed. In April it all falls down, and it gets into the river, and it goes to see its friends, and it has so much to tell them."
ORIGIN = {
    "maker": "a river, some saws, and forty people in hats",
    "today": "if you are going to melt anyway then you can be something different every year",
    "needs": "a hall with rows of clear ice columns and round arches, bedrooms with blocks for beds and people in long bags with only a nose and a hat showing, a hanging lamp of a thousand icicles, a swan and a bear cut out of ice, a stair, and snow on everything",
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


GROUND = -455.0


def hall(w):
    """It is made of the river."""
    n = 16
    for k in range(n):
        lo = math.tau * (k + 0.5) / n - math.pi / 2
        o = X * math.cos(lo) + Z * math.sin(lo)
        if o @ Z > 0.88:
            continue
        s = np.cross(UP, o)
        w.part = "pillar"
        for q in range(12):
            c = o * 830 + UP * (GROUND + 30 + 56 * q)
            a = 0.26 * q
            w.plate(c, UP, W.unit(s * math.cos(a) + o * math.sin(a)), (76, 49, 76), (JADE, W.BLUE)[q % 2])
        lo2 = math.tau * (k + 1.5) / n - math.pi / 2
        o2 = X * math.cos(lo2) + Z * math.sin(lo2)
        if o2 @ Z > 0.88:
            continue
        w.part = "arch"
        a, b = o * 830, o2 * 830
        for q in range(9):
            t = math.pi * (q + 0.5) / 9
            c = (a + b) / 2 + (a - b) / 2 * math.cos(t) + UP * (GROUND + 690 + 140 * math.sin(t))
            go = W.unit(-(a - b) / 2 * math.sin(t) + UP * 140 * math.cos(t))
            w.plate(c, W.unit(np.cross(go, W.unit(o + o2))), go, (62, 30, 60), W.BLUE if q % 2 else JADE)


def beds(w):
    """Take everything off except for your hat."""
    n = 16
    i = 0
    for k in range(n):
        lo = math.tau * k / n - math.pi / 2
        o = X * math.cos(lo) + Z * math.sin(lo)
        if o @ Z > 0.80:
            continue
        s = np.cross(UP, o)
        for up_ in (0, 1):
            y = GROUND + 10 + 330 * up_
            R = 968 if not up_ else 1000
            c = o * R + UP * y
            if np.linalg.norm(c) > 1080:
                continue
            w.part = "bed"
            for g in (-1, 0, 1):
                w.plate(c + s * 76 * g + UP * 26, UP, s, (112, 52, 72), W.BLUE)
            w.part = "skin"
            w.plate(c + UP * 60 - o * 6, UP, s, (104, 11, 206), GOLD)
            w.part = "guest"
            coat = (RUBY, JADE)[(i + up_) % 2]
            a, b = c + UP * 92 + s * 96, c + UP * 92 - s * 60
            limb(w, [a, (a + b) / 2, b], 29, coat, 40, lambda t: 0.75 + 0.35 * t)
            ball(w, b - s * 38, 24, UP, GOLD, 18, 10)
            w.ring(b - s * 60, s, 25, 17, 14, 9, RUBY if coat != RUBY else JADE)
            w.ring(b - s * 78, s, 10, 14, 13, 6, W.BLUE)
            w.part = "breath"
            for q in range(3):
                w.ring(b - s * 30 + UP * (54 + 34 * q) - o * 10 * q, UP, 9 + 5 * q, 13, 10, 6, W.BLUE)
            i += 1


def lamp(w):
    """A thousand icicles."""
    w.part = "lamp"
    for y, r, n, long in ((900, 60, 8, 130), (850, 150, 18, 150), (790, 240, 28, 130)):
        w.ring(UP * y, UP, r, 26, 18, max(8, n // 2 + 4), RUBY, face="axis")
        for k in range(n):
            a = math.tau * k / n
            c = (X * math.cos(a) + Z * math.sin(a)) * r + UP * (y - 18)
            w.rod([c, c - UP * long * (0.7 + 0.3 * (k % 2))], 20, 18, 62, (GOLD, JADE)[k % 2], normal=X * math.cos(a) + Z * math.sin(a), taper=lambda t: 1.1 - 0.8 * t)
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        c = X * math.cos(a) + Z * math.sin(a)
        w.rod([c * 240 + UP * 800, c * 60 + UP * 1080], 11, 11, 62, GOLD, normal=np.cross(UP, c))


def carved(w):
    """It has been a swan."""
    for e in (-1, 1):
        w.part = "swan" if e < 0 else "bear"
        c = np.array([e * 520.0, GROUND + 4, 330.0])
        p0, f, u, s = loose(c, UP, W.unit(np.array([-e * 0.7, 0, 0.8])))
        k = 1.8
        p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
        w.ring(p(0, 9), u, 52 * k, 46 * k, 17 * k, 13, RUBY, face="axis")
        if e < 0:
            ball(w, p(-6, 48), 38 * k, u, JADE, 23 * k, 13, tall=0.7)
            limb(w, [p(26, 56), p(48, 84), p(36, 116), p(46, 142), p(66, 138)], 10 * k, JADE, 20 * k)
            w.rod([p(76, 136), p(96, 128)], 10 * k, 11, 22 * k, GOLD, normal=u)
            for g in (-1, 1):
                for q in range(3):
                    w.rod([p(14 - 14 * q, 58 + 9 * q, 32 * g), p(-44 - 10 * q, 86 + 13 * q, 36 * g)], 21 * k, 10, 36 * k, W.BLUE if q == 1 else JADE, normal=s * g)
        else:
            for y, r in ((40, 31), (66, 34), (92, 29)):
                w.ring(p(0, y), u, r * k, 24 * k, 14, 11, JADE)
            ball(w, p(6, 126), 25 * k, u, JADE, 17 * k, 12)
            w.rod([p(28, 122), p(46, 119)], 21 * k, 17 * k, 20 * k, W.BLUE, normal=u)
            for g in (-1, 1):
                w.ring(p(2, 152, 19 * g), f, 9 * k, 10 * k, 13, 6, GOLD)
                limb(w, [p(8, 92, 30 * g), p(36, 108, 36 * g), p(44, 134, 36 * g)], 10 * k, JADE, 20 * k)


def drop(w):
    """It has so much to tell them."""
    w.part = "drop"
    for h, r in ((0, 150), (52, 116), (104, 82), (156, 50), (208, 22)):
        w.ring(UP * (478 + h), UP, r, 46, 16, max(6, int(math.tau * r / 44)), GOLD if h % 104 else W.BLUE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.19 * e, 0.10, ((15, W.BLUE, 22), (38, RUBY, 23)), lift=486)
    arc(w, FACE, UP, [(-0.17, -0.11), (-0.07, -0.17), (0.07, -0.17), (0.17, -0.11)], 23, 18, RUBY, lift=488)


def build(w):
    drop(w)
    carved(w)
    lamp(w)
    beds(w)
    hall(w)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            c = np.array([ix * 88.0, GROUND - 12, iz * 88.0])
            if 510 < np.linalg.norm(c) < 1108:
                w.plate(c, UP, X, (83, 15, 83), RUBY if abs(ix) < 1 else W.BLUE)
    w.part = "snow"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.42, base=1142, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "drop", "swan", "bear", "guest", "lamp", "skin", "arch", "pillar", "bed")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Scales", "cytoplasm": ("Snowmen", "even"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Fox", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Siskin", "element": "Space", "count": 4},
]
HIVES = []
