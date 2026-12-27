"""A cave by the sea, on an island where everybody has turned out the wrong size."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "theswanisbigger"
SEED = 4789
NAME = "The Swan Is Bigger Than He Is"
DESCRIPTION = "They swam over. It was not so far in those days, and elephants float. There were big ones to begin with, as big as you like. But there is not a great deal to eat on an island, and nobody there to be frightened of, and the smaller you are the longer your dinner lasts. So each one was a little bit less than its mother. It took them a long time. Now the tallest one comes up to the edge of a table. The dormice went the other way. Nobody was chasing them, so they stopped hiding, and when you stop hiding there is no reason to be little. They are as big as cats. And there is the swan. She is taller than any elephant here. She cannot fly any more, she has not been able to for years, but nobody has cared to bring it up. The core is the smallest elephant. He is just as fierce as the first ones were. He has got it all, he has got the ears, he has got the stamp. The swan has asked him to move over a bit."
ORIGIN = {
    "maker": "an island and a very long time",
    "today": "if there is less then be less",
    "needs": "a tall sea cave with its mouth open to a round low sun and a striped sea, elephants no higher than a table walking in a line on a ledge, one swimming in with its trunk up, one being pushed by a swan, a swan twice as tall as they are with its wings half open, a second swan on a nest, dormice as large as cats asleep in rows with their tails over their noses, an owl as tall as a door, a tortoise like a rock, figs and leaves, hanging stone, and in the middle the smallest elephant in the world with its ears right out",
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



def elephant(w, foot, up, fwd, k, t, trunk=0.6, tusk=GOLD, ears=None):
    """About a hundred and forty tall at k = 1. trunk goes from hanging, 0, to straight up, 1."""
    p, f, u, s = loose(foot, up, fwd)
    P = lambda a, b, c=0.0: p(a * k, b * k, c * k)
    limb(w, [P(-62, 74), P(-20, 92), P(28, 88)], 42 * k, t, 30 * k, lambda q: 0.85 + 0.35 * math.sin(math.pi * min(1, q + 0.1)))
    ball(w, P(66, 112), 34 * k, u, t, 21 * k, 9 * k)
    for x, e in ((-58, -1), (-58, 1), (24, -1), (24, 1)):
        limb(w, [P(x, 54, 21 * e), P(x + 4, 0, 21 * e)], 14 * k, t, 25 * k)
    T = [P(92, 104)]
    for q in range(1, 7):
        a = -1.35 + trunk * 0.44 * q
        T.append(T[-1] + (f * math.cos(a) + u * math.sin(a)) * 21 * k)
    w.rod(T, 21 * k, 21 * k, 23 * k, t, normal=s, taper=lambda q: 1.15 - 0.65 * q)
    for e in (-1, 1):
        w.plate(P(52, 112, 45 * e), W.unit(s * e + f * 0.5), u, (46 * k, 9 * k, 62 * k), ears if ears is not None else t)
        w.rod([P(90, 92, 15 * e), P(112, 78, 19 * e), P(136, 84, 21 * e)], 10 * k, 10 * k, 22 * k, tusk, normal=s, taper=lambda q: 1.1 - 0.7 * q)
        ball(w, P(90, 122, 18 * e), 5.5 * k, u, tusk, 7 * k, 4 * k)
    w.rod([P(-92, 86), P(-102, 60), P(-100, 34)], 7 * k, 7 * k, 22 * k, t, normal=s)


def fierce(w):
    """He has got it all, he has got the ears, he has got the stamp."""
    w.part = "hide"
    def hide(x, y, d):
        if d @ FACE > 0.3:
            for e in (-1, 1):
                if math.hypot(x - 0.42 * e, y - 0.14) < 0.12:
                    return None
        return W.BLUE
    coat(w, hide, 1080, 490)
    w.part = "ear"
    for e in (-1, 1):
        for i in range(6):
            for j in range(4):
                g = -0.95 + 1.95 * (i + 0.5) / 6
                R = 545 + 78 * j
                if R > 545 + 78 * (3.4 - 1.5 * abs(g - 0.12) ** 1.4):
                    continue
                c = X * e * R * math.cos(g * 0.62) * 0.96 + UP * (R * math.sin(g * 0.80) + 60) + Z * (120 + 26 * j)
                if np.linalg.norm(c) < 530:
                    c = c * 530 / np.linalg.norm(c)
                w.plate(c, W.unit(Z - X * 0.35 * e), W.unit(c - Z * c[2]), (0.225 * R, 16, 73), JADE if j < 3 and R < 545 + 78 * (2.4 - 1.5 * abs(g - 0.12) ** 1.4) else RUBY)
    w.part = "trunk"
    P = [spot(FACE, 0, 0.02 - 0.17 * q, 520 + 20 * q)[0] for q in range(4)]
    P += [P[-1] + np.array([18.0 * q, -34.0 * q + 13 * q * q, 34.0 * q]) for q in range(1, 6)]
    for i in range(len(P) - 1):
        for h in (0.0, 0.5):
            c = P[i] + (P[i + 1] - P[i]) * h
            g = W.unit(P[i + 1] - P[i])
            R = 92 - 7.4 * (i + h)
            w.ring(c, g, R, 30, 16, 13, JADE if (2 * i + int(2 * h)) % 4 == 3 else W.BLUE)
    w.part = "tusk"
    for e in (-1, 1):
        P = [spot(FACE, 0.27 * e, -0.36, 508)[0] + np.array([e * 60 * t, -70 * math.sin(2.4 * t), 170 * t]) for t in np.linspace(0, 1, 6)]
        w.rod(P, 50, 50, 42, GOLD, normal=X, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.42 * e, 0.14, [(68, 22, GOLD), (43, 18, RUBY)], 508)
        P = [spot(FACE, x * e, 0.33 + 0.28 * (x - 0.24), 512)[0] for x in np.linspace(0.24, 0.62, 5)]
        w.rod(P, 34, 26, 40, RUBY, normal=FACE)


def swan(w, c, up, fwd, k, wings=True):
    p, f, u, s = loose(c, up, fwd)
    P = lambda a, b, z=0.0: p(a * k, b * k, z * k)
    limb(w, [P(-96, 74), P(-50, 58), P(10, 58), P(54, 78)], 58 * k, GOLD, 32 * k, lambda q: 0.55 + 0.62 * math.sin(math.pi * min(1, 0.12 + 0.8 * q)))
    limb(w, [P(62, 90), P(104, 130), P(104, 186), P(72, 236), P(74, 290), P(112, 312)], 17 * k, GOLD, 25 * k, lambda q: 1.3 - 0.45 * q)
    ball(w, P(122, 312), 23 * k, u, GOLD, 15 * k, 7 * k)
    w.rod([P(140, 308), P(164, 298), P(186, 292)], 21 * k, 15 * k, 22 * k, RUBY, normal=u, taper=lambda q: 1.1 - 0.5 * q)
    for e in (-1, 1):
        ball(w, P(136, 320, 15 * e), 6 * k, u, JADE, 7 * k, 4 * k)
        w.rod([P(-6, 14, 24 * e), P(-2, -36, 24 * e)], 12 * k, 12 * k, 26 * k, RUBY, normal=f)
        w.plate(P(12, -40, 24 * e), u, f, (36 * k, 8 * k, 48 * k), RUBY)
        if wings:
            for i in range(9):
                t = i / 8
                a = P(34 - 88 * t, 96 + 10 * math.sin(3 * t), 48 * e)
                g = W.unit(f * -(0.15 + 0.75 * t) + u * (0.80 - 0.35 * t) + s * e * 0.62)
                w.rod([a, a + g * (185 - 60 * abs(t - 0.35)) * k], 25 * k, 9 * k, 58 * k, GOLD if i % 3 else JADE, normal=W.unit(f + s * 0.4 * e), taper=lambda q: 1.1 - 0.45 * q)


def animals(w):
    w.part = "swan"
    swan(w, np.array([-590.0, -470.0, 430.0]), UP, W.unit(np.array([0.85, 0, 0.45])), 1.75)
    swan(w, on_(2.72 + math.pi, -330, 800), UP, W.unit(-on_(2.72 + math.pi + 0.5, 0, 1)), 1.2, wings=False)
    w.part = "elephant"
    elephant(w, np.array([-330.0, -640.0, 640.0]), UP, W.unit(np.array([0.95, 0, 0.1])), 1.15, RUBY, 1.4, ears=JADE)
    for i in range(6):                                               # walking in a line
        a = 0.62 - 0.33 * i
        elephant(w, on_(a, -470 + 16 * math.sin(2 * i), 850), UP, W.unit(on_(a - math.pi / 2, 0, 1)), 1.10 - 0.07 * i, RUBY if i % 2 == 0 else JADE, (0.7, 1.5, 0.5)[i % 3], ears=GOLD if i % 2 else JADE)
    w.part = "dormouse"
    for i in range(9):
        a = 4.05 - 0.21 * i
        p, f, u, s = loose(on_(a, 60 + 0 * i, 930), UP, on_(a - math.pi / 2, 0, 1))
        ball(w, p(0, 36), 42, u, W.BLUE if i % 2 else RUBY, 24, 10)
        ball(w, p(44, 30), 23, u, W.BLUE if i % 2 else RUBY, 16, 7)
        for e in (-1, 1):
            w.plate(p(38, 58, 14 * e), f, u, (17, 7, 18), JADE)
        limb(w, [p(-44, 14), p(-20, 4, -52), p(40, 12, -48), p(70, 26, -20)], 15, JADE, 25)
    w.part = "owl"                                                   # as tall as a door
    p, f, u, s = loose(np.array([650.0, 230.0, 560.0]), UP, W.unit(np.array([-0.85, 0, 0.3])))
    limb(w, [p(0, 0), p(0, 90), p(0, 170)], 78, JADE, 36, lambda t: 0.85 + 0.25 * math.sin(math.pi * t))
    ball(w, p(6, 236), 74, u, JADE, 34, 13)
    for e in (-1, 1):
        for R, t in ((34, GOLD), (17, RUBY)):
            w.ring(p(78, 244, 32 * e), f, R, 13, 13, 11, t)
        w.rod([p(20, 290, 36 * e), p(22, 340, 54 * e)], 24, 11, 32, JADE, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        w.rod([p(-4, 170, 80 * e), p(-20, 40, 88 * e)], 60, 14, 50, W.BLUE, normal=s, taper=lambda t: 1.1 - 0.4 * t)
    w.rod([p(84, 224), p(96, 196)], 17, 17, 22, GOLD, normal=s)
    w.part = "tortoise"
    p, f, u, s = loose(np.array([330.0, -690.0, 650.0]), W.unit(np.array([-0.2, 0.9, 0.2])), W.unit(np.array([-0.8, 0, 0.5])))
    ball(w, p(0, 20), 88, u, lambda o: JADE if int(9 + 5 * math.atan2(o @ s, o @ f) / 1.6) % 2 else GOLD, 36, 14, tall=0.85, skip=lambda q: q @ u < -0.2)
    limb(w, [p(78, 26), p(128, 44)], 20, W.BLUE, 24)
    for x in (-54, 54):
        for e in (-1, 1):
            w.rod([p(x, 10, 56 * e), p(x * 1.4, -14, 82 * e)], 32, 22, 34, W.BLUE, normal=u)


SUN = W.unit(np.array([0.95, 0.08, -0.30]))
SUNA = math.atan2(SUN[2], SUN[0])


def cave(w):
    w.part = "sun"                                                   # low, over a striped sea
    a, b = W.tangent_pair(SUN)
    for R, t in ((190, GOLD), (150, RUBY), (110, GOLD), (70, GOLD), (28, GOLD)):
        w.ring(SUN * 1080 + UP * 120, SUN, R, 14, 34, max(5, int(math.tau * R / 46)), t)
    w.part = "sea"
    for i in range(7):
        y = -90 - 48 * i
        for k in range(15):
            g = SUNA + (k - 7) * 0.095
            if (3 * k + 5 * i) % 4 != 3:
                w.plate(on_(g, y + 8 * math.sin(k + i), 1070 - 14 * i), on_(g, 0, 1), on_(g + math.pi / 2, 0, 1), (22, 13, 92), JADE if i % 2 else (GOLD if abs(k - 7) < 2 and i < 5 else W.BLUE))
    w.part = "swimmer"                                               # elephants float
    c = on_(SUNA + 0.30, -170, 930)
    p, f, u, s = loose(c, UP, W.unit(on_(SUNA + 0.30 + 1.9, 0, 1)))
    ball(w, p(0, 0), 46, u, RUBY, 26, 11, skip=lambda q: q @ u < -0.3)
    ball(w, p(64, 14), 34, u, RUBY, 21, 9)
    w.rod([p(88, 10), p(118, 30), p(122, 74), p(140, 108)], 20, 20, 26, RUBY, normal=s, taper=lambda t: 1.1 - 0.4 * t)
    mouth = lambda d: d @ SUN > 0.80 and d[1] > -0.12 or d @ SUN > 0.88
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=90, wide=86, hole=mouth, bump=lambda d: 36 + 36 * math.sin(6 * d[0] + 3 * math.sin(4 * d[1]) + 5 * d[2]))
    w.part = "arch"
    for k in range(30):
        g = math.tau * k / 30
        o = a * math.cos(g) + b * math.sin(g)
        d = W.unit(SUN + o * 0.70)
        if d[1] > -0.12:
            w.plate(d * 1050, W.unit(o - SUN * 0.3), np.cross(SUN, o), (120, 44, 112), RUBY if k % 2 else W.BLUE)
    w.part = "stone"
    for i in range(24):
        d = at(0.70 + 0.30 * abs(math.sin(2.3 * i)), math.tau * i / 24)
        if d @ SUN > 0.80 or (d[2] > 0.60 and d[1] < 0.75):
            continue
        L = 120 + 120 * abs(math.sin(1.7 * i))
        w.rod([d * 1080, d * 1080 - UP * L * 0.5, d * 1080 - UP * L], 62, 62, 60, W.BLUE if i % 4 else GOLD, normal=X, taper=lambda t: 1.15 - 1.0 * t)
    w.part = "ledge"
    for i in range(24):
        q = 4.12 - 0.09 * i
        w.plate(on_(q, 44, 940), UP, on_(q + math.pi / 2, 0, 1), (120, 24, 80), W.BLUE)
    for i in range(25):
        q = 0.80 - 0.09 * i
        w.plate(on_(q, -486 + 16 * math.sin((0.62 - q) / 0.33 * 2), 860), UP, on_(q + math.pi / 2, 0, 1), (140, 24, 74), W.BLUE)
    w.part = "fig"
    for i in range(15):
        q = 0.9 + 0.40 * i
        c = on_(q, -800, 600)
        ball(w, c, 20, UP, RUBY if i % 2 else GOLD, 15, 7, tall=1.2)
        for e in (-1, 1):
            w.plate(c + on_(q + e, 0, 44), UP, on_(q + e, 0, 1), (28, 7, 44), JADE)


def build(w):
    fierce(w)
    animals(w)
    cave(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hide", "ear", "trunk", "tusk", "eye", "swan", "elephant", "dormouse", "owl", "tortoise", "sun", "sea", "swimmer", "arch", "rock", "stone", "ledge", "fig")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Swans", "cytoplasm": ("Desertisland", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
