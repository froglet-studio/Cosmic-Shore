"""A burrow in a hill, with a wombat in it, and what the wombat has done."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, stare, line

KEY = "doesthemsquare"
SEED = 3697
NAME = "He Does Them Square"
DESCRIPTION = "There is only one animal in the world that does this. It is not a big animal. It lives in a hole and it eats grass, and it is a wombat, and every night it does about a hundred, and every one of them is square. They are not nearly square. They have got corners. Some very clever people went into it for years, with a tape measure. It is so that they do not roll away. He puts one on a rock, and he puts one on a log, and he put one on top of a toadstool once and it stayed there, and then everybody who comes past knows who lives here. The core is the wombat. He has never seen what the fuss is about. He has heard that other animals do round ones, and he does not like to say anything, but he does wonder how they stack them."
ORIGIN = {
    "maker": "one very long gut and some dry grass",
    "today": "you can sign your name with anything",
    "needs": "a round burrow with roots coming through, hundreds of neat square blocks piled in towers and steps and pyramids and balanced on rocks and logs and toadstools, people with a tape measure, and one broad flat calm face with a very large nose",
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


def brick(w, c, up, fwd, s, team):
    """They have got corners."""
    q, f, u, r = loose(c, up, fwd)
    for a, b in ((u, f), (f, u), (-f, u), (r, u), (-r, u)):
        w.plate(np.asarray(c, float) + a * (s / 2 - 5), a, b, (s * 0.86, 10, s * 0.86), team)


def pile(w, c, up, fwd, s, rows, team, other):
    """How they stack them."""
    q, f, u, r = loose(c, up, fwd)
    for y in range(rows):
        m = rows - y
        for a in range(m):
            for b in range(m):
                if 0 < a < m - 1 and 0 < b < m - 1:
                    continue
                brick(w, q((a - (m - 1) / 2) * s * 1.04, (y + 0.5) * s * 1.02, (b - (m - 1) / 2) * s * 1.04), up, fwd, s, team if (a + b + y) % 3 else other)


def toadstool(w, c, up, k, team):
    p, f, u, s = loose(c, up, FACE + X * 0.2)
    limb(w, [p(0, 0), p(8 * k, 60 * k), p(0, 120 * k)], 22 * k, W.BLUE, 30 * k, lambda t: 1.15 - 0.3 * t)
    ball(w, p(0, 118 * k), 82 * k, u, team, 27 * k, 11, tall=0.6, skip=lambda o, u=u: o @ u < 0.02)
    return p(0, 176 * k)


def yard(w):
    """He puts one on a rock, and he puts one on a log."""
    n = 0
    for d in W.fibonacci(74):
        if d @ Z > 0.68:
            continue
        up = -d
        c = d * 1112
        team = (GOLD, RUBY, JADE)[n % 3]
        other = (GOLD, RUBY, JADE)[(n + 1) % 3]
        fw = line(d, 1.3 * n)
        kind = n % 4
        w.part = "block"
        if kind == 0:
            pile(w, c, up, fw, 66, 3, team, other)
        elif kind == 1:
            for y in range(4):
                brick(w, c + up * (34 + 68 * y), up, W.unit(fw + np.cross(up, fw) * 0.35 * math.sin(2 * y + n)), 66, team if y % 2 else other)
        elif kind == 2:
            w.part = "toadstool"
            top = toadstool(w, c, up, 1.0, team)
            w.part = "block"
            brick(w, top + up * 26, up, fw, 62, other)
        else:
            w.part = "stone"
            ball(w, c + up * 24, 82, up, W.BLUE, 36, 13, tall=0.7)
            w.part = "block"
            for g in (-1, 0, 1):
                brick(w, c + up * (108 + 10 * (g == 0)) + fw * 64 * g, up, fw, 54, team if g else other)
        n += 1


def roots(w):
    w.part = "root"
    r = np.random.default_rng(4)
    for k in range(26):
        lo = math.tau * (k + 0.5) / 26
        d = at(r.uniform(0.55, 1.1), lo)
        if d @ Z > 0.7:
            continue
        a = d * 1120
        pts = [a - UP * 250 * t * (0.6 + 0.4 * math.sin(k)) - d * 90 * t + np.cross(UP, d) * 46 * math.sin(4 * t + k) for t in np.linspace(0, 1, 12)]
        limb(w, pts, 19, JADE if k % 2 else W.BLUE, 34, lambda t: 1.2 - 0.95 * t)


def wombat(w):
    """He does not like to say anything."""
    s = np.cross(UP, FACE)
    w.part = "nose"
    p, o = spot(FACE, 0, 0.06, 470)
    for row in range(5):
        y = 74 - 37 * row
        wd = (74, 100, 104, 84, 46)[row]
        m = max(1, int(round(2 * wd / 42)))
        for q in range(m):
            x = (q - (m - 1) / 2) * 2 * wd / m
            hole = row == 3 and abs(abs(x) - 42) < 24
            w.plate(p + s * x + UP * y + o * (52 - 0.0022 * (x * x + y * y)), W.unit(o + s * x * 0.004 + UP * y * 0.004), UP, (2 * wd / m * 0.92, 22, 34), GOLD if hole else RUBY)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.50 * e, 0.30, ((18, W.BLUE, 25), (46, GOLD, 25)), lift=488)
        arc(w, FACE, UP, [(0.36 * e, 0.50), (0.52 * e, 0.52), (0.66 * e, 0.44)], 24, 18, RUBY, lift=486)
        arc(w, FACE, UP, [(0.03 * e, -0.24), (0.16 * e, -0.34), (0.32 * e, -0.31)], 22, 18, RUBY, lift=486)
        # small round ears
        c = W.unit(FACE * 0.35 + s * 0.62 * e + UP * 0.78) * 500
        n = W.unit(FACE + s * 0.3 * e)
        for r0, team in ((26, RUBY), (58, GOLD), (88, GOLD)):
            w.ring(c + UP * 30, n, r0, 30, 16, max(6, int(r0 / 5)), team, face="axis")
        for q in range(5):                                       # whiskers
            a, _ = spot(FACE, 0.27 * e, -0.02 - 0.06 * q, 494)
            w.rod([a, a + s * e * 128 + FACE * 26 - UP * (22 * q - 20)], 7, 7, 64, JADE, normal=FACE)
        w.part = "paw"
        q0 = W.unit(FACE * 0.80 + s * 0.52 * e - UP * 0.62) * 486
        ball(w, q0, 84, W.unit(q0), GOLD, 34, 13, skip=lambda o, q0=q0: o @ W.unit(q0) < -0.1)
        for t in (-1, 0, 1):
            w.rod([q0 + s * 40 * t + FACE * 74 - UP * 16, q0 + s * 44 * t + FACE * 128 - UP * 48], 16, 14, 30, RUBY, normal=UP, taper=lambda v: 1.1 - 0.6 * v)
        w.part = "face"


def clever(w):
    """Some very clever people went into it for years, with a tape measure."""
    w.part = "people"
    c = np.array([-470.0, -650, 530])
    brick(w, c + UP * 60, UP, W.unit(X + Z * 0.4), 120, GOLD)
    person(w, c + np.array([-130.0, -30, 40]), UP, X, JADE, RUBY, 1.7, ((1.2, 0.2), (0.9, 0.7)))
    person(w, c + np.array([140.0, -30, 60]), UP, -X, RUBY, JADE, 1.7, ((1.2, 0.2), (0.4, -0.8)))
    w.part = "tape"
    w.rod([c + np.array([-70.0, 126, 76]), c + np.array([80.0, 126, 88])], 16, 8, 24, JADE, normal=UP)
    w.part = "people"
    person(w, np.array([480.0, -680, 520]), UP, W.unit(-X + Z * 0.3), JADE, GOLD, 1.7, ((0.6, 1.0), (0.8, 0.6)))
    w.part = "block"
    pile(w, np.array([640.0, -690, 400]), UP, X, 84, 3, GOLD, RUBY)


def build(w):
    wombat(w)
    clever(w)
    yard(w)
    roots(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1138, tall=92, wide=104, bump=lambda d: 12 * (math.sin(9 * d[0]) * math.sin(8 * d[1]) > 0.3))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose", "face", "paw", "people", "tape", "block", "toadstool", "stone", "root")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Roots", "cytoplasm": ("Barb", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
