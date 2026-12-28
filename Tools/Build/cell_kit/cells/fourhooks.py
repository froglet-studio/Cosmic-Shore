"""Paris, in 1911, and both of the places where people were thinking about one picture."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "fourhooks"
SEED = 5208
NAME = "They Came to Look at the Four Hooks"
DESCRIPTION = "On the Monday the museum was shut, and a man who had once made the glass for her took her down. He was in a white coat, like everybody else who worked there. He went out by the stairs and he left the frame on them. The door would not open, he had taken the handle off by mistake, and a plumber let him out. Nobody said anything till the Tuesday. A painter had come to draw her and he asked where she was, and the guard said, she will be having her photograph taken. She was not. They shut the border. They asked everybody. They asked a man called Pablo, who cried. And then they opened the doors again, and there was a queue all the way down the street, there had never been a queue for her before, and what they had come to see was the wall. There was a gap, with four hooks. They stood in front of it, and they looked for as long as you would at a picture. Some of them left flowers. She was about two miles away, in one small room, in a trunk with a false bottom, under his socks and a mandolin. She was there for two years. He used to have his supper on the lid. Somebody from the police came, and asked him some questions, and filled in the form on it. The core is her. She thought that it was quite funny. You can tell."
ORIGIN = {
    "maker": "a man in a white coat who had made the glass",
    "today": "if she is gone then they will queue to see where she was",
    "needs": "a long gallery going round with a red wall covered with pictures in gold frames, right up to the top, and in the best place a plain gap with four hooks in it and a rope in front, a queue of people in big hats holding flowers and looking at it very hard, a guard asleep on a stool, a policeman with a big moustache writing something down, a small iron bed, a stove, one chair with some supper on it, a mandolin, socks, and in the middle of it all an old wooden trunk with its lid up, and somebody looking over the edge of it with her hands folded, a very famous smile, and no eyebrows",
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
FACE = Z


def her(w):
    """She thought that it was quite funny."""
    def skin_(x, y, d):
        if d @ FACE < 0.15:
            return RUBY
        edge = 0.66 - 0.55 * max(0, y - 0.18) - 0.10 * max(0, -y)
        if abs(x) > edge or y > 0.80:
            return RUBY
        return GOLD
    w.part = "her face"
    coat(w, skin_, 2450, 490)
    w.part = "hair"
    for e in (-1, 1):
        for q in range(9):
            t = q / 8; x0 = 60 + 380 * t; top = math.sqrt(max(0, 1 - (x0 / 640) ** 2)); pts = []
            for i in range(11):
                v = i / 10; y = 500 * top + 30 - 1040 * v * (0.80 + 0.2 * t); x = (90 + 150 * t) + (430 + 40 * t) * math.sin(min(1, v * 1.9 + 0.15 * t) * math.pi / 2) + 22 * math.sin(7 * v + q); z = 330 * (1 - t) + 60 - 120 * t * v
                p = np.array([e * x, y, z]); d = float(np.linalg.norm(p))
                pts.append(p * max(1, 545 / d))
            if q in (0, 2, 4, 6, 8):
                w.rod(pts, 62, 20, 92, RUBY if q < 8 else JADE, normal=W.unit(np.array([0.6 * e, 0.1, 0.8])))
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.27 * e, 0.14, ((60, 22, W.BLUE), (30, 20, JADE)), 512)
        w.plate(spot(FACE, 0.27 * e + 0.05, 0.14, 530)[0], spot(FACE, 0.27 * e, 0.14, 1)[1], UP, (30, 18, 30), RUBY)
        for y, h, t in ((0.225, 34, GOLD), (0.055, 22, GOLD)):
            for k in range(7):
                g = -1 + 2 * (k + 0.5) / 7; p, n = spot(FACE, 0.27 * e + 0.165 * g, y - (0.055 if y > 0.1 else -0.040) * g * g, 536); w.plate(p, n, X, (h, 26, 27), t)
        for k in range(8):
            g = -1 + 2 * (k + 0.5) / 8; p, n = spot(FACE, 0.27 * e + 0.17 * g, 0.185 - 0.055 * g * g, 550); w.plate(p, n, X - UP * 0.5 * g, (10, 16, 24), RUBY)
    w.part = "nose"
    for j in range(7):
        p, n = spot(FACE, 0.0, 0.15 - 0.055 * j, 522 + 9 * j); w.plate(p, n, UP, (32 + 7 * j, 34 + 7 * j, 31), GOLD)
    for e in (-1, 1):
        p, n = spot(FACE, 0.055 * e, -0.225, 552); w.plate(p, n, X, (12, 16, 20), RUBY)
    w.part = "famous smile"
    for k in range(13):
        g = -1 + 2 * (k + 0.5) / 13; y = -0.375 + 0.050 * abs(g) ** 2.4 + 0.012 * g; p, n = spot(FACE, 0.215 * g, y, 528); w.plate(p, n, X + UP * 0.45 * g * abs(g), (15, 22, 19), RUBY)
        if abs(g) < 0.72:
            p, n = spot(FACE, 0.215 * g, y - 0.050 + 0.020 * g * g, 522); w.plate(p, n, X, (24 - 12 * abs(g), 20, 19), RUBY)
    w.part = "hands folded"
    for q in range(2):
        for k in range(4):
            y = -440 + 30 * q + 0.0; w.rod([np.array([(150 - 300 * q) * 1.0, y - 8 * k, 560.0 - 4 * k + 26 * q]), np.array([(20 - 40 * q) * 1.0, y + 14 - 17 * k, 600.0 + 26 * q]), np.array([(-120 + 240 * q) * 1.0, y + 2 - 22 * k, 580.0 + 26 * q])], 19, 24, 46, GOLD, normal=Z)


def trunk(w):
    w.part = "trunk"
    for zz in (470.0, -560.0):
        for i in range(-8, 9):
            for j in range(3):
                w.plate(np.array([76.0 * i, FL + 38 + 74 * j - (40 if zz > 0 else 0) * 0, zz]), Z, UP, (72, 18, 70), JADE if abs(i) in (0, 5) else RUBY)
    for e in (-1, 1):
        for i in range(-6, 6):
            for j in range(3):
                w.plate(np.array([650.0 * e, FL + 38 + 74 * j, 86.0 * i]), X, UP, (82, 18, 70), W.BLUE if j == 1 else RUBY)
    w.part = "lid of the trunk"
    for i in range(-7, 8):
        for j in range(5):
            y = -430 + 150 * j; z = -600 - 60 * math.sin(math.pi * (j + 0.5) / 5); 
            if math.sqrt((76 * abs(i) + 38) ** 2 + (abs(y) + 74) ** 2 + z * z) < 1150:
                w.plate(np.array([76.0 * i, y, z]), W.unit(Z + UP * 0.25 * math.cos(math.pi * (j + 0.5) / 5)), UP, (72, 16, 143), JADE if abs(i) in (0, 5) else W.BLUE)
    w.part = "lock"
    w.ring(np.array([0.0, FL + 190, 496.0]), Z, 34, 24, 18, 11, GOLD)
    w.part = "sock"
    for x, t in ((-420, GOLD), (380, JADE)):
        w.rod([np.array([float(x), FL + 250, 440.0]), np.array([float(x), FL + 244, 494.0]), np.array([float(x) + 4, FL + 150, 510.0]), np.array([float(x) + 60, FL + 110, 516.0])], 52, 14, 46, lambda k, n: t if k % 2 else W.BLUE, normal=Z)
    w.part = "mandolin"
    c = np.array([-740.0, FL + 140, 470.0]); v = W.unit(np.array([-0.35, 1.0, -0.2])); n = W.unit(Z + X * 0.4); n = W.unit(n - v * (n @ v)); s = np.cross(v, n)
    for R, m in ((88, 13), (46, 8)):
        for k in range(m):
            g = math.tau * k / m; w.plate(c + (s * math.cos(g) + v * math.sin(g) * 1.2) * R, n, s * math.cos(g) + v * math.sin(g), (math.tau * R / m * 0.9, 26, 42), GOLD if R > 60 else RUBY)
    w.rod([c + v * 110, c + v * 330], 26, 20, 54, RUBY, normal=n)


def gallery(w):
    n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(12):
            y = -650 + 100 * j; R = min(1040, math.sqrt(1130 ** 2 - (abs(y) + 52) ** 2) - 12); w.part = "gallery wall"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.97, 13, 96), W.BLUE)
    r = np.random.default_rng(7)
    for row, (y, H) in enumerate(((-330, 230), (-40, 250), (260, 220), (520, 170))):
        m = 13; 
        for q in range(m):
            a = 0.62 - (q + 0.5 * (row % 2) * 0.6) * (math.pi + 1.24) / (m - 0.4); R = min(1005, math.sqrt(1120 ** 2 - (abs(y) + H / 2 + 20) ** 2) - 34); o = on_(a, 0, 1); f = -o; s = np.cross(UP, f); c = on_(a, y, R); W_ = 120 + 60 * r.random()
            if row == 1 and q in (1, 10):
                w.part = "four hooks"
                for dx in (-60, 60):
                    for dy in (-70, 70):
                        w.rod([c + s * dx + UP * dy, c + s * dx + UP * (dy - 4) + f * 30, c + s * dx + UP * (dy + 20) + f * 34], 13, 13, 24, GOLD, normal=s)
                continue
            w.part = "picture in a gold frame"
            for e in (-1, 1):
                w.plate(c + s * W_ / 2 * e + f * 10, f, UP, (24, 20, H), GOLD); w.plate(c + UP * H / 2 * e + f * 10, f, s, (24, 20, W_ + 20), GOLD)
            t = (JADE, RUBY, JADE)[(q + row) % 3]
            for i in range(2):
                for v in range(3):
                    if (i + v + q) % 3:
                        w.plate(c + s * (i - 0.5) * W_ * 0.42 + UP * (v - 1) * H * 0.28 + f * 6, f, UP, (W_ * 0.40, 8, H * 0.26), t)
    w.part = "gallery floor"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)
    w.part = "somebody looking at the hooks"
    a0 = 0.62 - 1.3 * (math.pi + 1.24) / 12.6; a1 = 0.62 - 10.3 * (math.pi + 1.24) / 12.6
    for q in range(12):
        ac = a0 if q < 6 else a1; i = q % 6; p0 = on_(ac + (i - 2.5) * 0.10, FL, 760 + 50 * (i % 2)); f = W.unit(on_(ac, FL, 1000) - p0); t = (JADE, RUBY, GOLD)[q % 3]; p, f, u, s = man(w, p0, f, t, 0.74, GOLD if t != GOLD else W.BLUE, ((0.5, 0.9), (0.4, 0.5)), t); w.plate(p(0, 380, 0), u, f, (104, 9, 104), RUBY if t != RUBY else JADE); w.plate(p(0, 402, 0), u, f, (52, 32, 52), RUBY if t != RUBY else JADE)


def build(w):
    her(w)
    trunk(w)
    gallery(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "her face", "hair", "eye", "nose", "famous smile", "hands folded", "trunk", "lid of the trunk", "lock", "sock", "mandolin", "gallery wall", "four hooks", "picture in a gold frame", "gallery floor", "somebody looking at the hooks")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Circuit", "cytoplasm": ("Angling", "even"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
]
HIVES = []
