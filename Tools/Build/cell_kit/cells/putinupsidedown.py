"""Under a flower bed, in January, with nobody saying anything."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "putinupsidedown"
SEED = 4703
NAME = "He Was Put In Upside Down"
DESCRIPTION = "It is dark and it is cold and there is a lid of frost on it. They were all put in on the same day in October by somebody quite small with a spoon. They have got their roots down. They have got a bit of green on the top, wrapped up tight, and they are not to move until they are told. You can tell when it is time. It gets a bit warmer on your left ear. The worm has gone deep. The mole has been past twice and said sorry both times. There is a beetle asleep, and a marble, and half a plate, and a very old penny with a queen on it. There is a robin up there, you can hear his feet. The core is the one in the middle. He was put in upside down. It was an accident. He has thought about it all winter, and his plan is to go down a bit, and then round, and then up. He will be about three weeks late. He is going to be the red one, and he has not told anybody."
ORIGIN = {
    "maker": "somebody quite small, with a spoon",
    "today": "if you are upside down then go round",
    "needs": "the underneath of a garden with a crust of frost and grass roots overhead, dozens of fat round tulip bulbs hanging in the soil in their papery coats with white roots below and a green tip above, layers of dark and pale earth with pebbles in, a mole in its tunnel with its hands out, a long worm in loops, a curled up beetle, a marble, a broken plate, a penny, a buried spoon, bird feet on the frost, and in the middle an enormous striped bulb with its roots on the top and one green shoot that comes out of the bottom and is already bending round",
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


def late(w):
    """Down a bit, and then round, and then up."""
    w.part = "coat"
    for k in range(18):                                              # papery stripes from end to end
        a0 = math.tau * k / 18
        for q in range(13):
            la = 1.30 - 2.60 * (q + 0.5) / 13
            a = a0 + 0.05 * math.sin(2 * la)
            d = at(la, a)
            fat = 1.0 + 0.06 * math.cos(la)
            nxt = at(la - 0.05, a)
            w.plate(d * 482 * fat, d, d - nxt, (math.tau * 482 * math.cos(la) / 18 * 0.90 + 4, 17, 92), (RUBY, W.BLUE, GOLD)[k % 3])
    w.part = "root"                                                  # on the top
    for i in range(22):
        a = 2.39996 * i
        r_ = 34 + 9.5 * i
        L = 170 + 60 * math.sin(2.1 * i)
        b = on_(a, math.sqrt(max(0, 500 ** 2 - r_ * r_)) + 8, r_)
        o = on_(a, 0, 1)
        w.rod([b, b + UP * L * 0.35 + o * 34, b + UP * L * 0.62 + o * 96, b + UP * L * 0.45 + o * 160], 24, 18, 52, GOLD, normal=np.cross(UP, o), taper=lambda t: 1.2 - 0.75 * t)
    w.part = "shoot"
    P = [-UP * 505, -UP * 580, -UP * 640 + X * 60 + Z * 30, -UP * 636 + X * 200 + Z * 90, -UP * 560 + X * 330 + Z * 150, -UP * 420 + X * 440 + Z * 210, -UP * 250 + X * 520 + Z * 250]
    limb(w, P, 46, JADE, 46, taper=lambda t: 1.15 - 0.55 * t)
    e = P[-1]
    o = W.unit(P[-1] - P[-2])
    s = W.unit(np.cross(o, Z))
    for z in (-1, 1):                                                # two leaves, wrapped up tight
        for q in range(4):
            w.plate(e + o * (30 + 44 * q) + s * z * (30 - 5 * q), W.unit(s * z + Z * 0.4), W.unit(o - s * z * 0.1), (56 - 11 * q, 11, 46), JADE)
    for q in range(3):
        w.plate(e + o * (66 + 40 * q), Z, o, (38 - 10 * q, 30 - 8 * q, 38), RUBY)


def bulb(w, c, k, t, i):
    w.part = "bulb"
    for q in range(6):
        la = -1.2 + 2.4 * (q + 0.5) / 6
        R = 62 * k * math.cos(la) * (1.05 if la < 0 else 1.0)
        w.ring(c + UP * 74 * k * math.sin(la), UP, R + 3, 27 * k, 11 * k, max(6, int(math.tau * R / 34)), t if q % 2 else (GOLD if t != GOLD else RUBY))
    w.part = "tip"
    for q in range(3):
        w.plate(c + UP * (92 + 27 * q) * k, X, UP, ((26 - 7 * q) * k, (24 - 6 * q) * k, 27 * k), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 106 * k + X * 19 * e * k, W.unit(X * e + UP * 0.2), W.unit(UP + X * 0.3 * e), (20 * k, 7, 62 * k), JADE)
    w.part = "hair"
    for q in range(6):
        g = math.tau * q / 6 + i
        o = np.array([math.cos(g), 0, math.sin(g)])
        w.rod([c - UP * 74 * k + o * 14 * k, c - UP * 118 * k + o * 34 * k, c - UP * 168 * k + o * (38 + 14 * math.sin(3 * g)) * k], 7, 7, 46 * k, W.BLUE, normal=np.cross(UP, o))


def bed(w):
    n = 0
    for j, (y, R) in enumerate(((330, 800), (40, 880), (-260, 850))):
        m = (9, 11, 10)[j]
        for i in range(m):
            a = math.tau * (i + 0.37 * j) / m + 0.1
            if math.sin(a) > (0.80 if j != 1 else 0.86):
                continue
            n += 1
            bulb(w, on_(a, y + 36 * math.sin(2.3 * n), R), 1.05 + 0.25 * ((n * 0.618) % 1), (RUBY, GOLD, RUBY)[n % 3], n)
    w.part = "earth"                                                 # dark and pale
    courses(w, lambda d, i, k: JADE if (i in (5, 14)) and k % 3 else W.BLUE, base=1148, tall=100, wide=132, bump=lambda d: 14 * math.sin(5 * d[0] + 2 * d[2]))
    w.part = "frost"
    for i in range(150):
        r_ = 880 * math.sqrt((i + 0.5) / 150)
        c = on_(2.39996 * i, 0, r_)
        c[1] = math.sqrt(max(0, 1080 ** 2 - r_ * r_)) - 10
        if W.unit(c) @ Z > 0.78:
            continue
        w.plate(c, W.unit(c), on_(1.3 * i, 0, 1), (60, 13, 70), W.BLUE)
        if i % 3 == 0:                                               # grass roots
            w.rod([c - UP * 14, c - UP * 70 + X * 9 * math.sin(i), c - UP * 130 + X * 22 * math.sin(2 * i)], 8, 7, 50, JADE, normal=Z, taper=lambda t: 1.2 - 0.8 * t)


def neighbours(w):
    w.part = "mole"
    p, f, u, s = loose(np.array([-600.0, -480.0, 480.0]), UP, W.unit(np.array([0.85, 0, 0.4])))
    ball(w, p(-30, 40), 86, f, RUBY, 34, 14, tall=1.35)
    for q in range(3):
        w.ring(p(98 + 26 * q, 30), f, 27 - 8 * q, 25, 15, 8, GOLD if q == 2 else RUBY)
    for e in (-1, 1):
        w.plate(p(64, 24, 98 * e), f, s, (64, 14, 60), GOLD)
        for z in range(5):
            w.plate(p(66, 24 + 17 * (z - 2), 146 * e), f, W.unit(s * e + u * 0.22 * (z - 2)), (9, 10, 34), GOLD)
    for x in (-190, -120):
        w.ring(p(x, 40), f, 142, 40, 18, 15, JADE)
    w.part = "worm"
    pts = []
    for q in range(40):
        t = q / 39
        a = 2.6 + 3.6 * t
        pts.append(on_(a, -620 + 74 * math.sin(11 * t), 720 + 60 * math.cos(11 * t)))
    limb(w, pts, 21, GOLD, 30, taper=lambda t: 0.7 + 0.4 * math.sin(math.pi * t))
    w.part = "penny"
    n = W.unit(np.array([-0.4, 0.2, 0.9]))
    c = np.array([530.0, -540.0, 470.0])
    for R, t in ((84, GOLD), (56, W.BLUE), (30, GOLD)):
        w.ring(c, n, R, 17, 24, int(math.tau * R / 32), t)
    w.part = "plate"
    c, n = np.array([330.0, -700.0, 560.0]), W.unit(np.array([-0.2, 0.75, 0.6]))
    a, b = W.tangent_pair(n)
    for R, t in ((108, JADE), (74, W.BLUE), (40, JADE)):
        m = int(math.pi * R / 34)
        for k in range(m):
            g = math.pi * (k + 0.5) / m
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(c + o * R, n, np.cross(n, o), (30, 12, 31), t)
    w.part = "marble"
    ball(w, np.array([-330.0, -700.0, 560.0]), 50, UP, lambda o: JADE if math.sin(5 * o[0] + 4 * o[1]) > 0.2 else GOLD, 25, 11)
    w.part = "spoon"
    p, f, u, s = loose(np.array([20.0, -800.0, 520.0]), W.unit(np.array([0, 0.9, 0.45])), X)
    w.rod([p(-170, 0), p(30, 0)], 19, 13, 50, W.BLUE, normal=u)
    w.ring(p(86, 0), u, 44, 13, 30, 11, W.BLUE)


def build(w):
    late(w)
    neighbours(w)
    bed(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat", "root", "shoot", "bulb", "tip", "hair", "earth", "frost", "mole", "worm", "penny", "plate", "marble", "spoon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Stitches", "cytoplasm": ("Daisychain", "braid"), "sky": "Horizon"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Centipede", "element": "Mass", "count": 2},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
