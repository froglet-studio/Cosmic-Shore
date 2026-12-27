"""A big tent in a muddy garden in London, on the last night of 1853, with a dinosaur in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "soupinthedinosaur"
SEED = 5165
NAME = "Would You Pass the Salt, Please, Over His Tail"
DESCRIPTION = "There were some bones, and a man called Waterhouse Hawkins said that he would show everybody what they had looked like. He used thirty tons of clay, and six hundred bricks, and a hundred feet of iron hoop. Nobody knew. They had found some teeth, and a bone like a spike, and they thought that it must have gone on its nose. So he put it on the nose. Then he sent out the invitations. They were written on the wing of a pterodactyl. Twenty-one gentlemen came, in the snow, and they climbed up a little ladder, and there was a table inside the dinosaur, with a white cloth on, and they had dinner in it. There were seven courses. There was mock turtle soup, and there was a pigeon pie. The most important one sat in the head, because he was the one with the brains. They got very jolly. They made up a song about how the jolly old beast was not deceased, and they roared it, so loudly, all of them together, that people in the park thought that it was a herd. Later on somebody found a whole one. It was not a spike for its nose. It was its thumb. The core is the dinosaur. It has twenty-one gentlemen in it and it does not mind. It would like somebody to look at its hand."
ORIGIN = {
    "maker": "some teeth, and a man with thirty tons of clay",
    "today": "if there is a bit left over then put it on the nose",
    "needs": "a tall striped tent with a chandelier and flags with the names of clever people on them, a huge scaly beast with a wide smiling beak and a horn on its nose and one very puzzled look, its big front feet with claws and one thumb left off, a long curved table on both sides with a white cloth, gentlemen in black coats with whiskers holding up their glasses, a soup tureen with a turtle on the lid, a pigeon pie with the feet sticking out, candlesticks, waiters on ladders, a small model of something with wings, snow coming in at the top, and a tail that goes all the way round behind",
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


def beast(w):
    """It would like somebody to look at its hand."""
    w.part = "scale"
    r = np.random.default_rng(4)
    for d in W.fibonacci(1700):
        x, y = d[0], d[1]
        if d @ FACE > 0.55 and -0.62 < y < -0.24 and abs(x) < 0.62 and y > -0.62 + 0.5 * x * x:
            w.plate(d * 484, d, np.cross(UP, d), (40, 12, 44), W.BLUE); continue
        q = (int(math.floor(math.atan2(d[2], d[0]) * 7)) + int(math.floor(8 * d[1]))) % 7
        w.plate(d * 496, W.unit(d + UP * 0.24), np.cross(UP, d) if abs(y) < 0.96 else X, (46, 15, 50), GOLD if q == 0 and d @ FACE < 0.86 else JADE)
    w.part = "beak"
    for s_ in (1, -1):
        w.rod([spot(FACE, 0.66 * t, (-0.24 + 0.05 * t * t) if s_ > 0 else (-0.60 + 0.33 * t * t), 532)[0] for t in np.linspace(-1, 1, 19)], 42 if s_ > 0 else 36, 40, 42, RUBY, normal=FACE)
    w.part = "tooth"
    for q in range(-6, 7):
        c, n = spot(FACE, 0.088 * q, -0.325 + 0.0006 * q * q, 520); w.plate(c, n, UP, (30, 17, 48), W.BLUE)
    w.part = "horn on its nose"
    c, n = spot(FACE, 0, -0.02, 520); h = W.unit(n + UP * 0.75)
    for j in range(7):
        w.ring(c + h * 32 * j, h, 58 - 7.6 * j, 29, 20 - 1.6 * j, max(6, 15 - 2 * j), GOLD)
    w.part = "nostril"
    for e in (-1, 1):
        c, n = spot(FACE, 0.20 * e, -0.09, 520); w.ring(c, n, 24, 22, 14, 9, RUBY)
    w.part = "puzzled eye"
    for e in (-1, 1):
        round_eye(w, 0.42 * e, 0.26, ((74, 20, GOLD), (48, 18, W.BLUE), (20, 14, RUBY)), 520)
        w.rod([spot(FACE, e * (0.24 + 0.36 * t), 0.46 + (0.09 if e > 0 else 0.0) + 0.05 * math.sin(math.pi * t), 530)[0] for t in np.linspace(0, 1, 8)], 34, 34, 29, RUBY, normal=FACE)
    w.part = "frill"
    for k in range(17):
        g = -1.2 + 2.4 * k / 16; o = np.array([math.sin(g), math.cos(g), -0.12]); o = W.unit(o); w.rod([o * 524, o * 580, o * (620 + 24 * (k % 2))], 50, 18, 42, GOLD if k % 2 else RUBY, normal=Z, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "foot"
    for e in (-1, 1):
        c = np.array([300.0 * e, FL + 40, 520.0])
        for j in range(3):
            w.ring(np.array([330.0 * e, FL + 84 + 84 * j, 440.0 - 24 * j]), UP, 78 + 6 * j, 78, 26, 14, JADE)
        for q in range(-1, 2):
            w.rod([c + X * 58 * q + Z * 0, c + X * 70 * q + Z * 66 - UP * 10], 48, 44, 38, JADE, normal=UP); w.rod([c + X * 73 * q + Z * 84 - UP * 14, c + X * 78 * q + Z * 124 - UP * 26], 28, 22, 24, W.BLUE, normal=UP, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "place where its thumb goes"
    w.ring(np.array([226.0, FL + 160, 520.0]), W.unit(-X + Z), 22, 13, 13, 10, RUBY)
    w.part = "tail"
    for q in range(26):
        t = q / 25; a = -math.pi / 2 + 0.2 + 2.3 * t; R = 560 + 90 * t; c = on_(a, -330 - 250 * min(1, t * 1.6), R); d = on_(a + math.pi / 2, 0, 1); w.ring(c, d, 100 * (1 - t) ** 0.8 + 15, 0.9 * 2.3 * R / 25, 22 - 9 * t, max(6, int(20 - 13 * t)), JADE if q % 4 else GOLD)


def tent(w):
    n = 48
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        for j in range(12):
            y = -620 + 104 * j; R = 1040 if y < 60 else 1040 - 0.62 * (y - 60) ** 1.05; R = min(R, math.sqrt(max(1, 1108 ** 2 - (abs(y) + 52) ** 2)) - 10)
            if math.sin(a) > 0.74 and y < 420:
                continue
            nn = on_(a, 0.0 if y < 60 else 0.55, 1); w.part = "tent"; w.plate(on_(a, y, R), W.unit(nn), UP if y < 60 else W.unit(UP - on_(a, 0, 0.6)), (math.tau * R / n * 0.95, 13, 100 if y < 60 else 112), RUBY if k % 6 == 0 else W.BLUE)
        if k % 2 == 0 and math.sin(a) < 0.70:
            w.part = "scallop"; o = on_(a, 0, 1); w.rod([on_(a - 0.12, 96, 990), on_(a - 0.06, 56, 990), on_(a, 40, 990), on_(a + 0.06, 56, 990), on_(a + 0.12, 96, 990)], 34, 12, 50, GOLD, normal=o)
    w.part = "flag with a clever person on it"
    for q, a in enumerate((0.25, -0.35, -0.95, math.pi - 0.25, math.pi + 0.35, math.pi + 0.95)):
        o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); c = on_(a, 330, 780); pan(w, c, -o, t, 150, 190, (RUBY, JADE)[q % 2], 62, 11); w.rod([c + UP * 104 - t * 96, c + UP * 104 + t * 96], 17, 17, 48, GOLD, normal=o)
        ball(w, c + UP * 26 - o * 12, 30, UP, GOLD, 18, 11)
        for e in (-1, 1):
            w.rod([c - o * 16 + UP * 14 + t * 26 * e, c - o * 16 - UP * 20 + t * 30 * e], 17, 17, 30, W.BLUE, normal=o)
        w.plate(c - UP * 56 - o * 14, o, t, (15, 11, 96), GOLD)
    w.part = "chandelier"
    c = UP * 800
    for R, y in ((230, 0), (130, 60)):
        w.ring(c + UP * y, UP, R, 18, 18, int(R / 6), GOLD)
        for k in range(int(R / 14)):
            g = math.tau * k / int(R / 14); w.rod([c + on_(g, y + 14, R), c + on_(g, y + 56, R)], 13, 13, 38, W.BLUE, normal=X); w.plate(c + on_(g, y + 76, R), X, UP, (12, 12, 24), GOLD)
    for k in range(5):
        g = math.tau * k / 5; w.rod([c + on_(g, 6, 214), c + on_(g, 56, 140)], 13, 13, 44, GOLD, normal=UP)
    w.part = "mud"
    for R in range(90, 960, 88):
        m = int(math.tau * R / 106)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 88) % 2)) / m
            if R < 840:
                w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (100, 15, 83), W.BLUE)


def dinner(w):
    A = [(-0.42 + 1.34 * k / 6) for k in range(7)]; r = np.random.default_rng(6)
    for side in (0, 1):
        for q, a0 in enumerate(A):
            a = a0 if side == 0 else math.pi - a0; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); yT = -330.0
            w.part = "table"
            for e in (-1, 1):
                w.plate(on_(a, yT, 742) + t * 41 * e, UP, t, (120, 15, 78), W.BLUE); w.plate(on_(a, yT - 50, 678) + t * 40 * e, o, UP, (74, 10, 84), W.BLUE)
            w.part = "candlestick" if q % 2 else "plate and glass"
            if q % 2:
                c = on_(a, yT + 12, 730); w.rod([c, c + UP * 90], 16, 16, 44, GOLD, normal=o); w.plate(c + UP * 112, o, UP, (11, 11, 26), GOLD); w.ring(c + UP * 92, UP, 20, 11, 11, 8, GOLD)
            else:
                c = on_(a, yT + 14, 716); w.ring(c, UP, 30, 11, 13, 11, GOLD)
            w.part = "gentleman"
            c = on_(a, yT - 60, 850); f = -o; tt = (RUBY, JADE)[q % 2]
            for j in range(3):
                w.ring(c + UP * (24 + 42 * j), UP, (50, 48, 40)[j], 40, 26, 10, tt)
            w.plate(c + UP * 96 + f * 48, f, UP, (26, 9, 60), W.BLUE); ball(w, c + UP * 172, 32, UP, GOLD, 20, 12)
            for e in (-1, 1):
                w.plate(c + UP * 158 + f * 26 + t * 27 * e, f, UP, (17, 15, 38), W.BLUE)
            w.rod([c + UP * 110 + t * 48, c + UP * 130 + t * 66 + f * 40, c + UP * (190 + 24 * (q % 3)) + t * 58 + f * 62], 20, 20, 42, tt, normal=UP); g = c + UP * (214 + 24 * (q % 3)) + t * 57 + f * 66; w.ring(g + UP * 18, UP, 15, 26, 8, 8, RUBY if tt == JADE else JADE)
    w.part = "soup with a turtle on the lid"
    c = np.array([-110.0, FL, 760.0])
    for j in range(5):
        w.ring(c + UP * (18 + 28 * j), UP, (34, 58, 74, 62, 34)[j], 26, 14, (10, 14, 17, 15, 9)[j], GOLD)
    ball(w, c + UP * 168, 28, UP, JADE, 17, 11, tall=0.7); w.plate(c + UP * 166 + X * 40, UP, X, (15, 14, 22), JADE)
    w.part = "pigeon pie"
    c = np.array([110.0, FL, 770.0])
    for R in (74, 48, 22):
        w.ring(c + UP * (46 + 0.4 * (74 - R)), UP, R, 13, 24, int(R / 4), GOLD)
    w.ring(c + UP * 20, UP, 70, 34, 13, 18, RUBY)
    for e in (-1, 1):
        w.rod([c + UP * 70 + X * 22 * e, c + UP * 118 + X * 28 * e], 11, 11, 42, RUBY, normal=Z)
        for k in (-1, 0, 1):
            w.rod([c + UP * 124 + X * 28 * e, c + UP * 146 + X * (28 * e + 17 * k)], 8, 8, 24, RUBY, normal=Z)
    w.part = "snow"
    for q in range(40):
        g = 2.39996 * q; R = 330 + 420 * r.random(); y = 420 + 360 * r.random(); c = on_(g, y, R)
        if 640 < float(np.linalg.norm(c)) < 1000:
            for k in range(3):
                h = math.pi * k / 3; w.plate(c + Z * 9 * k, Z, X * math.cos(h) + UP * math.sin(h), (6, 7, 26), W.BLUE)


def build(w):
    beast(w)
    dinner(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scale", "beak", "tooth", "horn on its nose", "nostril", "puzzled eye", "frill", "foot", "place where its thumb goes", "tail", "tent", "scallop", "flag with a clever person on it", "chandelier", "mud", "table", "candlestick", "plate and glass", "gentleman", "soup with a turtle on the lid", "pigeon pie", "snow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Marquees", "membrane": "Elephantwalk", "cytoplasm": ("Kitchengarden", "clumps"), "sky": "Longnecks"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Stegosaur", "element": "Mass", "count": 4},
    {"species": "Triceratops", "element": "Time", "count": 4},
    {"species": "Archaeopteryx", "element": "Charge", "count": 4},
    {"species": "Microraptor", "element": "Space", "count": 3},
]
HIVES = []
