"""A field outside Dublin, coming up through the clouds, on the eighteenth of July in 1938."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "musthavegonewrong"
SEED = 5231
NAME = "I Must Have Gone the Wrong Way, He Said"
DESCRIPTION = "He had bought the aeroplane for three hundred and twenty-five dollars. He had mended it himself, out of two other ones. The door was held shut with wire. He could not see out of the front, because he had put an extra tank there, and he had a bit of glass to look round it with. He asked if he could fly it to Ireland, and the inspector said that it was not fit to fly to anywhere, but that he might just about be let go home to California. So he said thank you very much, and he took off at five in the morning, and he went into a cloud, and he turned the other way. It took him twenty-eight hours. He had two chocolate bars and some fig biscuits. The petrol was coming in on his shoes, so he made a hole in the floor with a screwdriver to let it out. Then he saw a fishing boat, and then he saw some hills, and he came down at an airfield, and he got out and he said, is this Los Angeles. He said that his compass must have stuck. He told everybody that, the ambassador, and the newspapers, and the men with forms, who sent him a telegram six hundred words long about all the rules. He told them that for fifty-seven years. He never once winked. The core is the compass. It works very well."
ORIGIN = {
    "maker": "somebody who had been told no",
    "today": "if they ask then say that it was the compass",
    "needs": "high up in the evening, with piles of cloud on every side, a compass as big as a house in the middle, brass, with a glass front and a red needle and a star, and the needle is quite sure of itself, an old aeroplane going past underneath it with patches on it, two fat wheels, a big propeller, a man looking out of the side with goggles on and a very innocent face, biscuits and a chocolate bar, a map upside down, a signpost with one arm for each way, green hills coming up below with stone walls and sheep, two men with bicycles on a runway looking up, and a very long telegram",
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


def compass(w):
    """the glass looks at you; the rest of the ball is its brass bowl"""
    def skin_(x, y, d):
        r = math.acos(max(-1.0, min(1.0, float(d[2])))); a = math.atan2(float(d[1]), float(d[0]))
        if r > 1.02:
            return RUBY if int(r / 0.17) % 3 else W.BLUE
        if r > 0.90:
            return W.BLUE
        k = 8 * a / math.tau; f = abs((k + 0.5) % 1 - 0.5) * 2; long_ = int(math.floor(k + 0.5)) % 2 == 0
        if f < (1 - r / (0.80 if long_ else 0.56)) * (1.5 if long_ else 1.2):
            return JADE
        return GOLD
    w.part = "compass"
    coat(w, skin_, 2450, 490)
    w.part = "brass rim"
    for r, wd, dp in ((455, 40, 60), (497, 30, 34)):
        w.ring(Z * (516 ** 2 - 455 ** 2) ** 0.5 if r == 455 else Z * 196, Z, r, dp, wd, 46, GOLD)
    w.part = "mark round the edge"
    for k in range(32):
        a = math.tau * k / 32; o = X * math.cos(a) + UP * math.sin(a); r = 0.96; d = o * math.sin(r) + Z * math.cos(r); L = 54 if k % 8 == 0 else (36 if k % 4 == 0 else 20); w.plate(d * 524 - o * L * 0.4, d, W.unit(o - d * float(o @ d)), (13 if k % 4 == 0 else 8, 16, L), RUBY if k % 8 == 0 else W.BLUE)
    w.part = "needle that is quite sure"
    a = 0.40; o = X * math.cos(a) + UP * math.sin(a); s = np.cross(Z, o)
    for i in range(-7, 8):
        if i:
            c = o * 46 * i; z = math.sqrt(max(0, 560 ** 2 - (46 * i) ** 2)); w.plate(c + Z * z, W.unit(c + Z * z), W.unit(o - (c + Z * z) * float(o @ (c + Z * z)) / 560 ** 2), (70 - 8.4 * abs(i), 20, 47), RUBY if i > 0 else W.BLUE)
    ball(w, Z * 574, 44, UP, GOLD, 22, 12)
    w.part = "loop to hang it up by"
    w.ring(UP * 590, Z, 66, 34, 24, 15, GOLD); w.ring(UP * 516, UP, 60, 34, 24, 11, GOLD)


def plane(w):
    O = np.array([-60.0, -440.0, 650.0]); f = W.unit(np.array([0.96, 0.22, 0.10])); u = W.unit(UP * 0.55 + Z * 0.84); u = W.unit(u - f * float(u @ f)); s = np.cross(u, f); p = lambda a, b, c=0.0: O + f * a + u * b + s * c; w.part = "old aeroplane"
    for i in range(11):
        t = i / 10; R = 60 - 36 * t ** 1.3; w.ring(p(130 - 43 * i, 4 + 10 * t), f, R, 40, 13, max(7, int(math.tau * R / 34)), GOLD)
    w.part = "patch"
    for i, (a, b, e) in enumerate(((60, 14, 1), (-40, -10, 1), (-130, 16, 1), (-220, 10, 1), (20, -14, -1), (-90, 20, -1))):
        w.plate(p(a, b, e * (74 - 0.085 * abs(a - 130) - 0.02 * abs(a))), W.unit(s * e), W.unit(f + u * 0.4 * (-1) ** i), (38, 10, 40), (RUBY, JADE)[i % 2])
    w.part = "nose and propeller"
    w.ring(p(166, 4), f, 52, 30, 26, 11, RUBY); w.ring(p(194, 4), f, 26, 24, 14, 7, GOLD)
    for e in (-1, 1):
        d = W.unit(u * 0.5 + s * 0.85) * e
        for i in range(3):
            w.plate(p(214, 4) + d * (34 + 42 * i), W.unit(f + np.cross(f, d) * 0.4), d, (26 + 5 * (i == 1), 9, 40), GOLD)
    w.part = "wing"
    for e in (-1, 1):
        for i in range(4):
            for j in range(3):
                w.plate(p(74 - 40 * j, 74 + 5 * i, e * (30 + 56 * i)), W.unit(u - s * e * 0.09), s, (38, 12, 53), W.BLUE if i == 2 else RUBY)
        w.rod([p(40, -36, 50 * e), p(40, 66, 190 * e)], 10, 10, 42, JADE, normal=f)
    w.part = "tail"
    for j in range(3):
        w.plate(p(-318 + 20 * j, 48 + 28 * j - 20), s, u, (66 - 14 * j, 11, 27), RUBY)
    for e in (-1, 1):
        for i in range(2):
            w.plate(p(-316, 20, e * (34 + 44 * i)), u, s, (62 - 14 * i, 10, 42), RUBY)
    w.part = "wheel"
    for e in (-1, 1):
        w.ring(p(96, -124, 62 * e), s, 36, 22, 17, 10, JADE); w.rod([p(60, -52, 34 * e), p(92, -104, 50 * e)], 11, 11, 34, JADE, normal=s)
    w.part = "innocent face"
    c = p(38, 34, 92); ball(w, c, 34, u, GOLD, 18, 11); w.ring(c + u * 20, W.unit(u - f * 0.2), 34, 18, 12, 8, RUBY)
    for e in (-1, 1):
        q = c + s * 30 + f * 13 * e + u * 8; w.ring(q + s * 6, s, 11, 9, 6, 6, JADE)


def sky_(w):
    r = np.random.default_rng(12); w.part = "pile of cloud"
    for q in range(20):
        a = 0.52 - q * (math.pi + 1.04) / 19; y = -300 + 330 * (q % 4) + 60 * math.sin(q); R = math.sqrt(max(0, 960 ** 2 - y * y)); c = on_(a, y, R * 0.98)
        for i, (dx, dy, k) in enumerate(((0, 0, 92), (96, -22, 70), (-94, -26, 74), (30, 62, 66), (-52, 50, 52))):
            b = c + on_(a + 1.57, dy, dx)
            for d in W.fibonacci(34 if k > 70 else 22):
                if d[1] < -0.55:
                    continue
                w.plate(b + d * k, d, W.unit(np.cross(d, UP + X * 0.1)), (k * 0.52, 12, k * 0.62), W.BLUE)
    w.part = "biscuit"
    for q, (x, y, z) in enumerate(((-330.0, -230.0, 660.0), (-420.0, -150.0, 600.0), (-280.0, -330.0, 740.0))):
        n = W.unit(np.array([0.3 * (-1) ** q, 0.5, 1.0])); w.ring(np.array([x, y, z]), n, 20, 13, 18, 9, GOLD); w.plate(np.array([x, y, z]), n, UP, (20, 16, 20), RUBY)
    w.part = "map upside down"
    c = np.array([-560.0, 150.0, 560.0]); n = W.unit(np.array([0.4, 0.2, 1.0])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
    for i in range(-2, 3):
        for j in range(-1, 2):
            w.plate(c + s * 46 * i + u * 52 * j, W.unit(n + s * 0.35 * (-1) ** i), u, (45, 8, 50), JADE if (i * i + j) % 3 else GOLD)
    for i in range(6):
        w.plate(c + s * (-88 + 33 * i) + u * (22 * math.sin(i)) + n * 20, n, W.unit(s + u * 0.6 * math.cos(i)), (8, 7, 27), RUBY)
    w.part = "very long telegram"
    P = [np.array([560.0 + 60 * math.sin(0.55 * i), 660.0 - 52 * i, 470.0 + 26 * math.cos(0.55 * i)]) for i in range(19)]
    for i in range(18):
        d = P[i + 1] - P[i]; L = float(np.linalg.norm(d)); n = W.unit(np.cross(d, X) * (1 if np.cross(d, X)[2] > 0 else -1)); c = (P[i] + P[i + 1]) / 2; w.plate(c, n, d / L, (116, 7, L * 0.95), W.BLUE)
        for j in (-1, 1):
            w.plate(c + n * 9 + d / L * 12 * j + X * (8 if j > 0 else -4), n, X, (7, 6, 84 if j > 0 else 70), RUBY)


def ireland(w):
    r = np.random.default_rng(4); w.part = "green hill"; hh = lambda x, z: FL + 40 * math.sin(0.0075 * x + 1) * math.cos(0.008 * z) - 0.00006 * (x * x + z * z)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 82.0 * i, 82.0 * j; y = hh(x, z)
            if math.sqrt(x * x + y * y + z * z) > 1105:
                continue
            run = abs(x + 0.25 * z - 60) < 60; n = W.unit(np.array([hh(x - 9, z) - hh(x + 9, z), 18.0, hh(x, z - 9) - hh(x, z + 9)])); w.plate(np.array([x, y, z]), n, X, (79, 6, 79), W.BLUE if run else JADE)
            if (i % 4 == 0 or j % 4 == 2) and not run:
                w.part = "stone wall"; w.plate(np.array([x, y + 22, z]), n, X if j % 4 == 2 else Z, (18, 26, 76), W.BLUE); w.part = "green hill"
    w.part = "sheep"
    for q in range(14):
        g = 2.39996 * q + 1; R = 330 + 460 * ((q * 0.618) % 1); x, z = R * math.cos(g), R * math.sin(g)
        if abs(x + 0.25 * z - 60) < 110:
            continue
        c = np.array([x, hh(x, z) + 46, z]); d = on_(1.7 * q, 0, 1); w.plate(c, UP, d, (34, 32, 52), W.BLUE); w.plate(c + d * 38 + UP * 8, UP, d, (18, 18, 20), RUBY)
    w.part = "man with a bicycle"
    for x, z, a in ((190.0, 730.0, 3.6), (-110.0, 800.0, 3.9)):
        y = hh(x, z) + 10; p, f, u, s = man(w, np.array([x, y, z]), on_(a, 0, 1), RUBY, 0.60, GOLD, ((0.6, -0.2), (0.5, 1.1)), JADE); w.plate(p(0, 338, 0), u, f, (52, 11, 66), JADE); c = p(70, 0, 0)
        for e in (-1, 1):
            w.ring(c + UP * 42 + s * 62 * e, f, 38, 9, 9, 12, GOLD)
        w.rod([c + UP * 46 - s * 54, c + UP * 86 - s * 16, c + UP * 88 + s * 44], 9, 9, 40, GOLD, normal=f)
    w.part = "signpost"
    c = np.array([-560.0, hh(-560, 440), 440.0]); w.plate(c + UP * 130, Z, UP, (22, 22, 250), GOLD)
    for i, a in enumerate((0.3, 2.0, 3.6)):
        d = on_(a, 0, 1); w.plate(c + UP * (236 - 42 * i) + d * 84, np.cross(UP, d), d, (32, 11, 130), GOLD); w.plate(c + UP * (236 - 42 * i) + d * 158, np.cross(UP, d), UP, (18, 11, 18), RUBY)


def build(w):
    compass(w)
    plane(w)
    ireland(w)
    sky_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "compass", "brass rim", "mark round the edge", "needle that is quite sure", "loop to hang it up by", "old aeroplane", "patch", "nose and propeller", "wing", "tail", "wheel", "innocent face", "pile of cloud", "biscuit", "map upside down", "very long telegram", "green hill", "stone wall", "sheep", "man with a bicycle", "signpost")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Rainclouds", "cytoplasm": ("Overboard", "streams"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Sunflower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Grasshopper", "element": "Mass", "count": 4},
    {"species": "Kestrel", "element": "Time", "count": 4},
    {"species": "Hornet", "element": "Charge", "count": 4},
    {"species": "Comet", "element": "Space", "count": 4},
]
HIVES = []
