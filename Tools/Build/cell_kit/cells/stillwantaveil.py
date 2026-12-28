"""A lace maker's pillow by a window, with four hundred bobbins on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "stillwantaveil"
SEED = 5114
NAME = "They Are Still Going to Want a Veil"
DESCRIPTION = "She crosses two, and she twists two, and she puts in a pin. That is all that there is to it. Then you do it again, for about a year. Every one of the bobbins has got a thread of its own, and every one has beads on the bottom, to keep it from rolling over and telling the others. They have names cut into them. They are for people who were born, and people who went to sea, and there is one for a man that they hanged, and it is the nicest one. It is a veil. It has got ferns in it, and it has got swans, and there is a bee that was not in the pattern. She puts one in everything. It gets longer by the width of a thumb every day. The wedding was on Saturday. Nobody has liked to come up and say. She knows. She heard the bells. She says that they are going to have daughters. The core is the pillow. It is stuffed with straw, as hard as a loaf, and it has had nine thousand pins in it this month, and it does not mind. It likes the clicking. It thinks that it is being told something."
ORIGIN = {
    "maker": "one thumb's width in a day",
    "today": "if you cross two and twist two then you only have to remember the pin",
    "needs": "a great round hard pillow in the middle stuck all over with pins with coloured heads, a wide strip of lace flowing up off it and away over the top with a pattern of swans and fern leaves and holes, hundreds of threads fanning down from the pins, each with a thin turned wooden bobbin on its end with a ring of coloured beads at the bottom, bobbins laid in rows, a glass ball full of water with a candle behind it, a pair of scissors like a stork, a pattern pricked on card, a cat's paw reaching for one bobbin, a window, a bee",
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


def pillow(w):
    """It thinks that it is being told something."""
    w.part = "pillow"
    def skin_(x, y, d):
        a = math.atan2(d[2], d[0])
        if d[1] > 0.86 or d[1] < -0.86:
            return RUBY
        return JADE if (int((a + 4) * 5.1) + int((d[1] + 1) * 5)) % 5 == 0 else W.BLUE
    coat(w, skin_, 1100, 490)
    w.part = "pin"
    N = 210
    for i in range(N):
        y = 0.80 - 1.45 * (i + 0.5) / N
        g = 2.39996 * i; r = math.sqrt(1 - y * y); d = np.array([r * math.cos(g), y, r * math.sin(g)])
        L = 40 + 16 * (i % 3)
        w.plate(d * (512 + L / 2), np.cross(d, UP), d, (6, 6, L), W.BLUE); w.plate(d * (520 + L), d, UP, (21, 17, 21), (GOLD, RUBY, GOLD, JADE)[i % 4])


SWAN = ["..........##....",".........#..#...",".........#......","..........#.....","...........#....","..####....##....",".##########.....",".###########....","..#########.....","...######......."]
FERN = [".......#........","......###.......",".....#.#.#......","....#..#..#.....","...#.#.#.#.#....","..#.#..#..#.#...","..#...##...#....","......#.........",".....#..........","....#..........."]
BEE = ["................","................","......#..#......",".......##.......","...###.##.###...","..####.##.####..","...###.##.###...",".......##.......",".......##.......","................"]


def lace(w):
    """There is a bee that was not in the pattern."""
    U = 62.0
    for S in range(3):
        a0 = math.pi * 1.5 + (S - 1) * 1.62
        for i in range(-10, 11):
            for j in range(22):
                t = j / 21
                # off the shoulder, up, and over towards the way in
                y = -330 + 62 * j
                rr = 720 + 150 * math.sin(math.pi * min(1, t * 0.9)) + 26 * math.sin(0.55 * i + S)
                if y > 560:
                    k = (y - 560) / 480; y = 560 + 330 * math.sin(k * 1.3); rr = rr * (1 - 0.62 * k)
                a = a0 + i * 0.076
                p = on_(a, y, rr)
                if not 560 < np.linalg.norm(p) < 1080:
                    continue
                pic = (SWAN, FERN)[(j // 11 + S) % 2] if not (S == 1 and j // 11 == 0) else BEE
                ii, jj = i + 8, 10 - (j % 11)
                on = 0 <= ii < 16 and 0 <= jj < 10 and pic[jj][ii] == "#"
                o = W.unit(-p * np.array([1, 0.3, 1])); s = on_(a + math.pi / 2, 0, 1); u = W.unit(np.cross(s, o))
                if on:
                    w.part = "swans and ferns"
                    w.plate(p, o, u, (rr * 0.076 * 0.9, 18, 56), (GOLD, JADE)[(j // 11 + S) % 2] if pic is not BEE else RUBY)
                elif abs(i) == 10:
                    w.part = "scallop"
                    w.ring(p, o, 25, 14, 11, 8, RUBY if j % 2 else W.BLUE)
                else:
                    w.part = "net"
                    d = W.unit(s * (1 if (i + j) % 2 else -1) + u)
                    w.plate(p, o, d, (8, 7, 78), W.BLUE)


def bobbins(w):
    n = 132
    for i in range(n):
        a = math.tau * i / n
        if abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.16:
            continue
        row = i % 3
        top = on_(a, -330 - 20 * row, 500)
        R = (640, 740, 840)[row] ; Y = (-560, -520, -450)[row] - 26 * math.sin(3 * a)
        end = on_(a, Y, R)
        d = W.unit(end - top)
        w.part = "thread"
        w.rod([top + d * 40, end - d * 70], 5, 5, 74, W.BLUE, normal=UP)
        w.part = "bobbin"
        t = (GOLD, JADE, GOLD, RUBY, GOLD, W.BLUE)[(i // 3) % 6]
        dn = W.unit(d - UP * 0.7); o = np.cross(dn, on_(a + math.pi / 2, 0, 1))
        for q, (wd, L) in enumerate(((24, 20), (13, 30), (21, 60), (16, 34))):
            c = end + dn * (-46 + (0, 27, 74, 124)[q]); w.plate(c, o, dn, (wd, wd * 0.9, L), t)
        w.part = "beads"
        c = end + dn * 168
        for q in range(5):
            g = math.tau * q / 5; w.plate(c + (dn * math.cos(g) + on_(a + math.pi / 2, 0, 1) * math.sin(g)) * 22, o, dn, (15, 15, 15), (RUBY, JADE, GOLD)[(q + i) % 3])


def table(w):
    w.part = "glass ball"
    c = np.array([-600.0, 430.0, 560.0])
    ball(w, c, 92, UP, JADE, 24, 9, skip=lambda d: (int((d[1] + 1) * 7) + int((math.atan2(d[2], d[0]) + 4) * 4)) % 3 == 0)
    for q in range(3):
        w.ring(c - UP * (112 + 24 * q), UP, 26 + 12 * q, 20, 14, 8, GOLD)
    w.part = "candle"
    b = c + np.array([-90.0, -140.0, -130.0]); w.rod([b, b + UP * 150], 32, 32, 48, W.BLUE, normal=Z); w.plate(b + UP * 190, Z, UP, (28, 26, 60), GOLD)
    w.part = "stork scissors"
    c = np.array([560.0, 470.0, 560.0]); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for e in (-1, 1):
        w.rod([c, c + u * 90 + s * 13 * e, c + u * 220 + s * 26 * e], 24, 13, 58, W.BLUE, normal=o, taper=lambda t: 1.3 - 0.9 * t); w.ring(c - u * 124 + s * 46 * e, o, 40, 15, 14, 12, GOLD); w.rod([c, c - u * 84 + s * 28 * e], 16, 15, 40, GOLD, normal=o)
    w.ring(c + o * 14, o, 11, 13, 10, 6, RUBY)
    w.part = "cat paw"                                               # reaching for just one
    P = [np.array([640.0, -900.0 + 0, 330.0]), np.array([600.0, -790.0, 480.0]), np.array([520.0, -690.0, 590.0]), np.array([430.0, -640.0, 650.0])]
    w.rod([p for p in P if np.linalg.norm(p) < 1090], 92, 84, 48, RUBY, normal=X); ball(w, np.array([400.0, -640.0, 670.0]), 62, UP, RUBY, 26, 16)
    for j in (-1, 0, 1):
        ball(w, np.array([358.0 + 14 * abs(j), -640.0 + 40 * j, 700.0]), 27, UP, W.BLUE, 16, 12)
    w.part = "window"
    for e in (-1, 1):
        c = np.array([760.0 * e, 380.0, -440.0]) if False else on_(math.pi / 2 + e * 0.98, 60, 935)
        o = -on_(math.pi / 2 + e * 0.98, 0, 1); s = np.cross(UP, o)
        for q in range(-1, 2):
            w.plate(c + s * 96 * q, o, UP, (20, 26, 560), GOLD if q else W.BLUE)
        for q in range(-2, 3):
            w.plate(c + UP * 138 * q, o, s, (20, 24, 200), GOLD if abs(q) == 2 else W.BLUE)
    w.part = "bee"
    c = np.array([200.0, 700.0, 640.0])
    for q in range(4):
        w.ring(c + X * 22 * q, X, (14, 26, 28, 18)[q], 20, 15, 8, GOLD if q % 2 == 0 else RUBY)
    for e in (-1, 1):
        w.plate(c + X * 26 + UP * 52 + Z * 34 * e, W.unit(X * 0.4 + Z * e), W.unit(UP + Z * e * 0.8), (34, 6, 66), W.BLUE)


def build(w):
    pillow(w)
    table(w)
    bobbins(w)
    lace(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pillow", "pin", "swans and ferns", "scallop", "net", "thread", "bobbin", "beads", "glass ball", "candle", "stork scissors", "cat paw", "window", "bee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Weddingday", "cytoplasm": ("Ballgown", "clumps"), "sky": "Seaside"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
