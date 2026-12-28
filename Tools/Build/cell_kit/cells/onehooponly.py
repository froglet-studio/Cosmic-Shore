"""A brewery at the end of Tottenham Court Road, on a Monday in October 1814, at half past five."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "onehooponly"
SEED = 5161
NAME = "It Was Only One Hoop"
DESCRIPTION = "They were very proud of it. It was as high as a house, and there was another brewery that had a big one, so they had made a bigger one, and when it was finished two hundred people had their dinner in it. It had twenty-nine iron hoops, and at half past four one of them fell off. It weighed as much as a cow. A man called George went to look, and he said that it did that quite often, and he wrote a note to somebody about it, and he was still standing there with the note in his hand. Then it went. It went through the back wall, and it knocked over all of the other ones on the way, and they went as well. There was a wave fifteen feet high going down New Street, and it was beer. It went in at the front doors. People got up on their tables. There were chairs going past, and a cat in a hat box, and a policeman, and somebody's tea. In the newspapers they said that everybody had come running with their jugs and their saucepans, but that was not true. The people who were there said that they had all gone quiet, so that they could hear if anybody was calling. It went to the court, and the judge said that it was nobody's fault. The street smelled for months. The core is the big one. It has got twenty-eight hoops on. It is still making up its mind."
ORIGIN = {
    "maker": "some people who wanted a bigger one than the other people",
    "today": "if one hoop comes off then go and stand somewhere else",
    "needs": "a high brick brewhouse lined with giant wooden tubs in iron hoops, ladders and walkways and a man standing with a note in his hand, taps and copper pipes and a big kettle with a chimney, one hoop lying bent on the floor, a wave of dark beer with a foaming curled edge bursting out at the front and running round the room, with a table and a chair and a cradle and a cat in a hat box and barrels going along on top of it, and in the middle an enormous round vat of dark staves with iron hoops, split down the front, with beer coming out",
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


def split(y):
    return 0.10 + 0.09 * math.sin(0.021 * y) + 0.00022 * max(0, 140 - y)


def vat(w):
    """It is still making up its mind."""
    def R_(y):
        return math.sqrt(max(505 ** 2 - y * y, 1)) if False else 505 + 52 * math.cos(y / 500 * math.pi / 2) - 0
    w.part = "stave"
    N = 58
    for k in range(N):
        a = math.tau * k / N; g = (a - math.pi / 2 + math.pi) % math.tau - math.pi
        for j in range(9):
            y = -470 + 1000 * (j + 0.5) / 9
            if abs(g) < split(y):
                continue
            R = R_(y); w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / N * 0.90, 13, 105), GOLD if (k * 5 + j) % 11 else W.BLUE)
    w.part = "hoop"
    for q, y in enumerate((-440, -330, -215, -100, 10, 235, 350, 465)):
        R = R_(y) + 25; m = 52
        for k in range(m):
            a = math.tau * k / m; g = (a - math.pi / 2 + math.pi) % math.tau - math.pi
            if abs(g) < split(y) * 0.6 and y < 200:
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (44, 17, math.tau * R / m * 0.95), JADE)
    w.part = "beer in the split"
    for j in range(17):
        y = -470 + 960 * (j + 0.5) / 17; b = split(y); m = max(1, int(b * 2 * 500 / 48))
        for i in range(m):
            a = math.pi / 2 - b + 2 * b * (i + 0.5) / m; w.plate(on_(a, y, 520), on_(a, 0, 1), UP, (2 * b * 500 / m * 0.92, 18, 52), RUBY)
    w.part = "top of the beer"
    for q in range(40, 480, 74):
        m = max(5, int(math.tau * q / 84))
        for k in range(m):
            a = math.tau * k / m; y = max(505, math.sqrt(max(0, 500 ** 2 - q * q)) + 12); w.plate(on_(a, 540, q), UP, on_(a, 0, 1), (76, 16, 68), JADE if (k + q // 74) % 3 else W.BLUE)
    w.part = "rim"
    w.ring(UP * 548, UP, 528, 40, 40, 50, W.BLUE)
    w.part = "bottom of the vat"
    for q in range(60, 500, 80):
        m = max(5, int(math.tau * q / 84))
        for k in range(m):
            w.plate(on_(math.tau * k / m, -512, q), UP, on_(math.tau * k / m, 0, 1), (72, 18, 76), W.BLUE)
    w.part = "leg of the vat"
    for k in range(10):
        a = math.tau * (k + 0.5) / 10; w.rod([on_(a, FL + 4, 440), on_(a, -530, 440)], 74, 74, 50, W.BLUE, normal=on_(a, 0, 1))


def wave(w):
    w.part = "wave of beer"
    r = np.random.default_rng(9)
    for i in range(46):
        a = -0.62 + (math.pi + 1.24) * (i + 0.5) / 46; front = math.sin(a)
        for j in range(-3, 5):
            R = 640 + 66 * j; y = FL + 34 + (240 + 80 * math.sin(3.2 * a + 1)) * math.exp(-((j - 2.6) / 1.35) ** 2) - (26 if front > 0.8 else 0); 
            if front > 0.85 and j > 3:
                continue
            nn = W.unit(UP + on_(a, 0, 1) * 0.42 * (1 if j > 2.6 else -1) * (0.3 if abs(j - 2.6) < 0.7 else 1)); w.plate(on_(a, y, R), nn, on_(a + math.pi / 2, 0, 1), (68, 20, R * (math.pi + 1.24) / 46 * 0.95), RUBY)
    w.part = "foam"
    for i in range(90):
        a = -0.62 + (math.pi + 1.24) * (i + 0.5) / 90
        c = on_(a, FL + 66 + (240 + 80 * math.sin(3.2 * a + 1)) * 0.98 - (26 if math.sin(a) > 0.8 else 0), 822 + 24 * math.sin(5 * i))
        if math.sin(a) > 0.9:
            continue
        d = W.unit(r.normal(0, 1, 3)); w.plate(c, d, np.cross(d, X), (30, 26, 34), JADE); d = W.unit(r.normal(0, 1, 3)); w.plate(c + UP * 34 + on_(a, 0, 20), d, np.cross(d, X), (20, 18, 24), JADE)


def going(w):
    def top(a, R):
        j = (R - 640) / 66; return FL + 60 + (240 + 80 * math.sin(3.2 * a + 1)) * math.exp(-((j - 2.6) / 1.35) ** 2)
    w.part = "table with somebody's tea on"
    a = 0.60; c = on_(a, top(a, 790) + 66, 790); u = W.unit(UP + X * 0.3); s = W.unit(np.cross(u, Z)); f = np.cross(s, u)
    pan(w, c, u, s, 190, 120, GOLD, 48, 13)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + s * 80 * a_ + f * 46 * b_ - u * 14, c + s * 80 * a_ + f * 46 * b_ - u * 92], 15, 15, 40, GOLD, normal=s)
    w.ring(c + u * 28, u, 26, 34, 11, 9, JADE); w.rod([c + u * 28 + s * 38, c + u * 44 + s * 62], 13, 13, 18, JADE, normal=f); w.ring(c + u * 20 + s * 66 + f * 20, u, 15, 20, 9, 7, W.BLUE)
    w.part = "cat in a hat box"
    a = math.pi - 0.62; c = on_(a, top(a, 780) + 40, 780)
    for j in range(3):
        w.ring(c + UP * 30 * j, UP, 74, 28, 13, 17, (GOLD, JADE, GOLD)[j])
    ball(w, c + UP * 118, 42, UP, JADE, 22, 12)
    for e in (-1, 1):
        w.plate(c + UP * 164 + X * 24 * e, Z, UP, (24, 11, 34), JADE); w.plate(c + UP * 126 + X * 17 * e + Z * 46, Z, UP, (12, 9, 13), RUBY)
    w.part = "chair"
    a = math.pi - 0.15; c = on_(a, top(a, 800) + 60, 800); w.plate(c, UP, X, (84, 13, 84), GOLD)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + X * 34 * a_ + Z * 34 * b_ - UP * 10, c + X * 34 * a_ + Z * 34 * b_ - UP * 70], 13, 13, 32, GOLD, normal=X)
        w.rod([c - X * 36 + Z * 34 * a_ + UP * 10, c - X * 46 + Z * 34 * a_ + UP * 122], 13, 13, 38, GOLD, normal=Z)
    for h in (50, 90):
        w.plate(c - X * 42 + UP * h, X, Z, (22, 9, 56), GOLD)
    w.part = "barrel"
    for a, y in ((0.15, 0), (-0.25, 10), (math.pi + 0.3, 0), (1.02, 0), (math.pi - 1.0, 0)):
        c = on_(a, top(a, 790) + 40, 790); d = W.unit(on_(a + 1.2, 0.35, 1))
        for j in range(5):
            w.ring(c + d * (34 * j - 68), d, 46 + 13 * math.sin(math.pi * (j + 0.5) / 5), 32, 13, 13, W.BLUE if j in (1, 3) else GOLD)
    w.part = "hoop that came off"
    w.ring(np.array([0.0, FL + 34, 800.0]), W.unit(UP + X * 0.12), 112, 42, 13, 22, JADE)


def house(w):
    n = 48
    for j in range(13):
        y = -590 + 96 * j; R = min(1040, math.sqrt(1112 ** 2 - (abs(y) + 48) ** 2) - 12)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) < 0.74:
                w.part = "brick"; w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 14, 91), W.BLUE)
    w.part = "other vat"
    for a in (-0.20, -0.72, -1.24, -1.90, -2.42, math.pi + 0.20):
        c = on_(a, 0, 850)
        for j in range(5):
            w.ring(UP * (-240 + 92 * j) + c, UP, 118 - 4 * j, 84, 20, 14, GOLD if j % 2 else W.BLUE); w.ring(UP * (-284 + 92 * j) + c, UP, 139 - 4 * j, 13, 14, 16, JADE)
        q = c * 0.86 - UP * 270; w.rod([q, q - on_(a, 0, 40), q - on_(a, 40, 46)], 17, 17, 24, JADE, normal=np.cross(UP, on_(a, 0, 1)))
    w.part = "walkway"
    for k in range(44):
        a = math.tau * (k + 0.5) / 44
        if math.sin(a) < 0.60:
            w.plate(on_(a, 226, 930), UP, on_(a + math.pi / 2, 0, 1), (120, 14, 124), W.BLUE); w.plate(on_(a, 316, 868), UP, on_(a + math.pi / 2, 0, 1), (16, 15, 118), GOLD); w.rod([on_(a, 238, 868), on_(a, 306, 868)], 13, 13, 34, GOLD, normal=on_(a, 0, 1))
    w.part = "George with the note"
    p, f, u, s = man(w, on_(0.42, 236, 925), W.unit(-on_(0.42, 0, 1) + Z * 0.7), JADE, 0.95, RUBY, ((0.9, 0.6), (0.5, 0.9)), W.BLUE); w.plate(p(104, 268, 40), f, u, (40, 9, 52), W.BLUE)


def build(w):
    vat(w)
    going(w)
    wave(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stave", "hoop", "beer in the split", "top of the beer", "rim", "bottom of the vat", "leg of the vat", "wave of beer", "foam", "table with somebody's tea on", "cat in a hat box", "chair", "barrel", "hoop that came off", "brick", "other vat", "walkway", "George with the note")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Barrels", "membrane": "Foam", "cytoplasm": ("Secondserve", "streams"), "sky": "Millchimneys"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
