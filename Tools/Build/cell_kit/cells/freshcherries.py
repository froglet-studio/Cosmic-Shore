"""Half way up a cliff in Slovenia, in a castle in the mouth of a cave, in the winter of 1483."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "freshcherries"
SEED = 5248
NAME = "He Threw Fresh Cherries at Them"
DESCRIPTION = "His name was Erazem and he was a robber, but he was a knight as well, so it was all done very politely. The emperor had sent an army to get him. The castle was built into the mouth of a cave, half way up a cliff, and there was only one way in, and the army was sitting on it. So the army sat and waited for him to get hungry. That is how you do it. They waited all winter. They had turnips. Then one morning something soft came over the wall and hit the captain on the hat, and it was a cherry. It was a fresh one. There was not a cherry tree inside the castle, or a tree of any kind, and the captain had to sit down. What nobody had told them was that the cave went on. It went on at the back, in the dark, right through the hill, and came out in a wood on the other side, and Erazem had been going out that way to do the shopping. He threw them half an ox as well. It went on for a year and a day, and he would be up there still, but somebody in the kitchen told the army which was the smallest room, and which was the time of day. The core is the cherry. It is on its way down and it is a very good one."
ORIGIN = {
    "maker": "a robber with a good back door",
    "today": "if they are waiting for you to get hungry then throw them some lunch",
    "needs": "a cliff that goes all the way round, with a white castle built into the mouth of a cave half way up it, with steep roofs and little windows and the roof of the cave hanging over the top of it in points, a cherry as big as a house with a stalk and a leaf on, more cherries coming over the wall, a knight at a window with his arm back, an army sitting on the floor with tents and a fire and a big gun, a captain with a cherry on his hat, a soldier who is eating one, a pan of turnips, a man on a ledge with a basket on his back who is going round to the back door, and one very small tower that sticks out by itself, with a flag on it",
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


def cherry(w, c, r, up=UP):
    up = W.unit(up); ball(w, c, r, up, RUBY, 24 if r < 40 else 30, 10); s = W.unit(np.cross(up, Z)); w.rod([c + up * r, c + up * r * 1.9 + s * r * 0.3, c + up * r * 2.7 + s * r * 0.9], 8, 8, 24, JADE, normal=Z)


def big(w):
    w.part = "cherry as big as a house"
    coat(w, lambda x, y, d: GOLD if d[2] > 0.2 and (0.50 < math.hypot(x, y) < 0.68 and 0.35 < math.atan2(y, x) < 1.45 or 0.50 < math.hypot(x, y) < 0.66 and -0.05 < math.atan2(y, x) < 0.14) else RUBY, 1250, 492, size=(52, 16, 64))
    w.part = "stalk"
    P = [np.array([math.sin(0.9 * t) * 420 * t, 500 + 520 * t, 120 - 40 * t]) for t in np.linspace(0, 1, 8)]
    for e in (0, 1):
        w.rod([p + Z * 30 * (e - 0.5) for p in P], 44, 24, 72, JADE, normal=Z)
    w.ring(np.array([0, 494.0, 120.0]), W.unit(np.array([0.1, 1, 0.2])), 74, 26, 34, 11, JADE)
    w.part = "leaf"
    a = np.array([90.0, 660, 130]); f = W.unit(np.array([-0.95, -0.05, 0.16])); n = W.unit(np.array([0.05, 0.55, 0.85])); s = W.unit(np.cross(n, f)); n = np.cross(f, s)
    for i in range(13):
        x = 45.0 * i + 40; wd = 175 * math.sin(math.pi * (i + 0.9) / 14.2) ** 0.8; q = a + f * x - n * 0.00042 * x * x
        for e in (-1, 1):
            w.plate(q + s * e * (wd / 2 + 10) + n * wd * 0.12, W.unit(n - s * e * 0.25), W.unit(s * e + f * 0.55), (38, 14, wd * 0.98), JADE)
        w.plate(q, n, f, (16, 22, 42), GOLD)


def block(w, a, wide, base, tall, R, roof, cols, steep=1.25):
    """one house of the castle, flat side to the middle; roof says how tall its roof is"""
    o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, base + tall / 2, R); w.part = "castle wall"; pan(w, c, -o, UP, tall, wide, GOLD, s=82, thick=20)
    for e in (-1, 1):
        pan(w, c + s * e * wide / 2 + o * 62, s * e, UP, tall, 110, GOLD, s=100, thick=16)
    w.part = "little window"; rows = max(1, int(tall / 125))
    for j in range(rows):
        for i in range(cols):
            p = c - o * 20 + s * ((i + 0.5) / cols - 0.5) * wide * 0.86 + UP * ((j + 0.5) / rows - 0.5) * tall * 0.86; w.plate(p, -o, UP, (28, 14, 46), RUBY); w.plate(p - UP * 32, -o, s, (10, 18, 40), W.BLUE)
    w.part = "steep roof"; m = max(2, int(wide / 62)); L = math.hypot(roof, 80)
    for i in range(m):
        q = c + UP * (tall / 2 + roof / 2) + s * ((i + 0.5) / m - 0.5) * (wide + 24)
        for j in range(max(1, round(L / 90))):
            t = (j + 0.5) / max(1, round(L / 90)) - 0.5; w.plate(q + UP * roof * t + o * (80 * t + 18), W.unit(-o * roof + UP * 80), W.unit(UP * roof + o * 80), ((wide + 24) / m * 0.93, 16, L / max(1, round(L / 90)) * 0.93), JADE)


HOUSES = ((0.42, 210, -170, 330, 800, 170, 3), (0.12, 260, -130, 400, 800, 190, 3), (-0.24, 190, -200, 760, 790, 250, 2), (-0.56, 250, -110, 390, 800, 200, 3), (-0.92, 270, -120, 560, 790, 210, 3), (-1.32, 290, -90, 700, 780, 230, 3), (-1.74, 280, -110, 620, 780, 230, 3), (-2.14, 260, -90, 420, 800, 190, 3), (-2.50, 250, -120, 380, 800, 200, 3), (-2.86, 190, -190, 700, 790, 250, 2), (-3.22, 260, -120, 350, 800, 190, 3), (-3.55, 200, -160, 270, 800, 160, 2))


def castle(w):
    for h in HOUSES:
        block(w, *h)
    w.part = "knight at a window"
    c = on_(0.12, 120, 740); f = W.unit(np.array([-0.55, -0.1, 0.8])); w.plate(on_(0.12, 100, 752), on_(0.12, 0, 1), UP, (150, 16, 190), RUBY); w.plate(on_(0.12, 30, 716), UP, on_(1.69, 0, 1), (60, 18, 170), W.BLUE)
    p, f, u, s = man(w, on_(0.12, 40, 712), f, JADE, 0.78, GOLD, ((0.4, 1.9), (0.9, 0.9)), JADE)
    w.part = "plume on his hat"
    for i in range(5):
        w.plate(p(-10 - 15 * i, 318 + 20 * i - 5 * i * i, 0), s, W.unit(f * -0.7 + u * (0.7 - 0.45 * i)), (24, 12, 30), RUBY)
    w.part = "very small tower"
    a = 2.74; c = on_(a, 40, 760); o = on_(a, 0, 1)
    for j in range(4):
        w.ring(c + UP * (44 * j - 66), UP, 58, 40, 16, 9, GOLD if j != 2 else W.BLUE)
    for q in range(3):
        w.ring(c + UP * (92 + 32 * q), UP, 58 - 19 * q, 28, 16, 9 - 2 * q, RUBY)
    for i in range(3):
        w.plate(c - UP * (104 + 24 * i) + o * 16 * i, UP, on_(a + 1.57, 0, 1), (80 - 20 * i, 22, 80 - 20 * i), GOLD)
    w.rod([c + UP * 180, c + UP * 330], 10, 10, 50, GOLD, normal=X)
    for i in range(4):
        w.plate(c + UP * (300 + 5 * math.sin(2 * i)) + X * (22 + 30 * i), W.unit(Z + X * 0.3 * math.cos(2 * i)), X, (62 - 10 * i, 8, 28), JADE)


def cliff(w):
    r = np.random.default_rng(1483); n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        w.part = "cliff"
        for j in range(5):
            y = -640 + 118 * j; q = 1 - 0.10 * j / 4; R = min(930, math.sqrt(1130 ** 2 - (abs(y) + 66) ** 2)) - r.uniform(0, 44); w.plate(on_(a + r.uniform(-0.02, 0.02), y, R), W.unit(on_(a, r.uniform(-0.25, 0.12), 1)), UP, (math.tau * R / n * 0.94, 24, 114), W.BLUE)
        w.part = "roof of the cave"
        for j in range(4):
            t = j / 3; R = 905 - 145 * t - (60 * t * t); y = 640 + 165 * t; L = 165 if j < 3 else 120
            if R * R + (y + 70) ** 2 < 1150 ** 2:
                w.plate(on_(a, y, R), W.unit(on_(a, 0.9, 0.9)), W.unit(on_(a, 0.8, -0.8)), (math.tau * R / n * 0.94, 24, L), W.BLUE)
        L = r.uniform(70, 210) * (1 + 0.4 * (k % 3 == 0))
        for q in range(3):
            w.plate(on_(a, 640 - L * (q + 0.5) / 3, 850 - 16 * (k % 2)), on_(a, 0, 1), UP, (62 - 20 * q, 40 - 12 * q, L / 3 * 0.95), W.BLUE)
        w.part = "ivy"
        if k % 3 == 1:
            for i in range(9):
                y = -190 - 38 * i; w.plate(on_(a + 0.05 * math.sin(1.7 * i), y, 862), W.unit(-on_(a, -0.4, 1)), W.unit(UP + on_(a + 1.57, 0, 0.8 * (-1) ** i)), (34, 9, 40), JADE)
    w.part = "ground"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 100.0 * i, 100.0 * j
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, -712 + 7 * math.sin(i * 1.3 + j), z]), UP, Z, (96, 18, 96), W.BLUE)


def army(w):
    w.part = "tent"
    for x, z, t, r in ((-560, 520, JADE, 150), (560, 560, JADE, 140), (-690, 250, GOLD, 130), (690, 290, GOLD, 130), (-330, 300, JADE, 110), (380, 260, JADE, 110)):
        c = np.array([float(x), FL, float(z)]); m = 10
        for k in range(m):
            g = math.tau * k / m
            if on_(g, 0, 1) @ W.unit(np.array([0.0, 0, 1])) > 0.93:
                continue
            for q in range(3):
                t0 = (q + 0.5) / 3; R = r * (1 - 0.92 * t0); w.plate(c + on_(g, 1.45 * r * t0, R), W.unit(on_(g, 0.7, 1)), W.unit(on_(g, 1.45, -0.92)), (math.tau * R / m * 0.90, 12, r * 0.55), t if k % 2 else RUBY)
        w.plate(c + UP * r * 1.66, X, UP, (10, 10, 70), GOLD); w.plate(c + UP * r * 1.78 + X * 28, Z, X, (30, 8, 44), t)
    w.part = "big gun"
    c = np.array([-235.0, FL + 74, 800.0]); f = W.unit(np.array([-0.35, 0.62, -0.75])); s = W.unit(np.cross(UP, f))
    for i in range(6):
        w.ring(c + f * (40 * i - 60), f, 34 - 2 * i, 36, 14, 10, GOLD)
    w.ring(c + f * 178, f, 30, 20, 14, 10, RUBY)
    for e in (-1, 1):
        w.ring(c + s * 62 * e - UP * 14, s, 54, 18, 14, 13, JADE)
        for k in range(3):
            g = math.pi * k / 3; w.plate(c + s * (62 + 0.1 * k) * e - UP * 14, s, W.unit(UP * math.cos(g) + np.cross(s, UP) * math.sin(g)), (12, 8 + 4 * k, 86), JADE)
    w.part = "gun ball"
    for i, (x, y, z) in enumerate(((-90, 0, 850), (-44, 0, 850), (-67, 0, 890), (-67, 38, 864))):
        ball(w, np.array([float(x), FL + 24 + y, float(z)]), 22, UP, W.BLUE, 20, 9)
    w.part = "captain"
    p, f, u, s = man(w, np.array([-20.0, FL, 760.0]), W.unit(np.array([0.2, 0, 1.0])), GOLD, 0.94, JADE, ((0.2, -0.6), (0.6, 1.4)), RUBY); w.plate(p(6, 318, 0), W.unit(u + s * 0.15), f, (128, 12, 118), GOLD); w.ring(p(4, 334, 0), u, 38, 22, 12, 10, GOLD); w.part = "cherry on his hat"; cherry(w, p(4, 372, 0), 28, u)
    w.part = "soldier"
    for x, z, dx, t, k, hands in ((150, 830, -0.6, JADE, 0.74, ((0.9, 1.2), (0.3, 0.2))), (300, 740, -0.9, GOLD, 0.78, ((0.6, 0.1), (0.6, 0.1))), (430, 800, -0.8, JADE, 0.72, ((0.3, 1.6), (0.3, 0.1))), (-420, 760, 0.7, GOLD, 0.76, ((0.5, 1.7), (0.5, 1.7))), (-540, 800, 0.8, JADE, 0.70, ((0.8, 0.3), (0.8, 0.3)))):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(np.array([dx, 0, 0.55])), t, k, RUBY, hands, GOLD if t == JADE else JADE)
        for q in range(2):
            w.ring(p(0, 292 + 24 * q, 0), u, (42 - 16 * q) * k, 24 * k, 12, 9 - 3 * q, W.BLUE)
        w.plate(p(6, 280, 0), u, f, (116 * k, 9, 116 * k), W.BLUE)
        if x == 150:
            cherry(w, p(100, 262, 26), 17, u)
        if x == -420:
            w.rod([p(40, 0, 80), p(40, 420, 80)], 12, 12, 70, GOLD, normal=f); w.plate(p(40, 450, 80), f, u, (24, 8, 60), RUBY)
    w.part = "fire"
    c = np.array([345.0, FL + 6, 872.0])
    for i in range(7):
        g = math.tau * i / 7; w.plate(c + on_(g, 12, 32), UP, on_(g + 0.4, 0, 1), (16, 16, 62), JADE); w.plate(c + on_(g, 50 + 10 * (i % 3), 18), W.unit(on_(g, 0.2, 1)), W.unit(UP + on_(g, 0, -0.25)), (22, 9, 58 + 18 * (i % 3)), GOLD if i % 2 else RUBY)
    w.part = "pan of turnips"
    c = np.array([205.0, FL, 930.0]); w.ring(c + UP * 26, UP, 52, 44, 10, 13, W.BLUE)
    for i in range(6):
        q = c + on_(2.4 * i, 54, 8 + 5 * i); ball(w, q, 15, UP, GOLD, 15, 8); w.plate(q + UP * 26, X, UP, (12, 6, 24), JADE)
    w.part = "cherry coming over the wall"
    for (sx, sy, sz), (ex, ez), n in (((720.0, 260, 160), (330.0, 860.0), 6), ((-700.0, 330, 180), (-420.0, 850.0), 6), ((640.0, 420, -20), (640.0, 640.0), 5)):
        for i in range(n):
            t = (i + 0.6) / n; q = np.array([sx + (ex - sx) * t, sy + 330 * math.sin(math.pi * t * 0.92) * (1 - 0.25 * t) + (-560 - sy) * t * t, sz + (ez - sz) * t])
            if 590 < np.linalg.norm(q) < 1080:
                cherry(w, q, 30, W.unit(np.array([math.sin(2.1 * i), math.cos(2.1 * i), 0.3])))


def ledge(w):
    w.part = "ledge"
    for i in range(20):
        t = i / 19; a = 0.80 - 0.95 * t; y = -470 + 210 * t; R = min(850, math.sqrt(1110 ** 2 - y * y)) - 14; w.plate(on_(a, y, R), UP, on_(a + 1.57, 0, 1), (110, 18, 54), W.BLUE)
    w.part = "man with a basket on his back"
    a = 0.46; p, f, u, s = man(w, on_(a, -385, 815), W.unit(on_(a - 1.57, 0.1, 1)), JADE, 0.72, GOLD, ((0.6, 0.3), (0.6, 0.3)), RUBY)
    for j in range(3):
        w.ring(p(-66, 130 + 34 * j, 0), u, 38 + 4 * j, 30, 9, 10, GOLD)
    for i in range(5):
        cherry(w, p(-66 + 26 * math.cos(2.4 * i), 238 + 5 * i, 24 * math.sin(2.4 * i)), 17, u)


def build(w):
    big(w)
    castle(w)
    army(w)
    ledge(w)
    cliff(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cherry as big as a house", "stalk", "leaf", "castle wall", "little window", "steep roof", "knight at a window", "plume on his hat", "very small tower", "cliff", "roof of the cave", "ivy", "ground", "tent", "big gun", "gun ball", "captain", "cherry on his hat", "soldier", "fire", "pan of turnips", "cherry coming over the wall", "ledge", "man with a basket on his back")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Dragons", "membrane": "Swords", "cytoplasm": ("Volley", "streams"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Magnolia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [
    {"species": "Siskin", "element": "Mass", "count": 4},
    {"species": "Squirrel", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
]
HIVES = []
