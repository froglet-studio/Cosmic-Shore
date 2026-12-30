"""An army camp below the Khyber pass, in 1898, on the morning after a dinner."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "lurchedat"
SEED = 5196
NAME = "It Lurched at an Officer"
DESCRIPTION = "The officer had had a very good dinner. He was walking home across the grass, on his own, at about one in the morning, not in a straight line, and the tree lurched at him. He saw it do it. He told it to stand still. It did not. It lurched again. So he shouted for the sergeant, and he said, sergeant, arrest that tree. And the sergeant looked at the officer, and he looked at the tree, and he had been in the army for nineteen years. He went and got the chains. In the morning the officer came out and had a look, and he went red, and he did not say anything, and because he did not say anything nobody could take them off. Then he was sent somewhere else. The next officer asked about it, and was told that it was orders. That was a hundred and twenty years ago, and there is a different country there now, and it is a different army. The chains are still on. They have put up a sign for it that says, I am under arrest. People come and stand next to it to have a photograph. It is a banyan, so it puts down a new leg every few years, a bit further off. It is now quite a long way from where it was. The sergeant did say that it might do that. The core is the tree. It would like it to be written down that it was the officer who lurched."
ORIGIN = {
    "maker": "a sergeant who had been in the army for nineteen years",
    "today": "if nobody says stop then it is still orders",
    "needs": "an enormous old fig tree with a round trunk, wound round and round with heavy iron chains and a padlock as big as a cart, a crown of leaves over everything, roots hanging down from the branches like ropes and some of them grown into legs, a wooden sign in front, a small ring of soldiers in red coats guarding it with their rifles on their shoulders, one of them asleep standing up, an officer with a big moustache holding his head, a table from last night with bottles on it and one chair fallen over, white tents, a flag, some monkeys sitting on the chains, brown hills with a fort on top, and a kite going round",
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


def link(w, c, t, n, a, b, thick, team, m=10):
    """one link of a chain: long axis t, flat to n"""
    s = np.cross(n, t); pts = [c + t * a * math.cos(math.tau * i / m) + s * b * math.sin(math.tau * i / m) for i in range(m)]
    for i in range(m):
        p, q = pts[i], pts[(i + 1) % m]; v = q - p; w.plate((p + q) / 2, n, W.unit(v), (thick, thick, float(np.linalg.norm(v)) * 0.94), team)


def tree(w):
    """It would like it to be written down that it was the officer who lurched."""
    r = np.random.default_rng(4)
    w.part = "bark"
    n = 40
    for k in range(n):
        a = math.tau * k / n; j0 = -11
        for j in range(j0, 12):
            h = j * 7.9 / 57.3; R = 488 + (16 if k % 4 == 0 else 6 * ((k + j) % 2)); rr = R * math.cos(h)
            if rr < 110 or (rr < 270 and k % 2):
                continue
            wd = math.tau * rr / n * (1.88 if rr < 270 else 0.92); o = on_(a, 0, 1) * math.cos(h) + UP * math.sin(h); w.plate(o * R, o, UP * math.cos(h) - on_(a, 0, 1) * math.sin(h), (wd, 14, R * 7.9 / 57.3 * 0.94), RUBY if k % 4 == 0 else W.BLUE)
    w.part = "chain"
    for q, (tilt, turn, off) in enumerate(((0.42, 0.0, 60.0), (-0.42, 0.0, 60.0), (0.05, 0.5, -290.0))):
        ax = W.unit(UP + X * tilt * (1 if q < 2 else 0.2) + Z * 0.10); e1 = W.unit(Z - ax * (Z @ ax)); e2 = np.cross(ax, e1); R = math.sqrt(574 ** 2 - off ** 2) if q == 2 else 574 + 34 * q; m = int(math.tau * R / 116); m += m % 2
        for i in range(m):
            g = math.tau * (i + 0.5) / m; c = ax * off * (1 if q == 2 else 0) + (e1 * math.cos(g) + e2 * math.sin(g)) * R; t = -e1 * math.sin(g) + e2 * math.cos(g); o = W.unit(c); o = W.unit(o - t * (o @ t))
            if q < 2 and min(g, math.tau - g) < 0.28:
                continue
            link(w, c, t, o if i % 2 else np.cross(o, t), 76, 34, 20, GOLD)
    w.part = "padlock"
    c = np.array([0.0, -70.0, 640.0])
    for i in range(5):
        for j in range(4):
            if (i, j) in ((2, 1), (2, 2)):
                continue
            w.plate(c + X * 47 * (i - 2) + UP * 47 * (j - 1.5), Z, UP, (45, 60, 45), GOLD)
    w.plate(c + UP * 34 + Z * 6, Z, UP, (36, 30, 30), RUBY); w.plate(c - UP * 16 + Z * 6, Z, UP, (18, 30, 58), RUBY)
    w.rod([c + UP * 104 + np.array([72 * math.cos(g), 104 * math.sin(g), -6.0]) for g in np.linspace(0, math.pi, 9)], 32, 32, 40, JADE, normal=Z)


def crown(w):
    r = np.random.default_rng(9)
    w.part = "branch"; tips = []
    for k in range(13):
        a = math.tau * k / 13 + 0.2; R = (760, 900, 830)[k % 3]; y = (600, 520, 660)[k % 3]
        if math.sin(a) > 0.80:
            R = 640
        p0 = on_(a, 400, 380); p1 = on_(a + 0.06, y - 40, R * 0.66); p2 = on_(a + 0.1, y, R); w.rod([p0, (p0 + p1) / 2 + UP * 24, p1, p2], 62, 58, 74, RUBY, normal=np.cross(on_(a, 0, 1), UP), taper=lambda t: 1.25 - 0.8 * t); tips.append((a, p1, p2))
    w.part = "leaves"
    for q, (a, p1, p2) in enumerate(tips):
        for c0, m, rad in ((p1 + UP * 100, 40, 168), (p2 + UP * 40, 46, 176)):
            for i, o in enumerate(W.fibonacci(m)):
                c = c0 + o * np.array([1, 0.56, 1]) * rad * (0.85 + 0.2 * r.random())
                if np.linalg.norm(c) < 1120 and o[1] > -0.75:
                    w.plate(c, W.unit(o + UP * 0.4 + r.normal(size=3) * 0.2), W.unit(np.cross(o, r.normal(size=3))), (50, 9, 78), JADE)
    w.part = "leaves on top"
    for o in W.fibonacci(420):
        if o[1] > 0.80:
            w.plate(o * (640 + 150 * r.random()), W.unit(o + r.normal(size=3) * 0.25), W.unit(np.cross(o, r.normal(size=3))), (56, 9, 86), JADE)
    w.part = "root that hangs down"
    for k in range(46):
        a = 0.86 - (k + 0.5) * (math.pi + 1.72) / 46 + 0.05 * math.sin(9 * k); R = 690 + 190 * ((k * 0.618) % 1); y0 = 470; leg = k % 4 == 1; y1 = FL + 6 if leg else 330 - 620 * ((k * 0.414) % 1); m = 11 if leg else 6; th = 33 if leg else 13
        w.rod([on_(a + 0.02 * math.sin(i * 1.1 + k), y0 + (y1 - y0) * i / m, R) for i in range(m + 1)], th, th, 104 if leg else 90, RUBY if leg else W.BLUE, normal=X, taper=(lambda t: 0.7 + 0.8 * t * t) if leg else (lambda t: 1.2 - 0.6 * t))


def camp(w):
    w.part = "grass and dust"
    for R in range(80, 900, 86):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 86) % 2)) / m
            if math.hypot(R + 42, FL - 20) < 1130:
                w.plate(on_(a, FL - 13 + 5 * math.sin(3 * a + R), R), UP, on_(a, 0, 1), (90, 13, 80), W.BLUE)
    w.part = "soldier on guard"
    for k in range(12):
        a = 1.10 - k * (math.pi + 2.2) / 11; f = on_(a, 0, 1); q = k == 3
        p, fw, u, s = man(w, on_(a, FL, 600 if math.sin(a) < 0.5 else 640), f, RUBY, 0.72, GOLD, ((0.2, 0.2), (0.35, 0.9)), W.BLUE)
        w.rod([p(70, 150, 40), p(64, 480, 0)], 12, 14, 80, JADE, normal=fw); w.ring(p(0, 372, 0), u, 44, 26, 13, 9, W.BLUE); w.plate(p(0, 402, 0), u, fw, (44, 34, 44), W.BLUE)
    w.part = "officer with a headache"
    p, f, u, s = man(w, np.array([-600.0, FL, 560.0]), W.unit(X * 0.35 + Z), GOLD, 0.85, W.BLUE, ((0.9, 2.3), (0.9, 2.3)), W.BLUE)
    for e in (-1, 1):
        w.rod([p(0, 318, 52), p(28 * e, 314, 60), p(54 * e, 332, 52)], 13, 16, 26, RUBY, normal=f)
    w.part = "sign"
    c = np.array([470.0, FL, 640.0]); f = W.unit(Z - X * 0.25); s = np.cross(UP, f); w.rod([c + UP * 4, c + UP * 150], 24, 20, 72, RUBY, normal=f)
    for j in range(3):
        for i in range(4):
            w.plate(c + UP * (184 + 46 * j) + s * 58 * (i - 1.5), f, UP, (55, 14, 43), W.BLUE)
    for j, row in enumerate((1, 3, 2)):
        for i in range(2 * row):
            w.plate(c + UP * (276 - 46 * j) + s * 27 * (i - row + 0.5) + f * 13, f, UP, (15, 9, 22), RUBY)
    w.part = "table from last night"
    c = np.array([-700.0, FL, 330.0])
    for i in range(3):
        w.plate(c + UP * 96 + Z * 74 * (i - 1), UP, Z, (120, 14, 71), W.BLUE)
        w.rod([c + UP * 4 + Z * 74 * (i - 1), c + UP * 84 + Z * 74 * (i - 1)], 16, 16, 38, RUBY, normal=X)
    for i in range(6):
        b = c + UP * 106 + np.array([-34.0 + 60 * (i % 2), 0, -90 + 36 * i]); w.rod([b, b + UP * 40], 20, 20, 36, JADE, normal=X); w.plate(b + UP * 54, X, UP, (8, 8, 22), GOLD)
    w.part = "tent"
    for a in (-0.55, -1.12, -1.6, -2.1, -2.62):
        c = on_(a, FL, 830); f = -on_(a, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            for i in range(3):
                for j in range(3):
                    t = (j + 0.5) / 3; w.plate(c + s * e * 104 * (1 - t) + UP * 180 * t + f * 62 * (i - 1), W.unit(s * e * 180 + UP * 104), W.unit(UP * 180 - s * e * 104), (59, 9, 66), W.BLUE)
        w.rod([c + UP * 192 - f * 90, c + UP * 192 + f * 90], 15, 13, 58, GOLD, normal=UP)
    w.part = "monkey on the chain"
    for g, t in ((0.5, RUBY), (-0.62, RUBY), (0.05, RUBY)):
        c = np.array([math.sin(g) * 610, 210.0 + 60 * abs(g), math.cos(g) * 610]); f = on_(math.pi / 2 - g, 0, 1); s = np.cross(UP, f); ball(w, c + UP * 26, 30, UP, t, 18, 10); ball(w, c + UP * 76, 24, UP, t, 15, 8); w.plate(c + UP * 76 + f * 28, f, UP, (24, 6, 22), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 80 + f * 34 + s * 7 * e, f, UP, (5, 6, 7), GOLD); w.ring(c + UP * 80 + s * 30 * e, f, 10, 8, 7, 7, W.BLUE)
        w.rod([c - f * 28 + UP * 4, c - f * 40 - UP * 40, c - f * 24 - UP * 84], 8, 8, 26, t, normal=s)
    w.part = "hill with a fort"
    for q in range(17):
        a = 0.64 - q * (math.pi + 1.28) / 16; H = 150 + 90 * math.sin(2.3 * q) + 50 * (q % 2); 
        for j in range(int(3 + H // 60)):
            y = FL + 44 + 74 * j; R = min(1010, math.sqrt(1120 ** 2 - (abs(y) + 60) ** 2) - 16); wd = 190 * (1 - 0.13 * j); w.plate(on_(a, y, R), W.unit(-on_(a, 0, 1) + UP * 0.35), UP, (max(40, wd), 15, 80), W.BLUE)
    for q in (3, 13):
        a = 0.64 - q * (math.pi + 1.28) / 16; c = on_(a, -250, 990); f = -on_(a, 0, 1); s = np.cross(UP, f)
        for i in range(-2, 3):
            w.plate(c + s * 42 * i, f, UP, (40, 24, 84 + 50 * (abs(i) == 2)), GOLD)


def build(w):
    tree(w)
    crown(w)
    camp(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bark", "chain", "padlock", "branch", "leaves", "leaves on top", "root that hangs down", "grass and dust", "soldier on guard", "officer with a headache", "sign", "table from last night", "tent", "monkey on the chain", "hill with a fort")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Marquees", "membrane": "Canopy", "cytoplasm": ("Fanfare", "clumps"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Camel", "element": "Time", "count": 4},
    {"species": "Vulture", "element": "Charge", "count": 3},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
