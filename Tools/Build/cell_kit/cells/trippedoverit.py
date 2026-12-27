"""A palace in a kitchen garden in the south of France, made by a postman out of what he had found on the way."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "trippedoverit"
SEED = 5150
NAME = "It Started When He Tripped Over It"
DESCRIPTION = "He had a very long round. It was twenty miles, on foot, every day, and you have to think about something, so he thought about a palace. He was forty-three. One day he tripped over a stone and he nearly went right down the hill. He looked at it to see what it was that had done that to him, and it was such an odd shape, and so beautiful, that he put it in his pocket. The next day he went back and there were more. After that he took a basket, and after that he took a wheelbarrow. He did it at night, with a candle on his hat. He had never built anything. He had never been anywhere. He had only read the postcards. So it has got a temple out of one of them and a mosque out of another one, and there is a Swiss chalet, and three giants, who are holding up nothing much, and a deer, and an octopus, and there is a stair that goes up and has a look and comes down again. His wife said that people were laughing. He said yes. It took him ten thousand days, and thirty-three years. He wrote it on the wall, so that nobody would have to ask. There is a place in it for the wheelbarrow. It has got its own room, and a poem. The core is the stone that he tripped over. It is on a stand by itself. He never did say sorry to it, but he says good morning."
ORIGIN = {
    "maker": "one postman, one wheelbarrow, thirty-three years",
    "today": "if you trip over something then have a look at what it was",
    "needs": "a fantastic palace of pebbles and shells inside like a grotto, with three tall thin stone giants, palm trees made of cement, towers with little stairs winding round them, domes and pointed roofs from every country, arches full of stone animals, a deer, an octopus, an elephant, a bear, a snake round a column, writing on the wall, a wheelbarrow with a room to itself, a postman with a bag and a candle on his hat, letters that have not been delivered yet, and in the middle on a stand one huge lumpy stone in soft folds like whipped cream",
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



FL = -720.0


def stone_(w):
    """It was such an odd shape, and so beautiful, that he put it in his pocket."""
    folds = [(-0.98, 0.16), (-0.66, 0.17), (-0.33, 0.17), (0.0, 0.17), (0.33, 0.17), (0.66, 0.17), (0.98, 0.16)]
    for q, (la, hw) in enumerate(folds):
        w.part = "fold of the stone"
        t = JADE
        for i in range(5):
            z = (i + 0.5) / 5 * 2 - 1; bulge = 44 * math.sqrt(1 - z * z) + 6
            n = max(8, int(math.tau * 500 * math.cos(la + hw * z) / 62))
            for k in range(n):
                g = math.tau * (k + 0.5 * (i % 2)) / n; l2 = la + hw * z + 0.055 * math.sin(3 * g + q) + 0.03 * math.sin(5 * g + 2 * q); d = at(l2, g); r = 486 + bulge * (1 + 0.25 * math.sin(4 * g + 1.7 * q)); nn = W.unit(d + UP * 0.75 * z); w.plate(d * r, nn, np.cross(UP, d), (36, 14, 57), t if abs(z) < 0.7 else W.BLUE)
        w.part = "gold in the crack"
        if q < 6:
            la2 = la + 0.165; n = int(math.tau * 496 * math.cos(la2) / 48)
            for k in range(n):
                g = math.tau * k / n; l2 = la2 + 0.055 * math.sin(3 * g + q + 0.5) + 0.03 * math.sin(5 * g + 2 * q + 1); d = at(l2, g); w.plate(d * 522, d, np.cross(UP, d), (13, 14, 44), GOLD)
    w.part = "curl on the top"
    w.rod([UP * (500 + 34 * t) + on_(5.0 * t, 0, 96 * (1 - t / 1.6)) for t in np.linspace(0, 1.5, 16)], 50, 44, 40, JADE, normal=UP, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "stand"
    for j, (h, R) in enumerate(((-690, 330), (-650, 280), (-610, 230), (-570, 270))):
        w.ring(UP * h, UP, R, 38, 46, int(math.tau * R / 70), GOLD if j in (0, 3) else W.BLUE)


def giant(w, c, k, t):
    """They are holding up nothing much."""
    w.part = "giant"
    c = np.asarray(c, float); f = W.unit(-c * np.array([1, 0, 1]) + Z * 500); s = np.cross(UP, f)
    for j in range(13):
        h = 24 + 46 * j; r = 74 - 2.2 * j + 6 * math.sin(1.3 * j); w.ring(c + UP * h * k, UP, r * k, 44 * k, 17, 12, t)
    ball(w, c + UP * 680 * k, 62 * k, UP, t, 25, 14, tall=1.25)
    for e in (-1, 1):
        w.rod([c + (UP * 560 + s * 76 * e) * k, c + (UP * 430 + s * 118 * e + f * 20) * k, c + (UP * 340 + s * 40 * e + f * 84) * k], 34 * k, 32 * k, 42 * k, t, normal=f); w.plate(c + (UP * 692 + s * 24 * e + f * 62) * k, f, UP, (19 * k, 14, 24 * k), RUBY)
    w.plate(c + (UP * 664 + f * 70) * k, f, UP, (18 * k, 22, 40 * k), t); w.rod([c + (UP * 632 + s * 24 * z + f * 62) * k for z in (-1, 0, 1)], 12, 13, 24, RUBY, normal=f)
    for j in range(3):
        w.ring(c + UP * (744 + 24 * j) * k, UP, (70, 52, 30)[j] * k, 22 * k, 17, (13, 10, 7)[j], RUBY)


def palm(w, c, H, k=1.0):
    w.part = "palm tree made of cement"
    n = int(H / 52)
    for j in range(n):
        w.ring(c + UP * (26 + 52 * j), UP, (40 - 9 * j / n) * k, 40, 15, 9, JADE if j % 2 else W.BLUE)
    for q in range(9):
        a = math.tau * q / 9; o = on_(a, 0, 1); w.rod([c + UP * H + o * 190 * k * t + UP * (60 * math.sin(math.pi * t * 0.9) - 70 * t * t) for t in np.linspace(0.08, 1, 6)], 44 * k, 11, 36, JADE, normal=UP, taper=lambda t: 1.2 - 0.8 * t)


def tower(w, a, r, H, R, t, top):
    c = on_(a, FL, r); w.part = "tower"
    n = int(H / 58)
    for j in range(n):
        w.ring(c + UP * (30 + 58 * j), UP, R * (1.06 - 0.16 * j / n), 54, 15, int(math.tau * R / 46), W.BLUE if j % 4 != 3 else t)
    w.part = "stair that goes up and has a look"
    for k in range(int(H / 26)):
        g = 0.42 * k; w.plate(c + on_(g, 14 + 25.0 * k, R * 1.06 + 30), UP, on_(g, 0, 1), (44, 12, 50), GOLD if t != GOLD else JADE)
    w.part = "roof from a postcard"
    b = c + UP * (H + 8)
    if top == "onion":
        for j, m in enumerate((0.95, 1.18, 1.22, 1.05, 0.74, 0.40, 0.18)):
            w.ring(b + UP * (20 + 34 * j), UP, R * m, 33, 13, max(7, int(R * m / 6)), t)
        w.ring(b + UP * 282, Z, 20, 12, 9, 8, GOLD)
    elif top == "point":
        for j in range(6):
            w.ring(b + UP * (18 + 38 * j), UP, R * (1.22 - 0.2 * j), 36, 13, max(6, int(R * (1.22 - 0.2 * j) / 6)), t if j % 2 == 0 else W.BLUE)
    else:
        for k in range(9):
            w.plate(b + on_(math.tau * k / 9, 28, R), on_(math.tau * k / 9, 0, 1), UP, (R * 0.42, 16, 54), t)
        w.ring(b + UP * 8, UP, R * 1.08, 16, 34, 16, GOLD)


def grotto(w):
    r = np.random.default_rng(7); n = 18
    for k in range(n):
        a = math.tau * (k + 0.5) / n - math.pi / 2; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.70:
            continue
        for y0, H, R in ((-690, 330, 900), (-290, 300, 1035), (90, 270, 1000)):
            wd = math.tau * R / n
            w.part = "column"
            for j in range(int(H / 62)):
                w.plate(on_(a + math.pi / n, y0 + 34 + 62 * j, R - 14), on_(a + math.pi / n, 0, 1), UP, (62, 44, 58), W.BLUE)
                if j % 2:
                    w.ring(on_(a + math.pi / n, y0 + 34 + 62 * j, R - 46), on_(a + math.pi / n, 0, 1), 19, 12, 12, 8, GOLD)
            w.part = "arch"
            for q in range(9):
                g = math.pi * (q + 0.5) / 9; w.plate(on_(a, y0 + H * 0.56, R - 10) + t * (wd * 0.36) * math.cos(g) + UP * (wd * 0.36) * math.sin(g), o, -t * math.sin(g) + UP * math.cos(g), (30, 36, 45), W.BLUE if q % 2 else JADE)
            w.part = "back of the arch"
            for i in range(3):
                for j in range(int(H / 80)):
                    w.plate(on_(a, y0 + 40 + 80 * j, R + 34) + t * (i - 1) * wd * 0.27, o, UP, (wd * 0.25, 13, 75), W.BLUE)
            w.part = "pebbles"
            for q in range(7):
                w.ring(on_(a, y0 + H - 2, R - 22) + t * wd * (q - 3) / 7.2, o, 15 + 5 * (q % 2), 14, 10, 8, (GOLD, W.BLUE, RUBY)[(q + k) % 3])
            w.part = "ledge"
            w.plate(on_(a, y0 + 2, R - 24), UP, t, (90, 18, wd * 0.96), W.BLUE)
            c = on_(a, y0 + 14, R - 34); w.part = "stone animal"; m = (k * 5 + int(y0 + 700) // 300 * 2) % 6; tm = RUBY if (k + y0) % 2 else GOLD; f = t * (1 if k % 2 else -1)
            if m == 0:                                               # a deer
                w.rod([c + UP * 96 - f * 50, c + UP * 100 + f * 40], 44, 36, 34, tm, normal=UP); w.rod([c + UP * 110 + f * 44, c + UP * 170 + f * 64], 24, 24, 34, tm, normal=f); w.rod([c + UP * 178 + f * 60, c + UP * 170 + f * 100], 24, 22, 24, tm, normal=UP)
                for e in (-1, 1):
                    for x in (-42, 36):
                        w.rod([c + UP * 78 + f * x + o * 12 * e, c + UP * 4 + f * x + o * 12 * e], 13, 13, 38, tm, normal=f)
                    w.rod([c + UP * 190 + f * 60 + o * 8 * e, c + UP * 226 + f * 50 + o * 22 * e, c + UP * 250 + f * 74 + o * 30 * e], 9, 9, 26, W.BLUE, normal=f)
            elif m == 1:                                             # an octopus
                ball(w, c + UP * 130, 46, UP, tm, 21, 12, tall=1.2)
                for q in range(7):
                    g = math.pi * (q + 0.5) / 7; w.rod([c + UP * (96 - 86 * u_) + f * math.cos(g) * (30 + 70 * u_) - o * math.sin(g) * 30 * u_ + f * 14 * math.sin(6 * u_ + q) for u_ in np.linspace(0, 1, 5)], 15, 14, 27, tm, normal=o)
            elif m == 2:                                             # an elephant
                ball(w, c + UP * 116, 66, UP, tm, 26, 13); ball(w, c + UP * 140 + f * 76, 42, UP, tm, 22, 12); w.rod([c + UP * 130 + f * 112, c + UP * 74 + f * 134, c + UP * 30 + f * 124], 22, 22, 32, tm, normal=o)
                for x in (-36, 34):
                    w.rod([c + UP * 60 + f * x, c + UP * 4 + f * x], 34, 34, 30, tm, normal=f)
            elif m == 3:                                             # a snake round a post
                w.rod([c, c + UP * 230], 40, 40, 56, W.BLUE, normal=o); w.rod([c + UP * 220 * u_ + f * 40 * math.cos(15 * u_) - o * 40 * math.sin(15 * u_) for u_ in np.linspace(0, 1, 26)], 17, 16, 27, tm, normal=UP)
            elif m == 4:                                             # a bear
                w.rod([c + UP * 20, c + UP * 130], 82, 66, 38, tm, normal=o, taper=lambda t: 1.1 - 0.3 * t); ball(w, c + UP * 164, 38, UP, tm, 20, 11)
                for e in (-1, 1):
                    w.ring(c + UP * 198 + f * 26 * e, o, 11, 11, 9, 7, tm); w.rod([c + UP * 110 + f * 40 * e, c + UP * 70 + f * 66 * e - o * 24], 24, 24, 30, tm, normal=o)
            else:                                                    # a big shell
                for q in range(9):
                    g = math.pi * (q + 0.5) / 9; w.rod([c + UP * 14 + (f * math.cos(g) + UP * math.sin(g)) * 28, c + UP * 14 + (f * math.cos(g) + UP * math.sin(g)) * 138], 26, 14, 36, tm if q % 2 else W.BLUE, normal=o, taper=lambda t: 0.6 + 0.6 * t)
    w.part = "ground"
    for q in range(60, 900, 84):
        m = max(5, int(math.tau * q / 92))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((q // 84) % 2)) / m; w.plate(on_(a, FL - 12, q), UP, on_(a, 0, 1), (86, 14, 79), W.BLUE if (k * 7 + q) % 9 else JADE)


def others(w):
    for x, z, k, t in ((-735, -20, 1.06, GOLD), (0, -770, 1.12, GOLD), (735, -20, 1.06, GOLD)):
        giant(w, (x, FL, z), k, t)
    palm(w, np.array([-790.0, FL, 260.0]), 600, 0.9); palm(w, np.array([790.0, FL, 260.0]), 650, 0.9)
    tower(w, -0.52, 770, 620, 80, RUBY, "onion"); tower(w, math.pi + 0.52, 770, 620, 80, JADE, "point"); tower(w, -1.12, 830, 640, 74, JADE, "castle"); tower(w, math.pi + 1.12, 830, 600, 74, RUBY, "onion")
    w.part = "postman"
    c = np.array([-420.0, FL, 540.0]); p, f, u, s = man(w, c, W.unit(X * 0.75 + Z * 0.4), JADE, 1.3, GOLD, ((0.9, -0.55), (0.9, -0.55)), W.BLUE)
    w.part = "candle on his hat"
    w.ring(p(4, 428), UP, 56, 26, 14, 14, RUBY); w.ring(p(4, 448), UP, 36, 14, 34, 10, RUBY); w.plate(p(66, 418), UP, s, (36, 10, 80), RUBY); w.rod([p(4, 456), p(4, 500)], 17, 17, 22, W.BLUE, normal=f); w.plate(p(4, 520), f, u, (17, 13, 30), GOLD)
    w.rod([p(-20, 392, 20), p(4, 372, 60)], 14, 16, 30, GOLD, normal=f)
    w.part = "bag of letters"
    q = p(-10, 180, 104); w.plate(q, s, f, (104, 40, 124), RUBY); w.plate(q + s * 24 + u * 24, s, f, (56, 9, 126), GOLD); w.rod([q + u * 50, p(0, 280, 30)], 13, 10, 40, RUBY, normal=f)
    for k in range(4):
        w.plate(q + u * (60 + 6 * k) + f * (-36 + 24 * k), W.unit(s + f * 0.2 * k), u, (44, 6, 40), W.BLUE)
    w.part = "wheelbarrow"
    c = p(250, 60, 0)
    for e in (-1, 1):
        w.plate(c + s * 62 * e + u * 46, W.unit(s * e + u * -0.3), f, (76, 13, 190), GOLD); w.rod([c + s * 50 * e + u * 10 + f * 150, c + s * 50 * e + u * 8 - f * 60, c + s * 58 * e + u * 40 - f * 170], 16, 16, 50, GOLD, normal=u)
    w.plate(c + u * 14, u, f, (110, 12, 170), GOLD); w.ring(c + f * 162 - u * 14, s, 40, 20, 13, 13, RUBY); w.ring(c + f * 162 - u * 14, s, 10, 26, 9, 6, W.BLUE)
    for k in range(7):
        ball(w, c + u * (54 + 16 * (k % 3)) + f * (-66 + 22 * k) + s * 26 * math.sin(2.4 * k), 27, UP, (W.BLUE, JADE)[k % 2], 18, 11)
    w.part = "letter that has not been delivered"
    for k, (x, z) in enumerate(((90, 780), (190, 700), (300, 740), (-60, 760))):
        q = np.array([float(x), FL + 8, float(z)]); d = on_(0.7 * k, 0, 1); w.plate(q, UP, d, (64, 6, 96), W.BLUE); w.plate(q + UP * 8, UP, W.unit(d + np.cross(UP, d) * 0.6), (7, 6, 52), RUBY); w.plate(q + UP * 8 + d * 30 + np.cross(UP, d) * 18, UP, d, (15, 7, 15), GOLD)


def build(w):
    stone_(w)
    others(w)
    grotto(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fold of the stone", "gold in the crack", "curl on the top", "stand", "giant", "palm tree made of cement", "tower", "stair that goes up and has a look", "roof from a postcard", "column", "arch", "back of the arch", "pebbles", "ledge", "stone animal", "ground", "postman", "candle on his hat", "bag of letters", "wheelbarrow", "letter that has not been delivered")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Castlekeep", "cytoplasm": ("Daisychain", "braid"), "sky": "Hamlet"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Snakefly", "element": "Time", "count": 4},
    {"species": "Scarab", "element": "Charge", "count": 2},
    {"species": "Hare", "element": "Space", "count": 4},
]
HIVES = []
