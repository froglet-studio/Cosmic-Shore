"""The bottom of the deepest hole in the world, which is in the north of Russia, in 1989."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itwentsoft"
SEED = 5222
NAME = "At Twelve Kilometres It Went Soft"
DESCRIPTION = "They were not looking for anything. That was the good thing about it. Other people had been to the Moon, so they thought that they would go the other way. They began on a Sunday in May, with a drill as long as a street, and the hole was only as wide as a dinner plate. It took them nineteen years. They went down through all of the kinds of rock that they knew about, and out of the bottom of those. Everybody had said that after four miles there would be a different sort of rock, and there was not. It was the same rock, all broken up, and it was full of hot water that had nowhere to go. They found some very small fossils, four miles down, two billion years old, not even squashed. The mud came up fizzing. Then at twelve kilometres it was a hundred and eighty degrees, and the rock stopped being like rock and was more like toffee, and whenever they pulled the drill out the hole began to shut behind it. So that was that. A story went about that they had let down a microphone and heard people shouting. They had not. They did listen, and it goes tick. There is a lid on it now, a rusty one, with twelve bolts, and you could step over it and not notice. The core is the end of the drill. It is still a third of the way to the next thing."
ORIGIN = {
    "maker": "people who wanted to know what was under it",
    "today": "if everybody else is going up then go down",
    "needs": "a shaft going down through ring after ring of rock, straight ones and wavy ones and one that has been folded like a blanket, a drill in the middle as big as a house, three great cones with teeth that turn against each other, a pipe going up out of the top of it with a join every so often, up and up to a small round lid with twelve bolts on it, hot water squirting out of the cracks, bubbles, very small fossils like stars and combs and wheels, crystals in a hollow, a microphone on a wire, somebody up at the very top in a fur hat holding on to the headphones, and underneath, where nobody has been, rock as soft as toffee coming up in slow lumps",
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



def drill(w):
    """three cones of teeth, leaning together, and the body that holds them"""
    ax = [W.unit(on_(math.pi / 2 + math.tau * k / 3, -0.55, 0.84)) for k in range(3)]
    def skin_(x, y, d):
        if d[1] > 0.36:
            return JADE if int((d[1] - 0.36) / 0.13) % 2 else W.BLUE
        v = [float(d @ a) for a in ax]; m = max(v); second = sorted(v)[1]
        if m - second < 0.09 or d[1] > 0.29:
            return None
        return GOLD if int(math.acos(min(1.0, m)) / 0.20) % 2 == 0 else RUBY
    w.part = "cone of the drill"
    coat(w, skin_, 2450, 488)
    w.part = "tooth"
    for a in ax:
        e1 = W.unit(np.cross(a, UP)); e2 = np.cross(a, e1)
        for th, m in ((0.0, 1), (0.21, 7), (0.42, 13), (0.63, 19), (0.84, 24)):
            for k in range(m):
                g = math.tau * (k + 0.5 * (m % 2)) / m; d = a * math.cos(th) + (e1 * math.cos(g) + e2 * math.sin(g)) * math.sin(th); v = sorted(float(d @ b) for b in ax)
                if v[2] - v[1] < 0.12 or d[1] > 0.24:
                    continue
                t = W.unit(np.cross(a, d)) if th else e1; w.plate(d * 532, t, d, (46, 40, 62), GOLD); w.plate(d * 574, t, d, (24, 28, 22), W.BLUE)
    w.part = "collar"
    for y, R, h in ((215.0, 500, 60), (330.0, 440, 40)):
        w.ring(UP * y, UP, R, h, 34, 44, RUBY if y < 300 else GOLD)
    for k in range(12):
        a = math.tau * k / 12; w.plate(on_(a, 215, 532), on_(a, 0, 1), UP, (30, 30, 34), GOLD)
    w.part = "pipe going up"
    for i in range(11):
        y = 526.0 + 42 * i; join = i % 4 == 1; w.ring(UP * y, UP, 120 if join else 92, 39, 30, 16 if join else 13, GOLD if join else JADE)


def shaft(w):
    n = 54; r = np.random.default_rng(12)
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(21):
            th = -0.94 + 0.098 * j; R = 1086 * math.cos(th); y = 1086 * math.sin(th); fold = 120 * math.sin(3 * a + 0.5) if abs(y - 40) < 260 else 34 * math.sin(2 * a + 0.004 * y); lay = int((y + fold + 1400) // 104); t = (W.BLUE, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, W.BLUE)[lay % 7]; w.part = "layer of rock"; w.plate(on_(a, y, R - (18 if t != W.BLUE else 0)), W.unit(o * math.cos(th) + UP * math.sin(th) + r.normal(size=3) * 0.04), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * 0.95, 14, 101), t)
    w.part = "fossil"
    for q in range(26):
        a = 0.62 - q * (math.pi + 1.24) / 25; th = -0.42 + 1.12 * ((q * 0.618) % 1); d = on_(a, 0, math.cos(th)) + UP * math.sin(th); u = W.unit(UP - d * d[1]); s = np.cross(u, d); c = d * 1034
        if q % 3 == 0:
            for i in range(5):
                g = math.tau * i / 5; v = s * math.cos(g) + u * math.sin(g); w.plate(c + v * 30, d, v, (15, 10, 42), GOLD)
        elif q % 3 == 1:
            for i in range(13):
                g = 0.62 * i; R = 9 + 3.6 * i; v = s * math.cos(g) + u * math.sin(g); w.plate(c + v * R, d, np.cross(d, v), (12, 10, 0.62 * R * 0.9 + 5), GOLD)
        else:
            w.plate(c, d, u, (10, 10, 92), GOLD)
            for i in range(-3, 4):
                for e in (-1, 1):
                    w.plate(c + u * 13 * i + s * e * (22 - abs(i)), d, W.unit(s * e + u * 0.3), (8, 8, 34 - 4 * abs(i)), GOLD)
    w.part = "hot water squirting out"
    for q in range(9):
        a = 0.44 - q * (math.pi + 0.88) / 8; y = -260 + 150 * (q % 4); p = on_(a, y, math.sqrt(1050 ** 2 - y * y)); v = -on_(a, 0, 1) + UP * 0.5
        for i in range(8):
            t = i / 7; c = p + v * 270 * t - UP * 230 * t * t; w.plate(c, on_(a + 1.57, 0, 1), W.unit(v * 270 - UP * 460 * t), (24 + 12 * t, 20, 36), JADE)
        for i in range(6):
            g = math.tau * i / 6; w.plate(p + v * 270 - UP * 230 + on_(g, 26 * (i % 2), 46), on_(g, 0, 1), UP, (15, 13, 15), JADE)


def toffee(w):
    w.part = "rock as soft as toffee"
    for q in range(15):
        g = 2.39996 * q; R = 190 + 560 * math.sqrt((q + 0.5) / 15); b = on_(g, -760, R)
        if float(np.linalg.norm(b)) > 1060:
            b = b * (1050 / float(np.linalg.norm(b)))
        h = 5 + q % 4; rad = 92 - 6 * (q % 3)
        for j in range(h):
            t = j / (h - 1); rr = rad * math.sqrt(max(0.05, 1 - (0.96 * t) ** 2)) * (0.86 + 0.24 * math.cos(5 * t)); c = b + UP * 36 * j + on_(g + 1, 0, 16 * math.sin(2.4 * t))
            if float(np.linalg.norm(c)) - rr < 600:
                break
            w.ring(c, UP, rr, 33, 26, max(6, int(math.tau * rr / 46)), RUBY if q % 3 else GOLD)
        w.plate(c + UP * 22, UP, X, (30, 14, 30), RUBY if q % 3 else GOLD)
    for R in range(60, 780, 84):
        m = max(6, int(math.tau * R / 96)); w.part = "soft floor"
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; y = -790 + 18 * math.sin(3 * a + 0.02 * R)
            if math.hypot(y, R + 40) < 1120:
                w.plate(on_(a, y, R), W.unit(UP + on_(a, 0, 0.12 * math.sin(3 * a))), on_(a, 0, 1), (math.tau * R / m * 0.95, 18, 78), W.BLUE)


def up_there(w):
    w.part = "rusty lid with twelve bolts"
    for R in (60, 130, 200):
        w.ring(UP * 1010, UP, R, 22, 64, max(8, int(math.tau * R / 70)), RUBY)
    for k in range(12):
        a = math.tau * k / 12; w.plate(on_(a, 984, 200), UP, on_(a, 0, 1), (30, 28, 30), GOLD)
    w.part = "somebody with headphones on"
    p, f, u, s = man(w, np.array([-430.0, 700.0, 330.0]), W.unit(np.array([0.7, 0, 0.6])), JADE, 0.62, GOLD, ((0.12, 0.62), (0.12, 0.62)), JADE); w.ring(p(0, 336, 0), u, 42, 34, 16, 10, RUBY); w.plate(p(0, 362, 0), u, f, (62, 16, 62), RUBY)
    for e in (-1, 1):
        w.plate(p(4, 296, 56 * e), s, u, (34, 20, 40), W.BLUE)
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(np.array([-430.0 + 72 * i, 690.0, 330.0 + 72 * j]), UP, X, (68, 16, 68), W.BLUE)
    w.part = "microphone on a wire"
    pts = [np.array([-330.0, 700.0, 360.0]), np.array([-360.0, 400.0, 480.0]), np.array([-410.0, 100.0, 560.0]), np.array([-430.0, -150.0, 590.0])]; w.rod(pts, 9, 9, 58, GOLD, normal=Z); c = pts[-1] - UP * 44; ball(w, c, 36, UP, GOLD, 20, 11); w.rod([c - UP * 40, c - UP * 110], 26, 26, 34, JADE, normal=Z)
    w.part = "crystal in a hollow"
    c = W.unit(np.array([0.82, 0.10, 0.30])) * 1030; o = -W.unit(c)
    for q in range(19):
        g = 2.39996 * q; e1 = W.unit(np.cross(o, UP)); e2 = np.cross(o, e1); v = (e1 * math.cos(g) + e2 * math.sin(g)) * math.sqrt(q / 19); d = W.unit(o + v * 0.7); L = 130 - 70 * math.sqrt(q / 19); w.plate(c + v * 130 + d * L / 2, W.unit(np.cross(d, UP)), d, (25, 25, L), JADE if q % 2 else GOLD)


def build(w):
    drill(w)
    shaft(w)
    toffee(w)
    up_there(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cone of the drill", "tooth", "collar", "pipe going up", "layer of rock", "fossil", "hot water squirting out", "rock as soft as toffee", "soft floor", "rusty lid with twelve bolts", "somebody with headphones on", "microphone on a wire", "crystal in a hollow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Auger", "membrane": "Goldmine", "cytoplasm": ("Fixings", "rays"), "sky": "Wellshaft"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "Macroglossum", "element": "Time", "count": 3},
    {"species": "CaveFish", "element": "Charge", "count": 4},
    {"species": "Shieldbug", "element": "Space", "count": 4},
]
HIVES = []
