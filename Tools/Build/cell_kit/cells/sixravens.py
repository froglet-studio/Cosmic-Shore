"""The grass inside the Tower of London, at breakfast time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, line

KEY = "sixravens"
SEED = 5207
NAME = "There Have Got to Be Six"
DESCRIPTION = "If the ravens go then the tower will fall down, and after that so will the country. That is what they told the king, about three hundred and fifty years ago, when he wanted to get rid of them, because they were being rude on his telescope. So he kept the ravens and he moved the telescope. There have got to be six. There are always seven, in case. There is a man who looks after them, in a black and red coat and a flat hat, and he has had a lot of other jobs, and he was a soldier for more than twenty years, and he says that this is the hard one. He lets them out when it gets light. He puts them to bed. They have got a mouse each, and a biscuit with blood on it, and once a week an egg. One of them can say good morning, and says it in the man's own voice. One of them lies down on its back and plays dead till there is a crowd. They had to let one go. He was called George, and what he did was eat television aerials. It was all done properly. There was a letter, and it said that his conduct had not been satisfactory, and he was sent to a zoo in Wales. The core is the big one. It knows how many there are. It has just hopped round behind the chimney, to see what happens."
ORIGIN = {
    "maker": "a king who did not want to find out",
    "today": "if they say that it will fall down then get one extra",
    "needs": "a green inside high old stone walls going right round with battlements and arrow slits, a great square white tower with four small towers on the corners and gold flags on them, a row of six little houses with a name on each, one with its door open, a man in a long red and black coat and a flat hat counting on his fingers, a plate of biscuits, five smaller ravens, one of them lying on its back with its feet up, some visitors taking a picture, a telescope with something on it, a letter with a seal, and in the middle, very big and very black and extremely pleased, a raven with its feathers fluffed up and a bent television aerial in its beak",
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



FL = -700.0
FACE = Z


def feather(w, p, o, down, wd, L, t):
    w.plate(p, W.unit(o + down * -0.28), W.unit(down + o * 0.28), (wd, 7, L), t)


def raven(w):
    """It knows how many there are."""
    w.part = "body with its feathers fluffed up"
    for j in range(17):
        th = 0.20 + j * 0.165; y = math.cos(th); rr = math.sin(th); m = max(5, int(math.tau * rr * 505 / 74))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; o = on_(a, 0, 1) * rr + UP * y
            if th > 2.85:
                continue
            down = W.unit(-UP + o * y); feather(w, o * 512, o, down, math.tau * rr * 505 / m * 0.93, 104, RUBY if o @ FACE > 0.25 else JADE)
    w.part = "beard of long feathers"
    for q in range(4):
        for k in range(7):
            x = (k - 3) * 46; c = np.array([x + 60, -80.0 - 62 * q - 0.10 * abs(x), 548.0 - 5 * q * q - 0.0011 * x * x]); w.plate(c, W.unit(Z + UP * 0.35 + X * x * 0.002), W.unit(-UP + Z * 0.35), (30, 12, 92), RUBY)
    w.part = "folded wing"
    for e in (-1, 1):
        for q in range(9):
            t = q / 8; p0 = np.array([e * (500 + 60 * math.sin(math.pi * t)), 250 - 60 * q, 180 - 40 * q]); v = W.unit(np.array([-0.10 * e, -0.75, -0.62])); w.plate(p0 + v * 60, W.unit(np.array([e, 0.15, 0.1])), v, (72, 12, 210), JADE)
    w.part = "tail"
    for i in range(-2, 3):
        w.plate(np.array([64.0 * i, -430.0 - 10 * abs(i), -590.0]), W.unit(UP + Z * -0.7), W.unit(-Z - UP * 0.7 + X * 0.12 * i), (58, 12, 330), RUBY if i % 2 else JADE)
    w.part = "head"
    H = np.array([120.0, 105.0, 690.0]); G = 0.74; f = W.unit(np.array([-0.95, -0.04, 0.24])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for o in W.fibonacci(230):
        p = H + (f * o[0] * 1.12 + u * o[1] * 0.94 + s * o[2]) * 232 * G; w.plate(p, W.unit(f * o[0] + u * o[1] + s * o[2]), W.unit(np.cross(f * o[0] + u * o[1] + s * o[2], s + u * 0.2)), (42, 11, 42), RUBY)
    w.part = "beak"
    for q in range(7):
        t = q / 6; c = H + (f * (262 + 46 * q) - u * (20 + 66 * t * t)) * G; wd = (128 - 98 * t) * G
        w.plate(c + u * (26 - 12 * t), u, f, (wd, 40 - 16 * t, 33), GOLD)
        if q < 5:
            w.plate(c - u * (50 - 12 * t), u, f, (wd * 0.8, 24, 33), GOLD)
    w.part = "eye"
    for e in (-1, 1):
        c = H + (f * 0.62 + u * 0.24 + s * e * 0.80) * 250 * G; n = W.unit(f * 0.55 + u * 0.2 + s * e * 0.8); w.ring(c, n, 48, 22, 18, 12, GOLD); w.plate(c, n, UP, (56, 16, 56), W.BLUE); w.plate(c + n * 15, n, UP, (20, 10, 20), GOLD)
    w.part = "bent television aerial"
    c = H + (f * 400 - u * 40) * G; ax = W.unit(u * 1.0 + s * 0.25 - f * 0.12); w.rod([c - ax * 260, c, c + ax * 170, c + ax * 240 + f * 60], 19, 19, 62, JADE, normal=u)
    for q, x in enumerate((-230, -160, -90, 95, 165)):
        L = 190 - 18 * q; w.rod([c + ax * x * 0.85 - f * L * 0.5 + s * (20 * (q % 2)), c + ax * x * 0.85 + f * L * 0.5], 14, 14, 50, JADE, normal=s)
    w.part = "foot"
    for e in (-1, 1):
        b = np.array([150.0 * e, FL + 14, 250.0]); w.rod([np.array([150.0 * e, -490.0, 170.0]), b + UP * 60 - Z * 20, b], 36, 36, 56, W.BLUE, normal=X)
        for g in (0.75, 1.57, 2.4, 4.71):
            v = on_(g, 0, 1); w.rod([b + v * 14, b + v * 84 + UP * 10, b + v * (150 if g < 4 else 110)], 28, 26, 44, W.BLUE, normal=UP, taper=lambda t: 1.2 - 0.7 * t)


def small(w, c, f, k, back=False):
    s = np.cross(UP, f); u = UP
    if back:
        u = -UP; c = c + UP * 104 * k
    for o in W.fibonacci(46):
        w.plate(c + u * 62 * k + (f * o[0] * 1.5 + u * (o[1] + 0.45 * o[0]) + s * o[2]) * 44 * k, W.unit(f * o[0] / 1.5 + u * o[1] + s * o[2]), W.unit(f + u * 0.45), (25 * k, 9 * k, 25 * k), RUBY)
    h = c + u * 124 * k + f * 74 * k; ball(w, h, 27 * k, UP, RUBY, 17 * k, 9 * k); w.rod([h + f * 26 * k, h + f * 62 * k - u * 8 * k], 15 * k, 17 * k, 18 * k, JADE, normal=UP); w.plate(c - f * 104 * k + u * 26 * k, u, W.unit(-f - u * 0.4), (40 * k, 9 * k, 76 * k), RUBY)
    for e in (-1, 1):
        w.rod([c + s * 15 * e * k + u * 26 * k, c + s * 15 * e * k + u * 4 * k + (f * 5 if not back else f * 0)], 7 * k, 7 * k, 20 * k, GOLD, normal=f); w.plate(h + f * 18 * k + s * 21 * e * k + u * 8 * k, s, UP, (8 * k, 6 * k, 8 * k), GOLD)


def tower(w):
    n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        keep = 21 <= k <= 29; H = 11 if keep else 6
        if k in (21, 29):
            H = 13
        for j in range(H):
            y = -650 + 92 * j; R = min(1030, math.sqrt(1125 ** 2 - (abs(y) + 48) ** 2) - 14)
            if keep and k % 2 == 0 and j in (4, 7):
                w.part = "window of the white tower"; w.rod([on_(a, y - 34, R - 6), on_(a, y + 40, R - 6)], 40, 12, 72, GOLD, normal=o); continue
            if not keep and k % 3 == 0 and j == 3:
                w.part = "arrow slit"; w.plate(on_(a, y, R - 4), o, UP, (16, 14, 80), JADE); continue
            w.part = "white tower" if keep else "old stone wall"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.96, 9 if keep else 14, 88), GOLD if keep and (j + k) % 2 else W.BLUE)
        top = -650 + 92 * H; R = min(1030, math.sqrt(1125 ** 2 - (abs(top) + 60) ** 2) - 18); w.part = "battlement"
        for e in (-1, 1):
            w.plate(on_(a + e * math.pi / n * 0.52, top - 6, R), o, UP, (54, 20, 60), W.BLUE)
        if k in (21, 29, 24, 26):
            w.part = "gold flag"; b = on_(a, top + 20, R - 30); w.rod([b, b + UP * 110], 9, 9, 52, W.BLUE, normal=o)
            for i in range(3):
                w.plate(b + UP * 88 + np.cross(UP, o) * (24 + 34 * i) + o * 6 * math.sin(1.5 * i), o, UP, (32, 7, 44 - 6 * i), GOLD)
    w.part = "green"
    for R in range(80, 850, 82):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 82) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (90, 13, 77), JADE if (k * 7 + R // 82) % 11 == 0 else W.BLUE)
    for q in range(6):
        a = -0.12 - q * 0.56; c = on_(a, FL, 850); f = -on_(a, 0, 1); s = np.cross(UP, f); t = (JADE, GOLD)[q % 2]
        w.part = "little house with a name on it"
        for e in (-1, 1):
            w.plate(c + s * 52 * e + UP * 62 + f * 50, f, UP, (32, 14, 118), t); w.plate(c + s * 70 * e + UP * 62, s, UP, (92, 13, 118), t)
            w.plate(c + s * 42 * e + UP * 150 + f * 4, W.unit(UP + s * 0.75 * e), W.unit(s * e - UP * 0.75), (128, 14, 104), RUBY)
        w.plate(c + UP * 112 + f * 66, f, s, (24, 10, 70), W.BLUE)
        if q != 2:
            w.plate(c + UP * 48 + f * 50, f, UP, (66, 10, 86), W.BLUE)
        else:
            w.plate(c + UP * 48 + f * 88 + s * 50, W.unit(s + f * 0.3), UP, (66, 10, 86), W.BLUE)
    w.part = "raven that counts"
    for x, z, a, k in ((-330, 720, 1.1, 1.0), (330, 700, 2.0, 1.0), (640, 330, 2.6, 1.1), (-300, -640, -1.0, 1.0)):
        small(w, np.array([float(x), FL, float(z)]), on_(a, 0, 1), k)
    w.part = "raven playing dead"
    small(w, np.array([500.0, FL, 600.0]), W.unit(X * -0.8 + Z * 0.3), 1.0, True)
    w.part = "man who has to count them"
    p, f, u, s = man(w, np.array([-610.0, FL, 480.0]), W.unit(X * 0.5 + Z), RUBY, 1.1, GOLD, ((0.7, 1.6), (0.5, 1.1)), W.BLUE); w.ring(p(0, 372, 0), u, 74, 10, 28, 15, JADE)
    for j in range(2):
        w.ring(p(0, 388 + 26 * j, 0), u, 42, 25, 14, 10, JADE if j else GOLD)
    for j in range(4):
        w.plate(p(0, 120 + 44 * j, 62), f, u, (15, 9, 36), GOLD)
    w.part = "plate of biscuits"
    c = np.array([-440.0, FL, 640.0]); w.ring(c + UP * 8, UP, 48, 10, 24, 13, W.BLUE)
    for q in range(8):
        w.plate(c + UP * (18 + 9 * (q // 3)) + on_(2.4 * q, 0, 24), W.unit(UP + on_(q, 0, 0.3)), on_(q, 0, 1), (22, 7, 30), GOLD)


def build(w):
    raven(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "body with its feathers fluffed up", "beard of long feathers", "folded wing", "tail", "head", "beak", "eye", "bent television aerial", "foot", "white tower", "old stone wall", "window of the white tower", "arrow slit", "battlement", "gold flag", "green", "little house with a name on it", "raven that counts", "raven playing dead", "man who has to count them", "plate of biscuits")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Castlecut", "cytoplasm": ("Coronation", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Bear", "element": "Charge", "count": 4},
    {"species": "Kestrel", "element": "Space", "count": 4},
]
HIVES = []
