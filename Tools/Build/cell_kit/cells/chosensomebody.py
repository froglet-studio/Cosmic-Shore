"""A great hall in a town in Italy, in June 1270, with the roof off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, choose, line

KEY = "chosensomebody"
SEED = 5176
NAME = "You May Come Out When You Have Chosen Somebody"
DESCRIPTION = "There were eighteen of them, in red hats, and they had come to choose a pope. It ought to have taken about a week. After a year and a half people in the town began to notice how much they were eating. So the people locked the door. The eighteen old men did not seem to mind. So then they were only given bread and water, through a hole. They still could not agree. Nine of them could not stand the other nine. Then somebody said, as a joke, they think, that it would be easier for the Holy Ghost to get in if there was not so much roof, and everybody looked at each other, and went and got ladders. They took off every tile. It rained. You can still see the holes in the floor where the old men put their tents up, indoors, and they wrote letters home from there, and put at the top, from the palace with no roof on. One of them was let out, because he was ill, and one of them only said that he was. It took two years and nine months. In the end they picked somebody who was not there. He was not even a priest, and he was in Syria, and nobody had asked him. The first thing that he did was to make a rule about locking the door. The core is the one who is winning. He is wet, and he is very happy to wait."
ORIGIN = {
    "maker": "some people who had to pay for the dinners",
    "today": "if they cannot agree then take off some more roof",
    "needs": "a high round stone hall with tall pointed windows and nothing on top but bare beams, rain coming in, townspeople sitting along the top of the wall with their legs hanging down, some of them passing tiles away, ten striped tents on the floor, old men in long red robes with wide hats having an argument, a table with a cup of votes, puddles, buckets, a locked door with a hole in it and a loaf coming through, and in the middle an enormous cross old man in an enormous red hat with a brim like a wheel and tassels down both sides",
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


def cardinal(w):
    """He is wet, and he is very happy to wait."""
    def skin_(x, y, d):
        if y > 0.50:
            return RUBY
        if d @ FACE < -0.1:
            return W.BLUE if y > -0.45 else RUBY
        if y < -0.80:
            return RUBY
        return GOLD
    w.part = "old man's face"
    coat(w, skin_, 2500, 490)
    w.part = "brim of the hat"
    for R, m, t in ((470, 52, RUBY), (545, 60, RUBY), (620, 68, RUBY), (690, 76, RUBY)):
        for k in range(m):
            g = math.tau * (k + 0.5 * ((R // 5) % 2)) / m; o = on_(g, 0, 1); tilt = W.unit(UP + Z * 0.0); c = on_(g, 372 - 0.00042 * (R - 380) ** 2 + 12 * math.sin(3 * g), R)
            if float(np.linalg.norm(c)) > 500:
                w.plate(c, W.unit(tilt + o * 0.12), o, (math.tau * R / m * 0.93, 8, 70), t)
    for k in range(80):
        g = math.tau * k / 80; w.plate(on_(g, 372 - 0.00042 * 345 ** 2 + 12 * math.sin(3 * g), 736), on_(g, 0, 1), on_(g + math.pi / 2, 0, 1), (24, 22, 53), GOLD)
    w.part = "top of the hat"
    for j in range(4):
        r_ = (330, 318, 270, 170)[j]; w.ring(np.array([0.0, 420.0 + 52 * j, 0.0]), UP, r_, 50, 9, int(math.tau * r_ / 62), RUBY if j else GOLD)
    w.ring(np.array([0.0, 594.0, 0.0]), UP, 70, 90, 24, 9, RUBY, face="axis")
    w.part = "tassel"
    for e in (-1, 1):
        P = [np.array([(560 + 26 * math.sin(3 * t)) * e, 296 - 470 * t, 250.0 + 40 * t]) for t in np.linspace(0, 1, 9)]; w.rod(P, 17, 17, 40, GOLD, normal=Z)
        for row in range(3):
            for q in range(row + 1):
                c = P[-1] + np.array([(q - row / 2) * 62 * 1.0, -34.0 - 92 * row, 0.0]); ball(w, c, 19, UP, GOLD, 14, 10)
                for z in range(5):
                    g = math.tau * z / 5; w.rod([c - UP * 22 + on_(g, 0, 9), c - UP * 62 + on_(g, 0, 18)], 11, 9, 38, GOLD, normal=on_(g, 0, 1))
    w.part = "cross old eye"
    for e in (-1, 1):
        round_eye(w, 0.29 * e, 0.12, ((62, 22, W.BLUE), (38, 22, JADE), (14, 22, RUBY)), 516)
        for k in range(9):
            g = k / 8; p, n = spot(FACE, e * (0.10 + 0.44 * g), 0.235 + 0.10 * g - 0.05 * g * g, 536); w.plate(p, n, X * e + UP * (0.55 - 0.5 * g), (46 - 14 * g, 34, 26), W.BLUE)
        for k in range(6):
            g = -1 + 2 * (k + 0.5) / 6; p, n = spot(FACE, e * 0.29 + 0.13 * g, -0.045 - 0.030 * (1 - g * g), 520); w.plate(p, n, X, (15, 20, 21), RUBY)
    w.part = "nose"
    for k in range(6):
        g = k / 5; p, n = spot(FACE, 0, 0.12 - 0.30 * g, 524 + 50 * math.sin(2.2 * g)); w.plate(p, n, UP, (46 + 34 * g, 40, 28), GOLD)
    w.part = "mouth"
    for k in range(13):
        g = -1 + 2 * (k + 0.5) / 13; p, n = spot(FACE, 0.29 * g, -0.37 + 0.055 * math.cos(1.5 * g) - 0.02, 522); w.plate(p, n, X + UP * -0.35 * g, (20, 24, 21), RUBY)
    for e in (-1, 1):
        for k in range(5):
            p, n = spot(FACE, e * (0.33 + 0.07 * math.sin(0.7 * k)), -0.12 - 0.075 * k, 518); w.plate(p, n, UP, (14, 20, 36), RUBY)


def hall(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        win = k % 4 in (1, 2)
        for j in range(11):
            y = -640 + 106 * j; R = min(1040, math.sqrt(1125 ** 2 - (abs(y) + 55) ** 2) - 12)
            if win and 4 <= j <= 8 - 0:
                continue
            w.part = "wall of the hall"
            w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 15, 101), W.BLUE)
        if k % 4 == 1:
            w.part = "pointed window"; a2 = a + math.pi / n; o2 = on_(a2, 0, 1); t2 = np.cross(UP, o2); base = on_(a2, 0, 1000)
            for e in (-1, 1):
                P = [base + t2 * 150 * e + UP * y for y in np.linspace(-240, 110, 6)] + [base + t2 * e * (150 - 150 * (z ** 1.7)) + UP * (110 + 160 * math.sin(math.pi / 2 * z)) for z in np.linspace(0.2, 0.97, 5)]
                w.rod(P, 26, 30, 62, GOLD, normal=o2)
            w.rod([base + UP * y for y in np.linspace(-240, 230, 9)], 17, 20, 60, GOLD, normal=o2); w.rod([base + t2 * x + UP * -250 for x in np.linspace(-160, 160, 6)], 30, 26, 60, GOLD, normal=o2)
    w.part = "bare beam"
    for z in (-420, -80, 260):
        y = 640.0; h = math.sqrt(1080 ** 2 - y * y - z * z); w.rod([np.array([x, y, float(z)]) for x in np.linspace(-h, h, 21)], 34, 40, 78, W.BLUE, normal=UP)
        for e in (-1, 1):
            w.rod([np.array([e * h * (1 - 0.9 * t), y + 40 + 250 * t, float(z)]) for t in np.linspace(0.05, 0.98, 9) if math.sqrt((h * (1 - 0.9 * t)) ** 2 + (y + 80 + 250 * t) ** 2 + z * z) < 1120], 30, 34, 70, W.BLUE, normal=Z)
    w.part = "stone floor"
    for R in range(80, 800, 86):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (94, 15, 81), W.BLUE)
    w.part = "puddle"
    for x, z in ((-240, 700), (320, 690), (640, 200), (-660, 60)):
        for R in (26, 58, 92):
            w.ring(np.array([float(x), FL + 4, float(z)]), UP, R, 9, 22, max(7, R // 5), JADE)
    w.part = "rain"
    r = np.random.default_rng(8)
    for q in range(170):
        a = r.random() * math.tau; R = 560 + 380 * r.random(); y = -560 + 1300 * r.random(); c = on_(a, y, R)
        if math.sin(a) < 0.70 and 560 < float(np.linalg.norm(c)) < 1090 and not (abs(y - 330) < 90 and R < 790):
            w.plate(c, on_(a, 0, 1), UP + X * 0.12, (7, 7, 58), JADE)


def people(w):
    w.part = "townsman on the wall"
    for q in range(9):
        a = -math.pi / 2 + (q - 4) * 0.42; c = on_(a, 505, 960); f = W.unit(-on_(a, 0, 1)); s = np.cross(UP, f); t = (JADE, GOLD, JADE)[q % 3]
        w.ring(c + UP * 28, UP, 38, 40, 20, 9, t); w.ring(c + UP * 70, UP, 34, 36, 19, 9, t); ball(w, c + UP * 126, 31, UP, W.BLUE, 18, 10); w.ring(c + UP * 152, UP, 34, 14, 14, 9, RUBY)
        for e in (-1, 1):
            w.rod([c + s * 22 * e + f * 34 + UP * 14, c + s * 22 * e + f * 82 + UP * 4, c + s * 22 * e + f * 84 - UP * 74], 22, 22, 40, t, normal=s)
            w.rod([c + s * 46 * e + UP * 78, c + s * 66 * e + UP * 50 + f * 36, c + s * 40 * e + UP * 64 + f * 74], 18, 18, 36, t, normal=UP)
        if q % 2:
            w.plate(c + f * 96 + UP * 74, W.unit(f + UP * 0.4), s, (54, 12, 84), RUBY)
    w.part = "tent"
    for q, (x, z) in enumerate(((720, 250), (-720, 250), (740, -60), (-740, -60), (610, -400), (-610, -400))):
        c = np.array([float(x), FL, float(z)]); col = (JADE, GOLD, JADE)[q % 3]; m = 16
        for k in range(m):
            g = math.tau * (k + 0.5) / m; o = on_(g, 0, 1)
            if q < 4 and k in (4,) and False:
                continue
            tt = col if k % 2 else W.BLUE; w.plate(c + UP * 55 + o * 100, o, UP, (36, 11, 100), tt)
            b0, b1 = c + UP * 112 + o * 112, c + UP * 250 + o * 12
            for z_ in range(2):
                f0 = (z_ + 0.5) / 2; w.plate(b0 + (b1 - b0) * f0, W.unit(o + UP * 0.72), b1 - b0, (40 - 22 * z_ * 1.0, 10, 80), tt)
        ball(w, c + UP * 272, 14, UP, GOLD, 11, 9)
    w.part = "old man having an argument"
    for x, z, fx, fz, h in ((520, 560, -0.6, 0.5, ((0.95, 0.7), (0.4, 0.8))), (350, 760, 0.5, -0.4, ((0.9, 0.5), (0.9, 0.1))), (-520, 560, 0.6, 0.5, ((0.95, 0.9), (0.5, 0.3))), (-370, 770, -0.6, -0.3, ((0.7, 0.9), (0.9, 0.4)))):
        c = np.array([float(x), FL, float(z)]); f = W.unit(X * fx + Z * fz); s = np.cross(UP, f)
        for j in range(5):
            w.ring(c + UP * (22 + 40 * j), UP, (78, 70, 60, 52, 44)[j], 37, 10, (13, 12, 11, 10, 9)[j], RUBY)
        for j, r_ in enumerate((14, 44)):
            pass
        ball(w, c + UP * 246, 34, UP, GOLD, 20, 11); w.ring(c + UP * 232 + f * 12, UP, 32, 34, 12, 8, W.BLUE) if x == 350 else None
        for R, m in ((46, 9), (78, 13)):
            w.ring(c + UP * 284, UP, R, 10, 31, m, RUBY)
        w.ring(c + UP * 306, UP, 32, 30, 12, 8, RUBY)
        for e, (a_, b_) in zip((-1, 1), h):
            w.rod([c + UP * 188 + s * 50 * e, c + UP * (188 + 40 * b_) + s * 70 * e + f * 50 * a_, c + UP * (188 + 110 * b_) + s * 56 * e + f * 110 * a_], 24, 24, 38, RUBY, normal=UP + 0.3 * f)
    w.part = "table with a cup of votes"
    c = np.array([0.0, FL, 770.0]); w.plate(c + UP * 74, UP, X, (92, 13, 176), GOLD)
    for e in (-1, 1):
        for b in (-1, 1):
            w.rod([c + X * 74 * e + Z * 34 * b + UP * 4, c + X * 74 * e + Z * 34 * b + UP * 66], 12, 12, 30, GOLD, normal=Z)
    for j in range(3):
        w.ring(c + UP * (92 + 18 * j), UP, 15 + 7 * j, 17, 10, 7 + j, JADE)
    for q in range(5):
        w.plate(c + X * (-70 + 24 * q if q < 2 else 20 + 22 * (q - 1)) + UP * 85, UP, X + Z * (0.6 * q - 1), (17, 6, 22), W.BLUE)
    w.part = "door with a hole and a loaf"
    c = np.array([0.0, FL + 150, -930.0]); pan(w, c, Z, X, 260, 290, RUBY, 88, 13)
    for e in (-1, 1):
        w.plate(c + UP * 86 * e + Z * 20, Z, X, (20, 14, 270), GOLD)
    w.rod([c + UP * 10 + Z * 20, c + UP * 10 + Z * 100], 50, 34, 38, GOLD, normal=UP)


def build(w):
    cardinal(w)
    people(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "old man's face", "brim of the hat", "top of the hat", "tassel", "cross old eye", "nose", "mouth", "wall of the hall", "pointed window", "bare beam", "stone floor", "puddle", "rain", "townsman on the wall", "tent", "old man having an argument", "table with a cup of votes", "door with a hole and a loaf")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Pendulums", "cytoplasm": ("Drop", "rays"), "sky": "Cloister"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Vulture", "element": "Mass", "count": 3},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "Ram", "element": "Space", "count": 4},
]
HIVES = []
