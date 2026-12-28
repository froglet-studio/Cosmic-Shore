"""A cave of ice under a mountain, in September 1962, with one tent in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "thinksitisaugust"
SEED = 5162
NAME = "He Thinks That It Is the Twentieth of August"
DESCRIPTION = "He was twenty-three, and he was supposed to be looking at a glacier. He thought that he would stay for a fortnight. Then he had a better idea. He gave his watch to a friend, at the top of the hole, and he said, do not tell me what time it is, whatever I say. And he went down, and they pulled up the ladder. He had a tent, and a camp bed, and a little lamp, and a telephone with a wire that went all the way up. When he woke up he rang them and said good morning. They never said a word about it. They wrote down the time and it was ten o'clock at night. It was just below freezing and it dripped. His feet were always wet. He read a book, and he had one record, and he thought about things, and he talked to a spider. When he wanted to know how long two minutes was, he counted up to a hundred and twenty, out loud, and it took him five. Then one day they rang him up, and they said that it was finished. He said, it cannot be, it is only the twentieth of August. He had been saving up his cheese. It was the fourteenth of September. He had lost twenty-five days, and nobody could tell him where they were. He had gone to bed and got up quite properly the whole time, once every day, and he had never known. The core is his tent. The light is on. He has just said good morning."
ORIGIN = {
    "maker": "a friend who was very good at not saying",
    "today": "if nobody tells you then it goes on being today",
    "needs": "a round cave of blue ice with great cracks and hanging blocks and frozen waterfalls, rows of scratches on the wall where he counted the days, a wire going up through a hole in the roof with a ladder that stops half way, a telephone on a box, a record player with one record, wet boots and socks on a line, a stack of cheeses and tins, books, a spider in a jam jar, one very small lamp, and in the middle a big round tent with ropes and pegs, seams, a door that is unzipped, and somebody in a woolly hat looking out of it",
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



FL = -640.0


def tent(w):
    """He has just said good morning."""
    n = FACE
    def door(d):
        x, y = d @ W.unit(np.cross(UP, n)), d[1]
        return d @ n > 0 and y < 0.52 and abs(x) < 0.36 * math.cos(max(-1.57, min(1.57, (y + 0.36) / 0.88 * 1.5))) and y > -0.62
    w.part = "tent"
    rows = 24
    for i in range(rows):
        la = -1.5 + 3.0 * (i + 0.5) / rows; m = max(6, int(math.tau * 500 * math.cos(la) / 62))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m; d = at(la, a)
            if door(d):
                continue
            g = a / math.tau * 12; w.plate(d * 500, d, np.cross(UP, d), (58, 13, math.tau * 500 * math.cos(la) / m * 0.94), GOLD if int(g) % 2 else W.BLUE)
    w.part = "tent pole"
    for k in range(12):
        a = math.tau * k / 12
        if abs(((a - math.pi / 2 + math.pi) % math.tau) - math.pi) < 0.1:
            lo = 0.56
        else:
            lo = -1.0
        w.rod([at(y, a) * 520 for y in np.linspace(lo, 1.40, 14 if lo < 0 else 6)], 24, 20, 56, RUBY, normal=lambda p: W.unit(p))
    w.ring(UP * 530, UP, 56, 40, 24, 13, RUBY); ball(w, UP * 586, 30, UP, RUBY, 17, 12)
    w.part = "zip"
    s = W.unit(np.cross(UP, n))
    for e in (-1, 1):
        P = []
        for t in np.linspace(0, 1, 16):
            y = 0.52 - 1.10 * t; x = 0.385 * math.cos(max(-1.57, min(1.57, (y + 0.36) / 0.88 * 1.5))) * e; d = np.array([0, y, 0]) + s * x; d = d + n * math.sqrt(max(0.05, 1 - float(d @ d))); P.append(W.unit(d) * 520)
        w.rod(P, 26, 22, 34, JADE, normal=lambda p: W.unit(p))
    w.part = "inside of the tent"
    for d in W.fibonacci(760):
        if door(d) or (d @ n > 0.70 and door(W.unit(d + UP * 0.02))):
            w.plate(d * 452, d, np.cross(UP, d), (46, 9, 52), W.BLUE)
    w.part = "somebody in a woolly hat"
    c = n * 505 - UP * 60; ball(w, c, 82, UP, GOLD, 30, 13)
    for j in range(4):
        w.ring(c + UP * (52 + 27 * j), UP, (86, 78, 60, 34)[j], 28, 17, (18, 16, 13, 8)[j], RUBY if j % 2 == 0 else JADE)
    ball(w, c + UP * 166, 26, UP, W.BLUE, 17, 11)
    for e in (-1, 1):
        w.ring(c + X * 30 * e + n * 84 + UP * 14, n, 14, 11, 14, 8, W.BLUE); w.plate(c + X * 30 * e + n * 88 + UP * 10, n, UP, (11, 9, 13), RUBY)
        w.rod([c + X * 78 * e - UP * 70, c + X * 120 * e - UP * 120 + n * 30, c + X * 104 * e - UP * 150 + n * 80], 40, 40, 44, JADE, normal=UP)
    w.rod([c + X * 26 * t + n * 90 - UP * (30 + 8 * (1 - t * t)) for t in np.linspace(-1, 1, 5)], 9, 10, 14, RUBY, normal=n)
    w.part = "rope and peg"
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        if 0.9 < a < 2.3:
            continue
        w.rod([on_(a, 270 - 900 * t, 460 + 290 * t) for t in np.linspace(0.04, 0.98, 14)], 10, 10, 66, JADE, normal=UP); w.rod([on_(a, FL + 4, 752), on_(a, FL + 52, 770)], 17, 17, 46, RUBY, normal=on_(a, 0, 1))


def ice(w):
    r = np.random.default_rng(31); fac = np.array(list(W.fibonacci(74))) + r.normal(0, 0.07, (74, 3)); fac /= np.linalg.norm(fac, axis=1)[:, None]
    w.part = "ice"
    for d in W.fibonacci(1750):
        if d @ Z > 0.76 or d[1] < -0.60 or d[1] > 0.955:
            continue
        q = fac @ d; i = int(np.argmax(q)); f = fac[i]; R = 960 / max(0.86, float(f @ d)); e = np.sort(q)[-1] - np.sort(q)[-2]
        if e < 0.012:
            continue                                                 # a crack
        w.plate(d * min(R, 1090), f, np.cross(f, UP) if abs(f[1]) < 0.9 else X, (76, 20, 84), W.BLUE if i % 5 else JADE)
    w.part = "frozen waterfall"
    for a0 in (-0.55, math.pi + 0.75, -1.45):
        for k in range(9):
            a = a0 + 0.055 * (k - 4); top = 420 - 24 * abs(k - 4); L = 620 + 170 * math.sin(2.7 * k); w.rod([on_(a, top - L * t, 890 - 26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], 40, 36, 78, JADE if k % 2 else W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.15 - 0.6 * t)
    w.part = "icicle"
    for k in range(40):
        a = 2.39996 * k; R = 260 + 480 * math.sqrt((k + 0.5) / 40)
        y = math.sqrt(960 ** 2 - R * R) - 30
        if y < 640 or math.sin(a) * R > 520:
            continue
        L = 70 + 90 * r.random(); w.rod([on_(a, y, R), on_(a, y - L, R)], 24, 24, 40, JADE, normal=X, taper=lambda t: 1.25 - 1.0 * t)
    w.part = "days that he counted"
    for a0 in (0.10, math.pi - 0.10):
        o = on_(a0, 0, 1); t = on_(a0 + math.pi / 2, 0, 1)
        for row in range(4):
            for q in range(4):
                c = on_(a0, 210 - 74 * row, 880) + t * (-150 + 100 * q)
                if row * 4 + q > (12 if a0 < 1 else 7):
                    continue
                for z in range(4):
                    w.plate(c + t * (-27 + 18 * z), o, UP, (9, 12, 50), RUBY)
                w.plate(c - o * 14, o, t + UP * 0.5, (9, 12, 88), GOLD)
    w.part = "floor"
    for R in range(100, 860, 84):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 14 + 9 * math.sin(3 * k + R), R), W.unit(UP + 0.08 * r.normal(0, 1, 3)), on_(a, 0, 1), (92, 18, 79), W.BLUE)


def things_(w):
    w.part = "telephone"
    c = np.array([380.0, FL, 620.0]); pan(w, c + UP * 64 + Z * 50, Z, X, 130, 110, GOLD, 44, 13); pan(w, c + UP * 124, UP, X, 130, 100, GOLD, 48, 13); w.ring(c + UP * 158, UP, 34, 44, 17, 11, RUBY); w.rod([c + UP * 192 + X * 58 * t for t in np.linspace(-1, 1, 5)], 22, 22, 27, RUBY, normal=UP)
    for e in (-1, 1):
        w.ring(c + UP * 178 + X * 62 * e, UP, 17, 20, 13, 8, RUBY)
    w.part = "wire that goes all the way up"
    P = [c + UP * 150 + X * 40, c + np.array([110, 60, -40]), np.array([610.0, -300, 420]), np.array([660.0, 60, 330]), np.array([560.0, 420, 250]), np.array([330.0, 720, 150]), np.array([120.0, 900, 60])]
    Q = []
    for a_, b_ in zip(P[:-1], P[1:]):
        Q += [a_ + (b_ - a_) * t for t in np.linspace(0, 1, 6)[:-1]]
    w.rod(Q + [P[-1]], 11, 11, 44, RUBY, normal=Z)
    w.part = "ladder that stops half way"
    for e in (-1, 1):
        w.rod([np.array([-250.0 + 34 * e, 930 - 330 * t, 60.0 + 60 * t]) for t in np.linspace(0, 1, 6)], 13, 13, 60, GOLD, normal=Z)
    for q in range(6):
        w.rod([np.array([-250.0 - 30, 900 - 54 * q, 64.0 + 10 * q]), np.array([-250.0 + 30, 900 - 54 * q, 64.0 + 10 * q])], 11, 11, 54, GOLD, normal=UP)
    w.part = "one record"
    c = np.array([-390.0, FL, 610.0]); pan(w, c + UP * 60, UP, X, 170, 150, W.BLUE, 54, 60)
    for R in (62, 42, 22):
        w.ring(c + UP * 100, UP, R, 11, 16, int(R / 2.8), RUBY if R != 22 else GOLD)
    for j in range(5):
        w.ring(c + np.array([90 + 9 * j, 130 + 26 * j, -40 + 6 * j]), W.unit(X * 0.35 + UP + Z * 0.3), 14 + 13 * j, 22, 9, 8 + 2 * j, GOLD)
    w.part = "cheese that he was saving"
    for q, (x, z) in enumerate(((-150, 760), (-60, 790), (-105, 770))):
        c = np.array([float(x), FL + (52 if q == 2 else 0), float(z)]); w.ring(c + UP * 24, UP, 34, 42, 24, 11, GOLD); w.plate(c + UP * 24, UP, X, (34, 40, 34), GOLD)
    w.part = "tin"
    for q in range(5):
        c = np.array([110.0 + 52 * (q % 3), FL + 30 + 60 * (q // 3), 760.0 - 20 * (q % 2)]); w.ring(c, UP, 19, 52, 11, 9, JADE if q % 2 else RUBY)
    w.part = "wet socks"
    A, B = np.array([-690.0, -190, 330]), np.array([-560.0, -210, 560]); w.rod([A + (B - A) * t - UP * 30 * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)], 9, 9, 42, W.BLUE, normal=UP)
    for t in (0.22, 0.5, 0.78):
        c = A + (B - A) * t - UP * 54; d = W.unit(B - A); w.rod([c, c - UP * 74, c - UP * 96 + d * 36], 30, 12, 36, RUBY if t == 0.5 else JADE, normal=np.cross(d, UP))
    w.part = "spider in a jam jar"
    c = np.array([250.0, FL, 700.0]); w.ring(c + UP * 34, UP, 36, 62, 7, 12, JADE); ball(w, c + UP * 30, 11, UP, RUBY, 9, 7)


def build(w):
    tent(w)
    things_(w)
    ice(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tent", "tent pole", "zip", "inside of the tent", "somebody in a woolly hat", "rope and peg", "ice", "frozen waterfall", "icicle", "days that he counted", "floor", "telephone", "wire that goes all the way up", "ladder that stops half way", "one record", "cheese that he was saving", "tin", "wet socks", "spider in a jam jar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chairs", "membrane": "Welldeep", "cytoplasm": ("Campsite", "even"), "sky": "Backwards"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Harvestman", "element": "Mass", "count": 4},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Solifuge", "element": "Charge", "count": 3},
    {"species": "Scutiger", "element": "Space", "count": 2},
]
HIVES = []
