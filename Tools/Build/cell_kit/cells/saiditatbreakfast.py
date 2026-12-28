"""A dining room in Oxford, on the fourteenth of March 1930, at about eight in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "saiditatbreakfast"
SEED = 5358
NAME = "Why Not Call It Pluto"
DESCRIPTION = "Her grandfather was reading the newspaper out loud at breakfast. They had found another planet, he said, out beyond all of the others, and it was dark and cold and hard to see, and nobody knew what to call it. Venetia was eleven. She had been doing the old gods at school. She thought for a minute, and then she said it. He had been in charge of a very large library, and he knew whom to tell, and he went out and told him, and that man sent a telegram to America, and everybody at the observatory put up a hand for it. She got five pounds. It was seventy six years before anybody went out there to look, and nine more before they arrived, and the machine that they sent had a thing on it for counting dust that was called after her. It had a very big pale heart on the front. Nobody had known that. The core is the planet, which is not a planet now, and does not mind, because it was named by somebody who was eating toast."
ORIGIN = {
    "maker": "a girl of eleven, with toast",
    "today": "listen to what people say at breakfast",
    "needs": "a dark cold little world with a big pale heart on it, a breakfast table that goes round underneath with a cloth on, a girl with her hand up, a grandfather behind a newspaper, a mother with a teapot, toast in a rack, boiled eggs with hats on, marmalade, a jug, porridge, the other eight planets going round over the table as things from breakfast, a telegram that goes across the sea on a wire, a boy on a bicycle with a telegram, a telescope with a young man in a coat on a ladder, people with their hands up, a five pound note, a small machine with a dish that is only just getting there, a moon that always looks the same way, a cat with the bacon, and stars",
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
TABLE = -640.0


def heart(x, y):
    """Below one inside the shape of a heart that leans to one side."""
    x, y = (x * 0.97 + y * 0.22) / 285, (y * 0.97 - x * 0.22) / 215; return (x * x + (y - 0.95 * math.sqrt(abs(x))) ** 2)


def ball_(w, c, R, n, thick, paint):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); s = R * math.sqrt(4 * math.pi / n) * 0.86; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (s, thick, s), paint(d))


def planet(w):
    N = 900
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); h = heart(d[0] * 490 + 20, d[1] * 490 + 115) if d[2] > 0 else 9
        w.part = "pale heart" if h < 1 else "dark cold world"; k = math.sin(4 * d[0] + 2 * d[1]) + math.sin(5.1 * d[1] + 1.7 * d[2]); w.plate(d * (494 if h < 1 else 482), d, W.unit(np.cross(d, X) + 0.001), (45, 14, 50), W.BLUE if h < 1 else RUBY if k > -0.55 else GOLD)
    w.part = "edge of the heart"; P = []
    for q in range(150):
        t = math.tau * q / 150; x, y = math.cos(t), math.sin(t) + 0.95 * math.sqrt(abs(math.cos(t))); u, v = x * 285, y * 215; g = np.array([u * 0.97 - v * 0.22 - 20, v * 0.97 + u * 0.22 - 115]); P.append(np.array([g[0], g[1], math.sqrt(max(100, 500 ** 2 - g @ g))]))
    for a, b in zip(P[::3], P[3::3] + P[:1]):
        L = np.linalg.norm(b - a)
        if 4 < L < 90:
            w.plate((a + b) / 2 * 1.01, W.unit(a), W.unit(b - a), (12, 9, L * 0.9), JADE)
    w.part = "crater"; r = np.random.default_rng(30)
    for q in range(22):
        d = W.unit(r.normal(0, 1, 3))
        if d[2] > 0 and heart(d[0] * 490 + 20, d[1] * 490 + 115) < 1.9:
            continue
        w.ring(d * 498, d, r.uniform(20, 44), 12, 9, 11, GOLD)


def table(w):
    w.part = "tablecloth"
    for k in range(5):
        R = 500 + 62 * k; n = int(math.tau * R / 62)
        for q in range(n):
            a = math.tau * q / n; w.plate(on_(a, TABLE, R), UP, on_(a, 0, 1), (math.tau * R / n * 0.95, 11, 59), W.BLUE if (q // 2 + k) % 3 else JADE)
    for q in range(64):
        a = math.tau * q / 64
        for k in range(2):
            w.plate(on_(a, TABLE - 36 - 48 * k, 786 + 10 * math.sin(8 * a) + 6 * k), W.unit(on_(a, 0.15, 1)), UP, (72, 9, 46), W.BLUE if q % 4 else JADE)
    w.part = "leg of the table"
    for q in range(8):
        a = math.tau * (q + 0.5) / 8; w.rod([on_(a, TABLE - 14, 700), on_(a, TABLE - 130, 690), on_(a, TABLE - 250, 700)], 34, 34, 50, RUBY, normal=on_(a, 0, 1), taper=lambda t: 1 - 0.4 * t)


def person(w, a, T, k, arms, hair, R=850):
    c = on_(a, TABLE - 74, R); f = on_(a + math.pi, 0, 1); folk(w, c, f, T, k, GOLD, arms, W.BLUE); w.plate(c + UP * 136 * k, UP, f, (30 * k, 14 * k, 32 * k), hair); return c, f, np.cross(UP, f)


def breakfast(w):
    w.part = "girl with her hand up"; c, f, s = person(w, 1.02, JADE, 1.35, ((0.2, 1.0), (0.6, 0.1)), RUBY, 830)
    for e in (-1, 1):
        w.plate(c + UP * 158 + s * 28 * e, f, W.unit(-UP + s * e * 0.5), (12, 12, 44), RUBY)
    w.part = "grandfather"; c, f, s = person(w, 2.12, W.BLUE, 1.55, ((0.7, 0.2), (0.7, 0.2)), W.BLUE, 840); w.part = "newspaper"; n = c + f * 84 + UP * 150
    for e in (-1, 1):
        w.plate(n + s * 44 * e, f, UP, (82, 6, 116), W.BLUE)
        for k in range(5):
            w.plate(n + s * 44 * e - f * 13 + UP * (40 - 20 * k), f, s, (7 if k else 14, 5, 64), RUBY if k else JADE)
            w.plate(n + s * 44 * e + f * 13 + UP * (40 - 20 * k), f, s, (7 if k else 14, 5, 64), RUBY if k else JADE)
    w.part = "mother with a teapot"; c, f, s = person(w, 2.75, RUBY, 1.45, ((0.9, 0.5), (0.2, -0.2)), GOLD, 850); w.part = "teapot"; t = c + f * 104 + UP * 166; ball_(w, t, 30, 16, 7, lambda d: JADE); w.plate(t + UP * 36, UP, f, (20, 10, 20), GOLD); w.rod([t + f * 32, t + f * 52 + UP * 12, t + f * 62 + UP * 28], 9, 9, 22, JADE, normal=s); w.ring(t - f * 42, s, 17, 11, 7, 9, GOLD)
    w.part = "toast"; c = on_(1.30, TABLE + 8, 640); s = on_(1.30 + 1.57, 0, 1); w.plate(c + UP * 6, UP, s, (46, 8, 132), GOLD)
    for q in range(5):
        p = c + s * (26 * q - 52) + UP * 46; w.plate(p, s, UP, (66, 14, 60), RUBY if q % 2 else GOLD); w.plate(p + UP * 36, s, on_(1.30, 0, 1), (12, 14, 56), RUBY)
    w.part = "boiled egg"
    for a in (1.62, 1.86, 0.75):
        c = on_(a, TABLE + 8, 640); w.ring(c + UP * 16, UP, 19, 28, 8, 9, JADE); ball_(w, c + UP * 48, 23, 14, 7, lambda d: W.BLUE); w.part = "hat on an egg"
        for k in range(3):
            w.ring(c + UP * (64 + 14 * k), UP, 25 - 8 * k, 14, 6, 9 - k, RUBY if k % 2 else GOLD)
        w.part = "boiled egg"
    w.part = "marmalade"; c = on_(1.55, TABLE + 8, 740); w.ring(c + UP * 28, UP, 24, 48, 8, 10, GOLD); w.ring(c + UP * 60, UP, 27, 11, 9, 10, W.BLUE); w.plate(c + UP * 30 + Z * 27, Z, X, (22, 5, 26), W.BLUE); w.part = "jug"; c = on_(1.80, TABLE + 8, 745)
    for k in range(4):
        w.ring(c + UP * (14 + 23 * k), UP, (25, 29, 23, 21)[k], 22, 7, 10, W.BLUE)
    w.ring(c + UP * 46 + X * 40, Z, 20, 10, 7, 10, W.BLUE); w.part = "porridge"
    for a in (1.10, 2.02, 2.62, 3.4, 5.9):
        c = on_(a, TABLE + 8, 700); w.ring(c + UP * 6, UP, 44, 8, 26, 16, W.BLUE); w.ring(c + UP * 22, UP, 34, 22, 8, 13, JADE); w.plate(c + UP * 26, UP, X, (44, 7, 44), GOLD); w.rod([c + UP * 32, c + UP * 52 + X * 26, c + UP * 70 + X * 54], 9, 6, 24, W.BLUE, normal=UP)
    w.part = "cat with the bacon"; c = on_(0.50, TABLE + 8, 690); g = on_(2.0, 0, 1); w.plate(c + UP * 24, UP, g, (30, 34, 56), RUBY); w.plate(c + UP * 52 + g * 30, UP, g, (28, 26, 26), RUBY); w.rod([c - g * 28 + UP * 20, c - g * 48 + UP * 44, c - g * 40 + UP * 78], 10, 10, 26, RUBY, normal=UP + g)
    for e in (-1, 1):
        w.plate(c + UP * 70 + g * 30 + np.cross(UP, g) * 9 * e, g, UP, (10, 7, 13), RUBY)
    for k in range(4):
        w.plate(c + g * 48 + UP * (44 + 5 * (-1) ** k) + np.cross(UP, g) * (22 * k - 33), W.unit(UP + g * 0.4 * (-1) ** k), np.cross(UP, g), (18, 5, 22), GOLD if k % 2 else W.BLUE)
    w.part = "five pound note"; c = on_(0.88, TABLE + 14, 715); w.plate(c, W.unit(UP + Z * 0.2), X, (44, 5, 78), W.BLUE); w.plate(c + UP * 6, W.unit(UP + Z * 0.2), X, (12, 5, 26), JADE)


def planets(w):
    """Mercury to Neptune over the table, as an egg, a plum, a roll and so on, each farther round and higher."""
    kinds = ((26, lambda d: GOLD, 0.62), (38, lambda d: RUBY if d[1] > 0 else GOLD, 0.95), (40, lambda d: JADE if math.sin(5 * d[0]) + math.sin(4 * d[2]) > 0 else W.BLUE, 1.95), (33, lambda d: RUBY, 2.42), (96, lambda d: (GOLD, W.BLUE, RUBY, W.BLUE)[int((d[1] + 1) * 4.9) % 4], 3.05), (78, lambda d: GOLD if abs(d[1]) > 0.3 else W.BLUE, 3.85), (58, lambda d: JADE, 5.0), (56, lambda d: JADE if d[1] > -0.3 else W.BLUE, 5.75))
    for k, (R, paint, a) in enumerate(kinds):
        c = on_(a, 120 + 330 * math.sin(a * 1.0 + 0.6) * (0.5 if k < 4 else 1), 800 if k > 1 else 760); w.part = "planet"; ball_(w, c, R, 16 + int(R * 0.7), 10, paint)
        if k == 5:
            for q in range(2):
                w.ring(c, W.unit(UP + X * 0.4 + Z * 0.2), 118 + 30 * q, 7, 24, 34, RUBY if q else GOLD)
        w.part = "path of a planet"
        for q in range(13):
            b = a - 0.18 - 0.032 * q - R / 800; w.plate(on_(b, 120 + 330 * math.sin(b + 0.6) * (0.5 if k < 4 else 1), 800 if k > 1 else 760), UP, on_(b + 1.57, 0.2, 1), (6, 6, 16), W.BLUE)
    w.part = "moon that looks the same way"; c = np.array([-330.0, 470, 470]); ball_(w, c, 74, 60, 11, lambda d: RUBY if d[1] > 0.7 else W.BLUE); f = W.unit(-c); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(c + W.unit(f + s * 0.35 * e + UP * 0.2 + Z * 0.9) * 82, W.unit(f + s * 0.35 * e + UP * 0.2 + Z * 0.9), 11, 9, 6, 8, JADE)


def news(w):
    w.part = "telegraph pole"; P = [on_(a, y, 830) for a, y in ((3.45, -250), (4.0, -210), (4.55, -190), (5.1, -210), (5.65, -250))]
    for p in P:
        w.rod([p, p - UP * 130, p - UP * 270], 14, 14, 70, RUBY, normal=Z); w.plate(p - UP * 20, Z, W.unit(np.cross(UP, p)), (12, 12, 90), RUBY)
    w.part = "wire"
    for a, b in zip(P, P[1:]):
        w.rod([a, (a + b) / 2 * 1.02 - UP * 40, b], 6, 6, 60, GOLD, normal=UP)
    w.part = "telegram on the wire"
    for k, t in enumerate((0.3, 1.5, 2.6)):
        a, b = P[int(t)], P[int(t) + 1]; p = a + (b - a) * (t % 1) + UP * 12; w.plate(p, W.unit(p * np.array([1, 0, 1])), W.unit(b - a), (48, 6, 78), W.BLUE); w.plate(p - W.unit(p * np.array([1, 0, 1])) * 7, W.unit(p * np.array([1, 0, 1])), W.unit(b - a), (7, 5, 56), GOLD)
    w.part = "telescope"; c = on_(5.95, 60, 850); g = W.unit(np.array([0.3, 0.75, 0.3])); s = W.unit(np.cross(g, UP))
    for k in range(6):
        w.ring(c + g * (46 * k - 100), g, 38 + (6 if k == 5 else 0), 43, 9, 12, JADE if k % 2 else W.BLUE)
    for e in (-1, 1):
        w.rod([c, c - UP * 110 + s * 50 * e, c - UP * 220 + s * 80 * e], 18, 18, 60, W.BLUE, normal=g)
    b = on_(5.70, -160, 800); w.part = "young man in a coat"; folk(w, b, W.unit(c - b), RUBY, 1.1, GOLD, ((0.5, 0.8), (0.4, 0.3)), W.BLUE); w.part = "ladder"
    for e in (-1, 1):
        w.plate(b - UP * 70 + X * 24 * e, Z, UP, (9, 9, 150), GOLD)
    for k in range(5):
        w.plate(b - UP * (10 + 30 * k), Z, X, (9, 9, 46), GOLD)
    w.part = "person with a hand up"
    for q in range(6):
        a = 3.35 + 0.42 * q; c = on_(a, TABLE - 74, 855); folk(w, c, on_(a + math.pi, 0, 1), (JADE, RUBY, W.BLUE)[q % 3], 1.3, GOLD, ((0.15, 1.0), (0.4, 0.0)), W.BLUE)
    w.part = "small machine with a dish"; c = np.array([330.0, 430.0, 560.0]); f = W.unit(-c); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for k in range(3):
        w.ring(c + UP * 0 + W.unit(Z + X * 0.4) * 14 * k, W.unit(Z + X * 0.4), 20 + 16 * k, 14, 7, 9 + 3 * k, W.BLUE)
    w.plate(c - W.unit(Z + X * 0.4) * 26, W.unit(Z + X * 0.4), UP, (66, 34, 66), GOLD); w.rod([c - W.unit(Z + X * 0.4) * 26 + X * 40 - Z * 16, c + X * 82 - Z * 60, c + X * 116 - Z * 84], 20, 20, 30, RUBY, normal=UP); w.part = "boy with a telegram"; c = on_(0.30, TABLE - 74, 880); g = on_(0.30 + 1.57, 0, 1)
    for e in (-1, 1):
        w.ring(c + g * 48 * e + UP * 34, on_(0.30, 0, 1), 32, 9, 7, 13, GOLD)
    w.rod([c - g * 48 + UP * 34, c + UP * 76, c + g * 40 + UP * 86], 8, 8, 40, RUBY, normal=UP); folk(w, c + UP * 34 - g * 12, g, JADE, 0.95, GOLD, ((0.9, 0.2), (0.4, 0.9)), W.BLUE); w.plate(c + UP * 162 + g * 26, on_(0.30, 0, 1), g, (24, 5, 36), W.BLUE); w.part = "star"; r = np.random.default_rng(14)
    for q in range(90):
        d = W.unit(r.normal(0, 1, 3))
        if d[1] < -0.2 or (d[2] > 0.75):
            continue
        w.plate(d * r.uniform(1010, 1100), d, W.unit(np.cross(d, UP) + r.normal(0, 1, 3)), (13, 8, 13), (W.BLUE, GOLD, W.BLUE, JADE)[q % 4])


def build(w):
    planet(w)
    table(w)
    breakfast(w)
    planets(w)
    news(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pale heart", "dark cold world", "edge of the heart", "crater", "tablecloth", "leg of the table", "girl with her hand up", "grandfather", "newspaper", "mother with a teapot", "teapot", "toast", "boiled egg", "hat on an egg", "marmalade", "jug", "porridge", "cat with the bacon", "five pound note", "planet", "path of a planet", "moon that looks the same way", "telegraph pole", "wire", "telegram on the wire", "telescope", "young man in a coat", "ladder", "person with a hand up", "small machine with a dish", "boy with a telegram", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Planets", "cytoplasm": ("Teacup", "rings"), "sky": "Twentytofive"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Comet", "element": "Time", "count": 4},
    {"species": "Chiton", "element": "Charge", "count": 3},
    {"species": "Zanclus", "element": "Space", "count": 2},
]
HIVES = []
