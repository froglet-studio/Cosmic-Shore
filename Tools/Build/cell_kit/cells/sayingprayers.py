"""The inside of a clockwork monk, sixteen inches high, under the robe."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "sayingprayers"
SEED = 5290
NAME = "It Has Been Saying Its Prayers since 1560"
DESCRIPTION = "The king of Spain had a son, and the son was running down some stairs after a girl, and he fell and hit his head, and he was going to die. They tried everything. The king said that if the boy got better he would give God a miracle back for it. He got better. So the king thought about that, and then he sent for a clockmaker. It is made out of wood and iron. You wind it up with a key. It walks along a table in a square, and it turns its head and rolls its eyes, and it hits its chest with one hand, and with the other hand it lifts a little wooden cross and kisses it. Its mouth moves. There is no sound. It has got feet, but they are only for show, and it really goes on three wheels. It is very good at it. Nobody could pray as regularly as that. It is more than four hundred and fifty years old, and it still goes, and there is a question about it, which is whether it counts. The core is the drum with the spring in. When that is all let out it will stop in the middle of a word, and somebody will have to pick up the key."
ORIGIN = {
    "maker": "a clockmaker with a very odd order",
    "today": "if you owe somebody a miracle then you may have to have one made",
    "needs": "the inside of a robe going up all round in long folds, like a tent, with a row of buttons in it, a great brass drum in the middle with a chain wound round it and a spring showing in the end, toothed wheels as big as houses that fit into each other, a wheel with bumps on its edge that pushes up two long levers, rods that go out of the sleeves to a hand with a cross in it and a fist, three small wheels at the bottom and a pair of wooden feet that go up and down, a wooden head at the top seen from underneath, with two eyes on a wire and a jaw on a hinge, a key as long as a street, a square walked in the dust of the table, and one moth that has got in",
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


def gear(w, c, n, r, teeth, T, S, thick=26, phase=0.0, spokes=6):
    """a toothed wheel: a rim, teeth, spokes and a boss"""
    n = W.unit(n); s = W.unit(np.cross(n, UP + 0.013 * X)); u = np.cross(n, s); w.part = "toothed wheel"; m = teeth
    for i in range(m):
        a = math.tau * (i + 0.5) / m + phase; v = s * math.cos(a) + u * math.sin(a); t = np.cross(n, v); w.plate(c + v * (r - 14), v, t, (thick, 24, math.tau * (r - 14) / m * 0.97), T); w.plate(c + v * (r + 13), v, t, (thick * 0.8, 25, math.pi * r / m * 0.72), T)
    for i in range(spokes):
        a = math.tau * i / spokes + phase; v = s * math.cos(a) + u * math.sin(a); w.plate(c + v * (r * 0.53), n, v, (18, thick * 0.6, r * 0.70), S)
    w.ring(c, n, r * 0.13, thick * 1.5, 14, 8, S)


def drum(w):
    w.part = "brass drum"; coat(w, lambda x, y, d: W.BLUE if math.sin(16 * d[0]) > -0.8 else RUBY, 900, 478, size=(46, 13, 66)); w.part = "chain round the drum"
    for k in range(7):
        x = -0.60 + 0.17 * k; q = math.sqrt(1 - x * x); m = int(56 * q)
        for i in range(m):
            f = lambda g: np.array([x + 0.17 * g / math.tau, math.cos(g) * q, math.sin(g) * q]); a = math.tau * i / m; d = W.unit(f(a)); t = W.unit(f(a + 0.05) - f(a)); e = 1 if i % 2 else -1; w.plate(d * 512 + np.cross(d, t) * 9 * e, d, t, (15, 17, 512 * math.tau * q / m * 1.25), GOLD)
    w.part = "spring in the end of the drum"
    for e in (-1, 1):
        P = []
        for i in range(64):
            g = 0.36 * i; rr = 52 + 3.7 * i; P.append(np.array([e * math.sqrt(max(0.0, 520 ** 2 - rr * rr)), rr * math.cos(g), rr * math.sin(g)]))
        w.rod(P, 26, 9, 46, JADE, normal=X); w.ring(X * e * 540, X, 34, 60, 16, 9, RUBY)


def works(w):
    gear(w, np.array([-690.0, -40.0, 60.0]), X, 262, 36, GOLD, W.BLUE); gear(w, np.array([700.0, 60.0, 0.0]), X, 300, 42, GOLD, W.BLUE, 28, 0.04)
    gear(w, np.array([-700.0, 214.0, 366.0]), X, 128, 18, RUBY, JADE, 24, 0.1); gear(w, np.array([-660.0, -372.0, 330.0]), X, 162, 24, JADE, GOLD, 24, 0.05); gear(w, np.array([700.0, -290.0, 300.0]), X, 158, 24, RUBY, JADE, 24, 0.03); gear(w, np.array([690.0, 330.0, 330.0]), X, 116, 16, JADE, RUBY, 24)
    gear(w, np.array([-250.0, -590.0, -120.0]), UP, 150, 22, RUBY, W.BLUE, 24, 0.0); gear(w, np.array([90.0, -590.0, -160.0]), UP, 172, 26, GOLD, JADE, 24, 0.1); gear(w, np.array([0.0, 60.0, -760.0]), Z, 240, 34, RUBY, GOLD, 26)
    w.part = "axle"
    for a, b in ((np.array([-560.0, 0, 0]), np.array([-800.0, -40, 60])), (np.array([560.0, 0, 0]), np.array([830.0, 60, 0]))):
        w.rod([a, b], 34, 34, 60, W.BLUE, normal=UP)
    c = np.array([-330.0, -330.0, 560.0]); n = X; w.part = "wheel with bumps on its edge"; s, u = Z, UP; m = 34
    for i in range(m):
        a = math.tau * i / m; v = s * math.cos(a) + u * math.sin(a); r = 120 + 30 * (0.5 + 0.5 * math.sin(3 * a)) ** 2 + (26 if math.sin(a * 2 + 1) > 0.8 else 0); w.plate(c + v * r, v, np.cross(n, v), (44, 22, math.tau * r / m * 0.98), GOLD)
        if i % 4 == 0:
            w.plate(c + v * r * 0.5, n, v, (16, 12, r * 0.72), W.BLUE)
    w.part = "long lever"; k = c + UP * 172
    w.rod([k - Z * 60, k + Z * 10 + UP * 26, np.array([-430.0, 120, 520]), np.array([-520.0, 330, 470])], 24, 22, 64, RUBY, normal=X); w.rod([c + UP * 160 + X * 46, np.array([-120.0, -60, 660]), np.array([210.0, -150, 660]), np.array([470.0, 60, 560])], 22, 20, 64, JADE, normal=Z)
    for p in (np.array([-430.0, 120, 520]), np.array([210.0, -150, 660])):
        w.ring(p, X if p[0] < 0 else Z, 22, 44, 12, 9, GOLD)


def limbs(w):
    w.part = "rod out of the sleeve"; A = np.array([-520.0, 330, 470]); w.rod([A, np.array([-560.0, 300, 600]), np.array([-430.0, 250, 720])], 26, 24, 56, W.BLUE, normal=UP); B = np.array([470.0, 60, 560]); w.rod([B, np.array([540.0, 70, 640]), np.array([420.0, 60, 760])], 26, 24, 56, W.BLUE, normal=UP)
    w.part = "wooden hand with a cross"; c = np.array([-400.0, 246, 748]); w.plate(c, Z, UP, (52, 30, 62), GOLD)
    for i in range(4):
        w.plate(c + UP * (24 - 16 * i) + X * 34 + Z * 10, X, Z, (13, 20, 44), GOLD)
    w.plate(c + X * 58 + UP * 30 + Z * 14, Z, UP, (18, 17, 190), RUBY); w.plate(c + X * 58 + UP * 72 + Z * 14, Z, X, (19, 16, 104), RUBY); w.part = "wooden fist"; c = np.array([390.0, 56, 790]); w.plate(c, Z, UP, (66, 56, 66), GOLD)
    for i in range(4):
        w.plate(c + UP * (24 - 16 * i) - X * 26 + Z * 32, Z, X, (14, 15, 46), GOLD)
    w.part = "small wheel it goes on"
    for p in (np.array([-240.0, FL + 40, 480.0]), np.array([240.0, FL + 40, 480.0]), np.array([0.0, FL + 40, -480.0])):
        w.ring(p, X, 32, 34, 18, 12, JADE); w.ring(p, X, 11, 56, 9, 7, GOLD); w.plate(p + UP * 62, X, UP, (18, 18, 54), W.BLUE)
    w.part = "wooden foot"
    for e, y, g in ((-1, 0, 0.0), (1, 40, 0.30)):
        c = np.array([112.0 * e, FL + 22 + y, 660.0]); f = W.unit(Z + UP * g); u = W.unit(UP - Z * g)
        for q in range(4):
            w.plate(c + f * (-66 + 46 * q), u, f, ((62, 74, 84, 70)[q], 40 - 7 * q, 44), GOLD if q < 3 else RUBY)
        w.rod([c - f * 58 + u * 22, c - f * 64 + u * 150], 30, 30, 60, W.BLUE, normal=X)


def head(w):
    """the wooden head from underneath: a ring of planks, the neck hole, two eyes on a wire, the jaw"""
    c = np.array([0.0, 760.0, 160.0]); w.part = "wooden head"
    for q, (y, R) in enumerate(((0, 170), (56, 196), (112, 200), (168, 176), (220, 124))):
        m = int(R / 9)
        for i in range(m):
            a = math.tau * i / m
            if q in (1, 2) and math.sin(a) > 0.80:
                continue
            p = c + UP * y + on_(a, 0, R)
            if np.linalg.norm(p) < 1090:
                w.plate(p, on_(a, 0, 1), on_(a + 1.5708, 0, 1), (54, 22, math.tau * R / m * 0.96), GOLD if q % 2 else W.BLUE)
    w.part = "eye on a wire"
    for e in (-1, 1):
        p = c + np.array([66.0 * e, 74, 150]); ball(w, p, 36, Z, W.BLUE, 20, 13); d = W.unit(np.array([0.5, 0.3, 1.0])); w.ring(p + d * 39, d, 15, 8, 9, 9, JADE); w.plate(p + d * 41, d, UP, (13, 7, 13), RUBY); w.rod([p - Z * 42, p - Z * 90 - UP * 20], 9, 9, 40, RUBY, normal=UP)
    w.rod([c + np.array([-70.0, 50, 58]), c + np.array([70.0, 50, 58])], 10, 10, 46, RUBY, normal=UP); w.rod([c + np.array([0.0, 50, 58]), c + np.array([0.0, -110, 20])], 10, 10, 50, RUBY, normal=Z); w.part = "jaw on a hinge"
    for i in range(9):
        a = math.pi * (i + 0.5) / 9; w.plate(c + np.array([112 * math.cos(a), -46, 74 + 118 * math.sin(a)]), W.unit(np.array([math.cos(a), -0.3, math.sin(a)])), W.unit(np.array([-math.sin(a), 0, math.cos(a)])), (48, 20, 42), JADE)
    for e in (-1, 1):
        w.ring(c + np.array([128.0 * e, -30, 70]), X, 17, 26, 9, 8, RUBY)


def robe(w):
    r = np.random.default_rng(16); n = 66; w.part = "fold of the robe"
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.80:
            continue
        o = on_(a, 0, 1); t = on_(a + 1.5708, 0, 1); f = 0.5 + 0.5 * math.sin(11 * a)
        for q in range(8):
            y = FL + 80 + 158 * q; R = min(940 - 26 * q - 7 * q * q, math.sqrt(max(0, 1120 ** 2 - (abs(y) + 80) ** 2))) - 46 * f
            if y > 640 or R < 300:
                continue
            w.plate(on_(a, y, R), W.unit(o + t * 0.55 * math.cos(11 * a) + UP * 0.05 * q), UP, (math.tau * R / n * 1.05, 14, 153), W.BLUE if f > 0.22 else RUBY)
    w.part = "button"
    for q in range(6):
        p = on_(-math.pi / 2, FL + 150 + 150 * q, 850 - 20 * q); w.ring(p, Z, 25, 16, 13, 11, GOLD); w.plate(p, Z, UP, (30, 10, 30), JADE)


def table(w):
    r = np.random.default_rng(45); w.part = "table"
    for i in range(-8, 9):
        for j in range(-3, 4):
            x, z = 104.0 * i, 236.0 * j + 118 * (i % 2)
            if x * x + z * z < 830 ** 2:
                w.plate(np.array([x, FL - 16, z]), UP, Z, (100, 19, 231), W.BLUE if (i + j) % 5 else (JADE, RUBY, GOLD)[i % 3])
    w.part = "square walked in the dust"
    for e in (-1, 1):
        for q in range(16):
            t = -1 + 2 * (q + 0.5) / 16; w.plate(np.array([560.0 * t, FL - 2, 480.0 * e]), UP, X, (22, 7, 60), JADE); w.plate(np.array([560.0 * e, FL - 2, 480.0 * t]), UP, Z, (22, 7, 50), JADE)
    w.part = "key as long as a street"; c = np.array([420.0, FL + 26, 640.0]); d = W.unit(np.array([-0.95, 0, 0.32])); s = np.cross(UP, d); w.rod([c - d * 10, c + d * 250], 26, 26, 60, RUBY, normal=UP); w.ring(c - d * 74, UP, 60, 24, 20, 16, RUBY)
    for q in range(3):
        w.plate(c + d * (188 + 28 * q) + s * 38, UP, s, (17, 22, 50 - 9 * (q % 2)), RUBY)
    w.part = "moth"; c = np.array([240.0, 250.0, 700.0]); f = W.unit(np.array([-0.6, 0.5, 0.3])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        w.ring(c - f * (19 * q - 20), f, (11, 14, 12, 7)[q], 18, 9, 7, JADE if q % 2 else RUBY)
    for e in (-1, 1):
        for q in range(3):
            v = W.unit(s * e + u * 0.5 - f * (0.45 * q - 0.3)); w.plate(c + v * 48 + f * (6 - 9 * q), W.unit(u - s * e * 0.5 + 0.1 * q * f), v, (32, 6, 70 - 12 * q), JADE if q % 2 == 0 else GOLD)
        w.rod([c + f * 34 + s * 5 * e, c + f * 52 + s * 20 * e + u * 18], 5, 5, 20, GOLD, normal=u)


def build(w):
    drum(w)
    limbs(w)
    head(w)
    works(w)
    table(w)
    robe(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass drum", "chain round the drum", "spring in the end of the drum", "toothed wheel", "axle", "wheel with bumps on its edge", "long lever", "rod out of the sleeve", "wooden hand with a cross", "wooden fist", "small wheel it goes on", "wooden foot", "wooden head", "eye on a wire", "jaw on a hinge", "fold of the robe", "button", "table", "square walked in the dust", "key as long as a street", "moth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Stitches", "cytoplasm": ("Dust", "streams"), "sky": "Cloister"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Scarab", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "WhipSpider", "element": "Space", "count": 4},
]
HIVES = []
