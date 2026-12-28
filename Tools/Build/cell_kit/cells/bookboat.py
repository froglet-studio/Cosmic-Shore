"""A fjord in Norway with two houses at the end of it and no road, in November."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "bookboat"
SEED = 5373
NAME = "The Library Comes on a Thursday"
DESCRIPTION = "For sixty years there was a ship that was a library. It went up the fjords twice a year, in the spring and the autumn, to all the places that had no road, and it had six thousand books on board and room for more. You heard the horn first. Then everybody came down to the jetty with a bag, and you could take as many as you could carry, because it would be spring before it came again. There was a bit of theatre, and once there was a clown. The captain was also the man who carried the boxes. In one house they always asked for books about Africa. In another there was a man who had read all of it, and he would say so, so they had to keep a new one hidden for him. The core is a book that somebody has fallen asleep inside."
ORIGIN = {
    "maker": "librarians who did not mind the weather",
    "today": "take as many as you can carry",
    "needs": "a fat book standing open round somebody asleep with a lamp, a ship with shelves where the windows should be, walls of rock on both sides with waterfalls coming down them, two houses with grass roofs and a goat on one, a jetty with everybody on it holding a bag, a wheelbarrow full of books, an old man with one that he has not read, a clown on the deck, a horn with the sound coming out, a stair of books going up the cliff with a girl on it who is reading and walking, a boat with a dog and a parcel, a troll in the rock who can only do the short words, an elephant and a giraffe and a lion made of paper walking out of a page, fish in a school who are pretending, a stamp and a pad, a cat on the returns, bookmarks, northern lights with writing in them, and a star",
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
WATER = -640.0


def book(w):
    """The covers, the back and the pages of a book that stands round the core, open towards you."""
    w.part = "cover of the great book"
    for e in (-1, 1):
        g = W.unit(np.array([0.50 * e, 0, 0.86])); o = W.unit(np.array([0.86 * e, 0, -0.50])); base = np.array([392.0 * e, 0, -330.0])
        for i in range(13):
            for j in range(-10, 11):
                p = base + g * (30 + 62 * i) + UP * 57 * j + o * 62; edge = i == 12 or abs(j) == 10
                if np.linalg.norm(p) < 1120 and np.linalg.norm(p) > 500:
                    w.part = "cover of the great book"; w.plate(p, o, UP, (58, 24, 53), GOLD if edge else RUBY)
        w.part = "page"
        for m in range(4):
            gg = W.unit(g + o * (-0.15 - 0.115 * m)); oo = W.unit(np.cross(UP, gg)) * (1 if np.cross(UP, gg) @ o > 0 else -1)
            for i in range(11 - m):
                for j in range(-9, 10):
                    p = base + gg * (62 + 62 * i) + UP * 57 * j + oo * (30 - 22 * m) + oo * 22 * math.sin(0.33 * i + 0.4 * m)
                    if np.linalg.norm(p) < 500 or (m and i < 6 - m and j % 2):
                        continue
                    if m < 3 and i < 9 - m:
                        continue
                    w.part = "page"; w.plate(p, oo, UP, (58, 9, 53), W.BLUE)
                    if m == 3 and j % 2 == 0 and abs(j) < 9:
                        w.part = "line of print"; w.plate(p - oo * 10, oo, gg, (9, 6, 30 + 24 * ((i * 3 + j) % 2)), JADE)
    w.part = "back of the book"
    for i in range(-6, 7):
        for j in range(-10, 11):
            x = 62.0 * i; z = -math.sqrt(max(0, 640.0 ** 2 - x * x)) - 6; p = np.array([x, 57.0 * j, z])
            w.plate(p, W.unit(np.array([x, 0, z])), UP, (62, 24, 53), GOLD if j in (-7, -6, 6, 7) else RUBY)
    w.part = "bookmark"
    for k in range(9):
        w.plate(np.array([54.0 + 8 * math.sin(k), -90.0 - 62 * k, 560.0 + 12 * k]) if k > 5 else np.array([54.0, 60.0 - 62 * k, math.sqrt(520.0 ** 2 - (60 - 62.0 * k) ** 2)]), W.unit(Z + UP * (0.10 - 0.12 * k if k < 6 else 0.1)), UP, (46, 11, 56), JADE)


def sleeper(w):
    """Somebody asleep: the core is under the blanket."""
    N = 430; w.part = "blanket"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[1] > 0.55 and d[2] > 0.1:
            continue
        s = int(math.floor((d[0] * 0.8 + 5) * 4.4)) + int(math.floor((d[1] + 5) * 4.4)); w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.001 * X), (56, 13, 66), W.BLUE if s % 2 else (JADE if s % 4 else GOLD))
    h = np.array([-30.0, 520.0, 250.0]); g = W.unit(np.array([-0.15, 0.1, 1.0])); s = W.unit(np.cross(UP, g)); w.part = "pillow"
    for i in range(-4, 5):
        for j in range(-1, 3):
            w.plate(np.array([62.0 * i, 470.0 + 60 * j - 4.0 * i * i, 120.0 - 14 * j]), W.unit(np.array([0.05 * i, 0.4, 1.0])), X, (56, 40, 58), W.BLUE)
    w.part = "face of somebody asleep"
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[2] > -0.2:
            w.part = "hair" if d[1] > 0.42 or abs(d[0]) > 0.88 else "face of somebody asleep"; w.plate(h + d * np.array([122, 128, 112]), d, W.unit(np.cross(d, UP) + 0.01 * X), (40, 15, 42), RUBY if w.part == "hair" else GOLD)
    w.part = "closed eye"
    for e in (-1, 1):
        for q in range(5):
            b = -0.9 + 0.45 * q; p = h + np.array([46.0 * e + 27 * math.sin(b), 8 - 15 * math.cos(b), 126 - 10 * abs(e * 0.5 + math.sin(b) * 0.4)]); w.plate(p, Z, W.unit(np.array([math.cos(b), 0.6 * math.sin(b), 0.001])), (9, 14, 16), RUBY)
    w.plate(h + np.array([0, -52.0, 124]), Z, X, (12, 14, 26), RUBY); w.part = "lamp still on"; c = np.array([330.0, 500.0, 330.0]); w.ring(c, UP, 34, 48, 13, 11, GOLD); w.ring(c + UP * 40, UP, 21, 26, 11, 8, GOLD); w.rod([c - UP * 34, c - UP * 100], 13, 13, 30, W.BLUE, normal=Z)


def ship(w):
    c = np.array([560.0, WATER + 30, 590.0]); g = W.unit(np.array([-0.93, 0, 0.35])); s = np.cross(UP, g); w.part = "library ship"
    for k in range(3):
        for i in range(-5, 6):
            t = i / 5.0; half = 66 * (1 - max(0, t) ** 3 * 0.9) + 5 * k
            for e in (-1, 1):
                w.plate(c + g * 50 * i + s * half * e + UP * (32 * k), W.unit(s * e + g * 0.7 * max(0, t) ** 2 - UP * 0.1), g, (28, 13, 47), (W.BLUE, RUBY, W.BLUE)[k])
    for i in range(-5, 5):
        w.plate(c + g * 50 * i + UP * 80, UP, g, (118 if i < 3 else 80, 9, 47), GOLD if i % 2 else W.BLUE)
    w.part = "shelf where the window should be"
    for i in range(-4, 2):
        for e in (-1, 1):
            p = c + g * 52 * i + s * 50 * e + UP * 122; w.plate(p, s, g, (76, 9, 49), W.BLUE)
            for m in range(5):
                w.plate(p + s * 9 * e + g * (9 * m - 18) + UP * (16 if i % 2 else -14), s, UP, (7, 8, 24 + 5 * (m * i % 3)), (RUBY, JADE, GOLD)[(m + i) % 3])
    for i in range(-4, 2):
        w.plate(c + g * 52 * i + UP * 166, UP, g, (118, 9, 49), RUBY)
    w.plate(c + g * 50 + UP * 198, UP, g, (76, 54, 62), W.BLUE); w.plate(c + g * 84 + UP * 202, g, s, (24, 7, 62), GOLD); w.part = "funnel"
    for k in range(3):
        w.ring(c - g * 40 + UP * (190 + 31 * k), UP, 27, 28, 11, 10, RUBY if k != 1 else GOLD)
    for k in range(6):
        w.part = "smoke"; w.ring(c - g * (48 + 27 * k) + UP * (290 + 30 * k), UP, 17 + 6 * k, 16, 10, 8, W.BLUE)
    w.part = "sound of the horn"
    for k in range(4):
        for q in range(9):
            b = -0.7 + 0.175 * q; R = 90 + 46 * k; p = c + g * 90 + UP * 216 + (g * math.cos(b) + UP * math.sin(b)) * R; w.plate(p, g * math.cos(b) + UP * math.sin(b), W.unit(-g * math.sin(b) + UP * math.cos(b)), (17, 7, R * 0.15), GOLD)
    w.part = "clown on the deck"; p = c + g * 150 + UP * 86; folk(w, p, W.unit(s * -1 + g * 0.3) if s[2] < 0 else s, JADE, 0.95, GOLD, ((0.2, 1.2), (0.2, 1.2)), RUBY)
    for q in range(5):
        b = math.pi * (q + 0.5) / 5; w.plate(p + UP * (150 + 42 * math.sin(b)) + g * 46 * math.cos(b), UP, g, (15, 11, 19), (RUBY, GOLD, JADE)[q % 3])


def fjord(w):
    r = np.random.default_rng(6000); w.part = "fjord"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = 70.0 * i, 70.0 * j
            if math.hypot(x, z) < 890 and abs(x) < 790:
                y = WATER + 7 * math.sin(0.02 * x + 0.013 * z); w.plate(np.array([x, y, z]), UP, X, (66, 12, 66), JADE if math.sin(0.02 * x + 0.05 * z) > 0.72 else W.BLUE)
    for e in (-1, 1):
        for i in range(9):
            for k in range(13):
                a = (0.0 if e > 0 else math.pi) + (-0.62 + 0.155 * i) * e; y = WATER + 40 + 92 * k; top = 330 + 260 * abs(math.sin(1.7 * i + e)) - (260 if (a % math.tau) < 3.0 and (a % math.tau) > 0.1 and math.sin(a) > 0.2 else 0)
                R = 930 - 0.00030 * max(0, y) ** 2 + 26 * ((i * 5 + k * 3) % 4); p = on_(a, y, R)
                if y > top or np.linalg.norm(p) > 1130:
                    continue
                fall = i in (2, 6); w.part = "waterfall" if fall else "wall of rock"; o = -on_(a, 0, 1); n = W.unit(o + UP * r.uniform(-0.1, 0.35) + np.array([r.normal(0, 0.10), 0, r.normal(0, 0.10)])); w.plate(p + o * 16 * fall, o if fall else n, UP, (134, 26, 90), W.BLUE if not fall or k % 2 else JADE)
                if not fall and (i + k) % 5 == 0:
                    w.part = "snow on a ledge"; w.plate(p + UP * 48 + o * 22, W.unit(UP + o * 0.2), np.cross(UP, o), (52, 11, 116), GOLD if (i + k) % 10 == 0 else W.BLUE)
    w.part = "northern lights with writing in them"
    for m in range(3):
        for q in range(34):
            t = q / 33; x = -760 + 1520 * t; y = 760 + 90 * m - 0.00034 * x * x + 26 * math.sin(9 * t + 2 * m); z = -430 + 150 * m + 70 * math.sin(7 * t + m); p = np.array([x, y, z])
            if 600 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(np.array([0.4 * math.cos(7 * t + m), 0, 1])), UP, (9, 8, 62 + 44 * abs(math.sin(5.1 * q + m))), (JADE, RUBY, JADE)[m] if q % 6 else GOLD)


def shore(w):
    y = WATER + 46; w.part = "jetty"; g = W.unit(np.array([0.8, 0, 0.35])); s = np.cross(UP, g); a = np.array([-760.0, y, 520.0])
    for q in range(20):
        w.plate(a + g * 30 * q, UP, s, (26, 12, 128), GOLD if q % 3 else W.BLUE)
    w.part = "person with a bag"
    for q in range(8):
        p = a + g * (90 + 62 * q) + s * 34 * (-1) ** q + UP * 7; folk(w, p, g if q % 3 else W.unit(g + s), (JADE, RUBY, W.BLUE, GOLD)[q % 4], 0.85 + 0.1 * (q % 3), GOLD, ((0.2, 1.1) if q % 4 == 1 else (0.3, -0.2), (0.3, -0.3)), W.BLUE); w.plate(p + UP * 34 + s * 30 * (-1) ** q, s, UP, (32, 15, 36), RUBY if q % 4 != 1 else GOLD)
    w.part = "wheelbarrow of books"; c = a + g * 560 + UP * 8; w.plate(c + UP * 32, UP, g, (56, 9, 72), JADE); w.ring(c + g * 50 + UP * 17, s, 17, 9, 9, 9, W.BLUE)
    for q in range(9):
        w.plate(c + UP * (43 + 13 * (q // 3)) + g * (22 * (q % 3) - 22), UP, W.unit(s + g * 0.2 * (q % 2)), (19, 11, 44), (RUBY, GOLD, W.BLUE)[(q + q // 3) % 3])
    w.part = "house with grass on the roof"
    for q, a2 in enumerate((2.72, 3.05)):
        c = on_(a2, WATER + 50, 800); f = W.unit(np.array([0.7, 0, 0.7])); s2 = np.cross(UP, f)
        for i in (-1, 0, 1):
            for k in range(2):
                w.part = "house with grass on the roof"; w.plate(c + s2 * 56 * i + UP * (28 + 54 * k) + f * 52, f, UP, (52, 14, 50), RUBY if q else W.BLUE)
                if i and k == 0:
                    w.plate(c + s2 * 56 * i + UP * 34 + f * 63, f, UP, (24, 8, 26), GOLD)
        for e in (-1, 1):
            for i in range(-1, 2):
                for k in range(2):
                    n = W.unit(UP + f * 0.75 * e); w.plate(c + UP * (158 - 34 * k) + f * (22 + 46 * k) * e + s2 * 62 * i, n, s2, (52, 13, 58), JADE)
    w.part = "goat on a roof"; c = on_(3.05, WATER + 50, 800) + UP * 176; g2 = W.unit(np.array([0.7, 0, -0.7])); w.plate(c + UP * 38, UP, g2, (24, 26, 50), W.BLUE); w.plate(c + UP * 60 + g2 * 32, UP, g2, (20, 22, 27), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 80 + g2 * 24 + np.cross(UP, g2) * 7 * e, np.cross(UP, g2), W.unit(UP - g2 * 0.6), (7, 7, 22), GOLD); w.plate(c + UP * 12 + g2 * 17 * e, g2, UP, (18, 8, 25), W.BLUE)
    w.part = "old man with one that he has not read"; c = np.array([-180.0, WATER + 10, 640.0]); w.plate(c + UP * 12, UP, X, (92, 24, 104), W.BLUE); folk(w, c + UP * 26, W.unit(np.array([0.2, 0, 1.0])), W.BLUE, 1.2, GOLD, ((0.8, 0.3), (0.8, 0.3)), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([12.0 + 19 * e, 126, 64]), W.unit(Z * -1 + X * 0.5 * e + UP * 0.4), UP, (36, 8, 50), RUBY)
    w.part = "boat with a dog and a parcel"; c = np.array([170.0, WATER + 24, 760.0]); g = W.unit(np.array([0.95, 0, -0.25])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.rod([c - g * 100 + s * 26 * e, c + g * 30 + s * 36 * e, c + g * 100 + UP * 14], 34, 11, 40, GOLD, normal=UP)
    w.plate(c - UP * 10, UP, g, (50, 9, 150), RUBY); folk(w, c - g * 40 - UP * 4, g, JADE, 0.85, GOLD, ((0.8, 0.0), (0.8, 0.0)), W.BLUE); w.plate(c + g * 22 + UP * 14, UP, g, (34, 30, 40), RUBY); w.plate(c + g * 22 + UP * 30, UP, g, (8, 5, 42), W.BLUE); w.plate(c + g * 66 + UP * 26, UP, g, (22, 38, 24), W.BLUE); w.plate(c + g * 72 + UP * 54, UP, g, (22, 20, 28), W.BLUE); w.part = "school of fish pretending"
    for q in range(16):
        p = np.array([-330.0 + 58 * (q % 8), WATER - 56 - 44 * (q // 8), 560.0 + 14 * (q % 3)]); w.plate(p, Z, X, (24, 12, 40), JADE if q % 3 else RUBY); w.plate(p - X * 28, Z, UP, (10, 7, 26), JADE if q % 3 else RUBY)
    w.part = "stamp and pad"; c = np.array([420.0, WATER + 8, 800.0]); w.plate(c + UP * 9, UP, X, (62, 16, 88), W.BLUE); w.plate(c + UP * 21, UP, X, (46, 7, 70), RUBY); w.plate(c + UP * 66 - X * 5, UP, X, (36, 15, 56), W.BLUE); w.ring(c + UP * 88 - X * 5, UP, 11, 30, 8, 7, GOLD); w.part = "cat on the returns"; c = np.array([-420.0, WATER + 8, 770.0])
    for k in range(4):
        w.plate(c + UP * (12 + 21 * k), UP, W.unit(X + Z * 0.2 * (k % 2)), (74, 18, 104), (RUBY, W.BLUE, GOLD, JADE)[k])
    c = c + UP * 86; w.plate(c + UP * 21, UP, X, (36, 34, 62), GOLD); w.plate(c + UP * 34 + X * 36, UP, X, (34, 30, 28), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 54 + X * 38 + Z * 10 * e, X, UP, (12, 8, 14), GOLD)


def paper(w):
    """What was on page forty."""
    y = 250.0; w.part = "elephant made of paper"; c = np.array([-740.0, y - 60, 380.0]); g = W.unit(np.array([0.3, 0, 0.9])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + UP * 92 + s * 24 * e, W.unit(s * e + UP * 0.5), g, (96, 8, 120), W.BLUE); w.plate(c + UP * 100 + g * 76 + s * 34 * e, W.unit(g + s * 0.5 * e), UP, (56, 7, 78), JADE)
        for m in (-1, 1):
            w.plate(c + UP * 24 + g * 40 * m + s * 26 * e, W.unit(s * e + g * 0.3), UP, (26, 8, 56), W.BLUE)
    w.rod([c + UP * 100 + g * 92, c + UP * 58 + g * 124, c + UP * 14 + g * 128, c - UP * 4 + g * 152], 24, 10, 34, W.BLUE, normal=s); w.part = "giraffe made of paper"; c = np.array([-690.0, y - 60, 120.0])
    for e in (-1, 1):
        w.plate(c + UP * 116 + s * 17 * e, W.unit(s * e + UP * 0.5), g, (52, 8, 86), GOLD)
        for m in (-1, 1):
            w.plate(c + UP * 44 + g * 32 * m + s * 17 * e, s, UP, (13, 8, 86), GOLD)
    w.rod([c + UP * 140 + g * 40, c + UP * 230 + g * 66, c + UP * 310 + g * 84], 24, 14, 36, GOLD, normal=s); w.plate(c + UP * 330 + g * 108, UP, g, (17, 20, 48), GOLD); w.part = "lion made of paper"; c = np.array([720.0, y - 90, 330.0]); g = W.unit(np.array([-0.3, 0, 0.9])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.plate(c + UP * 74 + s * 15 * e, W.unit(s * e + UP * 0.5), g, (50, 8, 96), GOLD)
        for m in (-1, 1):
            w.plate(c + UP * 22 + g * 36 * m + s * 16 * e, s, UP, (16, 8, 48), GOLD)
    h = c + UP * 104 + g * 74
    for q in range(12):
        b = math.tau * q / 12; o = s * math.cos(b) + UP * math.sin(b); w.plate(h + o * 46, W.unit(g + o * 0.4), o, (23, 7, 42), RUBY)
    w.plate(h + g * 14, g, UP, (46, 10, 46), GOLD)
    for e in (-1, 1):
        w.plate(h + g * 23 + s * 11 * e + UP * 8, g, UP, (7, 6, 9), W.BLUE)
    w.part = "troll in the rock"; c = np.array([850.0, -190.0, 90.0]); f = W.unit(np.array([-0.85, 0.05, 0.5])); s = np.cross(UP, f)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                w.plate(c + s * 58 * i + UP * 58 * j - f * 9 * (i * i + j * j), W.unit(f + s * 0.2 * i + UP * 0.15 * j), UP, (54, 24, 54), JADE if (i + j) % 2 else W.BLUE)
    for e in (-1, 1):
        w.ring(c + f * 24 + s * 52 * e + UP * 44, f, 25, 13, 9, 10, GOLD); w.plate(c + f * 26 + s * 52 * e + UP * 36, f, UP, (15, 9, 15), RUBY)
    w.plate(c + f * 46 - UP * 12, f, UP, (40, 46, 70), JADE); w.plate(c + f * 24 - UP * 78, f, s, (15, 11, 100), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 92 + s * 36 * e - UP * 128, W.unit(-f + s * 0.4 * e + UP * 0.6), UP, (66, 8, 56), GOLD)
    w.part = "stair of books"
    for q in range(17):
        a = 2.55 + 0.085 * q; p = on_(a, WATER + 120 + 47 * q, 850 - 7 * q)
        if np.linalg.norm(p) < 1110:
            w.plate(p, UP, on_(a, 0, 1), (62, 17, 100), (RUBY, W.BLUE, GOLD, JADE)[q % 4]); w.plate(p - UP * 13, UP, on_(a, 0, 1), (54, 8, 92), W.BLUE)
    w.part = "girl who is reading and walking"; a = 2.55 + 0.085 * 5; p = on_(a, WATER + 120 + 47 * 5 + 10, 815); g = np.array([-math.sin(a), 0, math.cos(a)]); folk(w, p, g, RUBY, 0.95, GOLD, ((0.8, 0.4), (0.8, 0.4)), JADE); w.plate(p + UP * 100 + g * 48, W.unit(-g + UP * 0.5), UP, (54, 7, 38), W.BLUE); w.part = "star"; c = np.array([0.0, 960.0, 330.0])
    for q in range(5):
        b = math.pi / 2 + math.tau * q / 5; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * 36, Z, o, (19, 11, 48), GOLD)


def build(w):
    book(w)
    sleeper(w)
    ship(w)
    fjord(w)
    shore(w)
    paper(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cover of the great book", "page", "line of print", "back of the book", "bookmark", "blanket", "pillow", "face of somebody asleep", "hair", "closed eye", "lamp still on", "library ship", "shelf where the window should be", "funnel", "smoke", "sound of the horn", "clown on the deck", "fjord", "wall of rock", "waterfall", "snow on a ledge", "northern lights with writing in them", "jetty", "person with a bag", "wheelbarrow of books", "house with grass on the roof", "goat on a roof", "old man with one that he has not read", "boat with a dog and a parcel", "school of fish pretending", "stamp and pad", "cat on the returns", "elephant made of paper", "giraffe made of paper", "lion made of paper", "troll in the rock", "stair of books", "girl who is reading and walking", "star")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Longships", "cytoplasm": ("Envelope", "streams"), "sky": "Sheissittingstill"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Puffin", "element": "Mass", "count": 4},
    {"species": "Balaena", "element": "Time", "count": 2},
    {"species": "Podiceps", "element": "Charge", "count": 3},
    {"species": "Megaloceros", "element": "Space", "count": 3},
]
HIVES = []
