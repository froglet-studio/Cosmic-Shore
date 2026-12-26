"""A cave where they press the olives, and a mule who has walked most of the way to Rome."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "mulehaswalked"
SEED = 4801
NAME = "Nobody Has Told Him It Is Round"
DESCRIPTION = "He starts at six. He goes past the jars, and past the mats, and past the man with the shovel, and past the owl, and then after a while there are some jars. He has seen a great many jars. It is a very long road, and it is very well kept, and there is no weather on it at all. He has got a cloth over his eyes so that he does not get dizzy. Behind him the stone goes round and the olives go under it, and they come out as a sort of purple mud. They put the mud on flat round mats, and pile up the mats as high as a man, and then four of them lean on the big screw. Nothing happens. Nothing happens. Then there is a noise like somebody getting into a bath, and it comes out of the mats all the way round, green, and so bright that it lights up the ceiling. They have all got a bit of bread ready. The core is the stone. It has never been anywhere either. When they let him off at the end of the day the mule walks straight across the yard, in a circle."
ORIGIN = {
    "maker": "a hill of olives and a patient animal",
    "today": "if you are walking then you must be getting somewhere",
    "needs": "a round cave cut in pale rock with a mule in a cloth harness walking a ring of paved track, a wooden arm from his collar to a great stone, stacks of round woven mats with oil running down them into a stone basin, a wooden screw as tall as the room with four men on its bar, rows of tall jars in niches, heaps of olives and a man with a shovel, baskets, lamps, an owl, a loaf cut in slices, olive branches coming in at the roof, and in the middle the millstone standing on its edge",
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


def stone(w):
    """It has never been anywhere either."""
    w.part = "mill"                                                  # a stone on its edge, its face to the way in
    def dress(x, y, d):
        c = d @ FACE
        r = math.acos(max(-1, min(1, c)))
        if r < 0.30:
            return None
        if r > 1.12:
            return W.BLUE if r < 2.0 else JADE
        return W.BLUE
    coat(w, dress, 1300, 494, along=lambda d: d - FACE + 0.55 * np.cross(FACE, d))
    w.part = "rim"
    a, b = W.tangent_pair(FACE)
    for r_, wide, t in ((1.16, 40, GOLD), (0.34, 38, GOLD)):
        n = int(math.tau * math.sin(r_) * 522 / 56)
        for k in range(n):
            g = math.tau * k / n
            o = a * math.cos(g) + b * math.sin(g)
            d = W.unit(FACE * math.cos(r_) + o * math.sin(r_))
            w.plate(d * 522, d, np.cross(FACE, o), (wide, 30, 52), t)
    w.part = "furrow"                                                # cut in curves
    for k in range(14):
        P = []
        for r_ in np.linspace(0.44, 1.06, 7):
            g = math.tau * k / 14 + 0.9 * (r_ - 0.44)
            P.append(W.unit(FACE * math.cos(r_) + (a * math.cos(g) + b * math.sin(g)) * math.sin(r_)) * 516)
        w.rod(P, 38, 24, 50, RUBY if k % 2 else JADE, normal=W.unit(P[3]))
    w.part = "axle"
    for q in range(4):
        w.ring(FACE * (500 + 40 * q), FACE, 84 - 6 * q, 36, 40, 12, W.BLUE if q % 2 else GOLD)
    w.plate(FACE * 652, FACE, X, (74, 20, 74), RUBY)


def animal(w):
    """He has seen a great many jars."""
    w.part = "mule"
    a = 0.86
    c = on_(a, -560, 760)
    p, f, u, s = loose(c, UP, W.unit(on_(a + math.pi / 2, 0, 1) - on_(a, 0, 1) * 0.12))
    k = 1.5
    P = lambda x, y, z=0.0: p(x * k, y * k, z * k)
    t = RUBY
    limb(w, [P(-66, 104), P(-20, 104), P(34, 106), P(62, 112)], 36 * k, t, 26 * k, lambda q: 1.0 + 0.14 * math.sin(math.pi * q))
    limb(w, [P(66, 118), P(96, 150), P(112, 178)], 21 * k, t, 22 * k, lambda q: 1.25 - 0.4 * q)
    limb(w, [P(110, 184), P(138, 172), P(164, 154)], 17 * k, t, 20 * k, lambda q: 1.25 - 0.35 * q)
    w.plate(P(172, 148), W.unit(f - u * 0.6), s, (26 * k, 9 * k, 28 * k), W.BLUE)
    for e in (-1, 1):
        w.rod([P(104, 198, 13 * e), P(96, 226, 20 * e), P(98, 252, 24 * e)], 17 * k, 7 * k, 27 * k, t, normal=f, taper=lambda q: 1.25 - 0.8 * q)
        for x, dx in ((-58, 12 * e), (54, -16 * e)):
            limb(w, [P(x, 78, 20 * e), P(x + dx, 42, 20 * e), P(x + dx * 1.5, 6, 20 * e)], 10.5 * k, t, 24 * k)
            w.plate(P(x + dx * 1.6, 0, 20 * e), u, f, (17 * k, 10 * k, 20 * k), GOLD)
    w.rod([P(-100, 112), P(-114, 78), P(-112, 44)], 9 * k, 9 * k, 24 * k, JADE, normal=s)
    w.ring(P(122, 180), W.unit(f - u * 0.4), 22 * k, 17 * k, 6 * k, 11, GOLD)       # a cloth over his eyes
    w.ring(P(64, 114), W.unit(f + u * 0.45), 43 * k, 16 * k, 10 * k, 15, GOLD)      # his collar
    w.rod([P(56, 116, -46), P(-20, 118, -76), P(-110, 122, -100)], 18, 18, 62, JADE, normal=u)
    w.rod([P(-110, 122, -100), P(-126, 170, -150), P(-120, 240, -200)], 18, 18, 62, JADE, normal=u)
    w.part = "track"                                                 # it is very well kept
    N = 56
    for i in range(N):
        a = math.tau * i / N
        for j, R in enumerate((690, 768, 846)):
            if (i + j) % 5 == 4 and j != 1:
                continue
            w.plate(on_(a + 0.05 * (j % 2), -580, R), UP, on_(a + math.pi / 2, 0, 1), (72, 18, math.tau * R / N * 0.90), W.BLUE if (i + j) % 3 else JADE)


def press(w, a, tall=True):
    o = on_(a, 0, 1)
    g = on_(a + math.pi / 2, 0, 1)
    c = o * 850 - UP * 510
    w.part = "mat"
    for q in range(9):                                               # as high as a man
        R = 118 + 5 * (q % 2)
        w.ring(c + UP * (10 + 40 * q), UP, R, 28, 17, 18, GOLD if q % 2 else RUBY)
        if q == 8:
            for i in range(-1, 2):
                for j in range(-1, 2):
                    w.plate(c + UP * (22 + 40 * q) + o * 62 * i + g * 62 * j, UP, o, (58, 14, 58), GOLD)
    w.part = "oil"
    for k in range(16):
        b = math.tau * k / 16
        r = on_(b, 0, 1)
        L = 90 + 190 * abs(math.sin(2.7 * k))
        w.rod([c + r * 142 + UP * 340 - UP * L * t for t in (0, 0.5, 1.0)], 16, 11, 58, JADE, normal=r, taper=lambda t: 0.6 + 0.6 * t)
    w.ring(c - UP * 24, UP, 166, 42, 24, 20, W.BLUE)
    w.part = "screw"
    for q in range(7):
        w.ring(c + UP * (400 + 52 * q), W.unit(UP + 0.24 * (o * math.cos(2.2 * q) + g * math.sin(2.2 * q))), 43, 30, 20, 9, GOLD if q % 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([c + g * 196 * e, c + g * 196 * e + UP * 610], 42, 36, 82, RUBY, normal=o)
    w.rod([c - g * 232 + UP * 640, c + g * 232 + UP * 640], 52, 46, 76, RUBY, normal=o)
    w.part = "pushers"
    w.rod([c - o * 60 + UP * 402 - g * 250, c - o * 60 + UP * 402 + g * 250], 20, 20, 70, JADE, normal=UP)
    for e in (-1, 1):
        person(w, c - o * 150 + g * 190 * e + UP * 170, UP, W.unit(g * -e * 0.4 + o), (JADE, GOLD)[e > 0], k=1.9, arms=((1.1, 0.8), (1.1, 0.8)))


def cave(w):
    w.part = "jar"                                                   # and then after a while there are some jars
    n = 0
    for i in range(26):
        a = math.tau * (i + 0.5) / 26
        if math.sin(a) > 0.74 or abs(math.remainder(a - 3.45, math.tau)) < 0.34 or abs(math.remainder(a + 0.75, math.tau)) < 0.34:
            continue
        for y in (-330, 40):
            n += 1
            c = on_(a, y, 985)
            t = (GOLD, W.BLUE, RUBY, W.BLUE, JADE)[n % 5]
            for h, R in ((0, 34), (34, 62), (72, 80), (112, 82), (150, 66), (180, 42), (206, 52)):
                w.ring(c + UP * h, UP, R, 34, 14, max(8, int(math.tau * R / 40)), t if h != 112 else (GOLD if t != GOLD else JADE))
            for e in (-1, 1):
                g = on_(a + math.pi / 2, 0, e)
                w.rod([c + UP * 196 + g * 46, c + UP * 172 + g * 84, c + UP * 126 + g * 92], 14, 14, 36, t, normal=on_(a, 0, 1))
    w.part = "shelf"
    for y in (-352, 18):
        for i in range(60):
            a = math.tau * i / 60
            if math.sin(a) < 0.74:
                w.plate(on_(a, y, 1000), UP, on_(a + math.pi / 2, 0, 1), (150, 20, 98), W.BLUE)
    w.part = "olives"
    r = np.random.default_rng(9)
    c0 = np.array([-330.0, -640.0, 640.0])
    for i in range(24):
        q = 170 * math.sqrt((i + 0.5) / 24)
        c = c0 + on_(2.4 * i, 0, q) + UP * (110 * (1 - q / 170))
        ball(w, c, 27, W.unit(UP + r.normal(0, 0.5, 3)), JADE if i % 3 else RUBY, 19, 8, tall=1.25)
    person(w, c0 + np.array([-150.0, 20, -30]), UP, W.unit(np.array([0.9, 0, 0.2])), GOLD, k=2.1, arms=((1.2, -0.4), (0.9, -0.1)))
    w.part = "owl"
    p, f, u, s = loose(np.array([610.0, 330.0, 560.0]), UP, W.unit(np.array([-0.7, -0.2, 0.3])))
    limb(w, [p(0, -20), p(0, 40), p(0, 90)], 50, W.BLUE, 27)
    ball(w, p(4, 128), 48, u, GOLD, 24, 10)
    for e in (-1, 1):
        w.ring(p(50, 134, 20 * e), f, 21, 12, 10, 9, JADE)
        w.plate(p(56, 134, 20 * e), f, u, (15, 11, 15), RUBY)
        w.rod([p(10, 162, 24 * e), p(8, 196, 36 * e)], 17, 9, 28, GOLD, normal=f, taper=lambda t: 1.2 - 0.7 * t)
    w.rod([p(-10, -52, -90), p(-10, -52, 90)], 20, 20, 48, RUBY, normal=u)
    w.part = "lamp"
    for i in range(7):
        d = on_(0.30 + math.tau * i / 7, 0, 1)
        c = d * 700 + UP * 420
        w.rod([c + UP * 40, c + UP * 240, c + UP * 400], 6, 6, 80, W.BLUE, normal=d)
        w.ring(c, UP, 33, 24, 10, 10, GOLD)
        w.rod([c + UP * 14, c + UP * 58], 24, 24, 24, GOLD, normal=d, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "branch"
    for i in range(12):
        a = math.tau * i / 12
        P = [UP * 1060 + on_(a, 0, 60 + 330 * t) - UP * (40 + 230 * t * t) for t in np.linspace(0, 1, 7)]
        w.rod(P, 15, 15, 60, RUBY, normal=UP, taper=lambda t: 1.3 - 0.7 * t)
        for q in range(1, 7):
            for e in (-1, 1):
                g = W.unit(on_(a, 0, 0.5) + on_(a + math.pi / 2, 0, e) - UP * 0.2)
                w.plate(P[q] + g * 40, UP, g, (17, 7, 58), JADE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=90, wide=92, hole=lambda d: d[1] > 0.93, bump=lambda d: 16 + 16 * math.sin(8 * d[1] + 6 * d[0] * d[2] + 5 * d[2]))


def build(w):
    stone(w)
    animal(w)
    press(w, 3.45)
    press(w, -0.75)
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
    Q.first(w, "mill", "rim", "furrow", "axle", "mule", "track", "mat", "oil", "screw", "pushers", "jar", "shelf", "olives", "owl", "lamp", "branch", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Beads", "cytoplasm": ("Drop", "whorl"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
