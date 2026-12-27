"""A town under a dry field, dug entirely with teeth."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, angle, line

KEY = "yourturndoor"
SEED = 3821
NAME = "It Is Your Turn to Be the Door"
DESCRIPTION = "There are eighty of them, and they have got no fur, and they do not mind. It is warm. They dig with their teeth, and the teeth are on the outside, so you can shut your mouth behind them and not get any in. They work in a line. The one at the front bites, and the next one sweeps, and it goes back and back, and the last one kicks it out of the hole, all over the grass. They can run backwards just as fast. Now, about the snake. There is a snake, and when it comes, somebody has to go and be the door. You go up the tunnel and you get stuck in it, on purpose, and you show it your teeth. The core is the queen. She does not dig. She lies across everybody and asks who is doing the door. They look at one another. It was him last time."
ORIGIN = {
    "maker": "teeth",
    "today": "if you are bald and small then you will need seventy-nine friends",
    "needs": "tunnels winding all the way round with lines of small wrinkled bald animals nose to tail in them, sweeping earth back along the line, side rooms full of roots, one of them wedged in a hole with only its big teeth showing, and a long snake with its nose right up against it",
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


def rat(w, c, up, fwd, k, team, other, kick=False):
    """They do not mind."""
    p0, f, u, s = loose(c, up, fwd)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    for x, r in ((-44, 17), (-20, 25), (6, 25), (30, 20)):
        w.ring(p(x, 26), f, r * k, 22 * k, 11, 8, team)
    w.ring(p(50, 26), f, 13 * k, 17 * k, 11, 7, team)
    for e in (-1, 1):
        w.rod([p(58, 26, 5 * e), p(80, 22, 4 * e)], 9 * k, 7, 22 * k, W.BLUE, normal=s)
        w.plate(p(28, 4, 19 * e), u, f, (11 * k, 8, 27 * k), other)
        w.plate(p(-30, 4 + (16 if kick else 0), 19 * e), u, f, (11 * k, 8, 27 * k), other)
        w.plate(p(38, 48, 9 * e), u, f, (9 * k, 7, 9 * k), other)
    w.rod([p(-52, 26), p(-84, 18)], 8 * k, 7, 28 * k, other, normal=u)


def lane(j, t):
    """There is not one light in it."""
    return at((-0.62, 0.0, 0.62)[j] + 0.12 * math.sin((2, 3, 2)[j] * t + 1.9 * j), t)


R0 = 985.0


def tunnels(w):
    for j in range(3):
        n = (40, 48, 40)[j]
        for i in range(n):
            t = math.tau * i / n
            d = lane(j, t)
            if d @ Z > 0.80:
                continue
            go = W.unit(lane(j, t + 0.02) - lane(j, t - 0.02))
            side = W.unit(np.cross(d, go))
            w.part = "arch"
            for q in range(9):
                a = math.pi * (q + 0.5) / 9
                o = side * math.cos(a) * 1.0 + d * (math.sin(a) * 1.0)
                w.plate(d * R0 + o * 112, -o, np.cross(go, o), (54, 17, 37), (JADE, GOLD, JADE)[j] if i % 2 else W.BLUE)
            w.part = "path"
            up = W.unit(UP - go * (UP @ go))
            low = -up
            w.plate(d * (R0 + 6) + low * 66, up, go, (112, 14, math.tau * R0 * math.cos((-0.62, 0, 0.62)[j]) / n * 0.94), W.BLUE)
            if i % 2 == 0:
                w.part = "rat"
                rat(w, d * (R0 - 4) + low * 56, up, go * (1 if j != 1 else -1), 0.98, RUBY if (i // 2) % 3 else GOLD, GOLD if (i // 2) % 3 else RUBY, kick=i % 4 == 0)
            else:
                w.part = "earth"
                for q in range(3):
                    w.plate(d * (R0 - 10 - 14 * q) + low * (44 - 12 * q) + go * 13 * (q - 1), up, go, (30 - 5 * q, 15, 26), JADE)


DOOR = W.unit(np.array([-0.60, 0.10, 0.54]))


def snake(w):
    """Now, about the snake."""
    s = W.unit(np.cross(UP, DOOR))
    up = np.cross(DOOR, s)
    c = DOOR * 1010
    w.part = "door"
    for r, th, tm in ((118, 40, GOLD), (158, 34, RUBY)):
        w.ring(c + DOOR * (12 if r < 130 else 0), DOOR, r, 44, 38, 18, tm, face="axis")
    p0, f, u, s2 = loose(c, up, -DOOR)
    w.part = "teeth"
    ball(w, c - DOOR * 6, 78, up, RUBY, 28, 15, skip=lambda o: o @ DOOR > 0.35)
    for e in (-1, 1):
        w.rod([c - DOOR * 74 + s * 18 * e + up * 6, c - DOOR * 128 + s * 13 * e - up * 26], 30, 15, 40, W.BLUE, normal=s)
        w.plate(c - DOOR * 66 + s * 40 * e + up * 42, -DOOR, up, (17, 12, 17), W.BLUE)
    w.part = "snake"
    pts = [c - DOOR * 270 - up * 8 + s * 30]
    for t in np.linspace(0, 1, 40):
        a = 0.35 + 3.3 * t
        d = W.unit(DOOR * math.cos(a) - s * math.sin(a) - UP * (0.16 + 0.5 * math.sin(math.pi * t)))
        pts.append(d * (745 + 38 * math.sin(9 * t)))
    limb(w, pts, 52, JADE, 46, lambda t: 1.05 - 0.75 * t ** 2)
    h = pts[0]
    ball(w, h + DOOR * 24, 66, up, GOLD, 32, 14)
    for e in (-1, 1):
        w.plate(h + DOOR * 60 + s * 34 * e + up * 44, W.unit(DOOR + up * 0.6), s, (24, 13, 24), RUBY)
        w.rod([h + DOOR * 92, h + DOOR * 122, h + DOOR * 138 + s * 16 * e], 10, 8, 22, RUBY, normal=up)


def queen(w):
    """It was him last time."""
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.13 * e, 0.17), (0.21 * e, 0.13), (0.29 * e, 0.17)], 24, 18, RUBY, lift=486)
        pts = [spot(FACE, 0.055 * e, y, 492)[0] for y in np.linspace(-0.06, -0.34, 5)]
        w.rod(pts, 44, 22, 38, GOLD, normal=lambda q: W.unit(q))
    arc(w, FACE, UP, [(-0.26, -0.01), (-0.12, -0.04), (0.12, -0.04), (0.26, -0.01)], 25, 18, RUBY, lift=488)
    w.part = "wrinkle"
    for la, hw in ((0.52, 0.60), (0.66, 0.50), (0.80, 0.36)):
        arc(w, FACE, UP, [(x, la - 0.18 * (x / hw) ** 2 + 0.02 * math.sin(20 * x)) for x in np.linspace(-hw, hw, 9)], 21, 16, RUBY, step=44, lift=484)


def build(w):
    queen(w)
    snake(w)
    tunnels(w)
    w.part = "root"
    r = np.random.default_rng(4)
    for k in range(15):
        d = at(r.uniform(0.28, 0.42) if k % 2 else r.uniform(-0.42, -0.26), math.tau * k / 15)
        if d @ Z > 0.74 or angle(d, DOOR) < 0.28:
            continue
        ball(w, d * 1010, 56, d, (GOLD, JADE)[k % 2], 32, 14, tall=1.25)
        a = d * 1010 + UP * 60
        w.rod([a, a + UP * 50 + X * 20, a + UP * 92 - X * 12], 17, 14, 44, W.BLUE, normal=-d)
    w.part = "earthwall"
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
    Q.first(w, "face", "teeth", "snake", "wrinkle", "door", "rat", "root", "earth", "arch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Keys", "cytoplasm": ("Tomb", "even"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "MoleCricket", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Grasshopper", "element": "Space", "count": 4},
]
HIVES = []
