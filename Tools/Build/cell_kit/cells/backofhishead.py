"""A hall with a very heavy roof, and twelve stone people who hold it up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "backofhishead"
SEED = 5064
NAME = "She Has Been Looking at the Back of His Head"
DESCRIPTION = "The man who built it did not care for pillars. He said they were dull. So he did people, six of them and then six more, and he put the roof on their heads, and he went home. That was two thousand and four hundred years ago. They are very good at it. You must not nod. You must not shrug. Everybody faces the front. Nobody has ever been introduced. The one on the end by the door has got a pigeon. The one next to her has worked out how many steps there are, by listening. But the fourth one from the left is behind a man with his arm up, and she has been looking at the back of his head for all of that time, and she has thought about it a good deal, and she has come to the conclusion that it is a very nice one. She does not know what the front is like. He has never turned round. If he turned round then we should all know about it. The core is her. Last Thursday there was a small earthquake, and he said oops. It was the first thing that he has ever said. She has gone over it many times."
ORIGIN = {
    "maker": "a man who thought that pillars were dull",
    "today": "if you feel an itch then think about something else",
    "needs": "twelve huge stone people standing in a ring with long straight folds in their clothes like the grooves in a pillar, each with a basket or a block on the head and a great carved beam across the lot of them, one with an arm up, one with a pigeon on, one with a cracked nose, steps going up all round, a painted frieze of horses running over the top, broken bits lying about with grass in, a small guide with an umbrella up and a party behind, and in the middle the face of a stone woman with plaits, looking sideways, and a little bit pink",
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


def her(w):
    """It is a very nice one."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.33 * e, y - 0.12) < 0.13 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.50 * e, y + 0.18) < 0.16 for e in (-1, 1)):
                return RUBY                                          # a little bit pink
        if d[1] > 0.62 or d[2] < 0.12 and d[1] > -0.4:
            return GOLD
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "hair"                                                  # in waves, from the middle
    for e in (-1, 1):
        for q in range(5):
            P = [spot(FACE, (0.03 + 1.10 * t) * e, 0.66 - 0.09 * q - 0.26 * t * t + 0.045 * math.sin(11 * t + 1.2 * q) + 0.20 * q / 5 * 0, 522 - 5 * q)[0] for t in np.linspace(0, 1, 12)]
            w.rod(P, 40, 26, 46, GOLD if q % 2 else RUBY, normal=lambda v: W.unit(v))
    w.part = "plait"
    for e in (-1, 1):
        for q in range(11):
            c = X * (500 + 18 * math.sin(q)) * e + UP * (90 - 66 * q) + Z * (190 + 10 * q)
            if np.linalg.norm(c) < 520:
                c = c * 524 / np.linalg.norm(c)
            for f in (-1, 1):
                w.plate(c + X * 22 * f, W.unit(Z + X * 0.4 * f), W.unit(-UP + X * 0.75 * f * (1 if q % 2 else -1)), (36, 30, 66), GOLD if (q + f) % 4 else RUBY)
    w.part = "eye"
    for e in (-1, 1):
        P = [spot(FACE, 0.33 * e + 0.19 * math.cos(g), 0.12 + 0.10 * math.sin(g), 512)[0] for g in np.linspace(0, math.tau, 17)[:-1]]
        P.append(P[0])
        w.rod(P, 22, 22, 30, GOLD, normal=FACE)
        p, n = spot(FACE, 0.33 * e + 0.08, 0.12, 506)
        for R, t in ((40, JADE), (17, RUBY)):
            w.ring(p + n * 6, n, R, 23, 18, max(5, int(math.tau * R / 24)), t)
        P = [spot(FACE, (0.12 + 0.44 * t) * e, 0.32 + 0.07 * math.sin(math.pi * t), 518)[0] for t in np.linspace(0, 1, 7)]
        w.rod(P, 22, 20, 34, RUBY, normal=FACE)
    w.part = "nose"
    P = [spot(FACE, 0, 0.28 - 0.42 * t, 510 + 50 * t)[0] for t in np.linspace(0, 1, 6)]
    w.rod(P, 52, 46, 40, W.BLUE, normal=FACE, taper=lambda t: 0.6 + 0.5 * t)
    w.part = "mouth"
    for q, (h, k) in enumerate(((0.0, 1.0), (-0.075, 0.75))):
        P = [spot(FACE, x * k, -0.40 + h + 0.55 * (x * x if q == 0 else x * x * 0.8), 512)[0] for x in np.linspace(-0.23, 0.23, 7)]
        w.rod(P, 30, 28, 30, RUBY, normal=FACE)
    w.part = "basket"
    for q in range(4):
        R = 250 + 34 * q
        n = int(math.tau * R / 74)
        w.ring(UP * (500 + 44 * q), UP, R, math.tau * R / n * 0.86, 24, n, JADE if q % 2 else W.BLUE)


def giant(w, a, i):
    """You must not nod."""
    o = -on_(a, 0, 1) if i % 2 else -on_(a, 0, 1)
    s = np.cross(UP, o)
    b = on_(a, -560, 830)
    t = (JADE, GOLD, RUBY)[i % 3]
    w.part = "giant"
    n = 15
    for q in range(8):                                               # folds, straight down
        y = 34 + 70 * q
        wide = 96 - 5.0 * q + (14 if q == 0 else 0)
        for k in range(n):
            g = math.tau * k / n
            d = s * math.cos(g) + o * math.sin(g) * 0.78
            r = wide + (11 if k % 2 else -5)
            w.plate(b + UP * y + d * r, W.unit(d), UP, (math.tau * wide / n * 0.80, 19, 63), t if k % 5 == 0 or q == 0 else W.BLUE)
    for q in range(2):                                               # a belt
        w.ring(b + UP * (566 + 24 * q), UP, 72 + 8 * q, 34, 19, 13, t)
    for q, r in enumerate((86, 92, 78)):
        for k in range(12):
            g = math.tau * k / 12
            d = s * math.cos(g) * 1.15 + o * math.sin(g) * 0.7
            w.plate(b + UP * (626 + 52 * q) + d * r, W.unit(d), UP, (math.tau * r / 12 * 0.84, 18, 46), W.BLUE)
    for e in (-1, 1):                                                # arms
        sh = b + UP * 716 + s * 104 * e
        if i == 4 and e > 0:
            w.rod([sh, sh + s * 60 + UP * 90, sh + s * 10 + UP * 190], 38, 36, 48, W.BLUE, normal=o)
        else:
            w.rod([sh, sh + s * 26 * e - UP * 130, sh + s * 10 * e - UP * 260 + o * 30], 38, 36, 52, W.BLUE, normal=o, taper=lambda t: 1.1 - 0.35 * t)
    h = b + UP * 836
    ball(w, h, 66, UP, W.BLUE, 30, 15, tall=1.2)
    w.part = "giant hair"
    for q in range(3):
        w.ring(h + UP * (30 + 22 * q) - o * 8, UP, 72 - 12 * q, 28, 16, 13 - 2 * q, GOLD if t != GOLD else RUBY)
    for e in (-1, 1):
        w.plate(h + o * 66 + s * 24 * e + UP * 6, o, s, (13, 12, 26), RUBY)
    w.plate(h + o * 76 - UP * 14, o, UP, (17, 22, 40), W.BLUE)
    w.plate(h + o * 64 - UP * 44, o, s, (12, 13, 34), RUBY)
    w.part = "block"
    for q in range(2):
        for x in (-1, 0, 1):
            w.plate(b + UP * (938 + 34 * q) + s * x * (62 + 14 * q), UP, o, (56 + 12 * q, 29, 150 + 20 * q), t if q else W.BLUE)


def hall(w):
    A = [math.pi / 2 + 0.70 + (math.tau - 1.40) * k / 10 for k in range(11)]
    for i, a in enumerate(A):
        giant(w, a, i)
    w.part = "beam"
    for q in range(3):
        for k in range(74):
            a = math.pi / 2 + 0.52 + (math.tau - 1.04) * (k + 0.5 * (q % 2)) / 73
            r = 800 - 6 * q
            w.plate(on_(a, 446 + 46 * q, r), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (40, 92 - 14 * q, 56), GOLD if q == 1 and k % 2 else RUBY if q == 1 else W.BLUE)
    w.part = "horse"                                                 # running, over the top
    for i in range(17):
        a = math.pi / 2 + 0.66 + (math.tau - 1.32) * i / 16
        c = on_(a, 650, 760)
        f, o = on_(a + math.pi / 2, 0, 1), on_(a, 0, 1)
        t = (GOLD, JADE, RUBY)[i % 3]
        w.rod([c - f * 46, c + f * 40 + UP * 6], 40, 20, 42, t, normal=o)
        w.rod([c + f * 44 + UP * 12, c + f * 74 + UP * 52, c + f * 104 + UP * 44], 24, 16, 34, t, normal=o)
        for z, (x, dx) in enumerate(((-40, -40), (-34, 10), (32, 46), (38, 4))):
            g = 0.5 * math.sin(i + z)
            w.rod([c + f * x - UP * 18, c + f * (x + dx * (1 + g)) - UP * 58], 13, 12, 25, t, normal=o)
        w.rod([c - f * 60 + UP * 8, c - f * 100 + UP * 20], 14, 11, 24, W.BLUE, normal=o)
    w.part = "step"
    for q in range(4):
        r = 680 + 88 * q
        y = -640 + 24 * q
        n = int(math.tau * r / 112)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if 0.80 < math.sin(a) and q > 1:
                continue
            if r * r + y * y > 1120 ** 2:
                continue
            w.plate(on_(a, y, r), UP, on_(a, 0, 1), (98, 22, 80), JADE if (k * 5 + q * 7) % 17 == 0 else W.BLUE)
    w.part = "party"
    c = np.array([-430.0, -600.0, 620.0])
    person(w, c, UP, W.unit(np.array([0.5, 0, 0.7])), RUBY, legs=JADE, k=1.4, arms=((0.3, 1.4), (0.4, -0.6)))
    p = c + UP * 230 + np.array([40.0, 0, 20.0])
    w.rod([p - UP * 80, p + UP * 6], 9, 9, 30, GOLD, normal=X)
    for q, R in enumerate((60, 38, 17)):
        w.ring(p + UP * (6 + 17 * q), W.unit(UP), R, 27, 11, max(5, int(math.tau * R / 30)), GOLD if q % 2 else RUBY)
    for i in range(7):
        c = np.array([-300.0 + 104 * i, -610.0 - 12 * (i % 2), 690.0 - 24 * (i % 2)])
        person(w, c, UP, W.unit(np.array([-0.5, 0, 0.4 - 0.3 * (i % 3)])), (JADE, GOLD, RUBY)[i % 3], legs=W.BLUE, k=1.25, arms=((0.8, 0.9), (0.2, -0.6)))


def build(w):
    her(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "plait", "eye", "nose", "mouth", "basket", "giant", "giant hair", "block", "beam", "horse", "step", "party")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Cleanandjerk", "streams"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
