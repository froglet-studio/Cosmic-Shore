"""A warm round room with four thousand eggs in it, on the twenty-first day, at ten past five in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "oneofthemistapping"
SEED = 5052
NAME = "One of Them Is Tapping"
DESCRIPTION = "It takes twenty-one days. It does not matter what you say to them. For twenty days there is nothing to see, only eggs, and somebody comes in with a pencil and turns every one of them over, and puts a cross on it, and turns the light down. It is a very quiet job. Then on the last night they start to talk. You can hear it if you put your ear close. They do not come out yet. They say it to each other through the shells, one at first, and then the one next to it, and then a whole shelf, so that they will all be ready at the same time. Nobody wants to be the first one in the room. Well, somebody has to be. The core is the egg that is tapping. It has made one hole and it has had a look at us, and it has gone back in to think. There is a boy called Tomas who is not supposed to be up. He has been here since two. He has not breathed out for some time."
ORIGIN = {
    "maker": "four thousand hens, who are not worried",
    "today": "if you hear one then count to ten, and then you will hear all of them",
    "needs": "round walls covered from the bottom to the top with eggs sitting in cups in slanting rows, spotted ones and plain ones with a pencil cross on them, warm lamps hanging on wires, here and there a shell in two halves and a wet chick sitting next to it looking cross, a few with only a beak out, a long ladder on wheels, a boy in pyjamas with his ear on a shell, a woman with a lantern in the door who has decided not to say anything, and in the middle one enormous egg with a crack going round it and an eye at the hole",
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


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def tapping(w):
    """It has gone back in to think."""
    w.part = "egg"
    m = 27
    spots = [np.array(d) for d in W.fibonacci(46)]
    hole = spot(FACE, 0.12, 0.10, 1)[0]
    for i in range(m):
        la = 1.52 - 3.04 * (i + 0.5) / m
        n = max(6, int(math.tau * math.cos(la) * 520 / 62))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            x, y = d @ X, d[1]
            a = math.atan2(d[0], d[2])
            line = 0.36 + 0.09 * (1 if int(a * 4.2 + 20) % 2 else -1) * 1.0
            off = d @ hole
            if off > math.cos(0.36 + 0.05 * math.sin(7 * math.atan2(y - 0.10, x - 0.12))):
                continue
            tall = 1.0 + 0.22 * max(0, d[1])
            t = RUBY if any(d @ s > 0.988 - 0.007 * (j % 3) for j, s in enumerate(spots)) else W.BLUE
            c = d * 500 * np.array([1, tall, 1])
            if abs(y - line) < 0.055 and d[2] > -0.35:
                w.part = "crack"
                w.plate(c + d * 10, d, UP + np.cross(UP, d) * (0.9 if int(a * 8.4 + 40) % 2 else -0.9), (26, 18, 60), JADE)
                w.part = "egg"
                continue
            w.plate(c, W.unit(d * np.array([1, 1 / tall, 1])), np.cross(UP, d), (56, 17, 52), t)
    w.part = "eye"
    c = hole * 455
    for R, b, t, z in ((96, 30, GOLD, 0), (58, 26, W.BLUE, 12), (26, 24, RUBY, 22)):
        w.ring(c + hole * z, hole, R, 36, b, max(7, int(math.tau * R / 40)), t)
    w.part = "beak"
    b = spot(FACE, 0.14, -0.16, 1)[0]
    for q in range(6):
        t = q / 5
        w.plate(b * (450 + 34 * q) + UP * 5 * q, W.unit(UP + FACE * 0.2), b, (120 * (1 - 0.82 * t), 74 * (1 - 0.75 * t), 32), GOLD)
    w.part = "chip"                                                  # that was its hole
    for q in range(15):
        g = 2.399 * q
        p = spot(FACE, 0.12 + 0.30 * math.cos(g), -0.30 - 0.055 * q, 590 + 11 * q)[0]
        w.plate(p, W.unit(np.array([math.sin(3 * q), 0.6, math.cos(2 * q)])), W.unit(np.array([math.cos(q), 0.2, math.sin(q)])), (42, 12, 36), RUBY if q % 4 == 1 else W.BLUE)
    w.part = "nest"
    for q in range(4):
        R = 430 + 46 * q
        n = int(math.tau * R / 72)
        for k in range(n):
            a = math.tau * (k + 0.37 * q) / n
            w.plate(on_(a, -440 + 24 * q, R), W.unit(UP - on_(a, 0, 0.8) + 0.3 * math.sin(3 * k) * X), W.unit(on_(a + math.pi / 2, 0.24 * math.sin(2.3 * k + q), 1)), (24, 17, 88), GOLD if (k + q) % 3 else JADE)


def small(w, c, u, i):
    """One of four thousand. A cup, and somebody in it."""
    s = W.unit(np.cross(u, UP) + 1e-3 * X)
    v = np.cross(s, u)
    w.part = "cup"
    w.ring(c, u, 47, 32, 11, 9, (GOLD, JADE, RUBY)[(i // 5) % 3])
    kind = i % 17
    if kind == 3:                                                    # already out, and cross about it
        w.part = "chick"
        ball(w, c + u * 40, 36, UP, GOLD, 24, 12)
        ball(w, c + u * 62 + UP * 46, 24, UP, GOLD, 19, 10)
        w.plate(c + u * 98 + UP * 42, UP, u, (15, 11, 26), RUBY)
        for e in (-1, 1):
            w.plate(c + u * 84 + UP * 54 + s * 13 * e, u, UP, (9, 9, 9), JADE)
        w.part = "shell"
        for q in range(5):
            g = math.tau * q / 5
            w.plate(c + s * 74 * math.cos(g) * 0.7 + v * 60 * math.sin(g) - UP * 20, W.unit(s * math.cos(g) + v * math.sin(g)), u, (30, 9, 34), W.BLUE)
        return
    w.part = "small egg"
    t = (W.BLUE, W.BLUE, JADE, W.BLUE, RUBY)[i % 5]
    for z, R, tall in ((16, 37, 26), (43, 33, 25), (68, 21, 20)):
        n = max(6, int(math.tau * R / 27))
        w.ring(c + u * z, u, R, math.tau * R / n * 0.86, tall * 0.5, n, t)
    w.plate(c + u * 85, u, UP, (22, 12, 22), t if kind != 8 else GOLD)
    if t == W.BLUE and i % 2:                                        # a pencil cross
        for e in (-1, 1):
            w.plate(c + u * 94, u, W.unit(UP + s * e), (5, 5, 24), RUBY)


def wall(w):
    i = 0
    for q in range(9):
        la = -0.56 + 0.182 * q
        n = int(math.tau * math.cos(la) * 1020 / 154)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.72 and la < 0.72:
                continue
            d = at(la, a)
            small(w, d * 1040, -d, i)
            i += 1
    w.part = "ledge"
    for q in range(10):
        la = -0.65 + 0.182 * q
        n = int(math.tau * math.cos(la) * 1080 / 116)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.76 and la < 0.72:
                continue
            d = at(la, a)
            w.plate(d * 1058, UP, np.cross(UP, d), (92, 14, 100), GOLD if q % 3 == 0 and k % 2 else W.BLUE)


def warm(w):
    w.part = "warm lamp"
    for i in range(9):
        a = 2.52 + 0.525 * i
        c = on_(a, 390 + 40 * math.sin(2 * i), 760)
        for q, R in enumerate((20, 40, 60)):
            w.ring(c - UP * 20 * q, UP, R, 28, 17, max(6, int(math.tau * R / 32)), RUBY)
        ball(w, c - UP * 62, 25, UP, GOLD, 17, 10)
        w.rod([c + UP * 14, c + UP * 250], 8, 8, 56, W.BLUE, normal=X)
    w.part = "ladder"
    b, t = on_(0.30, -640, 760), on_(0.30, 330, 900)
    s = on_(0.30 + math.pi / 2, 0, 1)
    f = W.unit(t - b)
    for e in (-1, 1):
        w.rod([b + s * 42 * e, t + s * 42 * e], 18, 18, 66, GOLD, normal=on_(0.30, 0, 1))
        w.ring(b + s * 42 * e - UP * 14, s, 26, 21, 14, 8, RUBY)
    for q in range(17):
        w.plate(b + f * (50 + 56 * q), on_(0.30, 0, 1), s, (15, 15, 72), GOLD)
    w.part = "Tomas"                                                 # he is not supposed to be up
    p = b + f * 420 - on_(0.30, 0, 1) * 34
    person(w, p, UP, on_(0.30, 0, 1), JADE, legs=RUBY, k=2.0, arms=((1.0, 0.7), (1.0, 0.7)))
    w.part = "woman"
    c = np.array([-560.0, -690.0, 560.0])
    person(w, c, UP, W.unit(np.array([0.6, 0, -0.5])), RUBY, legs=JADE, k=2.6, arms=((0.8, 0.0), (0.2, -0.8)))
    ball(w, c + np.array([90.0, 130.0, -60.0]), 28, UP, GOLD, 18, 10)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)


def build(w):
    tapping(w)
    warm(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "egg", "crack", "eye", "beak", "chip", "nest", "cup", "small egg", "chick", "shell", "ledge", "warm lamp", "ladder", "Tomas", "woman", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Insidethefridge", "cytoplasm": ("Nesting", "clumps"), "sky": "Twentytofive"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
