"""A beach at Florence, in Oregon, at a quarter to four in the afternoon in November 1970, about four seconds after."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "quarterofamile"
SEED = 5237
NAME = "They Said That a Quarter of a Mile Was Plenty"
DESCRIPTION = "It had been there for three days. It was forty five feet long and it weighed eight tons, and nobody wanted to go near it, and then the wind changed and nobody could be anywhere else. Whales were not in anybody's job. In the end they asked the people who looked after the roads. If there is a rock on a road then you blow it up, and the bits go in the sea, and the gulls do the rest. So they put half a ton of dynamite under it, on the side away from the water. A man who knew about dynamite happened to be walking past, and he said that he would use a good deal less than that, or else a good deal more. They thanked him. Everybody went and stood on a sand hill a quarter of a mile away, with sandwiches. It went up very well. There was a great cheer. Then it went quiet, and then there was a noise like somebody dropping wet washing from an aeroplane, all round them, and everybody ran. One piece as big as a table came down on a car, which was a new one, and was a quarter of a mile away as well. It was the car of the man who knew about dynamite. The gulls had all gone. Most of the whale was still there. The next time, they buried it. The core is most of the whale."
ORIGIN = {
    "maker": "a man who usually did rocks",
    "today": "if it is too big to move then make it smaller",
    "needs": "a long flat beach with waves coming in, a whale as big as a house lying on it with one small eye that is quite calm, a great cloud of sand going up behind it as high as you can see, lumps of all sizes in the air, going up and coming down, a crowd on a sand hill with their mouths open, two of them already running, a man with a box with a handle that you push down, a man with a camera, a car with its roof pushed in by something large, a digger that they could have used, gulls leaving, and a small boy who is having the best day of his life",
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



FL = -560.0


class Flip:
    """draws the same thing with its left and right changed over"""
    M = np.array([-1.0, 1.0, 1.0])

    def __init__(self, w):
        object.__setattr__(self, "w", w)

    def __setattr__(self, k, v):
        setattr(self.w, k, v)

    def __getattr__(self, k):
        return getattr(self.w, k)

    def plate(self, c, n, a, *rest):
        self.w.plate(self.M * c, self.M * n, self.M * a, *rest)

    def ring(self, c, a, *rest):
        self.w.ring(self.M * c, self.M * a, *rest)


def whale(w):
    w.part = "whale"
    coat(w, lambda x, y, d: None if y < -0.72 else (GOLD if y < -0.34 else JADE), 1700, 482)
    def ringy(x, r, cy, L, t0):
        m = max(8, int(math.tau * r / 62))
        for k in range(m):
            g = math.tau * (k + 0.5) / m; o = UP * math.sin(g) + Z * math.cos(g); c = np.array([x, cy, 0]) + o * r
            if float(np.linalg.norm(c)) < 548 or c[1] < FL + 6:
                continue
            w.plate(c, o, X, (math.tau * r / m * 0.94, 20, L * 0.95), GOLD if o[1] < -0.45 else RUBY if o[1] > 0.72 else t0)
    for i in range(9):
        x = 330 + 72 * i; ringy(x, 474 - 7 * i - (56 if i == 8 else 0), -30 - 5 * i, 72, JADE)
    for q in range(5):
        for k in range(max(1, 6 * q)):
            g = math.tau * k / max(1, 6 * q); w.plate(np.array([948.0, -70 + 82 * q * math.sin(g), 82 * q * math.cos(g)]), X, UP, (76, 18, 76), JADE)
    for i in range(9):
        x = -330 - 68 * i; f = i / 8; ringy(x, 392 * (1 - f) ** 0.7 + 74, -40 - 130 * f, 68, JADE)
    w.part = "tail of the whale"
    for e in (-1, 1):
        for i in range(5):
            w.plate(np.array([-930.0 - 26 * i + 7 * i * i, -168 + 14 * i, e * (44 + 62 * i)]), W.unit(UP + Z * 0.15 * e), X, (60, 18, 150 - 20 * i), RUBY)
    w.part = "fin of the whale"
    for i in range(4):
        w.plate(np.array([330.0 - 34 * i, -390 - 34 * i, 440 + 52 * i]), W.unit(UP + Z * 0.8), W.unit(Z - X * 0.4 - UP * 0.6), (150 - 26 * i, 16, 62), RUBY)
    w.part = "mouth that is quite calm"
    for i in range(9):
        w.plate(np.array([900.0 - 62 * i, -300 + 8 * max(0, i - 5) ** 2, 372 + 9 * i]), W.unit(Z - UP * 0.4), X, (17, 16, 60), RUBY)
    w.part = "small eye"
    c = np.array([430.0, -120.0, 496.0]); w.ring(c, W.unit(Z + X * 0.1), 36, 17, 18, 12, GOLD); w.plate(c + Z * 10, Z, X, (30, 16, 40), RUBY); w.plate(c + UP * 30 + Z * 18, W.unit(Z + UP), X, (16, 14, 92), RUBY)


def bang(w):
    r = np.random.default_rng(1970); w.part = "cloud of sand"
    for q in range(300):
        f = (q + 0.5) / 300; h = -480 + 1560 * f ** 0.8; g = 2.39996 * q; R = 130 + 330 * math.sin(math.pi * min(1, f * 1.05)) ** 0.8; c = np.array([R * 1.45 * math.cos(g), h, -640 + 700 * f + 0.55 * R * math.sin(g)])
        if not 600 < float(np.linalg.norm(c)) < 1080:
            continue
        o = W.unit(c - np.array([0, h - 60, -640 + 700 * f])); w.plate(c, o, W.unit(np.cross(o, X)), (82 + 30 * r.random(), 20, 82 + 30 * r.random()), GOLD if q % 5 else W.BLUE)
    w.part = "streak of sand"
    for k in range(17):
        a = 0.42 + (math.pi - 0.84) * k / 16; d = W.unit(np.array([math.cos(a), math.sin(a), -0.15 + 0.2 * (k % 3)]))
        for i in range(5):
            p = np.array([0, -120.0, -330]) + d * (760 + 74 * i)
            if 600 < float(np.linalg.norm(p)) < 1130:
                w.plate(p, np.cross(d, Z), d, (22 + 5 * i, 14, 62), GOLD)
    w.part = "lump of whale"
    for q in range(44):
        g = 2.39996 * q; R = 700 + 310 * ((q * 13) % 44) / 44; th = 0.30 + 0.95 * ((q * 7) % 44) / 44; c = np.array([math.cos(g) * math.cos(th), math.sin(th), math.sin(g) * math.cos(th)]) * R
        if c[2] > 640:
            continue
        s = 26 + 52 * r.random() ** 2; n = W.unit(r.normal(size=3)); u = W.unit(np.cross(n, X + UP * 0.2)); w.plate(c, n, u, (s, s * 0.7, s * 1.3), RUBY); w.plate(c + n * s * 0.52, n, u, (s * 0.8, 12, s), JADE)
        if c[1] > 300 and q % 2:
            for e in (-1, 1):
                w.plate(c + UP * (s + 40) + X * 13 * e, Z, UP, (6, 6, 44), GOLD)


def beach(w):
    w.part = "sand"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 94.0 * i, 94.0 * j; R = math.hypot(x, z)
            if R < 985:
                w.plate(np.array([x, FL - 16 + 9 * math.sin(0.011 * x + 0.02 * z), z]), W.unit(UP + X * 0.05 * math.sin(i) + Z * 0.05 * math.cos(j)), X, (90, 18, 90), W.BLUE)
    w.part = "wave coming in"
    for q in range(3):
        for i in range(15):
            x = -800 + 112.0 * i; z = -700 + 0 * i - 90 * q + 26 * math.sin(0.9 * i + q)
            if math.hypot(x, z) < 960 and float(np.linalg.norm([x, z, FL])) > 560:
                w.plate(np.array([x, FL + 14 + 20 * q, z]), W.unit(UP + Z * 0.7), X, (56, 13, 106), JADE)


def people(w):
    w.part = "sand hill"; hc = np.array([-600.0, FL, 600.0])
    for q in range(5):
        R = 230 - 42 * q; m = max(5, int(math.tau * R / 74))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m; w.plate(hc + on_(g, 10 + 22 * q, R * 0.86), W.unit(UP + on_(g, 0, 0.5)), on_(g, -0.4, 1), (math.tau * R * 0.86 / m * 0.95, 14, 50), W.BLUE)
    w.part = "crowd with their mouths open"
    for q, (x, z, h, t) in enumerate(((0.0, 0.0, 104, RUBY), (-84.0, 30.0, 82, GOLD), (70.0, 56.0, 70, JADE), (-30.0, 88.0, 60, RUBY), (92.0, -30.0, 70, GOLD), (-120.0, -56.0, 52, JADE), (6.0, -92.0, 70, GOLD))):
        man(w, hc + np.array([x, h, z]), W.unit(np.array([0.75, 0, -0.5])), t, 0.42, GOLD if t != GOLD else RUBY, ((0.4, 2.2), (0.4, 0.2)) if q % 2 else ((1.2, 1.2), (1.2, 1.2)), JADE if t == RUBY else RUBY)
    w.part = "somebody already running"
    for x, z, t in ((-850.0, 330.0, RUBY), (-330.0, 780.0, JADE)):
        man(w, np.array([x, FL, z]), W.unit(np.array([-0.8, 0, 0.45])), t, 0.60, GOLD, ((1.4, 0.4), (-0.9, 0.6)), GOLD)
    w.part = "man with a box with a handle"
    c = np.array([330.0, FL, 640.0]); p, f, u, s = man(w, c, W.unit(np.array([0.7, 0, -0.35])), JADE, 0.66, GOLD, ((0.9, -0.5), (0.9, -0.5)), RUBY); q = p(130, 0, 0); w.plate(q + UP * 30, f, UP, (76, 58, 58), RUBY); w.plate(q + UP * 82, f, UP, (10, 10, 44), GOLD); w.plate(q + UP * 106, UP, s, (13, 13, 86), GOLD)
    w.part = "man with a camera"
    c = np.array([-250.0, FL, 600.0]); p, f, u, s = man(w, c, W.unit(np.array([0.2, 0, -0.9])), RUBY, 0.66, GOLD, ((0.8, 1.1), (0.8, 1.1)), JADE); q = p(96, 272, 0); w.plate(q, u, f, (40, 46, 76), JADE); w.ring(q + f * 50, f, 17, 16, 9, 8, GOLD)
    w.part = "small boy having the best day of his life"
    man(w, np.array([20.0, FL, 720.0]), W.unit(np.array([0.1, 0, -1])), GOLD, 0.42, RUBY, ((0.1, 2.6), (0.1, 2.6)), JADE)
    w.part = "car with its roof pushed in"
    c = np.array([650.0, FL, 560.0]); f = W.unit(np.array([0.86, 0, 0.35])); s = np.cross(UP, f)
    for i in range(5):
        w.plate(c + f * (-112 + 56 * i) + UP * 64, UP, f, (126, 48, 53), RUBY)
    w.plate(c + UP * 98 - f * 10, W.unit(UP + f * 0.14), f, (112, 16, 130), RUBY)
    for e in (-1, 1):
        w.plate(c - f * 10 + f * 72 * e + UP * 104, W.unit(f * e + UP * 0.4), s, (30, 12, 108), JADE)
        for b in (-1, 1):
            w.ring(c + f * 84 * e + s * 66 * b + UP * 32, s, 25, 16, 16, 10, JADE)
        w.ring(c + f * 142 + s * 42 * e + UP * 70, f, 12, 10, 7, 7, GOLD)
    w.plate(c + UP * 142, W.unit(UP + s * 0.3), f, (118, 58, 142), GOLD); w.plate(c + UP * 176 + s * 8, W.unit(UP + s * 0.3), f, (108, 13, 132), JADE)
    w.part = "digger that they could have used"
    c = np.array([-800.0, FL, 60.0]); f = W.unit(np.array([0.2, 0, 0.9])); s = np.cross(UP, f); w.plate(c + UP * 92, UP, f, (104, 70, 150), GOLD); w.plate(c + UP * 160 - f * 30, UP, f, (86, 62, 74), GOLD)
    for e in (-1, 1):
        for i in range(4):
            w.plate(c + s * 62 * e + UP * 26 + f * (-66 + 44 * i), UP, f, (30, 46, 40), RUBY)
    w.rod([c + f * 70 + UP * 110, c + f * 150 + UP * 190, c + f * 220 + UP * 90], 24, 24, 50, GOLD, normal=s); w.plate(c + f * 226 + UP * 48, f, s, (52, 22, 92), RUBY)
    w.part = "gull that is leaving"
    for q in range(9):
        c = np.array([-820.0 + 74 * q, 420 + 46 * math.sin(1.7 * q), 420 - 28 * (q % 4)])
        if not 600 < float(np.linalg.norm(c)) < 1100:
            continue
        w.plate(c, UP, X, (17, 15, 44), W.BLUE)
        for e in (-1, 1):
            w.plate(c + Z * 30 * e + UP * 9, W.unit(UP - Z * 0.4 * e), W.unit(Z * e + UP * 0.4 - X * 0.0), (18, 7, 48), W.BLUE)


def build(w):
    whale(Flip(w))
    people(w)
    bang(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "whale", "tail of the whale", "fin of the whale", "mouth that is quite calm", "small eye", "cloud of sand", "streak of sand", "lump of whale", "sand", "wave coming in", "sand hill", "crowd with their mouths open", "somebody already running", "man with a box with a handle", "man with a camera", "small boy having the best day of his life", "car with its roof pushed in", "digger that they could have used", "gull that is leaving")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Onlysomuch", "cytoplasm": ("Firstswim", "streams"), "sky": "Billfull"}
FLORA = [
    {"species": "Globigerina", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "VenusBasket", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Bathypterois", "element": "Mass", "count": 3},
    {"species": "Lophius", "element": "Time", "count": 3},
    {"species": "Chimaera", "element": "Charge", "count": 3},
    {"species": "Olindias", "element": "Space", "count": 3},
]
HIVES = []
