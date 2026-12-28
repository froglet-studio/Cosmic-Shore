"""A palace made of glass on the rocks at the edge of San Francisco, on a Sunday in 1897."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "sevenslides"
SEED = 5257
NAME = "There Were Seven Slides and a Polar Bear"
DESCRIPTION = "A man who had made a great deal of money out of a tunnel thought that everybody ought to be able to have a swim. So he built a glass house over the beach, as long as two football pitches. The sea came in by itself, twice a day, through a hole that he had cut in the rock, and it filled up seven pools. One was cold and one was for diving, and five were warm, and each one was a bit warmer than the last. There were seven slides, and a trapeze, and thirty rings to swing on, and a springboard as high as a house. Ten thousand people could be in it at once. You were not allowed to bring your own costume. You had one of theirs, and it was black, and it was wool, and it had a number on. They had twenty thousand of them, and at night they all had to be dried. On the way in there was a museum, because he had kept buying things and they had to go somewhere. So before you got to the water you went past a mummy, and some very old armour, and a polar bear. It is all gone now. There is just a square of wall and the sea still coming in. The core is the polar bear. He was stuffed, and he could see the water from where he stood, every day, for nearly seventy years."
ORIGIN = {
    "maker": "a man who would not stop buying things",
    "today": "if you have got to keep the bear somewhere then keep him where he can see",
    "needs": "an enormous glass house with iron arches going over and over, pools of water one behind the other all round the inside with little walls between them, seven slides that wind down from the balconies into the water, people coming down them with their arms up, everybody in the same black woollen costume with a stripe, a lady on a trapeze, rings on ropes, somebody who has been standing on the high board for some time, a man blowing a whistle, rows and rows of people on wooden seats with hats on, lines of wet costumes hung up in the roof, palm trees in tubs, a mummy case and a suit of armour, and one large polar bear in the middle in a red bathing cap that somebody has put on him",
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



FL = -640.0


def bear(w):
    w.part = "polar bear"
    def fur(x, y, d):
        if d[2] > 0 and any(math.hypot(x - 0.36 * e, y - 0.20) < 0.13 for e in (-1, 1)) or y > 0.60:
            return None
        return W.BLUE
    coat(w, fur, 1150, 492, size=(50, 17, 66), along=lambda d: d * d[1] - UP + 1e-3 * X)
    w.part = "bathing cap"
    for q in range(8):
        th = 0.62 + 0.125 * q; m = max(5, int(32 * math.cos(th)))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m; d = on_(a, math.sin(th), math.cos(th)); w.plate(d * 526, d, W.unit(np.cross(UP, d)), (60, 22, math.tau * 520 * math.cos(th) / m * 0.93), GOLD if q in (0, 4) else RUBY)
    w.part = "eye that can see the water"
    for e in (-1, 1):
        for R, m, wd, t, r in ((68, 13, 22, GOLD, 514), (36, 8, 34, JADE, 522)):
            p, n = spot(Z, 0.36 * e, 0.20, r); u = W.unit(UP - n * n[1]); s = np.cross(u, n)
            for i in range(m):
                g = math.tau * i / m; o = s * math.cos(g) + u * math.sin(g); w.plate(p + o * R, n, -s * math.sin(g) + u * math.cos(g), (wd, 15, math.tau * R / m * 0.9), t)
        p, n = spot(Z, 0.37 * e, 0.17, 534); w.plate(p, n, UP, (38, 14, 38), RUBY)
        for i in range(4):
            p, n = spot(Z, (0.24 + 0.09 * i) * e, 0.47 - 0.03 * i, 522); w.plate(p, n, W.unit(X * e - UP * 0.35), (22, 18, 46), RUBY)
        w.part = "ear"; w.ring(np.array([462.0 * e, 270, 150]), W.unit(Z + X * 0.4 * e), 74, 38, 40, 13, W.BLUE); w.ring(np.array([462.0 * e, 270, 158]), W.unit(Z + X * 0.4 * e), 36, 30, 40, 9, GOLD); w.part = "eye that can see the water"
    w.part = "long white nose"
    for q in range(4):
        R = 214 - 20 * q; c = np.array([0.0, -130 - 4 * q, 486 + 44 * q]); w.ring(c, W.unit(Z - UP * 0.15), R, 43, 18, 18, W.BLUE)
    for i in range(3):
        for e in (-1, 1):
            w.plate(np.array([42.0 * e, -62 - 36 * i, 660 - 8 * i]), Z, X, (34, 34, 76 - 18 * i), RUBY)
    for e in (-1, 1):
        w.rod([np.array([0.0, -186, 650]), np.array([46.0 * e, -226, 644]), np.array([116.0 * e, -210, 626])], 14, 14, 40, RUBY, normal=Z)
    w.part = "strap of the cap"
    for i in range(24):
        g = -0.62 - (math.pi - 1.24) * (i + 0.5) / 24; o = X * math.cos(g) + UP * math.sin(g); w.plate(o * 524 + Z * 60, o, -X * math.sin(g) + UP * math.cos(g), (34, 12, 52), RUBY)


def bather(w, c, f, k, face, how=((0.3, 1.7), (0.3, 1.7)), up=UP):
    """somebody in one of their costumes: black wool with a stripe"""
    p, f, u, s = loose(c, up, f)
    for i in range(3):
        w.plate(p(0, (92 + 42 * i) * k, 0), f, u, (84 * k, 52 * k, 39 * k), GOLD if i == 1 else RUBY)
    for e in (-1, 1):
        w.rod([p(0, 74 * k, 22 * e * k), p(10 * k, 6 * k, 26 * e * k)], 28 * k, 28 * k, 34 * k, face, normal=f); a, b = how[0 if e < 0 else 1]; w.rod([p(0, 178 * k, 48 * e * k), p(64 * a * k, (178 + 64 * b) * k, 62 * e * k)], 20 * k, 20 * k, 36 * k, face, normal=u + 0.3 * f)
    ball(w, p(0, 236 * k, 0), 36 * k, u, face, 24 * k, 11 * k)
    for e in (-1, 1):
        w.plate(p(40 * k, 240 * k, 13 * e * k), f, u, (10 * k, 8 * k, 13 * k), RUBY)
    return p


def slide(w, a0, turn, y0, y1, R0, R1, t_, face):
    """down from a balcony and round into the water"""
    N = 26; P = [on_(a0 + turn * t, y0 + (y1 - y0) * (t ** 0.85) + 16 * math.sin(9 * t), R0 + (R1 - R0) * t) for t in np.linspace(0, 1, N)]; w.part = "slide"
    for i in range(N - 1):
        a, b = P[i], P[i + 1]; d = W.unit(b - a); s = W.unit(np.cross(UP, d)); n = np.cross(d, s); L = float(np.linalg.norm(b - a)) * 0.95; c = (a + b) / 2; w.plate(c, n, d, (66, 13, L), t_)
        for e in (-1, 1):
            w.plate(c + s * 40 * e + n * 16, s, d, (32, 12, L), t_)
        if i % 5 == 2:
            w.part = "leg of the slide"; q = c.copy(); q[1] = FL
            if c[1] - FL > 90:
                w.rod([c - n * 14, q], 12, 12, 88, W.BLUE, normal=s)
            w.part = "slide"
    w.part = "person on the slide"
    for i in (7, 18):
        d = W.unit(P[i + 1] - P[i]); s = W.unit(np.cross(UP, d)); n = np.cross(d, s); bather(w, P[i] + n * 14 - d * 10, d, 0.52, face, up=W.unit(n * 0.75 - d * 0.5))


def baths(w):
    n = 30; w.part = "pool"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        for j in range(4):
            R = 330 + 118 * j
            w.part = "pool"; w.plate(on_(a, FL - 20 + 7 * math.sin(5 * a + 1.7 * j), R), W.unit(UP + on_(a, 0, 0.06 * math.sin(9 * a))), on_(a + 1.57, 0, 1), (112, 14, math.tau * R / n * 0.93), JADE if (k + j) % 5 == 0 else W.BLUE)
        w.part = "wall round the pool"; w.plate(on_(a, FL + 2, 770), UP, on_(a + 1.57, 0, 1), (46, 40, math.tau * 770 / n * 0.95), GOLD if k % 2 else W.BLUE)
        w.part = "way round"; w.plate(on_(a, FL - 6, 852), UP, on_(a + 1.57, 0, 1), (108, 16, math.tau * 852 / n * 0.95), W.BLUE)
    w.part = "wall between two pools"
    for i in range(7):
        a = math.tau * (i + 0.25) / 7
        for j in range(5):
            w.plate(on_(a, FL + 2, 320 + 88 * j), UP, on_(a, 0, 1), (34, 38, 84), GOLD)
    for i in range(7):
        a = 1.02 - 5.16 * i / 6; slide(w, a, 0.52 if i % 2 else -0.52, -170.0 + 60 * (i % 2), FL + 6, 905.0, 560.0, (RUBY, GOLD, JADE)[i % 3], (GOLD, JADE, GOLD)[i % 3])
    w.part = "person in the water"
    for i in range(22):
        a = 2.39996 * i; R = 400 + 320 * ((i * 0.618) % 1); c = on_(a, FL + 6, R); ball(w, c + UP * 14, 21, UP, GOLD if i % 2 else JADE, 15, 8); w.plate(c + UP * 30, UP, X, (30, 10, 30), RUBY)
        for e in (-1, 1):
            w.plate(c + on_(a + 1.57, 4, 38 * e), W.unit(UP + on_(a, 0, 0.3)), on_(a + 1.57, 0.4 * e, 1), (13, 11, 34), GOLD if i % 2 else JADE)
    w.part = "balcony"; n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1)
        for f, y in enumerate((-330.0, -170.0, -10.0)):
            w.part = "balcony"; w.plate(on_(a, y, 962 + 8 * f), UP, s, (80, 14, math.tau * 962 / n * 0.95), W.BLUE); w.plate(on_(a, y + 24, 922 + 8 * f), o, s, (30, 9, math.tau * 922 / n * 0.95), JADE); w.part = "person on a seat with a hat on"
            for e in (-1, 1):
                c = on_(a, y + 10, 962 + 8 * f) + s * 42 * e; t = (RUBY, GOLD, JADE, W.BLUE)[(k * 3 + f * 5 + e) % 4]; w.plate(c + UP * 34, o, UP, (40, 26, 50), t); w.plate(c + UP * 76, o, UP, (26, 24, 26), GOLD if t != GOLD else JADE); w.plate(c + UP * 94, UP, s, (44, 9, 44), RUBY if t != RUBY else GOLD)
        if k % 3 == 0:
            w.part = "iron post"
            for j in range(4):
                w.plate(on_(a, FL + 60 + 150 * j, 905), o, UP, (20, 20, 144), GOLD)


def glass(w):
    w.part = "iron arch"
    for q in range(7):
        z = -780 + 210 * q; H = math.sqrt(max(0, 1120 ** 2 - z * z)); R = min(960, H)
        if R < 560:
            continue
        for i in range(24):
            g = math.pi * (i + 0.5) / 24; o = X * math.cos(g) + UP * math.sin(g); p = np.array([R * math.cos(g), 60 + (R - 70) * math.sin(g), z])
            if np.linalg.norm(p) < 1140:
                w.plate(p, o, -X * math.sin(g) + UP * math.cos(g), (22, 26, math.pi * R / 24 * 0.95), GOLD)
    w.part = "glass"
    for q in range(6):
        z = -675 + 210 * q; H = math.sqrt(max(0, 1130 ** 2 - (abs(z) + 100) ** 2)); R = min(972, H)
        if z > 200:
            continue
        for i in range(18):
            g = math.pi * (i + 0.5) / 18; o = X * math.cos(g) + UP * math.sin(g); p = np.array([R * math.cos(g), 60 + (R - 70) * math.sin(g), z])
            if np.linalg.norm(p) + 40 < 1150:
                w.plate(p, o, Z, (math.pi * R / 18 * 0.80, 7, 170), W.BLUE if (i + q) % 4 else JADE)
    w.part = "wet costume on a line"
    for q, (z, y) in enumerate(((-420.0, 640.0), (-150.0, 680.0), (120.0, 690.0))):
        w.rod([np.array([x, y + 0.00016 * x * x, z]) for x in np.linspace(-620, 620, 13)], 7, 7, 96, GOLD, normal=UP)
        for i in range(-5, 6):
            c = np.array([108.0 * i, y - 6 + 0.00016 * (108 * i) ** 2, z])
            if np.linalg.norm(c - UP * 130) < 590:
                continue
            for j in range(2):
                w.plate(c - UP * (30 + 42 * j), W.unit(Z + X * 0.1 * i), UP, (48 - 6 * j, 9, 40), GOLD if j else RUBY)
            for e in (-1, 1):
                w.plate(c - UP * 108 + X * 13 * e, Z, UP, (17, 9, 32), RUBY)


def fun(w):
    w.part = "lady on a trapeze"; c = np.array([-560.0, 260, 470.0])
    for e in (-1, 1):
        w.rod([c + X * 46 * e, c + X * 40 * e + UP * 420 - Z * 120], 7, 7, 56, W.BLUE, normal=Z)
    w.plate(c, UP, X, (14, 14, 110), GOLD); bather(w, c - UP * 6, W.unit(np.array([0.5, 0, 0.8])), 0.62, JADE, ((0.0, 1.3), (0.0, 1.3)))
    w.part = "ring on a rope"
    for i in range(6):
        c = np.array([585.0 - 30 * i, 300 + 14 * math.sin(2 * i), 500.0 - 118 * i]) + X * 90 * (i > 2); w.ring(c, Z, 27, 9, 9, 10, RUBY); w.rod([c + UP * 32, c + UP * 230], 6, 6, 60, W.BLUE, normal=Z)
    w.part = "high board"; c = np.array([470.0, FL, 560.0])
    for e in (-1, 1):
        w.rod([c + Z * 34 * e + X * 40, c + Z * 26 * e + X * 40 + UP * 400], 14, 14, 78, GOLD, normal=X)
    for i in range(9):
        w.plate(c + X * 40 + UP * (36 + 42 * i), X, Z, (9, 9, 56), GOLD)
    w.plate(c - X * 30 + UP * 408, UP, X, (58, 13, 200), JADE); w.part = "somebody who has been up there for some time"; bather(w, c - X * 92 + UP * 416, W.unit(np.array([-0.8, 0, 0.6])), 0.62, GOLD, ((0.6, -0.6), (0.6, -0.6)))
    w.part = "man blowing a whistle"
    p, f, u, s = man(w, np.array([-250.0, FL + 10, 760.0]), W.unit(np.array([0.4, 0, 0.8])), W.BLUE, 0.84, GOLD, ((0.7, 0.35), (0.2, 1.5)), RUBY); w.plate(p(66, 238, 0), u, f, (14, 13, 34), JADE); w.plate(p(4, 292, 0), u, f, (92, 10, 96), RUBY)
    w.part = "mummy case"; c = np.array([300.0, FL + 4, 800.0]); f = W.unit(np.array([-0.3, 0, 1.0]))
    for i, wd in enumerate((62, 78, 96, 112, 100, 70)):
        w.plate(c + UP * (24 + 46 * i), f, UP, (wd, 56, 43), (GOLD, JADE, GOLD, RUBY, GOLD, JADE)[i])
    s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + UP * 258 + f * 32 + s * 15 * e, f, s, (9, 8, 20), RUBY); w.plate(c + UP * 168 + f * 34 + s * 20 * e, f, W.unit(s * e + UP), (12, 10, 62), GOLD)
    w.part = "suit of armour"; p, f, u, s = man(w, np.array([-20.0, FL + 4, 840.0]), W.unit(np.array([0.1, 0, 1.0])), W.BLUE, 0.86, W.BLUE, ((0.3, -0.6), (0.6, 0.3)), W.BLUE); w.rod([p(78, 10, 46), p(78, 380, 46)], 10, 10, 60, GOLD, normal=f); w.plate(p(78, 410, 46), f, u, (30, 8, 62), JADE)
    for i in range(4):
        w.plate(p(-8 - 16 * i, 316 + 20 * i - 7 * i * i, 0), s, W.unit(u - f * 0.5 * i), (22, 10, 28), RUBY)
    w.part = "palm in a tub"
    for a in (0.62, 2.55, -2.7, -0.5):
        c = on_(a, FL + 4, 850); w.ring(c + UP * 26, UP, 36, 50, 11, 9, GOLD); w.rod([c + UP * 50, c + UP * 170], 18, 18, 38, RUBY, normal=X)
        for k in range(8):
            o = on_(math.tau * k / 8, 0, 1)
            for i in range(3):
                x = 22 + 34 * i; w.plate(c + UP * (180 + 28 * math.sin(1.1 * i) - 9 * i * i) + o * x, W.unit(UP + o * (0.6 * i - 0.5)), W.unit(o + UP * (0.8 - 0.6 * i)), (30 - 6 * i, 7, 36), JADE)


def build(w):
    bear(w)
    fun(w)
    baths(w)
    glass(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "polar bear", "bathing cap", "eye that can see the water", "ear", "long white nose", "strap of the cap", "slide", "leg of the slide", "person on the slide", "pool", "wall round the pool", "way round", "wall between two pools", "person in the water", "balcony", "person on a seat with a hat on", "iron post", "iron arch", "glass", "wet costume on a line", "lady on a trapeze", "ring on a rope", "high board", "somebody who has been up there for some time", "man blowing a whistle", "mummy case", "suit of armour", "palm in a tub")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carpets", "membrane": "Upforthewedding", "cytoplasm": ("Drop", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Bamboo", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Palm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Seal", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Polliwog", "element": "Space", "count": 4},
]
HIVES = []
