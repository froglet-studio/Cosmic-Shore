"""A cave at the bottom of a rich man's garden, which was finished in March."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "ownbeard"
SEED = 4871
NAME = "Hermit Wanted, Must Have Own Beard"
DESCRIPTION = "The duke has got a lake, and a temple, and a ruin that he had built specially. What he has not got is a hermit. So he has put it in the newspaper. Seven years. A cave is provided. It has got shells on it, and looking glass, and a drip. The hermit will not cut his hair or his nails. He will not speak to anybody. He will be given a rug, a book, an hourglass and a skull, and he will sit where he can be seen from the path, and look as if he is thinking about death. Seven hundred pounds, all at the end. Mr Tibbs was in the button trade before. He is very good at it. On Sundays the carriages stop, and he sighs, and the ladies put their hands on their hearts. When they have gone he gets the kettle out from behind the skull. The core is Mr Tibbs. He is thinking about sausages. There are four years, two months and nine days to go, and he has got a goat that nobody knows about."
ORIGIN = {
    "maker": "a duke who had everything else",
    "today": "if there is a carriage then sigh",
    "needs": "a round grotto with its walls set in patterns of shells, stars, fans and rings with bits of looking glass between, a pointed window with a garden and a carriage and three ladies in it, false dripping stone, a niche with a skull and a kettle behind it, an hourglass, a big open book on a stand, a rug, a candle, a goat eating a newspaper, sausages on a string, marks on the wall for every week in bundles of five, and in the middle the hermit with an enormous beard and long eyebrows and one eye on the path",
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


def tibbs(w):
    """He is thinking about sausages."""
    w.part = "skin"
    def skin_(x, y, d):
        if d @ FACE > 0 and y > -0.30 and abs(x) < 0.95 and y < 0.74:
            for e in (-1, 1):
                if math.hypot(x - 0.36 * e, y - 0.20) < 0.13:
                    return None
            return W.BLUE
        return None
    coat(w, skin_, 1150, 490)
    w.part = "hair"
    for k in range(46):                                              # not cut since March
        a = math.tau * k / 46
        d0 = W.unit(UP + on_(a, 0, 0.18))
        end = -0.2 if on_(a, 0, 1) @ FACE < 0.45 else 0.74
        P = [at(1.38 + (end - 1.38) * t, a + 0.05 * math.sin(5 * t + 2 * k)) * (508 + 16 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)]
        w.rod(P, 56, 18, 58, (GOLD, W.BLUE, RUBY, W.BLUE)[k % 4], normal=on_(a, 0.3, 1), taper=lambda t: 0.45 + 0.6 * t)
    w.part = "beard"
    for k in range(27):
        x0 = -1.12 + 2.24 * k / 26
        L = 0.95 + 0.42 * math.cos(1.35 * x0)
        P = []
        for t in np.linspace(0, 1, 9):
            y = -0.26 - 0.10 * math.cos(2 * x0) + 0.30 * abs(x0) ** 1.5 - L * t
            p, n = spot(FACE, x0 * (1 - 0.35 * t) + 0.05 * math.sin(6 * t + 1.7 * k), max(-1.40, y), 512 + 70 * math.sin(math.pi * min(1, 0.15 + t)))
            P.append(p)
        w.rod(P, 62, 22, 56, GOLD if k % 2 else W.BLUE, normal=FACE - UP * 0.4, taper=lambda t: 1.05 - 0.45 * t)
    w.part = "moustache"
    for e in (-1, 1):
        for q in range(3):
            P = [spot(FACE, (0.05 + 0.62 * t) * e, -0.17 - 0.11 * q - 0.24 * t * t, 606 - 6 * q)[0] for t in np.linspace(0, 1, 6)]
            w.rod(P, 42, 22, 54, RUBY if q == 1 else GOLD, normal=FACE, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "nose"
    p, n = spot(FACE, 0, 0.0, 540)
    ball(w, p, 72, UP, RUBY, 26, 12, tall=1.2)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.20, [(72, 20, JADE), (48, 18, W.BLUE)], 508)
        p, n = spot(FACE, 0.36 * e - 0.05, 0.20 + (0.05 if e < 0 else 0), 516)     # one eye on the path
        w.plate(p, n, UP, (32, 24, 32), RUBY)
        for q in range(7):
            a, n = spot(FACE, (0.18 + 0.065 * q) * e, 0.38 + 0.05 * math.sin(2.2 * q / 6 * 1.4), 514)
            w.rod([a, a + UP * 26 + FACE * 30 + X * 16 * -e * -1, a + UP * 12 + FACE * 66 + X * 34 * -e * -1], 30, 18, 38, GOLD, normal=X, taper=lambda t: 1.15 - 0.7 * t)


def fan(w, d, r_, k, t, t2, up):
    """One shell, a fan of seven ribs."""
    s = W.unit(np.cross(up, d))
    v = np.cross(d, s)
    for q in range(7):
        g = -0.95 + 1.9 * q / 6
        o = v * math.cos(g) + s * math.sin(g)
        w.rod([d * r_ + o * 34 * k, d * (r_ - 13 * k) + o * 58 * k, d * r_ + o * 84 * k], 21 * k, 11, 30 * k, t if q % 2 else t2, normal=d, taper=lambda x: 0.45 + 0.75 * x)


def grotto(w):
    w.part = "shell"
    WIN_ = WIN
    n = 0
    for j, (la, m) in enumerate(((-0.42, 26), (-0.16, 28), (0.12, 28), (0.40, 26), (0.68, 21), (0.96, 15))):
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            d = at(la, a)
            if d @ Z > 0.80 or d @ WIN_ > 0.90:
                continue
            up = W.unit(UP - d * (UP @ d))
            s = np.cross(up, d)
            n += 1
            if j % 2 == 0:
                fan(w, d, 1090, 1.45, (RUBY, GOLD, JADE)[(i + j // 2) % 3], W.BLUE, up if i % 2 else -up)
            else:
                for q in range(8):                                   # a star, with looking glass in it
                    g = math.tau * q / 8
                    o = s * math.cos(g) + up * math.sin(g)
                    w.rod([d * 1090 + o * 34, d * 1090 + o * 94], 24, 11, 58, (JADE, RUBY, GOLD)[(i + j // 2) % 3], normal=d, taper=lambda x: 1.2 - 0.8 * x)
                w.plate(d * 1086, d, up, (42, 14, 42), W.BLUE)
    w.part = "plaster"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=92, wide=92, hole=lambda d: d @ WIN > 0.915)
    w.part = "drip"                                                  # it has got a drip
    for i in range(13):
        a = math.tau * i / 13 + 0.2
        c = on_(a, 870, 420)
        L = 120 + 90 * abs(math.sin(2.3 * i))
        w.rod([c, c - UP * L * 0.5, c - UP * L], 44, 44, 60, W.BLUE if i % 3 else JADE, normal=X, taper=lambda t: 1.2 - 1.0 * t)


WIN = W.unit(np.array([0.86, 0.12, -0.12]))


def path(w):
    a = W.unit(np.cross(UP, WIN))
    b = np.cross(WIN, a)
    w.part = "window"                                                # where he can be seen from the path
    P = [WIN * 1040 + a * x + b * y for x, y in ((-330, -330), (-330, -120), (-330, 80), (-250, 250), (-120, 370), (0, 440), (120, 370), (250, 250), (330, 80), (330, -120), (330, -330))]
    w.rod(P, 56, 52, 78, JADE, normal=WIN)
    w.rod([P[0], P[-1]], 56, 52, 78, RUBY, normal=WIN)
    w.part = "carriage"
    c = WIN * 1090 - a * 110 - b * 90
    for e in (-1, 1):
        w.ring(c + a * 92 * e - b * 96, WIN, 58, 12, 12, 14, RUBY)
        for q in range(4):
            g = math.tau * q / 8
            o = a * math.cos(g) + b * math.sin(g)
            w.rod([c + a * 92 * e - b * 96 - o * 46, c + a * 92 * e - b * 96 + o * 46], 6, 6, 40, W.BLUE, normal=WIN)
    for i in (-1, 0, 1):
        for q in (0, 1):
            w.plate(c + a * 68 * i + b * (-10 + 62 * q), WIN, b, (62, 16, 57), JADE if q == 0 or i else W.BLUE)
    w.part = "lady"                                                  # hands on their hearts
    for i in range(3):
        c = WIN * 1000 + a * (100 + 84 * i) - b * 270
        person(w, c, b, -WIN, (RUBY, JADE, GOLD)[i], k=1.8, arms=((0.5, 0.1), (0.5, 0.1)))
        for q, R in enumerate((44, 36, 28)):
            w.ring(c + b * (14 + 34 * q), b, R * 1.2, 30, 9, 11, (RUBY, JADE, GOLD)[i])
        w.ring(c + b * 172, b, 34, 9, 24, 10, W.BLUE)


def props(w):
    w.part = "skull"
    p, f, u, s = loose(np.array([-660.0, -160.0, 480.0]), UP, W.unit(np.array([0.75, 0, 0.35])))
    ball(w, p(0, 60), 62, u, W.BLUE, 24, 10, skip=lambda o: o @ f > 0.5 and abs(abs(o @ s) - 0.36) < 0.22 and abs(o @ u) < 0.30)
    for e in (-1, 1):
        w.ring(p(50, 62, 24 * e), f, 18, 10, 9, 9, GOLD)
    for q in range(5):
        w.plate(p(48, 4, 14 * (q - 2)), f, u, (12, 14, 24), W.BLUE if q % 2 else GOLD)
    for x in (-1, 0, 1):
        w.plate(p(0, -26, 74 * x), u, f, (150, 22, 70), RUBY)
    w.part = "kettle"                                                # behind the skull
    c = p(-70, 26, 118)
    for y, R in ((0, 40), (24, 48), (48, 40)):
        w.ring(c + u * y, u, R, 23, 10, 11, JADE)
    w.rod([c + u * 24 + s * 44, c + u * 44 + s * 74, c + u * 70 + s * 88], 15, 15, 26, JADE, normal=f)
    w.rod([c + u * 58 - s * 36, c + u * 104, c + u * 58 + s * 36], 9, 9, 32, GOLD, normal=f)
    w.part = "glass"
    c = np.array([-420.0, -560.0, 660.0])
    for y, R in ((-86, 52), (-60, 44), (-34, 26), (0, 10), (34, 26), (60, 44), (86, 52)):
        w.ring(c + UP * y, UP, R, 24, 9, max(6, int(math.tau * R / 26)), GOLD if abs(y) == 86 else W.BLUE)
    for k in range(3):
        o = on_(math.tau * k / 3, 0, 62)
        w.rod([c + o - UP * 92, c + o + UP * 92], 11, 11, 60, RUBY, normal=o)
    w.part = "book"
    p, f, u, s = loose(np.array([400.0, -560.0, 660.0]), W.unit(np.array([-0.45, 0.75, 0.2])), W.unit(np.array([0.3, 0.5, -0.8])))
    for e in (-1, 1):
        w.plate(p(0, 8, 68 * e), W.unit(u + s * 0.22 * e), f, (124, 12, 168), W.BLUE)
        for q in range(6):
            w.plate(p(56 - 22 * q, 22 + 8, 68 * e), W.unit(u + s * 0.22 * e), s, (7, 6, 88), RUBY)
    w.rod([p(0, -14), p(0, -120)], 30, 30, 54, GOLD, normal=f)
    w.part = "goat"                                                  # that nobody knows about
    p, f, u, s = loose(np.array([60.0, -790.0, 610.0]), W.unit(np.array([0, 0.95, 0.25])), W.unit(np.array([-0.95, 0, 0.3])))
    limb(w, [p(-70, 84), p(0, 88), p(52, 92)], 36, W.BLUE, 27)
    limb(w, [p(56, 100), p(84, 142)], 20, W.BLUE, 22)
    ball(w, p(100, 158), 27, u, W.BLUE, 17, 8)
    w.rod([p(120, 150), p(142, 140)], 24, 22, 22, JADE, normal=u)
    for e in (-1, 1):
        w.rod([p(94, 184, 10 * e), p(76, 220, 14 * e), p(44, 230, 20 * e)], 11, 11, 26, GOLD, normal=s, taper=lambda t: 1.2 - 0.7 * t)
        for x in (-54, 42):
            limb(w, [p(x, 56, 18 * e), p(x + 4, 0, 18 * e)], 9, W.BLUE, 26)
    w.rod([p(116, 130), p(118, 96)], 13, 9, 26, JADE, normal=s)
    w.plate(p(182, 126), W.unit(f + u * 0.5), s, (84, 7, 110), GOLD)
    w.part = "sausage"
    P = [np.array([-300.0 + 60 * i, 640 - 46 * math.sin(math.pi * i / 8), 560.0 + 0 * i]) for i in range(9)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        g = W.unit(b - a)
        w.rod([a + g * 5, a + g * 28, b - g * 5], 24, 24, 24, RUBY, normal=UP, taper=lambda t: 0.7 + 0.5 * math.sin(math.pi * t))
    w.part = "tally"                                                 # in bundles of five
    for j in range(4):
        for i in range(7):
            d = at(-0.62 - 0.075 * j, 3.30 + 0.17 * i)
            up = W.unit(UP - d * (UP @ d))
            s = np.cross(up, d)
            for q in range(4):
                w.plate(d * 1105 + s * 17 * (q - 1.5), d, up, (7, 10, 50), GOLD)
            w.plate(d * 1096, d, W.unit(s + up * 0.5), (7, 8, 84), GOLD)


def build(w):
    tibbs(w)
    props(w)
    path(w)
    grotto(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "hair", "beard", "moustache", "nose", "eye", "shell", "plaster", "drip", "window", "carriage", "lady", "skull", "kettle", "glass", "book", "goat", "sausage", "tally")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Cavehunt", "cytoplasm": ("Barrowload", "rays"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
