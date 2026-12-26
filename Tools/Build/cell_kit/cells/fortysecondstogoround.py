"""The room at the very top of a mountain, where the chairs come in and turn round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "fortysecondstogoround"
SEED = 5086
NAME = "Everybody Lift Your Bottoms"
DESCRIPTION = "There is a wheel in the roof as big as a merry-go-round, and there is a rope on it, and the rope goes down to a car park. The chairs come up out of the fog one after another with people in them. They have been sitting very still for eleven minutes, and it has got colder the whole way, and somebody has been singing. Then a man in a hut says, lift your bottoms. You have got as long as it takes to say that. Then the chair has gone round the corner and it does not stop, and either you are standing up or you are going back down again. A dentist from Leeds has been round four times. He waves. There are gloves in here on every hook, and none of them is a pair, and there is one ski. The window is all ferns of ice. The man in the hut has got a very small stove and a very big cup. The core is the dog. He has a barrel round his neck, and everybody thinks that there is brandy in it. There is not. It is where he keeps his sandwich. He goes and finds the people who fell off, and he looks at them, and he does not share."
ORIGIN = {
    "maker": "somebody who loved going down and did not care for going up",
    "today": "if he says lift then lift",
    "needs": "a round wooden and iron room at the top of a mountain, a huge flat spoked wheel under the roof with a thick rope round it, double chairs hanging from the rope all the way round, some empty and some with people in woolly hats with skis on, one wrong way round, big iron posts with small wheels, windows with frost, long icicles, rows of odd gloves on hooks, skis leaning in a rack, a small hut with a stove and a man with a cup, snow blown into the corners, and in the middle the head of an enormous dog with long soft ears and a little barrel under his chin",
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


def dog(w):
    """He does not share."""
    w.part = "dog"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.14) < 0.13 for e in (-1, 1)):
                return None
            if abs(x) < 0.13 + 0.10 * max(0, y) or (x / 0.50) ** 2 + ((y + 0.36) / 0.34) ** 2 < 1:
                return W.BLUE
            return GOLD if abs(x) < 0.80 else RUBY
        return RUBY if d[1] > -0.3 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "dog ear"
    for e in (-1, 1):
        for q in range(8):
            t = q / 7
            wd = 150 + 110 * math.sin(math.pi * min(1, 0.15 + 0.75 * t))
            p = X * e * (430 + 130 * math.sin(2.0 * t)) + UP * (330 - 500 * t) + Z * (170 + 40 * math.sin(3 * t))
            for j in range(3):
                f = W.unit(Z * 0.9 - X * 0.42 * e)
                w.plate(p + f * (j - 1) * wd / 3, W.unit(X * e + UP * 0.35 * (1 - 2 * t)), UP, (wd / 3 * 0.9, 30, 66), RUBY if j != 1 or q % 3 else GOLD)
    w.part = "eye"                                                   # kind, and a bit low at the corners
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.14, [(66, 22, JADE), (42, 26, JADE), (18, 26, GOLD)], 512)
        w.rod([spot(FACE, 0.36 * e + (t - 0.5) * 0.36 * e, 0.36 + 0.07 * math.sin(math.pi * t) - 0.12 * t, 524)[0] for t in np.linspace(0, 1, 6)], 44, 34, 38, W.BLUE, normal=FACE)
        w.rod([spot(FACE, 0.36 * e + (t - 0.5) * 0.30 * e, -0.02 - 0.05 * math.sin(math.pi * t) - 0.08 * t, 522)[0] for t in np.linspace(0, 1, 5)], 24, 26, 34, RUBY, normal=FACE)
    w.part = "nose"
    for q in range(4):
        for k in range(5 - q):
            p, m = spot(FACE, (k - (4 - q) / 2) * 0.080, -0.13 - 0.07 * q, 560 - 6 * abs(k - (4 - q) / 2))
            w.plate(p, m, UP, (38, 40, 33), JADE)
    w.part = "jowl"
    for e in (-1, 1):
        P = [spot(FACE, 0.05 * e, -0.40, 530)[0], spot(FACE, 0.24 * e, -0.44, 548)[0], spot(FACE, 0.42 * e, -0.58, 545)[0], spot(FACE, 0.46 * e, -0.78, 530)[0] - UP * 30]
        w.rod(P, 104, 56, 46, W.BLUE, normal=FACE, taper=lambda t: 0.75 + 0.5 * t)
        for j in range(3):
            p, m = spot(FACE, (0.22 + 0.10 * (j % 2)) * e, -0.38 - 0.06 * j, 586)
            w.plate(p, m, UP, (13, 12, 13), JADE)
    w.rod([spot(FACE, 0, -0.62, 520)[0], spot(FACE, 0.02, -0.74, 545)[0], spot(FACE, 0.03, -0.90, 540)[0]], 96, 24, 38, RUBY, normal=FACE)
    w.part = "barrel"                                                # it is where he keeps his sandwich
    c = -UP * 640 + FACE * 150
    for q in range(5):
        w.ring(c + X * (q - 2) * 52, X, (72, 92, 98, 92, 72)[q], 47, 22, 14, JADE if q in (1, 3) else GOLD)
    for e in (-1, 1):
        w.rod([c + X * 120 * e, X * 330 * e - UP * 480 + Z * 90, X * 480 * e - UP * 250 - Z * 60], 34, 24, 46, JADE, normal=lambda v: W.unit(v))


def chair(w, a, i):
    y0, r = 520, 800
    o, f = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    c = on_(a, y0 - 330, r)
    w.part = "chair"
    w.rod([on_(a, y0, r), on_(a, y0 - 110, r + 24), on_(a, y0 - 230, r + 24), c + UP * 60], 18, 18, 52, JADE, normal=f)
    for k in range(3):
        w.plate(c + o * (k - 1) * 58, UP, f, (52, 13, 74), GOLD); w.plate(c + o * (k - 1) * 58 - f * 40 + UP * 48, f, UP, (52, 12, 70), GOLD)
    for e in (-1, 1):
        w.rod([c + o * 92 * e - f * 40 + UP * 74, c + o * 92 * e + f * 34 + UP * 46, c + o * 92 * e + f * 34], 14, 14, 36, JADE, normal=o)
    n = (2, 1, 0, 2, 1)[i % 5]
    w.part = "skier"
    for j in range(n):
        p = c + o * ((j - 0.5) * 84 if n == 2 else 0)
        t = (RUBY, JADE, GOLD, RUBY)[(i + 2 * j) % 4]
        g = -f if i == 6 and j == 0 else f
        w.rod([p + UP * 12, p + UP * 90], 56, 44, 38, t, normal=g)
        ball(w, p + UP * 118, 26, UP, W.BLUE, 18, 11)
        w.ring(p + UP * 134, UP, 25, 19, 17, 7, GOLD if t != GOLD else RUBY); w.plate(p + UP * 158, UP, g, (21, 17, 21), t)
        for e in (-1, 1):
            k = p + o * 16 * e
            w.rod([k + UP * 14 + g * 20, k + UP * 12 + g * 62, k - UP * 56 + g * 66], 22, 21, 36, W.BLUE if t != W.BLUE else JADE, normal=o)
            w.rod([k - UP * 66 - g * 16, k - UP * 66 + g * 130, k - UP * 48 + g * 160], 15, 8, 56, RUBY if t != RUBY else GOLD, normal=UP)


def top_station(w):
    w.part = "wheel"
    y0 = 545
    for R, wd, t in ((800, 50, GOLD), (742, 40, W.BLUE)):
        n = int(math.tau * R / 82)
        for k in range(n):
            g = math.tau * k / n
            w.plate(on_(g, y0, R), UP, on_(g + math.pi / 2, 0, 1), (wd, 40, 76), t)
    for k in range(10):
        g = math.tau * k / 10
        for e in (-1, 1):
            w.rod([on_(g, y0, 0) + on_(g + math.pi / 2, 0, 1) * 34 * e + on_(g, 0, 110), on_(g, y0, 720) + on_(g + math.pi / 2, 0, 1) * 12 * e], 22, 26, 74, RUBY, normal=UP)
    for q in range(3):
        w.ring(UP * (y0 + 40 * (q - 1)), UP, 100 - 14 * abs(q - 1), 58, 36, 13, GOLD)
    w.rod([UP * (y0 + 70), UP * 1080], 90, 90, 66, JADE, normal=X)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12 + 0.1
        if math.sin(a) > 0.80:
            continue
        chair(w, a, i)
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    w.part = "plank"
    n, rows = 56, 9
    for q in range(rows):
        y = -560 + 1000 * (q + 0.5) / rows
        R = min(1010, math.sqrt(1105 ** 2 - y * y))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if 4 <= q <= 6 and k % 9 in (3, 4, 5, 6):
                if (k % 9 in (4, 5)) and q == 5 or True:
                    w.part = "frost"                                 # all ferns
                    if (k + q) % 2 == 0:
                        c = on_(a, y, R)
                        v = on_(a + math.pi / 2, 0, 1)
                        w.rod([c - UP * 48, c + UP * 48 + v * 14], 12, 9, 48, JADE, normal=on_(a, 0, 1))
                        for j in range(3):
                            for e in (-1, 1):
                                w.plate(c + UP * (-24 + 26 * j) + v * 22 * e, on_(a, 0, 1), W.unit(v * e + UP * 0.8), (9, 8, 38), W.BLUE)
                    w.part = "plank"
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.88, 18, 1000 / rows * 0.94), GOLD if k % 9 in (2, 7) else W.BLUE)
    w.part = "icicle"
    for i in range(34):
        a = A0 + (A1 - A0) * (i + 0.5) / 34
        L = 110 + 120 * abs(math.sin(2.7 * i))
        c = on_(a, 470, 955)
        w.rod([c, c - UP * L], 36, 32, 52, W.BLUE if i % 4 else JADE, normal=on_(a, 0, 1), taper=lambda t: 1.2 - 1.0 * t)


def odds(w):
    A0, A1 = math.pi / 2 + 0.70, math.pi / 2 + math.tau - 0.70
    w.part = "glove"                                                 # none of them is a pair
    for i in range(22):
        a = A0 + (A1 - A0) * (i + 0.5) / 22
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, -190, 930)
        t = (RUBY, JADE, GOLD, W.BLUE, RUBY)[(i * 3) % 5]
        w.plate(c, o, UP, (54, 24, 58), t)
        w.plate(c + UP * 44, o, UP, (58, 28, 22), W.BLUE if t != W.BLUE else RUBY)
        for j in range(3):
            w.plate(c - UP * 48 + v * (j - 1) * 18, o, UP, (15, 20, 36), t)
        w.plate(c + v * 40 * (-1) ** i - UP * 4, o, W.unit(v * (-1) ** i - UP * 0.8), (17, 20, 40), t)
    w.part = "ski"
    for i in range(18):
        a = 3.45 + 0.052 * i if i < 9 else 5.45 + 0.052 * (i - 9)
        c = on_(a, -540, 880)
        w.rod([c, on_(a, -290, 920), c + UP * 460 + on_(a, 0, 1) * 30, c + UP * 510 + on_(a, 0, 1) * -4], 34, 10, 84, (RUBY, GOLD, JADE)[i % 3], normal=on_(a, 0, 1))
    w.part = "snow"
    n, rr = 34, (700, 800, 900)
    for q, r in enumerate(rr):
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.86:
                continue
            y = -640 + 44 * q + 26 * math.sin(4 * a + q)
            w.plate(on_(a, y, r), W.unit(UP - on_(a, 0, 0.35)), on_(a, 0, 1), (math.tau * r / n * 0.88, 24, 98), W.BLUE if (k * 3 + q) % 11 else JADE)
    w.part = "hut"
    c = np.array([-560.0, -590.0, 560.0]); o = W.unit(np.array([0.45, 0, 0.7])); v = np.cross(UP, o)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + v * 110 * e + UP * 58 * q, v, UP, (170, 14, 52), RUBY)
        w.plate(c + UP * 256 + v * 66 * e, W.unit(UP + v * 0.6 * e), o, (150, 14, 220), GOLD)
    for q in range(4):
        w.plate(c - o * 90 + UP * 58 * q, o, UP, (200, 14, 52), RUBY)
    w.plate(c + o * 90 + UP * 30, o, UP, (200, 14, 100), RUBY)
    person(w, c + UP * 14, UP, o, JADE, legs=JADE, k=1.65, arms=((1.2, -0.2), (0.4, 0.1)))
    for q in range(3):
        w.ring(c + o * 116 + v * 54 + UP * (104 + 22 * q), UP, 27, 20, 20, 8, W.BLUE)


def build(w):
    dog(w)
    top_station(w)
    odds(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dog", "dog ear", "eye", "nose", "jowl", "barrel", "wheel", "chair", "skier", "plank", "frost", "icicle", "glove", "ski", "snow", "hut")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Stitches", "cytoplasm": ("Snowflake", "clumps"), "sky": "Horizon"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
