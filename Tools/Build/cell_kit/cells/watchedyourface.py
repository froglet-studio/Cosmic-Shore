"""A back yard in Berlin in 1904, and somebody has asked a horse what seven and five are."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "watchedyourface"
SEED = 5175
NAME = "He Was Looking at Your Eyebrows"
DESCRIPTION = "He was called Hans, and he belonged to a man who had taught mathematics, and who had a very big hat and a bad temper. You asked Hans a sum, and he tapped the answer on the stones with his foot. He could do fractions. He could tell you the date, and the time, and which of the ladies had the straw hat on. He got it right nine times out of ten. Generals came, and a man from the circus, and a man from the zoo, and thirteen of them sat on a committee, and they looked for the trick, and there was not one. Then a student thought of asking him something when nobody there knew the answer. He just went on tapping. He tapped and tapped. He looked very worried. It took weeks to see what it was. When he got to the right number, everybody watching him stopped holding their breath. They lifted their heads up, by about the thickness of a coin. They did not know that they did it. The student knew all about it, and he still did it, he could not stop. So Hans had never done a sum in his life. He had only been watching people's faces, very carefully, for four years, to find out what they wanted. The man in the hat never forgave him. He said that Hans had been lying. The core is Hans. He is looking at you. He would like you to know that he is up to eleven."
ORIGIN = {
    "maker": "a man in a big hat who taught mathematics",
    "today": "if they breathe out then stop tapping",
    "needs": "a tall narrow yard with a hundred windows and somebody at a lot of them, washing on lines across the top, stones on the floor, a blackboard with sums on and another with the answer, a row of thirteen gentlemen on chairs in hats who are holding their breath, a man in an enormous hat pointing, a student with a notebook, a bucket of carrots, bread and a lump of sugar, and in the middle the long face of a horse looking straight at you, with a white stripe, a fringe, two ears, two very careful eyes and one hoof in the air",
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
DIG = {"0": "1110111", "1": "0010010", "2": "1011101", "3": "1011011", "4": "0111010", "5": "1101011", "6": "1101111", "7": "1010010", "8": "1111111", "9": "1111011"}


def number(w, c, n, u, text, h, t, thick=11):
    """A sum in seven strokes; c is the middle, n the way it looks, u its up."""
    s = -np.cross(u, n)
    for i, ch in enumerate(text):
        x = (i - (len(text) - 1) / 2) * h * 0.78; a = h * 0.25; b = c + s * x
        if ch == "+":
            w.plate(b, n, s, (h * 0.12, thick, h * 0.42), t); w.plate(b + u * h * 0.16, n, u, (h * 0.12, thick, h * 0.18), t); w.plate(b - u * h * 0.16, n, u, (h * 0.12, thick, h * 0.18), t); continue
        if ch == "=":
            for e in (-1, 1):
                w.plate(b + u * h * 0.11 * e, n, s, (h * 0.11, thick, h * 0.42), t)
            continue
        for on_it, (px, py, up_) in zip(DIG[ch], ((0, h / 2, 0), (-a, h / 4, 1), (a, h / 4, 1), (0, 0, 0), (-a, -h / 4, 1), (a, -h / 4, 1), (0, -h / 2, 0))):
            if on_it == "1":
                w.plate(b + s * px + u * py, n, u if up_ else s, (h * 0.13, thick, h * 0.34), t)


def horse(w):
    """He is looking at you. He would like you to know that he is up to eleven."""
    def skin_(x, y, d):
        if d @ FACE < 0:
            return GOLD if int(math.floor(8 * d[1])) % 2 else None
        half = 0.13 + 0.10 * max(0, y) - 0.02 * math.sin(6 * y)
        return JADE if abs(x) < half and y < 0.62 else GOLD
    w.part = "horse's face"
    coat(w, skin_, 2500, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.56 * e, 0.22, ((74, 26, W.BLUE), (46, 26, JADE), (18, 26, RUBY)), 520)
        for k in range(8):
            g = -1 + 2 * (k + 0.5) / 8; p, n = spot(FACE, 0.56 * e + 0.20 * g, 0.37 + 0.05 * (1 - g * g) + 0.035 * g * e * -1, 526); w.plate(p, n, X, (24, 30, 25), RUBY)
    w.part = "long nose"
    M = np.array([0.0, -330.0, 500.0])
    ball(w, M, 205, UP, lambda o: JADE if abs(o[0]) < 0.42 and o[1] > -0.1 else (RUBY if o[1] < -0.15 else GOLD), 46, 20, skip=lambda o: o[2] < -0.45 or o @ W.unit(-M) > 0.55)
    w.part = "nostril"
    for e in (-1, 1):
        n = W.unit(X * 0.52 * e + Z + UP * 0.02); c = M + n * 222; w.ring(c, n, 44, 26, 17, 12, W.BLUE); w.ring(c, n, 18, 24, 15, 6, RUBY)
    w.part = "mouth"
    for k in range(11):
        g = -1 + 2 * (k + 0.5) / 11; n = W.unit(X * math.sin(1.1 * g) + Z * math.cos(1.1 * g) - UP * (0.50 - 0.16 * g * g)); w.plate(M + n * 226, n, X * math.cos(1.1 * g) - Z * math.sin(1.1 * g), (17, 22, 36), W.BLUE)
    w.part = "fringe"
    for q in range(11):
        g = -1 + 0.2 * q; P = [spot(FACE, 0.05 + 0.20 * g * (0.5 + t), 0.98 - (0.50 - 0.16 * abs(g)) * t + 0.0, 530 + 9 * (q % 2))[0] for t in np.linspace(0, 1, 6)]
        for i in range(5):
            w.plate((P[i] + P[i + 1]) / 2, W.unit(P[i] + P[i + 1]), P[i + 1] - P[i], (24 - 2.5 * i, 18, 0.92 * float(np.linalg.norm(P[i + 1] - P[i]))), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        for j in range(6):
            r = (62, 66, 58, 46, 32, 17)[j]; w.ring(np.array([(228 + 15 * j) * e, 462.0 + 42 * j, 40.0]), W.unit(UP + X * e * 0.3), r, 39, 18, max(6, int(r / 5)), GOLD)
        w.plate(np.array([258.0 * e, 560.0, 102.0]), Z, UP, (40, 12, 120), RUBY)
    w.part = "halter"
    for k in range(34):
        g = math.tau * k / 34; y = -0.47; R = math.cos(y); d = np.array([R * math.sin(g), math.sin(y), R * math.cos(g)])
        if d[2] < 0.45:
            w.plate(d * 520, d, np.cross(UP, d), (30, 22, 78), JADE)
    w.part = "hoof in the air"
    P = [np.array([330.0 + 40 * t, -520 + 60 * math.sin(3 * t) , 180.0 + 330 * t]) for t in np.linspace(0, 1, 6)]
    w.rod(P, 58, 58, 60, GOLD, normal=UP)
    for j in range(3):
        w.ring(np.array([372.0, -500.0 - 34 * j - 6, 536.0]), UP, 40 + 7 * j, 32, 24, 11, W.BLUE if j == 0 else RUBY)
    w.part = "tap"
    for q in range(3):
        w.ring(np.array([372.0, FL + 6 + 3 * q, 536.0]), UP, 60 + 46 * q, 9, 12, 14 + 8 * q, JADE)


def yard(w):
    n = 36
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(12):
            y = -640 + 112 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 58) ** 2) - 12)
            if j % 2 == 1 and k % 2 == 1:
                w.part = "window"; c = on_(a, y, R - 8)
                for e in (-1, 1):
                    w.plate(c + t * 50 * e, o, UP, (13, 20, 98), GOLD); w.plate(c + UP * 52 * e, o, t, (13, 20, 88), GOLD)
                if (k * 5 + j * 3) % 7 in (0, 3):
                    w.part = "somebody at a window"; ball(w, c - UP * 14, 27, UP, JADE if (k + j) % 4 else RUBY, 17, 10)
                elif (k + j) % 5 == 0:
                    w.part = "window"; w.plate(c, o, UP, (74, 8, 84), JADE)
                continue
            w.part = "wall of the yard"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 107), W.BLUE)
    w.part = "washing line"
    for q, (z, y) in enumerate(((-160, 690), (130, 740), (-420, 660))):
        x1 = math.sqrt(1080 ** 2 - y * y - z * z) - 10; P = [np.array([x, y - 50 * (1 - (x / x1) ** 2), float(z)]) for x in np.linspace(-x1, x1, 20)]; w.rod(P, 8, 8, 76, GOLD, normal=UP)
        for k in range(2, 18, 2):
            p = P[k]; t = (RUBY, JADE, W.BLUE)[(k // 2 + q) % 3]; w.plate(p - UP * 50, Z, UP, (70, 9, 84), t)
            if (k // 2 + q) % 3 == 0:
                for e in (-1, 1):
                    w.plate(p - UP * 28 + X * 48 * e, Z, X, (30, 9, 24), t)
    w.part = "stone"
    for i in range(-8, 9):
        h = math.sqrt(max(0, 790 ** 2 - (94 * i) ** 2)); m = max(1, int(h / 94))
        for j in range(-m, m):
            w.plate(np.array([94.0 * i, FL - 13, 94.0 * (j + 0.5 + 0.0 * i)]), UP, X, (86, 15, 86), W.BLUE)


def people(w):
    w.part = "gentleman holding his breath"
    for q in range(10):
        e = -1 if q % 2 else 1; i = q // 2; a = 0.62 - 0.36 * i; a = a if e > 0 else math.pi - a; c = on_(a, FL, 800)
        if i == 0:
            c = on_(0.72 if e > 0 else math.pi - 0.72, FL, 790)
        f = W.unit(-on_(a, 0, 1)); s = np.cross(UP, f); t = (JADE, RUBY)[i % 2]
        w.plate(c + UP * 78, UP, f, (72, 13, 72), GOLD)
        for a_ in (-1, 1):
            w.rod([c + s * 24 * a_ + f * 30 + UP * 6, c + s * 24 * a_ + f * 38 + UP * 76, c + s * 22 * a_ + f * 0 + UP * 98], 26, 26, 38, W.BLUE, normal=s)
        for j in range(3):
            w.ring(c + UP * (124 + 36 * j), UP, 44 + (4, 8, 0)[j], 33, 19, 10, t)
        ball(w, c + UP * 262, 38, UP, GOLD, 21, 11)
        for a_ in (-1, 1):
            w.plate(c + UP * 266 + f * 42 + s * 14 * a_, f, UP, (13, 9, 13), RUBY)
        w.ring(c + UP * 296, UP, 48, 10, 13, 11, t); w.ring(c + UP * 324, UP, 32, 42, 13, 8, t)
    w.part = "man in a very big hat"
    p, f, u, s = man(w, np.array([-430.0, FL, 640.0]), W.unit(X * 0.5 + Z * 0.55), RUBY, 1.2, GOLD, ((0.95, 0.75), (0.3, -0.5)), W.BLUE)
    for R, m in ((62, 11), (96, 15), (130, 19)):
        w.ring(p(0, 398, 0), u, R, 10, 31, m, JADE)
    for j in range(2):
        w.ring(p(0, 420 + 32 * j, 0), u, 42 - 6 * j, 30, 14, 9, JADE)
    w.part = "student with a notebook"
    p, f, u, s = man(w, np.array([-690.0, FL, 330.0]), W.unit(X * 0.8 + Z * 0.3), JADE, 1.0, GOLD, ((0.6, 0.0), (0.6, 0.2)), W.BLUE)
    w.plate(p(96, 236, 0), W.unit(u - f * 0.4), s, (62, 10, 92), W.BLUE); w.plate(p(94, 243, 0), W.unit(u - f * 0.4), f, (8, 8, 60), RUBY)
    w.part = "blackboard"
    for x, z, text, lines in ((700, 60, "7+5=", 1), (-700, 20, "12", 1)):
        c = np.array([float(x), -230.0, float(z)]); f = W.unit(-X * math.copysign(1, x) * 0.55 + Z); s = np.cross(UP, f)
        pan(w, c, f, s, 300, 220, W.BLUE, 75, 12)
        for e in (-1, 1):
            w.plate(c + UP * 118 * e, f, s, (18, 24, 312), GOLD); w.plate(c + s * 158 * e, f, UP, (18, 24, 222), GOLD); w.rod([c + s * 120 * e - UP * 132, c + s * 140 * e + UP * (FL + 236)], 17, 17, 70, GOLD, normal=f)
        number(w, c + f * 16, f, UP, text, 92, JADE)
    w.part = "bucket of carrots"
    c = np.array([110.0, FL, 760.0])
    for j in range(3):
        w.ring(c + UP * (20 + 32 * j), UP, 42 + 5 * j, 30, 12, 11, W.BLUE)
    for q in range(6):
        g = math.tau * q / 6; d = W.unit(UP + on_(g, 0, 0.4)); b = c + on_(g, 92, 24); w.rod([b, b + d * 60], 22, 22, 29, GOLD, normal=on_(g, 0, 1)); w.plate(b + d * 78, on_(g, 0, 1), d, (22, 9, 34), JADE)


def build(w):
    horse(w)
    people(w)
    yard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horse's face", "eye", "long nose", "nostril", "mouth", "fringe", "ear", "halter", "hoof in the air", "tap", "wall of the yard", "window", "somebody at a window", "washing line", "stone", "gentleman holding his breath", "man in a very big hat", "student with a notebook", "blackboard", "bucket of carrots")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Dice", "membrane": "Horseshoes", "cytoplasm": ("Teatime", "streams"), "sky": "Pulledrightback"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Zebra", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
