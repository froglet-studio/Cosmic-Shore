"""A workshop in Nuremberg, in 1492, some time after the summer."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "oldestglobe"
SEED = 5344
NAME = "He Had Left a Bit of a Gap"
DESCRIPTION = "The town council wanted to know what the world looked like, and he had been to Portugal, so they asked him. They made a ball out of clay, and put linen all over it with paste, and cut it in half to get the clay out, and sewed it up again. Then a painter painted on everything that anybody knew. There were kings in tents, and elephants, and a place where the pepper came from, and a sea with a mermaid in it, and two thousand names, and a note about the people who have only got one foot. He called it the apple. If you turn it round, there is Europe, and Africa, and then a very big sea with some islands in it that a saint had found, and then there is Japan. And that is all. He thought that it was about right. He put on a few more ships, because it looked empty. They paid him twenty-four florins, and there was some wine. A man had set off in August to go across that very sea, and was due to run into Japan at any time. The core is the globe. It is the oldest one there is, and it was out of date by March."
ORIGIN = {
    "maker": "a town council that wanted to know",
    "today": "when you do not know then put a mermaid",
    "needs": "a great painted globe with coasts and mountains and kings in tents on it, a very wide sea in the middle with small islands, a mermaid, a sea serpent and too many ships, a brass ring round it on carved legs, a painter up a ladder with a brush, a merchant pointing at Portugal, men of the council in fur collars who are looking for Nuremberg, a boy grinding blue, pots of paint, half of the clay ball that it was made on, a table of maps, a jug of wine and some coins in a row, a cat asleep on a map, a stove with tiles, windows with round panes, a stuffed crocodile hanging up, a shelf of books and shells, and out of the window, very small and a long way off, three ships",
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
def on_map(lon, lat, r):
    """A place on the globe: lon goes to the reader's right, lat goes up, both in degrees; the front is 0, 0."""
    a, b = math.radians(lon), math.radians(lat); return np.array([-math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]) * r


LAND = (((38, 71), (48, 60), (40, 52), (33, 50), (38, 44), (30, 42), (31, 36), (40, 37), (60, 40), (75, 34), (110, 38), (120, 74), (70, 78)),
        ((26, 30), (18, 15), (24, 5), (44, 4), (48, -10), (52, -34), (62, -36), (78, -12), (86, 10), (74, 30), (50, 34), (34, 35)),
        ((110, 74), (110, 20), (120, 6), (130, 22), (142, -30), (152, -34), (150, 0), (164, 20), (180, 12), (180, 74)),
        ((-180, 74), (-180, 8), (-160, -20), (-146, -30), (-140, -4), (-122, 10), (-98, -26), (-88, -24), (-92, 4), (-76, 18), (-64, 30), (-58, 46), (-66, 60), (-60, 72), (-100, 78)),
        ((-38, 30), (-26, 28), (-24, 8), (-32, 4), (-40, 10)), ((-6, 8), (5, 9), (6, -2), (-4, -3)), ((-14, 40), (-4, 41), (-5, 35), (-13, 34)), ((24, 58), (31, 58), (32, 50), (26, 50)), ((-56, -10), (-44, -8), (-42, -20), (-54, -22)))


def inside(x, y, P):
    hit = False
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


def globe(w):
    n = 2000
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); lat = math.degrees(math.asin(y)); lon = math.degrees(math.atan2(-d[0], d[2])); land = any(inside(lon, lat, P) for P in LAND); w.part = "painted land" if land else "painted sea"; w.plate(d * (490 if land else 478), d, W.unit(np.cross(UP, d) + 0.001 * X), (24, 20 if land else 9, 28), GOLD if land else W.BLUE)
    w.part = "coast"
    for P in LAND:
        for a, b in zip(P, P[1:] + P[:1]):
            p, e = on_map(*a, 516), on_map(*b, 516); m = max(1, int(np.linalg.norm(e - p) / 52))
            for q in range(m):
                u, v = on_map(a[0] + (b[0] - a[0]) * q / m, a[1] + (b[1] - a[1]) * q / m, 516), on_map(a[0] + (b[0] - a[0]) * (q + 1) / m, a[1] + (b[1] - a[1]) * (q + 1) / m, 516)
                if abs(a[0]) == 180 and abs(b[0]) == 180:
                    continue
                w.plate((u + v) / 2, W.unit(u + v), W.unit(v - u), (13, 17, np.linalg.norm(v - u) * 0.94), RUBY)
    w.part = "king in a tent"
    for lon, lat in ((58, 16), (66, -14), (96, 52), (-110, 40), (-78, 44), (-140, 20), (-32, 18), (60, 54), (140, 40)):
        p = on_map(lon, lat, 526); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
        for e in (-1, 1):
            w.plate(p + s * 14 * e + u * 8, d, W.unit(u - s * 0.6 * e), (15, 15, 54), RUBY if e > 0 else W.BLUE)
        w.plate(p + d * 6 - u * 12, d, u, (13, 15, 22), JADE); w.plate(p + d * 6 + u * 42, d, u, (6, 8, 15), GOLD)
    w.part = "mountains on the globe"
    for lon, lat in ((40, 24), (49, 25), (58, 26), (-120, 50), (-112, 52), (-104, 50), (82, 60), (74, 60), (56, 43), (64, 44)):
        p = on_map(lon, lat, 526); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
        for e in (-1, 1):
            w.plate(p + s * 10 * e, d, W.unit(u - s * 0.7 * e), (8, 13, 34), JADE)
    w.part = "ship on the globe"
    for lon, lat, k in ((14, 27, 1.0), (-15, -14, 1.2), (12, -22, 0.9), (-18, 52, 1.0), (-52, 6, 0.8), (3, 58, 0.8), (-34, -36, 0.9)):
        p = on_map(lon, lat, 500); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
        for q in (-1, 0, 1):
            w.plate(p + s * 21 * q * k + u * (7 * abs(q) - 18) * k, d, W.unit(s + u * 0.4 * q), (17 * k, 18, 22 * k), RUBY)
        w.plate(p + u * 15 * k + d * 4, d, u, (38 * k, 13, 42 * k), JADE); w.plate(p + u * 46 * k, d, u, (6, 13, 17 * k), RUBY)
    w.part = "mermaid on the globe"; p = on_map(-14, 14, 502); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d); w.plate(p + u * 24, d, u, (22, 17, 34), GOLD); w.ring(p + u * 54, d, 14, 17, 10, 9, GOLD); w.plate(p + u * 58 + d * 6, d, u, (22, 9, 15), RUBY)
    for e in (-1, 1):
        w.plate(p + s * 24 * e + u * 30, d, W.unit(s * e + u * 0.9), (8, 13, 34), GOLD)
    for q in range(5):
        w.plate(p - u * (2 + 15 * q) + s * 7 * q * q * 0.5, d, W.unit(-u + s * 0.2 * q), (26 - 4 * q, 16, 16), JADE)
    for e in (-1, 1):
        w.plate(p - u * 76 + s * (58 + 17 * e), d, W.unit(s * e - u * 0.6), (13, 13, 32), JADE)
    w.part = "sea serpent on the globe"
    for q in range(4):
        p = on_map(-10 + 11 * q, -40, 500); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
        for i in range(5):
            a = math.pi * i / 4; w.plate(p - s * 24 * math.cos(a) + u * 26 * math.sin(a), d, W.unit(s * math.sin(a) + u * math.cos(a)), (13, 20, 19), JADE)
    p = on_map(36, -30, 502); d = W.unit(p); u = W.unit(UP - d * d[1]); s = np.cross(u, d); w.plate(p, d, s, (24, 22, 36), JADE); w.plate(p + s * 4 + u * 18, d, u, (8, 15, 17), RUBY)


def stand(w):
    w.part = "brass ring"; g = W.unit(np.array([0.36, 0.93, 0.0])); w.ring(np.zeros(3), Z, 556, 34, 26, 56, GOLD)
    w.part = "pole of the globe"
    for e in (-1, 1):
        for q in range(2):
            w.ring(g * (590 + 26 * q) * e, g, 26 - 9 * q, 24, 13, 9, RUBY)
    w.part = "carved leg"
    for q in range(3):
        a = 0.52 + math.tau * q / 3;
        for i in range(4):
            w.plate(on_(a, FL + (62, 40, 26, 14)[i], 470 + 34 * i), on_(a, 0, 1), UP, (40, 30, (96, 64, 40, 22)[i]), GOLD if i % 2 else RUBY)


def shop(w):
    r = np.random.default_rng(73)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i, 78.0 * j
            if math.hypot(x, z) < 870:
                w.part = "board of the floor"; w.plate(np.array([x, FL - 12, z]), UP, Z, (73, 14, 76), W.BLUE if (i * 3 + j // 2) % 5 else JADE)
    w.part = "beam in the wall"; n = 24
    for i in range(n):
        a = math.tau * i / n; o = on_(a, 0, 1); t = on_(a + 1.57, 0, 1); wide = math.tau * 965 / n
        if math.sin(a) > 0.76:
            continue
        for y in range(6):
            w.part = "beam in the wall"; w.plate(on_(a - math.pi / n, FL + 52 + 100 * y, 965), o, UP, (30, 30, 96), RUBY)
            if y in (2, 5):
                w.plate(on_(a, FL + 4 + 100 * y, 965), UP, t, (30, 30, wide * 0.86), RUBY)
            if (i in (2, 3, 9, 10)) and 1 < y < 5:
                continue
            w.part = "plaster"; w.plate(on_(a, FL + 52 + 100 * y, 975), o, UP, (wide * 0.82, 13, 82), W.BLUE)
    w.part = "window with round panes"
    for a0 in (math.tau * 2.5 / n, math.tau * 9.5 / n):
        for i in range(-3, 4):
            for y in range(5):
                a = a0 + 0.066 * i; w.ring(on_(a, FL + 226 + 62 * y, 968), on_(a, 0, 1), 26, 9, 8, 10, JADE if (i + y) % 3 else GOLD)
    w.part = "ship a long way off"
    for q in range(3):
        a = math.tau * 9.5 / n + 0.10 * (q - 1); c = on_(a, FL + 330 + 16 * (q % 2), 1010); t = on_(a + 1.57, 0, 1); o = on_(a, 0, 1); w.plate(c, o, t, (13, 9, 36), RUBY); w.plate(c + UP * 22, o, UP, (26, 7, 26), W.BLUE)
    w.part = "stove with tiles"; b = on_(3.45, FL, 850); f = -on_(3.45, 0, 1); s = np.cross(UP, f)
    for y in range(7):
        for i in range(-1, 2):
            w.plate(b + UP * (34 + 58 * y) + s * 58 * i * (1 if y < 4 else 0.62), f, UP, (54 if y < 4 else 34, 40, 54), JADE if (y + i) % 2 else W.BLUE)
    w.part = "shelf of books and shells"
    for a in (2.05, 5.9):
        c = on_(a, -330, 880); o = -on_(a, 0, 1); t = np.cross(UP, o); w.plate(c, UP, t, (60, 11, 250), GOLD); x = -112.0
        while x < 100:
            b = r.uniform(17, 28); h = r.uniform(50, 78); w.plate(c + UP * (8 + h / 2) + t * (x + b / 2), t, UP, (46, b * 0.9, h), (RUBY, JADE, W.BLUE, GOLD)[int(r.integers(4))]); x += b + (0 if r.random() < 0.8 else 26)
    w.part = "stuffed crocodile"; g = W.unit(np.array([0.9, 0.05, 0.42])); s = W.unit(np.cross(UP, g)); c = np.array([560.0, 330.0, 560.0])
    for q in range(9):
        w.plate(c + g * (-150 + 34 * q), UP, g, ((12, 20, 30, 42, 50, 50, 42, 30, 30)[q], (10, 16, 22, 28, 32, 32, 26, 22, 20)[q], 32), JADE); w.plate(c + g * (-150 + 34 * q) + UP * 24, s, UP, (18, 6, 16), RUBY) if 1 < q < 7 else None
    w.plate(c + g * 166 + UP * 8, UP, g, (26, 10, 54), JADE); w.plate(c + g * 162 - UP * 14, UP, W.unit(g - UP * 0.25), (24, 8, 48), JADE)
    for x in (-40, 60):
        for e in (-1, 1):
            w.plate(c + g * x + s * 36 * e - UP * 14, UP, W.unit(s * e - UP * 0.6), (15, 10, 34), JADE)
        w.rod([c + g * x + UP * 22, c + g * x + UP * 120, c + g * x + UP * 230], 5, 5, 60, W.BLUE, normal=Z)


def everybody(w):
    w.part = "ladder"; p, t = np.array([-420.0, FL + 4, 640.0]), np.array([-500.0, 40.0, 470.0]); s = W.unit(np.array([0.8, 0, 0.6]))
    for e in (-1, 1):
        w.rod([p + s * 34 * e, (p + t) / 2 + s * 32 * e, t + s * 30 * e], 12, 12, 70, GOLD, normal=Z)
    for q in range(9):
        w.plate(p + (t - p) * (q + 0.7) / 9.6, Z, s, (10, 10, 56), GOLD)
    w.part = "painter"; c = np.array([-560.0, -60.0, 440.0]); f = W.unit(np.array([0.95, 0, 0.1])); folk(w, c, f, JADE, 1.3, GOLD, ((1.1, 0.5), (0.4, -0.3)), RUBY); w.plate(c + UP * 192, W.unit(UP + X * 0.3), f, (54, 14, 50), RUBY); w.rod([c + f * 66 + UP * 126, c + f * 84 + UP * 140, c + f * 104 + UP * 154], 6, 6, 24, W.BLUE, normal=Z)
    w.part = "merchant pointing at Portugal"; c = np.array([-250.0, FL + 4, 750.0]); f = W.unit(np.array([0.3, 0, -0.95])); folk(w, c, f, RUBY, 1.45, GOLD, ((1.2, 1.1), (0.2, -0.2)), W.BLUE); w.plate(c + UP * 212, UP, f, (76, 14, 76), RUBY); w.plate(c + UP * 226, UP, f, (44, 22, 44), RUBY); w.plate(c + UP * 34, f, UP, (76, 54, 60), RUBY)
    w.part = "man of the council"
    for q, (x, z, T) in enumerate(((210.0, 740.0, W.BLUE), (330.0, 700.0, RUBY), (450.0, 640.0, JADE), (280.0, 830.0, JADE))):
        c = np.array([x, FL + 4, z]); f = W.unit(np.array([-x, 0, -z * 0.8])); k = 1.2 + 0.07 * (q % 3); folk(w, c, f, T, k, GOLD, ((0.4, 0.9 if q == 1 else 0.3), (0.3, 0.2)), T); w.ring(c + UP * 118 * k, UP, 32 * k, 13, 17, 12, GOLD); w.ring(c + UP * 150 * k, UP, 24 * k, 17, 15, 10, RUBY if T != RUBY else W.BLUE); w.plate(c + UP * 32 * k, f, UP, (54 * k, 44, 58 * k), T)
    w.part = "boy grinding blue"; c = np.array([60.0, FL + 4, 850.0]); f = W.unit(np.array([-0.9, 0, 0.2])); folk(w, c, f, GOLD, 0.85, GOLD, ((0.9, -0.3), (0.9, -0.3)), JADE); w.plate(c + f * 78 + UP * 40, UP, Z, (80, 12, 90), W.BLUE); w.plate(c + f * 78 + UP * 50, UP, X, (40, 6, 40), JADE); w.ring(c + f * 70 + UP * 64, UP, 11, 26, 9, 7, RUBY)
    for e in (-1, 1):
        w.plate(c + f * (78 + 28 * e) + UP * 18, X, UP, (64, 9, 32), GOLD)
    w.part = "pot of paint"
    for q in range(9):
        c = np.array([-380.0 + 42 * (q % 5), FL + 4, 800.0 + 44 * (q // 5)]); T = (JADE, RUBY, GOLD, W.BLUE)[q % 4]; w.ring(c + UP * 16, UP, 15, 30, 7, 8, W.BLUE); w.plate(c + UP * 26, UP, X, (17, 6, 17), T if T != W.BLUE else JADE)
    w.part = "half of the clay ball"; c = np.array([480.0, FL + 4, 420.0])
    for y in range(4):
        w.ring(c + UP * (16 + 24 * y), UP, (92, 86, 68, 40)[y], 25, 15, (20, 18, 14, 9)[y], W.BLUE)
    w.part = "table of maps"; c = np.array([-600.0, FL + 4, 300.0]); w.plate(c + UP * 92, UP, Z, (150, 14, 230), GOLD)
    for x in (-60, 60):
        for z in (-100, 100):
            w.plate(c + X * x + Z * z + UP * 42, Z, UP, (18, 18, 82), GOLD)
    for q in range(3):
        w.plate(c + UP * (102 + 5 * q) + Z * (60 - 66 * q), UP, W.unit(X + Z * 0.2 * (q - 1)), (76, 4, 104), W.BLUE); w.plate(c + UP * (107 + 5 * q) + Z * (60 - 66 * q), UP, X, (34, 4, 40), JADE if q % 2 else RUBY)
    w.part = "cat asleep on a map"; w.ring(c + UP * 128 + Z * 80, UP, 24, 28, 24, 9, RUBY); w.plate(c + UP * 134 + Z * 104 + X * 18, UP, X, (22, 20, 26), RUBY)
    w.part = "jug of wine and some coins"; c = np.array([170.0, FL + 4, 600.0]); w.plate(c + UP * 58, UP, X, (70, 10, 130), GOLD)
    for x in (-50, 50):
        w.plate(c + X * x + UP * 28, X, UP, (60, 9, 50), GOLD)
    for q in range(3):
        w.ring(c - X * 38 + UP * (76 + 20 * q), UP, (18, 21, 12)[q], 18, 8, 8, JADE)
    for q in range(6):
        w.plate(c + X * (-8 + 13 * q) + UP * 66, UP, X, (10, 5, 10), GOLD)


def build(w):
    globe(w)
    stand(w)
    everybody(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "painted sea", "painted land", "coast", "king in a tent", "mountains on the globe", "ship on the globe", "mermaid on the globe", "sea serpent on the globe", "brass ring", "pole of the globe", "carved leg", "board of the floor", "beam in the wall", "plaster", "window with round panes", "ship a long way off", "stove with tiles", "shelf of books and shells", "stuffed crocodile", "ladder", "painter", "merchant pointing at Portugal", "man of the council", "boy grinding blue", "pot of paint", "half of the clay ball", "table of maps", "cat asleep on a map", "jug of wine and some coins")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Orrery", "membrane": "Compasses", "cytoplasm": ("Pencil", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Mandrake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.58},
]
FAUNA = [
    {"species": "Balaena", "element": "Mass", "count": 2},
    {"species": "Sagittarius", "element": "Time", "count": 3},
    {"species": "Basilisk", "element": "Charge", "count": 3},
    {"species": "Mosasaur", "element": "Space", "count": 4},
]
HIVES = []
