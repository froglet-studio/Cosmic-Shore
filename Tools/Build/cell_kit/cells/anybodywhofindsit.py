"""A long way past the last planet, on the side of a small machine that is not coming back."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "anybodywhofindsit"
SEED = 5223
NAME = "To Whoever Finds This, Hello from Everybody"
DESCRIPTION = "There was a bit of room left on it. So somebody said that they ought to put a letter in, and they had six weeks to do it, and it had to be from everybody. They made a record out of gold. It has got hello on it in fifty-five languages. One of them says, have you eaten yet. It has got a whale, and rain, and somebody laughing, and a train, and a kiss, and the kiss took ages, because it kept on not sounding like one. It has got a very old tune on a flute, and Bach, and a man with a guitar who was poor and blind and had nowhere to sleep, and now he is the furthest away of anybody. It has got an hour of a woman who was thinking, with wires on her head. She was meant to think about history, and she did, and then at the end she thought about somebody she had just that week decided to marry. There is a needle in the box, and a drawing of how to do it. It will be forty thousand years before it is near anything. They knew that nobody would find it. They did not leave it off for that. The core is where it was posted from."
ORIGIN = {
    "maker": "six people, in six weeks",
    "today": "if there is a bit of room left then say hello",
    "needs": "the dark, with a great many stars in it, a golden record as wide as a field, with grooves going round and round, a small blue and green world in the middle of it where the label would be, an arm with a needle just coming down on the edge, and everything that is on the record getting up off it and going round, a whale, a train with its smoke, a flute, a guitar, somebody laughing, two people about to kiss, rain under a small cloud, a wiggly line that is somebody thinking, a ring of people from everywhere, all of them waving, and off at one side the machine itself, a big white dish and three long legs, going the other way",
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

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



AX = W.unit(np.array([0.10, 0.62, 0.78]))
SX = W.unit(np.cross(UP, AX))
SY = np.cross(AX, SX)
on_disc = lambda g, r, h=0.0: (SX * math.cos(g) + SY * math.sin(g)) * r + AX * h


def world(w):
    r = np.random.default_rng(21); K = [(W.unit(r.normal(size=3)), r.uniform(0.24, 0.50)) for _ in range(9)] + [(W.unit(np.array([0.35, 0.35, 0.86])), 0.42), (W.unit(np.array([-0.45, 0.0, 0.88])), 0.33), (W.unit(np.array([0.15, -0.55, 0.80])), 0.24)]
    def skin_(x, y, d):
        if abs(d[1]) > 0.93:
            return GOLD
        for c, a in K:
            if math.acos(max(-1.0, min(1.0, float(d @ c)))) < a * (1 + 0.22 * math.sin(7 * d[0] + 5 * d[1])):
                return JADE
        return W.BLUE
    w.part = "where it was posted from"
    coat(w, skin_, 2450, 488)


def record(w):
    w.part = "groove of the record"
    for q in range(11):
        r = 572 + 35 * q; m = int(math.tau * r / 62)
        for k in range(m):
            g = math.tau * (k + 0.37 * q) / m; wob = 5 * math.sin(9 * g + q) if q % 4 else 0; o = on_disc(g, 1.0); w.plate(on_disc(g, r, wob), AX, W.unit(np.cross(AX, o)), (31, 12 if q % 4 else 22, math.tau * r / m * 0.96), RUBY if q in (0, 10) else GOLD)
    w.part = "arm with a needle"
    w.rod([on_disc(1.12, 1000, 110), on_disc(1.32, 900, 150), on_disc(1.72, 770, 110)], 34, 30, 62, JADE, normal=AX); h = on_disc(1.74, 760, 62); w.plate(h, AX, on_disc(1.74, 1), (62, 34, 92), JADE); w.plate(h - AX * 32, on_disc(1.74, 1), AX, (12, 12, 26), RUBY); w.ring(on_disc(1.12, 1010, 100), AX, 62, 70, 26, 12, RUBY)


def going_round(w):
    w.part = "whale"
    c = np.array([-560.0, 520.0, 330.0]); f = W.unit(np.array([0.9, 0.35, 0.2])); u = W.unit(UP - f * f[1]); s = np.cross(u, f)
    for i in range(10):
        t = i / 9; R = 66 * math.sin(math.pi * (0.16 + 0.80 * (1 - t))) + 9; w.ring(c + f * (200 - 44 * i) + u * 34 * t * t, f, R, 42, 18, max(7, int(math.tau * R / 34)), JADE)
    for e in (-1, 1):
        w.plate(c - f * 236 + u * 40 + s * 46 * e, u, W.unit(s * e - f * 0.6), (50, 10, 92), JADE); w.plate(c + f * 60 + s * 96 * e - u * 34, W.unit(u + s * e * 0.5), W.unit(s * e - f * 0.7), (36, 10, 96), JADE); w.plate(c + f * 150 + s * 58 * e, s, f, (13, 10, 13), GOLD)
    w.part = "train with its smoke"
    c = np.array([560.0, 560.0, 250.0]); f = W.unit(np.array([-0.85, 0.15, 0.5])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(4):
        w.ring(c + f * (52 - 38 * i), f, 38, 35, 14, 10, RUBY)
    w.plate(c - f * 118 + u * 22, s, u, (62, 84, 118), RUBY); w.plate(c - f * 118 + u * 88, u, f, (104, 12, 82), GOLD); w.ring(c + f * 40 + u * 62, u, 15, 44, 9, 7, GOLD)
    for q in range(2):
        w.plate(c - f * (232 + 128 * q) + u * 6, s, u, (112, 70, 74), GOLD if q else JADE)
    for i in range(7):
        for e in (-1, 1):
            w.ring(c + f * (46 - 62 * i) - u * 52 + s * 34 * e, s, 19, 12, 9, 8, JADE)
    for q in range(5):
        ball(w, c + f * (30 - 70 * q) + u * (118 + 24 * q), 20 + 6 * q, UP, W.BLUE, 16 + 3 * q, 9)
    w.part = "guitar"
    c = np.array([-760.0, -80.0, 420.0]); n = W.unit(np.array([0.5, 0.2, 0.8])); u = W.unit(UP + X * 0.35 - n * float((UP + X * 0.35) @ n)); s = np.cross(u, n)
    for y, R in ((-58, 66), (34, 50)):
        for q in (0.5, 0.9):
            w.ring(c + u * y, n, R * q, 36, R * 0.37, max(8, int(math.tau * R * q / 26)), RUBY)
    w.plate(c + u * 170, n, u, (24, 18, 170), GOLD); w.plate(c + u * 272, n, u, (40, 20, 42), GOLD)
    for e in (-1, 1):
        w.plate(c + u * 90 + s * 6 * e + n * 26, n, u, (4, 4, 350), W.BLUE)
    w.part = "flute"
    c = np.array([760.0, 20.0, 380.0]); a = W.unit(np.array([0.35, 0.9, 0.2])); n = W.unit(np.cross(a, X))
    for i in range(8):
        w.ring(c + a * (-130 + 36 * i), a, 17, 34, 10, 7, GOLD)
    for i in range(5):
        w.plate(c + a * (-100 + 34 * i) + n * 25, n, a, (11, 7, 11), RUBY)
    w.part = "two people about to kiss"
    for e in (-1, 1):
        c = np.array([330.0 + 66 * e, 880.0, 330.0]); ball(w, c, 44, UP, GOLD, 21, 12); w.plate(c + np.array([-50.0 * e, 0, 0]), X, UP, (17, 13, 17), GOLD); w.plate(c + np.array([-46.0 * e, -20, 0]), X, UP, (20, 14, 9), RUBY); w.plate(c + np.array([-22.0 * e, 12, 43.0]), Z, X, (6, 7, 22), RUBY)
        for i in range(5):
            g = 0.5 + 0.6 * i; w.plate(c + (UP * math.sin(g) + X * e * math.cos(g) * 1.0) * 54, UP * math.sin(g) + X * e * math.cos(g), Z, (32, 11, 72), RUBY if e > 0 else JADE)
    w.part = "small cloud and the rain"
    c = np.array([-330.0, 880.0, 260.0])
    for x, y, R in ((-70, 0, 40), (0, 22, 56), (74, 2, 42)):
        ball(w, c + np.array([float(x), float(y), 0]), R, UP, W.BLUE, 24, 11)
    for q in range(12):
        w.plate(c + np.array([-90.0 + 16.5 * q, -78 - 34 * (q % 3), 14.0 * (q % 2)]), Z, UP, (6, 6, 32), JADE)
    w.part = "somebody thinking"
    for i in range(46):
        t = i / 45; g = -0.35 - 2.45 * t; amp = 34 * math.sin(1.9 * i) * (0.4 + 0.6 * math.sin(math.pi * t)) + (54 if i in (40, 41) else 0); g2 = g - 2.45 / 45; am2 = 34 * math.sin(1.9 * (i + 1)) * (0.4 + 0.6 * math.sin(math.pi * (t + 1 / 45))); p, q = on_disc(g, 1000, amp), on_disc(g2, 1000, am2); w.plate((p + q) / 2, on_disc(g, 1), W.unit(q - p), (12, 12, float(np.linalg.norm(q - p)) * 0.8), JADE)
    w.part = "somebody waving"
    for k in range(20):
        g = math.tau * k / 20 + 0.05; c = on_disc(g, 742, 26)
        if abs(math.atan2(math.sin(g - 1.74), math.cos(g - 1.74))) < 0.20:
            continue
        o = on_disc(g, 1); s = np.cross(AX, o); t = (JADE, RUBY, W.BLUE)[k % 3]
        for j in range(3):
            w.plate(c + AX * (16 + 30 * j), o, AX, (48 - 9 * j, 34 - 6 * j, 28), t)
        for d in W.fibonacci(9):
            w.plate(c + AX * 118 + d * 19, d, AX - d * float(AX @ d) + X * 0.01, (19, 11, 19), GOLD)
        w.plate(c + AX * 112 + s * 37, o, W.unit(AX + s * 0.5), (10, 10, 58), t); w.plate(c + AX * 58 - s * 36, o, W.unit(-AX - s * 0.6), (10, 10, 42), t)


def machine(w):
    w.part = "machine that is not coming back"
    c = np.array([-690.0, -560.0, 330.0]); a = W.unit(np.array([0.5, 0.55, 0.65])); e1 = W.unit(np.cross(a, UP)); e2 = np.cross(a, e1)
    for q in range(4):
        R = 24 + 40 * q; m = max(6, int(math.tau * R / 40))
        for k in range(m):
            g = math.tau * k / m; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(c + o * R + a * (R * R / 420), W.unit(a - o * R / 210), o, (math.tau * R / m * 0.93, 10, 37), W.BLUE)
    w.rod([c + a * 30, c + a * 120], 13, 13, 40, GOLD, normal=e1); w.plate(c + a * 132, a, e1, (40, 18, 40), RUBY); w.ring(c - a * 38, a, 52, 44, 18, 10, GOLD)
    for g, L in ((0.4, 230), (2.5, 190), (4.4, 250)):
        o = e1 * math.cos(g) + e2 * math.sin(g); p = c - a * 40 + o * 66
        if float(np.linalg.norm(p + o * L)) < 1130:
            w.rod([p, p + o * L], 12, 12, 42, JADE, normal=a)
    w.part = "star"
    r = np.random.default_rng(5)
    for q in range(90):
        d = W.unit(r.normal(size=3))
        if d[2] > 0.72:
            continue
        w.plate(d * r.uniform(1020, 1110), d, np.cross(d, UP + X * 0.1), (16, 9, 16), (GOLD, W.BLUE, JADE)[q % 3])


def build(w):
    world(w)
    record(w)
    going_round(w)
    machine(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "where it was posted from", "groove of the record", "arm with a needle", "whale", "train with its smoke", "guitar", "flute", "two people about to kiss", "small cloud and the rain", "somebody thinking", "somebody waving", "machine that is not coming back", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Smallworld", "membrane": "Constellation", "cytoplasm": ("Mailroom", "rings"), "sky": "Giantrise"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Tardigrade", "element": "Space", "count": 4},
]
HIVES = []
