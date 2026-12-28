"""The changing room at the top of a coal mine, with everybody's clothes in the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "clothesgoup"
SEED = 5140
NAME = "The Clothes Go Up and the Men Go Down"
DESCRIPTION = "There are no cupboards. You get a chain, and it goes up over a wheel in the roof and comes down again, and it has a hook on it and a number. You hang up everything that you came in, and you pull, and it all goes up to where it is warm, and there it stays until you come back. So there are four hundred men up there with nobody in them. When there is a draught they all turn round to look. You can tell who is down the hole by looking up. 212 is a wedding suit. He got the day wrong. 90 is somebody who hangs up a very good hat and nothing else, and nobody likes to ask. 88 has been up there since 1961. It only wants somebody to pull the chain, and there have been four new managers, and every one of them has been shown it, and every one of them has gone home and had a think. The tabby had her kittens in the pocket of 31. He came home in a towel for six weeks. The core is the soap. It came on a cart. It was square to begin with. It does the backs of six hundred men a day, and it was pale green, and by a quarter past two you would not know it. Everybody has to do the back of the man in front, and then turn round. Two of them have not spoken since a football match in 1974, and they do each other's backs beautifully."
ORIGIN = {
    "maker": "four hundred men, four hundred chains and one cake of soap",
    "today": "if you pull the chain then somebody's trousers go up to the roof",
    "needs": "a big light tiled room with a high roof that is packed with hanging clothes, coats and trousers and long johns and boots by the laces and good hats, each on its own hook and chain with a number, chains coming down the walls to a rail, benches, shower heads and water, two men doing each other's backs, a man with a black face and a lamp on his helmet pulling his chain, a cat in a coat pocket, a wedding suit with a flower in it, one very old coat with a cobweb on it, and in the middle a huge round cake of soap with letters stamped in it and foam all over the top",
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


FL = -735.0
ABC = {"S": [(1, 0.85), (0.6, 1), (0.1, 0.9), (0.05, 0.66), (0.5, 0.52), (0.95, 0.36), (0.9, 0.1), (0.4, 0), (0, 0.15)], "O": [(0.5, 1), (0.1, 0.82), (0, 0.5), (0.1, 0.18), (0.5, 0), (0.9, 0.18), (1, 0.5), (0.9, 0.82), (0.5, 1)],
       "A": [(0, 0), (0.25, 0.5), (0.5, 1), (0.75, 0.5), (1, 0)], "-": [(0.24, 0.36), (0.76, 0.36)], "P": [(0, 0), (0, 0.5), (0, 1)], "D": [(0.1, 1), (0.7, 0.98), (1, 0.76), (0.7, 0.5), (0.1, 0.48)]}


def soap(w):
    """It was square to begin with."""
    w.part = "soap"
    def skin_(x, y, d):
        if d[1] > 0.62 + 0.10 * math.sin(5 * x) + 0.05 * math.sin(11 * x):
            return W.BLUE
        return JADE
    coat(w, skin_, 1500, 490)
    w.part = "letters"
    for i, ch in enumerate(("S", "O", "A", "PD")):
        for z in ch + ("-" if ch == "A" else ""):
            w.rod([spot(FACE, 0.62 - 0.335 * i - 0.24 * a, -0.27 + 0.44 * b, 522)[0] for a, b in ABC[z]], 34, 34, 36, RUBY, normal=FACE)
    w.part = "edge of the stamp"
    for r_, t in ((1.0, GOLD), (0.90, GOLD)):
        n = 58
        for k in range(n):
            g = math.tau * (k + 0.5) / n; p = [spot(FACE, 0.86 * r_ * math.cos(g + e), -0.05 + 0.44 * r_ * math.sin(g + e), 517)[0] for e in (-0.05, 0.05)]
            w.plate((p[0] + p[1]) / 2, W.unit(p[0] + p[1]), W.unit(p[1] - p[0]), (18, 26, 0.92 * float(np.linalg.norm(p[1] - p[0]))), t)
    w.part = "foam"
    r = np.random.default_rng(9)
    for k in range(70):
        g = k * 2.39996; q = 0.86 * math.sqrt((k + 0.5) / 70); d = W.unit(np.array([math.sin(q) * math.cos(g), math.cos(q), math.sin(q) * math.sin(g)])); R = float(r.uniform(24, 62)); n = W.unit(FACE + d * 0.8)
        w.ring(d * (528 + R * 0.55), n, R, 14, 9, max(8, int(R / 3.4)), W.BLUE if k % 4 else JADE)
    for k in range(26):
        g = math.tau * k / 26; R = 30 + 16 * math.sin(3.3 * k); w.ring(np.array([math.cos(g) * 455, -330 - 12 * (k % 3), math.sin(g) * 455]), W.unit(np.array([math.cos(g), 0.3, math.sin(g)])), R, 14, 9, 10, W.BLUE)
    w.part = "soap dish"
    for y, R in ((-470, 330), (-500, 390), (-530, 330)):
        w.ring(UP * y, UP, R, 22, 46, int(math.tau * R / 64), GOLD if y == -500 else W.BLUE)
    for k in range(6):
        d = on_(math.tau * (k + 0.5) / 6, 0, 1); w.rod([d * 330 - UP * 545, d * 400 - UP * 640, d * 380 - UP * 720], 40, 34, 60, GOLD, normal=d)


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


def garment(w, c, f, kind, team, k=1.0):
    """Somebody with nobody in him, hung from c."""
    s = np.cross(UP, f)
    def q(x, y, z=0.0):
        return c + s * x * k - UP * y * k + f * z * k
    w.part = "chain"; w.rod([q(0, -70), q(0, 0)], 11, 11, 18, GOLD, normal=f)
    w.part = "clothes"
    if kind == "coat":
        for j in range(5):
            wd = (88, 96, 100, 110, 122)[j]
            for e in (-1, 1):
                w.plate(q(e * (wd / 4 + 3), 38 + 44 * j), f, UP, (wd / 2 * k, 38 * k, 41 * k), team)
        for e in (-1, 1):
            w.rod([q(e * 58, 30), q(e * 74, 96), q(e * 78, 176)], 30 * k, 32 * k, 46 * k, team, normal=f); w.plate(q(e * 16, 24, 24), W.unit(f + s * 0.3 * e), W.unit(UP + s * 0.5 * e), (18 * k, 10 * k, 44 * k), GOLD if team != GOLD else RUBY)
        for j in range(3):
            w.plate(q(0, 82 + 44 * j, 25), f, UP, (13 * k, 9 * k, 13 * k), GOLD if team != GOLD else RUBY)
    elif kind == "trousers":
        w.plate(q(0, 22), f, s, (24 * k, 34 * k, 92 * k), GOLD if team != GOLD else RUBY)
        for e in (-1, 1):
            w.rod([q(e * 25, 38), q(e * 28, 130), q(e * 34, 236)], 44 * k, 34 * k, 42 * k, team, normal=f)
    elif kind == "johns":
        for j in range(3):
            w.plate(q(0, 34 + 42 * j), f, UP, (84 * k, 34 * k, 39 * k), team)
        for e in (-1, 1):
            w.rod([q(e * 50, 24), q(e * 88, 70), q(e * 94, 130)], 26 * k, 26 * k, 38 * k, team, normal=f); w.rod([q(e * 23, 146), q(e * 26, 260)], 36 * k, 30 * k, 38 * k, team, normal=f)
        for j in range(4):
            w.plate(q(0, 26 + 28 * j, 22), f, UP, (10 * k, 9 * k, 10 * k), RUBY)
    elif kind == "boots":
        for e in (-1, 1):
            w.rod([q(e * 4, 0), q(e * 26, 74)], 8, 8, 40, GOLD, normal=f); w.rod([q(e * 32, 80), q(e * 32, 150)], 42 * k, 46 * k, 36 * k, team, normal=f); w.plate(q(e * 32, 166, 22), UP, f, (44 * k, 30 * k, 96 * k), team); w.plate(q(e * 32, 186, 22), UP, f, (48 * k, 9 * k, 102 * k), GOLD)
    elif kind == "hat":
        w.ring(q(0, 66), UP, 74 * k, 11 * k, 44 * k, 16, team); w.ring(q(0, 36), UP, 42 * k, 50 * k, 13 * k, 12, team); w.ring(q(0, 54), UP, 46 * k, 14 * k, 13 * k, 13, GOLD if team != GOLD else RUBY); w.plate(q(0, 10), UP, f, (66 * k, 11 * k, 66 * k), team)
    elif kind == "shirt":
        for j in range(4):
            for e in (-1, 1):
                w.plate(q(e * 24, 38 + 42 * j), f, UP, (22 * k, 30 * k, 39 * k), team); w.plate(q(e * 24 - 23, 38 + 42 * j), f, UP, (20 * k, 30 * k, 39 * k), W.BLUE)
        for e in (-1, 1):
            w.rod([q(e * 62, 34), q(e * 96, 84)], 38 * k, 28 * k, 34 * k, team, normal=f)
    w.part = "number"; w.plate(q(0, -84), f, UP, (44, 12, 30), RUBY if team != RUBY else GOLD)
    return q


def roof(w):
    """Four hundred men up there, with nobody in them."""
    kinds = ("coat", "trousers", "johns", "coat", "boots", "shirt", "coat", "hat", "trousers"); teams = (RUBY, W.BLUE, W.BLUE, GOLD, RUBY, JADE, W.BLUE, GOLD, JADE, W.BLUE, RUBY); m = 0
    for r, h, n in ((330, 1000, 5), (600, 830, 9), (880, 590, 16)):
        for k in range(n):
            a = math.tau * (k + 0.5 * (r == 600)) / n + 0.1
            if r == 880 and math.sin(a) > 0.72:
                continue
            m += 1; o = on_(a, 0, 1); f = W.unit(Z * (1.0 if math.sin(a) < 0.5 else 0.2) - 0.45 * o + 0.25 * X * math.sin(2.3 * m)); c = on_(a, h + 26 * math.sin(1.9 * m), r)
            if m == 24:
                w.part = "wedding suit"
            garment(w, c, f, kinds[m % 9], teams[m % 11], {330: 1.25, 600: 1.45, 880: 1.75}[r])
    w.part = "wheel in the roof"
    for r, h, n in ((420, 1010, 5),):
        for k in range(n):
            a = math.tau * k / n; c = on_(a, h, r); w.ring(c, on_(a + math.pi / 2, 0, 1), 30, 14, 12, 10, GOLD)
    w.part = "number eighty-eight"
    c = np.array([-330.0, 740.0, -640.0])
    w.part = "cobweb"
    for k in range(9):
        g = math.pi * k / 8 + 0.0; w.rod([c + X * 20, c + X * (20 + 170 * math.cos(g)) - UP * (150 * math.sin(g)) + Z * 46], 6, 6, 56, W.BLUE, normal=Z)
    for R in (60, 105, 150):
        for k in range(8):
            g = math.pi * (k + 0.5) / 8; w.plate(c + X * (20 + 1.08 * R * math.cos(g)) - UP * 0.93 * R * math.sin(g) + Z * 46 * R / 160, Z, X * math.sin(g) + UP * math.cos(g), (6, 6, R * 0.36), JADE)


def room_(w):
    """Light, and tiled, and it echoes."""
    w.part = "tile"
    for j in range(13):
        y = -650 + 88 * j; r = min(1040, math.sqrt(1112 ** 2 - (abs(y) + 44) ** 2) - 12); n = int(math.tau * r / 104)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.74:
                continue
            w.plate(on_(a, y, r), on_(a, 0, 1), UP, (98, 14, 82), JADE if j in (4, 5) and (k + j) % 2 else W.BLUE)
    w.part = "rail"
    for k in range(48):
        a = math.tau * k / 48
        if math.sin(a) < 0.72:
            w.plate(on_(a, -170, 972), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (30, 26, 122), GOLD)
    w.part = "chain down the wall"
    for k in range(30):
        a = math.tau * (k + 0.5) / 30
        if math.sin(a) < 0.70:
            w.rod([on_(a, 500, 940), on_(a, -150, 955)], 10, 10, 54, GOLD if k % 2 else W.BLUE, normal=on_(a, 0, 1)); w.plate(on_(a, -214, 958), on_(a, 0, 1), UP, (52, 12, 46), RUBY)
    w.part = "floor tile"
    for i in range(-8, 9):
        for j in range(-8, 9):
            if i * i + j * j < 70:
                w.plate(np.array([92.0 * i, FL - 9, 92.0 * j]), UP, X, (87, 14, 87), JADE if (i + j) % 5 == 0 and i % 2 == 0 else W.BLUE)
    w.part = "shower"
    for x in (-800, 800):
        for z in (-330, -90, 150):
            c = np.array([float(x), 40.0, float(z)]); s = -np.sign(x) * X; w.rod([c - UP * 600 + X * 0.10 * x, c + X * 0.10 * x, c + UP * 60 + X * 0.06 * x, c + UP * 40 + s * 40], 22, 22, 62, GOLD, normal=Z); w.ring(c + s * 40, UP, 34, 18, 34, 13, GOLD); w.ring(c + s * 40, UP, 60, 14, 18, 18, GOLD)
            for k in range(9):
                g = math.tau * k / 9; d = X * math.cos(g) + Z * math.sin(g)
                for i in range(5):
                    w.plate(c + s * 40 + d * (40 + 9 * i) - UP * (50 + 118 * i + 40 * (k % 3)), d, UP, (8, 8, 74), JADE)


def people(w):
    w.part = "man with a black face"
    c = np.array([-560.0, FL, 330.0]); p, f, u, s = man(w, c, W.unit(X * 0.5 + Z * 0.8), GOLD, 1.35, RUBY, ((0.35, 1.0), (0.30, 0.62)), W.BLUE)
    w.part = "helmet"
    w.ring(p(4, 440), UP, 60, 26, 16, 16, JADE); w.ring(p(4, 462), UP, 42, 22, 20, 12, JADE); w.plate(p(4, 478), UP, f, (54, 12, 54), JADE); w.plate(p(74, 444), f, UP, (30, 18, 30), JADE)
    w.part = "his chain"
    h = p(56, 486, 0); w.rod([h, np.array([h[0], 150.0, h[2]])], 12, 12, 44, GOLD, normal=Z); garment(w, np.array([h[0], 300.0, h[2]]), W.unit(X * 0.4 + Z), "boots", RUBY, 1.0)
    w.part = "man doing a back"
    a = np.array([-700.0, FL, -90.0]); man(w, a, X, JADE, 1.15, JADE, ((0.9, -0.2), (0.9, -0.3)), JADE, True)
    w.part = "back that is being done"
    man(w, a + X * 205 + Z * 6, X, GOLD, 1.15, GOLD, ((0.4, -0.8), (0.4, -0.8)), GOLD, True)
    w.part = "man who has lost the soap"
    man(w, np.array([700.0, FL, 150.0]), -X + Z * 0.7, GOLD, 1.15, GOLD, ((0.7, 0.8), (0.7, 0.8)), GOLD, True)
    w.part = "bench"
    c = np.array([330.0, FL, 700.0]); 
    for e in (-1, 0, 1):
        w.rod([c + UP * 100 - X * 150 + Z * 36 * e, c + UP * 100 + X * 150 + Z * 36 * e], 32, 16, 98, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.plate(c + UP * 46 + X * 120 * e, X, UP, (90, 22, 86), GOLD)
    w.part = "boots on the bench"
    for e in (-1, 1):
        w.rod([c + X * (90 + 26 * e) + UP * 122, c + X * (90 + 26 * e) + UP * 196], 42, 46, 36, RUBY, normal=Z); w.plate(c + X * (90 + 26 * e) + UP * 126 + Z * 28, UP, Z, (42, 32, 56), RUBY)
    w.part = "cat who has moved in"
    q = c - X * 60 + UP * 112; w.rod([q, q + UP * 70], 76, 60, 34, GOLD, normal=Z); ball(w, q + UP * 108 + Z * 8, 36, UP, GOLD, 21, 12)
    for e in (-1, 1):
        w.plate(q + UP * 148 + X * 22 * e, Z, UP, (20, 13, 32), RUBY); w.plate(q + UP * 114 + X * 14 * e + Z * 44, Z, UP, (11, 9, 15), JADE)
    w.rod([q + X * -40, q - X * 90 + UP * 20, q - X * 96 + UP * 70], 18, 18, 34, GOLD, normal=Z)
    w.part = "scrubbing brush"
    q = np.array([60.0, FL + 10, 780.0]); w.plate(q + UP * 44, UP, X, (56, 22, 150), GOLD)
    for i in range(-3, 4):
        for e in (-1, 1):
            w.plate(q + UP * 18 + X * 20 * i + Z * 14 * e, X, UP, (18, 13, 30), W.BLUE)


def build(w):
    soap(w)
    people(w)
    roof(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "soap", "letters", "edge of the stamp", "foam", "soap dish", "chain", "clothes", "number", "wheel in the roof", "cobweb", "tile", "rail", "chain down the wall", "floor tile", "shower", "man with a black face", "helmet", "man doing a back", "back that is being done", "man who has lost the soap", "bench", "boots on the bench", "cat who has moved in", "scrubbing brush")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Minecarts", "cytoplasm": ("Linen", "rings"), "sky": "Ithastolookright"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "MoleCricket", "element": "Time", "count": 4},
    {"species": "Vinegaroon", "element": "Charge", "count": 3},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
