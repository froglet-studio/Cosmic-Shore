"""A concert hall in Vienna, at half past nine at night, with a smell of leeks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "vegorchestra"
SEED = 5375
NAME = "Afterwards Everybody Gets Soup"
DESCRIPTION = "They go to the market in the morning, and then there is a great deal of drilling. A carrot makes a flute, if you take the middle out. A cucumber with a pepper on the end of it is very nearly a trumpet. You can play two leeks like a violin, and it sounds like a door, and there is a piece for that. The big drum is a pumpkin, and it has to be tapped at both ends to find out which is the good one. By the interval everything has begun to go soft, and the notes slide down, so they play the fast ones first. A new orchestra has to be made every time, since nothing will keep. The bits that come out go into the pot, and at the end so does the orchestra, and everybody in the audience gets a bowl. It has been going since 1998. The core is a cabbage. It has got the slow movement."
ORIGIN = {
    "maker": "eleven musicians and a cook",
    "today": "play the fast ones first",
    "needs": "a cabbage as big as a room with all its leaves curling, a stage of boards, players with a carrot flute and a cucumber trumpet and two leeks for a violin and a celery bassoon and a marrow for a double bass, a pumpkin drum with sticks, a rack of radishes hung up like bells, a conductor with a spring onion, a table with a drill and a heap of shavings, a very big pot with a cook on a stool and a ladle, notes going up in peas, rows of people waiting, a rabbit in the front row who has been very good so far, two boxes with important people in them, curtains, a chandelier of garlic, a snail who has come in on a lettuce, a man asleep in his seat, a crate from the market, and a bowl for everybody",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
STAGE = -560.0
HALL = -690.0


def cabbage(w):
    """Leaves that wrap round one another, each with a thick pale rib and a curly edge."""
    def leaf(axis, turn, R, size, T, curl):
        a = W.unit(axis); s = W.unit(np.cross(a, UP) + 0.001 * X); u = np.cross(s, a); g = s * math.cos(turn) + u * math.sin(turn); h = np.cross(a, g)
        for i in range(-4, 5):
            for j in range(-4, 5):
                x, y = i / 4.0, j / 4.0; wide = math.sqrt(max(0, 1 - (0.9 * y - 0.1) ** 2)) * 1.05
                if abs(x) > wide:
                    continue
                d = W.unit(a + (h * x + g * y) * size); edge = abs(x) > wide - 0.27 or j == 4; r = R + curl * max(0, y) ** 2 + 13 * abs(x) + (15 * math.sin(4.1 * i + 2.7 * j) if edge else 0); w.part = "rib of a leaf" if i == 0 else "curly edge of a leaf" if edge else "cabbage leaf"; k = R * size / 4.0
                w.plate(d * r, W.unit(d - g * 0.30 * max(0, y) + h * 0.10 * x + (0.3 * h * math.sin(3 * i + 5 * j) if edge else 0)), W.unit(g + h * 0.35 * x - d * (d @ (g + h * 0.35 * x))), (k * 0.88 if i else k * 0.5, 13 if i else 20, k * 0.92), W.BLUE if i == 0 else GOLD if edge and (i + j) % 3 == 0 else T)
                if i and not edge and (i + j) % 2 == 0 and j < 3:
                    w.part = "vein"; w.plate(d * (r + 21), d, W.unit(g + h * 0.8 * math.copysign(1, x)), (6, 8, k * 0.7), W.BLUE)
    for q in range(7):
        t = math.tau * q / 7 + 0.3; leaf(np.array([math.cos(t), 0.62 * (-1) ** q, math.sin(t)]), math.pi / 2 + 0.2 * (-1) ** q, 490, 0.72, JADE if q % 2 else W.BLUE, 28)
    leaf(np.array([0.05, 1.0, 0.1]), 0.4, 492, 0.72, JADE, 10); leaf(np.array([0.05, -1.0, 0.1]), 0.4, 492, 0.72, JADE, 10)
    for q in range(6):
        t = math.tau * q / 6 + 0.52; leaf(np.array([math.cos(t), -0.12, math.sin(t)]), math.pi / 2 + 0.25 * math.sin(q), 552, 0.64, JADE if q % 2 else W.BLUE, 95)


def carrot(w, a, g, L, R, T=GOLD, name="carrot", tuft=True):
    w.part = name; n = max(3, int(L / 30)); g = W.unit(g)
    for k in range(n):
        t = (k + 0.5) / n; w.ring(a + g * L * t, g, R * (1 - 0.72 * t), L / n - 4, 8, max(5, int(R * (1 - 0.72 * t) / 3.4)), T)
    if tuft:
        for q in range(4):
            b = math.tau * q / 4; o = W.unit(np.cross(g, UP) + 0.01 * X); o = o * math.cos(b) + np.cross(g, o) * math.sin(b); w.plate(a - g * 24 + o * 10, o, W.unit(-g + o * 0.5), (9, 6, 44), JADE)


def hall(w):
    w.part = "stage"
    for i in range(-10, 11):
        for j in range(9):
            x = 72.0 * i; z = 60.0 + 58 * j
            if math.hypot(x, z) < 800:
                w.plate(np.array([x, STAGE - 10, z]), UP, Z, (68, 14, 54), GOLD if (i + (j // 2)) % 5 == 0 else W.BLUE)
    w.part = "front of the stage"
    for i in range(-10, 11):
        for k in range(2):
            w.plate(np.array([66.0 * i, STAGE - 52 - 60 * k, 560.0]), Z, UP, (60, 14, 54), RUBY if i % 2 else W.BLUE)
    w.part = "floor of the hall"
    for i in range(-10, 11):
        for j in range(5):
            x, z = 72.0 * i, 600.0 + 66 * j
            if math.hypot(math.hypot(x, z), HALL) < 1160:
                w.plate(np.array([x, HALL - 10, z]), UP, X, (62, 13, 68), W.BLUE if (i + j) % 3 else RUBY)
    w.part = "curtain"
    for e in (-1, 1):
        for q in range(9):
            x = (650 + 48 * q) * e; z = 130 - 52 * q + 26 * (q % 2)
            for k in range(19):
                y = -500 + 66 * k; p = np.array([x - 0.00006 * (y - 100) ** 2 * e, y, z])
                if np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(np.array([0.55 * (-1) ** q, 0, 1.0])), UP, (52, 14, 62), GOLD if k == 0 else RUBY if q % 3 else W.BLUE)
    w.part = "chandelier of garlic"; c = np.array([0.0, 840.0, 380.0]); w.ring(c, UP, 150, 20, 17, 26, GOLD); w.rod([c + UP * 20, c + UP * 110], 9, 9, 40, GOLD, normal=Z)
    for q in range(4):
        w.rod([c + on_(math.pi / 2 * q, 0, 142), c + UP * 90], 6, 6, 40, GOLD, normal=Z)
    for q in range(9):
        p = c + on_(math.tau * q / 9, -46, 150)
        for m in range(6):
            b = math.tau * m / 6; o = on_(b, 0, 1); w.plate(p + o * 19, W.unit(o - UP * 0.2), UP, (20, 13, 42), W.BLUE)
        w.plate(p + UP * 32, X, UP, (8, 8, 28), W.BLUE); w.plate(p - UP * 26, UP, X, (14, 8, 14), RUBY)
    w.part = "box with important people"
    for e in (-1, 1):
        for k in range(2):
            c = np.array([770.0 * e, -120.0 + 300 * k, 430.0 - 60 * k]); f = W.unit(np.array([-0.8 * e, 0, 0.25])); s = np.cross(UP, f)
            w.plate(c - UP * 6, UP, s, (110, 14, 190), W.BLUE)
            for q in range(5):
                w.plate(c + f * 58 + s * 38 * (q - 2) + UP * 24, W.unit(f - UP * 0.2), UP, (35, 13, 60), RUBY if q % 2 else GOLD)
            for q in range(3):
                w.part = "important person"; folk(w, c + s * 58 * (q - 1), f, (JADE, W.BLUE, RUBY)[(q + k) % 3], 0.95, GOLD, ((0.4, 0.5), (0.4, 0.1)), W.BLUE); w.part = "box with important people"


def orchestra(w):
    y = STAGE; look = lambda x, z: W.unit(np.array([-x * 0.5, 0, 700.0 - z * 0.3]))
    seat = [(-560, 330), (-440, 420), (-300, 500), (300, 500), (440, 420), (560, 330), (-620, 180), (620, 180)]
    for q, (x, z) in enumerate(seat):
        c = np.array([float(x), y, float(z)]); f = look(x, z); s = np.cross(UP, f); w.part = "player"; folk(w, c, f, W.BLUE if q % 2 else JADE, 1.35, GOLD, ((0.7, 0.8), (0.7, 0.4)), RUBY if q % 2 else W.BLUE); m = c + UP * 152 + f * 40
        if q in (0, 5):
            carrot(w, m + s * 10, W.unit(s * 0.9 + f * 0.6 - UP * 0.1), 150, 19, GOLD, "carrot flute"); w.part = "hole in the flute"
            for h in range(4):
                w.plate(m + s * 10 + W.unit(s * 0.9 + f * 0.6 - UP * 0.1) * (40 + 22 * h) + UP * 21, UP, f, (8, 6, 8), RUBY)
        elif q in (1, 4):
            w.part = "cucumber trumpet"; g = W.unit(f + UP * 0.15)
            for k in range(5):
                w.ring(m + g * (14 + 30 * k), g, 18, 26, 9, 8, JADE)
            w.part = "pepper on the end"
            for k in range(3):
                w.ring(m + g * (166 + 24 * k), g, 32 + 11 * k, 22, 11, 11, RUBY)
        elif q == 2:
            w.part = "leek violin"; g = W.unit(s * 0.8 + f * 0.7 - UP * 0.2); a = c + UP * 128 + f * 30
            for k in range(6):
                w.ring(a + g * (30 * k), g, 13 + 1.5 * k, 26, 8, 7, W.BLUE if k < 3 else JADE)
            for t in (-1, 1):
                w.plate(a + g * 196 + s * 16 * t, UP, W.unit(g + s * 0.3 * t), (20, 6, 66), JADE)
            b = a + g * 70 + UP * 27; h = W.unit(np.cross(g, UP) + UP * 0.2); w.rod([b - h * 90, b + h * 90], 13, 13, 30, W.BLUE, normal=UP); w.plate(b + h * 116, UP, h, (30, 6, 50), JADE)
        elif q == 3:
            w.part = "celery bassoon"; a = c + UP * 40 + f * 56 + s * 26; g = W.unit(UP + s * 0.2)
            for k in range(7):
                for t in (-1, 0, 1):
                    w.plate(a + g * 34 * k + s * 13 * t + f * 5 * abs(t), W.unit(f - s * 0.4 * t), g, (12, 9, 31), JADE if (k + t) % 3 else W.BLUE)
            for t in range(5):
                w.plate(a + g * 262 + s * 21 * (t - 2), f, W.unit(g + s * 0.35 * (t - 2)), (24, 6, 48), JADE)
        elif q == 6:
            w.part = "marrow double bass"; a = c + UP * 78 + f * 70
            for k in range(7):
                R = 46 * math.sqrt(1 - (k / 3.0 - 1) ** 2 * 0.8); w.ring(a + UP * 26 * (k - 3), UP, R, 22, 12, 12, JADE if k % 2 else W.BLUE)
            w.rod([a + UP * 88, a + UP * 220], 18, 14, 40, GOLD, normal=f)
            for t in (-1, 0, 1):
                w.plate(a + UP * 90 + f * 52 + s * 9 * t, f, UP, (3, 3, 210), W.BLUE)
        else:
            w.part = "radishes hung up like bells"; a = c + f * 80
            for t in (-1, 1):
                w.plate(a + s * 104 * t + UP * 88, f, UP, (13, 13, 176), W.BLUE)
            w.plate(a + UP * 180, UP, s, (13, 13, 230), GOLD)
            for t in range(5):
                p = a + UP * (128 - 6 * t) + s * 40 * (t - 2); w.ring(p, UP, 15, 30, 9, 7, RUBY); w.plate(p - UP * 22, UP, s, (13, 13, 13), RUBY); w.plate(p + UP * 27, f, UP, (9, 5, 26), JADE)
    w.part = "pumpkin drum"; c = np.array([-150.0, y + 84, 520.0])
    for i in range(70):
        v = 1 - 2 * (i + 0.5) / 70; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), 0.86 * v, q * math.sin(a)])
        if d[2] < 0.72:
            w.plate(c + d * 88 * (0.93 + 0.07 * abs(math.sin(4 * a))), W.unit(d), W.unit(np.cross(d, X) + 0.01 * UP), (31, 12, 34), GOLD)
    w.ring(c + Z * 66, Z, 62, 15, 9, 17, RUBY); w.plate(c + Z * 62, Z, UP, (82, 7, 82), W.BLUE); w.part = "drummer"; folk(w, c + np.array([128.0, -84, -20]), W.unit(np.array([-1.0, 0, 0.5])), RUBY, 1.3, GOLD, ((0.8, 1.0), (0.8, 0.5)), W.BLUE); w.part = "conductor with a spring onion"; c = np.array([40.0, HALL, 640.0])
    for k in range(3):
        w.plate(c + UP * (16 + 30 * k), UP, X, (110 - 16 * k, 27, 120 - 16 * k), GOLD if k % 2 else RUBY)
    c = c + UP * 92; folk(w, c, -Z, W.BLUE, 1.4, GOLD, ((0.2, 1.2), (0.6, 0.9)), RUBY); w.rod([c + np.array([-56.0, 200, -20]), c + np.array([-84.0, 270, -46])], 8, 8, 34, W.BLUE, normal=Z); w.plate(c + np.array([-92.0, 296, -56]), Z, W.unit(UP - X * 0.3), (13, 6, 46), JADE)
    w.part = "note made of peas"
    for q in range(13):
        a = math.pi * (0.06 + 0.88 * q / 12); p = np.array([770 * math.cos(a), 160 + 560 * math.sin(a) + 34 * (-1) ** q, 470 - 60 * abs(math.cos(a))])
        if np.linalg.norm(p) > 1100 or np.linalg.norm(p) < 600:
            continue
        T = JADE if q % 3 else GOLD
        for m in range(7):
            b = math.tau * m / 6; w.plate(p + (np.array([math.cos(b), math.sin(b) * 0.8, 0]) * 21 if m < 6 else 0), Z, UP, (16, 15, 16), T)
        for m in range(4):
            w.plate(p + np.array([26.0, 20 + 22 * m, 0]), Z, UP, (13, 13, 15), T)
        for m in range(2 if q % 2 else 0):
            w.plate(p + np.array([44.0 + 18 * m, 82 - 11 * m, 0]), Z, UP, (14, 13, 14), T)


def kitchen(w):
    w.part = "pot for the soup"; c = np.array([540.0, HALL + 4, 680.0])
    for k in range(4):
        w.ring(c + UP * (24 + 44 * k), UP, 96, 40, 16, 20, W.BLUE if k % 3 else JADE)
    w.ring(c + UP * 182, UP, 102, 14, 24, 20, GOLD); w.part = "soup"
    for i in range(26):
        v = (i + 0.5) / 26; R = 82 * math.sqrt(v); a = 2.399963 * i; w.plate(c + np.array([R * math.cos(a), 158 + 5 * (i % 2), R * math.sin(a)]), UP, X, (25, 9, 25), (GOLD, JADE, RUBY)[i % 3])
    w.part = "steam"
    for k in range(9):
        w.ring(c + np.array([26 * math.sin(k), 230 + 44 * k, 10 * math.cos(k) - 14 * k]), UP, 22 + 5 * k, 15, 8, 8, W.BLUE)
    w.part = "cook on a stool"; p = c + np.array([-150.0, 0, -20]); w.plate(p + UP * 40, UP, X, (56, 74, 56), GOLD); p = p + UP * 78; folk(w, p, W.unit(np.array([1.0, 0, 0.3])), W.BLUE, 1.25, GOLD, ((0.8, 0.9), (0.4, 0.1)), W.BLUE); w.ring(p + UP * 178, UP, 23, 44, 9, 9, W.BLUE); w.rod([p + np.array([58.0, 150, 14]), p + np.array([110.0, 200, 16]), p + np.array([140.0, 90, 18])], 9, 9, 36, GOLD, normal=Z); w.part = "table with a drill"; c = np.array([-500.0, HALL, 670.0]); w.plate(c + UP * 92, UP, X, (110, 14, 230), W.BLUE)
    for ex in (-1, 1):
        for ez in (-1, 1):
            w.plate(c + np.array([98.0 * ex, 42, 40.0 * ez]), X, UP, (14, 14, 84), RUBY)
    w.plate(c + np.array([20.0, 128, 0]), Z, X, (30, 27, 74), RUBY); w.plate(c + np.array([44.0, 112, 0]), Z, UP, (24, 20, 24), RUBY); w.plate(c + np.array([-34.0, 128, 0]), Z, X, (9, 9, 34), GOLD); carrot(w, c + np.array([-60.0, 128, 0]), -X, 110, 21, GOLD, "carrot being drilled", False); w.part = "shaving"; r = np.random.default_rng(5)
    for q in range(70):
        a = r.uniform(0, math.tau); h = r.uniform(0, 1); R = 86 * (1 - h) * math.sqrt(r.uniform(0, 1)); w.plate(c + np.array([130 + R * math.cos(a), 6 + 62 * h, 60 + R * math.sin(a)]), W.unit(r.normal(0, 1, 3) + UP), W.unit(r.normal(0, 1, 3)), (10, 4, 28), (GOLD, JADE, GOLD, RUBY)[q % 4])
    w.part = "crate from the market"; c = np.array([-400.0, HALL + 4, 790.0])
    for e in (-1, 1):
        for k in range(3):
            w.plate(c + Z * 46 * e + UP * (14 + 25 * k), Z, X, (20, 8, 130), GOLD); w.plate(c + X * 66 * e + UP * (14 + 25 * k), X, Z, (20, 8, 84), GOLD)
    for q in range(5):
        w.ring(c + np.array([24.0 * q - 48, 74 + 6 * (q % 2), 8 * (-1) ** q]), Z, 17, 28, 9, 7, (RUBY, JADE, GOLD)[q % 3])


def audience(w):
    y = HALL; w.part = "person with a bowl"
    for j in range(2):
        for q in range(11):
            x = -330 + 66.0 * q + 30 * j; z = 760.0 + 70 * j
            if abs(x - 40) < 62 and j == 0:
                continue
            c = np.array([x, y, z]); sleepy = q == 8 and j == 0; w.part = "man asleep in his seat" if sleepy else "person with a bowl"; folk(w, c, -Z, (JADE, RUBY, W.BLUE, GOLD)[(q + 2 * j) % 4], 0.85 + 0.07 * (q % 3), GOLD, ((0.5, 0.1), (0.5, 0.1)), W.BLUE)
            if not sleepy:
                w.part = "bowl"; w.ring(c + UP * 62 - Z * 38, UP, 15, 11, 7, 8, W.BLUE if (q + j) % 2 else GOLD)
    w.part = "rabbit who has been good so far"; c = np.array([40.0, y, 800.0]); w.plate(c + UP * 34, UP, Z, (44, 54, 42), W.BLUE); w.plate(c + UP * 80 - Z * 5, UP, Z, (36, 34, 38), W.BLUE)
    for e in (-1, 1):
        w.plate(c + UP * 124 + X * 11 * e, Z, W.unit(UP + X * 0.12 * e), (13, 8, 54), W.BLUE); w.plate(c + UP * 124 + X * 11 * e + Z * 7, Z, W.unit(UP + X * 0.12 * e), (6, 5, 40), RUBY)
    w.ring(c + UP * 20 + Z * 27, Z, 9, 12, 8, 6, W.BLUE); w.part = "snail on a lettuce"; c = np.array([150.0, STAGE + 2, 540.0])
    for q in range(8):
        b = math.tau * q / 8; o = on_(b, 0, 1); w.plate(c + o * 30 + UP * (16 + 7 * (q % 2)), W.unit(UP - o * 0.8), o, (27, 6, 38), JADE)
    for k in range(3):
        w.ring(c + UP * 48 + X * 4 * k, Z, 9 + 9 * k, 15, 7, 6 + 3 * k, GOLD if k % 2 else RUBY)
    w.plate(c + UP * 26 - X * 24, UP, X, (13, 10, 50), W.BLUE)


def build(w):
    cabbage(w)
    hall(w)
    orchestra(w)
    kitchen(w)
    audience(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cabbage leaf", "curly edge of a leaf", "rib of a leaf", "vein", "stage", "front of the stage", "floor of the hall", "curtain", "chandelier of garlic", "box with important people", "important person", "player", "carrot flute", "hole in the flute", "cucumber trumpet", "pepper on the end", "leek violin", "celery bassoon", "marrow double bass", "radishes hung up like bells", "pumpkin drum", "drummer", "conductor with a spring onion", "note made of peas", "pot for the soup", "soup", "steam", "cook on a stool", "table with a drill", "carrot being drilled", "shaving", "crate from the market", "person with a bowl", "man asleep in his seat", "bowl", "rabbit who has been good so far", "snail on a lettuce")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Allotment", "membrane": "Orchestra", "cytoplasm": ("Chilli", "streams"), "sky": "Chapel"}
FLORA = [
    {"species": "Carrot", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Helix", "element": "Mass", "count": 2},
    {"species": "Hare", "element": "Time", "count": 4},
    {"species": "Ailurus", "element": "Charge", "count": 2},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
