"""The inside of a trunk in a small room in Paris, in the winter of 1911, and it has got a false bottom."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "nothingbutshoes"
SEED = 5184
NAME = "There Is Nothing in There but Shoes"
DESCRIPTION = "He had made the glass box that she was in, so he knew how the screws went. On the Sunday night he hid in a cupboard with the easels. On the Monday they were shut. He took her off the four nails, and out of the frame, and she was only a plank, about as big as a tea tray. He put her under his smock. The door at the bottom was locked, and he sat on the stairs, and a plumber came along and let him out. Nobody noticed all that day. Nobody noticed until eleven o'clock on the Tuesday, and even then a guard said that she was very likely upstairs, having her photograph taken. They shut the frontiers. They arrested a poet. They asked a young painter some questions, and he cried. More people came to see the wall than had ever come to see her. They queued for hours, and looked at four nails, and some of them left flowers. And the police did call on him. They called on everybody who had worked there. They sat in his room, and they wrote it all down, that he had been at home, and they rested the paper on the trunk. She was in there for two years, under his shoes, next to the stove, so as to keep her dry. The core is her. She has always looked as if she was about to say something, and it turns out that it was this."
ORIGIN = {
    "maker": "a man who had made the glass",
    "today": "if you want to hide something then put your shoes on it",
    "needs": "the inside of a wooden trunk with iron corners and brass nails and wallpaper on the lid with small flowers, light coming in at the keyhole and in a line along the edge, a red cloth folded back, shoes and one boot, a mandolin with a broken string, a hammer, screws, paint brushes, a folded shirt, a hat, a love letter tied up with string, four nails, a mouse who has been in here longer than she has, and in the middle a calm round face with long dark hair and no eyebrows and a road winding away behind her",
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



FL = -640.0
FACE = Z


def lady(w):
    """She has always looked as if she was about to say something."""
    def skin_(x, y, d):
        if d @ FACE < -0.05:
            return W.BLUE
        q = (x / (0.50 - 0.10 * (y < 0) * -y)) ** 2 + ((y - 0.02) / 0.66) ** 2
        if q < 1:
            return GOLD
        if y < -0.56 and abs(x) < 0.34:
            return GOLD
        if abs(x) < 0.74 + 0.12 * math.sin(9 * y) * 0.3 and y < 0.86:
            return RUBY
        return JADE if y < 0.24 + 0.10 * math.sin(6 * x) else W.BLUE
    w.part = "calm face"
    coat(w, skin_, 2450, 490)
    w.part = "long dark hair"
    for e in (-1, 1):
        for q in range(4):
            P = [spot(FACE, e * (0.02 + (0.52 + 0.07 * q) * math.sin(min(1.55, 1.9 * t + 0.12)) + 0.018 * math.sin(16 * t + q)), 0.74 + 0.03 * q - 1.45 * t ** 1.25, 514 + 6 * (q % 2))[0] for t in np.linspace(0, 1, 17)]
            for a, b in zip(P, P[1:]):
                w.plate((a + b) / 2, W.unit(a + b), b - a, (24, 20, 0.93 * float(np.linalg.norm(b - a))), RUBY)
    w.part = "veil"
    for e in (-1, 1):
        for k in range(12):
            g = (k + 0.5) / 12; p, n = spot(FACE, e * 0.56 * math.sin(1.5 * g), 0.66 - 0.36 * g ** 2, 530); w.plate(p, n, X * e + UP * (-0.2 - 1.1 * g), (8, 12, 40), JADE)
    w.part = "eye"
    for e in (-1, 1):
        for k in range(8):
            g = -1 + 2 * (k + 0.5) / 8
            p, n = spot(FACE, e * 0.215 + 0.105 * g, 0.155 + 0.050 * (1 - g * g), 516); w.plate(p, n, X + UP * -0.9 * g, (13, 20, 17), RUBY)
            p, n = spot(FACE, e * 0.215 + 0.100 * g, 0.125 - 0.026 * (1 - g * g), 514); w.plate(p, n, X + UP * 0.5 * g, (8, 18, 16), RUBY)
        p, n = spot(FACE, e * 0.215 - 0.028, 0.142, 512); w.ring(p, n, 16, 18, 15, 7, JADE)
        for g in (-0.066, 0.056):
            p, n = spot(FACE, e * 0.215 + g, 0.138, 510); w.plate(p, n, UP, (20, 14, 24), W.BLUE)
    w.part = "nose"
    for k in range(6):
        g = k / 5; p, n = spot(FACE, 0.0, 0.14 - 0.27 * g, 512 + 34 * g); w.plate(p, W.unit(n + UP * 0.2), UP, (24 + 22 * g, 26, 24), GOLD)
    for e in (-1, 1):
        p, n = spot(FACE, e * 0.050, -0.145, 520); w.plate(p, n, X, (15, 22, 20), RUBY)
    w.part = "very small smile"
    for k in range(11):
        g = -1 + 2 * (k + 0.5) / 11; p, n = spot(FACE, 0.165 * g, -0.268 + 0.034 * abs(g) ** 2.2, 520); w.plate(p, n, X + UP * 0.45 * g * abs(g), (10, 22, 16), RUBY)
        if abs(g) < 0.6:
            p, n = spot(FACE, 0.15 * g, -0.318 + 0.02 * g * g, 518); w.plate(p, n, X, (13, 20, 15), RUBY)
    w.part = "road behind her"
    for k in range(22):
        t = k / 21; p, n = spot(FACE, 0.90 + 0.13 * math.sin(7 * t) * (1 - 0.5 * t), -0.42 + 0.70 * t, 516); p2, _ = spot(FACE, 0.90 + 0.13 * math.sin(7 * t + 0.33) * (1 - 0.5 * t), -0.385 + 0.70 * t, 516); w.plate(p, n, p2 - p, (30 - 17 * t, 16, 25), GOLD)
    w.part = "plank that she is painted on"
    for e in (-1, 1):
        w.rod([np.array([575.0 * e, y, -120.0]) for y in np.linspace(-600, 680, 19)], 34, 40, 66, GOLD, normal=Z)
        if e > 0:
            w.rod([np.array([x, 690.0, -120.0]) for x in np.linspace(-560, 560, 17)], 34, 40, 66, GOLD, normal=Z)


def trunk(w):
    """He put up shelves. He did a very good job of this."""
    w.part = "board of the trunk"
    n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(4):
            y0 = -590 + 172 * j; R = min(1000, math.sqrt(1120 ** 2 - (abs(y0) + 86) ** 2) - 14); w.plate(on_(a, y0, R), o, UP, (math.tau * R / n * 0.95, 18, 164), W.BLUE)
    w.part = "iron band"
    for y, R in ((-420, 960), (100, 968)):
        for k in range(56):
            a = math.tau * k / 56
            if math.sin(a) < 0.76:
                w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (44, 13, math.tau * R / 56 * 0.93), RUBY)
                if k % 2:
                    w.plate(on_(a, y, R - 15), on_(a, 0, 1), UP, (17, 14, 17), GOLD)
    w.part = "lid with flowers on"
    for j in range(5):
        la = 0.30 + 0.20 * j; m = max(8, int(38 * math.cos(la)))
        for k in range(m):
            g = math.tau * (k + 0.5 * (j % 2)) / m; d = on_(g, math.sin(la), math.cos(la))
            if d[2] > 0.66:
                continue
            w.plate(d * 1095, d, np.cross(UP, d), (205, 13, math.tau * 1095 * math.cos(la) / m * 0.95), W.BLUE)
            if (k + j) % 2 == 0:
                s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
                for z in range(5):
                    h = math.tau * z / 5; w.plate(d * 1074 + (s * math.cos(h) + u * math.sin(h)) * 24, d, s * math.cos(h) + u * math.sin(h), (19, 8, 27), JADE if j % 2 else RUBY)
                w.plate(d * 1070, d, u, (14, 12, 14), GOLD)
    w.part = "line of light"
    for k in range(60):
        a = math.tau * k / 60
        if math.sin(a) < 0.72:
            w.plate(on_(a, 212, 1030), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (13, 13, 100), JADE)
    w.part = "keyhole"
    a = -0.18; c = on_(a, -120, 962); o = -on_(a, 0, 1); t = np.cross(UP, o); pan(w, c, o, UP, 190, 130, GOLD, 64, 12); w.ring(c + o * 14 + UP * 22, o, 24, 12, 14, 10, JADE)
    for j in range(4):
        w.plate(c + o * 14 - UP * (10 + 15 * j), o, t, (13, 13, 17 + 6 * j), JADE)
    for q in range(5):
        w.rod([c + o * (40 + 45 * z) + (UP * (q - 2) + t * math.sin(2 * q)) * (6 + 9 * z) for z in range(6)], 7, 7, 40, JADE, normal=UP)


def things_(w):
    r = np.random.default_rng(17)
    w.part = "red cloth"
    for i in range(-10, 11):
        for j in range(-9, 10):
            x, z = 78.0 * i, 78.0 * j; R = math.hypot(x, z)
            if R < 830:
                h = 14 * math.sin(0.013 * x + 1.1 * math.sin(0.01 * z)) + 10 * math.cos(0.018 * z); w.plate(np.array([x, FL + h - 24, z]), UP + X * -0.18 * math.cos(0.013 * x), X, (72, 11, 74), RUBY if R > 560 and (i + j) % 2 else W.BLUE)
    w.part = "shoe"
    for x, z, a in ((-430, 640, 0.5), (-560, 520, 0.8), (440, 660, 2.4), (690, 250, 3.6), (-740, 160, 0.2)):
        c = np.array([float(x), FL + 14, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for k in range(6):
            w.plate(c + f * (-94 + 38 * k), UP, f, ((52, 50, 48, 62, 70, 54)[k], 15, 36), GOLD)
        for k in range(5):
            h = (74, 70, 52, 40, 30)[k]; w.ring(c + f * (-84 + 40 * k) + UP * (h * 0.52 + 8), f, h * 0.52, 36, 14, 9, JADE)
        for k in range(3):
            w.plate(c + f * (-8 + 26 * k) + UP * (66 - 13 * k), UP + f * 0.4, s, (9, 9, 46), W.BLUE)
        w.plate(c - f * 80 - UP * 16, UP, f, (50, 18, 42), RUBY)
    w.part = "mandolin"
    c = np.array([-700.0, FL + 250, -170.0]); f = W.unit(X * 0.7 + Z * 0.7); s = np.cross(UP, f); u = W.unit(UP + s * 0.25); s = np.cross(u, f)
    for i in range(-4, 5):
        for j in range(-5, 6):
            q = (i / 3.9) ** 2 + ((j + 0.35 * abs(i) * 0.4) / 5.0) ** 2
            if q < 1 and i * i + (j - 1) ** 2 > 2.2:
                w.plate(c + s * 32 * i + u * 32 * j, f, u, (30, 13, 30), GOLD)
    w.ring(c + u * 32 + f * 6, f, 50, 12, 11, 12, RUBY); w.rod([c + u * 160, c + u * 420], 34, 20, 44, RUBY, normal=f); w.plate(c + u * 452, f, u, (62, 18, 74), GOLD)
    for k in range(4):
        w.rod([c - u * 120 + s * (-15 + 10 * k) + f * 18, c + u * 420 + s * (-9 + 6 * k) + f * 18], 4, 4, 60, JADE, normal=f)
    w.part = "hammer"
    c = np.array([270.0, FL + 16, 720.0]); v = W.unit(X * 0.5 - Z * 0.6); w.rod([c, c + v * 230], 20, 18, 56, GOLD, normal=UP); w.rod([c - v * 14 - np.cross(UP, v) * 62, c - v * 14 + np.cross(UP, v) * 62], 42, 40, 40, JADE, normal=UP)
    w.part = "one of the four nails"
    for q in range(4):
        c = np.array([-190.0 + 62 * q, FL + 10, 790.0 - 24 * (q % 2)]); v = W.unit(X * math.cos(1.9 * q) + Z * math.sin(1.9 * q)); w.rod([c - v * 28, c + v * 28], 9, 9, 28, JADE, normal=UP); w.plate(c - v * 34, v, UP, (22, 8, 22), JADE)
    w.part = "paint brush"
    for q in range(5):
        c = np.array([650.0, FL + 20, -250.0 - 34 * q]); u = W.unit(UP * 1.0 + X * 0.22 - Z * 0.05 * q); w.rod([c, c + u * (260 + 24 * (q % 3))], 13, 13, 58, GOLD if q % 2 else JADE, normal=Z); w.plate(c + u * (300 + 24 * (q % 3)), Z, u, (26, 15, 62), RUBY)
    w.part = "hat"
    c = np.array([720.0, FL + 26, -10.0]);
    for R in (84, 118):
        w.ring(c, UP, R, 11, 33, int(R / 6), W.BLUE)
    for j in range(3):
        w.ring(c + UP * (20 + 34 * j), UP, 66 - 3 * j, 31, 15, 13, JADE if j == 0 else W.BLUE)
    w.part = "letter tied up with string"
    c = np.array([560.0, FL + 20, 480.0]); f = on_(0.6, 0, 1); w.plate(c, UP, f, (100, 17, 150), W.BLUE); w.plate(c + UP * 12, UP, f, (8, 8, 154), GOLD); w.plate(c + UP * 12, UP, np.cross(UP, f), (8, 8, 104), GOLD)
    w.part = "mouse who was here first"
    c = np.array([60.0, FL + 34, 800.0]); f = W.unit(-X * 0.5 + Z); s = np.cross(UP, f); ball(w, c, 34, UP, JADE, 18, 11); ball(w, c + f * 38 + UP * 14, 20, UP, JADE, 13, 9)
    for e in (-1, 1):
        w.ring(c + f * 30 + UP * 44 + s * 18 * e, f, 12, 8, 9, 8, GOLD)
    w.rod([c - f * 38, c - f * 80 - UP * 14, c - f * 110 + s * 34 - UP * 14], 8, 8, 24, GOLD, normal=UP)


def build(w):
    lady(w)
    things_(w)
    trunk(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "calm face", "long dark hair", "veil", "eye", "nose", "very small smile", "road behind her", "plank that she is painted on", "board of the trunk", "iron band", "lid with flowers on", "line of light", "keyhole", "red cloth", "shoe", "mandolin", "hammer", "one of the four nails", "paint brush", "hat", "letter tied up with string", "mouse who was here first")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Dollshouse", "cytoplasm": ("Laundry", "streams"), "sky": "Attic"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
