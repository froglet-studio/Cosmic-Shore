"""The sleeping car of a night train, going round a long bend."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "lyingonsomebodyscoat"
SEED = 5126
NAME = "Excuse Me, I Think That Is My Foot"
DESCRIPTION = "There are six to a side, in threes, and there is a curtain, and you have to undress lying down. Everybody has said good night. Nobody has gone to sleep. There is a man with a suitcase full of cheese. There is a lady with a bird in a cage with a cloth over it, and it is not asleep either, and it knows two words. There is a soldier who has got the top one, and his feet stick out as far as the lamp, and people have been hanging things on them. And it goes, and it goes, over all the joins, and it says the same thing over and over, and if you listen to it then it says your name. It is on a bridge now. You can tell, because the noise has dropped away and there is only air. When it goes round the bend everything leans. All the coats lean, and all the boots go across the floor together, like somebody dancing. The core is the snorer. He was asleep before they had gone past the signal box. It started off small. He has got the whole carriage breathing in time with him now, and nobody has noticed, and one by one they have all gone off. The guard has put his lamp down. He is only going to sit for a minute."
ORIGIN = {
    "maker": "two hundred people who will never see each other again",
    "today": "if it is your stop then you have already missed it",
    "needs": "the inside of a long railway sleeping car bent into a circle, three layers of bunks round the walls with striped mattresses and lumpy sleepers under blankets, curtains half drawn on brass rails, feet sticking out with socks and hats hung on them, little ladders, round lamps, luggage nets full of suitcases, coats all leaning the same way on their hooks, a birdcage with a cloth on it swinging, boots sliding along the floor, windows with the moon in them and the iron arches of a bridge outside, a guard asleep on a stool with a lamp, a cheese, and in the middle a huge round sleeping face with a moustache that blows up, a nightcap with a bobble and big round letters coming out of his mouth",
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


def snorer(w):
    """He has got the whole carriage breathing in time with him now."""
    w.part = "snorer"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.56 * e, y + 0.14) < 0.15 for e in (-1, 1)):
                return RUBY
        if d[1] > 0.52 + 0.10 * d[0] - (0.5 if d @ FACE < 0 else 0):
            return JADE if int((d[1] * 9 + 0.9 * d[0]) + 20) % 2 else W.BLUE
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "shut eye"
    for e in (-1, 1):
        w.rod([spot(FACE, 0.32 * e + 0.17 * math.cos(g), 0.16 - 0.09 * math.sin(g), 522)[0] for g in np.linspace(0, math.pi, 10)], 32, 28, 34, JADE, normal=FACE)
        w.rod([spot(FACE, 0.32 * e + 0.17 * (t - 0.5) * 2, 0.36 + 0.03 * math.sin(math.pi * t), 526)[0] for t in np.linspace(0, 1, 6)], 38, 34, 38, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.02, 528)[0], 62, UP, RUBY, 28, 17)
    w.part = "moustache"                                             # it blows up
    for e in (-1, 1):
        for j in range(6):
            b = spot(FACE, (0.06 + 0.075 * j) * e, -0.23 + 0.012 * j, 530)[0]; w.rod([b, b + FACE * 40 + UP * (6 + 4 * j) + X * e * (10 + 6 * j), b + FACE * 62 + UP * (40 + 10 * j) + X * e * (24 + 12 * j)], 24, 20, 40, GOLD, normal=X)
    w.part = "mouth"
    p, m = spot(FACE, 0.0, -0.46, 514); w.ring(p, m, 84, 30, 30, 18, RUBY); w.ring(p, m, 44, 24, 30, 11, JADE)
    w.part = "nightcap"
    ax = W.unit(UP * 0.92 + X * 0.38); P = [ax * (520 + 90 * t) + X * (170 * t + 130 * t * t) - UP * 190 * t ** 3 * 1.4 for t in np.linspace(0, 1, 9)]
    for q in range(8):
        a, b = P[q], P[q + 1]; w.ring((a + b) / 2, W.unit(b - a), 150 - 17 * q, np.linalg.norm(b - a) * 0.92, 20, 20 - 2 * q, JADE if q % 2 else W.BLUE)
    ball(w, P[-1] + X * 34 - UP * 30, 50, UP, RUBY, 24, 14)
    w.part = "snore"
    for j, (x, y, k) in enumerate(((-0.16, -0.50, 0.6), (-0.42, -0.42, 0.85), (-0.72, -0.20, 1.15), (-0.98, 0.12, 1.5))):
        c = np.array([x * 520, y * 520, 640.0 - 40 * j]); L = 62 * k; t = (RUBY, JADE, GOLD, RUBY)[j]; u = W.unit(UP - X * 0.15); s = -np.cross(u, Z) * -1
        for e in (-1, 1):
            w.plate(c + u * L * e, Z, X, (22 * k, 20, L * 1.8), t)
        w.plate(c, Z, W.unit(u * L * 1.8 - X * L * 1.6), (21 * k, 20, L * 2.0), t)


LEAN = 0.24


def carriage(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    N = 12
    for lv, y in enumerate((-470, -190, 90)):
        for k in range(N):
            a = A0 + (A1 - A0) * (k + 0.5) / N; da = (A1 - A0) / N
            R = 850; o = -on_(a, 0, 1)
            w.part = "bunk"
            for j in range(4):
                b = a + da * (j - 1.5) / 4 * 0.94; w.plate(on_(b, y, R), UP, on_(b + math.pi / 2, 0, 1), (150, 22, da * R * 0.215), GOLD if j in (0, 3) else W.BLUE); w.plate(on_(b, y + 24, R + 4), UP, on_(b + math.pi / 2, 0, 1), (134, 24, da * R * 0.215), W.BLUE)
            h = math.sin(12.9898 * (k + 13 * lv)) * 43758.5453; h -= math.floor(h); flip = 1 if h > 0.5 else -1
            t = (RUBY, JADE, GOLD, RUBY, JADE)[(k * 2 + lv) % 5]
            w.part = "somebody under a blanket"
            for j in range(5):
                b = a + flip * da * (-0.30 + 0.14 * j); w.plate(on_(b, y + 62 + 14 * math.sin(math.pi * (0.2 + 0.18 * j)), R + 4), W.unit(UP + o * 0.3), on_(b + math.pi / 2, 0, 1), (104, 54 + 16 * math.sin(math.pi * (0.2 + 0.18 * j)), da * R * 0.13), t if j % 2 == 0 else W.BLUE)
            ball(w, on_(a - flip * da * 0.39, y + 70, R), 31, UP, W.BLUE if t != W.BLUE else GOLD, 18, 11)
            if (k + lv) % 3 == 0:
                w.part = "feet sticking out"
                for e in (-1, 1):
                    f = on_(a + flip * da * 0.36, y + 52, R) + o * 86 + on_(a + math.pi / 2, 0, 1) * 17 * e; w.plate(f, UP, o, (22, 22, 60), W.BLUE); w.plate(f + o * 36 + UP * 16, o, UP, (22, 17, 52), t)
            if (k + 2 * lv) % 4 == 1:
                w.part = "curtain"
                for j in range(5):
                    b = a + da * (-0.44 + 0.055 * j); w.plate(on_(b, y + 128, R - 92 + 12 * (-1) ** j), W.unit(-on_(b, 0, 1) + on_(b + math.pi / 2, 0, 1) * 0.6 * (-1) ** j), W.unit(UP + on_(b + math.pi / 2, 0, 1) * LEAN), (26, 9, 200), RUBY if t != RUBY else JADE)
    w.part = "carriage wall"
    for k in range(N * 2):
        a = A0 + (A1 - A0) * (k + 0.5) / (N * 2)
        for q, y in enumerate((-590, -330, -50, 230, 440)):
            if k % 2 == 0 and q in (1, 2, 3):
                continue                                             # the windows
            r_ = min(985, math.sqrt(1110 ** 2 - (abs(y) + 90) ** 2)); w.plate(on_(a, y, r_), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (250 if q < 4 else 150, 14, (A1 - A0) * r_ / (N * 2) * 0.93), JADE if q == 0 or (k + q) % 9 == 0 else W.BLUE)
    w.part = "post"
    for k in range(N + 1):
        a = A0 + (A1 - A0) * k / N; w.rod([on_(a, y, 784) for y in (-560, -400, -240, -80, 80, 240)], 20, 20, 150, GOLD, normal=on_(a, 0, 1))
    w.part = "luggage net"
    for q in range(3):
        w.rod([on_(a, 300 + 22 * q, 850 - 60 * q) for a in np.linspace(A0, A1, 50)], 12, 12, 90, GOLD, normal=UP)
    w.part = "suitcase"
    for k in range(20):
        if k % 5 == 4:
            continue
        h = math.sin(12.9898 * k + 4) * 43758.5453; h -= math.floor(h); a = A0 + (A1 - A0) * (k + 0.5) / 20; c = on_(a, 384 + 20 * h, 815); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        t = (RUBY, W.BLUE, JADE, GOLD, W.BLUE)[(k * 3) % 5]; w.plate(c, o, s, (78 + 40 * h, 84, 150 + 30 * h), t); w.plate(c + o * 48, o, UP, (15, 9, 80 + 40 * h), W.BLUE if t != W.BLUE else RUBY); w.plate(c + UP * (52 + 20 * h), o, s, (13, 17, 44), GOLD)
    w.part = "roof"
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        if math.sin(a) > 0.86:
            continue
        w.rod([on_(a, 520 + 330 * math.sin(t), 880 * math.cos(t) * 1.0) for t in np.linspace(0.0, 1.05, 8)], 40, 28, 92, W.BLUE if i % 4 else GOLD, normal=on_(a + math.pi / 2, 0, 1))


def aisle(w):
    w.part = "coat"                                                  # everything leans
    for i, a in enumerate((2.50, 2.66, 3.9, 4.06, 5.2, 5.36, 6.64, 6.78)):
        s = on_(a + math.pi / 2, 0, 1); o = -on_(a, 0, 1); c = on_(a, 250, 730); d = W.unit(-UP + s * LEAN * 1.6)
        for j in range(3):
            w.plate(c + d * (40 + 66 * j), o, d, (56 + 14 * j, 20, 63), (JADE, RUBY, GOLD)[i % 3])
        w.rod([c + d * 30 - s * 30, c + d * 130 - s * 44], 20, 15, 50, (JADE, RUBY, GOLD)[i % 3], normal=o)
    w.part = "boot"
    for i in range(13):
        a = math.pi / 2 - 0.52 + 0.088 * i; c = on_(a, -760 + 12 * math.sin(2.6 * i), 600); f = W.unit(on_(a + math.pi / 2, 0, 1) + on_(a, 0, 0.5) * (-1) ** i)
        t = (JADE, JADE, RUBY, RUBY, GOLD, GOLD)[i % 6]; w.plate(c + f * 14, UP, f, (36, 28, 74), t); w.plate(c - f * 10 + UP * 40, f, UP, (34, 34, 48), t)
    w.part = "birdcage"
    c = np.array([-400.0, 520.0, 560.0]); d = W.unit(UP + X * LEAN * 1.4); u = W.unit(np.cross(d, Z)); v = np.cross(d, u)
    for j in range(10):
        g = math.tau * j / 10; q = u * math.cos(g) + v * math.sin(g); w.rod([c + q * 78 - d * 70, c + q * 82 + d * 20, c + q * 56 + d * 80, c + d * 104], 7, 7, 56, GOLD, normal=np.cross(d, q))
    w.ring(c - d * 74, d, 78, 13, 13, 16, GOLD); w.rod([c + d * 110, c + d * 240], 8, 8, 60, GOLD, normal=Z)
    w.rod([c - d * 30, c + d * 20], 40, 38, 28, JADE, normal=Z); w.plate(c + d * 24 + Z * 26, Z, d, (14, 15, 15), RUBY)
    w.part = "guard, only for a minute"
    c = np.array([430.0, -760.0, 560.0]); f = W.unit(np.array([-0.3, 0, 1.0])); person(w, c, W.unit(UP - X * 0.18), f, RUBY, legs=W.BLUE, k=1.45, arms=((0.4, 0.3), (0.4, 0.3))); h = c + UP * 220 - X * 40; w.ring(h, UP, 36, 24, 13, 10, JADE); w.plate(h + f * 44 - UP * 10, UP, X, (30, 8, 56), GOLD)
    w.part = "lamp"
    b = c - X * 130 - UP * 10; w.ring(b, UP, 26, 52, 10, 8, GOLD); w.plate(b, Z, UP, (22, 22, 36), GOLD); w.rod([b - X * 22 + UP * 34, b + UP * 70, b + X * 22 + UP * 34], 8, 8, 34, W.BLUE, normal=Z)
    w.part = "cheese"
    c = np.array([-330.0, -770.0, 590.0]); w.ring(c, UP, 56, 54, 50, 13, GOLD); w.plate(c + UP * 34, UP, X, (30, 9, 30), RUBY)
    w.part = "bridge outside"
    for k in range(11):
        a = math.pi / 2 + 0.80 + (math.tau - 1.6) * (k + 0.5) / 11
        w.rod([on_(a + 0.20 * (t - 0.5) * 2, -860 + 130 * math.sin(math.pi * t), 660) for t in np.linspace(0, 1, 7)], 24, 20, 50, W.BLUE, normal=on_(a, 0, 1)); w.rod([on_(a, -730, 660), on_(a, -580, 800)], 17, 17, 70, W.BLUE, normal=on_(a + 1.57, 0, 1))


def build(w):
    snorer(w)
    aisle(w)
    carriage(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "snorer", "shut eye", "nose", "moustache", "mouth", "nightcap", "snore", "bunk", "somebody under a blanket", "feet sticking out", "curtain", "carriage wall", "post", "luggage net", "suitcase", "roof", "coat", "boot", "birdcage", "guard, only for a minute", "lamp", "cheese", "bridge outside")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Countingsheep", "membrane": "Hauntedhouse", "cytoplasm": ("Fare", "streams"), "sky": "Longviaduct"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
