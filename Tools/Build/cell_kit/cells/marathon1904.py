"""A road in Missouri, on the thirtieth of August 1904, about nineteen miles along, and it is very hot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "marathon1904"
SEED = 5372
NAME = "The Man Who Came Fourth Had a Nap"
DESCRIPTION = "It was the Olympic marathon, and there was one place to get a drink. The road was all dust, and there were cars in front of the runners to make more of it. One man stopped after nine miles because he felt poorly, and got a lift, and waved to people. The car broke down, so he got out and ran the rest, and came in first, and was very nearly given the medal before somebody mentioned the car. The one who really won was looked after by two friends who gave him all the wrong things, and carried him over the line with his feet still going. A postman from Cuba had lost his money playing dice, and ran in his ordinary shoes and his trousers cut off at the knee. He stopped to talk to people, and he stole two peaches, and then he found an orchard and ate some apples, and they were bad, so he lay down. He got up again and came fourth. Another man was chased a mile off the course by dogs. He came ninth. The core is the sun."
ORIGIN = {
    "maker": "people who wanted to see what would happen",
    "today": "run, or do not, and see where you come",
    "needs": "a very hot sun with rays in three colours, a road with dust coming off it that goes all the way round over seven hills, a car with a runner sitting in the back waving, a car that has broken down, a man being carried with his feet still going, a postman asleep under an apple tree with his shoes off, two peaches, a man going across a field with two dogs after him, a well with a very long queue, timekeepers with a big watch, a medal that is on its way back, a stand with people in straw hats, a finishing tape, a steam train going the easy way, a balloon with a man looking down, corn on both sides, a cow, a snake on the road, a signpost pointing two ways, runners sitting down on milestones, and a vulture who has read the weather",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def hill(a):
    """How high the road is as it goes round: seven hills, and lower at the front."""
    return -520 - 110 * math.sin(a) + 58 * math.sin(7 * a)


def road(a, out=0.0, up=0.0):
    return on_(a, hill(a) + up, 800 + out)


def along(a):
    g = W.unit(road(a + 0.01) - road(a)); o = on_(a, 0, 1); return g, W.unit(np.cross(o, g)) * (1 if np.cross(o, g)[1] > 0 else -1), o


def sun(w):
    N = 560; w.part = "sun"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); b = math.sin(6 * d[0] + 3 * d[1]) + math.sin(7 * d[1] - 4 * d[2]); w.plate(d * (486 + 10 * (b > 0.9)), W.unit(d + 0.2 * np.array([math.sin(5 * i), math.cos(3 * i), 0])), W.unit(np.cross(d, UP) + 0.001 * X), (48, 12, 64), GOLD if b > -0.35 else W.BLUE)
    w.part = "ray of the sun"
    for q in range(26):
        a = math.tau * q / 26; d = np.array([math.cos(a), math.sin(a), 0.0]); s = np.array([-math.sin(a), math.cos(a), 0.0]); L = 5 if q % 2 else 7
        for k in range(L):
            r = 552 + 47 * k; p = d * r + s * 20 * math.sin(1.1 * k + q); wide = 62 * (1 - k / L) + 12
            if -330 < p[1]:
                w.plate(p, Z, W.unit(d + s * 0.45 * math.cos(1.1 * k + q)), (wide, 17, 45), (RUBY, GOLD, JADE)[q % 3])
    w.part = "face of the sun"
    for e in (-1, 1):
        d = W.unit(np.array([0.33 * e, 0.24, 1.0]))
        for m in range(5):
            b = -0.9 + 0.45 * m; p = d * 530 + X * 72 * math.sin(b) + UP * 44 * math.cos(b); w.plate(p, W.unit(p), W.unit(np.array([math.cos(b), -0.55 * math.sin(b), 0.001])), (26, 20, 38), RUBY)
        d = W.unit(np.array([0.46 * e, -0.06, 1.0])); w.ring(d * 516, d, 36, 28, 14, 11, RUBY)
    for m in range(11):
        b = -1.15 + 0.23 * m; p = np.array([190 * math.sin(b), -60 - 118 * math.cos(b), 0]); p[2] = math.sqrt(528 ** 2 - p[0] ** 2 - p[1] ** 2); w.plate(p, W.unit(p), W.unit(np.array([math.cos(b), 0.62 * math.sin(b), 0.001])), (34, 20, 42), RUBY)


def track(w):
    n = 84; r = np.random.default_rng(1904)
    for q in range(n):
        a = math.tau * (q + 0.5) / n; g, u, o = along(a); p = road(a)
        for k in range(-1, 2):
            w.part = "road"; w.plate(p + o * 54 * k, u, g, (50, 13, 58), W.BLUE if (q + k) % 5 else GOLD)
        for e in (-1, 1):
            w.part = "field beside the road"; w.plate(p + o * 124 * e - u * 6, u, g, (76, 13, 54 if e > 0 else 40), JADE if q % 2 else W.BLUE)
        if q % 2 == 0 and not (0.9 < a < 2.3):
            w.part = "corn"
            for e in (-1, 1):
                c = p + o * 142 * e; w.plate(c + UP * 46, o, UP, (9, 9, 88), JADE)
                for t in (-1, 1):
                    w.plate(c + UP * 50 + g * 15 * t, o, W.unit(UP + g * 0.7 * t), (10, 5, 48), JADE)
                w.plate(c + UP * 84 + g * 8, o, UP, (13, 13, 27), GOLD)
    w.part = "dust"
    for q in range(230):
        a = r.uniform(0, math.tau); h = r.uniform(0, 1) ** 2 * 120; k = r.uniform(8, 19); p = road(a, r.uniform(-90, 90), 18 + h)
        if 2.3 > a > 0.9 and h > 60:
            continue
        w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (k, k * 0.7, k), W.BLUE if q % 3 else GOLD)


def car(w, c, g, u, T, name, broken=False):
    s = np.cross(u, g); w.part = name; w.plate(c + u * 40, u, g, (62, 15, 176), T); w.plate(c + u * 62 + g * 58, u, g, (52, 34, 56), W.BLUE); w.plate(c + u * 66 - g * 44, W.unit(u + g * 0.1), g, (62, 28, 34), T); w.plate(c + u * 92 - g * 66, W.unit(g), u, (62, 13, 56), T); w.plate(c + u * 66 + g * 12, u, g, (60, 26, 28), T); w.plate(c + u * 86 - g * 8, g, u, (60, 11, 40), T); w.rod([c + u * 60 + g * 36, c + u * 96 + g * 22], 7, 7, 38, GOLD, normal=s); w.ring(c + u * 101 + g * 20, W.unit(u - g * 0.4), 15, 7, 6, 8, GOLD)
    for e in (-1, 1):
        for m in (-1, 1):
            p = c + g * 62 * m + s * 42 * e + u * 28
            if broken and e == 1 and m == 1:
                p = c + g * 150 + s * 60 + u * 8; w.ring(p, u, 24, 10, 9, 12, GOLD); continue
            w.ring(p, s, 24, 10, 9, 12, GOLD); w.plate(p, s, u, (9, 9, 34), W.BLUE); w.plate(p, s, g, (9, 7, 12), W.BLUE)
        w.plate(c + g * 94 + s * 20 * e + u * 62, g, u, (17, 14, 17), GOLD)


def runner(w, c, g, T, k=1.0, fast=1.0):
    """Leaning forward, one knee up."""
    s = np.cross(UP, g); lean = W.unit(UP + g * 0.28 * fast); w.plate(c + UP * 74 * k, W.unit(np.cross(s, lean)), lean, (34 * k, 23 * k, 46 * k), W.BLUE if T != W.BLUE else JADE); w.plate(c + UP * 50 * k, UP, g, (32 * k, 17 * k, 28 * k), T); w.plate(c + UP * 114 * k + g * 13 * k, UP, g, (24 * k, 27 * k, 26 * k), GOLD); w.plate(c + UP * 74 * k + g * 14 * k, W.unit(np.cross(s, lean)), lean, (17 * k, 6, 17 * k), RUBY)
    for e in (-1, 1):
        a = c + UP * 46 * k + s * 9 * e * k; b = a + (g * 26 - UP * 12) * k if e > 0 else a + (-g * 9 - UP * 24) * k; f = b + (-UP * 26 + g * 4) * k if e > 0 else b + (-g * 24 - UP * 8) * k; w.rod([a, b, f], 11 * k, 11 * k, 24 * k, GOLD, normal=s); w.plate(f + g * 7 * k - UP * 3, UP if e > 0 else W.unit(UP - g), g, (11 * k, 8 * k, 24 * k), RUBY); a = c + UP * 88 * k + s * 23 * e * k; b = a + (-g * 17 * e - UP * 16) * k; w.rod([a, b, b + (g * 20 + UP * 11) * k], 9 * k, 9 * k, 22 * k, GOLD, normal=s)


def race(w):
    w.part = "runner"
    for q in range(13):
        a = 0.05 + 0.475 * q + 0.05 * math.sin(3 * q)
        if 0.98 < a < 2.35:
            continue
        g, u, o = along(a); runner(w, road(a, (-32, 0, 34)[q % 3], 8), g, (JADE, RUBY, W.BLUE)[q % 3], 1.0)
    a = 1.90; g, u, o = along(a); c = road(a, -20, 8); car(w, c, g, u, RUBY, "car with a runner in the back"); w.part = "runner in the back of a car"; folk(w, c + u * 76 - g * 40, W.unit(o * 0.8 + g * 0.3), W.BLUE, 0.85, GOLD, ((0.1, 1.3), (0.3, 0.0)), JADE); a = 0.42; g, u, o = along(a); car(w, road(a, 20, 8), g, u, W.BLUE, "car that has broken down", True); w.part = "man looking at an engine"; folk(w, road(a + 0.15, 45, 8), -g, RUBY, 0.95, GOLD, ((0.5, 0.8), (0.4, 0.0)), W.BLUE); w.part = "man being carried with his feet still going"; a = 1.50; g, u, o = along(a); c = road(a, 26, 34); runner(w, c, g, RUBY, 1.12); w.part = "friend who carried him"
    for e in (-1, 1):
        folk(w, c - UP * 26 + np.cross(UP, g) * 66 * e - g * 8, g, JADE, 1.05, GOLD, ((0.6, 0.2), (0.6, 0.2)), W.BLUE)
    w.part = "finishing tape"; a = 1.27; g, u, o = along(a)
    for e in (-1, 1):
        c = road(a, 92 * e, 0)
        for k in range(5):
            w.plate(c + UP * (22 + 40 * k), g, UP, (17, 17, 37), RUBY if k % 2 else W.BLUE)
        w.plate(c + UP * 214, g, UP, (24, 24, 24), GOLD)
    for q in range(5):
        w.plate(road(a, 34 * (q - 2), 100 - 3 * (q - 2) ** 2), g, o, (12, 5, 32), GOLD)
    w.part = "timekeeper"
    for q in range(2):
        folk(w, road(1.16, -40 + 88 * q, 8), -g, W.BLUE, 1.0, GOLD, ((0.6, 0.6), (0.4, 0.0)), RUBY)
    c = road(1.16, 4, 66); w.part = "big watch"; w.ring(c, g, 27, 12, 10, 13, GOLD); w.plate(c + UP * 7, g, UP, (6, 6, 17), RUBY)


def others(w):
    low = -700.0; w.part = "ground in the middle"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 72.0 * i, 72.0 * j; r = math.hypot(x, z)
            if r < 585:
                w.plate(np.array([x, low - 70 + 9 * math.sin(0.02 * x), z]), UP, X, (68, 13, 68), JADE if (i + 2 * j) % 4 == 0 else W.BLUE)
    y = low - 56; c = np.array([-250.0, y, 440.0]); w.part = "apple tree"; w.rod([c - X * 90 - Z * 50, c - X * 84 - Z * 50 + UP * 110, c - X * 60 - Z * 50 + UP * 190], 40, 36, 46, RUBY, normal=Z); t = c + np.array([-60.0, 262, -50]); leafy(w, t, 96, 62, JADE, 1.35); w.part = "apple"
    for q in range(17):
        v = 1 - 2 * (q + 0.5) / 17; m = math.sqrt(1 - v * v); d = np.array([m * math.cos(2.4 * q), v, m * math.sin(2.4 * q)]); w.plate(t + d * 121, d, W.unit(np.cross(d, UP) + 0.01 * X), (21, 17, 21), RUBY)
    w.part = "postman asleep"; w.plate(c + UP * 13 + X * 20, UP, X, (44, 24, 74), W.BLUE); w.plate(c + UP * 14 - X * 40, UP, X, (30, 28, 30), GOLD); w.plate(c + UP * 34 - X * 34, W.unit(UP + X * 0.3), X, (40, 9, 46), RUBY); w.plate(c + UP * 30 + X * 14, UP, Z, (15, 11, 50), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 9 + X * 78 + Z * 12 * e, UP, X, (17, 16, 44), RUBY); w.plate(c + UP * 9 + X * 112 + Z * 12 * e, UP, X, (12, 11, 26), GOLD); w.part = "his ordinary shoes"; w.plate(c + UP * 9 + X * (120 + 6 * e) + Z * (60 + 13 * e), UP, X, (17, 15, 38), W.BLUE); w.plate(c + UP * 21 + X * (106 + 6 * e) + Z * (60 + 13 * e), UP, X, (17, 9, 15), W.BLUE); w.part = "postman asleep"
    w.part = "peach"; w.plate(c + np.array([20.0, 9, 60]), UP, X, (17, 17, 17), GOLD); w.plate(c + np.array([44.0, 9, 66]), UP, X, (17, 17, 17), GOLD); w.part = "man with two dogs after him"; g = W.unit(np.array([0.9, 0, 0.35])); c = np.array([230.0, y, 440.0]); runner(w, c, g, GOLD, 1.25, 1.6); w.part = "dog who is after him"
    for q in range(2):
        p = c - g * (110 + 92 * q) + np.cross(UP, g) * (30 - 60 * q); w.plate(p + UP * 36, W.unit(UP + g * 0.15), g, (27, 27, 66), RUBY); w.plate(p + UP * 54 + g * 46, UP, g, (26, 25, 34), RUBY); w.plate(p + UP * 48 + g * 69, UP, g, (17, 14, 19), W.BLUE); w.rod([p + UP * 44 - g * 34, p + UP * 62 - g * 62], 8, 8, 28, RUBY, normal=np.cross(UP, g))
        for m in (-1, 1):
            for e in (-1, 1):
                w.plate(p + UP * 15 + g * (32 * m) + np.cross(UP, g) * 9 * e, np.cross(UP, g), W.unit(-UP + g * 0.9 * m), (9, 9, 36), RUBY)
    w.part = "well"; c = np.array([60.0, y, 330.0])
    for k in range(3):
        w.ring(c + UP * (16 + 26 * k), UP, 46, 24, 17, 12, W.BLUE if k % 2 else JADE)
    for e in (-1, 1):
        w.plate(c + X * 52 * e + UP * 110, X, UP, (12, 12, 130), GOLD); w.plate(c + Z * 28 * e + UP * 186, W.unit(UP + Z * 0.8 * e), X, (72, 9, 140), RUBY)
    w.part = "person waiting for a drink"
    for q in range(9):
        p = c + np.array([-76.0 - 38 * q, 0, 30 + 26 * math.sin(1.1 * q)]); folk(w, p, X, (JADE, GOLD, W.BLUE, RUBY)[q % 4], 0.92, GOLD, ((0.3, -0.2), (0.4, -0.2)), W.BLUE) if q != 5 else runner(w, p, X, JADE, 0.95, 0.2)
    w.part = "stand"
    for k in range(4):
        for q in range(9):
            a = 2.52 + 0.062 * q; w.plate(on_(a, -330 + 48 * k, 905 + 38 * k), UP, on_(a + 1.57, 0, 1), (38, 15, 60), GOLD if k % 2 else W.BLUE)
            if (q + k) % 2 and k < 3:
                w.part = "person in a straw hat"; p = on_(a, -322 + 48 * k, 905 + 38 * k); f = -on_(a, 0, 1); folk(w, p, f, (RUBY, JADE, W.BLUE)[(q + k) % 3], 0.72, GOLD, ((0.2, 1.1) if q % 3 == 0 else (0.4, 0.1), (0.3, 0.0)), W.BLUE); w.ring(p + UP * 101, UP, 15, 6, 9, 8, GOLD); w.part = "stand"
    w.part = "medal on its way back"; c = np.array([640.0, 60.0, 560.0]); f = W.unit(np.array([-0.4, 0, 0.8])); s = np.cross(UP, f); w.ring(c, f, 74, 24, 17, 20, GOLD); w.plate(c, f, UP, (92, 13, 92), GOLD); w.plate(c + f * 13, f, UP, (17, 9, 62), RUBY)
    for e in (-1, 1):
        for k in range(4):
            w.plate(c + UP * (104 + 42 * k) + s * (14 + 13 * k) * e, f, W.unit(UP + s * 0.32 * e), (32, 8, 40), RUBY if k % 2 else W.BLUE)
    w.part = "train going the easy way"
    for q in range(6):
        a = 3.75 + 0.21 * q; c = on_(a, -120, 950); g = np.array([-math.sin(a), 0, math.cos(a)]); o = on_(a, 0, 1); T = RUBY if q == 5 else (JADE, W.BLUE)[q % 2]; w.plate(c + UP * 44, UP, g, (76, 74, 170), T); w.plate(c + UP * 88, UP, g, (88, 10, 180), GOLD); w.plate(c - UP * 28, UP, g, (92, 9, 194), W.BLUE)
        for e in (-1, 1):
            w.ring(c + g * 52 * e - o * 44, o, 20, 11, 10, 9, GOLD); w.plate(c + g * 42 * e - o * 43 + UP * 54, o, UP, (34, 8, 30), GOLD)
        if q == 5:
            w.ring(c + g * 40 + UP * 118, UP, 15, 48, 9, 8, GOLD)
            for k in range(6):
                w.ring(c + g * (40 - 40 * k) + UP * (166 + 20 * k), UP, 20 + 6 * k, 13, 11, 8, W.BLUE)
    w.part = "balloon with a man in it"; c = np.array([-560.0, 610.0, 430.0])
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(c + d * 108 * (1 + 0.12 * (v < -0.4)), d, W.unit(np.cross(d, UP) + 0.01 * X), (36, 10, 38), (RUBY, W.BLUE)[int(a / math.tau * 6 + 60) % 2])
    p = c - UP * 220; w.plate(p, UP, X, (52, 11, 52), GOLD); folk(w, p + UP * 6, W.unit(np.array([0.4, 0, 0.4])), JADE, 0.62, GOLD, ((0.5, 0.8), (0.3, 0.0)), RUBY)
    for e in (-1, 1):
        w.plate(p + X * 28 * e + UP * 26, X, UP, (54, 7, 44), GOLD); w.plate(p + Z * 28 * e + UP * 20, Z, UP, (48, 7, 32), GOLD); w.rod([p + X * 28 * e + UP * 50, c + np.array([70.0 * e, -96, 0])], 4, 4, 34, W.BLUE, normal=Z)
    w.part = "vulture who has read the weather"; c = np.array([330.0, 800.0, 420.0]); w.plate(c, UP, Z, (34, 28, 76), W.BLUE); w.plate(c + Z * 48 - UP * 8, UP, Z, (17, 17, 26), RUBY); w.plate(c + Z * 66 - UP * 14, UP, Z, (9, 12, 15), GOLD)
    for e in (-1, 1):
        for k in range(4):
            w.plate(c + X * (38 + 44 * k) * e + UP * 7 * k - Z * 6 * k, W.unit(UP - X * 0.18 * e), Z, (40, 7, 72 - 9 * k), JADE if k % 2 else W.BLUE)
    w.part = "signpost pointing two ways"; c = road(2.28, 118, 0); w.plate(c + UP * 82, Z, UP, (13, 13, 164), W.BLUE)
    for e, h in ((-1, 146), (1, 116)):
        w.plate(c + UP * h + X * 46 * e + Z * 11, Z, X, (26, 8, 92), GOLD if e > 0 else RUBY)
    w.part = "snake on the road"; a = 2.18; g, u, o = along(a); w.rod([road(a, -60 + 20 * k, 13) + g * 18 * math.sin(1.5 * k) for k in range(7)], 11, 10, 17, JADE, normal=u); w.part = "runner sitting on a milestone"
    for a in (2.05, 0.80, 5.9):
        g, u, o = along(a); c = road(a, 74, 8); w.plate(c + UP * 22, o, UP, (38, 34, 44), W.BLUE); w.plate(c + UP * 68, -o, UP, (32, 22, 46), JADE); w.plate(c + UP * 104 - o * 8, UP, o, (24, 25, 24), GOLD)
        for e in (-1, 1):
            w.rod([c + UP * 50 + g * 10 * e - o * 12, c + UP * 46 + g * 12 * e - o * 38, c + UP * 12 + g * 12 * e - o * 44], 11, 11, 24, GOLD, normal=g)
    w.part = "cow"; c = np.array([400.0, y, 330.0]); g = W.unit(np.array([-0.6, 0, 0.8])); s = np.cross(UP, g); w.plate(c + UP * 58, UP, g, (44, 46, 92), W.BLUE); w.plate(c + UP * 74, UP, g, (48, 17, 34), RUBY); w.plate(c + UP * 84 + g * 60, UP, g, (30, 28, 42), W.BLUE); w.plate(c + UP * 78 + g * 86, g, s, (20, 12, 26), GOLD)
    for e in (-1, 1):
        for m in (-1, 1):
            w.plate(c + s * 15 * e + g * 33 * m + UP * 17, g, UP, (12, 12, 34), W.BLUE)


def build(w):
    sun(w)
    track(w)
    race(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "ray of the sun", "face of the sun", "road", "field beside the road", "corn", "dust", "car with a runner in the back", "runner in the back of a car", "car that has broken down", "man looking at an engine", "man being carried with his feet still going", "friend who carried him", "finishing tape", "timekeeper", "big watch", "runner sitting on a milestone", "runner", "ground in the middle", "apple tree", "apple", "postman asleep", "his ordinary shoes", "peach", "man with two dogs after him", "dog who is after him", "well", "person waiting for a drink", "stand", "person in a straw hat", "medal on its way back", "train going the easy way", "balloon with a man in it", "vulture who has read the weather", "signpost pointing two ways", "snake on the road", "cow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Sunflowers", "cytoplasm": ("Windfalls", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Maize", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sunflower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Greyhound", "element": "Mass", "count": 2},
    {"species": "Kangaroo", "element": "Time", "count": 4},
    {"species": "Geococcyx", "element": "Charge", "count": 2},
    {"species": "Ostrich", "element": "Space", "count": 4},
]
HIVES = []
