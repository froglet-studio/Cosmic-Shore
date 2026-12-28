"""A small town called Bethel, in Maine, in February 2008."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "snowwoman"
SEED = 5360
NAME = "She Was Still There at the End of July"
DESCRIPTION = "There are about two thousand six hundred people in the town and it took them a month. They had made one nine years before, and he had been the biggest snowman in the world, and they thought that he had been a bit plain. This one has eyelashes, and every eyelash is a ski. Her arms are fir trees. Her mouth is made of car tyres that somebody painted red, and her buttons are off a lorry, and the children did her eyes. She is as high as a building with ten floors. She was called after a senator, who came, and was pleased. She had a scarf a hundred feet long and a carrot that would not have gone in anybody's garden. When the spring came she just stood there. The snow all round her went, and people mowed the grass, and she was still there. The last bit of her went on the thirtieth of July. The core is her head, and she is feeling the cold a lot less than you would think."
ORIGIN = {
    "maker": "a small town with a great deal of snow",
    "today": "make one, and then make a better one",
    "needs": "a snow woman as big as a hill with skis for eyelashes, wreaths for eyes, red tyres for a mouth, a carrot as long as a bus, hair made of rope, a hat, a scarf that goes right round and out across the town, fir trees for arms, lorry tyres for buttons, a snowflake on a chain, a crane with somebody in the basket fixing the last eyelash, snow blowers sending up snow, ladders, children with shovels, a yellow school bus, a white church, small houses with snow on, a lorry bringing more, a boy with a snowman of his own that is about as high as a boot, a dog with one of the buttons, a stall with hot chocolate, and a man on a mower who is early",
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
GROUND = -800.0


def on(x, y, h=12):
    r = min(0.95, math.hypot(x, y) / 500); d = W.unit(np.array([x, y, 500 * math.sqrt(1 - r * r)])); return d * (490 + h), d


def head(w):
    N = 700; w.part = "snow on her head"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[1] < 0.72:
            w.plate(d * 484, d, W.unit(np.cross(d, X) + 0.001), (51, 13, 56), W.BLUE)
    w.part = "wreath for an eye"
    for e in (-1, 1):
        for q in range(18):
            b = math.tau * q / 18; c, d = on(158 * e + 62 * math.cos(b), 118 + 58 * math.sin(b), 20); w.plate(c, d, W.unit(np.array([-math.sin(b), math.cos(b), 0.2])), (30, 16, 30), JADE)
        c, d = on(158 * e, 112, 16); w.plate(c, d, UP, (52, 12, 56), RUBY); w.part = "eyelash that is a ski"
        for q in range(8):
            b = 0.35 + 0.35 * q; c, d = on(158 * e + 84 * math.cos(b), 118 + 82 * math.sin(b), 26); g = W.unit(np.array([math.cos(b), math.sin(b), 0.55])); w.plate(c + g * 52, W.unit(np.cross(g, np.array([-math.sin(b), math.cos(b), 0]))), g, (13, 6, 116), (GOLD, RUBY)[q % 2]); w.plate(c + g * 118 + Z * 6, W.unit(Z + 0.4 * g), W.unit(g + Z * 0.6), (13, 6, 24), (GOLD, RUBY)[q % 2])
        w.part = "wreath for an eye"
    w.part = "tyre of her mouth"
    for q in range(11):
        t = -1 + q / 5; c, d = on(190 * t, -196 + 62 * t * t, 18); w.ring(c, d, 21, 16, 13, 9, RUBY)
    w.part = "carrot"; c, d = on(0, 2, 0); g = W.unit(Z + X * 0.26 + UP * 0.04)
    for k in range(9):
        w.ring(c + g * (14 + 33 * k), g, 58 - 6 * k, 30, 11, max(6, 12 - k), GOLD)
    w.part = "rosy cheek"
    for e in (-1, 1):
        for k in range(3):
            c, d = on(286 * e, -74, 12); w.ring(c, d, 12 + 17 * k, 14, 7, 7 + 4 * k, RUBY)
    w.part = "hair made of rope"
    for e in (-1, 1):
        for k in range(5):
            a = (0.12 + 0.30 * k); P = []
            for q in range(9):
                t = q / 8; R = 505 + 24 * math.sin(3 * t + k); y = 350 - 640 * t; P.append(on_(math.pi / 2 - e * (math.pi / 2 - 0.42 + a), y, math.sqrt(max(260 ** 2, R * R - y * y)) + 34 * t))
            w.rod(P, 34, 26, 60, GOLD, normal=on_(math.pi / 2 - e * (math.pi / 2 - 0.42 + a), 0, 1))
    w.part = "hat"
    for k in range(3):
        w.ring(UP * 366, UP, 372 + 52 * k, 15, 50, 46 + 5 * k, RUBY)
    for k in range(5):
        w.ring(UP * (402 + 44 * k), UP, 346 - 12 * k, 42, 15, 42, GOLD if k == 0 else RUBY)
    for i in range(-5, 6):
        for j in range(-5, 6):
            if math.hypot(i, j) < 5.2:
                w.plate(np.array([58.0 * i, 606, 58.0 * j]), UP, X, (55, 15, 55), RUBY)


def body(w):
    def R(y):
        return 430 + 235 * math.sin(min(1.0, (-470 - y) / 330) * 1.45) if y < -470 else 430
    w.part = "snow of her body"
    for k in range(7):
        y = -498 - 46 * k; r = R(y); n = int(math.tau * r / 58)
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n
            if r * r + y * y > 550 ** 2:
                w.plate(on_(a, y, r), W.unit(on_(a, 0.55 - 0.05 * k, 1)), on_(a + 1.57, 0, 1), (46, 15, math.tau * r / n * 0.94), W.BLUE)
    w.part = "scarf"
    for q in range(62):
        a = math.tau * q / 62
        for k in range(2):
            w.plate(on_(a, -432 - 40 * k + 9 * math.sin(3 * a), 470 + 16 * k), W.unit(on_(a, 0.2, 1)), on_(a + 1.57, 0, 1), (38, 20, 44), JADE if (q // 2) % 2 else RUBY)
    P = [np.array(p, float) for p in ((-150, -468, 470), (-210, -560, 590), (-270, -680, 700), (-370, -776, 700), (-500, -776, 600), (-600, -776, 420), (-690, -776, 250), (-720, -770, 60))]
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); m = int(L / 27) + 1; g = W.unit(b - a); u = W.unit(np.cross(g, W.unit(np.cross(UP, g) + 1e-6 * X)));
        for q in range(m):
            w.plate(a + (b - a) * (q + 0.5) / m, u if abs(u[1]) > 0.3 else W.unit(np.array([a[0], 200, a[2]])), W.unit(np.cross(g, u)), (L / m * 0.94, 12, 84), JADE if (q // 2) % 2 else RUBY)
    w.part = "lorry tyre for a button"
    for k in range(3):
        y = -545 - 82 * k; r = R(y) + 40; w.ring(np.array([20.0, y, r]), W.unit(Z + UP * 0.35), 30, 20, 17, 12, GOLD)
    w.part = "snowflake on a chain"; c = np.array([20.0, -500, 548.0])
    for q in range(6):
        g = np.array([math.cos(math.pi * q / 3), math.sin(math.pi * q / 3), 0]); w.plate(c + g * 27, Z, g, (7, 7, 44), JADE); s = np.array([-g[1], g[0], 0])
        for e in (-1, 1):
            w.plate(c + g * 36 + s * 9 * e, Z, W.unit(g + s * e), (5, 5, 20), JADE)
    w.part = "arm that is a fir tree"
    for e in (-1, 1):
        a, g = np.array([560.0 * e, -440, 130]), W.unit(np.array([0.72 * e, 0.62, 0.32])); w.rod([a, a + g * 180, a + g * 420], 30, 30, 60, RUBY, normal=Z, taper=lambda t: 1 - 0.6 * t); s = W.unit(np.cross(g, Z)); u = np.cross(g, s)
        for k in range(8):
            for q in range(6):
                b = math.tau * (q + 0.5 * (k % 2)) / 6; o = s * math.cos(b) + u * math.sin(b); w.plate(a + g * (90 + 44 * k) + o * (52 - 4 * k), W.unit(o * 0.4 + g), W.unit(o + g * 0.6), (24, 7, 84 - 6 * k), JADE)


def town(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j; R = math.hypot(x, z)
            if 560 < R < 780:
                w.part = "snow on the ground"; w.plate(np.array([x, GROUND - 8 + 6 * math.sin(i * 1.3 + j), z]), W.unit(np.array([0.07 * math.sin(i), 1, 0.07 * math.cos(j)])), X, (71, 15, 71), W.BLUE)
    y = GROUND + 4

    def yard(a, R):
        return on_(a, y, R), on_(a + math.pi, 0, 1), np.cross(UP, on_(a + math.pi, 0, 1))
    for q, a in enumerate((2.95, 3.3, 3.62, 4.25, 4.65, 5.05, 5.65, 6.0)):
        c, f, s = yard(a, 790); w.part = "small house"
        for k in range(2):
            for e in (-1, 0, 1):
                w.plate(c + s * 40 * e + UP * (24 + 46 * k), f, s, (44, 34, 38), GOLD if (k == 1 and e) else (RUBY, JADE, W.BLUE)[q % 3])
        w.part = "snow on a roof"
        for e in (-1, 1):
            w.plate(c + s * 34 * e + UP * 124, W.unit(UP + s * 0.8 * e), W.unit(s - UP * 0.8 * e), (62, 17, 88), W.BLUE)
    w.part = "church"; c, f, s = yard(3.94, 800)
    for k in range(9):
        w.plate(c + UP * (26 + 48 * k), f, s, (46, 60, 72), W.BLUE if k != 6 else GOLD)
    for k in range(5):
        w.ring(c + UP * (456 + 30 * k), UP, 38 - 7 * k, 29, 9, 8, JADE)
    w.part = "yellow school bus"; c = np.array([560.0, y, 400.0]); g = W.unit(np.array([-0.55, 0, 0.83])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + s * 38 * e + UP * 44, s, g, (40, 9, 190), GOLD); w.plate(c + s * 38 * e + UP * 100, s, g, (14, 9, 190), GOLD)
        for k in range(5):
            w.plate(c + s * 38 * e + UP * 78 + g * (40 * k - 80), s, UP, (24, 7, 26), W.BLUE)
        for k in (-1, 1):
            w.ring(c + s * 42 * e + g * 62 * k + UP * 17, s, 13, 9, 9, 9, RUBY)
    w.plate(c + UP * 112, UP, g, (84, 10, 194), GOLD); w.plate(c + g * 116 + UP * 42, UP, g, (66, 34, 44), GOLD); w.plate(c + g * 98 + UP * 82, g, s, (26, 8, 60), W.BLUE); w.part = "child with a shovel"
    for q in range(9):
        a = 0.95 + 0.155 * q; c, f, s = yard(a, 715 + 22 * (q % 2)); folk(w, c, f, (JADE, RUBY, GOLD)[q % 3], 0.62, GOLD, ((0.8, 0.3), (0.7, 0.1)), W.BLUE); w.rod([c + f * 40 + UP * 78, c + f * 52 + UP * 42, c + f * 62 + UP * 12], 6, 6, 28, GOLD, normal=s); w.plate(c + f * 66 + UP * 12, W.unit(UP + f * 0.3), f, (24, 6, 26), JADE)
    w.part = "crane"; c = np.array([-640.0, y, 330.0]); w.plate(c + UP * 40, UP, Z, (84, 44, 140), GOLD)
    for e in (-1, 1):
        for k in (-1, 1):
            w.ring(c + X * 48 * e + Z * 46 * k + UP * 22, X, 19, 13, 9, 10, RUBY)
    tip = np.array([-420.0, 270.0, 560.0]); b = c + UP * 74; w.rod([b, (b + tip) / 2, tip], 28, 28, 74, GOLD, normal=Z, taper=lambda t: 1 - 0.5 * t); w.part = "basket"; k = tip + np.array([46.0, 8, 0])
    for q in range(8):
        a = math.tau * q / 8; w.plate(k + on_(a, 0, 32), on_(a, 0, 1), UP, (22, 7, 44), RUBY if q % 2 else GOLD)
    w.part = "somebody fixing the last eyelash"; folk(w, k - UP * 18, W.unit(X - Z * 0.3), JADE, 0.95, GOLD, ((0.9, 0.7), (0.9, 0.4)), W.BLUE); w.plate(k + np.array([92.0, 88, -8]), Z, W.unit(X + UP * 0.4), (13, 6, 112), GOLD); w.part = "snow blower"
    for a, e in ((2.62, 1), (0.52, -1)):
        c, f, s = yard(a, 720); w.plate(c + UP * 26, UP, f, (50, 44, 66), RUBY); w.ring(c + f * 44 + UP * 24, s, 21, 52, 8, 9, JADE); w.rod([c + UP * 48, c + UP * 74, c + UP * 98 + s * 14 * e], 17, 17, 24, GOLD, normal=f); folk(w, c - f * 58, f, W.BLUE, 0.85, GOLD, ((0.8, 0.1), (0.8, 0.1)), RUBY); w.part = "snow going up"
        for q in range(26):
            t = (q % 13 + 0.5) / 13; w.plate(c + UP * (108 + 560 * t * (1.12 - t)) + s * e * (14 + 190 * t + 14 * (q % 3)) + f * (17 * (q // 13) * t), on_(q, 0.6, 1), on_(2.4 * q, 0.4, 1), (13 + 5 * (q % 2), 10, 15), W.BLUE)
        w.part = "snow blower"
    w.part = "lorry bringing more"; c = np.array([655.0, y, 100.0])
    w.plate(c + UP * 34, UP, Z, (74, 14, 180), JADE); w.plate(c + UP * 66 + Z * 66, UP, X, (44, 54, 74), JADE); w.plate(c + UP * 100 + Z * 66, Z, X, (17, 44, 66), W.BLUE)
    for q in range(12):
        w.plate(c + np.array([20 * math.sin(2.4 * q), 58 + 13 * (q % 4), -56 + 11 * (q % 9)]), on_(q, 0.7, 1), on_(2 * q, 0.2, 1), (30, 26, 30), W.BLUE)
    for e in (-1, 1):
        for k in (-1, 1):
            w.ring(c + X * 40 * e + Z * 58 * k + UP * 17, X, 14, 10, 8, 9, RUBY)
    w.part = "snowman as high as a boot"; c = np.array([215.0, y, 745.0])
    for h, r in ((13, 14), (33, 10)):
        for q in range(9):
            v = 1 - 2 * (q + 0.5) / 9; t = math.sqrt(1 - v * v); d = np.array([t * math.cos(2.4 * q), v, t * math.sin(2.4 * q)]); w.plate(c + UP * h + d * r, d, W.unit(np.cross(d, UP) + 0.01 * X), (r * 0.95, 5, r * 0.95), W.BLUE)
    w.plate(c + UP * 47, UP, X, (13, 9, 13), RUBY); w.plate(c + UP * 33 + Z * 17, UP, Z, (4, 4, 14), GOLD); w.part = "boy with a snowman of his own"; folk(w, c + X * 48, W.unit(-X), JADE, 0.6, GOLD, ((0.6, -0.4), (0.3, 1.0)), RUBY); w.part = "dog with a button"; c = np.array([-60.0, y, 770.0]); w.plate(c + UP * 27, UP, X, (24, 22, 54), RUBY); w.plate(c + UP * 44 + X * 36, UP, X, (22, 21, 28), RUBY); w.ring(c + UP * 38 + X * 62, Z, 17, 12, 9, 9, GOLD); w.plate(c + UP * 46 - X * 34, Z, W.unit(UP - X * 0.6), (7, 7, 28), RUBY)
    for e in (-1, 1):
        w.plate(c + X * 17 * e + UP * 9, Z, UP, (9, 18, 17), RUBY)
    w.part = "stall with hot chocolate"; c, f, s = yard(2.35, 735); w.plate(c + UP * 32, UP, s, (44, 60, 104), RUBY); folk(w, c - f * 40, f, GOLD, 0.8, GOLD, ((0.7, 0.4), (0.4, 0.1)), W.BLUE)
    for q in range(4):
        w.ring(c + UP * 72 + s * (24 * q - 36), UP, 7, 16, 5, 7, W.BLUE); w.plate(c + UP * (96 + 5 * (q % 2)) + s * (24 * q - 36), Z, UP, (6, 5, 20), W.BLUE)
    w.part = "man on a mower who is early"; c, f, s = yard(0.75, 745); g = s; w.plate(c + UP * 26, UP, g, (42, 24, 66), JADE); w.plate(c + UP * 9, UP, g, (74, 9, 42), RUBY); folk(w, c + UP * 34 - g * 14, g, GOLD, 0.7, GOLD, ((0.8, 0.0), (0.8, 0.0)), W.BLUE); w.part = "ladder"
    for e, a in ((-1, 1.30), (1, 1.86)):
        lo, hi = on_(a, y, 706), on_(a, -520, 520); g = W.unit(hi - lo); s = on_(a + 1.57, 0, 1)
        for t in (-1, 1):
            w.rod([lo + s * 20 * t, (lo + hi) / 2 + s * 20 * t, hi + s * 20 * t], 8, 8, 60, GOLD, normal=s)
        for k in range(8):
            w.plate(lo + (hi - lo) * (k + 0.5) / 8, W.unit(np.cross(g, s)), s, (7, 7, 32), GOLD)
    w.part = "snow in the air"; r = np.random.default_rng(122)
    for q in range(170):
        d = W.unit(r.normal(0, 1, 3)); p = d * r.uniform(620, 1080)
        if p[1] < -520 or (abs(p[0]) < 330 and p[2] > 300 and abs(p[1]) < 420):
            continue
        w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (13, 5, 13), W.BLUE if q % 5 else JADE)


def build(w):
    head(w)
    body(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "snow on her head", "wreath for an eye", "eyelash that is a ski", "tyre of her mouth", "carrot", "rosy cheek", "hair made of rope", "hat", "snow of her body", "scarf", "lorry tyre for a button", "snowflake on a chain", "arm that is a fir tree", "snow on the ground", "small house", "snow on a roof", "church", "yellow school bus", "child with a shovel", "crane", "basket", "somebody fixing the last eyelash", "snow blower", "snow going up", "lorry bringing more", "snowman as high as a boot", "boy with a snowman of his own", "dog with a button", "stall with hot chocolate", "man on a mower who is early", "ladder", "snow in the air")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Itisforyou", "cytoplasm": ("Mitten", "layers"), "sky": "Moonring"}
FLORA = [
    {"species": "Spruce", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.43},
    {"species": "Snowdrop", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.65},
]
FAUNA = [
    {"species": "Megaloceros", "element": "Mass", "count": 3},
    {"species": "Delphinapterus", "element": "Time", "count": 2},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Moose", "element": "Space", "count": 4},
]
HIVES = []
