"""The top of a flagpole on a pier in Atlantic City, in August 1930, with twenty thousand people looking up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fortyninedays"
SEED = 5189
NAME = "He Has Been Up There Since the Middle of June"
DESCRIPTION = "There was a lot of it about. Everybody was sitting on a flagpole, for ten years, more or less, and nobody can tell you why. There were girls doing it, and grandfathers, and twenty people doing it at the same time in one town. He was the one who had started. He had been a sailor, and a steeplejack, and he had been in five shipwrecks, or he said that he had. He was up two hundred and twenty-five feet, on a round thing about as big as a tea tray. Soup came up on a rope. He shaved up there. He had coffee, and cigarettes, and a telephone. If he felt that he was going to sleep he put his thumbs into two holes in the pole, so that if he leaned over it would hurt, and he would wake up. It rained. It hailed. There was a thunderstorm, and he was the highest thing for eleven miles, and he was holding on to a metal pole. He had a tooth out up there, somebody climbed up and did it. When he had been there for forty-nine days and an hour they had to talk him down, and his wife was at the bottom, and the first thing that he wanted was a bath. Then it stopped. One year everybody was doing it, and the next year nobody was, and he went on doing it anyway. The core is the gold ball that he is sitting on. It has got a flat bit now."
ORIGIN = {
    "maker": "a sailor who could not think of a way to stop",
    "today": "if you feel sleepy then put your thumbs in the holes",
    "needs": "the air a very long way up, a white pole going down and down to a pier with a dance hall and a big wheel and strings of lights, all the people as small as pepper with their faces up, waves on both sides, the tops of hotels, a bucket coming up on a rope, a flag blowing straight out, seagulls who have got used to it, a small aeroplane pulling a long banner, thunder clouds in a ring with one flash of lightning, and in the middle an enormous gold ball with seams in it and a man on the top in a coat with his legs hanging down, holding a cup of coffee",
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



FACE = Z


def gold_ball(w):
    """It has got a flat bit now."""
    hi = W.unit(X * 0.5 + UP * 0.30 + Z * 0.8)
    w.part = "gold ball"
    for d in W.fibonacci(2400):
        x = math.atan2(d[0], d[2]); seam = abs(math.fmod(x + 10 * math.tau / 8, math.tau / 8) - math.tau / 16) * math.hypot(d[0], d[2])
        if seam < 0.030:
            continue
        w.plate(d * 492, d, np.cross(UP, d) if abs(d[1]) < 0.96 else X, (38, 15, 46), JADE if float(d @ hi) > 0.972 else GOLD)
    w.part = "seam"
    for k in range(8):
        g = math.tau * (k + 0.5) / 8; P = [on_(math.pi / 2 - g, 508 * math.sin(la), 508 * math.cos(la)) for la in np.linspace(-1.30, 1.22, 27)]
        for a, b in zip(P, P[1:]):
            w.plate((a + b) / 2, W.unit(a + b), b - a, (17, 22, 0.93 * float(np.linalg.norm(b - a))), RUBY)
    w.part = "flat bit and a cushion"
    for R in (40, 104, 164):
        w.ring(UP * 522, UP, R, 24, 60, max(7, int(R / 9)), RUBY if R > 120 else W.BLUE)
    w.part = "pole"
    for j in range(11):
        y = -530 - 54 * j
        if y > -1110:
            w.ring(np.array([0, y, 0.0]), UP, 72 - 4.2 * j, 50, 20, 14, W.BLUE if j else RUBY)
    w.part = "hole for a thumb"
    for e in (-1, 1):
        w.ring(np.array([64.0 * e, 540.0, 172.0]), W.unit(UP * 0.3 + Z), 17, 12, 11, 8, JADE)


def sitter(w):
    c = UP * 536 + Z * 40; f = W.unit(Z + X * 0.12); s = np.cross(UP, f)
    w.part = "man on the ball"
    for e in (-1, 1):
        w.rod([c + UP * 34 + s * 44 * e, c + UP * 34 + s * 60 * e + f * 104, c - UP * 58 + s * 68 * e + f * 206, c - UP * 168 + s * 66 * e + f * 268], 60, 56, 62, W.BLUE, normal=s); w.plate(c - UP * 200 + s * 68 * e + f * 312, W.unit(UP + f * 0.7), f - UP * 0.7, (54, 30, 104), RUBY)
    for j in range(5):
        w.ring(c + UP * (46 + 46 * j), UP, (92, 98, 94, 84, 62)[j], 43, 25, (15, 16, 15, 14, 11)[j], JADE)
    ball(w, c + UP * 326, 64, UP, GOLD, 28, 16)
    for e in (-1, 1):
        w.plate(c + UP * 338 + f * 66 + s * 23 * e, f, UP, (17, 12, 20), RUBY)
    w.plate(c + UP * 300 + f * 66, f, s, (10, 12, 40), RUBY)
    for R in (50, 88):
        w.ring(c + UP * 378, UP, R, 13, 35, int(R / 6), RUBY)
    for j in range(2):
        w.ring(c + UP * (404 + 34 * j), UP, 58 - 6 * j, 32, 17, 12, RUBY if j else W.BLUE)
    w.rod([c + UP * 244 + s * 84, c + UP * 180 + s * 124 + f * 50, c + UP * 214 + s * 72 + f * 126], 42, 40, 46, JADE, normal=UP); w.rod([c + UP * 244 - s * 84, c + UP * 160 - s * 130 + f * 10, c + UP * 66 - s * 122 + f * 60], 42, 40, 46, JADE, normal=UP)
    w.part = "cup of coffee"
    q = c + UP * 246 + s * 62 + f * 154; w.ring(q, UP, 24, 38, 10, 9, W.BLUE); w.ring(q + s * 36, f, 13, 8, 8, 7, W.BLUE)
    for z in range(5):
        w.plate(q + UP * (38 + 22 * z) + s * 9 * math.sin(1.7 * z), f, UP, (9, 7, 20), JADE)
    w.part = "flag blowing straight out"
    b = c - f * 150; w.rod([b, b + UP * 470], 15, 15, 58, GOLD, normal=X)
    for i in range(7):
        for j in range(5):
            w.plate(b + UP * (270 + 42 * j) - s * (30 + 48 * i) + f * 22 * math.sin(0.9 * i), f + s * 0.4 * math.cos(0.9 * i), UP, (45, 9, 39), (RUBY if j % 2 else W.BLUE) if not (i < 3 and j > 2) else JADE)


def town(w):
    r = np.random.default_rng(8)
    w.part = "sea"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 84.0 * i, 84.0 * j; R = math.hypot(x, z)
            if R > 910 or abs(x) < 250 and z < 480 or R < 90:
                continue
            y = -math.sqrt(1112 ** 2 - max(R, 300) ** 2) + 30; w.plate(np.array([x, y + 12 * math.sin(0.9 * i + 1.4 * j), z]), W.unit(UP + X * 0.12 * math.cos(1.2 * i + 1.4 * j) - np.array([x, 0, z]) / 2400), X, (76, 13, 78), W.BLUE if (2 * i + 3 * j) % 7 else JADE)
    w.part = "pier"
    yy = -900.0
    for j in range(-9, 6):
        for i in range(-2, 3):
            c = np.array([88.0 * i, yy, 84.0 * j])
            if float(np.linalg.norm(c)) < 1105 and math.hypot(c[0], c[2]) > 80:
                w.plate(c, UP, X, (79, 14, 83), GOLD if j in (-9, 5) else W.BLUE)
    w.part = "somebody looking up"
    for q in range(190):
        x, z = -205 + 410 * r.random(), -640 + 1060 * r.random(); c = np.array([x, yy + 22, z])
        if math.hypot(x, z) > 90 and float(np.linalg.norm(c)) < 1090:
            w.plate(c, UP, X, (12, 26, 12), (RUBY, JADE, GOLD)[q % 3])
    w.part = "dance hall"
    c = np.array([0.0, yy + 10, -520.0])
    for j in range(5):
        w.ring(c + UP * (24 + 34 * j), UP, (150, 150, 130, 90, 40)[j], 32, 20, (22, 22, 19, 14, 8)[j], RUBY if j > 1 else W.BLUE)
    w.part = "big wheel"
    c = np.array([-420.0, -690.0, -330.0]); w.ring(c, Z, 170, 22, 14, 30, JADE); w.ring(c, Z, 26, 26, 14, 8, GOLD)
    for k in range(10):
        o = X * math.cos(math.tau * k / 10) + UP * math.sin(math.tau * k / 10); w.rod([c + o * 40, c + o * 160], 8, 8, 56, JADE, normal=Z); w.plate(c + o * 200 - UP * 6, Z, UP, (28, 24, 28), RUBY if k % 2 else GOLD)
    w.part = "string of lights"
    for e in (-1, 1):
        for q in range(26):
            z = -640 + 40 * q; c = np.array([232.0 * e, yy + 90 - 30 * abs(math.sin(math.pi * q / 5)), z])
            if float(np.linalg.norm(c)) < 1100:
                w.plate(c, X, UP, (13, 13, 15), GOLD)
    w.part = "hotel"
    for q in range(11):
        a = 0.40 - q * (math.pi + 0.8) / 10; h = (4, 6, 3, 5, 7, 4, 6, 3, 5, 4, 6)[q]; o = -on_(a, 0, 1); t = np.cross(UP, o)
        for j in range(h):
            for i in range(3):
                c = on_(a, -560 + 62 * j, 930) + t * 62 * (i - 1)
                if float(np.linalg.norm(c)) < 1105:
                    w.plate(c, o, UP, (57, 17, 57), W.BLUE if (i + 2 * j + q) % 5 else GOLD)
        w.plate(on_(a, -560 + 62 * h - 14, 930), UP, t, (60, 14, 200), RUBY)


def sky(w):
    w.part = "thunder cloud"
    r = np.random.default_rng(2)
    for q in range(12):
        a = 0.50 - q * (math.pi + 1.0) / 11; y = 420 + 90 * math.sin(1.9 * q); c = on_(a, y, 890); t = np.cross(UP, on_(a, 0, 1))
        for z in range(4):
            R = (92, 74, 66, 50)[z]; p = c + t * (-90 + 78 * z if z else 0) + UP * (30 if z == 0 else -14)
            for o in W.fibonacci(int(22 * (R / 60) ** 2)):
                if o[1] > -0.55 and o @ on_(a, 0, 1) < 0.4 and float(np.linalg.norm(p + o * R)) < 1125:
                    w.plate(p + o * R, o, np.cross(o, UP + 0.01), (36, 12, 36), W.BLUE)
    w.part = "lightning"
    a = -0.62; c = on_(a, 350, 860); t = np.cross(UP, on_(a, 0, 1)); w.rod([c, c - UP * 130 + t * 50, c - UP * 150 - t * 20, c - UP * 300 + t * 36, c - UP * 322 - t * 30, c - UP * 520 + t * 10], 26, 9, 46, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.8 * t)
    w.part = "bucket of soup on a rope"
    c = np.array([330.0, -330.0, 560.0]); w.rod([c + UP * 60, np.array([250.0, 160.0, 520.0]), np.array([170.0, 530.0, 300.0])], 8, 8, 60, W.BLUE, normal=Z)
    for j in range(3):
        w.ring(c + UP * (28 * j - 30), UP, 42 + 6 * j, 25, 12, 12, JADE)
    w.rod([c + X * 56 * math.cos(g) + UP * (40 + 44 * math.sin(g)) for g in np.linspace(0, math.pi, 8)], 8, 8, 24, GOLD, normal=Z)
    w.part = "seagull"
    for x, y, z, a in ((-560, 60, 520, 0.3), (-430, 250, 620, 0.8), (640, 180, 380, 2.4), (-690, -140, 330, 0.1), (520, -120, 640, 2.8)):
        c = np.array([float(x), float(y), float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f); w.rod([c - f * 40, c + f * 44], 24, 21, 27, W.BLUE, normal=UP); w.plate(c + f * 56, UP, f, (9, 8, 20), GOLD)
        for e in (-1, 1):
            w.rod([c + s * 12 * e, c + s * 62 * e + UP * 36, c + s * 122 * e + UP * 14], 30, 7, 36, W.BLUE, normal=UP, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "small aeroplane with a banner"
    c = np.array([-610.0, 330.0, 430.0]); f = W.unit(-X * 0.35 + Z * 0.9); f = W.unit(X * 0.75 + Z * 0.45); s = np.cross(UP, f)
    w.rod([c - f * 70, c + f * 60], 30, 28, 32, RUBY, normal=UP, taper=lambda t: 0.6 + 0.5 * t)
    for y in (-16, 30):
        w.plate(c + UP * y + f * 18, UP, s, (42, 8, 200), RUBY)
    w.plate(c + f * 76, f, W.unit(UP + s), (9, 7, 92), GOLD)


def build(w):
    gold_ball(w)
    sitter(w)
    town(w)
    sky(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gold ball", "seam", "flat bit and a cushion", "pole", "hole for a thumb", "man on the ball", "cup of coffee", "flag blowing straight out", "sea", "pier", "somebody looking up", "dance hall", "big wheel", "string of lights", "hotel", "thunder cloud", "lightning", "bucket of soup on a rope", "seagull", "small aeroplane with a banner")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Whatkeptyou", "cytoplasm": ("Seabreeze", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Albatross", "element": "Mass", "count": 3},
    {"species": "Flyingfish", "element": "Time", "count": 4},
    {"species": "Marlin", "element": "Charge", "count": 3},
    {"species": "Porpita", "element": "Space", "count": 4},
]
HIVES = []
