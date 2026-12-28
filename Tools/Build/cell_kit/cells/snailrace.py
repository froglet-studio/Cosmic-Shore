"""A cricket field at Congham in Norfolk, in the middle of July, on a table with a damp cloth on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "snailrace"
SEED = 5380
NAME = "Ready, Steady, Slow"
DESCRIPTION = "It is thirteen inches, from the ring in the middle to the ring on the outside. They all start facing out, and the man says ready, steady, slow, and then there is a good deal of quiet. Some of them go. One of them goes round and round. One goes over the top of another one, and that is allowed. There is generally one who has a look at the whole business and goes back inside. The record was set in 1995 and it is two minutes, and nobody has been near it. The winner gets a silver tankard with a lettuce in it. People put their faces right down by the cloth and shout, and it does not make any difference, because a snail has no ears. The cloth has to be kept wet, so there is a boy for that. The core is the favourite. It has not started yet."
ORIGIN = {
    "maker": "people with a field and a lot of snails",
    "today": "shout if it makes you feel better",
    "needs": "a snail as big as a church with a shell that winds in on itself and a number on it, a round table with two rings on a cloth, a dozen snails with numbers all going in different directions, shining trails behind them, one going over another, one who has gone back in, one with a small jockey, a boy with a watering can, faces the size of houses round the edge of the table all shouting, a man with a flag, a silver tankard with a lettuce in it, a scoreboard with one minute on it for the last hour, a thrush who is not allowed in, a doctor with a leaf, a bookmaker on a box, a snail who is taking a photograph, bunting, a tea urn, a tortoise who has come to see how it is done, a cloud that is winning, and a slug in a hat",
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
TOP = -660.0


def put_snail(w, c, g, k, T, U, name, number=None, away=False):
    """A snail going along g. The shell winds in on itself."""
    s = np.cross(UP, g); w.part = name
    if not away:
        for q in range(9):
            t = q / 8.0; w.plate(c + g * (98 * t - 52) * k + UP * (9 + 26 * max(0, t - 0.72) ** 1.2 * 3) * k, W.unit(UP - g * 0.5 * max(0, t - 0.7)), g, ((14 + 24 * math.sin(math.pi * min(1, 0.12 + t))) * k, 15 * k, 11.5 * k), T)
        for e in (-1, 1):
            w.rod([c + g * 48 * k + UP * 28 * k + s * 8 * e * k, c + g * 62 * k + UP * 56 * k + s * 15 * e * k], 5 * k, 5 * k, 17 * k, T, normal=s); w.plate(c + g * 64 * k + UP * 63 * k + s * 16 * e * k, UP, g, (10 * k, 10 * k, 10 * k), GOLD if T != GOLD else RUBY)
    h = c + UP * 46 * k - g * 8 * k; w.part = name
    for q in range(26):
        t = q / 25.0; a = 0.4 + 4.0 * math.pi * (1 - t); R = (40 * (1 - 0.80 * (1 - t))) * k; o = g * math.cos(a) + UP * math.sin(a); w.plate(h + o * R, o, -g * math.sin(a) + UP * math.cos(a), ((22 + 24 * t) * k, 9 * k, 0.43 * R + 5 * k), U if q % 3 else W.BLUE)
    if number is not None:
        w.part = "number on a snail"; w.plate(h + s * 27 * k, s, UP, (30 * k, 6, 30 * k), W.BLUE); w.plate(h + s * 27 * k + s * 6, s, W.unit(UP + g * 0.3 * (number % 3 - 1)), (6 * k, 5, 22 * k), RUBY)


def favourite(w):
    """The shell is the core: one long band from the lip in to the middle, on both sides."""
    A = W.unit(np.array([-0.16, 0.12, 0.97])); s = W.unit(np.cross(UP, A)); u = np.cross(A, s); turns = 3.4; row = math.pi / 2 / turns / 3
    for side in (1, -1):
        for lane in range(3):
            ph = 0.0
            while True:
                th = math.pi / 2 * (1 - ph / math.tau / turns) - row * (lane - 1)
                if th < 0.07 or ph > math.tau * (turns - 0.12):
                    break
                step = min(0.5, 62 / (500 * math.sin(max(th, 0.12))))
                if th < math.pi / 2 + 0.03:
                    o = s * math.cos(ph) * side + u * math.sin(ph); d = A * side * math.cos(th) + o * math.sin(th); R = (488, 520, 508)[lane]; along = W.unit(np.cross(A, o)) * side; across = W.unit(np.cross(d, along)); w.part = "line round the shell" if lane == 0 else "shell of the favourite"; w.plate(d * R, W.unit(d + across * (0, 0.18, -0.25)[lane] * (1 if across @ A * side > 0 else -1)), along, (500 * row - 6, (12, 26, 20)[lane], 500 * math.sin(th) * step - 5), RUBY if lane == 0 else GOLD if lane == 2 and int(ph / step) % 3 == 0 else W.BLUE)
                ph += step
    w.part = "number of the favourite"; A = W.unit(np.array([-0.66, 0.42, 0.62])); s = W.unit(np.cross(UP, A)); u = np.cross(A, s); c = A * 552
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                w.plate(c + s * 52 * i + u * 52 * j, A, u, (49, 12, 49), W.BLUE)
    for j in range(-3, 4):
        w.plate(c + A * 15 + u * 25 * j, A, u, (32, 16, 24), RUBY)
    w.plate(c + A * 15 - u * 86, A, s, (22, 16, 92), RUBY); w.plate(c + A * 15 + u * 62 - s * 26, A, W.unit(s - u * 0.9), (22, 16, 44), RUBY); w.part = "foot of the favourite"
    for q in range(31):
        t = q / 30.0; x = -790 + 1500 * t; wide = 210 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * t)) ** 0.7
        for e in (-1, 0, 1):
            y = TOP + 74 + (230 * max(0, t - 0.80) / 0.2 if t > 0.80 else 0); p = np.array([x, y - 10 * abs(e) + 7 * math.sin(1.1 * q), 70 + wide * 0.66 * e])
            if np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(UP + Z * 0.5 * e - X * (0.8 if t > 0.80 else 0)), X, (wide * 0.62, 44, 48), JADE if (q + e) % 5 else W.BLUE)
    w.part = "head of the favourite"; h = np.array([760.0, -300.0, 90.0])
    for i in range(70):
        v = 1 - 2 * (i + 0.5) / 70; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(h + d * np.array([112, 118, 110]), d, W.unit(np.cross(d, UP) + 0.01 * X), (38, 13, 40), JADE)
    for e in (-1, 1):
        tip = h + np.array([70.0, 370, 120 * e]); w.rod([h + np.array([10.0, 100, 40 * e]), h + np.array([50.0, 230, 84 * e]), tip], 42, 42, 42, JADE, normal=Z); w.part = "eye of the favourite"
        for i in range(26):
            v = 1 - 2 * (i + 0.5) / 26; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(tip + UP * 40 + d * 47, d, W.unit(np.cross(d, UP) + 0.01 * X), (27, 11, 28), W.BLUE if d[2] < 0.75 else RUBY)
        w.part = "head of the favourite"; w.rod([h + np.array([84.0, -40, 50 * e]), h + np.array([134.0, -66, 70 * e])], 24, 24, 28, JADE, normal=Z)
    w.part = "smile of the favourite"
    for q in range(6):
        b = -0.8 + 0.32 * q; w.plate(h + np.array([74 * math.sin(b) - 10, -30 - 26 * math.cos(b), 122.0]), Z, W.unit(np.array([math.cos(b), 0.5 * math.sin(b), 0])), (11, 13, 22), RUBY)


def table(w):
    w.part = "damp cloth"
    for k in range(14):
        R = 34 + 62.0 * k; n = max(5, int(R * math.tau / 66))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; w.part = "ring to start from" if k == 4 else "ring to finish at" if k == 11 else "damp cloth"; p = on_(a, TOP - 9, R)
            if np.linalg.norm(p) < 1140:
                w.plate(p, UP, on_(a + 1.57, 0, 1), (57, 14, R * math.tau / n - 5), RUBY if k == 11 else GOLD if k == 4 else W.BLUE if (q * 5 + k * 3) % 17 else JADE)
    w.part = "edge of the cloth"
    for q in range(66):
        a = math.tau * q / 66; w.plate(on_(a, TOP - 46 - 9 * (q % 2), 884), on_(a, 0, 1), UP, (76, 12, 66 + 22 * (q % 2)), RUBY if q % 2 else W.BLUE)
    w.part = "bead of water"; r = np.random.default_rng(13)
    for q in range(60):
        a = r.uniform(0, math.tau); R = r.uniform(300, 850); k = r.uniform(8, 16); w.ring(on_(a, TOP + 5, R), UP, k, 6, 6, 6, JADE)


RUNNERS = ((1.30, 560, 1.30, 0, RUBY), (1.62, 730, 1.65, 1, GOLD), (1.98, 600, 1.05, 2, JADE), (2.36, 720, 2.9, 3, RUBY), (0.95, 740, 0.7, 4, W.BLUE), (0.58, 650, 0.62, 5, GOLD), (2.80, 740, 2.8, 6, RUBY), (3.6, 700, 3.4, 7, GOLD), (4.4, 740, 4.4, 8, JADE), (5.4, 690, 5.9, 9, RUBY))


def runners(w):
    for a, R, b, q, U in RUNNERS:
        c = on_(a, TOP + 2, R); g = np.array([math.cos(b), 0, math.sin(b)]); k = 1.30 if a < math.pi else 1.05; w.part = "shining trail"; m = max(3, int((R - 300) / 34))
        for i in range(m):
            t = (i + 0.5) / m; p = c - g * (66 + (R - 290) * t) + np.cross(UP, g) * 22 * math.sin(4 * t + q)
            if math.hypot(p[0], p[2]) > 200:
                w.plate(p, UP, g, (26, 5, 27), JADE if i % 2 else GOLD)
        put_snail(w, c, g, k, JADE if U != JADE else GOLD, U, "snail in the race", q)
        if q == 4:
            w.part = "small jockey"; folk(w, c + UP * 90 * k - g * 8, g, RUBY, 0.5, GOLD, ((0.6, 0.6), (0.6, 0.6)), W.BLUE)
    c = on_(1.62, TOP + 2, 730) + UP * 118; put_snail(w, c, X, 1.0, GOLD, RUBY, "snail going over another", 1); put_snail(w, on_(1.80, TOP + 2, 420) + Z * 40, -X, 1.4, JADE, W.BLUE, "snail who has gone back in", 5, True); w.part = "slug in a hat"; c = on_(2.10, TOP + 8, 800); g = W.unit(np.array([0.9, 0, -0.1]))
    for q in range(6):
        w.plate(c + g * (17 * q - 42) + UP * 6, UP, g, (18 + 14 * math.sin(0.6 * q + 0.3), 24, 16), RUBY)
    w.ring(c + g * 46 + UP * 30, UP, 20, 6, 11, 8, W.BLUE); w.ring(c + g * 46 + UP * 48, UP, 12, 28, 8, 7, W.BLUE)
    c = on_(0.80, TOP + 2, 850); put_snail(w, c, W.unit(np.array([-0.8, 0, -0.4])), 1.1, JADE, GOLD, "snail taking a photograph"); w.plate(c + np.array([-72.0, 92, -36]), W.unit(np.array([-0.8, 0, -0.4])), UP, (52, 34, 40), W.BLUE); w.ring(c + np.array([-94.0, 92, -47]), W.unit(np.array([-0.8, 0, -0.4])), 13, 16, 6, 8, RUBY)


def crowd(w):
    """Faces as big as houses, looking over the edge of the table."""
    for m, (a, y, T, hair) in enumerate(((0.12, -230, GOLD, RUBY), (3.00, -210, GOLD, JADE), (3.75, -150, GOLD, W.BLUE), (4.35, -100, GOLD, RUBY), (4.95, -120, GOLD, JADE), (5.55, -160, GOLD, RUBY))):
        c = on_(a, y, 960); f = -on_(a, 0, 1); f = W.unit(f - UP * 0.25); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face shouting at the snails"
        for i in range(74):
            v = 1 - 2 * (i + 0.5) / 74; q = math.sqrt(1 - v * v); b = 2.399963 * i; d = s * q * math.cos(b) + u * v + f * q * math.sin(b); p = c + s * (d @ s) * 118 + u * (d @ u) * 142 + f * (d @ f) * 96
            if np.linalg.norm(p) > 1135 or ((d @ f) > 0.35 and abs(d @ s) < 0.40 and -0.68 < (d @ u) < -0.18):
                continue
            w.part = "hair of somebody shouting" if (d @ u) > 0.42 or (d @ f) < -0.1 else "face shouting at the snails"; w.plate(p, d, W.unit(np.cross(d, UP) + 0.01 * X), (42, 13, 44), hair if w.part.startswith("hair") else T)
        w.part = "eye of somebody shouting"
        for e in (-1, 1):
            p = c + s * 46 * e + u * 26 + f * 100; w.ring(p, f, 21, 12, 9, 9, W.BLUE); w.plate(p, f, u, (17, 13, 17), RUBY)
        w.part = "open mouth"
        for q in range(12):
            b = math.tau * q / 12; w.plate(c - u * 62 + (s * math.cos(b) * 46 + u * math.sin(b) * 36) + f * 98, f, W.unit(-s * math.sin(b) * 46 + u * math.cos(b) * 36), (12, 14, 24), RUBY)
        w.part = "hand on the table"
        for e in (-1, 1):
            p = on_(a, TOP + 14, 800) + s * 128 * e; h = -on_(a, 0, 1); w.plate(p, UP, h, (62, 26, 52), T)
            for q in range(4):
                w.plate(p + h * 48 + s * 15.5 * (q - 1.5), UP, h, (13, 20, 38), T)


def others(w):
    y = TOP; w.part = "silver tankard"; c = np.array([-560.0, y, 520.0])
    for k in range(5):
        w.ring(c + UP * (20 + 38 * k), UP, 66 - 3 * k, 35, 13, 16, W.BLUE if k % 4 else GOLD)
    w.rod([c - X * 62 + UP * 150, c - X * 118 + UP * 136, c - X * 118 + UP * 66, c - X * 66 + UP * 40], 19, 19, 34, GOLD, normal=Z); w.part = "lettuce in it"
    for k in range(3):
        for q in range(9 - 2 * k):
            a = math.tau * q / (9 - 2 * k) + k; o = on_(a, 0, 1); w.plate(c + UP * (208 + 24 * k) + o * (62 - 17 * k), W.unit(o * 0.8 + UP * 0.5), W.unit(UP - o * 0.5), (34, 7, 54), JADE)
    w.part = "man with a flag"; c = np.array([330.0, y, 790.0]); folk(w, c, W.unit(np.array([-0.4, 0, -0.8])), RUBY, 1.15, GOLD, ((0.2, 1.2), (0.3, 0.0)), W.BLUE); w.plate(c + np.array([30.0, 190, -14]), Z, UP, (7, 7, 90), W.BLUE)
    for i in range(3):
        for j in range(2):
            w.plate(c + np.array([52.0 + 25 * i, 222 - 25 * j, -14]), Z, X, (22, 6, 22), RUBY if (i + j) % 2 else W.BLUE)
    w.part = "boy with a watering can"; c = np.array([-330.0, y, 700.0]); f = W.unit(np.array([0.8, 0, -0.3])); folk(w, c, f, JADE, 0.95, GOLD, ((0.7, 0.5), (0.6, 0.3)), RUBY); w.ring(c + f * 62 + UP * 78, UP, 22, 38, 8, 9, RUBY); w.rod([c + f * 84 + UP * 70, c + f * 128 + UP * 108], 10, 10, 26, RUBY, normal=np.cross(UP, f)); w.part = "water from the can"
    for q in range(12):
        w.plate(c + f * (140 + 5 * (q % 4)) + UP * (104 - 17 * (q // 2)) + np.cross(UP, f) * 11 * ((q % 3) - 1), np.cross(UP, f), UP, (5, 5, 15), JADE)
    w.part = "bookmaker on a box"; c = np.array([-150.0, y, 820.0]); w.plate(c + UP * 22, UP, X, (62, 42, 68), GOLD); folk(w, c + UP * 44, W.unit(np.array([0.3, 0, -1.0])), W.BLUE, 0.95, GOLD, ((0.2, 1.2), (0.6, 0.8)), JADE); w.part = "doctor with a leaf"; c = np.array([40.0, y, 560.0]); folk(w, c, W.unit(np.array([-0.3, 0, -0.9])), W.BLUE, 0.85, GOLD, ((0.7, 0.4), (0.4, 0.0)), RUBY); w.plate(c + np.array([8.0, 70, -46]), W.unit(UP - Z * 0.4), X, (30, 5, 48), JADE); w.part = "tortoise who has come to see"; c = np.array([560.0, y, 640.0]); g = W.unit(np.array([-0.9, 0, -0.2])); s = np.cross(UP, g)
    for R, m in ((14, 4), (40, 10), (62, 15)):
        for q in range(m):
            a = math.tau * q / m; w.plate(c + g * R * 1.15 * math.cos(a) + s * R * math.sin(a) + UP * (62 - 0.009 * R * R), W.unit(UP + (g * math.cos(a) + s * math.sin(a)) * 0.014 * R), g, (25, 13, 25), GOLD if q % 2 else RUBY)
    w.plate(c + g * 94 + UP * 40, UP, g, (28, 26, 38), JADE)
    for e in (-1, 1):
        for m in (-1, 1):
            w.plate(c + g * 42 * m + s * 44 * e + UP * 12, g, UP, (22, 22, 24), JADE)
    w.part = "tea urn"; c = np.array([-700.0, y, 330.0]); w.ring(c + UP * 46, UP, 48, 84, 12, 13, GOLD); w.ring(c + UP * 98, UP, 30, 15, 26, 9, W.BLUE); w.plate(c + UP * 118, UP, X, (17, 20, 17), RUBY); w.plate(c + np.array([34.0, 24, 44]), UP, W.unit(X + Z), (12, 12, 34), RUBY); w.part = "scoreboard with one minute on it"; c = np.array([0.0, 730.0, 330.0])
    for i in range(-3, 4):
        for j in range(-1, 2):
            w.plate(c + np.array([62.0 * i, 60.0 * j, 0]), Z, UP, (57, 12, 58), W.BLUE)
    for i in range(-3, 4):
        for e in (-1, 1):
            w.plate(c + np.array([62.0 * i, 98.0 * e, 0]), Z, X, (17, 20, 58), GOLD)
    for x, w2 in ((130.0, 0), (-40.0, 1), (-128.0, 1)):
        if w2:
            for q in range(14):
                b = math.tau * q / 14; w.plate(c + np.array([x + 30 * math.cos(b), 56 * math.sin(b), 15]), Z, W.unit(np.array([-30 * math.sin(b), 56 * math.cos(b), 0])), (15, 12, 24), RUBY)
        else:
            w.plate(c + np.array([x, 0, 15]), Z, UP, (18, 12, 122), RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([44.0, 22 * e, 15]), Z, UP, (15, 12, 15), RUBY)
    w.part = "bunting"
    for e in (-1, 1):
        A, B = np.array([250.0 * e, 800.0, 330.0]), np.array([800.0 * e, 330.0, 430.0])
        for q in range(13):
            t = (q + 0.5) / 13; p = A + (B - A) * t - UP * 90 * math.sin(math.pi * t); w.plate(p, Z, W.unit(B - A), (6, 6, 48), W.BLUE); w.plate(p - UP * 27, Z, UP, (36, 6, 22), (RUBY, GOLD, JADE)[q % 3]); w.plate(p - UP * 45, Z, UP, (18, 6, 15), (RUBY, GOLD, JADE)[q % 3])
    w.part = "thrush who is not allowed in"; c = np.array([-640.0, 330.0, 540.0]); g = W.unit(np.array([0.7, -0.3, 0.2])); w.plate(c, UP, g, (44, 44, 84), GOLD); w.plate(c + g * 52 + UP * 26, UP, g, (36, 36, 38), GOLD); w.plate(c + g * 82 + UP * 24, UP, g, (10, 9, 28), RUBY); w.plate(c - g * 66, UP, g, (30, 9, 54), GOLD)
    for q in range(5):
        w.plate(c + Z * 25 + g * (13 * q - 20) - UP * (4 * (q % 2)), Z, UP, (8, 5, 12), RUBY)
    w.plate(c - UP * 46, UP, Z, (12, 12, 150), W.BLUE); w.part = "cloud that is winning"; c = np.array([620.0, 660.0, 230.0])
    for q in range(4):
        o = c + np.array([84.0 * (q - 1.5), 26 * (q % 2), 0]); R = 62 + 13 * (q in (1, 2))
        for i in range(20):
            v = 1 - 2 * (i + 0.5) / 20; m = math.sqrt(1 - v * v); a = 2.4 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(o + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (R * 0.6, 13, R * 0.62), W.BLUE)


def build(w):
    favourite(w)
    table(w)
    runners(w)
    crowd(w)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shell of the favourite", "line round the shell", "number of the favourite", "foot of the favourite", "head of the favourite", "eye of the favourite", "smile of the favourite", "damp cloth", "ring to start from", "ring to finish at", "edge of the cloth", "bead of water", "shining trail", "snail in the race", "number on a snail", "small jockey", "snail going over another", "snail who has gone back in", "slug in a hat", "snail taking a photograph", "face shouting at the snails", "hair of somebody shouting", "eye of somebody shouting", "open mouth", "hand on the table", "silver tankard", "lettuce in it", "man with a flag", "boy with a watering can", "water from the can", "bookmaker on a box", "doctor with a leaf", "tortoise who has come to see", "tea urn", "scoreboard with one minute on it", "bunting", "thrush who is not allowed in", "cloud that is winning")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Caps", "membrane": "Snails", "cytoplasm": ("Rally", "clumps"), "sky": "Ithoughtitwasfifty"}
FLORA = [
    {"species": "Cabbage", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Strawberry", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Helix", "element": "Mass", "count": 2},
    {"species": "Lycosa", "element": "Time", "count": 3},
    {"species": "Bipalium", "element": "Charge", "count": 3},
    {"species": "Musca", "element": "Space", "count": 3},
]
HIVES = []
