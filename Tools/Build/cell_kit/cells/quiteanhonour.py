"""The inside of a big stone tub, on the last day of the grapes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "quiteanhonour"
SEED = 5091
NAME = "He Has Been Told That It Is Quite an Honour"
DESCRIPTION = "They were on the hill this morning. It was very nice on the hill. You could see the sea. Then somebody came along with a basket and a pair of scissors, singing, and there was a cart, and there was a donkey, and now there are eleven thousand of them in here, all talking at once, and it has gone rather dark. There is music. There is a man up on the edge with a fiddle, and the whole village has come in its good shirt. Somebody says that they have all washed their feet. That was the first anybody had heard about feet. The old ones at the bottom say that it does not hurt, it is more of a surprise. They say that you go in as a grape and you come out as something that people stand up for. In a hundred years a man will hold you up to a candle and he will not be able to speak. The core is a grape. He is the last one in. He is quite round, he is very well turned out, and he has still got his leaf on. He has been told that it is quite an honour. He has just looked up."
ORIGIN = {
    "maker": "a village with a hill and eleven thousand grapes",
    "today": "if there is a fiddle then look up",
    "needs": "a round stone tub seen from low down inside it, enormous bare feet and legs coming down from the sky all round with trousers rolled up and skirts held up, one just about to land, heaps of round grapes in bunches with stalks, purple splashes and drops flying up in crowns, a spout with juice running out of it, vine leaves and curling stems hanging over the rim, a fiddle and a bow, a basket tipping more in, a wasp, a straw hat that fell in, and in the middle one very round grape with a leaf and a stalk, looking up with very wide eyes",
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


def grape(w):
    """He has just looked up."""
    w.part = "last grape"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.33 * e, y - 0.22) < 0.20 for e in (-1, 1)):
                return None
            if (x / 0.12) ** 2 + ((y + 0.34) / 0.13) ** 2 < 1:
                return None
            if math.hypot(x + 0.62, y - 0.42) < 0.16 or math.hypot(x + 0.74, y - 0.10) < 0.08:
                return W.BLUE                                        # very well turned out
        return RUBY
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.33 * e, 0.22, [(102, 24, GOLD), (72, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.33 * e, 0.30, 520); w.ring(p, m, 25, 30, 26, 8, JADE)
        w.rod([spot(FACE, 0.33 * e + (t - 0.5) * 0.30, 0.56 + 0.05 * math.sin(math.pi * t) - 0.08 * e * (t - 0.5), 520)[0] for t in np.linspace(0, 1, 5)], 28, 26, 34, JADE, normal=FACE)
    w.part = "mouth"
    for q in range(14):
        g = math.tau * q / 14
        p, m = spot(FACE, 0.125 * math.cos(g), -0.34 + 0.135 * math.sin(g), 514)
        w.plate(p, m, X * -math.sin(g) + UP * math.cos(g), (28, 28, 34), GOLD)
    w.part = "stalk"
    w.rod([UP * 500, UP * 600 + X * 10, UP * 690 + X * 70, UP * 720 + X * 170], 58, 54, 44, JADE, normal=Z, taper=lambda t: 1.25 - 0.45 * t)
    c = UP * 610 - X * 40
    for q in range(5):
        for k in range(-2, 3):
            wd = (150, 230, 250, 180, 80)[q]
            w.plate(c - X * (60 + 70 * q) + Z * k * wd / 5 * 0.95 - UP * (0.0012 * (k * wd / 5) ** 2 * 6 + 14 * q * q / 3), W.unit(UP + Z * k * 0.12 - X * 0.1 * q), X, (wd / 5 * 0.86, 13, 64), JADE)
    P = [UP * 640 + X * 60 + X * 26 * s + UP * 34 * math.sin(1.4 * s) + Z * 34 * math.cos(1.4 * s) for s in np.linspace(0, 11, 34)]
    w.rod(P, 12, 12, 32, JADE, normal=X)


def leg(w, c, f, k, t, i):
    """Somebody says that they have all washed them."""
    s = np.cross(UP, f)
    w.part = "foot"
    w.rod([c - f * 70 * k + UP * 46 * k, c + UP * 42 * k, c + f * 90 * k + UP * 24 * k, c + f * 150 * k + UP * 18 * k], 118 * k, 64 * k, 42 * k, W.BLUE, normal=UP, taper=lambda x: 0.72 + 0.42 * x)
    for j in range(5):
        p = c + f * (182 - 7 * j * (1 if i % 2 else 1)) * k + s * (j - 2) * 30 * k * (1 if i % 2 else -1) + UP * 18 * k
        w.plate(p, W.unit(UP + f * 0.3), f, ((36, 27, 26, 24, 22)[j] * k, 27 * k, 44 * k), W.BLUE); w.plate(p + UP * 15 * k + f * 12 * k, W.unit(UP + f * 0.4), f, (15 * k, 8, 15 * k), RUBY)
    P = [c - f * 40 * k + UP * 60 * k, c - f * 40 * k + UP * 190 * k, c - f * 20 * k + UP * 330 * k]
    top = P[-1]
    w.rod(P, 104 * k, 98 * k, 58 * k, W.BLUE, normal=s, taper=lambda x: 0.72 + 0.45 * math.sin(math.pi * (0.15 + 0.6 * x)))
    w.part = "trouser"
    for q in range(2):
        w.ring(top + UP * (10 + 34 * q) * k, UP, 84 * k, 32 * k, 26 * k, 11, W.BLUE if t != W.BLUE else GOLD)
    H = 0
    while True:
        p = top + UP * (74 + 62 * H) * k + f * 14 * H * k
        if np.linalg.norm(p) > 1080 or H > 5:
            break
        w.ring(p, W.unit(UP + f * 0.2), (78 + 7 * H) * k, 58 * k, 17 * k, 11, t if H % 2 == 0 or t == GOLD else W.BLUE); H += 1


def tub(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    w.part = "stone"
    n, rows = 40, 9
    for q in range(rows):
        y = -600 + 104 * q
        R = min(1020, math.sqrt(1105 ** 2 - (abs(y) + 40) ** 2))
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            w.plate(on_(a, y, R + 14 * h), W.unit(on_(a, 0, 1) + 0.22 * (h - 0.5) * UP), UP, ((A1 - A0) * R / n * 0.90, 26, 95), RUBY if y < -330 and h > 0.5 else W.BLUE)
    for k in range(34):
        a = A0 + (A1 - A0) * (k + 0.5) / 34
        w.plate(on_(a, 330, 985), UP, on_(a + math.pi / 2, 0, 1), (150, 40, (A1 - A0) * 985 / 34 * 0.92), GOLD if k % 6 == 2 else W.BLUE)
    for i, (a, y, k, t) in enumerate(((2.70, -330, 1.25, JADE), (3.02, -150, 1.2, JADE), (3.72, -390, 1.3, GOLD), (4.05, -300, 1.25, GOLD), (4.80, -200, 1.3, RUBY), (5.10, -400, 1.25, RUBY), (5.86, -360, 1.3, JADE), (6.18, -250, 1.25, JADE))):
        leg(w, on_(a, y, 770), W.unit(-on_(a, 0, 0.45) + on_(a + math.pi / 2, 0, (-1) ** (i // 2)) + Z * 0.5), k, t, i)
    leg(w, np.array([-330.0, 500.0, 620.0]), W.unit(np.array([0.7, 0, 0.35])), 1.35, RUBY, 9)


def pulp(w):
    w.part = "grape"
    for i in range(62):
        g = 2.39996 * i
        r = 200 + 620 * math.sqrt((i + 0.5) / 62)
        y = -math.sqrt(max(0, 965 ** 2 - r * r)) + 60 * (i % 3) + 12 * math.sin(5 * i)
        if np.linalg.norm([r, y]) < 600:
            continue
        R = 54 + 15 * math.sin(3.1 * i)
        ball(w, np.array([r * math.cos(g), y, r * math.sin(g)]), R, W.unit(np.array([math.sin(i), 1, math.cos(i)])), (RUBY, RUBY, JADE, RUBY, W.BLUE)[i % 5], 34, 13)
    w.part = "splash"
    for i, (a, y) in enumerate(((2.70, -350), (3.72, -410), (5.10, -420), (5.86, -380))):
        c = on_(a, y, 770)
        for k in range(12):
            g = math.tau * k / 12
            d = np.array([math.cos(g), 0, math.sin(g)])
            w.rod([c + d * 190, c + d * 235 + UP * 70, c + d * 285 + UP * 90], 34, 16, 42, RUBY, normal=np.cross(UP, d), taper=lambda t: 1.2 - 0.7 * t)
            p = c + d * 320 + UP * (130 + 30 * (k % 3))
            if 540 < np.linalg.norm(p) < 1000:
                w.plate(p, d, UP, (20, 18, 27), RUBY if k % 2 else GOLD)
    w.part = "vine"
    for i in range(8):
        a = 2.55 + 0.60 * i
        P = [on_(a + 0.04 * math.sin(2 * s), 400 - 105 * s, 930 - 10 * s) for s in np.linspace(0, 3.4, 9)]
        w.rod(P, 17, 17, 46, JADE, normal=on_(a, 0, 1))
        for q in range(1, 8, 2):
            p, v = P[q], on_(a + math.pi / 2, 0, (-1) ** (q // 2)); o = -on_(a, 0, 1)
            for b in (-0.8, 0, 0.8):
                d = W.unit(v * math.cos(b) + UP * math.sin(b))
                w.plate(p + d * 52 + o * 16, W.unit(o + d * 0.2), d, (40, 11, 76), JADE if i % 3 else GOLD)
    w.part = "fiddle"
    c = np.array([680.0, 520.0, 330.0]); o = W.unit(np.array([-0.6, -0.1, 0.7])); u = W.unit(np.array([0.5, 0.75, 0.4])); u = W.unit(u - o * (u @ o)); s = np.cross(o, u)
    for q in range(6):
        wd = (110, 128, 88, 84, 118, 96)[q]
        for j in (-1, 0, 1):
            w.plate(c + u * (-100 + 38 * q) + s * j * wd / 3, o, u, (wd / 3 * 0.92, 40, 35), GOLD)
    w.rod([c + u * 110 + o * 10, c + u * 270 + o * 10], 26, 24, 48, JADE, normal=o); w.rod([c - s * 170 + o * 40 - u * 30, c + s * 210 + o * 40 + u * 20], 13, 13, 60, W.BLUE, normal=o)
    w.part = "straw hat"
    c = np.array([330.0, -560.0, 660.0]); n = W.unit(np.array([0.2, 0.85, 0.35]))
    w.ring(c, n, 122, 76, 13, 18, GOLD); w.ring(c + n * 34, n, 62, 58, 14, 11, GOLD); w.ring(c + n * 12, n, 70, 22, 17, 12, JADE); w.ring(c + n * 64, n, 28, 52, 13, 6, GOLD)


def build(w):
    grape(w)
    tub(w)
    pulp(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "last grape", "eye", "mouth", "stalk", "stone", "foot", "trouser", "grape", "splash", "vine", "fiddle", "straw hat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Winepress", "membrane": "Nextplease", "cytoplasm": ("Drop", "clumps"), "sky": "Barrel"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
