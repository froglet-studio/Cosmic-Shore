"""Sixty feet under Paris, in the old stone quarries, in September 2004."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "couscouspot"
SEED = 5210
NAME = "There Was Still Some Couscous"
DESCRIPTION = "The police were down there practising. There are a hundred and seventy miles of tunnels under Paris, where the stone came from, and nobody is allowed in, so it is a good place to practise. They moved a sheet that said that it was a building site, and they walked on, and a camera took their picture, and then some dogs started barking. It was a tape. After that it opened out. There was a cinema. Somebody had cut the seats out of the rock, in steps, and there was a proper screen, and a pile of films, some old, some new, none of them rude. Next door there was a bar. It had bottles, and tables and chairs, and there was a big pot for making couscous. It had electricity, and it had three telephone lines. Nobody knew what law it was. They went away to think, and three days later they came back with a man from the electric company, to see who was paying for it. And it was all gone. The wires had been cut, and the floor had been swept, and in the middle there was a piece of paper. It said, do not try to find us. They never did. The same people broke into a famous old building, later on, every night for a year, and they mended the clock. The core is the pot. It has been on since the start of the film."
ORIGIN = {
    "maker": "some people who thought that somebody ought to",
    "today": "if nobody is allowed down there then nobody will complain",
    "needs": "round rooms cut out of pale stone by hand, with fat pillars made of piled up blocks holding up the roof, steps cut in the rock for seats with cushions on and people watching a film, a screen with two faces on it about to kiss, a projector with its beam going right across, a bar made of planks with bottles and stools, strings of coloured bulbs, three telephones, a cat, a loudspeaker with dogs in it, policemen with torches coming round the corner, a note on the floor, and in the middle, on its own small fire, a fat brass pot as big as a house with a second pot on top of it full of holes, and the lid just lifting",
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


def side(y):
    return float(np.interp(y, (-560, -500, -400, -250, -80, 80, 200, 290, 330, 345, 420, 560, 640), (250, 380, 480, 545, 570, 545, 480, 420, 405, 430, 450, 500, 520)))


def pot(w):
    """It has been on since the start of the film."""
    ys = [-560, -490, -410, -325, -240, -155, -70, 15, 100, 185, 262, 325, 350, 420, 490, 560, 630]
    for q, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
        r0, r1 = side(y0), side(y1); y = (y0 + y1) / 2; R = (r0 + r1) / 2; L = math.hypot(r1 - r0, y1 - y0); top = q > 11; m = 40 if top else max(12, int(math.tau * R / 88))
        w.part = "pot with holes in it" if top else ("seam" if q == 11 else "fat brass pot")
        for k in range(m):
            a = math.tau * (k + (0.5 if q % 2 and not top else 0)) / m; o = on_(a, 0, 1); al = W.unit(UP * (y1 - y0) + o * (r1 - r0)); nn = W.unit(o * (y1 - y0) - UP * (r1 - r0))
            if top and q in (13, 14) and (k + q) % 4 == 0:
                w.plate(on_(a, y, R - 12), nn, al, (36, 9, 36), RUBY); continue
            w.plate(on_(a, y, R), nn, al, (math.tau * R / m * 0.94, 13, L * 0.95), JADE if top else (RUBY if q == 11 else (RUBY if q == 5 and k % 2 else GOLD)))
    w.part = "handle"
    for y0, R0, t in ((-40.0, 570.0, JADE), (520.0, 490.0, GOLD)):
        for e in (-1, 1):
            w.rod([np.array([e * (R0 + x), y0 + yy, zz]) for x, yy, zz in ((8, 0, -120), (70, 10, -110), (112, 16, 0), (70, 10, 110), (8, 0, 120))], 40, 34, 74, t, normal=UP)
    w.part = "lid just lifting"
    tilt = W.unit(UP + X * 0.10 + Z * 0.05); c = np.array([0.0, 706.0, 0.0]); e1 = W.unit(X - tilt * (X @ tilt)); e2 = np.cross(tilt, e1)
    for R in (80, 170, 260, 350, 440, 525):
        m = max(6, int(math.tau * R / 86)); h = 120 * math.sqrt(max(0, 1 - (R / 560) ** 2))
        for k in range(m):
            g = math.tau * (k + 0.5 * ((R // 90) % 2)) / m; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(c + o * R + tilt * h, W.unit(tilt + o * (R / 560) * 0.45), o, (math.tau * R / m * 0.93, 15, 84), GOLD if R > 500 or R < 100 else JADE)
    ball(w, c + tilt * 160, 36, UP, RUBY, 22, 12)
    w.part = "steam"
    for q in range(16):
        a = math.tau * (q + 0.5) / 16; w.rod([on_(a + 0.10 * math.sin(1.4 * i + q), 640 + 44 * i, 575 + 30 * i - 0.8 * i * i) for i in range(6)], 26, 12, 40, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 0.6 * t)
    w.part = "small fire"
    for q in range(22):
        a = math.tau * q / 22; R = 330 + 40 * (q % 2)
        for j in range(3):
            w.plate(on_(a, FL + 24 + 36 * j, R - 14 * j), on_(a, 0, 1), W.unit(UP + on_(a + math.pi / 2, 0, 1) * 0.35 * math.sin(2 * q + j)), ((40, 28, 13)[j], 13, 38), GOLD if j else RUBY)


def quarry(w):
    r = np.random.default_rng(10); n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(14):
            y = -650 + 92 * j; R = min(1030, math.sqrt(1125 ** 2 - (abs(y) + 60) ** 2) - 34) - 26 * r.random(); w.part = "stone cut by hand"
            if 17 <= k <= 33 and k % 5 == 1 and j in (1, 2, 3, 4):
                continue
            w.plate(on_(a + 0.02 * (j % 2), y, R), W.unit(o + r.normal(size=3) * 0.05), UP, (math.tau * R / n * 0.94, 18, 86), W.BLUE)
    for q in range(7):
        a = 0.40 - q * (math.pi + 0.80) / 6; w.part = "pillar of piled up blocks"
        for j in range(15):
            y = FL + 40 + 80 * j; R = min(830, math.sqrt(1090 ** 2 - (abs(y) + 40) ** 2) - 60)
            if R < 300:
                continue
            for i in range(5):
                g = math.tau * (i + 0.5 * (j % 2)) / 5; w.plate(on_(a, y, R) + on_(g, 0, 56 + (14 if j in (0, 1, 13) else 0) + 8 * r.random()), on_(g, 0, 1), UP, (76, 34, 74), RUBY if j % 5 == 2 else W.BLUE)
    w.part = "floor"
    for R in range(420, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)
    for row in range(3):
        for q in range(7):
            a = -0.95 + 0.155 * q; R = 600 + 100 * row; c = on_(a, FL + 60 * row, R); f = -on_(a, 0, 1); s = np.cross(UP, f)
            w.part = "seat cut in the rock"; w.plate(c + UP * 52, UP, f, (math.tau * R * 0.155 / math.tau * 0.96, 14, 92), W.BLUE); w.plate(c + UP * 24 + f * 48, f, UP, (R * 0.155 * 0.96, 12, 46), JADE if (q + row) % 2 else W.BLUE)
            if (q * 2 + row) % 3:
                w.part = "somebody watching the film"; t = (RUBY, JADE, GOLD)[(q + row) % 3]; b = c + UP * 60; w.ring(b + UP * 32, UP, 30, 54, 13, 8, t); w.ring(b + UP * 70, UP, 21, 16, 11, 7, t); ball(w, b + UP * 104, 23, UP, GOLD if t != GOLD else W.BLUE, 15, 9)
    w.part = "screen with two faces on it"
    a = math.pi + 0.35; c = on_(a, -120, 850); f = -on_(a, 0, 1); s = np.cross(UP, f)
    for i in range(9):
        for j in range(6):
            x = i - 4; y = j - 2.5; face = ((x + 2.3) ** 2 + (y * 1.05) ** 2 < 4.4 or (x - 2.3) ** 2 + (y * 1.05) ** 2 < 4.4 or (abs(x) == 0 and j == 2)); w.plate(c + s * 54 * x + UP * 54 * y, f, UP, (52, 9, 52), (GOLD if x < 0 else RUBY) if face else W.BLUE)
    for e in (-1, 1):
        w.rod([c + s * 262 * e + UP * -180, c + s * 262 * e + UP * 180], 17, 18, 66, JADE, normal=f); w.rod([c + UP * 176 * e - s * 250, c + UP * 176 * e + s * 250], 17, 18, 66, JADE, normal=f)
    w.part = "projector"
    p = on_(0.18, -330, 780); fp = W.unit(c - p); w.rod([on_(0.18, FL, 780), on_(0.18, -372, 780)], 28, 28, 64, W.BLUE, normal=X)
    for d in (X, -X, Z, -Z, UP, -UP):
        w.plate(p + d * 34, d, UP if abs(d[1]) < 0.5 else X, (62, 12, 62), RUBY)
    for e in (-1, 1):
        w.ring(p + UP * 92 + Z * 48 * e, X, 44, 14, 15, 13, GOLD); w.plate(p + UP * 92 + Z * 48 * e, X, UP, (58, 9, 14), GOLD)
    w.part = "string of coloured bulbs"
    for q in range(8):
        a0 = 0.46 - q * (math.pi + 0.92) / 8; a1 = a0 - (math.pi + 0.92) / 8
        for i in range(9):
            v = (i + 0.5) / 9; y = 250 - 200 * v * (1 - v); b = on_(a0 + (a1 - a0) * v, y, 800); w.plate(b, UP, on_(a0 + math.pi / 2, 0, 1), (6, 6, 36), W.BLUE); w.plate(b - UP * 22, on_(a0, 0, 1), UP, (17, 17, 26), (GOLD, RUBY, JADE)[(i + q) % 3])


def bar(w):
    w.part = "bar with bottles"
    for q in range(6):
        a = 2.75 + 0.0 + 0.14 * q - 0.35; 
        if math.sin(a) > 0.70:
            continue
        c = on_(a, FL, 700); f = -on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 128, UP, f, (92, 14, 84), RUBY)
        for j in range(3):
            w.plate(c + UP * (24 + 40 * j) + f * 34, f, s, (37, 11, 92), W.BLUE if j % 2 else RUBY)
        for i in (-1, 1):
            b = c + UP * 136 + s * 24 * i - f * 10; t = (JADE, GOLD)[(q + i) % 2]; w.ring(b + UP * 24, UP, 13, 46, 8, 7, t); w.rod([b + UP * 48, b + UP * 74], 9, 9, 24, t, normal=f)
    w.part = "policeman with a torch"
    for x, z, a in ((470, 690, 2.4), (610, 590, 2.6)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), on_(a, 0, 1), JADE, 0.85, GOLD, ((0.3, 0.4), (1.0, 1.4)), JADE); w.ring(p(0, 372, 0), u, 48, 18, 15, 11, JADE); w.plate(p(0, 362, 48), u, f, (60, 8, 34), RUBY); q = p(72, 254, 110); w.rod([q, q + f * 54], 20, 20, 48, W.BLUE, normal=u)
        for g in range(6):
            o = s * math.cos(math.tau * g / 6) + u * math.sin(math.tau * g / 6); w.plate(q + f * 150 + o * 32, W.unit(o - f * 0.25), W.unit(f + o * 0.25), (9, 6, 160), GOLD)
    w.part = "note on the floor"
    c = np.array([-330.0, FL + 6, 700.0]); w.plate(c, UP, Z + X * 0.3, (96, 6, 130), GOLD); 
    for j in range(4):
        w.plate(c + UP * 7 + W.unit(Z + X * 0.3) * (36 - 24 * j), UP, X - Z * 0.3, (8, 5, 66 - 14 * (j == 3)), RUBY)
    w.part = "cat"
    c = np.array([-520.0, FL, 610.0]); f = W.unit(Z + X * 0.7); s = np.cross(UP, f)
    for j in range(3):
        w.ring(c + UP * (20 + 30 * j) + f * 5 * j, UP, 38 - 6 * j, 28, 14, 9, RUBY)
    ball(w, c + UP * 118 + f * 16, 29, UP, RUBY, 17, 10)
    for e in (-1, 1):
        w.plate(c + UP * 153 + f * 14 + s * 17 * e, f, UP, (14, 9, 24), RUBY); w.plate(c + UP * 122 + f * 48 + s * 12 * e, f, UP, (9, 8, 12), GOLD)


def build(w):
    pot(w)
    quarry(w)
    bar(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fat brass pot", "seam", "pot with holes in it", "handle", "lid just lifting", "steam", "small fire", "stone cut by hand", "pillar of piled up blocks", "floor", "seat cut in the rock", "somebody watching the film", "screen with two faces on it", "projector", "string of coloured bulbs", "bar with bottles", "policeman with a torch", "note on the floor", "cat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Masonry", "cytoplasm": ("Fossils", "rings"), "sky": "Eggtimers"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
