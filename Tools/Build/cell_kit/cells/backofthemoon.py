"""A wooden hut on a mountain by the Black Sea, in October 1959, at half past three in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "backofthemoon"
SEED = 5154
NAME = "Nobody Had Ever Seen the Back of It"
DESCRIPTION = "It only ever shows you the one side. It always has. It was very polite about it, but it had never once turned round, and people had been wondering for about two hundred thousand years. Somebody had said that it might be flat. So they threw a camera round it. It took twenty-nine pictures, on real film, and then it washed them itself, in a little bath, in space, and hung them up to dry. Then it held them up to a light and it read them out, one line at a time, over the radio, from three hundred thousand miles away, like somebody reading a knitting pattern down the telephone. They told all of the ships in the Black Sea to turn off their radios. Everybody is in the hut. Nobody has sat down. There is a needle, and it goes across, and it goes back, and there is a bit more. It is quite different from the front. It has hardly got any seas on at all. They had thought of some names already, on the way up, just in case. The cat has gone to sleep on the warm bit. The core is the picture. It has got about as far down as here. In a minute they will know something that nobody in the whole world has ever known, and one of them has gone outside, to have a look at the front, and tell it that they know."
ORIGIN = {
    "maker": "a camera in a tin that did its own developing",
    "today": "if somebody never turns round then you have to go and look",
    "needs": "a small round plank hut full of radio sets with lamps and dials, two big wire dishes pointing up at each side, five people in headphones and jumpers crowding in, a drum with a needle, a strip of paper pouring over the floor in loops, glasses of tea, a samovar, a stove, a cat asleep on a warm radio, a chart of the front of the moon on the wall, a window with the moon in it, stars through a hole in the roof, and in the middle a huge moon that is only drawn as far as half way down, line by line, with craters, and a bright bar going round where the next line will be",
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



FL = -720.0
LINE = -0.16


def moon(w):
    """It has got about as far down as here."""
    r = np.random.default_rng(11)
    cr = [(W.unit(np.array(p)), z) for p, z in (((-0.45, 0.55, 0.75), 0.20), ((0.30, 0.20, 0.95), 0.27), ((0.62, 0.62, 0.45), 0.17), ((-0.12, 0.80, 0.55), 0.11), ((-0.80, 0.12, 0.60), 0.15), ((-0.24, 0.10, 0.98), 0.12), ((0.85, 0.10, 0.40), 0.13), ((-0.7, 0.3, -0.7), 0.25), ((0.5, 0.4, -0.8), 0.30), ((0.0, 0.9, -0.4), 0.18))]
    sea = [(W.unit(np.array(p)), z) for p, z in (((-0.36, 0.34, 0.86), 0.17), ((0.75, 0.36, 0.55), 0.15))]
    w.part = "moon so far"
    rows = 21
    for i in range(rows):
        la = LINE + 0.05 + (1.50 - LINE - 0.05) * (i + 0.5) / rows; n = max(4, int(math.tau * 490 * math.cos(la) / 50))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n); near = min((math.acos(max(-1, min(1, float(d @ p)))) / z, z) for p, z in cr); dark = any(math.acos(max(-1, min(1, float(d @ p)))) < z * (1 + 0.2 * math.sin(9 * d[0] + 7 * d[1])) for p, z in sea)
            w.plate(d * (478 if near[0] < 0.8 else 490), d, np.cross(UP, d), (30, 14, 47), W.BLUE if near[0] < 0.80 else RUBY if dark else GOLD)
    w.part = "edge of a crater"
    for p, z in cr:
        s, v = W.tangent_pair(p); n = int(math.tau * math.sin(z) * 500 / 36)
        for k in range(n):
            g = math.tau * k / n; d = W.unit(p * math.cos(z) + (s * math.cos(g) + v * math.sin(g)) * math.sin(z))
            if d[1] > math.sin(LINE + 0.07):
                w.plate(d * 512, d, -s * math.sin(g) + v * math.cos(g), (20, 30, 34), GOLD)
        w.ring(p * 500, p, 17, 26, 14, 7, GOLD)
    w.part = "bar where the next line will be"
    R = 512 * math.cos(LINE); n = int(math.tau * R / 60)
    for k in range(n):
        d = at(LINE, math.tau * k / n); w.plate(d * 516, d, np.cross(UP, d), (26, 24, 57), JADE)
    w.part = "bit that has not come yet"
    for i in range(9):
        la = LINE - 0.13 * (i + 1); n = max(6, int(math.tau * 490 * math.cos(la) / 58))
        for k in range(n):
            d = at(la, math.tau * k / n); w.plate(d * 484, d, np.cross(UP, d), (9, 10, 55), W.BLUE)
    for k in range(16):
        g = math.tau * k / 16; w.rod([at(y, g) * 478 for y in np.linspace(LINE - 0.08, -1.35, 10)], 8, 9, 58, W.BLUE, normal=on_(g, 0, 1))
    w.part = "needle"
    p, n = spot(FACE, -0.30, LINE - FACE[1] * 0, 545); w.rod([p, p + n * 30 + X * -120 - UP * 70, p + n * 20 + X * -250 - UP * 190], 26, 22, 44, RUBY, normal=n); ball(w, p, 26, n, RUBY, 16, 10)


def hut(w):
    n = 46; TT = (GOLD, RUBY, JADE)
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.72:
            continue
        for j in range(8):
            y = -600 + 160 * j; R = min(1040, math.sqrt(1112 ** 2 - (abs(y) + 80) ** 2) - 12); w.part = "plank"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.93, 15, 154), W.BLUE)
        w.part = "radio set"
        m = k % 23
        if 3 <= m <= 20 or math.sin(a) > -0.2:
            for j, y in enumerate((-470, -330, -190)):
                R = 930; wd = math.tau * R / n; w.part = "radio set"; w.plate(on_(a, y, R), o, UP, (wd * 0.96, 40, 130), JADE if (k // 3 + j) % 3 == 0 else W.BLUE)
                q = (k * 5 + j * 3) % 4
                w.part = "dial and lamp"
                if q < 2:
                    w.ring(on_(a, y + 14, R - 32), o, 36, 17, 12, 12, TT[(k + j) % 3]); w.plate(on_(a, y + 20, R - 36), o, UP + t * math.sin(k), (8, 10, 34), W.BLUE)
                elif q == 2:
                    for e in (-1, 0, 1):
                        w.ring(on_(a, y + 30 * e, R - 30), o, 13, 18, 10, 7, TT[(k + j + e) % 3])
                else:
                    for e in range(5):
                        w.plate(on_(a, y - 40 + 20 * e, R - 28), o, t, (9, 13, wd * 0.66), GOLD if e % 2 else RUBY)
        elif abs(math.cos(a)) < 0.4:
            pass
    w.part = "shelf"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) < 0.68:
            w.plate(on_(a, -112, 915), UP, on_(a + math.pi / 2, 0, 1), (110, 16, 118), GOLD)
    w.part = "floor"
    for i in range(-8, 9):
        h = math.sqrt(max(0, 830 ** 2 - (98 * i) ** 2)); m = max(1, int(h / 170))
        for j in range(-m, m):
            w.plate(np.array([98.0 * i, FL - 12, 170.0 * (j + 0.5)]), UP, Z, (92, 14, 163), W.BLUE)
    w.part = "wire dish"
    for e in (-1, 1):
        c = np.array([640.0 * e, 470.0, -300.0]); ax = W.unit(np.array([-0.35 * e, 0.45, 0.8])); s, v = W.tangent_pair(ax)
        for R in (70, 140, 210, 270):
            w.ring(c + ax * R * R / 520, ax, R, 13, 13, int(math.tau * R / 46), JADE if R != 270 else GOLD)
        for k in range(12):
            g = math.tau * k / 12; d = s * math.cos(g) + v * math.sin(g); w.rod([c + d * R + ax * R * R / 520 for R in (20, 90, 160, 230, 272)], 11, 11, 60, JADE, normal=ax)
        for k in range(3):
            g = math.tau * k / 3; d = s * math.cos(g) + v * math.sin(g); w.rod([c + d * 262 + ax * 128, c + ax * 230], 10, 10, 70, GOLD, normal=d)
        w.ring(c + ax * 236, ax, 26, 40, 14, 9, RUBY)
    w.part = "front of the moon on the wall"
    c = np.array([0.0, 640.0, -780.0]); f = W.unit(-c); s = np.cross(UP, f); v = np.cross(f, s)
    pan(w, c - f * 20, f, s, 330, 330, W.BLUE, 84, 11); w.ring(c, f, 128, 11, 18, 26, GOLD)
    for x, y, R in ((-40, 40, 40), (36, 54, 28), (30, -20, 34), (-50, -46, 22)):
        w.ring(c + s * x + v * y, f, R * 0.6, 11, R * 0.8, 9, RUBY)


def people(w):
    H = ((-480, 470, 0.9, 0.2, RUBY, 1.3, ((0.8, 0.5), (0.7, 0.2))), (-700, 130, 1.0, 0.1, JADE, 1.15, ((0.3, 1.0), (0.3, -0.8))), (680, 160, -1.0, 0.1, RUBY, 1.2, ((0.8, 0.3), (0.8, 0.3))), (-620, -330, 0.9, 0.5, GOLD, 1.1, ((0.4, 0.9), (0.4, 0.9))), (610, -360, -0.8, 0.5, JADE, 1.1, ((0.3, -0.8), (0.8, 0.7))))
    for x, z, fx, fz, t, k, hands in H:
        w.part = "somebody who has not sat down"
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), t, k, W.BLUE if t != W.BLUE else GOLD, hands, W.BLUE)
        w.part = "headphones"
        for q in range(7):
            g = math.pi * q / 6; w.plate(p(4 * k, (300 + 52 * math.sin(g)) * k, 52 * k * math.cos(g)), s * math.cos(g) + u * math.sin(g), f, (22 * k, 11, 25 * k), GOLD if t != GOLD else RUBY)
        for e in (-1, 1):
            w.ring(p(4 * k, 294 * k, 56 * e * k), s, 18 * k, 16, 13, 8, GOLD if t != GOLD else RUBY)
    w.part = "strip of paper"
    pts = [np.array([-250.0 + 640 * t + 60 * math.sin(9 * t), FL + 24 + 60 * abs(math.sin(8 * t)) + (260 * (1 - t / 0.12) if t < 0.12 else 0), 520.0 + 250 * math.sin(1.1 * math.pi * t) * 1.0]) for t in np.linspace(0, 1, 40)]
    w.rod(pts, 92, 7, 38, W.BLUE, normal=UP)
    for k, p in enumerate(pts[2:-1]):
        w.plate(p + UP * 9, UP, Z, (5, 7, 26 + 34 * abs(math.sin(2.3 * k))), RUBY if k % 3 else GOLD)
    w.part = "samovar"
    c = np.array([420.0, FL, 640.0])
    for h, R in ((16, 60), (46, 40), (84, 66), (122, 78), (160, 70), (194, 44), (222, 30)):
        w.ring(c + UP * h, UP, R, 34, 13, max(9, int(R / 4.6)), GOLD)
    w.rod([c + UP * 88 + Z * 74, c + UP * 84 + Z * 112, c + UP * 62 + Z * 116], 14, 14, 24, RUBY, normal=X)
    for e in (-1, 1):
        w.ring(c + UP * 136 + X * 92 * e, Z, 20, 11, 9, 9, RUBY)
    w.part = "glass of tea"
    for x, z in ((250, 740), (300, 690), (170, 790)):
        q = np.array([float(x), FL, float(z)]); w.ring(q + UP * 20, UP, 24, 34, 9, 9, GOLD); w.ring(q + UP * 54, UP, 24, 30, 8, 9, JADE)
    w.part = "cat on the warm bit"
    c = on_(math.pi - 0.42, -96, 880); f = W.unit(X * 0.9 + Z * 0.5); s = np.cross(UP, f); w.rod([c + UP * 32 + s * 60 * math.cos(g) + f * 34 * math.sin(g) for g in np.linspace(-0.3, math.pi + 0.3, 7)], 52, 46, 36, RUBY, normal=UP); ball(w, c + UP * 40 + s * 58 + f * 24, 32, UP, RUBY, 18, 11)
    for e in (-1, 1):
        w.plate(c + UP * 74 + s * (58 + 17 * e) + f * 22, f, UP, (16, 9, 22), RUBY)
    w.part = "stove"
    c = np.array([-190.0, FL, 730.0]); 
    for j in range(4):
        w.ring(c + UP * (30 + 42 * j), UP, 66, 40, 15, 14, RUBY if j != 1 else GOLD)
    w.ring(c + UP * 178, UP, 50, 13, 40, 13, W.BLUE)


def build(w):
    moon(w)
    people(w)
    hut(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moon so far", "edge of a crater", "bar where the next line will be", "bit that has not come yet", "needle", "plank", "radio set", "dial and lamp", "shelf", "floor", "wire dish", "front of the moon on the wall", "somebody who has not sat down", "headphones", "strip of paper", "samovar", "glass of tea", "cat on the warm bit", "stove")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Lighthouse", "cytoplasm": ("Haunting", "streams"), "sky": "Shecomesdowneventually"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Tardigrade", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
