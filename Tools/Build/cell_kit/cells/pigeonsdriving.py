"""The front end of a bomb, in a flour mill in Minneapolis, in 1944."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "pigeonsdriving"
SEED = 5244
NAME = "There Are Three in Case One Is Looking Out of the Window"
DESCRIPTION = "The professor had been watching pigeons from a train. He thought, they can see, and they can steer. So he got some. He showed them a picture of a ship, and if they pecked it then they had some corn, and if they pecked anything else then they had not. They got very good at it. They would peck a ship four times a second for three quarters of an hour and never look round. Then he built this. It is the nose of a bomb with a window in the front, and the window throws a picture on to three small screens, and there is a pigeon in front of each one, in a jacket made out of a sock so that it does not flap. If the ship is in the middle then they peck in the middle, and it goes straight on. If it slides off to one side then they peck there, and it turns. There are three, and it goes by what two of them think. It worked every time. He took it to Washington. There was a long table and a lot of serious people. He opened the lid, and they looked in, and there was a pigeon, doing it perfectly. He said that you could see their faces trying. It was kept secret for fifteen years, mostly because it was embarrassing. None of them ever went anywhere. He kept them, in a loft in his garden, and after six years they could still do it. The core is what is on the screen."
ORIGIN = {
    "maker": "a professor on a slow train",
    "today": "if two of them think so then we go that way",
    "needs": "the inside of the front of a bomb, round, getting narrower towards the bottom, all ribs and rivets and pipes, with a great round glass in the middle and a picture of the sea on it and one ship and a cross of thin lines, three pigeons as big as buses round it in jackets made out of socks, leaning forward, with their beaks nearly on the glass, a corn hopper over each one with a small chute, wires going up from them to gear wheels and to four big fins at the top, a professor with a notebook, three generals who are looking in at the hatch and trying not to, a fourth pigeon who is only learning, corn all over the floor, and a railway timetable",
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


def picture_(w):
    w.part = "picture of the sea"
    def skin(x, y, d):
        if y > 0.16:
            return W.BLUE
        return JADE if math.sin(26 * y + 1.5 * math.sin(7 * x)) > 0.25 else W.BLUE
    coat(w, skin, 1900, 484)
    w.part = "ship in the picture"
    def on(x, y, L, h, t, tilt=0.0, r=510):
        p, n = spot(Z, x, y, r); s = W.unit(np.cross(UP, n)); w.plate(p, n, W.unit(s + UP * tilt), (h, 13, L), t)
    for i in range(-4, 5):
        on(0.105 * i, 0.13, 52, 42, GOLD); 
        if abs(i) < 4:
            on(0.105 * i, 0.045, 52, 40, GOLD)
    for i in range(-2, 3):
        on(0.10 * i, 0.215, 48, 36, GOLD)
    for x in (-0.13, 0.05):
        for j in range(3):
            on(x, 0.30 + 0.075 * j, 44, 35, RUBY if j == 2 else GOLD)
    on(0.27, 0.36, 9, 110, GOLD); on(-0.32, 0.30, 9, 70, GOLD)
    for i in range(6):
        on(-0.02 - 0.12 * i + 0.13, 0.56 + 0.045 * i + 0.02 * math.sin(2 * i), 58 + 7 * i, 34 + 6 * i, RUBY)
    w.part = "cross of thin lines"
    for q in range(-11, 12):
        if q:
            a = 0.115 * q; p, n = spot(Z, a, 0.02, 538); w.plate(p, n, W.unit(np.cross(UP, n)), (8, 8, 56), RUBY); p, n = spot(Z, 0, 0.02 + a, 538); w.plate(p, n, W.unit(np.cross(X, n)), (8, 8, 56), RUBY)
    w.ring(Z * 505, Z, 176, 9, 9, 24, RUBY)


def pigeon(w, foot, f, k, learner=False):
    """leaning forward, in a sock; f is the way that it looks"""
    f = W.unit(f); s = W.unit(np.cross(UP, f)); b = lambda x, y, z: foot + (f * x + UP * y + s * z) * k
    w.part = "pigeon"; ax = W.unit(f * 0.8 + UP * 0.62); v = np.cross(s, ax) * -1
    if v[1] < 0:
        v = -v
    for j in range(8):
        t = (j + 0.5) / 8; r = 88 * math.sin(math.pi * (0.13 + 0.80 * t)) ** 0.7; c = b(-120, 96, 0) + ax * 260 * t * k; m = 12; sock = 1 < j < 6
        w.part = "jacket made out of a sock" if sock else "pigeon"
        for i in range(m):
            g = math.tau * i / m; o = s * math.cos(g) + v * math.sin(g); w.plate(c + o * r * k, W.unit(o - ax * 0.4 * (t - 0.5)), ax, (math.tau * r / m * 0.94 * k, 15 * k, 32 * k), (GOLD if j % 2 else RUBY) if sock else JADE)
    w.part = "pigeon"; n = b(-120, 96, 0) + ax * 262 * k; h = n + (f * 48 + UP * 62) * k
    for i in range(3):
        w.plate(n + (h - n) * (i + 0.2) / 3, W.unit(f - UP * 0.4), W.unit(h - n), (66 * k, 62 * k, 30 * k), RUBY if i == 1 else JADE)
    ball(w, h + UP * 10 * k, 50 * k, UP, JADE, 26 * k, 13 * k); w.plate(h + (f * 74 - UP * 2) * k, W.unit(UP + f * 0.3), W.unit(f - UP * 0.25), (22 * k, 20 * k, 58 * k), GOLD); w.plate(h + (f * 52 + UP * 14) * k, W.unit(UP + f), s, (15 * k, 13 * k, 30 * k), W.BLUE)
    for e in (-1, 1):
        w.ring(h + (f * 20 + UP * 20 + s * 52 * e) * k, W.unit(s * e + f * 0.2), 14 * k, 10 * k, 9 * k, 8, GOLD); w.rod([b(-20, 96, 34 * e), b(-6, 44, 34 * e), b(-10, 6, 34 * e)], 14 * k, 14 * k, 34 * k, RUBY, normal=f)
        for g in (-0.5, 0.0, 0.5):
            w.plate(b(22, 5, 34 * e + 22 * math.sin(g)), UP, W.unit(f + s * g), (10 * k, 10 * k, 52 * k), RUBY)
    for i in (-1, 0, 1):
        w.plate(b(-196, 62, 26 * i), W.unit(UP + f * 0.5), W.unit(-f - UP * 0.5 + s * 0.14 * i), (28 * k, 9 * k, 130 * k), JADE)
    return h


def nose(w):
    r = np.random.default_rng(3); w.part = "skin of the bomb"; n = 36
    for j in range(13):
        y = -740 + 118 * j; R = min(math.sqrt(1125 ** 2 - (abs(y) + 62) ** 2), 940 if y > -200 else 940 - (-200 - y) * 0.24)
        if y > 700:
            break
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.74:
                continue
            hatch = abs(((a - 3.55 + math.pi) % math.tau) - math.pi) < 0.32 and -60 < y < 330
            if hatch:
                continue
            w.plate(on_(a, y, R), W.unit(on_(a, -0.24 if y < -200 else 0, 1)), UP, (math.tau * R / n * 0.95, 13, 113), W.BLUE)
        if j % 2 == 0:
            w.part = "rib with rivets"
            for k in range(n):
                a = math.tau * k / n
                if math.sin(a) > 0.72:
                    continue
                w.plate(on_(a, y + 58, R - 24), UP, on_(a + 1.57, 0, 1), (34, 22, math.tau * R / n * 0.95), JADE)
                if k % 2:
                    w.plate(on_(a, y + 58, R - 50), on_(a, 0, 1), UP, (13, 13, 13), GOLD)
            w.part = "skin of the bomb"
    w.part = "floor"
    for R in range(60, 820, 80):
        m = max(5, int(math.tau * R / 96))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 80) % 2)) / m; w.plate(on_(a, FL - 12, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.95, 14, 75), W.BLUE if (k + R // 80) % 5 else JADE)
    w.part = "fin at the top"
    for q in range(4):
        a = math.pi / 4 + math.pi / 2 * q
        for i in range(4):
            w.plate(on_(a, 800 + 44 * i, 300 + 74 * i * 0.9), on_(a + 1.57, 0, 1), W.unit(on_(a, 0.5, 1)), (150 - 14 * i, 20, 80), RUBY)
    w.part = "gear wheel"
    for q, (x, y, z, R) in enumerate(((0.0, 700.0, -260.0, 120), (205.0, 720.0, -190.0, 84), (-190.0, 690.0, -200.0, 96), (0.0, 740.0, -60.0, 74))):
        c = np.array([x, y, z]); m = int(R / 5); w.ring(c, UP, R, 26, 22, m, GOLD)
        for i in range(m // 2):
            g = math.tau * i / (m // 2); w.plate(c + on_(g, 0, R + 24), UP, on_(g, 0, 1), (17, 20, 24), GOLD)
        for i in range(2):
            w.plate(c, UP, on_(math.pi / 2 * i + 0.4, 0, 1), (15, 12 + 5 * i, 2 * R - 24), GOLD)


def crew(w):
    for q, a in enumerate((0.40, math.pi - 0.40, -math.pi / 2)):
        R = 800; f = -on_(a, 0, 1); s = np.cross(UP, f); foot = on_(a, FL + 330, R); h = pigeon(w, foot, f, 1.0)
        w.part = "shelf that it stands on"; w.plate(foot - UP * 14, UP, f, (190, 20, 300), GOLD)
        for e in (-1, 1):
            w.plate(foot + s * 70 * e - UP * 170 - f * 40, f, UP, (20, 20, 290), GOLD)
        w.part = "corn hopper"; c = foot + UP * 470 - f * 80
        for j in range(4):
            r2 = 96 - 22 * j
            for i in range(4):
                g = math.pi / 2 * i; o = f * math.cos(g) + s * math.sin(g); w.plate(c - UP * 38 * j + o * r2, W.unit(o - UP * 0.5), np.cross(UP, o), (40, 10, 2 * r2 * 0.94), RUBY)
        w.rod([c - UP * 140, c - UP * 180 + f * 60 + s * 80, c - UP * 260 + f * 150 + s * 96], 24, 13, 36, RUBY, normal=UP)
        w.part = "wire going up"; w.rod([h + UP * 70, h + UP * 170 - f * 60 - s * 100, np.array([0.3 * h[0], 660, 0.3 * h[2] - 120])], 9, 9, 62, JADE, normal=s)
    w.part = "learner"
    c = np.array([-420.0, FL, 600.0]); pigeon(w, c, np.array([0.75, 0, 0.4]), 0.62)


def staff(w):
    w.part = "professor with a notebook"
    p, f, u, s = man(w, np.array([400.0, FL, 640.0]), W.unit(np.array([-0.75, 0, -0.1])), RUBY, 0.86, GOLD, ((0.9, 0.7), (0.9, 0.7)), JADE); w.plate(p(108, 236, 0), W.unit(f - u * 0.8), s, (72, 10, 92), W.BLUE)
    for e in (-1, 1):
        w.ring(p(44, 268, 17 * e), f, 14, 7, 7, 8, JADE)
    w.part = "general who is trying not to"
    a = 3.55; o = -on_(a, 0, 1); s = np.cross(UP, o)
    for i in range(3):
        c = on_(a, 60 + 0 * i, 905) + s * (-150 + 150 * i); man(w, c - UP * 150, W.unit(o - UP * 0.0), JADE, 0.86, GOLD, ((0.8, 1.2), (0.3, 0.1)), JADE); h = c + UP * (0.86 * 268 - 150); w.plate(h + UP * 40 + o * 6, UP, s, (62, 20, 66), RUBY); w.plate(h + UP * 30 + o * 44, W.unit(UP + o * 0.4), s, (26, 7, 54), GOLD)
        for q in range(3):
            w.plate(c - UP * 150 + UP * (182 - 0 * q) + o * 48 + s * (16 + 13 * q), o, UP, (9, 8, 20), GOLD if q % 2 else RUBY)
    w.part = "corn"; r = np.random.default_rng(44)
    for q in range(60):
        g = 2.39996 * q; R = 300 + 460 * math.sqrt((q + 0.5) / 60); w.plate(on_(g, FL + 8, R), W.unit(UP + on_(g, 0, 0.3)), on_(3 * g, 0, 1), (13, 11, 19), GOLD)
    w.part = "railway timetable"
    w.plate(np.array([180.0, FL + 5, 740.0]), UP, W.unit(np.array([0.4, 0, 1])), (110, 7, 150), W.BLUE)
    for i in range(7):
        w.plate(np.array([180.0, FL + 12, 740.0]) + W.unit(np.array([0.4, 0, 1])) * (-54 + 18 * i), UP, W.unit(np.array([1, 0, -0.4])), (7, 6, 80), RUBY if i == 0 else JADE)


def build(w):
    picture_(w)
    crew(w)
    staff(w)
    nose(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "picture of the sea", "ship in the picture", "cross of thin lines", "pigeon", "jacket made out of a sock", "shelf that it stands on", "corn hopper", "wire going up", "learner", "professor with a notebook", "general who is trying not to", "corn", "railway timetable", "skin of the bomb", "rib with rivets", "floor", "fin at the top", "gear wheel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Windmill", "cytoplasm": ("Threshing", "whorl"), "sky": "Millchimneys"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kestrel", "element": "Mass", "count": 4},
    {"species": "Starling", "element": "Time", "count": 4},
    {"species": "Hornet", "element": "Charge", "count": 4},
    {"species": "Mayfly", "element": "Space", "count": 4},
]
HIVES = []
