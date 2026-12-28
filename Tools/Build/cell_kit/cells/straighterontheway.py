"""The inside of the bell tower at Pisa, which took a hundred and ninety-nine years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "straighterontheway"
SEED = 5274
NAME = "They Built It Straighter on the Way Up"
DESCRIPTION = "They had got to the third floor when somebody put down his cup and it slid. They all went outside and looked. Then there was a war, so they left it for a hundred years, and that turned out to be the best thing anybody ever did for it, because the ground had time to get used to the idea. When they started again they had a cunning plan. They made one side of each floor a bit taller than the other side, so that it would go back up straight, and it did, and it weighed more on that side, so it leaned the other way. It has a bend in it like a banana. After that everybody had a go at mending it. One man dug a path round the bottom so that people could see it better, and it nearly fell on him. One man filled it full of cement. That was the worst one. In the end they put eight hundred tons of lead on the back foot, and then they very quietly took a spoonful of mud out from under the high side, every day for two years, and it stood up a bit. Only a bit. They were careful to stop. Nobody would have come. The core is a weight on a string. It is the only thing in here that is straight, and it looks wrong."
ORIGIN = {
    "maker": "a hundred and ninety-nine years of people being clever",
    "today": "if it leans then build the next bit the other way and say that you meant to",
    "needs": "a round tower with the whole of it leaning, eight rows of arches one above another with thin pillars, a bend in the middle like a banana, a stair winding up inside the wall, big bells at the top, a string that hangs straight down with an enormous weight on the end of it, blocks of lead on one side, steel ropes, a pipe going down with a spoonful of mud in it, a mason with a cup that is sliding, a man with a beard at the top about to drop two balls, a man in a tall hat with plans, a person on the grass outside with both hands up pretending to hold it, pigeons, and grass",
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



Y0 = -640.0
H = 152.0
lean = lambda t: 250 * t - 130 * t * t                      # how far over the middle of the tower is, t from 0 at the bottom to 1
tilt = lambda t: math.atan((250 - 260 * t) / 1216)


def onfloor(j, a, R, y=0.0):
    """a point on floor j of the tower (j may be a fraction), at angle a, distance R from its own middle, y above its floor"""
    t = min(1.0, j / 8.0); th = tilt(t); u = np.array([math.sin(th), math.cos(th), 0.0]); s = np.array([math.cos(th), -math.sin(th), 0.0]); c = np.array([lean(t) - 60, Y0 + H * j, 0.0]); return c + s * math.cos(a) * R + Z * math.sin(a) * R + u * y, u, s * math.cos(a) + Z * math.sin(a), -s * math.sin(a) + Z * math.cos(a)


def bob(w):
    w.part = "weight on a string"
    coat(w, lambda x, y, d: GOLD if y < -0.86 else RUBY if abs(y - 0.30) < 0.045 or abs(y - 0.12) < 0.03 else JADE, 1000, 488, size=(50, 17, 72), along=lambda d: np.cross(UP, d) + 1e-3 * X)
    for j in range(5):
        w.ring(np.array([0.0, 520 + 28 * j, 0.0]), UP, 92 - 14 * j, 27, 22, 14 - 2 * j, GOLD)
    for j in range(5):
        r = 104 - 23 * j; w.ring(np.array([0.0, -512 - 30 * j, 0.0]), UP, r, 29, 20, max(6, int(r / 7)), GOLD)
    w.part = "string"
    for q in range(8):
        y = 672 + 58 * q
        if y < 1130:
            w.plate(np.array([0.0, y, 0.0]), X, UP, (18, 18, 56), W.BLUE)


def tower(w):
    n = 22; R = 700.0
    for j in range(8):
        top = j == 7; R_ = R - (66 if top else 0) - (0 if j else -22)
        for i in range(n):
            a = math.tau * (i + 0.5) / n; p, u, o, s = onfloor(j, a, R_)
            if math.sin(a) > 0.90 and j in (1, 2, 3, 4, 5, 6):
                continue
            L = math.tau * R_ / n; f = lambda y, d=0.0, e=0.0: onfloor(j, a, R_ + d, y)[0] + s * e
            if np.linalg.norm(f(150, 40)) > 1165 or np.linalg.norm(f(0, 40)) > 1165:
                continue
            w.part = "thin pillar"; w.plate(f(48, 30, L * 0.5), o, u, (19, 19, 76), W.BLUE); w.plate(f(90, 30, L * 0.5), u, s, (32, 11, 32), GOLD if j % 2 else JADE)
            w.part = "arch"
            for q in range(5):
                g = math.pi * (q + 0.5) / 5; w.plate(f(94 + math.sin(g) * 0.5 * L * 0.62, 30, math.cos(g) * L * 0.43), W.unit(s * math.cos(g) + u * math.sin(g)), W.unit(-s * math.sin(g) + u * math.cos(g)), (26, 17, L * 0.27), (GOLD if j % 2 else JADE) if q in (1, 2, 3) else W.BLUE)
            w.part = "floor of the tower"; w.plate(f(-6, 4), u, s, (92, 13, L * 0.97), RUBY if i % 11 == 5 else W.BLUE)
            if i % 2 == 0 and math.sin(a) < 0.2:
                w.part = "inside wall"; w.plate(f(66, -34), o, s, (104, 12, L * 1.2), W.BLUE if (i + 3 * j) % 7 else RUBY)
    w.part = "stair in the wall"
    for q in range(76):
        t = q / 75; j = 0.2 + 6.4 * t; a = 2.2 + 13.6 * t
        if math.sin(a) > 0.80:
            continue
        p, u, o, s = onfloor(j, a, 622); w.plate(p, u, o, (44, 11, 66), GOLD if q % 2 else RUBY)
    w.part = "bell"
    for i in range(7):
        a = 0.45 - 0.99 * i
        if math.sin(a) > 0.8:
            continue
        p, u, o, s = onfloor(7.0, a, 640, 122); k = (1.25, 0.9, 1.1, 0.8, 1.2, 0.95, 1.05)[i]
        for q in range(5):
            w.ring(p - u * 19 * k * q, u, (17, 24, 28, 33, 44)[q] * k, 19 * k, 10, 11, GOLD if i % 2 else RUBY)
        w.plate(p - u * 98 * k, u, o, (15, 26, 15), JADE)


def menders(w):
    w.part = "block of lead"; r = np.random.default_rng(800)
    for i in range(7):
        for j in range(3):
            a = math.pi + (i - 3) * 0.155; p, u, o, s = onfloor(0.0, a, 806 + 5 * j)
            if (i + j) % 6 != 5:
                w.plate(np.array([p[0], Y0 + 26 + 47 * j, p[2]]), UP, on_(a + 1.5708, 0, 1), (112, 43, 116), JADE if j % 2 else W.BLUE)
    w.part = "steel rope"
    for e in (-1, 1):
        p, u, o, s = onfloor(2.4, math.pi - 0.5 * e, 742); q = np.array([-930.0, Y0 + 14, 330.0 * e])
        w.rod([p, q], 11, 11, 58, GOLD, normal=Z); w.plate(q, UP, X, (62, 26, 62), RUBY)
    w.part = "pipe with a spoonful of mud in it"; c = np.array([-560.0, Y0 + 10, 700.0]); v = W.unit(np.array([0.62, -0.72, -0.30]))
    for q in range(6):
        w.ring(c + UP * 60 + v * (-60 + 58 * q), v, 17, 54, 8, 8, W.BLUE if q % 2 else GOLD)
    for e in (-1, 1):
        w.rod([c + UP * 124 - X * 36, c + X * 40 * e - Z * 44 - UP * 4], 11, 11, 44, RUBY, normal=Z)
    w.plate(c + UP * 118 - X * 56, UP, X, (30, 24, 34), GOLD)
    w.part = "grass outside"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 98.0 * i + 49 * (j % 2), 98.0 * j; q = math.hypot(x, z)
            if 735 < q < 930:
                w.plate(np.array([x, Y0 - 12, z]), UP, Z, (94, 16, 94), JADE if (i * 5 + j * 3) % 8 == 0 else W.BLUE)
            elif q <= 735:
                w.part = "bottom floor"; w.plate(np.array([x, Y0 - 12 + 0.10 * x, z]), W.unit(np.array([-0.10, 1, 0])), Z, (94, 16, 94), RUBY if (i + j) % 5 == 0 else W.BLUE); w.part = "grass outside"
    F = Y0 + 4
    w.part = "mason with a cup that is sliding"; c = np.array([250.0, F + 24, 600.0]); f = W.unit(np.array([0.8, 0, 0.5])); man(w, c, f, GOLD, 0.72, JADE, ((0.8, -0.1), (0.3, 0.9)), RUBY); b = c + f * 104; w.plate(b + UP * 58, W.unit(UP - X * 0.10), f, (84, 11, 122), GOLD); w.ring(b + UP * 76 + f * 44, UP, 13, 22, 7, 8, JADE)
    for e in (-1, 1):
        w.plate(b + f * 44 * e + UP * 28, f, UP, (66, 10, 52), GOLD)
    w.part = "man in a tall hat with plans"; c = np.array([-230.0, F - 16, 640.0]); f = W.unit(np.array([-0.3, 0, 0.9])); man(w, c, f, RUBY, 0.78, GOLD, ((0.7, 0.2), (0.7, 0.2)), W.BLUE); w.ring(c + UP * 190, UP, 22, 54, 10, 9, RUBY); w.plate(c + UP * 166, UP, f, (64, 10, 64), RUBY); w.plate(c + f * 70 + UP * 112, W.unit(f - UP * 0.5), np.cross(UP, f), (62, 8, 92), W.BLUE); w.plate(c + f * 74 + UP * 114, W.unit(f - UP * 0.5), W.unit(UP + 0.2 * X), (17, 9, 50), JADE)
    w.part = "person pretending to hold it up"; man(w, np.array([905.0, F, 90.0]), -X, JADE, 0.86, GOLD, ((0.8, 0.75), (0.8, 0.75)), RUBY)
    w.part = "man with a beard and two balls"; p, u, o, s = onfloor(8.0, 0.50, 628); man(w, p + u * 6, o, RUBY, 0.66, GOLD, ((0.9, 0.1), (0.9, 0.1)), W.BLUE); w.plate(p + u * 92 + o * 28, o, u, (22, 14, 34), W.BLUE)
    for e, k in ((-1, 26), (1, 13)):
        ball(w, p + u * 62 + o * 84 + s * 27 * e, k, UP, JADE, k * 0.8, 10)
    w.part = "pigeon"; r = np.random.default_rng(4)
    for i in range(9):
        p, u, o, s = onfloor(int(r.integers(1, 7)), r.uniform(0, math.tau), 742, 6); ball(w, p + u * 12, 13, UP, W.BLUE if i % 3 else RUBY, 13, 9); w.plate(p + u * 28 + s * 10, s, u, (10, 10, 13), JADE)


def build(w):
    bob(w)
    tower(w)
    menders(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "weight on a string", "string", "thin pillar", "arch", "floor of the tower", "inside wall", "stair in the wall", "bell", "block of lead", "steel rope", "pipe with a spoonful of mud in it", "grass outside", "bottom floor", "mason with a cup that is sliding", "man in a tall hat with plans", "person pretending to hold it up", "man with a beard and two balls", "pigeon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Matsatthebottom", "cytoplasm": ("Dust", "rings"), "sky": "Chapel"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
