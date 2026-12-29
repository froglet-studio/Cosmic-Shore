"""A cave in the side of an island, with a door so low that the sea has to breathe out before you can go in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, angle, line, Big

KEY = "liedown"
SEED = 3299
NAME = "You Have to Lie Down in the Boat"
DESCRIPTION = "The man says lie down. He says it in four languages. You lie down flat in the boat on top of somebody's sandwiches, and he gets hold of a chain, and he waits, and he looks at the sea, and it goes up, and it goes up, and then it goes down and he pulls. There is a bump. Then you are in, and nobody says anything. The water is lit up. It is lit from underneath, as if someone had left a lamp on at the bottom of the bath. There is another hole, a big one, below the water, where the sun comes in, and it has to come through the sea to get to you, and the sea keeps all of the other colours. If you put your hand in it turns silver. An emperor used to swim here. Now it is five minutes each. He sings, and it goes round and comes back better. Then he says lie down."
ORIGIN = {
    "maker": "a cliff, a hole above the water and a bigger hole below it",
    "today": "the best light sometimes comes from under your feet",
    "needs": "a domed dark roof with ripples of light all over it, a floor of bright water in rings with a big glowing arch underneath, one tiny bright door, and rowing boats with everybody lying down in them",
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

SEA = -250.0
DOOR = W.unit(np.array([-0.62, -0.10, -0.60]))


def ripples(w):
    """It is lit from underneath."""
    w.part = "ripple"
    for d in W.fibonacci(3300):
        if d[1] < -0.16 or d @ Z > 0.80 or angle(d, DOOR) < 0.17:
            continue
        a = math.sin(9 * d[0] + 2.2 * math.sin(5 * d[2] + 1)) + math.sin(8 * d[2] + 2.0 * math.sin(6 * d[1] + 3 * d[0]))
        net = abs(a) < 0.26
        u, v = W.tangent_pair(d)
        w.plate(d * (1080 if net else 1128 - 26 * abs(math.sin(4 * d[0]) * math.sin(5 * d[2]))), W.unit(d + u * 0.12 * math.sin(20 * d[0])), line(d, 5 * d[0] + 3 * d[2]), (34, 9, 66) if net else (72, 17, 76), (JADE if d[1] < 0.72 else GOLD) if net else W.BLUE)


def sea(w):
    w.part = "sea"
    for r in range(470, 1080, 46):
        n = int(math.tau * r / 84)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 46 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            if o @ Z > 0.72 and r > 780:
                continue
            c = math.cos(4 * f + r / 60)
            p = o * r + UP * (SEA + 13 * c)
            if np.linalg.norm(p) < 1120:
                w.plate(p, UP + o * 0.14 * math.sin(4 * f + r / 60), np.cross(UP, o), (37, 9, 78), JADE if (k * 3 + r // 46 * 2) % 5 < 2 else W.BLUE)
    w.part = "arch"                                             # a bigger hole below the water
    m = W.unit(np.array([DOOR[0], -0.42, DOOR[2]]))
    e = W.unit(np.cross(UP, m))
    n_ = np.cross(m, e)
    n_ = n_ if n_[1] > 0 else -n_
    for i in range(5):
        pts = [W.unit(m + e * (0.42 - 0.07 * i) * math.cos(b) + n_ * (0.30 - 0.05 * i) * math.sin(b)) * (1080 - 20 * i) for b in np.linspace(0, math.tau, 60)]
        w.rod(pts, 40, 12, 58, (GOLD, JADE, GOLD, JADE, GOLD)[i], normal=m, fill=0.94)
    w.part = "beam"
    for i in range(34):
        a, b = 0.34 * math.sin(i * 2.4) * math.sqrt((i + 1) / 34), 0.24 * math.cos(i * 2.4) * math.sqrt((i + 1) / 34)
        s = W.unit(m + e * a + n_ * b)
        go = W.unit(-m + UP * 0.10 + e * a * 0.9)
        for j in range(1, 10):
            p = s * 1050 + go * 70 * j
            if p[1] < SEA - 30 and 480 < np.linalg.norm(p) < 1120:
                w.plate(p, np.cross(go, UP), go, (12, 6, 62), GOLD if i % 3 == 0 else JADE)


def under(w):
    w.part = "deep"
    for d in W.fibonacci(1500):
        if d[1] < -0.30 and d @ Z < 0.80 and d @ W.unit(np.array([DOOR[0], -0.42, DOOR[2]])) < 0.90:
            n = W.unit(d + 0.14 * np.array([math.sin(31 * d[0]), math.sin(29 * d[1]), math.sin(37 * d[2])]))
            w.plate(d * 1125, n, line(d, 9 * d[0]), (90, 15, 96), RUBY if math.sin(6 * d[0] + 2) * math.sin(6 * d[2]) > 0.72 else W.BLUE)
    w.part = "door"
    e = W.unit(np.cross(UP, DOOR))
    for i in range(3):
        pts = [W.unit(DOOR + e * (0.15 - 0.035 * i) * math.cos(b) + UP * ((0.12 - 0.03 * i) * math.sin(b) - 0.02)) * 1100 for b in np.linspace(0, math.pi, 22)]
        w.rod(pts, 30, 12, 42, (RUBY, GOLD, GOLD)[i], normal=DOOR, fill=0.94)


def boat(w, c, go, team):
    """On top of somebody's sandwiches."""
    p, f, u, s = loose(c, UP, go)
    w.part = "boat"
    for y, k in ((0, 0.82), (22, 1.0)):
        for e in (-1, 1):
            w.rod([p(150 * t * k, y + 22 * abs(t) ** 3, 52 * k * (1 - abs(t) ** 2.4) * e) for t in np.linspace(-1, 1, 24)], 21, 10, 38, team if y else W.BLUE, normal=s * e, fill=0.94)
    for j in range(-3, 4):
        w.plate(p(36 * j, -8, 0), UP, s, (32, 8, 72 * (1 - abs(j / 4) ** 2)), GOLD)
    w.part = "lying down"
    for e in (-1, 1):
        limb(w, [p(-20, 14, 17 * e), p(52, 16, 17 * e)], 13, RUBY if team != RUBY else JADE, 20)
        ball(w, p(78, 20, 17 * e), 13, f, GOLD, 13, 6)
    w.part = "boatman"
    person(w, p(-88, 0, 0), UP, f, JADE if team != JADE else RUBY, k=1.15, arms=((1.0, 1.1), (1.0, 0.5)))


def build(w):
    for c, go, team, k in ((np.array([-590.0, SEA + 24, 440]), X * 0.7 + Z * 0.7, RUBY, 1.7), (np.array([560.0, SEA + 24, 250]), -X * 0.4 + Z, GOLD, 1.7), (np.array([-560.0, SEA + 24, -360]), DOOR, RUBY, 1.4), (np.array([330.0, SEA + 24, -640]), -X, GOLD, 1.5)):
        boat(Big(w, c, k), c, W.unit(go * np.array([1, 0, 1])), team)
    ripples(w)
    sea(w)
    under(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if abs(math.sin(7 * d[0] + 2 * math.sin(4 * d[2])) + math.sin(6 * d[2] + 2 * math.sin(5 * d[1]))) < 0.30 else GOLD if abs(d[1] + 0.56) < 0.05 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.70, 0.20)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 1060, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boatman", "lying down", "boat", "door", "arch", "beam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Holdthereins", "cytoplasm": ("Krill", "streams"), "sky": "Threehumps"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Dumbo", "element": "Time", "count": 4},
    {"species": "Octopus", "element": "Charge", "count": 4},
    {"species": "Seahorse", "element": "Space", "count": 2},
    {"species": "Swallow", "element": "Mass", "count": 3},
]
HIVES = []
