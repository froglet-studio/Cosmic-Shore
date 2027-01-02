"""The front yard of a very big palace, in September 1783, with everybody at the windows."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "sheepwasnotasked"
SEED = 5142
NAME = "The Sheep Was Not Asked"
DESCRIPTION = "Nobody knew if there was any air up there. Somebody had to go and see, and there was a good deal of looking at shoes, and then somebody said, what about a sheep. So there is a sheep, and there is a duck, who has been up before and does not see what the fuss is about, and there is a cockerel. It is made of paper and sacking. It is blue, and it has got suns on it with the king's face in, because he is paying. There are eighteen hundred buttons holding it together. They filled it up with smoke, and they made the smoke out of straw, wet wool and old shoes, because they believed that it was the smell that did it. The queen has gone in. The king is looking through his telescope and he has got the wrong end of it. A hundred and thirty thousand people are holding their hats. It went up for eight minutes and it came down in a wood. The first person to get there found the sheep eating. The cockerel had hurt his wing, and for a week all of the cleverest men in France wrote to each other about the thin air. It was the sheep. She had sat on him. She was given a field to herself for the rest of her life. She never said anything about it, but she would not go under a tree. The core is the balloon. It has just let go."
ORIGIN = {
    "maker": "two brothers who made paper, and a sheep",
    "today": "if you make enough of a smell under it then it will go up",
    "needs": "the front court of an enormous palace with row on row of tall lit windows and people leaning out of every one, statues along the roof, a balcony with a king who has a telescope the wrong way round, a packed crowd throwing its hats up, a smoking heap of straw and old shoes, cut ropes, guards in a line, and in the middle an enormous round paper balloon, painted with golden suns that have faces, swags of red cloth with tassels, rows of buttons down the seams, and under it on ropes a wicker basket with a sheep, a duck and a cockerel looking out",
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



FL = -770.0


def balloon(w):
    """It has just let go."""
    w.part = "painted paper"
    def skin_(x, y, d):
        if y < -0.98:
            return W.BLUE
        return RUBY if -0.40 < y < -0.24 + 0.0 * x else JADE
    coat(w, skin_, 1650, 490)
    w.part = "swag"
    N = 12
    for k in range(N):
        a0 = math.tau * k / N + math.pi / 2 / 1.0; pts = [at(-0.20 - 0.23 * math.sin(math.pi * t), a0 + math.tau / N * t) * 520 for t in np.linspace(0, 1, 9)]
        w.rod(pts, 52, 24, 40, RUBY, normal=lambda p: W.unit(p), taper=lambda t: 0.55 + 0.75 * math.sin(math.pi * t)); w.rod([W.unit(p + UP * 34) * 528 for p in pts], 13, 24, 40, GOLD, normal=lambda p: W.unit(p))
        w.part = "tassel"
        d = at(-0.20, a0); w.ring(d * 562, d, 24, 22, 13, 9, GOLD); w.rod([at(-0.26 - 0.17 * t, a0) * 560 for t in (0, 0.5, 1)], 30, 24, 40, GOLD, normal=d, taper=lambda t: 0.7 + 0.7 * t); w.part = "swag"
    w.part = "gold band"
    for la, wd in ((-0.13, 24), (-0.80, 22)):
        n = int(math.tau * 516 * math.cos(la) / 52)
        for k in range(n):
            d = at(la, math.tau * k / n); w.plate(d * 516, d, np.cross(UP, d), (wd, 24, 49), GOLD)
    w.part = "sun with the king's face in"
    for q in range(5):
        a = math.pi / 2 + math.tau * q / 5; F = at(0.24, a); s = W.unit(np.cross(UP, F)); u = np.cross(F, s)
        def P(x, y, r=524):
            return W.unit(F + s * x + u * y) * r
        for R, b in ((0.055, 24), (0.105, 24), (0.150, 20)):
            n = max(6, int(math.tau * R * 524 / 34))
            for k in range(n):
                g = math.tau * k / n; p = P(R * math.cos(g), R * math.sin(g)); w.plate(p, W.unit(p), -s * math.sin(g) + u * math.cos(g), (b, 26, 31), GOLD)
        for k in range(16):
            g = math.tau * k / 16; L = 0.34 if k % 2 == 0 else 0.27; w.rod([P(r_ * math.cos(g + 0.10 * (k % 2) * math.sin(40 * (r_ - 0.17))), r_ * math.sin(g)) for r_ in np.linspace(0.185, L, 4)], 26, 24, 26, GOLD, normal=F, taper=lambda t: 1.15 - 0.85 * t)
        for e in (-1, 1):
            w.plate(P(0.056 * e, 0.036, 542), F, s, (12, 16, 24), RUBY)
        w.plate(P(0, -0.008, 544), F, u, (12, 16, 30), RUBY); w.rod([P(0.056 * t, -0.072 + 0.02 * t * t, 542) for t in (-1, 0, 1)], 13, 16, 26, RUBY, normal=F)
    w.part = "button"
    for q in range(10):
        a = math.pi / 2 + math.tau * (q + 0.5) / 10
        for y in np.linspace(0.62, 1.30, 6):
            d = at(float(y), a); w.ring(d * 520, d, 13, 14, 9, 7, GOLD)
        if q % 2 == 0:
            for y in np.linspace(-0.02, 0.50, 5):
                d = at(float(y), a); w.ring(d * 520, d, 13, 14, 9, 7, GOLD)
    w.part = "crown at the top"
    w.ring(UP * 520, UP, 90, 24, 26, 14, GOLD); w.ring(UP * 540, UP, 46, 30, 22, 9, RUBY)
    w.part = "mouth of it"
    for y, R in ((-506, 128), (-530, 120), (-556, 124)):
        w.ring(UP * y, UP, R, 24, 18, 18, GOLD if y == -530 else W.BLUE)


def basket(w):
    w.part = "basket"
    c = np.array([0.0, -700.0, 0.0])
    for j in range(4):
        w.ring(c + UP * (-54 + 30 * j), UP, 128 + 6 * j, 28, 16, 20 + j, GOLD if j % 2 else W.BLUE)
    w.ring(c + UP * 62, UP, 156, 18, 22, 24, RUBY)
    w.part = "rope"
    for k in range(8):
        a = math.tau * (k + 0.5) / 8; w.rod([c + on_(a, 70, 152), on_(a, -570, 126)], 9, 9, 36, W.BLUE, normal=on_(a, 0, 1))
    w.part = "sheep who was not asked"
    q = c + np.array([-50.0, 70.0, 96.0]); ball(w, q, 58, UP, W.BLUE, 22, 16); ball(w, q + Z * 52 + UP * 34, 32, UP, RUBY, 18, 10, tall=1.1)
    for e in (-1, 1):
        w.plate(q + Z * 50 + UP * 46 + X * 40 * e, UP, X, (17, 10, 34), RUBY); w.plate(q + Z * 82 + UP * 42 + X * 13 * e, Z, UP, (11, 9, 15), GOLD)
    for k in range(7):
        g = math.pi * k / 6; w.ring(q + Z * 40 + UP * (60 + 13 * math.sin(g)) + X * 32 * math.cos(g), Z, 13, 13, 9, 7, W.BLUE)
    w.part = "duck who has been up before"
    q = c + np.array([72.0, 76.0, 92.0]); ball(w, q, 36, UP, JADE, 18, 10); ball(w, q + UP * 52 + Z * 12, 23, UP, JADE, 15, 9); w.plate(q + UP * 48 + Z * 42, UP, Z, (24, 9, 28), GOLD)
    w.part = "cockerel"
    q = c + np.array([12.0, 100.0, -60.0]); w.rod([q, q + UP * 60], 46, 40, 28, RUBY, normal=Z, taper=lambda t: 1.1 - 0.4 * t); ball(w, q + UP * 84, 22, UP, RUBY, 14, 9); w.plate(q + UP * 82 + Z * 28, UP, Z, (11, 10, 22), GOLD)
    for i in range(3):
        w.plate(q + UP * 112 + Z * (14 - 13 * i), Z, UP, (9, 11, 20), GOLD)
    w.part = "cut rope"
    for k in range(6):
        a = math.tau * (k + 0.2) / 6; w.rod([on_(a, -520 - 30 * t - 90 * t * t, 170 + 240 * t + 20 * math.sin(7 * t + k)) for t in np.linspace(0.15, 1, 8)], 9, 9, 34, GOLD, normal=UP)


def palace(w):
    """Everybody is at the windows."""
    NB = 26
    for k in range(NB):
        a = math.tau * (k + 0.5) / NB - math.pi / 2; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.72:
            continue
        for fl, y in enumerate((-430, -170, 90, 330)):
            r = min(1030, math.sqrt(1110 ** 2 - (abs(y) + 130) ** 2) - 20); wd = math.tau * r / NB
            w.part = "wall of the palace"
            for e in (-1, 1):
                for j in range(3):
                    w.plate(on_(a, y - 86 + 82 * j, r) + t * e * wd * 0.40, o, UP, (wd * 0.17, 24, 78), W.BLUE)
            w.plate(on_(a, y + 134 - 8, r - 8), o, t, (28, 44, wd * 0.95), GOLD if fl in (1, 3) else W.BLUE)
            w.part = "window"
            lit = (k * 7 + fl * 5) % 4
            for e in (-1, 1):
                w.plate(on_(a, y + 4, r + 14) + t * e * wd * 0.145, o, UP, (wd * 0.25, 10, 176), JADE if lit else GOLD)
            w.plate(on_(a, y + 104, r - 4), o, t, (18, 26, wd * 0.56), GOLD)
            w.plate(on_(a, y - 88, r - 14), UP, t, (44, 16, wd * 0.60), W.BLUE)
            if (k + fl * 3) % 3 != 1:
                w.part = "somebody at the window"
                c = on_(a, y - 72, r - 26) + t * 22 * math.sin(3 * k + fl); tm = (RUBY, GOLD, RUBY, JADE)[(k + 2 * fl) % 4]; w.rod([c, c - o * 14 + UP * 54], 48, 36, 30, tm, normal=o); ball(w, c - o * 26 + UP * 80, 22, UP, W.BLUE, 16, 9); w.rod([c - o * 20 + UP * 48 + t * 22, c - o * 30 + UP * 84 + t * 50, c - o * 30 + UP * 124 + t * 58], 13, 13, 34, tm, normal=o)
        w.part = "statue on the roof"
        if k % 2 == 0:
            c = on_(a, 478, 930); w.rod([c, c + UP * 90], 36, 30, 34, W.BLUE, normal=o, taper=lambda t: 1.2 - 0.4 * t); ball(w, c + UP * 112, 17, UP, W.BLUE, 13, 8); w.rod([c + UP * 70, c + UP * 120 + t * 40], 12, 12, 32, GOLD, normal=o)
        else:
            for j in range(3):
                w.ring(on_(a, 486 + 26 * j, 930), UP, (22, 30, 18)[j], 24, 12, 9, GOLD)


def crowd(w):
    w.part = "ground"
    for r in range(150, 830, 88):
        n = int(math.tau * r / 104)
        for k in range(n):
            w.plate(on_(math.tau * (k + 0.5 * ((r // 88) % 2)) / n, FL - 20, r), UP, on_(math.tau * (k + 0.5 * ((r // 88) % 2)) / n, 0, 1), (98, 14, 82), W.BLUE)
    w.part = "crowd"
    r = np.random.default_rng(2)
    for k in range(120):
        a = 2.39996 * k; R = 330 + 470 * math.sqrt((k + 0.5) / 120); c = on_(a, FL, R)
        if abs(c[0]) < 170 and c[2] > 0:
            continue
        if c[2] > 640:
            continue
        o = W.unit(on_(a, 0, 1)); tm = (RUBY, W.BLUE, JADE, GOLD, W.BLUE)[k % 5]; h = 74 + 16 * r.random(); w.rod([c, c + UP * h], 46, 40, 40, tm, normal=o, taper=lambda t: 1.2 - 0.35 * t); ball(w, c + UP * (h + 24), 20, UP, W.BLUE if tm != W.BLUE else RUBY, 15, 8)
        if k % 2 == 0:
            q = c + UP * (h + 95 + 60 * r.random()) - o * 12; w.plate(q, W.unit(UP + 0.5 * o * r.normal()), X, (44, 9, 44), GOLD if tm != GOLD else RUBY); w.plate(q + UP * 12, UP, X, (22, 16, 22), GOLD if tm != GOLD else RUBY)
    w.part = "smoke"
    c = np.array([330.0, FL, 560.0])
    for k in range(26):
        a = 2.39996 * k; w.plate(c + on_(a, 14 + 40 * (1 - k / 26), 100 * math.sqrt(k / 26)), W.unit(UP + on_(a, 0, 0.9)), on_(a + 1, 0, 1), (13, 11, 76), GOLD)
    for j in range(9):
        w.ring(c + UP * (110 + 46 * j) - X * 14 * j + Z * 12 * math.sin(j), W.unit(UP + X * 0.3 * math.sin(2 * j)), 38 + 9 * j, 15, 13, 11 + 2 * j, JADE if j % 3 == 2 else W.BLUE)
    w.part = "old shoe"
    for x, z, t in ((250, 660, RUBY), (420, 640, W.BLUE), (200, 520, RUBY)):
        q = np.array([float(x), FL + 8, float(z)]); w.plate(q, UP, X, (40, 13, 104), t); w.rod([q - X * 34 + UP * 16, q - X * 34 + UP * 56], 40, 38, 24, t, normal=X); w.plate(q + X * 22 + UP * 20, UP, X, (38, 26, 52), t)
    w.part = "king with the wrong end of it"
    c = np.array([-450.0, FL, 480.0]); p, f, u, s = man(w, c, W.unit(X * 0.75 + Z * 0.35), RUBY, 1.25, W.BLUE, ((0.8, 0.55), (0.75, 0.50)), W.BLUE)
    w.part = "telescope"
    d = W.unit(f + u * 0.45); q = p(70, 384)
    for j in range(4):
        w.ring(q + d * (22 + 46 * j), d, (40, 31, 23, 16)[j], 44, 12, (13, 11, 9, 7)[j], GOLD if j % 2 == 0 else JADE)
    w.part = "wig and crown"
    for j in range(4):
        for e in (-1, 1):
            w.ring(p(-14, 392 - 36 * j, 52 * e), s, 20, 24, 13, 9, W.BLUE)
    w.ring(p(4, 424), UP, 46, 24, 14, 13, GOLD)
    for k in range(7):
        g = math.tau * k / 7; w.plate(p(4 + 46 * math.cos(g), 450, 46 * math.sin(g)), f * math.cos(g) + s * math.sin(g), UP, (15, 11, 32), GOLD)
    w.rod([p(-40, 300), p(-90, 160), p(-120, 20)], 120, 18, 56, JADE, normal=f)


def build(w):
    balloon(w)
    basket(w)
    crowd(w)
    palace(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "painted paper", "swag", "tassel", "gold band", "sun with the king's face in", "button", "crown at the top", "mouth of it", "basket", "rope", "sheep who was not asked", "duck who has been up before", "cockerel", "cut rope", "wall of the palace", "window", "somebody at the window", "statue on the roof", "ground", "crowd", "smoke", "old shoe", "king with the wrong end of it", "telescope", "wig and crown")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sheepdog", "membrane": "Upforthewedding", "cytoplasm": ("Coronation", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
