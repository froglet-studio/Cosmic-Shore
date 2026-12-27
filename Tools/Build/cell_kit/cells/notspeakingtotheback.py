"""The store under a theatre, where they keep everything until it is wanted again."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "notspeakingtotheback"
SEED = 5053
NAME = "The Front Is Not Speaking to the Back"
DESCRIPTION = "There is a throne. It is cardboard, and four kings have died on it. There is a ship's wheel, with no ship. There is a snowstorm in a sack, and it is mostly paper, with one button in it that has hit three Hamlets. There is a crocodile, eleven swords that bend, a roast chicken from 1951, and some knights, who are empty, and who are used for keeping umbrellas in. Mr. Abelard looks after them. He has got a book with all of it written down, and he has never lost a thing, apart from the skull. The horse is in the corner. It takes two people to do the horse. They have been the horse for nineteen years, Ronald in front, and Keith. At the matinee on Saturday Keith sneezed. Ronald has not said anything about it. He has not said anything at all. The core is the front of the horse. It has got a very big smile, but that is only painted on. The back of the horse is over there. It would like to say sorry."
ORIGIN = {
    "maker": "four hundred plays and nowhere to put them",
    "today": "if it looks heavy then it is not",
    "needs": "big square shelves to the roof all full of things, a gold throne, three empty knights in armour, a rack of bendy swords, a ship's wheel hung up on a rope, a row of crowns, a crocodile hung up by the tail, masks laughing and crying, a man with a big book, and in the middle the head of a cloth horse with long lashes and huge square teeth and a patch, while the back half of it stands a long way off with its tail down",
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


def front(w):
    """That is only painted on."""
    w.part = "horse"
    def skin_(x, y, d):
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.46 * e, y - 0.34) < 0.17:
                    return None
            if (x / 0.52) ** 2 + ((y + 0.30) / 0.40) ** 2 < 1:
                return None
            if abs(x) < 0.13 and y > 0.05:
                return W.BLUE                                        # a blaze
            if 0.30 < x < 0.62 and -0.12 < y < 0.10:
                return JADE                                          # and a patch
        return GOLD
    coat(w, skin_, 1250, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.46 * e, 0.34, [(82, 20, W.BLUE), (54, 24, RUBY), (24, 18, W.BLUE)], 510)
        for q in range(6):                                           # long ones
            g = 0.35 + 0.42 * q
            p, n = spot(FACE, 0.46 * e + 0.19 * math.cos(g), 0.34 + 0.19 * math.sin(g), 520)
            o = W.unit(X * math.cos(g) + UP * math.sin(g) + FACE * 0.7)
            w.rod([p, p + o * 62], 16, 13, 30, RUBY, normal=n)
    w.part = "muzzle"
    m = FACE * 520 - UP * 160
    for q in range(5):
        R = 262 - 7 * q * q
        n = int(math.tau * R / 62)
        for k in range(n):
            g = math.tau * k / n
            o = X * math.cos(g) * 1.0 + UP * math.sin(g) * 0.74
            w.plate(m + FACE * 44 * q + o * R, W.unit(o + FACE * 0.13 * q), FACE, (math.tau * R / n * 0.86, 18, 39), W.BLUE if q > 2 else GOLD)
    for e in (-1, 1):
        w.ring(m + FACE * 214 + X * 104 * e + UP * 92, FACE, 34, 27, 24, 9, RUBY)
    w.part = "teeth"
    for h, t in ((1, W.BLUE), (-1, W.BLUE)):
        for q in range(7):
            x = (q - 3) * 47
            w.plate(m + FACE * (206 - 0.0012 * x * x) + X * x + UP * (-46 + 34 * h - (0.0007 * x * x)), FACE, UP, (41, 24, 58), t)
    for h in (1, -1):
        P = [m + FACE * (218 - 0.0012 * x * x) + X * x + UP * (-46 + 78 * h * (1 - (x / 230) ** 4) - 0.0007 * x * x) for x in np.linspace(-190, 190, 10)]
        w.rod(P, 26, 26, 38, RUBY, normal=FACE)
    w.part = "horse ear"
    for e in (-1, 1):
        b = UP * 470 + X * 180 * e
        w.rod([b, b + UP * 110 + X * 40 * e, b + UP * 210 + X * 20 * e], 96, 24, 52, GOLD, normal=FACE, taper=lambda t: 1.1 - 0.75 * t)
        w.rod([b + FACE * 22 + UP * 20, b + UP * 140 + X * 30 * e + FACE * 22], 48, 12, 46, RUBY, normal=FACE, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "mane"
    for q in range(9):
        b = UP * 510 + X * (q - 4) * 24 + Z * 20
        w.rod([b, b + UP * 74 + Z * 40, b + UP * 40 + Z * 130 + X * (q - 4) * 10, b - UP * 40 + Z * 150 + X * (q - 4) * 12], 34, 18, 42, RUBY, normal=X, taper=lambda t: 1.2 - 0.6 * t)


def shelf(w, a, i):
    """Everything until it is wanted again."""
    o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    w.part = "shelf"
    for q in range(6):
        c = on_(a, -520 + 200 * q, 930)
        for j in (-1, 0, 1):
            w.plate(c + v * 112 * j, UP, v, (150, 17, 104), W.BLUE)
    for e in (-1, 1):
        w.rod([on_(a, -560, 860) + v * 176 * e, on_(a, 500, 860) + v * 176 * e], 26, 26, 98, RUBY if i % 2 else GOLD, normal=o)
    for q in range(5):
        c = on_(a, -508 + 200 * q, 910)
        k = (i * 5 + q * 3) % 8
        w.part = "prop"
        if k == 0:                                                   # crowns
            for j in (-1, 0, 1):
                p = c + v * 104 * j
                w.ring(p + UP * 20, UP, 34, 22, 9, 10, GOLD)
                for z in range(6):
                    g = math.tau * z / 6
                    w.plate(p + UP * 48 + (o * math.cos(g) + v * math.sin(g)) * 34, o * math.cos(g) + v * math.sin(g), UP, (13, 9, 30), GOLD if z % 2 else RUBY)
        elif k == 1:                                                 # laughing, and crying
            for j in (-1, 1):
                p = c + v * 80 * j + UP * 84 - o * 20
                ball(w, p, 58, UP, W.BLUE if j > 0 else JADE, 26, 12, tall=1.2)
                P = [p - o * 66 + v * x + UP * (-24 + j * 0.012 * x * x) for x in np.linspace(-34, 34, 6)]
                w.rod(P, 13, 12, 17, RUBY, normal=o)
                for e in (-1, 1):
                    w.plate(p - o * 66 + v * 24 * e + UP * 22, o, v + UP * 0.4 * e * j, (13, 12, 26), RUBY)
        elif k == 2:                                                 # drums
            for j, R in ((-1, 52), (0.4, 40), (1.3, 30)):
                for z in range(3):
                    w.ring(c + v * 92 * j + UP * (18 + 32 * z), UP, R, 26, 13, int(math.tau * R / 30), (GOLD, JADE, GOLD)[z])
        elif k == 3:                                                 # bottles that say poison
            for j in range(6):
                p = c + v * (j - 2.5) * 52
                h = 60 + 30 * math.sin(2 * j + i)
                w.rod([p, p + UP * h], 34, 34, 34, (JADE, RUBY, GOLD)[j % 3], normal=o)
                w.plate(p + UP * (h + 20), o, UP, (13, 13, 32), W.BLUE)
        elif k == 4:                                                 # swords, and they bend
            for j in range(8):
                p = c + v * (j - 3.5) * 40
                w.rod([p + UP * 6, p + UP * 90 + v * 10, p + UP * 168 + v * 34], 13, 8, 42, W.BLUE, normal=o)
                w.plate(p + UP * 40, o, v, (12, 12, 34), GOLD)
        elif k == 5:                                                 # the chicken
            p = c + UP * 60
            for z in range(3):
                w.ring(p - UP * 34, UP, 40 + 28 * z, 25, 9, 9 + 6 * z, W.BLUE)
            ball(w, p + UP * 12, 58, v, GOLD, 26, 13, tall=1.3)
            for e in (-1, 1):
                w.rod([p + v * 40 + o * 34 * e, p + v * 96 + o * 40 * e + UP * 40], 26, 24, 32, GOLD, normal=UP)
        elif k == 6:                                                 # books which are all one book
            for j in range(9):
                w.plate(c + v * (j - 4) * 34 + UP * (58 + 10 * math.sin(3 * j)), v, UP, (84, 26, 108 + 20 * math.sin(3 * j)), (RUBY, JADE, GOLD)[j % 3])
        else:                                                        # a heap of hats
            for j in (-1, 0, 1):
                p = c + v * 104 * j
                for z, R in enumerate((48, 27, 25)):
                    w.ring(p + UP * (14 + 22 * z), UP, R, 22, 13, max(7, int(math.tau * R / 26)), (JADE, RUBY, GOLD)[(j + z) % 3])


def big(w):
    w.part = "wheel"                                                 # with no ship
    c = np.array([-560.0, 470.0, 360.0])
    n = W.unit(np.array([0.5, -0.1, 0.8]))
    v = W.unit(np.cross(UP, n)); u = np.cross(n, v)
    for R, t in ((122, GOLD), (40, RUBY)):
        w.ring(c, n, R, 40, 26, max(6, int(math.tau * R / 42)), t)
    for q in range(8):
        g = math.tau * q / 8
        d = u * math.cos(g) + v * math.sin(g)
        w.rod([c + d * 54, c + d * 104], 18, 18, 46, GOLD, normal=n)
        w.rod([c + d * 142, c + d * 184], 24, 24, 40, RUBY, normal=n)
    w.rod([c + UP * 200, c + UP * 380], 10, 10, 58, W.BLUE, normal=n)
    w.part = "throne"
    c = np.array([560.0, -640.0, 520.0])
    g = W.unit(np.array([-0.6, 0, 0.5])); s = np.cross(UP, g)
    for q in range(3):
        w.plate(c + UP * 90 + s * (q - 1) * 56, UP, g, (50, 26, 140), RUBY)
        w.plate(c + UP * (220 + (30 if q == 1 else 0)) + s * (q - 1) * 56 - g * 78, g, UP, (50, 20, 250), GOLD if q != 1 else RUBY)
        ball(w, c + UP * (372 + (30 if q == 1 else 0)) + s * (q - 1) * 56 - g * 78, 19, UP, JADE, 16, 9)
    for e in (-1, 1):
        w.rod([c + s * 88 * e + g * 60 - UP * 40, c + s * 88 * e + g * 60 + UP * 130, c + s * 88 * e - g * 60 + UP * 140], 26, 26, 48, GOLD, normal=s)
    w.part = "knight"                                                # for keeping umbrellas in
    for i, (x, z) in enumerate(((-640, 470), (-470, 680), (700, 230))):
        c = np.array([float(x), -650.0, float(z)])
        g = W.unit(np.array([-x * 1.0, 0, 700 - z]) + 1e-3 * X); s = np.cross(UP, g)
        t = (JADE, W.BLUE, JADE)[i]
        for e in (-1, 1):
            for q in range(5):
                w.ring(c + s * 40 * e + UP * (14 + 40 * q), UP, 28 + (4 if q == 2 else 0), 27, 34, 6, t if q % 2 else GOLD)
            for q in range(4):
                w.ring(c + s * (100 + 7 * q) * e + UP * (372 - 42 * q), W.unit(UP - s * 0.16 * e), 23, 22, 35, 6, t if q else GOLD)
        for q in range(4):
            w.ring(c + UP * (226 + 48 * q), UP, 66 + 7 * q, 36, 41, 12, t if q % 2 == 0 else W.BLUE)
        for q in range(3):
            w.ring(c + UP * (430 + 33 * q), UP, 40 - 6 * q * (q > 1), 25, 27, 9, t if q != 1 else RUBY)
        for q in range(3):
            w.rod([c + UP * 520, c + UP * 590 - g * 24 * q, c + UP * 570 - g * (70 + 24 * q)], 24, 14, 38, RUBY, normal=s)
    w.part = "back"                                                  # it would like to say sorry
    c = np.array([-250.0, -520.0, -690.0])
    g = W.unit(np.array([0.3, 0, 1.0])); s = np.cross(UP, g)
    ball(w, c, 150, UP, GOLD, 44, 18)
    for e in (-1, 1):
        w.rod([c + s * 74 * e - UP * 120, c + s * 80 * e - UP * 260], 62, 58, 46, GOLD, normal=g)
        w.plate(c + s * 80 * e - UP * 290 + g * 20, UP, g, (56, 26, 92), RUBY)
    w.rod([c - g * 140 + UP * 70, c - g * 210 + UP * 40, c - g * 220 - UP * 120], 40, 34, 48, RUBY, normal=s)
    w.part = "crocodile"
    P = [np.array([640.0, 560.0, -120.0]) + UP * -y + X * 24 * math.sin(y / 70) for y in np.linspace(0, 620, 12)]
    w.rod(P, 74, 44, 52, JADE, normal=X, taper=lambda t: 0.35 + 1.0 * math.sin(math.pi * min(1, 0.1 + 0.72 * t)))
    for q in range(9):
        w.plate(P[q + 1] - X * 40, X, UP, (13, 30, 26), GOLD)
    w.part = "book"
    c = np.array([-170.0, -700.0, 690.0])
    person(w, c, UP, Z, JADE, legs=RUBY, k=2.4, arms=((1.2, 0.1), (1.2, 0.1)))
    for e in (-1, 1):
        w.plate(c + UP * 150 + Z * 110 + X * 40 * e, W.unit(UP + Z * 0.5 - X * 0.3 * e), Z, (72, 14, 92), W.BLUE)


def build(w):
    front(w)
    big(w)
    for i in range(12):
        a = math.pi / 2 + 0.80 + (math.tau - 1.60) * i / 11
        shelf(w, a, i)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horse", "eye", "muzzle", "teeth", "horse ear", "mane", "shelf", "prop", "wheel", "throne", "knight", "back", "crocodile", "book", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Festmasks", "cytoplasm": ("Splinter", "layers"), "sky": "Scenery"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Longhorn", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
