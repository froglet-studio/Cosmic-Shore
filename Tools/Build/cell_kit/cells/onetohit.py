"""A tank of water as big as a church, a long way under a mountain, with eleven thousand eyes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onetohit"
SEED = 2971
NAME = "They Are Waiting for One to Hit"
DESCRIPTION = "It is the cleanest water in the world. A man dropped a spanner in it once, and when they found it, years later, there was only the shape of a spanner. It is as dark as anything. All round the wall and on the top and on the bottom there are eyes, made of glass, as big as a beach ball, every one of them gold, and every one of them wide open. They are waiting for something that came out of a star. It is ever so small. There are a great many going by, there are a million million of them going through you now, and they do not so much as brush your sleeve. But every so often one of them hits. Then there is a little blue ring, on the one wall, for less than a blink. They write it down. Two people go round in a rubber boat with a cloth, and they do the glass, and they do not talk much."
ORIGIN = {
    "maker": "a mountain, a great deal of water, and some people who are very patient",
    "today": "the whole sky is going through you all the time, and hardly ever says so",
    "needs": "a tall round tank lined from top to bottom with rows of gold glass eyes, one ring of them lit up in another colour, a cone of light going out to it, and two people in a rubber boat",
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

WIDE, TALL = 880.0, 640.0
HIT = np.array([-250.0, 505.0, 240.0])                           # where it hit
GOING = W.unit(np.array([0.72, -0.30, -0.62]))


def lit(p):
    """A little blue ring, on the one wall."""
    o = W.unit(p - HIT)
    a = math.degrees(math.acos(float(np.clip(o @ GOING, -1, 1))))
    return 36 < a < 47


def bulb(w, p, inward):
    """Wide open."""
    on = lit(p)
    w.part = "lit eye" if on else "eye"
    w.ring(p + inward * 12, inward, 37, 22, 8, 6, RUBY if on else W.BLUE, fill=0.92)
    w.plate(p + inward * 30, inward, UP if abs(inward[1]) < 0.5 else X, (44, 16, 44), JADE if on else GOLD)


def tank(w):
    n = 54
    for j in range(13):
        y = -600 + 100 * j
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * WIDE + UP * y
            if W.unit(p) @ Z < 0.83:
                bulb(w, p, -o)
    for e in (-1, 1):
        for i in range(-9, 10):
            for j in range(-9, 10):
                x, z = 104 * (i + 0.5 * (j % 2)), 90 * j
                if math.hypot(x, z) < WIDE - 50:
                    bulb(w, np.array([x, e * (TALL + 30), z]), -UP * e)
    w.part = "frame"
    for y in range(-650, 651, 100):
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = X * math.cos(f) + Z * math.sin(f)
            if o @ Z < 0.86:
                w.plate(o * (WIDE + 14) + UP * y, -o, np.cross(UP, o), (9, 14, 94), W.BLUE)


def flash(w):
    """For less than a blink."""
    w.part = "flash"
    u, v = W.tangent_pair(GOING)
    for k in range(20):
        f = math.tau * k / 20
        o = W.unit(GOING * math.cos(math.radians(41.5)) + (u * math.cos(f) + v * math.sin(f)) * math.sin(math.radians(41.5)))
        for j in range(12):
            p = HIT + o * (70 + 92 * j)
            if math.hypot(p[0], p[2]) > WIDE - 60 or abs(p[1]) > TALL - 40 or np.linalg.norm(p) < 480:
                continue
            w.plate(p, np.cross(o, GOING), o, (8, 8, 60), JADE)
    w.part = "small thing"                                      # it came out of a star
    for j in range(1, 6):
        w.plate(HIT - GOING * 60 * j, np.cross(GOING, UP), GOING, (13, 13, 40), RUBY)


def boat(w):
    """They do the glass, and they do not talk much."""
    c = np.array([600.0, 300.0, 250.0])
    w.part = "boat"
    for r, y in ((0, 0), (0, 21)):
        pts = [c + X * 120 * math.cos(a) + Z * 66 * math.sin(a) + UP * y for a in np.linspace(0, math.tau, 40)]
        w.rod(pts, 24, 20, 31, RUBY, normal=UP, fill=0.95)
    for i in range(-3, 4):
        w.plate(c + X * 30 * i - UP * 14, UP, Z, (28, 8, 100), GOLD)
    w.part = "cleaner"
    person(w, c + X * 50 - UP * 6, UP, X, JADE, arms=((1.2, 0.8), (0.6, -0.4)))
    person(w, c - X * 50 - UP * 6, UP, X + Z, W.BLUE, arms=((0.7, -0.4), (0.7, -0.4)))
    w.part = "water"
    for r in (190, 262, 334):
        for k in range(int(r / 9)):
            f = math.tau * k / int(r / 9)
            p = c + X * r * math.cos(f) + Z * r * 0.7 * math.sin(f) - UP * 22
            if math.hypot(p[0], p[2]) < WIDE - 40 and np.linalg.norm(p) > 470 and k % 3:
                w.plate(p, UP, X * -math.sin(f) + Z * 0.7 * math.cos(f), (8, 6, 40), JADE)


def build(w):
    flash(w)
    boat(w)
    tank(w)
    w.part = "floor"                                            # the cleanest water in the world
    floor(w, W.unit(HIT), FLOOR, lambda d: RUBY if 0.90 < d @ W.unit(HIT) < 0.95 else JADE if int(math.acos(np.clip(d @ W.unit(HIT), -1, 1)) * 9) % 3 == 1 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(26):
        f = math.tau * (k + 0.25) / 26
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * (WIDE - 60) + UP * (-450 + 300 * (k % 4)), -o, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small thing", "lit eye", "flash", "boat", "cleaner")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Diatom", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Radiolarian", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Comet", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Copepod", "element": "Charge", "count": 3},
    {"species": "Salp", "element": "Space", "count": 4},
    {"species": "Dumbo", "element": "Mass", "count": 3},
]
HIVES = []
