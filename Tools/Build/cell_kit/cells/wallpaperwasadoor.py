"""A very smart hotel in West Virginia, on any day between 1961 and 1992."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "wallpaperwasadoor"
SEED = 5249
NAME = "The Wallpaper Was a Door"
DESCRIPTION = "It was a famous hotel, and the wallpaper was famous too. It had enormous flowers on it. People had their weddings in front of it. If you stood by one bit of it in the big hall and knocked, then it did not sound quite like the rest, but nobody ever does knock on wallpaper at a wedding. Behind that bit was a steel door as heavy as three elephants, and behind the door was a place for the whole government to live in if there was a war. There were a thousand bunk beds, and each one had somebody in the government\'s name on it, and none of them had been told. There was a room to make speeches in with a painted window, and they had painted some spare leaves for it, so that it could be the right time of year. There were six men who looked after it all. Everybody in the hotel thought that they were the men who mended the televisions, so they had to mend the televisions as well. They changed the sheets and the tins and the light bulbs for thirty years. Then it was in the newspaper, and that was that. Nobody ever slept there once. The core is the biggest flower on the wallpaper. She knew all the time."
ORIGIN = {
    "maker": "a secret that was kept behind a very loud pattern",
    "today": "if you have something to hide then put big flowers on it",
    "needs": "half of a grand hotel and half of a bunker, with a wall in between that is really a door, the hotel side all covered in big flowers and leaves with a chandelier and a palm in a pot, the door standing open and as thick as a bed is wide, with a wheel on the inside, the bunker side with bunk beds four high, all made up, going on and on along the wall under the pipes, a flower as big as a house in the middle with petals inside petals, a television with its back off and a man mending it, a bride who has seen the door, a waiter with a tray, a man from the government in striped pyjamas with his toothbrush, a desk to make speeches at in front of a painted window with leaves in it, a wall of tins, and a small dog who was looking for something else",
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


def rose(w):
    w.part = "biggest flower"
    for q, (th, n, long, wide, tilt, r, t) in enumerate(((0.10, 4, 100, 80, 0.62, 624, GOLD), (0.24, 6, 126, 110, 0.66, 600, GOLD), (0.42, 8, 156, 134, 0.62, 576, RUBY), (0.64, 10, 176, 154, 0.55, 554, GOLD), (0.92, 12, 196, 178, 0.50, 540, RUBY), (1.24, 14, 214, 186, 0.36, 528, GOLD), (1.60, 15, 220, 190, 0.26, 520, RUBY))):
        for k in range(n):
            g = math.tau * (k + 0.5 * (q % 2)) / n; o = X * math.cos(g) + UP * math.sin(g); s = np.cross(Z, o); d = W.unit(Z * math.cos(th) + o * math.sin(th)); out = W.unit(o * math.cos(th) - Z * math.sin(th)); a = W.unit(out * math.cos(tilt) + d * math.sin(tilt)); m = np.cross(s, a); m = m if m @ d > 0 else -m
            for i in range(3):
                x = (i - 0.6) * long / 3; wd = wide * (0.72, 1.0, 0.78)[i]
                for e in (-1, 0, 1):
                    w.plate(d * r + a * x + s * e * wd * 0.33 + d * 0.0010 * (e * wd) ** 2 * (1.0 if q < 4 else 0.6) + m * 0.0018 * x * x, W.unit(m - s * e * 0.36), a, (wd * 0.31, 13, long / 3 * 0.94), t)
    w.part = "middle of the flower"
    for i in range(20):
        g = 2.39996 * i; R = 7.0 * math.sqrt(i); w.plate(np.array([R * math.cos(g), R * math.sin(g), 652.0]), W.unit(np.array([math.cos(g) * R / 60, math.sin(g) * R / 60, 1])), W.unit(np.array([-math.sin(g), math.cos(g), 0])), (11, 26, 11), JADE)
    coat(w, lambda x, y, d: None if d[2] > 0.1 else JADE, 1000, 488, size=(48, 14, 62))
    w.part = "leaf behind the flower"
    for k in range(9):
        g = math.tau * k / 9 + 0.2; o = X * math.cos(g) + UP * math.sin(g); s = np.cross(Z, o)
        for i in range(7):
            x = 560 + 36 * i; wd = 96 * math.sin(math.pi * (i + 0.8) / 7.8); q = o * x + Z * (-60 - 0.0035 * (x - 560) ** 2)
            for e in (-1, 1):
                w.plate(q + s * e * wd * 0.5, W.unit(Z - s * e * 0.3), W.unit(o * 0.8 + s * e), (30, 12, wd * 0.9), JADE)


def bloom(w, p, n, up, k, t, u):
    """a flower printed on something"""
    n = W.unit(n); s = W.unit(np.cross(up, n)); up = np.cross(n, s); w.part = "flower on the wallpaper"
    for q, (m, r, L, wd, c) in enumerate(((8, 62, 58, 40, t), (6, 30, 36, 28, u))):
        for i in range(m):
            g = math.tau * (i + 0.5 * q) / m; o = s * math.cos(g) + up * math.sin(g); w.plate(p + o * r * k + n * (4 + 9 * q), W.unit(n - o * 0.25), o, (wd * k, 10, L * k), c)
    w.plate(p + n * 22, n, up, (24 * k, 12, 24 * k), JADE); w.part = "leaf on the wallpaper"
    for i, g in enumerate((0.75, 2.3, 3.9, 5.6)):
        o = s * math.cos(g) + up * math.sin(g)
        for j in range(3):
            w.plate(p + o * (112 + 27 * j) * k + n * 2, n, o, ((34, 40, 20)[j] * k, 9, 25 * k), JADE)


def hotel(w):
    n = 42
    for k in range(n):
        a = math.tau * (k + 0.5) / n; a = a if a < math.pi else a - math.tau
        if math.sin(a) > 0.80 or math.cos(a) < 0.02:
            continue
        w.part = "wallpaper"
        for j in range(8):
            y = -630 + 148 * j; R = min(950, math.sqrt(1130 ** 2 - (abs(y) + 74) ** 2)); w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 11, 144), W.BLUE)
    for i, a in enumerate(np.arange(-1.42, 0.86, 0.262)):
        for j in range(4):
            y = -420 + 285 * j + (142 if i % 2 else 0); R = min(935, math.sqrt(1110 ** 2 - (abs(y) + 74) ** 2)) - 16
            if y < 560:
                bloom(w, on_(a, y, R), -on_(a, 0, 1), UP, 0.98, RUBY if (i + j) % 2 else GOLD, GOLD if (i + j) % 2 else RUBY)
    w.part = "chandelier"
    c = np.array([600.0, 560.0, 330.0]); w.rod([c + UP * 60, c + UP * 300], 14, 14, 44, GOLD, normal=X)
    for q, (R, y) in enumerate(((150, 0), (90, 62))):
        w.ring(c + UP * y, UP, R, 16, 16, 18 - 6 * q, GOLD)
        for i in range(12 - 4 * q):
            g = math.tau * i / (12 - 4 * q); o = on_(g, 0, 1); w.plate(c + UP * (y + 36) + o * R, o, UP, (13, 13, 44), W.BLUE); w.plate(c + UP * (y + 70) + o * R, o, UP, (13, 11, 22), RUBY); w.plate(c + UP * (y - 30) + o * R, o, W.unit(UP + on_(g + 1.57, 0, 1)), (17, 11, 17), JADE)
    w.part = "palm in a pot"
    c = np.array([830.0, FL + 30, 300.0]); w.ring(c + UP * 26, UP, 52, 84, 14, 11, GOLD); w.rod([c + UP * 70, c + UP * 200], 22, 22, 34, RUBY, normal=X)
    for k in range(9):
        o = on_(math.tau * k / 9, 0, 1)
        for i in range(5):
            x = 24 + 31 * i; w.plate(c + UP * (205 + 70 * math.sin(0.5 * i) - 9 * i * i) + o * x, W.unit(UP + o * (0.5 * i - 0.6)), W.unit(o + UP * (0.9 - 0.45 * i)), (36 - 5 * i, 8, 36), JADE)


def door(w):
    c = np.array([430.0, -250.0, 620.0]); n = W.unit(np.array([0.60, 0, 0.80])); s = np.cross(UP, n); w.part = "door behind the wallpaper"
    for t, m in ((-50, GOLD), (50, W.BLUE)):
        pan(w, c + n * t, n, UP, 640, 330, m, s=82, thick=20)
    for e in (-1, 1):
        pan(w, c + s * e * 165, s, UP, 640, 74, GOLD, s=80, thick=18)
    pan(w, c + UP * 320, UP, s, 330, 74, GOLD, s=80, thick=18)
    for y in (-190, 60):
        bloom(w, c + n * 66 + UP * y, n, UP, 1.12, RUBY if y < 0 else GOLD, GOLD if y < 0 else RUBY)
    w.part = "bolt"
    for j in range(7):
        for e in (-1, 1):
            w.plate(c + s * e * 186 + UP * (-264 + 88 * j), UP, s, (30, 30, 34), RUBY)
    w.part = "wheel on the inside"; q = c - n * 104; w.ring(q, n, 96, 20, 18, 20, RUBY)
    for i in range(3):
        g = math.pi * i / 3; w.plate(q - n * 0.1 * i, n, UP * math.cos(g) + s * math.sin(g), (16, 10 + 5 * i, 170), RUBY)


def bunker(w):
    r = np.random.default_rng(1961); n = 42
    for k in range(n):
        a = math.tau * (k + 0.5) / n; a = a if a < math.pi else a - math.tau
        if math.sin(a) > 0.80 or math.cos(a) > 0.02:
            continue
        w.part = "plain wall"
        for j in range(8):
            y = -630 + 148 * j; R = min(1010, math.sqrt(1150 ** 2 - (abs(y) + 74) ** 2)); w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 14, 144), W.BLUE)
    for i, a in enumerate(np.arange(2.42, 4.62, 0.235)):
        o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); R = 850
        w.part = "bunk bed"
        for e in (-1, 1):
            for x in (-88, 88):
                for j in range(8):
                    y = -632 + 118 * j; w.plate(on_(a, y, R) + s * 96 * e + o * x * (1 if abs(y) < 480 else 0.6), o, UP, (13, 13, 114), JADE)
        for j in range(5):
            y = -590 + 205 * j; w.part = "bunk bed"
            for x in (-88, 88):
                w.plate(on_(a, y, R) + o * x, UP, s, (13, 16, 180), JADE)
            w.part = "blanket"
            for q in range(4):
                w.plate(on_(a, y + 16, R) + s * (-66 + 44 * q), UP, o, (41, 22, 160), W.BLUE if q == 0 else (RUBY, GOLD)[(i + j) % 2] if q > 1 else W.BLUE)
            w.part = "pillow"; w.plate(on_(a, y + 38, R - 14) - s * 64, W.unit(UP + s * 0.3), o, (36, 16, 92), JADE if (i * 3 + j) % 4 else GOLD); w.part = "name on the end"; w.plate(on_(a, y + 6, R - 104) + s * 58, o, s, (22, 7, 48), GOLD)
    w.part = "pipe"
    for q, (y, R, t) in enumerate(((560, 890, RUBY), (612, 850, GOLD), (664, 800, JADE))):
        for k in range(30):
            a = 1.95 + 2.72 * k / 29
            if on_(a, 0, 1)[2] < 0.80:
                w.plate(on_(a, y, R), UP, on_(a + 1.57, 0, 1), (34, 34, 2.72 * R / 29 * 0.92), t)
    w.part = "tin"
    c = np.array([-520.0, FL + 6, 690.0]); f = W.unit(np.array([0.45, 0, 1.0])); s = np.cross(UP, f)
    for j in range(4):
        for i in range(5 - j):
            w.ring(c + s * (62 * (i - (4 - j) / 2)) + UP * (30 + 60 * j), UP, 24, 52, 9, 8, (GOLD, RUBY, JADE)[(i + 2 * j) % 3])


def people(w):
    w.part = "man mending a television"
    p, f, u, s = man(w, np.array([190.0, FL, 600.0]), W.unit(np.array([0.9, 0, 0.35])), JADE, 0.78, GOLD, ((0.8, -0.2), (0.8, 0.1)), RUBY); w.part = "television with its back off"
    c = p(128, 92, 0); pan(w, c - UP * 74, u, f, 110, 150, GOLD, s=80, thick=12); pan(w, c + UP * 74, u, f, 110, 150, GOLD, s=80, thick=12)
    for e in (-1, 1):
        pan(w, c + s * 78 * e, s, f, 110, 136, GOLD, s=80, thick=12); w.rod([c + UP * 82, c + UP * 170 + s * 62 * e], 7, 7, 40, RUBY, normal=f)
    w.plate(c + f * 50, f, s, (112, 10, 128), W.BLUE); ball(w, c - f * 6, 32, UP, RUBY, 24, 9); w.plate(c - UP * 48 - s * 30, u, s, (26, 24, 36), JADE)
    w.part = "bride"
    p, f, u, s = man(w, np.array([-10.0, FL, 470.0]), W.unit(np.array([0.5, 0, 0.6])), W.BLUE, 0.80, GOLD, ((0.4, 1.4), (0.4, 1.4)), W.BLUE)
    for q in range(4):
        w.ring(p(0, 26 + 30 * q, 0), u, 92 - 16 * q, 34, 9, 13, W.BLUE if q % 2 else GOLD)
    for i in range(6):
        w.plate(p(-44 - 16 * i, 270 - 42 * i, 0), W.unit(f - u * 0.3), s, (44, 7, 84 + 12 * i), W.BLUE)
    bloom(w, p(70, 60, -70), W.unit(f + u), u, 0.40, RUBY, GOLD)
    w.part = "waiter with a tray"
    p, f, u, s = man(w, np.array([620.0, FL, 640.0]), W.unit(np.array([-0.2, 0, 1.0])), RUBY, 0.86, GOLD, ((0.5, 1.0), (0.2, -0.6)), JADE); w.ring(p(54, 340, -48), u, 44, 9, 34, 11, GOLD)
    for i in range(3):
        w.ring(p(54, 364, -48) + on_(2.1 * i, 0, 24), u, 9, 34, 6, 6, W.BLUE)
    w.part = "man in striped pyjamas"
    p, f, u, s = man(w, np.array([-250.0, FL, 600.0]), W.unit(np.array([0.35, 0, 1.0])), GOLD, 0.84, JADE, ((0.6, 0.6), (0.3, -0.5)), GOLD)
    for i in range(-3, 4):
        w.plate(p(49, 160, 15 * i), f, u, (7, 9, 106), RUBY)
    for i in range(4):
        w.plate(p(-6 - 14 * i, 322 + 14 * i - 7 * i * i, 10 * i), W.unit(u - f * 0.4 * i), s, (40 - 8 * i, 26, 62 - 14 * i), RUBY)
    w.plate(p(70, 288, -20), u, s, (9, 9, 92), W.BLUE); w.plate(p(70, 300, 14), s, u, (12, 9, 18), RUBY)
    w.part = "painted window"
    c = np.array([-690.0, -300.0, 420.0]); f = W.unit(np.array([0.62, 0, 0.78])); s = np.cross(UP, f)
    for e in (-1, 0, 1):
        for j in range(3):
            w.plate(c + s * 142 * e + UP * 118 * (j - 1), f, UP, (18, 20, 112), GOLD)
    for j in range(4):
        w.plate(c + UP * (118 * j - 177), f, s, (18, 22, 290), GOLD)
    w.plate(c - f * 14, f, UP, (270, 6, 340), W.BLUE); w.part = "painted leaf"
    for i in range(22):
        g = 2.39996 * i; w.plate(c + f * 10 + s * (112 * math.cos(g) * math.sqrt(i / 22)) + UP * (52 + 105 * math.sin(g) * math.sqrt(i / 22)), f, W.unit(UP + s * math.sin(3.1 * i)), (24, 8, 32), RUBY if i % 3 else JADE)
    w.part = "desk to make speeches at"
    q = c + f * 130 - UP * 250; pan(w, q, f, UP, 220, 130, JADE, s=80, thick=20); w.plate(q + UP * 128, W.unit(UP + f * 0.4), s, (76, 14, 160), GOLD)
    for e in (-1, 1):
        w.rod([q + UP * 134 + s * 34 * e, q + UP * 200 + s * 22 * e + f * 24], 7, 7, 32, RUBY, normal=f)
    w.part = "small dog"
    p, f, u, s = loose(np.array([10.0, FL, 700.0]), UP, W.unit(np.array([-0.5, 0, 0.7])))
    for i in range(4):
        w.plate(p(-40 + 26 * i, 56, 0), f, u, (54, 24, 50), RUBY)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(p(36 * a, 18, 16 * b), f, u, (13, 13, 36), RUBY)
        w.plate(p(62, 104, 24 * a), s, W.unit(u * -1 + f * 0.2), (22, 8, 40), JADE)
    ball(w, p(64, 96, 0), 26, u, RUBY, 18, 9); w.plate(p(94, 88, 0), f, u, (12, 14, 12), GOLD); w.rod([p(-54, 74, 0), p(-84, 122, 0)], 10, 10, 26, JADE, normal=s)


def ground(w):
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 100.0 * i, 100.0 * j
            if x * x + z * z < 850 ** 2:
                w.part = "carpet" if x > 0 else "concrete floor"; w.plate(np.array([x, -706.0, z]), UP, Z, (95, 16, 95), RUBY if x > 0 and (i + j) % 4 == 0 else W.BLUE)


def build(w):
    rose(w)
    door(w)
    people(w)
    hotel(w)
    bunker(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "biggest flower", "middle of the flower", "leaf behind the flower", "flower on the wallpaper", "leaf on the wallpaper", "wallpaper", "chandelier", "palm in a pot", "door behind the wallpaper", "bolt", "wheel on the inside", "plain wall", "bunk bed", "blanket", "pillow", "name on the end", "pipe", "tin", "man mending a television", "television with its back off", "bride", "waiter with a tray", "man in striped pyjamas", "painted window", "painted leaf", "desk to make speeches at", "small dog", "carpet", "concrete floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Secretbase", "cytoplasm": ("Departures", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Scutiger", "element": "Charge", "count": 2},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
