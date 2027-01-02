"""A small room in the ground behind a farmhouse, with the door shut and shaking."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "tenmoreminutes"
SEED = 3923
NAME = "We Will Give It Ten More Minutes"
DESCRIPTION = "The sky went green, and the hens went in by themselves, and Grandfather said, right, everybody down. So we are down. There is a bench. There is a lamp, and there are four hundred jars of peaches, and there is a dog who does not like it, and a hen who was not going to be left. It is making a noise up there like a train. It goes on and on. The door jumps. Grandmother has got her knitting, and she has not looked up. And now it has all gone quiet. You can hear a drip. My brother says, is it over, and he goes for the handle. Grandfather says sit down. He says that it is only having a think. The core is the lamp. It is very small, and it is doing the whole room. It would like it known that it did not go out."
ORIGIN = {
    "maker": "a sky the wrong colour",
    "today": "if you all sit close together then it can go right over you",
    "needs": "a snug cellar with a curved roof of boards, shelf over shelf of glass jars all the way round, a bench with a family on it and a dog and a hen, steps up to a slanting door, and up through the gap a great twisting funnel with a fence, a bucket and a cow in it",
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


GROUND = -470.0


def jars(w):
    """Four hundred jars of peaches."""
    n = 0
    for j, y in enumerate((-300.0, -120.0, 60.0, 240.0)):
        R = math.sqrt(1040.0 ** 2 - y * y)
        m = int(math.tau * R / 118)
        for k in range(m):
            lo = math.tau * k / m
            o = X * math.cos(lo) + Z * math.sin(lo)
            if o @ Z > 0.80 or o @ -Z > 0.90:
                continue
            c = o * (R - 34) + UP * y
            w.part = "shelf"
            w.plate(c - UP * 62, UP, np.cross(UP, o), (104, 15, 113), W.BLUE)
            if (k * 7 + j * 3) % 13 == 0:
                continue
            w.part = "jar"
            team = (GOLD, GOLD, RUBY, JADE)[(k // 4 + j) % 4]
            w.ring(c - UP * 30, UP, 34, 41, 12, 7, team)
            w.ring(c + UP * 12, UP, 34, 39, 12, 7, team)
            w.ring(c + UP * 42, UP, 25, 15, 14, 6, W.BLUE if team != GOLD else RUBY)
            n += 1


def family(w):
    """Everybody down."""
    y = GROUND + 6
    for e in (-1, 1):
        w.part = "bench"
        a, b = np.array([e * 800.0, y + 66, 230.0]), np.array([e * 640.0, y + 66, -480.0])
        w.rod([a, b], 86, 20, 88, RUBY, normal=UP)
        for t in (0.06, 0.5, 0.94):
            c = a + (b - a) * t
            w.rod([c - UP * 66, c - UP * 12], 52, 24, 54, RUBY, normal=X)
        for i in range(4):
            c = a + (b - a) * (0.10 + 0.265 * i) + UP * 12
            k = (1.75, 1.6, 1.2, 1.1)[i] if e < 0 else (1.2, 1.65, 1.1, 1.7)[i]
            coat = (JADE, GOLD, JADE, GOLD)[i] if e < 0 else (GOLD, JADE, GOLD, JADE)[i]
            p0, f, u, s = loose(c, UP, W.unit(np.array([-e * 0.85, 0, 0.55])))
            p = lambda q, h, d=0.0, k=k, p0=p0: p0(q * k, h * k, d * k)
            w.part = "people"
            limb(w, [p(0, 4), p(0, 56)], 23 * k, coat, 25 * k)
            ball(w, p(3, 82), 20 * k, u, GOLD if coat != GOLD else RUBY, 15 * k, 10)
            for g in (-1, 1):
                limb(w, [p(12, 6, 12 * g), p(48, 4, 13 * g), p(50, -34, 13 * g)], 10 * k, W.BLUE, 22 * k)
                limb(w, [p(4, 48, 25 * g), p(26, 28, 25 * g), p(44, 34, 9 * g)], 8 * k, coat, 20 * k)
            if i == 1:                                           # Grandmother has got her knitting
                w.part = "knitting"
                for q in range(4):
                    w.plate(p(56, 26 - 21 * q), W.unit(f + u * 0.2), s, (19 * k, 10, 36 * k), RUBY if q % 2 else W.BLUE)
                for g in (-1, 1):
                    w.rod([p(56, 36, 5 * g), p(62, 60, 30 * g)], 7 * k, 7, 34 * k, W.BLUE, normal=f)
            elif i == 0 and e < 0:                               # Grandfather's hat
                w.ring(p(2, 102), u, 30 * k, 13, 18 * k, 12, RUBY, face="axis")
                w.ring(p(2, 112), u, 18 * k, 20 * k, 12, 8, RUBY)


def animals(w):
    """A hen who was not going to be left."""
    w.part = "dog"
    p0, f, u, s = loose(np.array([-470.0, GROUND + 4, 470.0]), UP, W.unit(np.array([0.3, 0, 1.0])))
    k = 1.7
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    limb(w, [p(-34, 26), p(0, 34), p(24, 48)], 25 * k, JADE, 22 * k)
    ball(w, p(38, 70), 21 * k, u, JADE, 16 * k, 11)
    w.rod([p(54, 66), p(78, 62)], 19 * k, 17 * k, 26 * k, W.BLUE, normal=u)
    for e in (-1, 1):
        w.rod([p(34, 86, 16 * e), p(28, 56, 30 * e)], 15 * k, 10, 34 * k, GOLD, normal=W.unit(s * e))
        limb(w, [p(20, 34, 14 * e), p(26, 4, 15 * e)], 8 * k, JADE, 17 * k)
        w.plate(p(56, 80, 9 * e), f, u, (7 * k, 10, 7 * k), W.BLUE)
    w.part = "hen"
    p0, f, u, s = loose(np.array([470.0, GROUND + 4, 480.0]), UP, W.unit(np.array([-0.5, 0, 0.8])))
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    ball(w, p(0, 34), 31 * k, u, GOLD, 21 * k, 12, tall=0.85)
    limb(w, [p(18, 48), p(24, 76)], 13 * k, GOLD, 17 * k)
    for q in range(3):
        w.plate(p(16 + 8 * q, 98), s, u, (8 * k, 9, 17 * k), RUBY)
        w.rod([p(-26, 42, 9 * (q - 1)), p(-52, 74, 15 * (q - 1))], 15 * k, 9, 40 * k, RUBY if q == 1 else GOLD, normal=s)
    w.rod([p(38, 80), p(52, 76)], 9 * k, 10, 15 * k, RUBY, normal=u)
    for e in (-1, 1):
        w.rod([p(2, 10, 10 * e), p(2, 0, 10 * e)], 7 * k, 7, 11 * k, RUBY, normal=f)


def outside(w):
    """It is only having a think."""
    w.part = "funnel"
    for j in range(7):
        pts = []
        for t in np.linspace(0, 1, 34):
            a = 2.4 * math.tau * t + math.tau * j / 7
            r = 26 + 250 * t ** 1.6
            c = np.array([90 * math.sin(2.6 * t), 520 + 480 * t, -40 * math.sin(2 * t)])
            q = c + (X * math.cos(a) + Z * math.sin(a)) * r
            if np.linalg.norm(q) < 1110:
                pts.append(q)
        w.rod(pts, 30, 13, 56, (JADE, W.BLUE, JADE, RUBY, JADE, W.BLUE, JADE)[j], normal=lambda q: W.unit(np.array([q[0], 0.01, q[2]])))
    w.part = "cow"
    p0, f, u, s = loose(np.array([330.0, 690.0, 250.0]), W.unit(UP + X * 0.7), W.unit(X * 0.7 - UP * 0.7))
    k = 1.25
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    limb(w, [p(-46, 40), p(40, 42)], 29 * k, W.BLUE, 22 * k)
    ball(w, p(64, 60), 19 * k, u, RUBY, 15 * k, 11)
    for a in (-38, 34):
        for e in (-1, 1):
            limb(w, [p(a, 22, 15 * e), p(a + 5, -22, 17 * e)], 7 * k, GOLD, 21 * k)
    for e in (-1, 1):
        w.rod([p(60, 78, 12 * e), p(64, 96, 22 * e)], 7 * k, 8, 22 * k, GOLD, normal=f)
    w.part = "fence"
    for q in range(6):
        a = 0.9 + 0.17 * q
        c = np.array([-390 * math.cos(a), 700 + 24 * q, 390 * math.sin(a)])
        w.rod([c - UP * 46, c + UP * 46], 21, 14, 46, GOLD, normal=W.unit(c * np.array([1, 0, 1])))
        if q:
            for h in (-20, 20):
                w.rod([last + (c - last) * 0.2 + UP * h, last + (c - last) * 0.8 + UP * h], 13, 11, 40, GOLD, normal=UP)
        last = c


def door(w):
    """The door jumps."""
    w.part = "step"
    for q in range(7):
        c = np.array([0, GROUND + 34 + 58 * q, -640.0 - 52 * q])
        if np.linalg.norm(c) < 1085:
            w.plate(c, UP, X, (58, 44, 260), GOLD if q % 2 else W.BLUE)
    w.part = "door"
    n = W.unit(np.array([0, -0.42, 0.90]))
    v = W.unit(np.cross(X, n))
    for i in range(5):
        c = np.array([(i - 2) * 66.0, 130.0, -1000.0])
        w.plate(c, n, v, (60, 22, 380), RUBY)
    for h in (-120, 120):
        w.rod([np.array([-160.0, 130, -970]) + v * h, np.array([160.0, 130, -970]) + v * h], 36, 18, 104, GOLD, normal=n)


def lamp(w):
    """It is doing the whole room."""
    s = np.cross(UP, FACE)
    w.part = "flame"
    for k in range(24):
        a = math.tau * k / 24
        d = W.unit(FACE * 0.18 + s * math.cos(a) + UP * math.sin(a))
        w.rod([d * 474, d * (548 if k % 2 else 596)], 33, 15, 56, GOLD if k % 2 else RUBY, normal=FACE, taper=lambda t: 1.1 - 0.85 * t)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.19 * e, 0.10, ((15, W.BLUE, 22), (38, GOLD, 23)), lift=486)
    arc(w, FACE, UP, [(-0.18, -0.12), (-0.07, -0.18), (0.07, -0.18), (0.18, -0.12)], 23, 18, GOLD, lift=488)


def build(w):
    lamp(w)
    family(w)
    animals(w)
    outside(w)
    door(w)
    jars(w)
    w.part = "ground"
    for ix in range(-11, 12):
        for iz in range(-11, 12):
            c = np.array([ix * 88.0, GROUND - 14, iz * 88.0])
            if 520 < np.linalg.norm(c) < 1105:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "board"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.45, hi=0.98, base=1142, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "flame", "knitting", "people", "dog", "hen", "cow", "fence", "funnel", "jar", "door", "bench")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hats", "membrane": "Bottles", "cytoplasm": ("Breakfast", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
