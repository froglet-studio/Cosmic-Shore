"""A hole in a river bank, about as long as your arm, and it smells terrible."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, angle, line

KEY = "moveup"
SEED = 3919
NAME = "Everybody Move Up One"
DESCRIPTION = "It is a very smart bird. It is blue and orange, and people wait all day to see it, with a flask. This is where it lives. It is a tunnel in the mud, and at the end of the tunnel there is a round room, and there is no bed in it. There are only bones. There are seven children in a ring, and it is completely dark, and none of them has washed. A fish comes in. It comes in head first, so that the bones lie flat. The one at the front has it, all of it, down in one go, and then everybody moves up one. That is the rule. Nobody ever told them. It goes round and round like a wheel, all day, a hundred and twenty fish, and it always comes out fair. The core is the middle of the wheel. It has tried to work out who is the greedy one, and there is not one."
ORIGIN = {
    "maker": "mud, bones, and good manners",
    "today": "if everybody moves up one then everybody gets a fish",
    "needs": "a round dark room with seven big prickly chicks sitting in a wheel round the core with their long beaks pointing out, a carpet of fish bones, a tunnel with a bright bird coming in at it with a fish held out in front, layers of river mud, and roots",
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


DOOR = W.unit(np.array([-0.80, 0.26, -0.10]))


def fish(w, c, fwd, up, k, team, fin):
    p0, f, u, s = loose(c, up, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    limb(w, [p(54, 0), p(30, 0), p(0, 0), p(-34, 0), p(-60, 0)], 23 * k, team, 23 * k, lambda t: 0.45 + 1.0 * math.sin(math.pi * min(0.92, t + 0.14)))
    for e in (-1, 1):
        w.rod([p(-62, 0), p(-90, 26 * e)], 22 * k, 10, 38 * k, fin, normal=s)
        w.plate(p(38, 8, 19 * e), s * e, u, (11 * k, 11, 11 * k), W.BLUE)
    w.rod([p(18, 26), p(-22, 28)], 20 * k, 9, 40 * k, fin, normal=s)


def chick(w, c, up, out, k, team, trim, gape):
    """None of them has washed."""
    p0, f, u, s = loose(c, up, out)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "chick"
    for y, r in ((14, 42), (40, 50), (68, 45), (92, 34)):
        w.ring(p(-4, y), u, r * k, 25 * k, 14, 12, team)
    ball(w, p(8, 128), 35 * k, u, team, 22 * k, 13)
    w.part = "quill"                                             # still in their wrappers, like a hedgehog
    for i in range(16):
        a = math.tau * i / 16
        for y in (34, 78):
            o = s * math.cos(a + y) + f * math.sin(a + y)
            if o @ f > 0.75:
                continue
            r = 48 if y == 34 else 42
            w.rod([p(-4, y) + o * r * k, p(-4, y + 26) + o * (r + 26) * k], 9 * k, 9, 37 * k, trim, normal=np.cross(u, o))
    for i in range(5):
        w.rod([p(0, 158, 10 * (i - 2)), p(-14 - 4 * i % 3, 188, 17 * (i - 2))], 9 * k, 9, 34 * k, trim, normal=f)
    w.part = "beak"
    for e in (0, 1):
        g = (0.34 if gape else 0.06) * (1 if e else -1)
        w.rod([p(38, 128 + 6 * (1 if e else -1)), p(118, 128 + 6 * (1 if e else -1) + 80 * g)], 25 * k, 14, 42 * k, RUBY if trim != RUBY else GOLD, normal=u, taper=lambda t: 1.15 - 0.75 * t)
    for e in (-1, 1):
        w.plate(p(30, 142, 24 * e), W.unit(f + s * 1.2 * e), u, (13 * k, 12, 13 * k), W.BLUE)


def wheel(w):
    """That is the rule."""
    for k in range(7):
        lo = math.pi / 2 + 0.92 + (math.tau - 1.84) * k / 6
        o = X * math.cos(lo) + Z * math.sin(lo)
        team, trim = ((JADE, GOLD), (GOLD, JADE), (JADE, RUBY), (GOLD, RUBY), (JADE, GOLD), (GOLD, JADE), (RUBY, GOLD))[k]
        chick(w, o * 700 + UP * -440, UP, W.unit(o + np.cross(UP, o) * 0.35), 1.75, team, trim, k % 3 == 0)


def parent(w):
    """It comes in head first."""
    c = DOOR * 1000
    f = W.unit(-DOOR + Z * 0.55 - UP * 0.10)
    p0, f, u, s = loose(c, UP, f)
    k = 1.9
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "bird"
    limb(w, [p(-60, -14), p(-24, 0), p(16, 8)], 42 * k, JADE, 25 * k, lambda t: 0.6 + 0.5 * t)
    ball(w, p(48, 20), 36 * k, u, JADE, 22 * k, 14)
    w.plate(p(20, -30), -u, f, (42 * k, 12, 66 * k), GOLD)
    for e in (-1, 1):
        w.plate(p(58, 14, 35 * e), W.unit(s * e + f * 0.3), f, (18 * k, 11, 30 * k), GOLD)
        w.plate(p(66, 30, 29 * e), W.unit(s * e + f * 0.6), u, (11 * k, 14, 11 * k), W.BLUE)
        w.rod([p(20, 22, 40 * e), p(-30, 24, 58 * e), p(-74, 10, 50 * e)], 38 * k, 11, 34 * k, RUBY, normal=u)
    w.rod([p(82, 18), p(168, 10)], 20 * k, 17 * k, 30 * k, RUBY, normal=u, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "fish"
    fish(w, p(182, 4), s, u, 1.45, W.BLUE, GOLD)
    w.part = "tunnel"
    for q in range(3):
        w.ring(DOOR * (1090 - 34 * q), DOOR, 172 + 6 * q, 60, 26, 20, RUBY if q == 1 else GOLD, face="axis")


def bones(w):
    """There are only bones."""
    r = np.random.default_rng(14)
    w.part = "bone"
    for k in range(64):
        lo = 2.39996 * k
        R = 540 + 62 * math.sqrt(k)
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * R + UP * -442
        if np.linalg.norm(c) > 1070 or abs(R - 700) < 90 and k % 2:
            continue
        a = r.uniform(0, math.tau)
        g = X * math.cos(a) + Z * math.sin(a)
        h = np.cross(UP, g)
        w.rod([c - g * 52, c + g * 52], 9, 9, 52, W.BLUE, normal=UP)
        for q in range(-2, 3):
            L = 30 - 7 * abs(q)
            for e in (-1, 1):
                w.rod([c + g * 21 * q + h * 7 * e, c + g * (21 * q - 9) + h * (L + 8) * e], 8, 8, L + 2, GOLD if k % 4 == 0 else W.BLUE, normal=UP)
        w.plate(c + g * 64, UP, g, (23, 10, 21), RUBY)


def middle(w):
    """It has tried to work out who is the greedy one."""
    s = np.cross(UP, FACE)
    w.part = "spoke"
    for k in range(21):
        a = math.tau * k / 21
        d = W.unit(FACE * 0.52 + s * math.cos(a) * 0.86 + UP * math.sin(a) * 0.86)
        v = W.unit(np.cross(d, FACE))
        t = W.unit(np.cross(v, d) + v * 0.55)
        w.rod([d * 486 - t * 46, d * 486 + t * 46], 27, 18, 88, (GOLD, JADE, RUBY)[k % 3], normal=d)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.18 * e, 0.10, ((14, W.BLUE, 21), (35, RUBY, 22)), lift=486)
    arc(w, FACE, UP, [(-0.14, -0.14), (0.0, -0.18), (0.14, -0.14)], 21, 17, RUBY, lift=488)


def build(w):
    middle(w)
    wheel(w)
    parent(w)
    bones(w)
    w.part = "root"
    r = np.random.default_rng(6)
    for k in range(30):
        d = at(0.80 + 0.12 * (k % 3), math.tau * k / 30)
        if d @ Z > 0.74 or angle(d, DOOR) < 0.45:
            continue
        a = d * 1075
        long = r.uniform(150, 340)
        w.rod([a - UP * long * t + X * 30 * math.sin(3 * t + k) for t in np.linspace(0, 1, 6)], 17, 14, 50, JADE if k % 2 else GOLD, normal=-d, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            c = np.array([ix * 88.0, -462.0, iz * 88.0])
            if 520 < np.linalg.norm(c) < 1108:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "mud"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.42, base=1142, tall=92, wide=104, hole=lambda d: angle(d, DOOR) < 0.13)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "fish", "beak", "bird", "chick", "quill", "spoke", "bone", "tunnel", "root")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Riverbank", "cytoplasm": ("Minnow", "clumps"), "sky": "Burrow"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Minnow", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Kingfisher", "element": "Space", "count": 4},
]
HIVES = []
