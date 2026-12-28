"""The top of a church tower in Krakow, at any hour that you like."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "trumpeter"
SEED = 5353
NAME = "He Always Stops in the Middle of the"
DESCRIPTION = "Every hour, all day and all night, somebody opens a window at the top of the taller tower and plays a tune on a trumpet. Then he shuts it, and opens the next one, and plays it again, until he has done all four sides. It is not a long tune. He has never got to the end of it, because it stops in the middle of a note. There is an old story about why, and it has got an arrow in it. People who have looked into it think that the old story is not very old. He is a fireman, and he has two hundred and some steps to come down, and he waves if you wave. It is on the wireless at noon. The core is the note that it stops in the middle of. It has been wondering what comes next for some hundreds of years."
ORIGIN = {
    "maker": "somebody on watch at the top of a tower",
    "today": "play it until you get to the bit where you stop",
    "needs": "a tall brick tower with a crown round its spire and a shorter one beside it, a trumpeter leaning out of the top window, five gold lines that come out of the trumpet and go all the way round with notes sitting on them, and that stop short, a very big note with half of it missing, stairs inside the tower with another fireman coming up them, a square with flower stalls, pigeons, a man selling rings of bread, a carriage with a white horse, a long hall with arches, people looking up and one of them waving, somebody looking at a watch, a wireless on a sill, and a dog who sings the rest",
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
SQUARE = -800.0
A, B = np.array([600.0, 0.0, 90.0]), np.array([-640.0, 0.0, -40.0])


def tower(w, c, y0, y1, R, lit):
    """Eight brick sides, with a tall pointed window in every other storey."""
    n = int((y1 - y0) / 42); w.part = "brick tower"
    for k in range(n):
        y = y0 + 42 * (k + 0.5)
        for q in range(8):
            a = math.pi / 8 + math.pi / 4 * q; g = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); p = c + g * R + UP * y; wide = R * 0.82
            if k % 5 in (2, 3) and q % 2 == 0:
                for e in (-1, 1):
                    w.plate(p + t * wide * 0.36 * e, g, UP, (wide * 0.26, 17, 39), RUBY)
                if k % 5 == 3:
                    w.plate(p + UP * 14 + g * 3, g, t, (12, 15, wide * 0.4), W.BLUE)
                continue
            w.plate(p, g, t, (39, 17, wide * 0.97), W.BLUE if (k + q) % 3 else RUBY)
        if k % 5 == 4:
            w.ring(c + UP * (y + 21), UP, R + 12, 24, 9, 24, W.BLUE)


def spire(w, c, y, R, H, crown):
    w.part = "spire"
    for k in range(int(H / 34)):
        r = R * (1 - k * 34 / H) ** 1.15 + 3; w.ring(c + UP * (y + 17 + 34 * k), UP, r, 32, 9, max(5, int(math.tau * r / 40)), JADE)
    if crown:
        w.part = "crown round the spire"; h = y + H * 0.40; w.ring(c + UP * h, UP, R * 0.74, 18, 10, 20, GOLD)
        for q in range(10):
            a = math.tau * q / 10; p = c + on_(a, h + 28, R * 0.76); w.plate(p, on_(a, 0, 1), UP, (12, 8, 38), GOLD); w.plate(p + UP * 26, UP, on_(a, 0, 1), (13, 13, 13), RUBY)
        w.part = "small spire"
        for q in range(8):
            a = math.tau * q / 8; p = c + on_(a, y, R * 0.98)
            for k in range(4):
                w.ring(p + UP * (15 + 27 * k), UP, 17 - 4 * k, 26, 6, 6, JADE)
    w.part = "gold ball on the spire"; w.plate(c + UP * (y + H + 12), UP, X, (22, 22, 22), GOLD); w.plate(c + UP * (y + H + 38), Z, UP, (6, 6, 34), GOLD)


def horn(w):
    p = A + np.array([0.0, 395, 0]); f = W.unit(np.array([-0.35, 0.12, 1.0])); w.part = "trumpeter"; b = p + np.array([-10.0, -60, 96]); folk(w, b, f, JADE, 1.05, GOLD, ((0.9, 0.55), (0.9, 0.5)), W.BLUE); w.plate(b + UP * 146, UP, f, (34, 14, 38), RUBY); w.part = "trumpet"; s = b + UP * 118 + f * 26; w.rod([s, s + f * 60, s + f * 112], 9, 9, 36, GOLD, normal=UP); w.rod([s + f * 26 - UP * 16, s + f * 58 - UP * 16, s + f * 92 - UP * 16], 8, 8, 34, GOLD, normal=UP)
    for k, r in enumerate((9, 14, 22, 34)):
        w.ring(s + f * (118 + 14 * k), f, r, 15, 5, 10, GOLD)
    return s + f * 178


def way(t, m):
    """Where the five lines go, from the trumpet once round and in to the big note."""
    a = 0.52 + 5.75 * t; r = 760 - 90 * t; y = 470 - 610 * t + 70 * math.sin(3.4 * math.pi * t) + (m - 2) * 27
    return on_(a, y, math.sqrt(max(560.0 ** 2, r * r + 470 ** 2 * (0.6 - 0.5 * t) - y * y * 0.55)))


def tune(w, s):
    r = np.random.default_rng(12); w.part = "line of the tune"; n = 86
    for m in range(5):
        end = 0.93 + 0.012 * ((m * 3) % 5)
        for q in range(n):
            t, u = q / n * end, (q + 0.93) / n * end; p, z = way(t, m), way(u, m)
            if q < 5:
                p, z = s + (p - s) * (q / 5) ** 0.7, s + (z - s) * min(1, (q + 0.93) / 5) ** 0.7
            w.plate((p + z) / 2, W.unit((p + z) / 2 * np.array([1, 0.2, 1])), W.unit(z - p), (6, 6, np.linalg.norm(z - p)), GOLD)
    w.part = "note"
    for q in range(34):
        t = 0.09 + 0.83 * q / 34; m = (0, 2, 4, 2, 0, 1, 3, 4, 3, 1, 2, 0)[q % 12]; p, z = way(t, m), way(t + 0.01, m); g = W.unit(z - p); o = W.unit(p * np.array([1, 0.2, 1])); u = W.unit(np.cross(o, g)); u = u if u[1] > 0 else -u; T = (JADE, RUBY, JADE)[q % 3]
        w.plate(p + o * 10, o, W.unit(g + u * 0.35), (27, 13, 38), T); w.plate(p + o * 10 + u * 46 - g * 16, o, u, (7, 7, 84), T)
        if q % 3 == 1:
            w.plate(p + o * 10 + u * 78 - g * 30, o, W.unit(g + u * 0.7), (13, 7, 34), T)


def big_note(w):
    """A round note whose far side has not been played yet: it goes to pieces to the right."""
    r = np.random.default_rng(9); w.part = "big note"; N = 620; ax = W.unit(np.array([0.93, 0.36, 0.1]))
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); h = float(d @ ax)
        if h > -0.12:
            w.plate(d * 486, d, W.unit(np.cross(d, ax) + 0.001), (54, 13, 54), JADE if h < 0.02 else W.BLUE)
        elif h > -0.42 and r.random() < 0.55:
            k = -h - 0.12; w.part = "bit of the note that was never played"; w.plate(d * (500 + 330 * k), W.unit(d + r.normal(0, 1.2 * k + 0.05, 3)), W.unit(np.cross(d, ax) + r.normal(0, k, 3)), (44, 12, 44 - 50 * k), RUBY); w.part = "big note"
    w.part = "face of the big note"
    for e in (-1, 1):
        d = W.unit(np.array([0.33 + 0.21 * e, 0.20, 1.0])); w.ring(d * 506, d, 34, 24, 9, 11, GOLD); d = W.unit(np.array([0.33 + 0.21 * e - 0.03, 0.225, 1.0])); w.plate(d * 508, d, UP, (28, 9, 32), RUBY)
    d = W.unit(np.array([0.33, -0.05, 1.0])); w.ring(d * 504, d, 24, 17, 8, 9, RUBY)


def square(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 760 and min(math.hypot(x - c[0], z - c[2]) for c in (A, B)) > 130:
                w.part = "square"; w.plate(np.array([x, SQUARE - 10, z]), UP, X, (70, 13, 70), W.BLUE if (i + 2 * j) % 5 else JADE)
    y = SQUARE; w.part = "hall with arches"
    for q in range(9):
        x = 96.0 * (q - 4); z = -330.0
        for h in (32, 90):
            w.plate(np.array([x - 48, y + h, z]), Z, UP, (24, 40, 54), W.BLUE)
        for k in range(5):
            a = math.pi * (k + 0.5) / 5; w.plate(np.array([x + 36 * math.cos(a), y + 116 + 36 * math.sin(a), z]), np.array([math.cos(a), math.sin(a), 0]), Z, (24, 11, 42), GOLD)
        w.plate(np.array([x, y + 176, z]), Z, X, (30, 40, 92), W.BLUE); w.plate(np.array([x, y + 210, z]), Z, UP, (34, 14, 30), RUBY)
    w.part = "flower stall"
    for x, z, k in ((250.0, 600.0, 0), (-330.0, 560.0, 1), (430.0, 480.0, 2)):
        c = np.array([x, y, z])
        for e in (-1, 1):
            w.plate(c + X * 62 * e + UP * 72, Z, UP, (7, 7, 142), W.BLUE)
        for q in range(5):
            w.plate(c + UP * 148 + X * 28 * (q - 2) + Z * 8, W.unit(UP + Z * 0.5), W.unit(Z - UP * 0.5), (26, 7, 88), RUBY if q % 2 else W.BLUE)
        w.plate(c + UP * 36 + Z * 26, UP, X, (44, 9, 128), JADE); folk(w, c - Z * 22, Z, (GOLD, JADE, RUBY)[k], 0.85, GOLD, ((0.5, 0.2), (0.5, 0.2)), W.BLUE); w.part = "flower"
        for q in range(12):
            p = c + UP * (54 + 9 * (q % 2)) + X * (10.5 * q - 58) + Z * (26 + 11 * (q % 3 - 1)); w.plate(p, UP, X, (13, 9, 13), (RUBY, GOLD, JADE)[(q + k) % 3])
        w.part = "flower stall"
    w.part = "man selling rings of bread"; c = np.array([-110.0, y, 640.0]); folk(w, c, W.unit(Z + X * 0.3), W.BLUE, 0.95, GOLD, ((0.3, 0.9), (0.4, 0.0)), RUBY); w.plate(c + UP * 56 + Z * 44, UP, X, (40, 7, 88), W.BLUE)
    for q in range(8):
        w.ring(c + UP * 70 + Z * (38 + 15 * (q % 2)) + X * (20 * (q // 2) - 30), UP, 8, 9, 6, 7, GOLD)
    w.part = "white horse"; c = np.array([-470.0, y, 430.0]); g = W.unit(np.array([0.75, 0, 0.65])); s = np.cross(UP, g); w.plate(c + UP * 78, UP, g, (38, 42, 98), W.BLUE); w.plate(c + UP * 118 + g * 56, s, W.unit(UP + g * 0.7), (30, 24, 64), W.BLUE); w.plate(c + UP * 142 + g * 88, UP, g, (22, 24, 46), W.BLUE); w.plate(c + UP * 164 + g * 70, s, UP, (9, 9, 34), RUBY); w.plate(c + UP * 74 - g * 60, g, UP, (12, 9, 56), GOLD)
    for e in (-1, 1):
        for k in (-1, 1):
            w.plate(c + s * 12 * e + g * 38 * k + UP * 28, g, UP, (12, 12, 56), W.BLUE)
    w.part = "carriage"; c = c - g * 165; w.plate(c + UP * 66, UP, g, (66, 34, 110), JADE); w.plate(c + UP * 112 - g * 40, W.unit(g + UP * 0.6), UP, (70, 8, 70), RUBY)
    for e in (-1, 1):
        for k in (-1, 1):
            w.ring(c + s * 42 * e + g * 44 * k + UP * 30, s, 27, 14, 7, 11, GOLD)
    w.rod([c + g * 60 + UP * 60, c + g * 90 + UP * 66, c + g * 118 + UP * 72], 7, 7, 30, GOLD, normal=UP); w.part = "somebody looking up"
    for q in range(9):
        a = 1.12 + 0.12 * q; c = on_(a, y, 520 + 70 * (q % 2)); folk(w, c, W.unit(np.array([0.7, 0, -0.5 if q % 2 else 0.4])), (JADE, RUBY, GOLD)[q % 3], 0.72 if q % 4 else 0.5, GOLD, ((0.4, 1.0) if q in (3, 7) else (0.2, -0.3), (0.2, -0.2)), W.BLUE)
    w.part = "somebody looking at a watch"; c = np.array([120.0, y, 690.0]); folk(w, c, Z, RUBY, 0.9, GOLD, ((0.8, 0.5), (0.1, -0.3)), W.BLUE); w.ring(c + UP * 104 + Z * 46 - X * 14, Z, 12, 9, 6, 8, GOLD); w.part = "dog who sings the rest"; c = np.array([20.0, y, 720.0]); w.plate(c + UP * 26, UP, X, (24, 22, 46), GOLD); w.plate(c + UP * 34 - X * 22, X, UP, (24, 9, 30), GOLD); w.plate(c + UP * 58 - X * 30, W.unit(UP + X * 0.6), W.unit(UP - X * 0.6), (18, 16, 34), GOLD)
    for k in range(3):
        w.plate(c + UP * (92 + 26 * k) - X * (50 + 14 * k), Z, X, (12, 7, 17), JADE); w.plate(c + UP * (108 + 26 * k) - X * (43 + 14 * k), Z, UP, (4, 5, 28), JADE)
    w.part = "pigeon"
    for q in range(26):
        up = q > 13; a = 1.0 + 1.2 * ((q * 0.618) % 1); c = on_(a, y + 12 + (60 + 26 * (q % 7) if up else 0), 560 + 190 * ((q * 0.37) % 1)); d = on_(2.4 * q, 0, 1); w.plate(c, UP, d, (12, 11, 26), W.BLUE); w.plate(c + UP * 9 + d * 13, UP, d, (9, 9, 10), JADE)
        for e in (-1, 1):
            if up:
                w.plate(c + np.cross(UP, d) * 18 * e + UP * 6, W.unit(UP - 0.5 * e * np.cross(UP, d)), np.cross(UP, d), (15, 4, 26), W.BLUE)


def inside(w):
    w.part = "stair in the tower"
    for q in range(48):
        a = 0.42 * q; w.plate(A + on_(a, -760 + 23 * q, 66), UP, on_(a, 0, 1), (30, 9, 62), GOLD if q % 6 == 0 else W.BLUE)
    w.part = "fireman coming up"; a = 0.42 * 21; folk(w, A + on_(a, -760 + 23 * 21 + 5, 66), on_(a + 1.57, 0, 1), JADE, 0.6, GOLD, ((0.5, 0.2), (0.1, -0.2)), W.BLUE); w.part = "wireless on a sill"; c = B + np.array([60.0, 60, 150]); w.plate(c, Z, X, (46, 26, 70), GOLD); w.ring(c + Z * 16 - X * 14, Z, 13, 10, 5, 8, RUBY); w.plate(c + UP * 50 + X * 28, Z, UP, (4, 4, 56), W.BLUE); w.plate(c - UP * 30, UP, X, (44, 9, 94), W.BLUE)


def build(w):
    big_note(w)
    tower(w, A, SQUARE, 330, 124, True); tower(w, A, 498, 545, 124, True); spire(w, A, 545, 118, 300, True)
    w.part = "post by the window"
    for q in range(8):
        a = math.pi / 4 * q
        if q != 2:
            w.plate(A + on_(a, 414, 128), on_(a, 0, 1), UP, (18, 16, 164), RUBY)
    tower(w, B, SQUARE, 120, 118, False); spire(w, B, 120, 118, 230, False)
    tune(w, horn(w))
    inside(w)
    square(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brick tower", "spire", "crown round the spire", "small spire", "gold ball on the spire", "trumpeter", "trumpet", "line of the tune", "note", "big note", "bit of the note that was never played", "face of the big note", "square", "hall with arches", "flower stall", "flower", "man selling rings of bread", "white horse", "carriage", "somebody looking up", "somebody looking at a watch", "dog who sings the rest", "pigeon", "stair in the tower", "fireman coming up", "wireless on a sill", "post by the window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Ranuptheclock", "cytoplasm": ("Tenpastten", "streams"), "sky": "Chapel"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [
    {"species": "Cygnus", "element": "Mass", "count": 2},
    {"species": "Stag", "element": "Time", "count": 4},
    {"species": "Drongo", "element": "Charge", "count": 3},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
