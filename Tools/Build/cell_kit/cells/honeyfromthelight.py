"""The inside of a bedroom wall in an old farmhouse, from the wall's side."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, turned, line

KEY = "honeyfromthelight"
SEED = 5267
NAME = "There Was Honey Coming Out of the Light Switch"
DESCRIPTION = "They had always said that the house hummed. The estate agent had said that it was the fridge. They had lived there for four years and in the summer the wall by the bed was warm, and if you put your ear on it then it stopped, and you both waited. Then one morning she went to turn the light on and her finger stuck to it. It was honey. It had come down behind the paper for eighty years and it had got as far as the switch. They fetched a man, and the man put a glass against the wall, and listened, and went along a bit, and listened, and went along a bit more, and he went right round the corner on to the landing, and he took his hat off. He said it goes up to the roof. He said that there were about sixty thousand of them, and that they had been in there since before the war, and that if you looked at it from their side then somebody had come and put a bedroom on the end of their house. The core is the switch, from behind. It is still on."
ORIGIN = {
    "maker": "a queen who thought that it was a tree",
    "today": "if the wall stops when you listen to it then it is listening to you",
    "needs": "long curtains of honeycomb hanging down in the dark between the bricks and the back of the wallpaper, one behind the other, with six sided cells, some full and some shut and some with somebody's face looking out, thousands of bees going up and down in lines, two dancing, one bigger one with everybody turned to look at her, wooden laths with gaps in, a pipe, an electric wire with honey running along it, drips as long as a door, a nail with a picture hanging on the other side of it, a glass against the wall with a very large ear behind it, a mouse who has had enough, and in the middle the back of a round brass switch with honey all over it",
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



FL = -620.0


def switch(w):
    w.part = "brass switch"
    drip = lambda x: 0.30 + 0.16 * math.sin(7 * x + 1) + 0.11 * math.sin(17 * x)
    def skin(x, y, d):
        return GOLD if y > drip(math.atan2(d[0], d[2])) - 0.1 else W.BLUE
    coat(w, skin, 1000, 488, size=(52, 16, 64)); w.part = "ring on the switch"
    for r0, T, wd in ((0.62, RUBY, 40), (0.80, W.BLUE, 34)):
        m = int(math.tau * 500 * r0 / 46)
        for i in range(m):
            g = math.tau * i / m; d = np.array([r0 * math.cos(g), r0 * math.sin(g), math.sqrt(1 - r0 * r0)]); w.plate(d * 512, d, W.unit(np.array([-math.sin(g), math.cos(g), 0])), (wd, 26, 43), T)
    w.part = "knob of the switch"
    for j in range(5):
        r = 118 - 13 * j - 7 * (j == 4); w.ring(np.array([0.0, 30 + 9 * j, 508 + 27 * j]), W.unit(np.array([0, 0.33, 1])), r, 30, 18, max(8, int(r / 6)), JADE)
    for d in W.fibonacci(18):
        if d[2] > 0.2:
            w.plate(np.array([0.0, 74, 632]) + d * np.array([62, 62, 24]), d, np.cross(UP, d) + 1e-3 * X, (32, 14, 34), JADE)
    w.part = "screw"
    for e in (-1, 1):
        d = W.unit(np.array([0.71 * e, 0.0, 0.70])); w.ring(d * 522, d, 27, 26, 15, 9, W.BLUE); w.plate(d * 528, d, W.unit(UP + X * 0.5), (12, 13, 48), RUBY)
    w.part = "drip of honey"
    for i, (g, L) in enumerate(((-0.85, 150), (-0.42, 250), (0.1, 190), (0.48, 300), (0.9, 170), (1.5, 260), (2.3, 190), (3.0, 280), (-1.6, 220), (-2.4, 260))):
        p = np.array([math.sin(g) * 440, -250.0, math.cos(g) * 440]); p = W.unit(p) * 512; o = W.unit(p * np.array([1, 0, 1])); w.rod([p + UP * 60, p + o * 16 - UP * 20, p + o * 20 - UP * L], 32, 26, 40, GOLD, normal=o, taper=lambda t: 1.0 - 0.72 * t); ball(w, p + o * 20 - UP * (L + 18), 23, UP, GOLD, 17, 13)


def comb(w, c, n, s, W_, H, seed):
    """one curtain of honeycomb: rows of six sided cells on the side that you see, and a rounded bottom"""
    r = np.random.default_rng(seed); k = 37.0; col = int(W_ / (k * 1.732)); row = int(H / (k * 1.5)); queen = (row // 2, col // 2)
    for j in range(row):
        for i in range(col):
            x = (i - (col - 1) / 2 + 0.5 * (j % 2)) * k * 1.732; y = -j * k * 1.5; q = abs(x) / (W_ / 2)
            if -y > H * (1 - 0.55 * q ** 2.2) or np.linalg.norm(c + s * x + UP * y) > 1130 or np.linalg.norm(c + s * x + UP * y) < 590:
                continue
            p = c + s * x + UP * y; kind = r.random(); w.part = "honeycomb"
            for g in range(6):
                a = math.pi / 3 * g + math.pi / 6; o = s * math.cos(a) + UP * math.sin(a)
                if g < 3 or j == row - 1:
                    w.plate(p + o * k * 0.84, o, n, (k * 0.92, 8, 42), GOLD)
            if kind < 0.34:
                w.part = "cell that is shut"; w.plate(p + n * 6, n, UP, (43, 12, 43), W.BLUE)
            elif kind < 0.52:
                w.part = "cell full of honey"; w.plate(p - n * 9, n, UP, (43, 12, 43), JADE)
            elif kind < 0.60:
                w.part = "face looking out"; w.plate(p + n * 2, n, UP, (27, 14, 27), RUBY)
                for e in (-1, 1):
                    w.plate(p + n * 13 + s * 9 * e + UP * 3, n, UP, (10, 8, 15), JADE); w.rod([p + n * 10 + s * 5 * e + UP * 12, p + n * 27 + s * 13 * e + UP * 21], 8, 8, 24, RUBY, normal=n)


def bee(w, c, f, u, k, wings=True):
    f = W.unit(f); u = W.unit(u - f * float(u @ f)); s = np.cross(u, f)
    for q in range(4):
        w.plate(c - f * (10 + 17 * q) * k, f, s, ((34 - 5 * abs(q - 1)) * k, 14 * k, (34 - 5 * abs(q - 1)) * k), GOLD if q % 2 else RUBY)
    w.plate(c + f * 15 * k, f, s, (26 * k, 18 * k, 28 * k), RUBY)
    if wings:
        for e in (-1, 1):
            w.plate(c + s * 28 * e * k + u * 15 * k - f * 14 * k, W.unit(u + s * 0.3 * e), W.unit(s * e - f * 0.8), (19 * k, 7, 50 * k), W.BLUE)


def curtains(w):
    for i, (a, R, W_, H) in enumerate(((0.52, 850, 420, 640), (0.06, 800, 460, 800), (-0.48, 800, 440, 700), (math.pi - 0.52, 850, 420, 720), (math.pi - 0.06, 800, 460, 620), (math.pi + 0.48, 800, 440, 800), (-1.20, 790, 480, 740), (-1.95, 790, 480, 660))):
        o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); top = min(640, math.sqrt(1120 ** 2 - (R + 60) ** 2 - 0.0) - 10); comb(w, on_(a, top, R), -o, s, W_, H, 80 + i)
    w.part = "bee"; r = np.random.default_rng(60000)
    for i in range(74):
        a = r.uniform(0, math.tau); y = r.uniform(-480, 480); R = r.uniform(690, 760)
        if math.sin(a) > 0.80:
            continue
        o = -on_(a, 0, 1); t = on_(a + 1.5708, 0, 1); bee(w, on_(a, y, R), W.unit(UP * r.choice([-1, 1]) + t * r.uniform(-0.6, 0.6)), o, r.uniform(0.8, 1.15))
    w.part = "queen, and everybody looking at her"; a = 0.60; c = on_(a, -120, 740); o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); bee(w, c, UP, o, 1.8, False); w.ring(c + UP * 42, UP, 22, 17, 10, 8, JADE)
    for q in range(9):
        g = q * math.tau / 9; v = s * math.cos(g) + UP * math.sin(g); bee(w, c - UP * 16 + v * 132, -v, o, 0.72)
    w.part = "two bees dancing"; c = np.array([-190.0, -300.0, 780.0])
    for e in (-1, 1):
        bee(w, c + X * 48 * e, W.unit(UP + X * 0.7 * e), Z, 1.2)


def wall(w):
    r = np.random.default_rng(1938); w.part = "brick"; n = 30
    for i in range(n):
        for j in range(9):
            a = math.tau * (i + 0.5 * (j % 2)) / n; y = -470 + 118 * j; R = min(1020, math.sqrt(1160 ** 2 - (abs(y) + 60) ** 2))
            if math.sin(a) > 0.70 or r.random() < 0.10:
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + 1.5708, 0, 1), (108, 26, math.tau * R / n * 0.94), W.BLUE if r.random() < 0.86 else (JADE, JADE, RUBY)[int(r.integers(3))])
    w.part = "beam at the bottom"
    for i in range(-8, 9):
        for j in range(-4, 5):
            x, z = 104.0 * i, 206.0 * j + 103 * (i % 2)
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 6, z]), UP, Z, (99, 22, 200), W.BLUE)
    w.part = "wire with honey running along it"
    for e in (-1, 1):
        P = [np.array([400.0 * e, 60, 330.0]), np.array([600.0 * e, 200, 420.0]), np.array([690.0 * e, 420, 380.0]), np.array([660.0 * e, 640, 300.0])]; w.rod(P, 22, 22, 40, JADE, normal=Z)
        for q in range(3):
            c = P[1] * (1 - q / 3) + P[2] * q / 3; w.rod([c - UP * 10, c - UP * (70 + 34 * q)], 17, 14, 30, GOLD, normal=Z, taper=lambda t: 1 - 0.6 * t)
    w.part = "glass against the wall"; c = np.array([360.0, -300.0, 760.0]); k = W.unit(np.array([0.55, 0, 0.25]))
    for q in range(4):
        w.ring(c + k * 36 * q, k, 58 - 5 * q, 35, 8, 13, W.BLUE)
    w.part = "very large ear"; c = c + k * 190; s = W.unit(np.cross(UP, k))
    for (R, L) in ((108, 1.0), (66, 0.8)):
        for q in range(15):
            g = -1.9 + 5.0 * L * q / 14; w.plate(c + s * math.cos(g) * R * 0.72 + UP * math.sin(g) * R, k, W.unit(-s * math.sin(g) * 0.72 + UP * math.cos(g)), (25, 26, R * 0.36), GOLD)
    w.plate(c - UP * 108 + s * 10, k, UP, (54, 24, 44), GOLD)
    w.part = "mouse who has had enough"; c = np.array([-260.0, FL + 40, 720.0]); f = W.unit(np.array([0.5, 0, 0.8])); s = np.cross(UP, f); ball(w, c, 40, UP, RUBY, 26, 16); ball(w, c + f * 44 + UP * 40, 29, UP, RUBY, 20, 13)
    for e in (-1, 1):
        w.ring(c + f * 34 + UP * 78 + s * 27 * e, f, 17, 12, 9, 8, RUBY); w.plate(c + f * 73 + UP * 47 + s * 12 * e, f, UP, (9, 8, 12), JADE); w.rod([c + f * 32 + s * 24 * e + UP * 16, c + f * 40 + s * 34 * e + UP * 62], 10, 10, 26, RUBY, normal=f)
    w.rod([c - f * 38, c - f * 92 + s * 24, c - f * 130 - s * 20], 9, 9, 28, RUBY, normal=UP)


def build(w):
    switch(w)
    wall(w)
    curtains(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass switch", "ring on the switch", "knob of the switch", "screw", "drip of honey", "honeycomb", "cell that is shut", "cell full of honey", "face looking out", "bee", "queen, and everybody looking at her", "two bees dancing", "brick", "beam at the bottom", "wire with honey running along it", "glass against the wall", "very large ear", "mouse who has had enough")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Honeycomb", "cytoplasm": ("Spore", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Hops", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.51},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Wasp", "element": "Time", "count": 3},
    {"species": "Bear", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
]
HIVES = []
