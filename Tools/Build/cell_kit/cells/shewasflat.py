"""The inside of a balloon in a field at five in the morning, about half way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shewasflat"
SEED = 4721
NAME = "She Was Flat Ten Minutes Ago"
DESCRIPTION = "She came in a bag. They tipped her out on the wet grass and she was as flat as a pancake and as long as a street, and somebody walked all the way up the inside in their socks to look for holes. Then they put a big fan by the mouth, and she took a breath. She did not get up. She lay on her side and wobbled. You can stand in there when she is like that. It is all colours, and the sun comes in through the walls, and there is a shadow of a dog going along the outside. Then a man says stand back, and there is a roar, like a dragon clearing its throat, and there is fire in the door as long as a horse. Everybody jumps. They always say that they are not going to. The core is the hot bit. It does not know very much, but it knows which way is up. It is telling all of the rest of the air. There. Did you feel that? One of the ropes has just gone tight."
ORIGIN = {
    "maker": "some very thin cloth and a very big fire",
    "today": "if you are hot then go up",
    "needs": "the inside of an enormous balloon made of long curved stripes in three colours that all meet at the top, with seams between them and bands going round, a flap in the roof on cords, a round mouth with a burner in it and a long roaring flame, a big fan, a basket on its side, people holding ropes and leaning back, somebody in socks looking up, the shadow of a dog and three cows on the outside, birds going over, and in the middle a great curling ball of hot air with its tongues all going upwards",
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


def hot(w):
    """It knows which way is up."""
    w.part = "hot"
    def lick(x, y, d):
        a = math.atan2(d[2], d[0])
        edge = 0.42 * math.sin(5 * a + 3.4 * y) + 0.24 * math.sin(3 * a - 5.0 * y)
        h = y + 0.55 * edge
        return W.BLUE if h > 0.95 else RUBY if h > 0.40 else GOLD if h > -0.45 else (GOLD if h > -0.9 else JADE)
    coat(w, lick, 1200, 490, along=lambda d: UP + 0.35 * np.cross(UP, d))
    w.part = "tongue"
    for i in range(15):
        a = math.tau * i / 15
        la = 0.30 + 0.42 * (i % 3) / 2
        b = at(la, a)
        P = [b * 508]
        for q in range(1, 6):
            P.append(b * (508 + 13 * q) + UP * 46 * q + on_(a + math.pi / 2, 0, 1) * 26 * math.sin(1.5 * q + i))
        w.rod(P, 74, 20, 50, (GOLD, RUBY)[i % 2], normal=b, taper=lambda t: 1.1 * math.cos(1.35 * t))
    w.part = "crown"
    for i in range(7):
        a = math.tau * i / 7
        o = on_(a, 0, 1)
        L = 250 - 30 * (i % 3)
        P = [UP * (484 + L * t) + o * (110 * (1 - t) ** 1.3 + 14 * math.sin(6 * t + i)) for t in np.linspace(0, 1, 6)]
        w.rod(P, 80, 22, 50, (RUBY, GOLD, W.BLUE)[i % 3], normal=o, taper=lambda t: 1.1 - 1.0 * t)


MOUTH = W.unit(np.array([-0.62, -0.62, 0.30]))


def cloth(w):
    """It is all colours, and the sun comes in through the walls."""
    TOP = -MOUTH
    a0, b0 = W.tangent_pair(TOP)
    N = 24
    w.part = "gore"
    rows = 25
    for k in range(N):
        t = (JADE, W.BLUE, GOLD, W.BLUE, RUBY, W.BLUE)[k % 6]
        for q in range(rows):
            la = 0.20 + (math.pi - 0.56) * (q + 0.5) / rows
            g = math.tau * (k + 0.5) / N
            o = a0 * math.cos(g) + b0 * math.sin(g)
            d = TOP * math.cos(la) + o * math.sin(la)
            if d @ Z > 0.82:
                continue
            wob = 26 * math.sin(3 * la + 0.6 * k) + 13 * math.cos(math.pi * k)
            band = q in (6, 14)
            w.plate(d * (1112 - wob), d, TOP * -math.sin(la) + o * math.cos(la), (math.tau * 1100 * math.sin(la) / N * 0.90, 12, (math.pi - 0.56) * 1100 / rows * 0.94), t if not band else (GOLD if t != GOLD else RUBY))
    w.part = "vent"                                                  # a flap in the roof, on cords
    w.ring(TOP * 1070, TOP, 148, 40, 22, 14, JADE)
    for k in range(8):
        g = math.tau * k / 8
        o = a0 * math.cos(g) + b0 * math.sin(g)
        w.rod([TOP * 1060 + o * 130, TOP * 940 + o * 40, TOP * 820], 7, 7, 60, W.BLUE, normal=np.cross(TOP, o))
    w.part = "mouth"
    a, b = W.tangent_pair(MOUTH)
    for R, r_, t in ((262, 1010, JADE), (250, 960, W.BLUE)):
        m = int(math.tau * R / 70)
        for k in range(m):
            g = math.tau * k / m
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(MOUTH * r_ + o * R, o, np.cross(MOUTH, o), (44, 22, 64), t)
    w.part = "burner"                                                # as long as a horse
    for e in (-1, 1):
        c = a * 62 * e
        for q, R in enumerate((46, 46, 36)):
            w.ring(MOUTH * (1060 - 34 * q) + c, MOUTH, R, 30, 15, 10, RUBY)
        for z in range(4):
            g = math.tau * z / 4
            o = a * math.cos(g) + b * math.sin(g)
            w.rod([MOUTH * 960 + c + o * 24, MOUTH * 850 + c + o * 42, MOUTH * 730 + c + o * 24, MOUTH * 610 + c * 0.6 + o * 4], 44, 16, 62, GOLD if z % 2 else RUBY, normal=o, taper=lambda t: 1.2 - 0.85 * t)


def field(w):
    w.part = "crew"                                                  # leaning back
    for i, (x, z, f) in enumerate(((430, 640, (-1, 0, -0.2)), (560, 520, (-1, 0, -0.1)), (680, 380, (-1, 0, 0.0)))):
        up = W.unit(np.array([0.45, 0.9, 0.05]))
        c = np.array([x * 1.0, -640.0 + 26 * i, z * 1.0])
        person(w, c, up, W.unit(np.array(f, float)), (RUBY, JADE, GOLD)[i], k=2.0, arms=((1.3, 0.3), (1.2, 0.1)))
    w.part = "rope"
    w.rod([np.array([760.0, -540, 330]), np.array([430.0, -490, 600]), np.array([330.0, -460, 660]), np.array([240.0, -300, 860])], 11, 11, 66, GOLD, normal=UP)
    w.part = "socks"                                                 # looking for holes
    c = np.array([40.0, -800.0, 560.0])
    person(w, c, W.unit(np.array([0, 0.93, 0.35])), W.unit(np.array([0.7, 0, -0.5])), W.BLUE, k=2.1, arms=((0.3, 1.5), (0.6, -0.4)))
    for e in (-1, 1):
        w.plate(c + X * 19 * e + UP * 4 + Z * 16, UP, Z, (22, 15, 52), RUBY)
    w.part = "shadow"                                                # of a dog, and three cows
    def beast(d, k, t, long_=1.0, horn=False):
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        c = d * 1046
        for x in (-1, 0, 1):
            w.plate(c + s * 48 * x * k * long_, d, s, (56 * k, 13, 45 * k * long_), t)
        w.plate(c + s * 104 * k * long_ + v * 36 * k, d, s, (38 * k, 13, 52 * k), t)
        for x in (-62, -34, 34, 62):
            w.plate(c + s * x * k * long_ - v * 58 * k, d, v, (13 * k, 13, 56 * k), t)
        w.plate(c - s * 96 * k * long_ + v * (6 if horn else 38) * k, d, W.unit(v * (-1 if horn else 1) - s * 0.5), (9 * k, 13, 66 * k), t)
        for e in (-1, 1):
            w.plate(c + s * (96 + 18 * e) * k * long_ + v * 68 * k, d, W.unit(v + s * 0.5 * e), (10 * k, 13, 28 * k), t)
    for la, a, k, h in ((-0.06, 0.62, 1.15, False), (0.02, 3.55, 1.6, True), (-0.10, 4.10, 1.7, True), (0.03, 5.45, 1.55, True)):
        beast(at(la, a), k, RUBY if not h else JADE, 1.0, h)
    w.part = "bird"
    for i in range(9):
        d = at(0.62 + 0.045 * abs(i - 4), 2.35 + 0.115 * i + 2.2)
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        for e in (-1, 1):
            w.plate(d * 1040 + s * 30 * e + v * 10, d, W.unit(s * e + v * 0.45), (15, 10, 62), GOLD)
    w.part = "basket"
    p, f, u, s = loose(np.array([-330.0, -690.0, 640.0]), W.unit(np.array([0.1, 0.92, 0.3])), X)
    for i in range(4):
        for e in (-1, 1):
            w.plate(p(-66 + 44 * i, 50, 62 * e), s, f, (100, 14, 41), GOLD if i % 2 else JADE)
            w.plate(p(-66 + 44 * i, 50 + 56 * e), u, f, (120, 14, 41), JADE if i % 2 else GOLD)


def build(w):
    hot(w)
    field(w)
    cloth(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hot", "tongue", "crown", "gore", "vent", "mouth", "burner", "crew", "rope", "socks", "shadow", "bird", "basket")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Hourglasses", "cytoplasm": ("Overthehills", "rays"), "sky": "Dawn"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
