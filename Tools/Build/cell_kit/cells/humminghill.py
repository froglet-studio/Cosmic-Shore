"""Three floors under a street in Malta, five thousand years ago, with the lamps lit."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "humminghill"
SEED = 5256
NAME = "If You Speak Low the Whole Hill Hums"
DESCRIPTION = "Some men were digging a tank for water under a row of new houses, and one of them put his pick through the ceiling of something. They did not say so until the houses were finished, in case it held things up. It goes down three floors. It is all cut out of the rock, with no metal, with bits of deer horn and flint, and somebody has cut it to look as though it had been built, with door posts, and beams, and a roof with every row of stones a bit further in. There are red spirals painted on it, going all over the ceiling like a plant. In one of the rooms there is a hole in the wall at about the height of your face. If a lady speaks into it then nothing much happens. If a man says something in it, slowly and rather low, then every room in the place says it too, and you can feel it in your teeth. They must have been so pleased. They kept everybody in there, when they had finished with them, about seven thousand people, and there was a lady made of clay, as long as a finger, who is lying on a couch on her side with her hand under her cheek. She is fast asleep. The core is the hum. It has been going for five thousand years, and it only sounds like nothing because you are inside it."
ORIGIN = {
    "maker": "some people with flint and a great deal of time",
    "today": "if you want everybody to hear you then find the right hole and say it low",
    "needs": "a round place cut out of the rock three floors deep, with a ring of doorways on every floor, two posts and a beam to each, and a smaller doorway inside it, red spirals all over the ceiling and winding down between the doors, rows of stone that go further in towards the top, a man with his face in a hole in the wall, rings going out from him and round the core and all the way across, a clay lady asleep on a couch with her hand under her cheek, people standing in the doorways with their hands on the wall to feel it, clay lamps with a small flame, big jars, a goat that has been brought, stairs that stop before the bottom, and at the very top a hole with daylight in it and a man\'s boot, and a pick",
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



FL = -700.0
FLOORS = ((-690.0, 880.0, 15), (-330.0, 935.0, 17), (30.0, 935.0, 17))


def hum(w):
    w.part = "hum"
    def skin(x, y, d):
        r = math.acos(max(-1.0, min(1.0, d[2]))); a = math.atan2(d[1], d[0]); t = (r / 0.42 + a / math.tau) % 1.0
        return RUBY if t < 0.30 else GOLD if t < 0.52 else W.BLUE
    coat(w, skin, 1500, 492, size=(38, 16, 50), along=lambda d: np.cross(Z, d) + 1e-3 * X)
    w.part = "ring of sound"
    for q, (R, z, m) in enumerate(((548, 120, 40), (600, 250, 44), (640, 385, 46), (676, 520, 48))):
        for i in range(m):
            g = math.tau * i / m
            if q > 1 and math.sin(g) < -0.80:
                continue
            o = X * math.cos(g) + UP * math.sin(g); w.plate(o * (R + 9 * math.sin(8 * g)) + Z * z, o, -X * math.sin(g) + UP * math.cos(g), (22 - 3 * q, 12, math.tau * R / m * (0.86 - 0.12 * q)), JADE)


def doorway(w, a, y, R, wide, tall):
    """two posts and a beam, and a smaller one inside it, cut out of the rock"""
    o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1)
    for q, (k, back, t) in enumerate(((1.0, 0, JADE if -400 < y < -200 else GOLD), (0.66, 58, W.BLUE))):
        W2, H = wide * k / 2, tall * k; c = on_(a, y, R + back); w.part = "door post"
        for e in (-1, 1):
            for j in range(3 if q == 0 else 2):
                m = 3 if q == 0 else 2; w.plate(c + s * W2 * e + UP * H * (j + 0.5) / m, o, UP, (30 * k + 6, 44, H / m * 0.95), t)
        w.part = "beam"; w.plate(c + UP * (H + 18 * k), o, s, (36 * k + 4, 52, wide * k + 46 * k), t if q else RUBY)


def spiral(w, c, n, up, r, turns, team, e=1, th=11.0):
    n = W.unit(n); s = W.unit(np.cross(up, n)); up = np.cross(n, s); g = 0.9; P = []
    while g < math.tau * turns:
        R = r * g / (math.tau * turns); P.append(c + (s * math.cos(g) * e + up * math.sin(g)) * R); g += min(0.62, 21.0 / max(R, 8))
    for a, b in zip(P, P[1:]):
        w.plate((a + b) / 2, n, W.unit(b - a), (th, 8, float(np.linalg.norm(b - a)) * 0.94), team)


def rooms(w):
    r = np.random.default_rng(3000)
    for f, (y, R, n) in enumerate(FLOORS):
        for k in range(n):
            a = math.tau * (k + 0.5) / n + 0.09 * f
            if math.sin(a) > 0.80:
                continue
            R2 = min(R, math.sqrt(1135 ** 2 - (max(abs(y), abs(y + 330)) + 20) ** 2)); wd = math.tau * R2 / n; o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); doorway(w, a, y + 14, R2 - 24, wd * 0.56, 218); w.part = "cut rock"
            for e in (-1, 1):
                for j in range(3):
                    w.plate(on_(a, y + 60 + 100 * j, R2 + 6) + s * e * wd * 0.41, W.unit(o + 0.12 * s * r.uniform(-1, 1)), UP, (wd * 0.17, 26, 95), W.BLUE)
            w.plate(on_(a, y + 312, R2 - 6), o, s, (58, 34, wd * 0.95), W.BLUE)
            w.part = "red spiral"; spiral(w, on_(a + math.pi / n, y + 172, R2 - 40), -on_(a + math.pi / n, 0, 1), UP, 40, 2.2, RUBY, 1 if k % 2 else -1, 8.0)
            w.part = "ledge"; w.plate(on_(a, y - 4, R2 - 66), UP, s, (92, 18, wd * 0.94), W.BLUE)
            if (k * 5 + f) % 4 == 0:
                w.part = "somebody with a hand on the wall"; man(w, on_(a, y + 8, R2 - 74) + s * wd * 0.36, W.unit(-o + s * 0.4), (JADE, GOLD, RUBY)[(k + f) % 3], 0.50, GOLD if (k + f) % 3 != 1 else JADE, ((0.2, 0.9), (0.2, -0.5)), W.BLUE)
            elif (k * 5 + f) % 4 == 1:
                w.part = "clay lamp"; c = on_(a, y + 12, R2 - 70) + s * wd * 0.34; w.ring(c + UP * 8, UP, 20, 18, 9, 8, GOLD); w.plate(c + UP * 36, o, UP, (13, 10, 36), RUBY); w.plate(c + UP * 30 + s * 9, o, W.unit(UP + s * 0.3), (8, 8, 24), GOLD)
            elif (k * 5 + f) % 4 == 2:
                w.part = "big jar"; c = on_(a, y + 10, R2 - 72) - s * wd * 0.36
                for j, q in enumerate((22, 34, 36, 26, 18)):
                    w.ring(c + UP * (12 + 21 * j), UP, q, 20, 8, 9, JADE if j == 2 else RUBY)
    w.part = "roof that goes further in"
    for q in range(6):
        y = 404 + 78 * q; R = 900 * math.cos(0.17 * q) ** 1.35 - 34 * q; R = min(R, math.sqrt(1130 ** 2 - (y + 45) ** 2)); n = max(12, int(math.tau * R / 160))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.72:
                continue
            w.plate(on_(a, y, R), W.unit(on_(a, 0.25 * q, 1)), UP, (math.tau * R / n * 0.95, 34, 74), GOLD if q % 3 == 2 else W.BLUE)
            if q in (1, 3) and k % 2 == 0:
                w.part = "red spiral"; spiral(w, on_(a, y, R - 28), W.unit(-on_(a, 0.25 * q, 1)), UP, 62, 2.6, RUBY, 1 if k % 4 else -1, 11.0); w.part = "roof that goes further in"
    w.part = "floor of the bottom room"
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = 118.0 * i, 118.0 * j
            if x * x + z * z < 770 ** 2:
                w.plate(np.array([x, FL - 6 + 5 * math.sin(i + 2 * j), z]), UP, Z, (114, 18, 114), W.BLUE)
    w.part = "stairs that stop"
    for i in range(9):
        a = 0.50 - 0.052 * i; w.plate(on_(a, -640 + 34 * i, 770 + 4 * i), UP, on_(a, 0, 1), (46, 28, 110), JADE)


def others(w):
    w.part = "wall with the hole in it"; c = np.array([-520.0, -430.0, 640.0]); n = W.unit(np.array([0.55, 0, 0.62])); s = np.cross(UP, n)
    for i in range(-2, 3):
        for j in range(-3, 3):
            if (i, j) in ((0, 1), (0, 0)):
                continue
            w.plate(c + s * 62 * i + UP * (62 * j + 31), n, UP, (59, 34, 59), W.BLUE)
    w.ring(c + UP * 60, n, 58, 40, 14, 14, RUBY); w.part = "man with his face in the hole"
    p, f, u, d = man(w, c + n * 150 - UP * 262, -n, GOLD, 0.98, JADE, ((0.8, 0.0), (0.8, 0.0)), RUBY)
    w.part = "ring from the hole"
    for q in range(5):
        R = 74 + 46 * q; m = 14 + 4 * q
        for i in range(m):
            g = math.tau * i / m; o = s * math.cos(g) + UP * math.sin(g); w.plate(c + UP * 60 - n * (40 + 46 * q) + o * R, o, -s * math.sin(g) + UP * math.cos(g), (15, 9, math.tau * R / m * 0.8), JADE)
    w.part = "clay lady asleep"
    c = np.array([90.0, FL + 40, 520.0]); d = X; f = Z
    for i in range(5):
        w.plate(c + d * (-160 + 80 * i) - UP * 12, UP, d, (150, 24, 76), RUBY)
    for e in (-1, 1):
        for b in (-1, 1):
            w.plate(c + d * 150 * e + f * 54 * b - UP * 36, UP, d, (24, 26, 24), RUBY)
    q = c + UP * 18
    for i, (x, h, wd) in enumerate(((104, 62, 60), (64, 58, 70), (20, 70, 92), (-26, 104, 118), (-72, 96, 112), (-112, 60, 74), (-146, 40, 50))):
        w.plate(q + d * x + UP * h * 0.5, W.unit(f + UP * 0.35), UP, (44, wd * 0.66, h), GOLD if i != 2 else JADE)
        if 2 <= i <= 5:
            w.plate(q + d * x + UP * (h * 0.35) + f * wd * 0.42, W.unit(f + UP * 0.5), d, (h * 0.62, 11, 42), JADE)
    ball(w, q + d * 148 + UP * 46, 34, UP, GOLD, 22, 12); w.rod([q + d * 92 + UP * 40 + f * 34, q + d * 124 + UP * 14 + f * 40, q + d * 150 + UP * 14 + f * 34], 20, 20, 34, GOLD, normal=f)
    for i in range(7):
        w.plate(q + d * 158 + UP * (62 + 6 * i) - f * (14 + 6 * i), W.unit(d + UP * 0.2), f, (10, 9, 34), RUBY)
    for e in (0, 1):
        w.plate(q + d * (146 + 12 * e) + UP * 46 + f * 39, f, d, (6, 7, 14), RUBY)
    w.part = "goat that has been brought"
    c = np.array([420.0, FL + 10, 640.0]); f = W.unit(np.array([-0.55, 0, 0.7])); s = np.cross(UP, f)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + f * 36 * a + s * 18 * b + UP * 34, f, UP, (15, 15, 66), JADE)
    for i in range(3):
        w.plate(c + f * (-36 + 36 * i) + UP * 92, UP, f, (52, 52, 34), JADE)
    w.rod([c + f * 52 + UP * 104, c + f * 74 + UP * 142], 24, 22, 26, JADE, normal=s); w.plate(c + f * 92 + UP * 148, W.unit(UP + f * 0.4), f, (22, 24, 46), JADE)
    for e in (-1, 1):
        w.rod([c + f * 72 + UP * 166 + s * 8 * e, c + f * 58 + UP * 196 + s * 14 * e, c + f * 28 + UP * 206 + s * 20 * e], 9, 9, 22, GOLD, normal=s); w.plate(c + f * 100 + UP * 156 + s * 13 * e, s, f, (8, 7, 10), RUBY)
    w.rod([c + f * 108 + UP * 128, c + f * 106 + UP * 104], 9, 7, 22, RUBY, normal=s); man(w, c - f * 84 - s * 50, f, RUBY, 0.62, GOLD, ((0.8, 0.0), (0.2, -0.5)), W.BLUE)
    w.part = "hole with daylight in it"; w.ring(UP * 886, UP, 128, 52, 26, 18, GOLD)
    for k in range(12):
        a = math.tau * k / 12
        w.plate(on_(a, 960, 150), on_(a, 0.6, 1), UP, (60, 20, 90), JADE)
    w.part = "man\'s boot"; c = np.array([40.0, 850, 40.0]); w.rod([c + UP * 200, c + UP * 40], 46, 46, 50, W.BLUE, normal=Z); w.plate(c + Z * 26 + UP * 6, UP, Z, (46, 34, 112), RUBY); w.part = "pick"; w.rod([np.array([-70.0, 1010, 20]), np.array([-60.0, 800, 70])], 14, 14, 52, GOLD, normal=X); w.rod([np.array([-130.0, 820, 90.0]), np.array([-60.0, 790, 74.0]), np.array([10.0, 812, 90.0])], 20, 16, 36, W.BLUE, normal=Z)


def build(w):
    hum(w)
    others(w)
    rooms(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hum", "ring of sound", "door post", "beam", "cut rock", "red spiral", "ledge", "somebody with a hand on the wall", "clay lamp", "big jar", "roof that goes further in", "floor of the bottom room", "stairs that stop", "wall with the hole in it", "man with his face in the hole", "ring from the hole", "clay lady asleep", "goat that has been brought", "hole with daylight in it", "man\'s boot", "pick")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Skulls", "cytoplasm": ("Spore", "rings"), "sky": "Callboxes"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
