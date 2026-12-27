"""A garage in Croydon, belonging to somebody's landlady, in the summer of 1949."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "sprungaleak"
SEED = 5221
NAME = "The Country Has Sprung a Leak"
DESCRIPTION = "He had shot crocodiles for a while, and he had been a prisoner in the war and built a very small radio in a clog, and now he was a student, and he did not understand one word that anybody was saying about money. So he thought about it as water. He asked the landlady for her garage. He got some tanks, and some pipes, and the pump that worked the wipers on an old bomber, and he built the whole country, seven feet high. All of the money in England is in there, and it is pink. It goes up the back and it comes down the front. There is a tap for taxes. There is a tank for the savings, and one for the banks, and a little hole at the side where some of it runs away to France. If you turn up the taxes the hospitals fill up and the shops go down, and a pen draws a line about it. He took it to show the professors. They came to laugh, and they stood round it, and it went glug, and nobody laughed, because they could all see what they had been arguing about for years. They made fourteen of them. One man would be the government and another man would be the bank, and they would each turn a tap, and it would go all over the floor. The core is the big tank at the bottom. That is everybody's. Please do not lean on it."
ORIGIN = {
    "maker": "a man who thought about it as water",
    "today": "if you can not follow what they are saying then make it out of water",
    "needs": "a garage with its door up and brick walls, and tools hanging up in rows with their shapes drawn round them, a round glass tank in the middle as big as a house, half full, with a wave on it, square tanks one above another up both sides, pink water falling from each one to the next, bent pipes, wheels and taps, floats on strings, a pump, a pen drawing a wiggly line on a long roll of paper, a man in rolled up sleeves with a spanner, a landlady with a mop, two professors turning two taps in opposite directions, a cat on the only dry shelf, and a puddle",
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



FL = -690.0


def tank(w):
    lev = lambda d: 0.10 + 0.07 * math.sin(4 * math.atan2(float(d[0]), float(d[2])) + 0.8)
    def skin_(x, y, d):
        if d[1] < lev(d) - 0.075:
            return RUBY if d[1] < lev(d) - 0.16 else W.BLUE
        return None if abs(d[1]) < 0.90 else JADE
    w.part = "everybody's money"
    coat(w, skin_, 2450, 488)
    w.part = "bubble"
    for q in range(26):
        g = 2.39996 * q; y = -0.86 + 0.80 * ((q * 0.618) % 1); d = on_(g, 0, math.sqrt(1 - y * y)) + UP * y; r = 12 + 5 * (q % 4); w.ring(d * 508, d, r, 14, 7, 7, W.BLUE)
    w.part = "rib of the glass"
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        for i in range(20):
            t = -1.35 + 2.7 * i / 19; d = on_(a, 0, math.cos(t)) + UP * math.sin(t); v = -on_(a, 0, math.sin(t)) + UP * math.cos(t); w.plate(d * 520, d, v, (20, 26, 72), JADE)
    for y in (-300.0, 260.0, 440.0):
        w.ring(UP * y, UP, math.sqrt(522 ** 2 - y * y), 30, 26, 42, GOLD)
    w.part = "float on the water"
    for x in (-0.52, 0.52):
        p, n = spot(FACE, x, 0.20, 540); ball(w, p, 40, UP, GOLD, 23, 12); w.rod([p + UP * 46, p + UP * 420], 7, 7, 60, JADE, normal=n)


BOX = ((620, 430, 170, 0.62), (690, 90, 190, 0.40), (640, -250, 170, 0.70), (-610, 470, 180, 0.45), (-690, 110, 190, 0.72), (-630, -240, 170, 0.50))


def machine(w):
    for q, (x, y, s, full) in enumerate(BOX):
        c = np.array([float(x), float(y), 210.0]); h = 210.0; d = 120.0; w.part = "square tank"
        for ex in (-1, 1):
            for ez in (-1, 1):
                w.rod([c + np.array([ex * s / 2, -h / 2, ez * d / 2]), c + np.array([ex * s / 2, h / 2, ez * d / 2])], 14, 14, 70, JADE, normal=Z)
        for ey in (-1, 1):
            for ez in (-1, 1):
                w.rod([c + np.array([-s / 2 + 12, ey * h / 2, ez * d / 2]), c + np.array([s / 2 - 12, ey * h / 2, ez * d / 2])], 14, 14, 56, JADE, normal=UP)
        w.part = "water in a tank"; m = 4
        for i in range(m):
            for j in range(3):
                top = -h / 2 + 12 + h * full * (j + 0.5) / 3 + (8 * math.sin(2 * i + q) if j == 2 else 0); w.plate(c + np.array([-s / 2 + 14 + (s - 28) * (i + 0.5) / m, top, 0]), Z, X, (h * full / 3 * 0.95, d - 22, (s - 28) / m * 0.95), RUBY)
        w.part = "falling water"; sg = 1 if x > 0 else -1
        y1 = BOX[q + 1][1] + 105 if q % 3 < 2 else -560; n = int((y - h / 2 - y1 - 20) / 34)
        for i in range(max(0, n)):
            for j in (-1, 0, 1):
                w.plate(c + np.array([15.0 * j - 20 * sg, -h / 2 - 28 - 34 * i, 0]), Z, UP, (12, 12, 31), RUBY)
        w.part = "tap"; t = c + np.array([-20.0 * sg, -h / 2 - 18, 84.0]); w.ring(t, Z, 34, 14, 13, 10, GOLD)
        for i in range(2):
            w.plate(t, Z, X * math.cos(1.57 * i + q) + UP * math.sin(1.57 * i + q), (10, 12 + i, 54), GOLD)
    w.part = "bent pipe"
    for sg in (-1, 1):
        w.rod([np.array([sg * 420.0, -590.0, 130.0]), np.array([sg * 820.0, -590.0, 110.0]), np.array([sg * 850.0, -300.0, 60.0]), np.array([sg * 850.0, 500.0, 20.0]), np.array([sg * 780.0, 660.0, 60.0]), np.array([sg * 620.0, 660.0, 150.0]), np.array([sg * 620.0, 570.0, 205.0])], 46, 46, 56, GOLD, normal=Z)
        for y in (-200.0, 60.0, 320.0):
            w.ring(np.array([sg * 850.0, y, 40.0]), UP, 42, 30, 14, 9, JADE)
    w.part = "pump off a bomber"
    c = np.array([0.0, 640.0, 60.0])
    for i in range(9):
        w.ring(c + X * (-170 + 42 * i), X, 62 if i % 2 else 78, 34, 22, 14, GOLD if i % 2 else JADE)
    for sg in (-1, 1):
        w.rod([c + X * 200 * sg, c + X * 420 * sg + UP * 20, c + X * 560 * sg + UP * 20], 34, 34, 52, GOLD, normal=Z)
    w.part = "pen drawing a wiggly line"
    c = np.array([0.0, 800.0, 60.0])
    for i in range(-6, 7):
        w.plate(c + np.array([62.0 * i, 0, 0]), W.unit(Z - UP * 0.35), X, (150, 9, 60), W.BLUE); w.plate(c + np.array([62.0 * i, 44 * math.sin(1.1 * i) * (1 - 0.0 * i), 24]), W.unit(Z - UP * 0.35), W.unit(X + UP * 0.78 * math.cos(1.1 * i)), (13, 9, 72), RUBY)
    w.rod([c + np.array([-372.0, -40.0, 44]), c + np.array([-420.0, 80.0, 90])], 14, 14, 44, GOLD, normal=Z)


def garage(w):
    n = 56; r = np.random.default_rng(3); w.part = "garage brick"
    for k in range(n):
        for j in range(20):
            y = FL + 33 + 66 * j; a = math.tau * (k + 0.5 * (j % 2)) / n; o = on_(a, 0, 1); R = min(880.0, math.sqrt(max(0, 1130 ** 2 - (abs(y) + 40) ** 2)) - 10)
            if math.sin(a) > 0.74 or y > 860:
                continue
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.94, 13, 61), W.BLUE)
    w.part = "concrete"
    for R in range(60, 850, 92):
        m = max(5, int(math.tau * R / 108))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 92) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.95, 20, 86), W.BLUE)
    w.part = "tool with its shape drawn round it"
    for q in range(12):
        a = -0.45 - q * 2.24 / 11; c = on_(a, 130 + 200 * (q % 2), 850); o = on_(a, 0, 1); s = np.cross(UP, o); w.plate(c, o, UP, (17, 12, 110), GOLD)
        if q % 3 == 0:
            w.plate(c + UP * 62, o, s, (32, 22, 76), JADE)
        elif q % 3 == 1:
            w.ring(c + UP * 70, o, 24, 14, 13, 8, JADE)
        else:
            w.plate(c - UP * 78, o, UP, (58, 9, 84), JADE)
    w.part = "puddle"
    for q in range(28):
        g = 2.39996 * q; R = 150 * math.sqrt((q + 0.5) / 28); w.plate(np.array([60.0, FL + 2, 700.0]) + on_(g, 0, R) * np.array([1.6, 1, 0.8]), UP, on_(g, 0, 1), (42, 7, 42), RUBY)


def everybody(w):
    w.part = "man in rolled up sleeves"
    p, f, u, s = man(w, np.array([-420.0, FL, 640.0]), W.unit(np.array([0.6, 0, -0.5])), W.BLUE, 0.92, GOLD, ((0.8, 0.9), (0.4, -0.8)), JADE); q = p(112, 336, -40); w.plate(q, s, W.unit(u + f * 0.3), (18, 13, 96), GOLD); w.ring(q + u * 62 + f * 18, s, 22, 13, 13, 7, GOLD)
    w.part = "landlady with a mop"
    p, f, u, s = man(w, np.array([390.0, FL, 700.0]), W.unit(np.array([-0.8, 0, 0.3])), RUBY, 0.84, GOLD, ((0.7, -0.1), (0.8, -0.4)), RUBY); w.ring(p(0, 74, 0), u, 66, 96, 13, 11, RUBY); w.plate(p(56, 90, 0), f, u, (62, 12, 100), W.BLUE); w.ring(p(0, 306, 0), u, 50, 26, 12, 10, JADE); w.rod([p(104, 20, 0), p(92, 280, 0)], 13, 13, 52, GOLD, normal=f)
    for i in range(7):
        g = math.tau * i / 7; w.plate(p(108, 14, 0) + on_(g, 0, 26), on_(g + 1.57, 0, 1), W.unit(on_(g, 0, 1) - UP * 0.3), (13, 9, 52), W.BLUE)
    w.part = "professor turning a tap"
    for x, a in ((690.0, 2.5), (-690.0, 0.64)):
        p, f, u, s = man(w, np.array([x, FL, 390.0]), W.unit(np.array([-x, 0, -300.0])), JADE, 0.86, GOLD, ((0.7, 1.1), (0.7, 1.0)), JADE); w.plate(p(0, 338, 0), u, f, (92, 9, 92), RUBY); w.plate(p(-4, 350, 0), u, f, (50, 22, 50), RUBY)
    w.part = "cat on the only dry shelf"
    c = np.array([0.0, 716.0, 200.0]); w.plate(c - UP * 14, UP, X, (70, 10, 210), JADE)
    for i in range(4):
        w.plate(c + UP * 20 + X * (-54 + 34 * i), UP, X, (44, 50, 32), GOLD)
    ball(w, c + UP * 46 + X * 84, 26, UP, GOLD, 16, 10)
    for e in (-1, 1):
        w.plate(c + UP * 76 + X * (84 + 15 * e), Z, UP, (14, 9, 22), GOLD)
    w.rod([c - X * 74 + UP * 10, c - X * 96 - UP * 40, c - X * 84 - UP * 70], 11, 11, 32, GOLD, normal=Z)


def build(w):
    tank(w)
    machine(w)
    garage(w)
    everybody(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "everybody\'s money", "bubble", "rib of the glass", "float on the water", "square tank", "water in a tank", "falling water", "tap", "bent pipe", "pump off a bomber", "pen drawing a wiggly line", "garage brick", "concrete", "tool with its shape drawn round it", "puddle", "man in rolled up sleeves", "landlady with a mop", "professor turning a tap", "cat on the only dry shelf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Circuit", "cytoplasm": ("Repairs", "rays"), "sky": "Lattice"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "WaterStrider", "element": "Space", "count": 4},
]
HIVES = []
