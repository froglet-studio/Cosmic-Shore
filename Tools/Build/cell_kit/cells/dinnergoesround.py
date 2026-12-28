"""The kitchen underneath a very big house, at about four o'clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, stare, turned, line

KEY = "dinnergoesround"
SEED = 4057
NAME = "He Runs and the Dinner Goes Round"
DESCRIPTION = "There is a goose, and there is half a pig, and there are nineteen chickens on a stick. They all have to be turned. If you stop turning them then one side is black and the other side is not dinner. It takes four hours. They used to have a boy, and the boy used to stop. So now they have got Biscuit. He is long, and low, and bandy, and he lives in a wheel up on the wall, with a rope from the wheel to the stick, and he runs, and the dinner goes round, and he has never got any nearer to it at all. He gets Sundays off. He goes to church, and people put their feet on him. The core is the pot. It has been on since the old lord. Nobody has ever seen the bottom. It says that Biscuit gets the bone, and that he always has, and that nobody up there knows."
ORIGIN = {
    "maker": "a big house, a short dog and a long afternoon",
    "today": "if you keep running then there will be a bone",
    "needs": "a round stone kitchen under a castle, with great arches and a fire in every one, spits of roasting things turning, a dog running in a wheel up on the wall with a rope going down to the spit, a cook with a spoon, long tables with pies and a boar's head, copper pans in rows, hams and herbs hung from the ribs of the roof, a cat, a boy asleep, and one enormous pot",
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


GROUND = -470.0
FIRES = (0.10, math.pi - 0.10, -0.95, math.pi + 0.95)


def on(a, r, y=GROUND):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def fires(w):
    for i, a in enumerate(FIRES):
        o = on(a, 1, 0)
        s = np.cross(UP, o)
        c = o * 900 + UP * GROUND
        w.part = "hearth"
        for j in range(2):
            big = 232 + 52 * j
            for k in range(13):
                g = math.pi * (k + 0.5) / 13
                q = c + o * 26 * j + s * big * math.cos(g) + UP * (120 + big * 0.92 * math.sin(g))
                if np.linalg.norm(q) < 1130:
                    w.plate(q, -o, -s * math.sin(g) + UP * math.cos(g), (47, 56, math.pi * big / 13 * 0.92), W.BLUE if (k + j) % 2 else RUBY)
        w.part = "fire"
        for k in range(9):
            b = c + o * 34 + s * (k - 4) * 42
            high = 190 - 24 * abs(k - 4) + 46 * (k % 2)
            pts = [b + UP * high * t + s * 14 * math.sin(4 * t + k) for t in np.linspace(0, 1, 5)]
            w.rod(pts, 38, 14, high / 4.2, GOLD if k % 2 else RUBY, normal=o, taper=lambda t: 1.15 - 0.95 * t)
        w.part = "spit"
        h = c - o * 72 + UP * 178
        w.rod([h - s * 262, h + s * 262], 15, 15, 66, W.BLUE, normal=UP)
        for e in (-1, 1):
            w.rod([h + s * 236 * e - UP * 178, h + s * 236 * e + UP * 24], 19, 19, 60, GOLD, normal=o)
        w.part = "roast"
        if i % 2 == 0:
            for q in range(5):
                m = h + s * (q - 2) * 84
                ball(w, m, 34, s, GOLD if q % 2 else JADE, 21, 11, tall=1.05)
                for e in (-1, 1):
                    w.rod([m + UP * 24 * e + s * 14, m + UP * 58 * e + s * 34], 14, 14, 34, RUBY, normal=o)
        else:
            for q in range(7):
                t = (q - 3) / 3.4
                w.ring(h + s * (q - 3) * 47, s, 66 * math.sqrt(1 - t * t) + 12, 43, 20, 13, RUBY if q % 2 else GOLD)
            for e in (-1, 1):
                for g in (-1, 1):
                    w.rod([h + s * 96 * e + UP * 50 * g, h + s * 120 * e + UP * 104 * g], 21, 21, 50, GOLD, normal=o)


def biscuit(w):
    """He is long, and low, and bandy."""
    c = np.array([-640.0, 330.0, 300.0])
    n = W.unit(np.array([0.55, -0.1, 1.0]))
    s = W.unit(np.cross(UP, n))
    v = np.cross(n, s)
    w.part = "wheel"
    for e in (-1, 1):
        w.ring(c + n * 62 * e, n, 172, 22, 22, 24, GOLD)
        for q in range(6):
            g = math.tau * q / 6 + 0.2
            d = s * math.cos(g) + v * math.sin(g)
            if e < 0:
                w.rod([c + n * 62 * e + d * 14, c + n * 62 * e + d * 154], 18, 13, 66, GOLD, normal=n)
    for q in range(26):
        g = math.tau * q / 26
        d = s * math.cos(g) + v * math.sin(g)
        w.plate(c + d * 172, d, n, (32, 13, 100), W.BLUE if q % 2 else RUBY)
    w.part = "dog"
    b = c - v * 78
    limb(w, [b - s * 62, b, b + s * 58 + v * 8], 31, JADE, 28)
    ball(w, b + s * 94 + v * 34, 27, v, JADE, 18, 10)
    w.rod([b + s * 116 + v * 28, b + s * 146 + v * 22], 21, 19, 30, GOLD, normal=v)
    for e in (-1, 1):
        w.rod([b + s * 88 + v * 54 + n * 16 * e, b + s * 64 + v * 34 + n * 34 * e], 21, 9, 34, GOLD, normal=n)
        limb(w, [b + s * 48 + n * 14 * e - v * 22, b + s * (84 if e > 0 else 40) - v * 58 + n * 14 * e], 9, JADE, 22)
        limb(w, [b - s * 52 + n * 14 * e - v * 22, b - s * (90 if e < 0 else 40) - v * 58 + n * 14 * e], 9, JADE, 22)
    limb(w, [b - s * 84 + v * 16, b - s * 112 + v * 44, b - s * 108 + v * 70], 8, JADE, 22)
    w.part = "rope"                                                  # and he has never got any nearer to it
    o = on(FIRES[1], 1, 0)
    h = o * 828 + UP * (GROUND + 178) + np.cross(UP, o) * -262
    for e in (-1, 1):
        w.rod([c - n * 90 + s * 30 * e - v * 120, h + UP * 26 * e], 9, 9, 52, W.BLUE, normal=n)
    w.ring(h, W.unit(np.cross(UP, o)), 40, 20, 18, 11, GOLD)


def table(w):
    for x, z0 in ((-1, 560.0), (1, 560.0)):
        a, b = np.array([x * 430.0, GROUND + 106, 650.0]), np.array([x * 700.0, GROUND + 106, 330.0])
        d = W.unit(b - a)
        s = np.cross(UP, d)
        w.part = "table"
        n = 5
        for q in range(n):
            w.plate(a + (b - a) * (q + 0.5) / n, UP, d, (128, 18, 78), GOLD)
        for t in (0.08, 0.92):
            for e in (-1, 1):
                m = a + (b - a) * t + s * 46 * e
                w.rod([m - UP * 12, m - UP * 106], 21, 21, 44, GOLD, normal=d)
        w.part = "food"
        for q in range(4):
            m = a + (b - a) * (q + 0.5) / 4 + UP * 18
            if q % 2 == 0:                                           # a pie, with a bird in it
                w.ring(m + UP * 10, UP, 40, 26, 14, 12, RUBY)
                w.ring(m + UP * 26, UP, 20, 11, 40, 9, JADE, face="axis")
                w.rod([m + UP * 34, m + UP * 66 + d * 8, m + UP * 70 + d * 26], 13, 13, 22, W.BLUE, normal=s)
            else:
                for g in range(5):
                    ball(w, m + d * (g % 3 - 1) * 30 + s * (g // 3 - 0.5) * 32 + UP * 14, 14, UP, JADE if g % 2 else RUBY, 15, 6)
    person(w, np.array([640.0, GROUND, 560.0]), UP, W.unit(np.array([-0.8, 0, -0.1])), RUBY, legs=W.BLUE, k=2.2, arms=((0.8, 1.2), (0.9, -0.3)))
    w.part = "hat"
    c = np.array([638.0, GROUND + 214, 560.0])
    w.ring(c, UP, 23, 22, 12, 9, W.BLUE)
    w.ring(c + UP * 26, UP, 34, 28, 14, 11, W.BLUE)
    w.part = "spoon"
    q = np.array([568.0, GROUND + 226, 540.0])
    w.rod([q, q + UP * 120], 12, 12, 40, GOLD, normal=Z)
    w.plate(q + UP * 142, Z, UP, (36, 14, 42), GOLD)


def larder(w):
    """Copper pans, in rows."""
    w.part = "pan"
    for j, y in enumerate((30.0, 165.0, 300.0)):
        R = math.sqrt(1068.0 ** 2 - y * y)
        for k in range(40):
            a = math.tau * k / 40
            o = on(a, 1, 0)
            if o @ Z > 0.74 or min(abs(((a - b + math.pi) % math.tau) - math.pi) for b in FIRES) < 0.18:
                continue
            big = 30 + 9 * ((k + j) % 3)
            c = o * R + UP * y
            t = (GOLD, GOLD, RUBY, GOLD, JADE)[(k + 2 * j) % 5]
            w.ring(c, o, big * 0.72, big * 0.60, 14, 8, t, face="axis")
            w.ring(c - o * 8, o, big * 1.06, 21, 9, 10, t)
            w.rod([c + UP * (big + 8), c + UP * (big + 48)], 9, 9, 36, W.BLUE, normal=o)
    w.part = "roof"
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        pts = [at(la, a) * 1062 for la in np.linspace(0.28, 1.40, 15)]
        if pts[0] @ Z > 0.80 * 1062:
            continue
        w.rod(pts, 58, 48, 78, RUBY if k % 2 else GOLD, normal=lambda q: W.unit(q))
        w.part = "hung"
        for q in (3, 6, 9, 12):
            c = pts[q] * 0.955
            t = (k + q) % 3
            w.rod([c, c - UP * 46], 7, 7, 42, W.BLUE, normal=X)
            if t == 0:
                for h, big in ((62, 15), (86, 30), (112, 31), (136, 15)):
                    w.ring(c - UP * h, UP, big, 23, 13, 9, RUBY)
            elif t == 1:
                for g in range(6):
                    b = math.tau * g / 6
                    w.rod([c - UP * 46, c - UP * 128 + (X * math.cos(b) + Z * math.sin(b)) * 32], 21, 9, 44, JADE, normal=X * math.cos(b) + Z * math.sin(b), taper=lambda t: 0.6 + 0.6 * t)
            else:
                for g in range(4):
                    ball(w, c - UP * (62 + 30 * g) + X * 12 * (1 if g % 2 else -1), 15, UP, GOLD, 16, 6)
        w.part = "roof"


def pot(w):
    """Nobody has ever seen the bottom."""
    w.part = "pot"
    for la, tm, tall in ((0.62, GOLD, 60), (0.74, RUBY, 44), (-0.70, RUBY, 52)):
        w.ring(UP * 488 * math.sin(la), UP, 488 * math.cos(la), tall, 30, 32, tm)
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.26 * e, 0.10, [(17, RUBY, 32), (47, GOLD, 25)])
        w.part = "lug"
        c = s * e * 505 + UP * 180
        w.ring(c + s * 26 * e, FACE, 50, 26, 26, 11, GOLD)
    w.part = "face"
    arc(w, FACE, UP, [(-0.24, -0.16), (-0.12, -0.25), (0.0, -0.28), (0.12, -0.25), (0.24, -0.16)], 26, 20, RUBY, lift=488)
    w.part = "stew"
    r = np.random.default_rng(9)
    for i in range(22):
        a = math.tau * i / 22
        d = W.unit(UP + (X * math.cos(a) + Z * math.sin(a)) * (0.28 + 0.42 * (i % 3) / 2))
        w.plate(d * 500, W.unit(d + r.normal(0, 0.25, 3)), X, (46, 34, 46), (JADE, GOLD, RUBY)[i % 3])
    for e in range(5):
        b = math.tau * e / 5 + 0.4
        c = (X * math.cos(b) + Z * math.sin(b)) * 130 + UP * 520
        pts = [c + UP * 34 * q + X * 22 * math.sin(0.9 * q + e) for q in range(8)]
        w.rod(pts, 27, 11, 34, W.BLUE, normal=Z, taper=lambda t: 0.6 + 0.7 * t)


def build(w):
    pot(w)
    biscuit(w)
    fires(w)
    table(w)
    larder(w)
    w.part = "cat"
    c = np.array([-420.0, GROUND, 620.0])
    limb(w, [c + UP * 22, c + UP * 74], 27, W.BLUE, 24)
    ball(w, c + UP * 108, 24, UP, W.BLUE, 17, 9)
    for e in (-1, 1):
        w.rod([c + UP * 126 + X * 15 * e, c + UP * 152 + X * 19 * e], 15, 9, 24, GOLD, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    limb(w, [c + X * 30 + UP * 10, c + X * 74 + UP * 12, c + X * 96 + UP * 40], 8, GOLD, 24)
    w.part = "flag"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 86.0 + (iz % 2) * 40, GROUND - 14, iz * 86.0])
            if 560 < np.linalg.norm(q) < 1106:
                w.plate(q, UP, X, (80, 18, 80), W.BLUE if (ix * 2 + iz) % 7 else JADE)
    w.part = "stonework"
    courses(w, lambda d, i, k: W.BLUE, base=1144, tall=80, wide=128)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "face", "lug", "stew", "pot", "dog", "wheel", "rope", "roast", "spit", "fire", "hat", "spoon", "food", "table", "cat", "pan", "hung", "hearth", "roof")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Mousetrap", "membrane": "Pendulums", "cytoplasm": ("Kitchen", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
