"""A very big field in Nevada with nothing in it but snow and cows, in January 1949."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "haydrop"
SEED = 5361
NAME = "It Had Never Come from Up There Before"
DESCRIPTION = "It snowed, and then it went on snowing, and the wind got up. The roads went, and then the fences went, and there were a great many cows and sheep out there who could not get to the hay, and the hay could not get to them. So the air force took the hay up in aeroplanes. They had big ones with a door at the back. A farmer went in the front of each one to say which cows were his. When they were low enough over the right ones, the men in the back pushed, and it all came out, bale after bale, and burst when it landed, which saved undoing the string. The first time, the cows ran. After that they knew the noise, and they would hear an engine a long way off, and stand still, and look up. The core is one of them. She has got some on her face, and she is waiting for more."
ORIGIN = {
    "maker": "a farmer, and somebody with an aeroplane",
    "today": "if they cannot come to dinner, throw it to them",
    "needs": "a very big cow with snow on her head and hay in her mouth looking up, three fat aeroplanes with twin tails and open doors, bales of hay falling out and some that have burst, deep snow in waves, the tops of fence posts, cows up to their middles, sheep in a ring, a farmhouse with only its roof and chimney out and a man coming out of the upstairs window, a train that is stuck with its smoke going, telegraph poles that are knee high, a man on skis, a hare, a dog who can only be seen by its tail, a windmill, a pilot with a farmer pointing beside him, a calf with a bale on its head, and a cow who has not been told",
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
SNOW = -720.0


def on(x, y, h=12):
    r = min(0.95, math.hypot(x, y) / 500); d = W.unit(np.array([x, y, 500 * math.sqrt(1 - r * r)])); return d * (490 + h), d


def cow(w):
    N = 760; w.part = "very big cow"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v > 0.80:
            continue
        blaze = d[2] > 0.3 and abs(d[0]) < 0.13 + 0.16 * max(0, -d[1]); w.plate(d * 484, d, W.unit(np.cross(d, X) + 0.001), (49, 13, 54), W.BLUE if blaze or (abs(d[0]) > 0.45 and math.sin(5 * d[1] + 3 * d[2]) > 0.55) else RUBY)
    w.part = "snow on her head"
    for k in range(4):
        w.ring(UP * (412 + 34 * k), UP, 296 - 62 * k, 62, 26, 34 - 7 * k, W.BLUE)
    w.plate(UP * 526, UP, X, (92, 24, 92), W.BLUE); w.part = "eye of the cow"
    for e in (-1, 1):
        c, d = on(205 * e, 150); w.ring(c, d, 50, 20, 11, 16, W.BLUE); c, d = on(205 * e, 164, 14); w.plate(c, d, X, (58, 12, 62), JADE); c, d = on(205 * e + 10, 186, 24); w.plate(c, d, X, (17, 8, 17), W.BLUE)
        for k in range(5):
            c, d = on(205 * e + 27 * (k - 2), 226 - 7 * (k - 2) ** 2, 22); w.plate(c + UP * 16, d, W.unit(UP + X * 0.22 * (k - 2)), (9, 8, 42), GOLD)
    w.part = "muzzle"; c0 = np.array([0.0, -210, 520.0]); f = W.unit(np.array([0, 0.12, 1.0]))
    for i in range(92):
        v = 1 - 2 * (i + 0.5) / 92; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c0 + d * np.array([205, 128, 84])
        if np.linalg.norm(p) > 505:
            w.plate(p, W.unit(d / np.array([205, 128, 84])), W.unit(np.cross(d, UP) + 0.01 * X), (42, 14, 50), GOLD if d[1] > -0.35 else W.BLUE)
    w.part = "nostril"
    for e in (-1, 1):
        w.ring(np.array([92.0 * e, -160, 598]), W.unit(np.array([0.35 * e, 0.3, 1])), 27, 17, 13, 10, RUBY)
    w.part = "hay in her mouth"; r = np.random.default_rng(49)
    for q in range(34):
        x = -190 + 11.5 * q; p = np.array([x, -262 + r.uniform(-14, 14), 590 - abs(x) * 0.28]); g = W.unit(np.array([x / 170 + r.normal(0, 0.3), r.uniform(-0.8, 0.3), 0.8])); w.plate(p + g * 34, W.unit(np.cross(g, X) + 0.01 * UP), g, (6, 5, r.uniform(56, 96)), GOLD if q % 4 else JADE)
    w.part = "ear of the cow"
    for e in (-1, 1):
        g = W.unit(np.array([e, -0.10, 0.12])); b = np.array([455.0 * e, 230, 60])
        for k in range(6):
            w.plate(b + g * (32 + 34 * k), W.unit(Z + UP * 0.45), g, ((74, 104, 112, 98, 72, 36)[k], 17, 33), RUBY); w.plate(b + g * (32 + 34 * k) + W.unit(Z + UP * 0.45) * 15, W.unit(Z + UP * 0.45), g, ((74, 104, 112, 98, 72, 36)[k] * 0.5, 9, 32), GOLD if k < 5 else RUBY)
    w.part = "horn"
    for e in (-1, 1):
        w.rod([np.array([300.0 * e, 400, 60]), np.array([400.0 * e, 480, 70]), np.array([440.0 * e, 580, 90]), np.array([420.0 * e, 660, 110])], 44, 44, 42, W.BLUE, normal=Z, taper=lambda t: 1 - 0.75 * t)


def bale(w, c, g, u, k=1.0):
    w.part = "bale of hay"; s = np.cross(g, u)
    for x, L, T in ((-31, 20, GOLD), (-18, 5, RUBY), (0, 29, GOLD), (18, 5, RUBY), (31, 20, GOLD)):
        w.plate(c + g * x * k, u, g, (40 * k, 34 * k, L * k), T)


def aeroplane(w, c, g, T, open_door, folk_in=False):
    s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "aeroplane"
    for k in range(7):
        r = (40, 56, 60, 60, 60, 56, 44)[k]; w.ring(c + g * (120 - 40 * k), g, r, 38, 10, 14, T if k % 3 else W.BLUE)
    w.plate(c + g * 146, g, UP, (54, 14, 54), W.BLUE); w.plate(c + g * 128 + u * 34, W.unit(g + u), s, (30, 9, 62), JADE)
    for e in (-1, 1):
        for k in range(5):
            w.plate(c + s * e * (82 + 46 * k) + u * (52 + 4 * k) + g * (18 - 5 * k), u, s, (92 - 11 * k, 13, 45), T if k % 2 else W.BLUE)
        b = c + s * 118 * e + u * 48; w.rod([b + g * 86, b - g * 60, b - g * 250], 30, 30, 62, T, normal=u); w.plate(b - g * 246 + u * 46, s, W.unit(u - g * 0.25), (62, 10, 96), GOLD); w.ring(b + g * 100, g, 46, 12, 7, 14, JADE); w.plate(b + g * 100, g, W.unit(u + s), (12, 7, 78), GOLD)
    w.plate(c - g * 200 + u * 52, u, s, (50, 10, 240), W.BLUE)
    if open_door:
        w.plate(c - g * 162 - u * 60, W.unit(u + g * 0.8), s, (64, 9, 84), RUBY); w.part = "man pushing"; w.plate(c - g * 118 - u * 8, g, u, (30, 22, 50), JADE); w.plate(c - g * 124 + u * 26, u, g, (20, 20, 20), GOLD)
    if folk_in:
        w.part = "pilot and a farmer"
        for e in (-1, 1):
            w.plate(c + g * 150 + s * 22 * e + u * 46, u, s, (17, 20, 17), GOLD)


def sky(w):
    r = np.random.default_rng(1949)
    for c, g, T, n in ((np.array([330.0, 640, 420]), W.unit(np.array([0.85, -0.05, 0.5])), RUBY, 9), (np.array([-540.0, 520, 330]), W.unit(np.array([0.8, 0.06, 0.55])), W.BLUE, 7), (np.array([-120.0, 760, -420]), W.unit(np.array([0.9, 0.05, 0.3])), JADE, 8)):
        aeroplane(w, c, g, T, True, True)
        for q in range(n):
            t = (q + 1) / n; p = c - g * (215 + 130 * t) - UP * (70 + 900 * t * t) + np.array([r.uniform(-20, 20), 0, r.uniform(-20, 20)])
            if np.linalg.norm(p) < 575 or p[1] < SNOW + 70 or np.linalg.norm(p) > 1110:
                continue
            a = W.unit(r.normal(0, 1, 3)); bale(w, p, a, W.unit(np.cross(a, r.normal(0, 1, 3))))
    w.part = "falling snow"
    for q in range(150):
        d = W.unit(r.normal(0, 1, 3)); p = d * r.uniform(640, 1070)
        if p[1] > -560 and not (abs(p[0]) < 360 and p[2] > 300 and p[1] < 380):
            w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (11, 5, 11), W.BLUE)


def high(x, z):
    return SNOW + 30 * math.sin(x / 120 + 0.8) * math.cos(z / 150) + 24 * math.sin((x + z) / 95)


def small(w, x, z, g, T, k=1.0, deep=26, up=0.3):
    """An animal with four legs that has gone in as far as deep."""
    s = np.cross(UP, g); c = np.array([x, high(x, z) - deep * k, z]); w.plate(c + UP * 52 * k, UP, g, (40 * k, 42 * k, 92 * k), T); w.plate(c + UP * 76 * k + g * 54 * k, s, W.unit(g + UP * up), (28 * k, 26 * k, 44 * k), T); w.plate(c + UP * (80 + 30 * up) * k + g * 78 * k, s, W.unit(g + UP * up), (17 * k, 20 * k, 14 * k), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 94 * k + g * 42 * k + s * 20 * e * k, UP, s, (9 * k, 6, 20 * k), T)
        for j in (-1, 1):
            w.plate(c + s * 13 * e * k + g * 32 * j * k + UP * 15 * k, g, UP, (11 * k, 11 * k, 32 * k), T)


def field(w):
    r = np.random.default_rng(8); w.part = "deep snow"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 850:
                h = high(x, z); n = W.unit(np.array([high(x - 9, z) - high(x + 9, z), 18, high(x, z - 9) - high(x, z + 9)])); w.plate(np.array([x, h - 10, z]), n, X, (72, 16, 72), W.BLUE if (i * 2 + j) % 7 else JADE)
    w.part = "cow up to her middle"
    for q, (x, z) in enumerate(((330.0, 560.0), (440.0, 470.0), (-230.0, 650.0), (-420.0, 540.0), (-330.0, 700.0), (560.0, 330.0), (90.0, 720.0), (-640.0, 250.0), (640.0, -100.0), (-600.0, -260.0))):
        small(w, x, z, W.unit(np.array([math.cos(2.2 * q), 0, math.sin(2.2 * q) + 0.5])), (RUBY, W.BLUE, GOLD)[q % 3], 1.0, 30, 0.9 if q != 4 else -0.7)
    w.part = "calf with a bale on its head"; small(w, 215.0, 660.0, W.unit(np.array([-0.7, 0, 0.7])), RUBY, 0.7, 12, 0.2); c = np.array([215.0, high(215, 660) + 78, 660.0]) + W.unit(np.array([-0.7, 0, 0.7])) * 28; bale(w, c, X, UP, 0.8); w.part = "burst bale"
    for x, z in ((20.0, 620.0), (-130.0, 720.0), (400.0, 640.0), (-520.0, 420.0)):
        for q in range(13):
            a = 2.4 * q; w.plate(np.array([x, high(x, z) + 7 + 7 * (q % 3), z]) + on_(a, 0, 9 + 4.2 * q), W.unit(on_(a, 1.6, 1)), on_(a + r.normal(0, 0.7), 0.2, 1), (8, 6, 44), GOLD)
    w.part = "sheep"
    for q in range(11):
        a = math.tau * q / 11; x, z = -480 + 74 * math.cos(a), 120 + 74 * math.sin(a); h = high(x, z); w.plate(np.array([x, h + 20, z]), UP, on_(a, 0, 1), (30, 28, 42), W.BLUE); w.plate(np.array([x, h + 34, z]) - on_(a, 0, 26), UP, on_(a, 0, 1), (14, 16, 18), RUBY)
    w.part = "top of a fence post"
    for q in range(20):
        x = 700 - 74 * q; z = 420 + 60 * math.sin(q * 0.4) - 0.25 * abs(x)
        if math.hypot(x, z) < 800 and (q < 7 or q > 12):
            w.plate(np.array([x, high(x, z) + 14, z]), Z, UP, (12, 12, 36), RUBY); w.plate(np.array([x, high(x, z) + 34, z]), UP, X, (17, 8, 17), W.BLUE)
    w.part = "farmhouse roof"; c = np.array([-560.0, SNOW + 24, 380.0]) + np.array([-70.0, 0, -40]); f = W.unit(np.array([0.6, 0, 0.8])); s = np.cross(UP, f)
    for e in (-1, 1):
        for k in range(3):
            w.plate(c + f * (22 + 34 * k) * e + UP * (112 - 30 * k), W.unit(UP + f * 0.9 * e), s, (42, 12, 170), RUBY if k else W.BLUE)
    w.plate(c + s * 52 + UP * 142, f, UP, (26, 26, 66), GOLD); w.part = "smoke"
    for k in range(4):
        w.ring(c + s * (52 + 12 * k) + UP * (196 + 34 * k), UP, 13 + 6 * k, 17, 11, 8, W.BLUE)
    w.part = "man coming out of the upstairs window"; p = c + f * 88 + UP * 58; w.plate(p + UP * 8, W.unit(f + UP * 0.2), s, (62, 9, 56), JADE); w.plate(p + f * 26, W.unit(UP + f * 0.4), f, (30, 22, 50), GOLD); w.plate(p + f * 58 + UP * 9, UP, f, (21, 21, 21), GOLD); w.part = "train that is stuck"
    for q in range(5):
        a = 3.85 + 0.155 * q; c = on_(a, SNOW + 52, 735); g = on_(a - 1.57, 0, 1); w.plate(c, UP, g, (62, 66, 104), (JADE, GOLD, W.BLUE)[q % 3]); w.plate(c + UP * 42, UP, g, (72, 18, 108), W.BLUE)
    a = 3.68; c = on_(a, SNOW + 56, 735); g = on_(a - 1.57, 0, 1)
    for k in range(3):
        w.ring(c + g * (32 * k - 26), g, 34, 30, 10, 12, JADE)
    w.ring(c + UP * 60 + g * 24, UP, 14, 40, 8, 8, GOLD)
    for k in range(5):
        w.ring(c + UP * (108 + 34 * k) - g * 17 * k, UP, 17 + 8 * k, 19, 13, 9, W.BLUE)
    w.part = "telegraph pole that is knee high"
    for q in range(6):
        b = on_(4.7 + 0.24 * q, SNOW, 760); w.plate(b + UP * 38, Z, UP, (13, 13, 82), GOLD); w.plate(b + UP * 66, Z, W.unit(np.cross(UP, b)), (10, 10, 66), GOLD)
    w.part = "windmill"; b = np.array([620.0, SNOW, 260.0])
    for q in range(4):
        a = math.pi / 4 + math.pi / 2 * q; w.rod([b + on_(a, 0, 52), b + on_(a, 120, 30), b + on_(a, 250, 10)], 9, 9, 64, W.BLUE, normal=Z)
    h = b + UP * 266 + Z * 20
    for q in range(12):
        a = math.tau * q / 12; g = np.array([math.cos(a), math.sin(a), 0]); w.plate(h + g * 42, W.unit(Z + 0.5 * np.array([-g[1], g[0], 0])), g, (18, 5, 50), JADE if q % 2 else W.BLUE)
    w.plate(h, Z, X, (17, 17, 17), GOLD); w.plate(b + UP * 266 - Z * 46, X, Z, (32, 6, 56), RUBY); w.part = "man on skis"; c = np.array([-60.0, high(-60, 560) + 10, 560.0]); g = W.unit(np.array([1.0, 0, 0.25])); s = np.cross(UP, g); folk(w, c, g, JADE, 1.0, GOLD, ((0.6, 0.2), (0.6, 0.2)), W.BLUE); w.part = "ski"
    for e in (-1, 1):
        w.plate(c + s * 13 * e - UP * 1, UP, g, (11, 5, 150), RUBY); w.plate(c + s * 13 * e + g * 82 + UP * 9, W.unit(UP - g * 0.7), g, (11, 5, 26), RUBY); w.rod([c + s * 34 * e + g * 34 + UP * 86, c + s * 38 * e + g * 14 + UP * 44, c + s * 42 * e - g * 10], 5, 5, 40, GOLD, normal=Z)
    w.part = "hare"; c = np.array([150.0, high(150, 760) + 6, 755.0]); w.plate(c + UP * 14, UP, X, (22, 24, 36), W.BLUE); w.plate(c + UP * 34 + X * 14, UP, X, (17, 17, 20), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 58 + X * 9 + Z * 6 * e, Z, W.unit(UP - X * 0.3), (8, 6, 34), W.BLUE)
    w.part = "tail of the dog"; c = np.array([-20.0, high(-20, 780), 775.0]); w.rod([c, c + UP * 26 + X * 5, c + UP * 50 + X * 20], 13, 13, 22, GOLD, normal=Z); w.ring(c + UP * 2, UP, 27, 9, 15, 11, W.BLUE)


def build(w):
    cow(w)
    sky(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "very big cow", "snow on her head", "eye of the cow", "muzzle", "nostril", "hay in her mouth", "ear of the cow", "horn", "bale of hay", "aeroplane", "man pushing", "pilot and a farmer", "falling snow", "deep snow", "cow up to her middle", "calf with a bale on its head", "burst bale", "sheep", "top of a fence post", "farmhouse roof", "smoke", "man coming out of the upstairs window", "train that is stuck", "telegraph pole that is knee high", "windmill", "man on skis", "ski", "hare", "tail of the dog")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scarecrow", "membrane": "Wagontrain", "cytoplasm": ("Sprig", "streams"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "QuakingGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "JoshuaTree", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Watusi", "element": "Mass", "count": 3},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "Oryx", "element": "Space", "count": 4},
]
HIVES = []
