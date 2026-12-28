"""The inside of a book, with nobody's name in it, that is about six hundred years old."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nobodyhasreadit"
SEED = 5225
NAME = "The Pictures Are Good, Though"
DESCRIPTION = "Nobody can read it. It is not a language that anybody has. It is not a code, or if it is then it is a very good one, because the people who broke all the codes in the war used to have a go at it in their lunch hour. It is written in a small round hand by somebody who was not in a hurry, and there is not one crossing out in two hundred and forty pages. An emperor bought it once for six hundred gold coins, and he did not know either. There are a hundred and twenty plants in it, all drawn with the roots on, and not one of them grows anywhere. Some of the roots have got faces. There is a part with stars in, and a part with a great many small ladies in green baths, and the baths are joined up with pipes, and everybody looks as though this is quite usual. Then there are some jars. There is a man every few months who says that he has done it. It is Turkish, he says, or it is a book about soap. Then somebody asks him to read the next bit. The core is on page thirty-three. It is a root, and it is having a nap. Underneath it says something, very neatly, that somebody thought you ought to know."
ORIGIN = {
    "maker": "somebody with very neat writing",
    "today": "if you can not read it then look at the pictures",
    "needs": "tall pages standing up all the way round, curling over at the top, with lines and lines of small round writing on them in no alphabet at all, a great round root in the middle with a face on it, asleep, with rootlets going off underneath like legs, a fat stem coming out of the top with leaves on it that are not the same as each other, and three blue flowers like sieves, plants growing up off the other pages, green pools with small ladies sitting in them up to the waist, holding on to pipes that go from one pool to the next and up the page, and somebody on a pile of dictionaries, with their head in their hands",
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



FL = -690.0


def root(w):
    def skin_(x, y, d):
        if d[2] > 0 and math.hypot((abs(x) - 0.60) / 0.16, (y + 0.22) / 0.12) < 1:
            return RUBY
        return RUBY if abs(((y + 0.05 * math.sin(6 * x)) / 0.30) % 1 - 0.5) > 0.455 else GOLD
    w.part = "root with a face"
    coat(w, skin_, 2450, 490)
    w.part = "eye that is shut"
    for e in (-1, 1):
        for i in range(11):
            t = (i - 5) / 5; p, n = spot(FACE, 0.31 * e + 0.15 * t, 0.10 - 0.09 * (1 - t * t), 524); w.plate(p, n, W.unit(np.cross(n, UP) + UP * -0.9 * t), (24, 26, 24), RUBY)
        for i in range(3):
            p, n = spot(FACE, 0.31 * e + 0.09 * (i - 1), -0.045, 524); w.plate(p, n, W.unit(UP + X * 0.3 * (i - 1)), (12, 22, 34), RUBY)
    w.part = "nose like a parsnip"
    for i in range(5):
        p, n = spot(FACE, 0, 0.03 - 0.03 * i, 524 + 24 * i); w.ring(p, W.unit(n - UP * 0.3), 44 - 7 * i, 23, 20, max(6, 10 - i), GOLD)
    w.part = "mouth that is a bit open"
    p, n = spot(FACE, 0, -0.42, 524); w.ring(p, n, 40, 24, 20, 11, RUBY)
    w.part = "rootlet"
    for k in range(11):
        g = math.tau * k / 11 + 0.15; b = on_(g, -470, 200); L = 5 + k % 3; d = W.unit(on_(g, -0.55, 0.85)); q = b * (520 / float(np.linalg.norm(b)))
        for i in range(L):
            d = W.unit(d + UP * (0.10 if i > 1 else -0.12) + on_(g + 1.57, 0, 0.35 * math.sin(1.7 * i + k))); w.plate(q + d * 34, W.unit(np.cross(d, UP)), d, (60 - 7 * i, 50 - 6 * i, 66), GOLD if k % 3 else RUBY); q = q + d * 68


def top_of_it(w):
    w.part = "fat stem"
    for i in range(6):
        w.ring(UP * (522 + 46 * i) + X * 10 * math.sin(i), UP, 78 - 5 * i, 43, 26, 13, JADE)
    w.part = "leaf that is not like the others"
    for k in range(6):
        g = 0.25 + math.tau * k / 6; b = UP * (560 + 34 * k); d = on_(g, 0, 1); L = 460 + 40 * (k % 2)
        for i in range(11):
            t = (i + 0.5) / 11; c = b + d * L * t + UP * (190 * t - 250 * t * t)
            if not 520 < float(np.linalg.norm(c)) < 1080:
                continue
            f = W.unit(d * L + UP * (190 - 500 * t)); s = np.cross(UP, d); wd = (150 * math.sin(math.pi * t) ** 0.7, 60 + 90 * (i % 2), 130 * (1 - t) + 20)[k % 3]
            for e in (-1, 1):
                w.plate(c + s * e * wd / 4, W.unit(np.cross(f, s) * (1 if np.cross(f, s)[1] > 0 else -1) + s * e * 0.35), f, (wd / 2 * 0.95, 11, L / 11 * 0.92), JADE)
    w.part = "flower like a sieve"
    for x, y, z in ((0.0, 960.0, 60.0), (-250.0, 850.0, 230.0), (260.0, 830.0, 250.0)):
        c = np.array([x, y, z]); n = W.unit(np.array([x * 0.0012, 0.35, 0.8])); e1 = W.unit(np.cross(n, UP)); e2 = np.cross(n, e1)
        w.rod([np.array([x * 0.2, 800.0, 10.0]), np.array([x * 0.7, y - 90, z * 0.5]), c - n * 20], 16, 16, 44, JADE, normal=Z)
        for i in range(19):
            g = 2.39996 * i; R = 14 * math.sqrt(i); w.plate(c + (e1 * math.cos(g) + e2 * math.sin(g)) * R, n, e1, (13, 16, 13), GOLD if i % 2 else RUBY)
        for i in range(14):
            g = math.tau * i / 14; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(c + o * 92, W.unit(n - o * 0.3), o, (30, 11, 52), W.BLUE)


def pages(w):
    n = 15; r = np.random.default_rng(8)
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 870 / n * 0.93; w.part = "page"
        at = lambda u, y, lift=0.0: on_(a, y, 870 - lift + (-0.0009 * max(0, y - 200) ** 2 if y > 200 else 0) + 26 * math.sin(math.pi * u / W2)) + s * u
        for j in range(14):
            y = FL + 50 + 96 * j
            for i in range(4):
                u = W2 * (i - 1.5) / 4; c = at(u, y)
                if float(np.linalg.norm(c)) > 1100:
                    continue
                up = W.unit(at(u, y + 5) - at(u, y - 5)); w.plate(c, W.unit(np.cross(s, up)), up, (W2 / 4 * 0.97, 11, 92), W.BLUE)
        kind = k % 3; w.part = "writing that nobody can read"
        for j in range(11 if kind else 16):
            y = (430 - 52 * j) if kind == 1 else (430 - 38 * j if kind == 0 else -90 - 44 * j)
            x = -W2 / 2 + 34
            while x < W2 / 2 - 40:
                g = r.integers(0, 5); c = at(x, y, 20)
                if y > FL + 60:
                    if g == 0:
                        w.ring(c, o, 8, 8, 6, 6, GOLD)
                    elif g == 1:
                        w.plate(c + UP * 8, o, UP, (6, 8, 32), GOLD); w.plate(c + UP * 20 + s * 9, o, s, (6, 8, 11), GOLD)
                    elif g == 2:
                        w.plate(c, o, W.unit(UP + s * 0.4), (6, 8, 17), GOLD); w.plate(c + s * 9, o, W.unit(UP + s * 0.4), (6, 8, 17), GOLD)
                    elif g == 3:
                        w.plate(c - UP * 4, o, W.unit(UP - s * 0.5), (6, 8, 24), GOLD)
                x += 25 if g < 4 else 18
        if kind == 2:
            w.part = "plant that does not grow anywhere"; st = (JADE, RUBY)[(k // 3) % 2]; h = 9; b = at(0, 0, 24)
            for i in range(h):
                y = -40 + 48 * i; c = at(20 * math.sin(0.9 * i), y, 26); w.plate(c, o, UP, (18, 16, 46), JADE)
                for e in (-1, 1):
                    if i % 2 == (e > 0) and i > 1:
                        for q in range(3):
                            w.plate(at(20 * math.sin(0.9 * i) + e * (30 + 34 * q), y + 14 * q, 30), W.unit(o + s * e * 0.2), W.unit(s * e + UP * 0.4), (40 - 11 * q if k % 2 else 18 + 11 * q, 9, 33), JADE)
            for i in range(9):
                g = math.tau * i / 9; w.plate(at(0, 436, 40) + (s * math.cos(g) + UP * math.sin(g)) * 40, o, s * math.cos(g) + UP * math.sin(g), (22, 10, 42), RUBY)
            w.plate(at(0, 436, 40), o, UP, (30, 18, 30), GOLD)


def baths(w):
    c0 = [np.array([540.0, FL + 90, 560.0]), np.array([-540.0, FL + 90, 560.0]), np.array([720.0, FL + 250, 160.0]), np.array([-720.0, FL + 250, 160.0]), np.array([0.0, FL + 10, 700.0])]
    for q, c in enumerate(c0):
        R = 150 - 14 * (q % 3); w.part = "green pool"; w.ring(c + UP * 20, UP, R, 58, 22, int(math.tau * R / 42), JADE)
        for rr in (0.30, 0.68):
            m = max(5, int(math.tau * R * rr / 52))
            for k in range(m):
                g = math.tau * k / m; w.plate(c + UP * 14 + on_(g, 0, R * rr), UP, on_(g, 0, 1), (math.tau * R * rr / m * 0.92, 9, R * 0.35), JADE)
        w.part = "small lady up to the waist"
        for k in range(4):
            g = math.tau * k / 4 + 0.5 + q; p = c + on_(g, 24, R * 0.55); f = -on_(g, 0, 1); s = np.cross(UP, f)
            for j in range(2):
                w.plate(p + UP * (22 + 34 * j), f, UP, (44 - 6 * j, 30, 32), GOLD)
            ball(w, p + UP * 106, 25, UP, GOLD, 16, 9)
            for i in range(6):
                h = 0.8 + (math.tau - 1.6) * i / 5; v = f * math.cos(h) + s * math.sin(h); w.plate(p + UP * 104 + v * 32, v, UP, (22, 9, 48), RUBY)
            for e in (-1, 1):
                w.plate(p + UP * 76 + s * 36 * e, f, W.unit(s * e + UP * (0.9 if (k + q) % 2 else -0.3)), (11, 11, 44), GOLD)
    w.part = "pipe from one bath to the next"
    for a, b in ((0, 2), (1, 3), (4, 0), (4, 1)):
        p, q = c0[a], c0[b]; m = (p + q) / 2 + UP * 120 + (p + q) * np.array([1, 0, 1]) * 0.06; w.rod([p + UP * 70 + (q - p) * 0.24, m, q + UP * 74 - (q - p) * 0.24], 32, 32, 40, W.BLUE, normal=Z)
    for sg in (-1, 1):
        w.rod([np.array([sg * 760.0, -300.0, 60.0]), np.array([sg * 800.0, 0.0, 0.0]), np.array([sg * 740.0, 300.0, 40.0])], 32, 32, 44, RUBY, normal=Z)
    w.part = "somebody with their head in their hands"
    c = np.array([-300.0, FL, 790.0])
    for j in range(4):
        w.plate(c + UP * (16 + 32 * j), UP, W.unit(X + Z * 0.2 * (j % 3 - 1)), (100, 28, 128), (RUBY, JADE, GOLD, RUBY)[j])
    b = c + UP * 134; f = W.unit(np.array([0.4, 0, -0.8])); s = np.cross(UP, f)
    for j in range(3):
        w.plate(b + UP * (26 + 32 * j) + f * 7 * j, f, UP, (64, 46, 31), JADE)
    ball(w, b + UP * 138 + f * 40, 33, UP, GOLD, 19, 11)
    for e in (-1, 1):
        w.rod([b + UP * 96 + s * 40 * e, b + UP * 54 + s * 48 * e + f * 66, b + UP * 116 + s * 36 * e + f * 66], 16, 16, 32, JADE, normal=s); w.rod([b + UP * 10 + s * 20 * e + f * 20, b + UP * 10 + s * 22 * e + f * 84, b - UP * 66 + s * 22 * e + f * 90], 24, 24, 36, RUBY, normal=s)
    w.part = "floor made of the back cover"
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = np.array([88.0 * i, FL - 16, 88.0 * j])
            if math.hypot(p[0], p[2]) < 830 and all(math.hypot(p[0] - q[0], p[2] - q[2]) > 150 or q[1] > FL + 60 for q in c0):
                w.plate(p, UP, X, (84, 16, 84), W.BLUE)


def build(w):
    root(w)
    top_of_it(w)
    baths(w)
    pages(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "root with a face", "eye that is shut", "nose like a parsnip", "mouth that is a bit open", "rootlet", "fat stem", "leaf that is not like the others", "flower like a sieve", "page", "writing that nobody can read", "plant that does not grow anywhere", "green pool", "small lady up to the waist", "pipe from one bath to the next", "somebody with their head in their hands", "floor made of the back cover")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Stitches", "cytoplasm": ("Scriptorium", "whorl"), "sky": "Stillgoing"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "LeafInsect", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
