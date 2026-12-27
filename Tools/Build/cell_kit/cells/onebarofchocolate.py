"""A steel ball with two men in it, on the bottom of the deepest place in the sea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "onebarofchocolate"
SEED = 5100
NAME = "They Had One Bar of Chocolate"
DESCRIPTION = "It is seven miles, straight down, and it took them five hours. There is nowhere to put your knees. There are a hundred and thirty dials, and most of them are to tell you about the other ones. At thirty thousand feet there was a bang. The whole thing shook, like a door, and they looked at each other, and one of them tapped a dial. It was the window in the passage. It had cracked. They decided not to mention it to the people upstairs until later. It is as cold as a fridge and it drips, and they have brought one bar of chocolate, and they have been very fair about it. Nobody has ever been here. Everybody said that there would be nothing. Nothing could live down here, they said, not under that, it would be like having a cow stand on your thumb. So they landed, and they put the lamp on, and they wiped the window. The core is what was on the other side of it. It is a flat sort of person with both eyes on the same side of its face. It has never seen a light before. It would like to know if they are going to finish that."
ORIGIN = {
    "maker": "two men who did not both like nuts",
    "today": "if something goes bang then tap a dial",
    "needs": "the inside of a round steel ball covered in dials with needles, switches, pipes, wheels and wires, two tall men in woolly jumpers folded up on two little seats with their knees by their ears, a bar of chocolate with squares gone, a drip, a thermos, a telephone on a wire, a lamp, a hatch in the roof with a wheel on it, thick bolts in rings, pencils on strings, and in the middle a round window with a rim of bolts and a flat fish looking in through it with both of its eyes on one side and its mouth a bit open",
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


def fish(w):
    """It would like to know if they are going to finish that."""
    w.part = "flat fish"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x + 0.36, y - 0.22) < 0.17 or math.hypot(x - 0.10, y - 0.36) < 0.15:
                return None
            if ((x - 0.12) / 0.26) ** 2 + ((y + 0.30) / 0.10) ** 2 < 1:
                return None
            if (math.sin(9 * x + 2) * math.sin(8 * y + 1)) > 0.55:
                return RUBY
        return GOLD if d @ FACE > 0.05 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    round_eye(w, -0.36, 0.22, [(96, 24, W.BLUE), (68, 26, JADE), (36, 28, W.BLUE)], 512); round_eye(w, 0.10, 0.36, [(84, 24, W.BLUE), (58, 26, JADE), (30, 26, W.BLUE)], 512)
    w.part = "mouth"
    for q in range(20):
        g = math.tau * q / 20
        p, m = spot(FACE, 0.12 + 0.27 * math.cos(g), -0.30 + 0.115 * math.sin(g) + 0.10 * math.cos(g), 516)
        w.plate(p, m, X * -math.sin(g) * 2.2 + UP * math.cos(g), (28, 28, 38), JADE)
    w.part = "fin"
    for i in range(34):
        a = math.tau * i / 34
        d = X * math.cos(a) + UP * math.sin(a)
        w.rod([d * 508 - FACE * 40, d * (570 + 12 * math.sin(5 * a)) - FACE * 60, d * (620 + 16 * math.sin(5 * a)) - FACE * 50], 48, 13, 46, GOLD if i % 3 else RUBY, normal=FACE, taper=lambda t: 1.1 - 0.35 * t)
    w.part = "window"
    w.ring(FACE * 300, FACE, 520, 84, 34, 40, W.BLUE)
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        w.ring(FACE * 352 + (X * math.cos(a) + UP * math.sin(a)) * 520, FACE, 17, 24, 15, 6, JADE)


def dial(w, c, o, R, t, th, i):
    u = W.unit(np.cross(o, UP)); v = np.cross(u, o)
    n = max(9, int(math.tau * R / 24))
    w.ring(c, o, R, 27, 15, n, t)
    w.plate(c - o * 7, o, UP, (R * 1.3, 8, R * 1.3), W.BLUE)
    d = u * math.cos(th) + v * math.sin(th)
    w.plate(c + o * 5 + d * R * 0.30, o, d, (8, 9, R * 0.85), GOLD if t != GOLD else RUBY)


def ball_of_steel(w):
    i = 0
    n = 210
    w.part = "dial"
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n; g = 2.39996 * k; s = math.sqrt(1 - z * z)
        d = np.array([s * math.cos(g), z, s * math.sin(g)])
        if d @ FACE > 0.62 or d[1] > 0.88:
            continue
        i += 1
        o = -d
        c = d * 930
        kind = i % 5
        if kind in (0, 1, 2):
            w.part = "dial"
            dial(w, c, o, (76, 52, 64)[kind], (GOLD, W.BLUE, JADE, W.BLUE, RUBY, W.BLUE)[(i // 2) % 6], 2.4 * k, i)
        elif kind == 3:
            w.part = "switch"
            u = W.unit(np.cross(o, UP + 0.01 * X)); v = np.cross(u, o)
            w.plate(c - o * 6, o, v, (128, 10, 92), W.BLUE)
            for a in range(3):
                for b in range(2):
                    p = c + u * (a - 1) * 40 + v * (b - 0.5) * 44
                    w.plate(p + o * 12, W.unit(o + v * (0.8 if (a + b + i) % 2 else -0.8)), v, (12, 13, 27), (RUBY, JADE)[(a + b + i) % 2])
        else:
            w.part = "wheel"
            t = (RUBY, JADE)[(i // 5) % 2]
            u = W.unit(np.cross(o, UP + 0.01 * X)); v = np.cross(u, o)
            w.ring(c + o * 34, o, 60, 24, 17, 15, t); w.rod([c - o * 10, c + o * 34], 20, 20, 40, W.BLUE, normal=u)
            for b in range(3):
                e = u * math.cos(math.pi * b / 3) + v * math.sin(math.pi * b / 3); w.rod([c + o * 34 - e * 50, c + o * 34 + e * 50], 10, 10, 48, t, normal=o)
    w.part = "steel"
    n = 430
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n; g = 2.39996 * k; s = math.sqrt(1 - z * z)
        d = np.array([s * math.cos(g), z, s * math.sin(g)])
        if d @ FACE > 0.66:
            continue
        w.plate(d * 1045, d, W.unit(np.cross(d, UP + 0.01 * X)), (150, 22, 150), W.BLUE)
    w.part = "pipe"
    for i, (a0, a1, y0, y1, t) in enumerate(((2.4, 4.4, 330, 480, JADE), (4.0, 6.6, -420, -330, RUBY), (2.6, 3.9, -520, -300, GOLD), (5.0, 6.9, 420, 330, GOLD), (2.45, 3.2, 90, -60, RUBY), (6.2, 6.85, -20, 160, JADE))):
        P = []
        for t_ in np.linspace(0, 1, 22):
            y = y0 + (y1 - y0) * (1 if t_ > 0.5 else 0) + 30 * math.sin(9 * t_) * 0
            P.append(on_(a0 + (a1 - a0) * t_, y, math.sqrt(845 ** 2 - y * y)))
        w.rod(P, 30, 30, 48, t, normal=UP)
    w.part = "hatch"
    c = UP * 900
    w.ring(c, UP, 190, 60, 30, 20, W.BLUE); w.ring(c - UP * 50, UP, 110, 26, 22, 18, RUBY)
    for b in range(3):
        e = X * math.cos(math.pi * b / 3) + Z * math.sin(math.pi * b / 3); w.rod([c - UP * 50 - e * 98, c - UP * 50 + e * 98], 16, 16, 48, RUBY, normal=UP)


def two_men(w):
    """There is nowhere to put your knees."""
    for i, e in enumerate((-1, 1)):
        c = np.array([610.0 * e, -470.0, 430.0]); f = W.unit(np.array([-0.62 * e, 0, 0.55])); s = np.cross(UP, f)
        t = (JADE, RUBY)[i]
        w.part = "stool"
        w.ring(c - UP * 40, UP, 74, 38, 30, 12, GOLD)
        w.part = "man"
        for q in range(5):
            w.ring(c + UP * (22 + 48 * q) + f * 7 * q, W.unit(UP + f * 0.16), (74, 82, 86, 82, 58)[q], 45, 20, 13, t if q % 2 == 0 else W.BLUE)
        h = c + UP * 330 + f * 56
        ball(w, h, 68, UP, W.BLUE, 34, 17, tall=1.15)
        w.rod([h + UP * 58 + s * (-70 + 28 * k) for k in range(6)], 60, 26, 28, t, normal=UP); w.plate(h + UP * 104, UP, f, (54, 40, 54), GOLD)
        for a in (-1, 1):
            w.plate(h + f * 74 + s * 25 * a + UP * 12, f, UP, (15, 13, 21), JADE)
            w.rod([c + s * 56 * a + f * 30, c + s * 92 * a + f * 150 + UP * 200, c + s * 80 * a + f * 170 - UP * 60, c + s * 80 * a + f * 176 - UP * 150], 50, 46, 48, GOLD, normal=s)       # by their ears
            w.rod([c + s * 88 * a + f * 176 - UP * 164, c + s * 88 * a + f * 240 - UP * 168], 46, 36, 40, JADE, normal=UP)
            w.rod([c + s * 88 * a + UP * 220, c + s * 130 * a + UP * 100 + f * 90, c + s * 50 * a + UP * 130 + f * 210], 38, 36, 40, t, normal=UP)
    w.part = "chocolate"                                             # they have been very fair about it
    c = np.array([-330.0, -290.0, 740.0]); u, v = W.unit(np.array([1.0, 0.25, 0.1])), W.unit(np.array([-0.2, 0.9, -0.35]))
    v = W.unit(v - u * (u @ v)); o = np.cross(u, v)
    for a in range(6):
        for b in range(3):
            if a > 3 and b > 3 - (a - 3) * 1.5 or (a, b) == (3, 2):
                continue
            w.plate(c + u * (a - 2.5) * 42 + v * (b - 1) * 42, o, v, (37, 22, 37), RUBY); w.plate(c + u * (a - 2.5) * 42 + v * (b - 1) * 42 + o * 15, o, v, (23, 9, 23), RUBY)
    for a in range(4):
        w.plate(c + u * (a - 4.2) * 40 - o * 14, W.unit(o + u * 0.3 * (-1) ** a), v, (38, 7, 142), GOLD)
    w.part = "drip"
    for k in range(9):
        y = 700 - 34 * k * k * 0.32 - 40 * k
        ball(w, np.array([430.0 + 8 * math.sin(k), y * 0.86, 400.0]), 13 + 2 * (k % 3), UP, JADE, 9, 7, tall=1.4)


def build(w):
    fish(w)
    two_men(w)
    ball_of_steel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flat fish", "eye", "mouth", "fin", "window", "dial", "switch", "wheel", "steel", "pipe", "hatch", "stool", "man", "chocolate", "drip")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Divingboat", "cytoplasm": ("Rolledup", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
