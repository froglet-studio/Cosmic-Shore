"""A cave in the south of somewhere, with your torch pointing up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "onceiling"
SEED = 4027
NAME = "Somebody Has Walked Across the Ceiling"
DESCRIPTION = "Do not look at the floor. There is nothing on the floor. Look up. They go right across, one, two, one, two, as long as a bath, and each of them has got three toes and a heel. It weighed as much as eight buses. It did not weigh anything on the ceiling. What it was, was this. There was a beach. It was a nice day, and it was a hundred and sixty million years ago, and something went for a walk down to the water and stood about, and went back. Then the tide came in with some mud, very gently, and filled up the holes. The mud went hard. The beach went soft, and washed away, and here you are, underneath, looking at the bottoms of its feet. The core is a pebble that it trod on. It has been thinking about it ever since. It says that there was a little one as well, and that the little one was running to keep up."
ORIGIN = {
    "maker": "a beach, a nice day and something very heavy",
    "today": "if you look up then you will see where somebody has been",
    "needs": "a wide low cave with enormous three toed footprints standing out of the roof in two long lines, a line of very small ones hurrying along beside, ripples from an old beach all over the ceiling, somebody lying on their back with a lamp, somebody on a ladder with a tape measure, a pool with the prints upside down in it again, and old shells",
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


GROUND = -520.0


def print_(w, d, way_, big, team, left):
    """Three toes and a heel."""
    n = -W.unit(d)
    v = W.unit(way_ - n * float(way_ @ n))
    s = np.cross(v, n) * (1 if left else -1)
    c = W.unit(d) * 1040
    w.part = "print"
    w.ring(c - v * 0.34 * big, n, 0.20 * big, 0.17 * big, 40, 11, team)
    w.ring(c - v * 0.34 * big - n * 4, n, 0.07 * big, 0.13 * big, 44, 5, team)
    for g, long in ((-0.62, 0.50), (0.0, 0.66), (0.62, 0.50)):
        t = W.unit(v * math.cos(g) + s * math.sin(g))
        a = c - v * 0.20 * big + s * 0.17 * big * math.sin(g)
        w.rod([a + t * long * big * q for q in (0.08, 0.4, 0.72, 1.0)], 0.21 * big, 42, 0.20 * big, team, normal=n, taper=lambda q: 1.0 - 0.45 * q)
        w.part = "claw"
        e = a + t * long * big * 1.10
        w.plate(e, n, t, (0.09 * big, 34, 0.12 * big), GOLD if team != GOLD else RUBY)
        w.part = "print"


def walk(w):
    """One, two, one, two."""
    for k in range(9):                                               # the big one, out of the back of the cave and over your head
        t = -1.18 + 0.262 * k
        x = 0.23 * (1 if k % 2 else -1) + 0.10
        d = np.array([x + 0.12 * math.sin(2 * t), math.cos(t), math.sin(t)])
        if W.unit(d) @ Z < 0.80:
            print_(w, d, np.array([0.05, -math.sin(t), math.cos(t)]), 300, GOLD, k % 2)
    for k in range(17):                                              # and the little one, running
        t = -1.16 + 0.132 * k
        x = 0.62 + 0.075 * (1 if k % 2 else -1) + 0.05 * math.sin(3 * t)
        d = np.array([x, math.cos(t) * 0.86, math.sin(t)])
        if W.unit(d) @ Z < 0.80:
            print_(w, d, np.array([0.0, -math.sin(t), math.cos(t)]), 118, RUBY, k % 2)
    for k in range(7):                                               # somebody else, going the other way
        t = 0.55 - 0.27 * k
        d = np.array([-0.86 + 0.10 * (1 if k % 2 else -1), 0.62, 0.9 * math.sin(t)])
        if W.unit(d) @ Z < 0.80:
            print_(w, d, np.array([-0.2, 0.1, -1.0]), 190, JADE, k % 2)


def visitors(w):
    """Look up."""
    foot = np.array([-590.0, GROUND, 420.0])
    k = 2.2
    w.part = "person"
    f, s = W.unit(np.array([0.9, 0, 0.1])), W.unit(np.array([-0.1, 0, 0.9]))
    p = lambda a, b, d=0.0: foot + (f * a + UP * b + s * d) * k
    limb(w, [p(-30, 13), p(24, 13)], 15 * k, JADE, 17 * k)
    ball(w, p(46, 16), 13 * k, UP, GOLD, 11 * k, 9)
    for e in (-1, 1):
        limb(w, [p(-34, 11, 9 * e), p(-62, 26 if e > 0 else 11, 9 * e), p(-88, 9, 9 * e)], 8 * k, W.BLUE, 17 * k)
    limb(w, [p(18, 20, 14), p(24, 50, 16), p(20, 74, 12)], 6 * k, JADE, 15 * k)
    w.part = "torch"
    c = p(20, 84, 12)
    d = W.unit(np.array([0.25, 1.0, -0.25]))
    for q in range(6):
        w.ring(c + d * (24 + 62 * q), d, 14 + 15 * q, 10, 9, 7 + 2 * q, GOLD if q % 2 == 0 else JADE)
    w.part = "ladder"
    a, b = np.array([640.0, GROUND, 260.0]), np.array([560.0, 520.0, -60.0])
    t = W.unit(np.cross(b - a, UP))
    n = W.unit(np.cross(t, b - a))
    for e in (-1, 1):
        w.rod([a + t * 50 * e, b + t * 38 * e], 18, 16, 84, RUBY, normal=n)
    for q in np.linspace(0.05, 0.95, 14):
        w.plate(a + (b - a) * q, n, t, (15, 14, 74), RUBY)
    person(w, a + (b - a) * 0.72 + n * 30 * (1 if n[1] > 0 else -1), UP, W.unit((b - a) * np.array([1, 0, 1])), JADE, k=1.9, arms=((0.6, 1.4), (0.8, 1.0)))
    w.part = "tape"
    e = a + (b - a) * 0.72 + UP * 190
    w.rod([e, e + UP * 90 + X * 80 - Z * 90, e + UP * 170 + X * 40 - Z * 230], 21, 8, 44, GOLD, normal=UP)


def beach(w):
    """There was a beach."""
    w.part = "ripple"
    for i in range(-9, 10):
        pts = []
        for q in np.linspace(-1.15, 1.15, 34):
            z = i * 0.118 + 0.026 * math.sin(5.5 * q + 0.8 * i)
            d = W.unit(np.array([math.sin(q), math.cos(q), z]))
            if d[1] > 0.10:
                pts.append(d * 1098)
        w.rod(pts, 40, 26, 66, W.BLUE if i % 3 else JADE, normal=lambda q: W.unit(q))
    w.part = "roof"
    for d in W.fibonacci(2500):
        if d[1] > -0.05 and d @ Z < 0.80:
            w.plate(d * 1142, d, np.cross(d, Z), (72, 14, 76), W.BLUE)
    w.part = "shell"
    r = np.random.default_rng(2)
    for i in range(11):
        a = 0.4 + 0.571 * i
        d = W.unit(np.array([math.cos(a), r.uniform(-0.12, 0.30), math.sin(a)]))
        if d @ Z > 0.70:
            continue
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        c = d * 1050
        for q in range(7):
            g = -1.2 + 0.4 * q
            t = v * math.cos(g) + s * math.sin(g)
            w.rod([c - v * 34 + t * 14, c - v * 34 + t * 96], 25, 16, 40, (GOLD, RUBY, JADE)[i % 3], normal=d, taper=lambda t: 0.6 + 0.55 * t)


def pool(w):
    """The prints upside down in it again."""
    w.part = "pool"
    for r in range(6, 12):
        n = int(math.tau * r * 88 / 100)
        for k in range(n):
            a = math.tau * (k + 0.5 * (r % 2)) / n
            c = np.array([r * 88 * math.cos(a), GROUND - 18, r * 88 * math.sin(a)])
            if np.linalg.norm(c) < 1105:
                w.plate(c, UP, W.unit(c * np.array([1, 0, 1])), (94, 15, 82), W.BLUE if r > 7 or k % 4 else JADE)
    w.part = "stone"
    rr = np.random.default_rng(6)
    for d in W.fibonacci(900):
        if d[1] < -0.40 and d @ Z < 0.80:
            w.plate(d * (1135 - 20 * rr.random()), W.unit(d + rr.normal(0, 0.12, 3)), X, (96, 18, 100), W.BLUE)
    w.part = "drip"
    for k in range(20):
        a = 0.45 + math.tau * k / 20
        o = np.array([math.cos(a), 0, math.sin(a)])
        if o @ Z > 0.78:
            continue
        w.rod([o * 1010 + UP * GROUND, o * 1000 + UP * (GROUND + 70 + 60 * (k % 3))], 52, 40, 48, GOLD if k % 4 == 0 else W.BLUE, normal=o, taper=lambda t: 1.1 - 0.75 * t)


def pebble(w):
    """It has been thinking about it ever since."""
    for e in (-1, 1):
        stare(w, FACE, UP, 0.23 * e, 0.12, [(16, RUBY, 30), (44, JADE, 24)], lid=0.35, colour=GOLD)
    s = np.cross(UP, FACE)
    w.part = "face"
    arc(w, FACE, UP, [(-0.14, -0.17), (-0.05, -0.19), (0.05, -0.17), (0.14, -0.13)], 20, 18, RUBY, lift=488)
    w.part = "dent"                                                  # where it was trodden on
    c = W.unit(UP + FACE * 0.55)
    v = W.unit(FACE - c * float(FACE @ c))
    g0 = np.cross(v, c)
    w.ring(c * 492, c, 66, 40, 22, 12, GOLD)
    for g in (-0.7, 0.0, 0.7):
        t = v * math.cos(g) + g0 * math.sin(g)
        w.rod([W.unit(c + t * q) * 492 for q in (0.24, 0.34, 0.44, 0.54)], 52, 22, 44, GOLD, normal=lambda q: W.unit(q), taper=lambda q: 1.0 - 0.4 * q)
    w.part = "stripe"
    n = W.unit(UP * 0.5 + s)
    w.ring(n * 484 * math.sin(-0.62), n, 484 * math.cos(-0.62), 52, 20, 44, W.BLUE)
    w.ring(n * 484 * math.sin(-0.86), n, 484 * math.cos(-0.86), 40, 20, 36, JADE)


def build(w):
    pebble(w)
    walk(w)
    visitors(w)
    beach(w)
    pool(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: RUBY if d @ Z < -0.5 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "dent", "stripe", "print", "claw", "torch", "tape", "ladder", "shell", "ripple", "drip")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Ripples", "cytoplasm": ("Spore", "even"), "sky": "Bonfires"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Ammon", "element": "Mass", "count": 4},
    {"species": "Salamander", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
