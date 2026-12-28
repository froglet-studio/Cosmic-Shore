"""The first floor of a very tall iron tower in Paris, in 1889, at a table by the window."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "lunchinit"
SEED = 5187
NAME = "It Is the Only Place Where You Cannot See It"
DESCRIPTION = "Everybody who was anybody had signed the letter. There were three hundred of them, one for every metre, painters, and poets, and the man who built the opera house, and it was in all the papers. It said that it was a chimney. It said that it was a lamp post, and a skeleton, and a ladder, and that even America would not want it. It said that for twenty years they would have to look at the shadow of it, lying over the whole city like a blot of ink. They built it anyway. It took two years, and two and a half million rivets, and each one needed four men, one to heat it, one to hold it, one to shape it, and one to hit it. One of the men who had signed was a writer, a very good one, with a very big moustache. He had lunch there every day. He did not like the food much. The waiters thought that he had changed his mind, and one of them got up the courage to say so. He said no. He said, it is the only place in Paris where I do not have to look at it. It was meant to come down after twenty years. Somebody put an aerial on it, and it turned out to be useful. The core is his lunch. It has a lid on. He hopes that it is not the veal."
ORIGIN = {
    "maker": "three hundred people who signed a letter",
    "today": "if you cannot stand to look at it then sit in it",
    "needs": "inside a great web of iron, four legs coming up from the corners and leaning together, all crosses, with thousands of rivets, arches, a spiral stair, two lifts going up crooked, men on ropes with a bucket of hot rivets, a restaurant floor with small round tables and white cloths and bent wood chairs, waiters with trays, a man with a very big moustache and his napkin tucked in and his back to the window, all of Paris down below with a river and bridges, and in the middle an enormous shining silver dish with a lid and a knob and a ring of parsley",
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



FL = -680.0
FACE = Z


def dish(w):
    """It has a lid on. He hopes that it is not the veal."""
    hi = W.unit(X * 0.48 + UP * 0.42 + Z * 0.78); lo = W.unit(-X * 0.55 - UP * 0.10 + Z * 0.8)
    def skin_(x, y, d):
        if y < -0.30:
            return None
        a, b = float(d @ hi), float(d @ lo)
        if a > 0.965:
            return JADE
        if 0.60 < abs(math.fmod(3.1 * d[1] + 0.35 * math.sin(3 * x), 1.0)) < 0.70:
            return JADE
        if b > 0.93:
            return RUBY if b > 0.95 else JADE
        return W.BLUE
    w.part = "silver lid"
    coat(w, skin_, 2450, 490)
    w.part = "knob"
    for j, (R, h) in enumerate(((44, 512), (30, 552), (34, 590))):
        w.ring(UP * h, UP, R, 38, 20, int(R / 4), GOLD)
    ball(w, UP * 668, 66, UP, GOLD, 26, 17)
    w.part = "rim of the lid"
    for y, r_, b, t in ((-0.26, 520, 44, GOLD), (-0.10, 512, 17, GOLD), (0.92, 512, 17, GOLD)):
        m = int(math.tau * r_ * math.cos(y) / 50)
        for k in range(m):
            g = math.tau * k / m; d = on_(g, math.sin(y), math.cos(y)); w.plate(d * r_, d, on_(g + math.pi / 2, 0, 1), (b, 26, math.tau * r_ * math.cos(y) / m * 0.93), t)
    w.part = "silver dish"
    for R, y in ((560, -190), (632, -178), (704, -150)):
        m = int(math.tau * R / 74)
        for k in range(m):
            g = math.tau * (k + 0.5 * ((R // 72) % 2)) / m; w.plate(on_(g, y, R), UP - on_(g, 0, 0.0 if R < 700 else 0.5), on_(g, 0, 1), (math.tau * R / m * 0.93, 17, 68), GOLD if R > 700 else W.BLUE)
    for j in range(5):
        r_ = (520, 460, 380, 280, 200)[j]; y = (-250, -320, -392, -452, -500)[j]
        for k in range(int(math.tau * r_ / 70)):
            m = int(math.tau * r_ / 70); g = math.tau * (k + 0.5 * (j % 2)) / m; c = on_(g, y, r_)
            if float(np.linalg.norm(c)) > 512:
                w.plate(c, on_(g, -0.8, 0.8), on_(g, 0.8, 0.8), (math.tau * r_ / m * 0.92, 16, 84), W.BLUE)
    w.part = "parsley"
    for k in range(26):
        g = math.tau * k / 26; c = on_(g, -146, 610)
        for z in range(4):
            v = on_(g + 1.57 * z, 0.7, 0.8); w.plate(c + v * 22, W.unit(v + UP * 0.5), v, (22, 7, 30), JADE)


def lattice(w, P, Q_, n, width, t, cross=True):
    """Two long bars and the crosses between them; P and Q_ are functions of 0 to 1."""
    A, B = [P(i / n) for i in range(n + 1)], [Q_(i / n) for i in range(n + 1)]; nn = W.unit(np.cross(A[1] - A[0], B[0] - A[0]))
    w.rod(A, width, width * 0.6, 62, t, normal=nn); w.rod(B, width, width * 0.6, 62, t, normal=nn)
    for i in range(n):
        if cross:
            for a, b in ((A[i], B[i + 1]), (B[i], A[i + 1])):
                m = max(1, int(float(np.linalg.norm(a - b)) / 60)); v = nn * (4 if a is A[i] else -4); w.rod([a + (b - a) * z + v for z in np.linspace(0.08, 0.92, m + 1)], width * 0.45, 6, 60, t, normal=nn)
        w.plate(A[i], nn, A[1] - A[0], (width * 1.5, width * 1.2, width * 1.5), GOLD if t != GOLD else RUBY)


def tower(w):
    w.part = "iron leg"
    for e in (-1, 1):
        for f in (-1, 1):
            foot = np.array([700.0 * e, -640.0, 560.0 * f if f < 0 else 430.0]); top = np.array([190.0 * e, 960.0, 150.0 * f])
            def edge(dx, dz, foot=foot, top=top):
                return lambda t: foot * (1 - t) + top * t + np.array([dx * (1 - 0.55 * t), 0, dz * (1 - 0.55 * t)]) + np.array([210.0 * e, 0, 170.0 * f]) * math.sin(math.pi * t) * 0.85
            c = [edge(70, 70), edge(-70, 70), edge(-70, -70), edge(70, -70)]
            def ok(g):
                return lambda t: (lambda p: p * min(1.0, 1095.0 / float(np.linalg.norm(p))))(g(t))
            for i in (0, 2):
                lattice(w, ok(c[i]), ok(c[i + 1]), 13, 24, RUBY)
    w.part = "iron arch"
    lattice(w, lambda t: np.array([690 * math.cos(math.pi * t), -300 + 640 * math.sin(math.pi * t), -780.0]), lambda t: np.array([600 * math.cos(math.pi * t), -300 + 545 * math.sin(math.pi * t), -780.0]), 26, 22, W.BLUE)
    for e in (-1, 1):
        lattice(w, lambda t: np.array([960.0 * e, -240 + 560 * math.sin(math.pi * t), 500 * math.cos(math.pi * t) - 60]), lambda t: np.array([960.0 * e, -240 + 465 * math.sin(math.pi * t), 410 * math.cos(math.pi * t) - 60]), 20, 20, W.BLUE)
    w.part = "beam overhead"
    for y, R in ((610, 560), (780, 410)):
        q = [np.array([R * a, y, R * 0.8 * b]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, b in zip(q, q[1:] + q[:1]):
            lattice(w, lambda t, a=a, b=b: a + (b - a) * t, lambda t, a=a, b=b: a + (b - a) * t + UP * 70, 11, 17, W.BLUE)
    w.part = "rail"
    for k in range(66):
        a = math.tau * k / 66
        if math.sin(a) > 0.70:
            continue
        w.plate(on_(a, FL + 118, 830), UP, on_(a + math.pi / 2, 0, 1), (22, 14, 74), GOLD); w.rod([on_(a, FL + 4, 830), on_(a, FL + 108, 830)], 9, 9, 50, GOLD, normal=X)
    w.part = "iron floor"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m
            if float(np.linalg.norm(on_(a, FL - 13, R))) < 1085:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (92, 15, 79), W.BLUE)
    w.part = "Paris"
    r = np.random.default_rng(5)
    for q in range(110):
        a = 0.55 - (math.pi + 1.1) * r.random(); y = -560 + 300 * r.random() ** 1.6; R = math.sqrt(1105 ** 2 - y * y) - 26
        c = on_(a, y, R)
        if R > 900:
            w.plate(c, -on_(a, 0, 1), UP, (30 + 24 * r.random(), 16, 34 + 40 * r.random()), W.BLUE if q % 4 else JADE)


def room_(w):
    for x, z, who in ((-440, 650, 1), (450, 650, 0), (700, 150, 0), (-700, 150, 0)):
        c = np.array([float(x), FL, float(z)])
        w.part = "small round table"; w.rod([c, c + UP * 100], 18, 18, 48, GOLD, normal=X)
        for R in (22, 66):
            w.ring(c + UP * 112, UP, R, 12, 42, max(6, int(R / 5)), W.BLUE)
        for k in range(13):
            g = math.tau * k / 13; w.plate(c + UP * (82 - 8 * (k % 2)) + on_(g, 0, 92), on_(g, 0, 1), UP, (38, 7, 50), W.BLUE)
        w.ring(c + UP * 126 + X * 30, UP, 24, 6, 13, 9, JADE); w.rod([c + UP * 122 - X * 30, c + UP * 182 - X * 30], 17, 17, 27, JADE if who == 0 else RUBY, normal=Z)
        w.part = "bent wood chair"
        for e in (-1, 1):
            b = c + X * 142 * e; f = -X * e; w.ring(b + UP * 66, UP, 26, 9, 38, 9, GOLD); w.rod([b - f * 30 + Z * 30 * math.cos(g) + UP * (66 + 92 * math.sin(g)) for g in np.linspace(0, math.pi, 9)], 9, 9, 30, GOLD, normal=f)
            for k in range(4):
                g = math.pi / 2 * k + 0.78; w.rod([b + on_(g, 3, 32), b + on_(g, 60, 24)], 8, 8, 52, GOLD, normal=X)
    w.part = "man with a very big moustache"
    c = np.array([-592.0, FL + 74, 650.0]); f = X * 1.0; s = np.cross(UP, f)
    for j in range(4):
        w.ring(c + UP * (16 + 33 * j), UP, (44, 50, 50, 40)[j], 31, 17, 11, JADE)
    ball(w, c + UP * 172, 38, UP, GOLD, 20, 12); w.plate(c + UP * 100 + f * 52, f, UP, (50, 7, 74), W.BLUE)
    for e in (-1, 1):
        w.rod([c + UP * 158 + f * 42 + s * 6 * e, c + UP * 152 + f * 40 + s * 38 * e, c + UP * 172 + f * 28 + s * 66 * e], 17, 14, 24, RUBY, normal=f); w.plate(c + UP * 184 + f * 37 + s * 14 * e, f, UP, (9, 8, 11), RUBY)
        w.rod([c + UP * 118 + s * 46 * e, c + UP * 74 + s * 62 * e + f * 50, c + UP * 62 + s * 40 * e + f * 104], 20, 20, 34, JADE, normal=UP)
    w.part = "waiter with a tray"
    for x, z, fx, k in ((210, 780, -0.9, 0.95), (690, 440, -0.8, 1.0), (-740, 400, 0.8, 1.0)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * 0.4), RUBY, k, GOLD, ((0.5, 1.25), (0.6, -0.2)), W.BLUE)
        w.ring(p(62, 372 * k, -46), u, 16, 7, 34, 7, JADE); w.ring(p(62, 372 * k, -46), u, 48, 7, 30, 13, JADE); w.rod([p(62, 380 * k, -46), p(62, 440 * k, -46)], 17, 17, 28, GOLD, normal=f); w.plate(p(34, 150 * k, 0), f, u, (62, 7, 110), W.BLUE)


def build(w):
    dish(w)
    room_(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "silver lid", "knob", "rim of the lid", "silver dish", "parsley", "iron leg", "iron arch", "beam overhead", "rail", "iron floor", "Paris", "small round table", "bent wood chair", "man with a very big moustache", "waiter with a tray")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Rungs", "cytoplasm": ("Wager", "braid"), "sky": "Topfloor"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Kestrel", "element": "Space", "count": 4},
]
HIVES = []
