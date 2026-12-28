"""A loft over a chemist's shop, where the herbs are hung up to dry."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "friendswiththeladder"
SEED = 5110
NAME = "The Cat Is Friends with the Ladder"
DESCRIPTION = "There is something here for a cough. There is something for a cough that is really about something else. There are two thousand bunches, all hanging upside down, lavender and sage and yarrow, and poppy heads that rattle if you walk under them. There are three hundred little drawers with gold writing on in Latin. Nobody has opened the one at the bottom on the left. It bumps. The smell is so strong that you can lean on it. The cat got into the catmint at about four, and he is now lying on the ladder with all of his legs through it, and he loves it, and he has told it so. The core is Miss Pettigrew. She knows what every one of them is for, and how much, and which way to stir. This morning a gentleman came in who forgets things. She made it up for him, and it was a new one, and she thought, I had better try that first. She has come up here to get something. She knows that it was something. She has been standing here for quite a long time now. It is a very nice loft. She wonders whose it is."
ORIGIN = {
    "maker": "somebody who had written it all down somewhere",
    "today": "if you came up here for something then go back down and it will come to you",
    "needs": "a round loft under a pointed roof with beams across it and thousands of bunches of dried plants hanging head down from them, spikes and round heads and flat ones and feathery ones, a wall made of small square drawers with a knob and a label on each, one drawer at the bottom open a crack, glass jars, a great stone bowl and pestle, a pair of scales, a ladder with a blissful cat draped through the rungs, a basket, bees, a round window, and in the middle a kind puzzled face with a finger against her chin, glasses, and lavender stuck in her hair",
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


def pettigrew(w):
    """She wonders whose it is."""
    w.part = "miss pettigrew"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.34 * e, y - 0.10) < 0.15 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.58 * e, y + 0.20) < 0.14 for e in (-1, 1)):
                return RUBY
        if d[1] > 0.52 + 0.22 * abs(x) - (0.5 if d @ FACE < 0.1 else 0):
            return GOLD if int((math.atan2(d[2], d[0]) + 4) * 8) % 3 else W.BLUE
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):                                                # one of them has gone to look for it
        round_eye(w, 0.34 * e, 0.10, [(94, 24, W.BLUE), (122, 22, GOLD)], 512)
        p, m = spot(FACE, 0.34 * e + 0.05, 0.10 + 0.085 * e, 526); w.ring(p, m, 30, 30, 28, 9, JADE)
        w.rod([spot(FACE, 0.34 * e + (t - 0.5) * 0.36, 0.42 + 0.05 * e + 0.09 * math.sin(math.pi * t), 522)[0] for t in np.linspace(0, 1, 6)], 28, 26, 36, JADE, normal=FACE)
    w.rod([spot(FACE, x, 0.12, 534)[0] for x in (-0.08, 0.08)], 20, 20, 40, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.10, 530)[0], 46, UP, RUBY, 22, 16)
    w.part = "mouth"
    w.rod([spot(FACE, 0.44 * (t - 0.5), -0.42 + 0.035 * math.sin(math.tau * t), 520)[0] for t in np.linspace(0, 1, 8)], 32, 28, 32, RUBY, normal=FACE)
    w.part = "bun"
    ball(w, UP * 590 - FACE * 30, 116, UP, GOLD, 42, 22)
    w.part = "lavender"
    for i, (x, tl) in enumerate(((-0.30, -0.5), (0.05, 0.1), (0.36, 0.55))):
        b = spot(FACE, x, 0.78, 520)[0]; d = W.unit(UP + X * tl + FACE * 0.3)
        w.rod([b, b + d * 110], 10, 10, 50, JADE, normal=FACE)
        for q in range(4):
            w.plate(b + d * (120 + 26 * q), FACE, d, (34 - 6 * q, 28 - 4 * q, 24), RUBY)


def bunch(w, c, k, kind, v, o, t):
    """Hanging upside down, like everybody else in here."""
    w.part = "stalks"
    w.rod([c, c - UP * 74 * k], 20 * k, 17 * k, 38 * k, W.BLUE, normal=o)
    w.plate(c - UP * 30 * k + o * 11 * k, o, v, (12 * k, 8, 28 * k), GOLD)
    w.part = ("lavender bunch", "sage", "poppy heads", "yarrow")[kind]
    n = (6, 7, 5, 6)[kind]
    for j in range(n):
        g = math.tau * j / n
        d = v * math.cos(g) + o * math.sin(g)
        if kind == 0:
            w.rod([c - UP * 80 * k + d * 12 * k, c - UP * 175 * k + d * 34 * k], 19 * k, 17 * k, 48 * k, t, normal=o, taper=lambda q: 1.2 - 0.6 * q)
        elif kind == 1:
            w.plate(c - UP * (110 + 22 * (j % 2)) * k + d * 34 * k, d, W.unit(-UP + d * 0.4), (32 * k, 9 * k, 74 * k), t)
        elif kind == 2:
            w.plate(c - UP * 110 * k + d * 26 * k, d, W.unit(-UP + d * 0.4), (6 * k, 6 * k, 60 * k), W.BLUE); w.plate(c - UP * 158 * k + d * 46 * k, d, UP, (28 * k, 27 * k, 30 * k), t); w.plate(c - UP * 180 * k + d * 48 * k, UP, d, (33 * k, 8 * k, 33 * k), GOLD if t != GOLD else JADE)
        else:
            w.plate(c - UP * 115 * k + d * 24 * k, d, W.unit(-UP + d * 0.5), (6 * k, 6 * k, 66 * k), JADE); w.plate(c - UP * (150 + 8 * (j % 2)) * k + d * 48 * k, W.unit(UP - d * 0.3), d, (44 * k, 13 * k, 44 * k), t)


def loft(w):
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    w.part = "drawer"
    for q in range(8):
        y = -540 + 88 * q
        r = min(905, math.sqrt(1070 ** 2 - (abs(y) + 40) ** 2) - 20)
        n = int((A1 - A0) * r / 106)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            pull = 70 if (q, k) == (0, 3) else 34 if (k * 7 + q * 5) % 19 == 0 else 0
            w.part = "drawer"
            w.plate(on_(a, y, r) + o * pull, o, v, (80, 34 + pull * 0.6, 98), (JADE if (k * 3 + q) % 7 == 0 else RUBY if (k + q * 4) % 11 == 0 else W.BLUE))
            w.part = "knob and label"
            w.plate(on_(a, y - 14, r) + o * (pull * 1.3 + 27), o, UP, (17, 20, 17), GOLD); w.plate(on_(a, y + 20, r) + o * (pull * 1.3 + 20), o, v, (15, 7, 56), GOLD)
    w.part = "beam"
    N = 5
    rows = []
    for i, z in enumerate((-620.0, -330.0, 0.0, 320.0, 590.0)):
        L = math.sqrt(960 ** 2 - z * z) * 0.80
        rows.append((z, L))
        y = 640 if abs(z) < 400 else 600
        w.part = "beam"
        w.rod([np.array([-L, y, z]), np.array([L, y, z])], 46, 44, 92, W.BLUE, normal=UP)
        n = int(2 * L / 88)
        for k in range(n):
            x = -L + 2 * L * (k + 0.5) / n
            c = np.array([x, y - 24, z])
            low = c - UP * 190
            if np.linalg.norm(low) < 585 or np.linalg.norm(c) > 1050:
                if np.linalg.norm(c - UP * 110) < 560:
                    continue
                kk = 0.62
            else:
                kk = 1.0
            i_ = k + 3 * i
            bunch(w, c, kk, (i_ // 2) % 4, X, Z, (RUBY, JADE, GOLD, JADE, RUBY, GOLD)[(i_ // 2) % 6] if (i_ // 2) % 4 != 1 else JADE)
    for k in range(18):                                              # and round the edge, lower down
        a = A0 + (A1 - A0) * (k + 0.5) / 18
        bunch(w, on_(a, 420, 760), 1.15, k % 4, on_(a + math.pi / 2, 0, 1), -on_(a, 0, 1), (RUBY, JADE, GOLD, GOLD)[k % 4])
    w.part = "beam"
    w.rod([on_(a, 440, 765) for a in np.linspace(A0, A1, 60)], 22, 22, 60, W.BLUE, normal=UP)
    w.part = "roof"
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        P = [on_(a, 400 + 640 * t, 900 * (1 - t) + 60) for t in np.linspace(0, 1, 8)]
        if math.sin(a) > 0.86:
            P = P[3:]
        w.rod([p for p in P if np.linalg.norm(p) < 1080], 44, 36, 92, W.BLUE, normal=on_(a + math.pi / 2, 0, 1))


def things(w):
    w.part = "ladder"
    a, b = np.array([560.0, -720.0, 470.0]), np.array([660.0, 300.0, 330.0])
    d = W.unit(b - a); s = W.unit(np.cross(d, np.array([-0.5, 0, 0.8]))); o = np.cross(s, d)
    for e in (-1, 1):
        w.rod([a + s * 62 * e, b + s * 50 * e], 20, 20, 72, GOLD, normal=o)
    for q in range(11):
        c = a + (b - a) * (q + 0.5) / 11; w.plate(c, o, s, (15, 17, 112), GOLD)
    w.part = "cat"                                                   # and he has told it so
    c = a + (b - a) * 0.52 + o * 46
    w.rod([c - s * 110 - d * 20, c - s * 30, c + s * 70 - d * 6], 74, 58, 40, RUBY, normal=o)
    ball(w, c + s * 122 - d * 10, 50, UP, RUBY, 26, 16)
    for e in (-1, 1):
        w.plate(c + s * 122 - d * 10 + UP * 52 + X * 26 * e, W.unit(o), W.unit(UP + X * e * 0.4), (24, 12, 34), RUBY); w.rod([c + s * 120 + o * 52 + X * 18 * e - UP * 4, c + s * 120 + o * 54 + X * 30 * e - UP * 10], 8, 9, 20, JADE, normal=o)
        for z in (-80, 40):
            w.rod([c + s * z + d * 10 * e, c + s * (z + 10 * e) - UP * 70 - o * 40, c + s * (z + 14 * e) - UP * 140 - o * 50], 22, 21, 36, RUBY, normal=o)
    w.rod([c - s * 116 - d * 20, c - s * 150 - UP * 70, c - s * 130 - UP * 150, c - s * 160 - UP * 200], 18, 18, 36, RUBY, normal=o)
    w.part = "stone bowl"
    c = np.array([-500.0, -640.0, 520.0])
    for q in range(5):
        w.ring(c + UP * 40 * q, UP, (66, 84, 104, 118, 126)[q], 39, 27, 15, W.BLUE if q % 2 else JADE)
    w.rod([c + UP * 60, c + UP * 200 + X * 60, c + UP * 330 + X * 120], 46, 46, 54, GOLD, normal=Z, taper=lambda t: 1.2 - 0.45 * t)
    w.part = "jar"
    for i in range(9):
        c = np.array([-260.0 + 74 * i, -770.0 + 5 * abs(i - 4), 520.0 - 14 * abs(i - 4)])
        for q in range(3):
            w.ring(c + UP * 34 * q, UP, 30, 32, 11, 8, (GOLD, RUBY, JADE)[i % 3] if q < 1 + i % 3 else W.BLUE)
        w.plate(c + UP * 92, UP, X, (44, 20, 44), W.BLUE)


def build(w):
    pettigrew(w)
    things(w)
    loft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "miss pettigrew", "eye", "nose", "mouth", "bun", "lavender", "stalks", "lavender bunch", "sage", "poppy heads", "yarrow", "drawer", "knob and label", "beam", "roof", "ladder", "cat", "stone bowl", "jar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cats", "membrane": "Heiscomingdown", "cytoplasm": ("Laboratory", "clumps"), "sky": "Askingforafriend"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
