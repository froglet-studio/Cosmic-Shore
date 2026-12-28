"""The music room of a palace in a marsh, in November 1772, near the end of the last piece."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "blewouthiscandle"
SEED = 5186
NAME = "One of Them Blew Out His Candle and Left"
DESCRIPTION = "The prince liked it here. It was only meant to be for the summer. He had built it in the middle of nowhere, with a hundred and twenty-six rooms, and he had a theatre, and another one for puppets, and an orchestra, and he did not see why anybody would want to go home. It was November. They had not seen their wives since May, there was not room for wives, he had said so. So they went to the man who wrote the music, and asked him if he could have a word. He did not have a word. He wrote something. It goes along like all of the others until you think that it has finished, and then there is a slow bit. The first oboe plays a few notes by himself, and stops, and leans over, and blows out his candle, and picks up his oboe, and goes. Then the second horn. Then the bassoon. The prince sat there. One after another they tiptoed off, and it got darker, and thinner, and he could hear their shoes on the stairs. At the end there were two violins, very quiet, with two candles, and one of them was the man who wrote it. Then there were none. The prince stood up. He said, well, if they are all going then we had better go too. The coaches were at the door in the morning. The core is the last violin. It has about nine notes left."
ORIGIN = {
    "maker": "a man who did not like to complain",
    "today": "if you want to go home then play more quietly",
    "needs": "a round white and gold hall in the dark with tall mirrors and painted clouds, music stands in rings with a candle on each, most of them out with a thread of smoke going up, empty chairs, one pushed over, a pair of drums, a double bass leaning on a wall, men in wigs and long coats going out on tiptoe with cases under their arms, one looking back, a prince in an armchair with a hand on his chin, frost on the windows and a long flat marsh outside, coaches, and in the middle an enormous violin with two candles lit beside it and a bow lying across the strings",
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
FACE = Z


def violin(w):
    """It has about nine notes left."""
    def hole(x, y):
        """The two long f-shaped holes."""
        for e in (-1, 1):
            u = (x * e - 0.40) - 0.10 * math.sin(-3.6 * (y + 0.02)) * 1.0
            if abs(y + 0.02) < 0.40 and abs(u) < 0.030:
                return True
        return False
    def skin_(x, y, d):
        if d @ FACE < 0.10:
            return RUBY
        if hole(x, y):
            return None
        return GOLD
    w.part = "front of the violin"
    coat(w, skin_, 2450, 490)
    w.part = "f-shaped hole"
    for e in (-1, 1):
        L = []
        for t in np.linspace(-0.40, 0.40, 15):
            y = t - 0.02; x = e * (0.40 + 0.10 * math.sin(-3.6 * (y + 0.02))); L.append((x, y))
        for (x0, y0), (x1, y1) in zip(L, L[1:]):
            a, n = spot(FACE, x0, y0, 514); b, m = spot(FACE, x1, y1, 514); w.plate((a + b) / 2, n + m, b - a, (28, 26, 0.93 * float(np.linalg.norm(b - a))), W.BLUE)
        for (x, y) in (L[0], L[-1]):
            p, n = spot(FACE, x + 0.045 * (1 if y < 0 else -1) * e * -1, y, 516); w.ring(p, n, 24, 22, 17, 8, W.BLUE)
    w.part = "edge of the violin"
    for k in range(64):
        g = math.tau * k / 64; d = W.unit(np.array([math.cos(g), math.sin(g), 0.10])); d2 = np.array([-math.sin(g), math.cos(g), 0.0]); w.plate(d * 522, d, d2, (44, 28, math.tau * 522 / 64 * 0.92), RUBY)
    w.part = "bridge"
    for x in (-0.20, -0.12, -0.04, 0.04, 0.12, 0.20):
        p, n = spot(FACE, x, -0.06, 0); c = np.array([500 * math.sin(x), -40.0, 505.0]); h = 62 - 260 * x * x; w.plate(c + Z * h / 2, UP, Z, (34, 20, h + 30), W.BLUE)
    w.part = "string"
    for q in range(4):
        x = -45 + 30 * q; P = [np.array([x * 0.55, 470.0 + 0, 320.0]), np.array([x * 0.8, 230.0, 484.0]), np.array([x, -40.0, 596.0]), np.array([x * 0.8, -250.0, 520.0])]
        for a, b in zip(P, P[1:]):
            m = max(2, int(float(np.linalg.norm(b - a)) / 56)); w.rod([a + (b - a) * t for t in np.linspace(0, 1, m + 1)], 9, 9, 56, JADE, normal=Z)
    w.part = "neck and scroll"
    ax = W.unit(np.array([0.0, 0.92, -0.10])); b0 = np.array([0.0, 440.0, 292.0])
    for j in range(9):
        c = b0 + ax * (30 + 58 * j) ; w.plate(c, Z, UP, (112 - 4 * j, 34, 55), RUBY)
    c = b0 + ax * 560
    for R in (26, 58):
        for e in (-1, 1):
            w.ring(c + X * 34 * e, X, R, 40, 24, max(7, int(R / 5)), RUBY)
    for j, e in ((6, -1), (7, 1), (7.6, -1), (8.2, 1)):
        q = b0 + ax * (30 + 58 * j) + X * 92 * e; w.rod([q - X * 32 * e, q + X * 24 * e], 13, 13, 50, W.BLUE, normal=Z); w.plate(q + X * 44 * e, Z, UP, (34, 12, 42), W.BLUE)
    w.part = "tail piece"
    for j in range(5):
        y = -0.42 - 0.09 * j; p, n = spot(FACE, 0, y, 530); w.plate(p, n, X, (44, 22, 126 - 15 * j), RUBY)
    w.part = "bow"
    v = W.unit(np.array([1.0, 0.16, 0.0])); c = np.array([60.0, 70.0, 640.0]); w.rod([c + v * t + Z * (22 - 0.00012 * t * t) for t in np.linspace(-560, 560, 21)], 19, 19, 54, JADE, normal=Z); w.rod([c + v * t - Z * 16 for t in np.linspace(-530, 530, 19)], 12, 5, 56, W.BLUE, normal=Z)
    w.plate(c + v * 520 + Z * 4, Z, v, (34, 40, 60), GOLD)


def candle(w, c, lit, k=1.0):
    w.rod([c, c + UP * 58 * k], 15 * k, 15 * k, 28 * k, W.BLUE, normal=X)
    if lit:
        for q in range(4):
            w.plate(c + UP * (76 + 13 * q) * k, X if q % 2 else Z, UP, ((17, 24, 17, 8)[q] * k, 8 * k, 17 * k), GOLD)
        for R in (44, 74):
            w.ring(c + UP * 92 * k, Z, R * k, 5, 10, int(R / 4), GOLD)
    else:
        w.rod([c + UP * (70 + 30 * z) * k + X * 12 * math.sin(1.4 * z + c[0]) for z in range(6)], 8, 6, 30, JADE, normal=Z, taper=lambda t: 1.2 - 0.5 * t)


def hall(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        mirror = k % 4 in (1, 2)
        for j in range(11):
            y = -630 + 112 * j; R = min(1040, math.sqrt(1125 ** 2 - (abs(y) + 58) ** 2) - 12)
            if mirror and 2 <= j <= 7:
                continue
            w.part = "white wall"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 107), W.BLUE)
        if k % 4 == 1:
            w.part = "tall window with frost on"; a2 = a + math.pi / n; o2 = on_(a2, 0, 1); t2 = np.cross(UP, o2); b = on_(a2, 0, 1010)
            P = [b + t2 * -160 + UP * y for y in np.linspace(-455, 170, 9)] + [b + t2 * -160 * math.cos(g) + UP * (170 + 110 * math.sin(g)) for g in np.linspace(0.4, math.pi - 0.4, 6)] + [b + t2 * 160 + UP * y for y in np.linspace(170, -455, 9)]
            w.rod(P, 28, 26, 72, GOLD, normal=o2)
            w.rod([b + UP * y for y in np.linspace(-455, 265, 11)], 13, 14, 70, GOLD, normal=o2)
            for q in range(3):
                w.rod([b + t2 * x + UP * (-290 + 190 * q) for x in np.linspace(-150, 150, 5)], 13, 14, 70, GOLD, normal=o2)
            for z in range(4):
                for g in range(6):
                    v = t2 * math.cos(math.pi * g / 3) + UP * math.sin(math.pi * g / 3); w.plate(b + t2 * (-80 + 160 * (z % 2)) + UP * (-380 + 190 * (z // 2) * 2 + 40 * z) + v * 27, o2, v, (6, 5, 40), JADE)
        elif k % 4 == 3 and j:
            w.part = "gold curl on the wall"; a2 = a + math.pi / n; o2 = -on_(a2, 0, 1); t2 = np.cross(UP, o2)
            for e in (-1, 1):
                w.rod([on_(a2, 60, 1015) + t2 * e * (12 + 13 * g) * math.cos(1.1 * g) + UP * (13 * g + 6) * math.sin(1.1 * g) for g in np.linspace(0.3, 5.2, 13)], 13, 11, 27, GOLD, normal=o2)
    w.part = "shiny floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = np.array([84.0 * i, FL - 13, 84.0 * j]); R = math.hypot(p[0], p[2])
            if R < 800:
                w.plate(p, UP, X + Z, (54, 14, 54), W.BLUE)
                if R < 760:
                    w.plate(p + X * 42 + Z * 42, UP, X + Z, (54, 14, 54), JADE if (i + j) % 5 == 0 else W.BLUE)


def players(w):
    r = np.random.default_rng(23)
    for R, m, off in ((560, 9, 0.0), (760, 11, 0.12)):
        for q in range(m):
            a = 0.62 + off - q * (math.pi + 1.24 + 2 * off) / (m - 1); c = on_(a, FL, R + 30); f = -on_(a, 0, 1); s = np.cross(UP, f)
            if math.sin(a) > 0.80:
                continue
            w.part = "music stand"; w.rod([c, c + UP * 170], 11, 11, 54, GOLD, normal=X); w.plate(c + UP * 196 , W.unit(-f + UP * 0.45), s, (62, 9, 96), GOLD); w.plate(c + UP * 200 - f * 9, W.unit(-f + UP * 0.45), s, (52, 6, 84), W.BLUE)
            for e in range(3):
                w.rod([c + UP * 12, c + on_(2.1 * e + q, 0, 44)], 9, 9, 40, GOLD, normal=UP)
            lit = R == 560 and q in (0, m - 1)
            w.part = "candle that is still lit" if lit else "candle that is out"; candle(w, c + UP * 226 + s * 56, lit)
            if R == 760 and q % 2 == 0:
                w.part = "empty chair"; b = on_(a, FL, R + 120); u = UP
                if float(np.linalg.norm(b + UP * 60)) < 1090:
                    w.plate(b + UP * 66, UP, f, (58, 10, 58), RUBY); w.plate(b + UP * 122 - f * 30, f, UP, (54, 9, 92), RUBY)
                    for e in (-1, 1):
                        for z in (-1, 1):
                            w.rod([b + s * 24 * e + f * 24 * z + UP * 3, b + s * 24 * e + f * 24 * z + UP * 60], 8, 8, 54, RUBY, normal=f)
    w.part = "man going out on tiptoe"
    for x, z, fx, fz, t in ((-400, 760, -0.9, 0.3, JADE), (-650, 560, -0.9, 0.2, RUBY), (420, 760, 0.9, 0.2, RUBY), (670, 540, 0.8, 0.3, JADE)):
        p, f, u, s = man(w, np.array([float(x), FL + 24, float(z)]), W.unit(X * fx + Z * fz), t, 0.95, GOLD, ((0.5, -0.5), (0.7, 0.4)), W.BLUE)
        for e in (-1, 1):
            for j in range(2):
                w.ring(p(-6, 306 - 32 * j, 40 * e), u, 15, 27, 11, 7, W.BLUE)
        w.plate(p(-46, 286, 0), f, u, (17, 13, 52), RUBY if t == JADE else JADE); w.rod([p(40, 190, -78), p(-90, 176, -88)], 54, 26, 62, GOLD, normal=s)
    w.part = "prince with his hand on his chin"
    c = np.array([150.0, FL, 800.0]); f = W.unit(-Z + X * -0.1); s = np.cross(UP, f); w.plate(c + UP * 66, UP, f, (112, 30, 96), RUBY); w.plate(c + UP * 150 - f * 50, f, UP, (120, 20, 170), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 104 + s * 64 * e, UP, f, (20, 20, 96), GOLD)
    for j in range(3):
        w.ring(c + UP * (104 + 34 * j) - f * 6, UP, 42, 31, 15, 10, JADE)
    ball(w, c + UP * 224, 33, UP, GOLD, 19, 11)
    for e in (-1, 1):
        w.ring(c + UP * 218 + s * 38 * e, UP, 14, 40, 11, 7, W.BLUE)


def build(w):
    violin(w)
    players(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "front of the violin", "f-shaped hole", "edge of the violin", "bridge", "string", "neck and scroll", "tail piece", "bow", "white wall", "tall window with frost on", "gold curl on the wall", "shiny floor", "music stand", "candle that is still lit", "candle that is out", "empty chair", "man going out on tiptoe", "prince with his hand on his chin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waltz", "membrane": "Mindthecandles", "cytoplasm": ("Kindling", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "MoonMoth", "element": "Charge", "count": 3},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
