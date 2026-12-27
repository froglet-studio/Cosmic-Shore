"""A square in Rome, on the tenth of September 1586, with nine hundred men in it, and all of them are holding a rope."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "wateronthe"
SEED = 5180
NAME = "Nobody Is to Say a Word"
DESCRIPTION = "It is one piece of stone. It is as tall as eight giraffes, and it came from Egypt, and it had been standing round the back for fifteen hundred years. The pope wanted it at the front. They asked everybody how you would move a thing like that, and five hundred people came with ideas, and one of them had brought a model made of lead. So they gave it to him. He had seventy-five horses, and forty big wheels, and a trumpet that meant pull, and a bell that meant stop. He was so worried that he kept some horses saddled at the gate, for running away on. And because nobody would be able to hear the bell, there was a rule. Nobody watching is to say one word. They had put up a gallows, so that people would remember it. It got half way. It was leaning up there on its ropes, and it stopped, and the ropes had begun to smoke. There were thousands of people, and not a sound. And then a sailor, who knew about ropes, shouted, Water on the ropes. So they threw water on them, and they went tight, and up it went. That is what people say. They say that he was not hanged, he was given a job, for ever, bringing the palm leaves. It may not be true. The core is the brass ball off the top. Everyone knew that it had Julius Caesar in it. They opened it, and it had some dust in, and a bit of rust."
ORIGIN = {
    "maker": "a man who kept a fast horse by the gate",
    "today": "if it smokes then somebody has to shout",
    "needs": "a round square with people packed in tiers all round it with their hands over their mouths, big wooden wheels lying flat with horses walking round them, ropes going up from every one of them to a great timber tower, in the tower a tall pointed stone leaning half way up with bands of iron on it, thin smoke from the ropes, buckets of water being thrown, a trumpet, a bell, a gallows with nobody on it, a sailor with a mouth wide open, a saddled horse by a gate, and in the middle at the top of the stone an enormous brass ball with a seam and dents where soldiers shot at it",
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



FL = -700.0


def stone(w):
    """Everyone knew that it had Julius Caesar in it."""
    r = np.random.default_rng(3); dents = [W.unit(np.array([r.normal() * 0.8, r.normal() * 0.7, 0.7 + abs(r.normal()) * 0.4])) for _ in range(7)]
    def skin_(x, y, d):
        m = max(float(d @ q) for q in dents)
        if m > 0.9955:
            return None
        if m > 0.988:
            return RUBY
        return GOLD
    w.part = "brass ball"
    coat(w, skin_, 2400, 490)
    for y, rr, t in ((0.0, 516, RUBY), (0.09, 514, JADE), (-0.09, 514, JADE)):
        n = 64 if y == 0 else 58
        for k in range(n):
            g = math.tau * (k + 0.5) / n; d = np.array([math.cos(g) * math.cos(y), math.sin(y), math.sin(g) * math.cos(y)]); w.plate(d * rr, d, np.cross(UP, d), (28 if y == 0 else 13, 24, math.tau * rr * math.cos(y) / n * 0.92), t)
    w.part = "spike on the ball"
    for j in range(5):
        w.ring(np.array([0, 520.0 + 62 * j, 0.0]), UP, 46 - 8 * j, 56, 16, 9 - j, JADE)
    w.part = "tall stone"
    ax = W.unit(np.array([0.62, 0.50, -0.60])); s, v = W.tangent_pair(ax)
    ax = W.unit(np.array([-0.80, -0.56, 0.10])); s = W.unit(np.cross(UP, ax)); v = np.cross(ax, s)
    for j in range(11):
        c = ax * (512 + 56 * j); h = 118 + 10 * j
        if float(np.linalg.norm(c)) + h > 1128:
            break
        for d, a in ((s, v), (-s, v), (v, s), (-v, s)):
            for e in (-1, 1):
                w.plate(c + d * h + a * h * 0.5 * e, d, ax, (h * 0.94, 11, 52), RUBY if j % 4 else JADE)


def square(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(12):
            y = -330 + 88 * j; R = min(1070, math.sqrt(1125 ** 2 - (abs(y) + 46) ** 2) - 12)
            if y > 560:
                continue
            w.part = "wall of the square"
            if j in (3, 4, 5, 6) and k % 3 == 1:
                continue
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 83), W.BLUE)
        if k % 3 == 1:
            w.part = "arch"; P = [on_(a, y, 1035) + np.cross(UP, o) * e * 70 for e, y in ((-1, -110), (-1, 40), (-1, 160))] + [on_(a, 160 + 70 * math.sin(g), 1035) - np.cross(UP, o) * 70 * math.cos(g) for g in np.linspace(0.5, math.pi - 0.5, 4)] + [on_(a, y, 1035) + np.cross(UP, o) * 70 for y in (160, 40, -110)]
            w.rod(P, 24, 20, 56, GOLD, normal=o)
    w.part = "step"
    for j in range(3):
        for k in range(48):
            a = math.tau * k / 48
            if math.sin(a) < 0.72:
                w.plate(on_(a, -596 + 88 * j, 812 + 68 * j), UP, on_(a, 0, 1), (math.tau * (812 + 68 * j) / 48 * 0.94, 14, 64), W.BLUE); w.plate(on_(a, -640 + 88 * j, 778 + 68 * j), on_(a, 0, 1), UP, (math.tau * (778 + 68 * j) / 48 * 0.94, 12, 74), W.BLUE)
    w.part = "somebody not saying a word"
    for j in range(3):
        m = 34
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; o = on_(a, 0, 1)
            if math.sin(a) > 0.66:
                continue
            c = on_(a, -588 + 88 * j, 815 + 66 * j); t = (JADE, RUBY, W.BLUE)[(k + j) % 3]; w.ring(c + UP * 28, UP, 25, 40, 13, 7, t); ball(w, c + UP * 76, 23, UP, GOLD, 16, 9); w.plate(c + UP * 70 - o * 30, o, np.cross(UP, o), (15, 10, 30), t)
    w.part = "paving"
    for R in range(80, 760, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)


def tower(w):
    T = np.array([0.0, 640.0, 0.0])
    w.part = "timber"
    L = [np.array([x, 0.0, z]) for x, z in ((620, 300), (620, -380), (-620, -380), (-620, 300))]
    for q in L:
        w.rod([q * (1 - 0.16 * t) + UP * (FL + 20 + 1270 * t) for t in np.linspace(0, 1, 18)], 46, 46, 72, JADE, normal=X)
    for y in (-60, 330, 560):
        t = (y - FL - 20) / 1270
        for a, b in zip(L, L[1:] + L[:1]):
            if a[2] > 0 and b[2] > 0 and y < 300:
                continue
            p, q = a * (1 - 0.16 * t) + UP * y, b * (1 - 0.16 * t) + UP * y; m = int(float(np.linalg.norm(p - q)) / 70); w.rod([p + (q - p) * z for z in np.linspace(0.04, 0.96, m)], 34, 34, 70, JADE, normal=UP)
    w.part = "big flat wheel with a horse"
    for q, (x, z) in enumerate(((420, 620), (-420, 620), (690, 60), (-690, 60), (430, -560), (-430, -560))):
        c = np.array([float(x), FL, float(z)]); w.ring(c + UP * 50, UP, 34, 96, 18, 9, RUBY)
        for k in range(4):
            o = on_(math.pi / 2 * k + 0.5 + q, 0, 1); w.rod([c + o * 40 + UP * 78, c + o * 128 + UP * 78], 17, 17, 42, RUBY, normal=UP)
            if k % 2 == 0 and q < 4:
                f = np.cross(UP, o); b = c + o * 122 + UP * 0
                w.rod([b - f * 42 + UP * 66, b + f * 40 + UP * 70], 36, 38, 40, GOLD, normal=UP); w.rod([b + f * 44 + UP * 84, b + f * 72 + UP * 122], 20, 24, 34, GOLD, normal=o); w.rod([b + f * 72 + UP * 124, b + f * 104 + UP * 108], 17, 18, 32, GOLD, normal=o)
                for e in (-1, 1):
                    for z_ in (-1, 1):
                        w.rod([b + f * 36 * e + o * 12 * z_ + UP * 3, b + f * 36 * e + o * 12 * z_ + UP * 46], 9, 9, 38, GOLD, normal=f)
        w.part = "rope"
        top = np.array([0.80 * x * 0.9, 585.0, -40.0 + 0.45 * z]); P = [c + UP * 100, top]; w.rod([P[0] + (P[1] - P[0]) * t for t in np.linspace(0, 1, 20)], 13, 13, 44, W.BLUE if q > 3 else RUBY, normal=Z)
        if q < 4:
            w.part = "smoke from a rope"
            for i in range(3):
                b = P[0] + (P[1] - P[0]) * (0.55 + 0.13 * i); w.rod([b + UP * 20 * z_ + X * 10 * math.sin(2 * z_ + i) for z_ in range(1, 6)], 17, 7, 24, JADE, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "big flat wheel with a horse"


def people(w):
    w.part = "sailor who shouted"
    c = np.array([-150.0, FL, 780.0]); p, f, u, s = man(w, c, W.unit(X * 0.4 + Z * 0.7), JADE, 1.15, GOLD, ((0.7, 1.4), (0.7, 1.4)), W.BLUE)
    w.ring(p(54, 334, 0), f, 17, 12, 13, 8, RUBY); w.ring(p(0, 384, 0), u, 42, 13, 17, 11, RUBY)
    w.part = "bucket of water"
    for x, z in ((160, 770), (560, 560), (-590, 540)):
        c = np.array([float(x), FL, float(z)])
        for j in range(3):
            w.ring(c + UP * (16 + 28 * j), UP, 34 + 5 * j, 25, 11, 10, W.BLUE)
        for q in range(8):
            g = 0.28 * q; w.plate(c + UP * (110 + 150 * math.sin(1.4 * g)) - on_(math.atan2(z, x), 0, 1) * 62 * g, UP + X * 0.3 * math.sin(q), X, (22, 14, 22), JADE)
    w.part = "gallows with nobody on it"
    c = np.array([700.0, FL, 330.0]); w.rod([c, c + UP * 330], 22, 22, 60, W.BLUE, normal=X); w.rod([c + UP * 336, c + UP * 336 - X * 130], 22, 22, 44, W.BLUE, normal=UP); w.rod([c + UP * 322 - X * 110, c + UP * 240 - X * 110], 9, 9, 38, GOLD, normal=X); w.ring(c + UP * 206 - X * 110, Z, 25, 9, 9, 9, GOLD)


def build(w):
    stone(w)
    tower(w)
    people(w)
    square(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass ball", "spike on the ball", "tall stone", "wall of the square", "arch", "step", "somebody not saying a word", "paving", "timber", "big flat wheel with a horse", "rope", "smoke from a rope", "sailor who shouted", "bucket of water", "gallows with nobody on it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Chariots", "cytoplasm": ("Dust", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
