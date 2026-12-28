"""The middle of the North Pacific, in January 1992 and for quite a long time after that."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "keptgoinground"
SEED = 5238
NAME = "Twenty Eight Thousand of Them Went Overboard"
DESCRIPTION = "The ship was on its way from Hong Kong with a lot of boxes on it, and there was a storm, and twelve of the boxes went over the side. One of them had bath toys in it. They were in cardboard with a plastic window, and the glue came off in the sea. So then there were seven thousand yellow ducks, and seven thousand blue turtles, and the same again of red beavers and green frogs, all smiling, in waves as high as a house. They floated very well. That is what they were for. Ten months later the first ones got to Alaska, and people found them on the beach in rows. There was a man in Seattle whose job was where the sea goes, and up to then he used to throw in five hundred bottles at a time and he was pleased if he got ten back. He was very pleased. He rang up everybody on every beach. Some of them went round and round the top of the ocean, once every three years, like a bath with the plug out. Some went north and got stuck in the ice, and went over the top of the world in it, at a mile a day, and came out at the other side. The beavers went white first, and then the ducks. The turtles and frogs kept their colour. The core is a duck. It has been round four times."
ORIGIN = {
    "maker": "a box with bad glue",
    "today": "if you let go of it here then where does it go",
    "needs": "a rough green sea with a great slow wheel turning in it, a duck as big as a house sitting in the middle of it, smiling, and round it hundreds of small ones, and turtles, and frogs, and beavers, all going the same way, a steel box with its doors open and more of them coming out, a ship leaning over a long way with its boxes stacked up on it, some ice with a duck in it, a beach with a row of them on it and a man with a notebook, a lady with a bucket, a real gull who has been sitting next to one for some time, and a whale under it who has come up to have a look",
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



SEA = -500.0


def wave_(x, z):
    return SEA + 22 * math.sin(0.0105 * x + 0.004 * z) + 16 * math.sin(0.012 * z - 0.006 * x + 1.0)


def duck_(w, c, f, k, t=GOLD, b=RUBY):
    f = W.unit(f); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, u, f, (46 * k, 30 * k, 64 * k), t); w.plate(c - f * 36 * k + u * 14 * k, W.unit(u - f * 0.7), f, (28 * k, 10 * k, 28 * k), t); w.plate(c + f * 24 * k + u * 36 * k, u, f, (34 * k, 36 * k, 34 * k), t); w.plate(c + f * 48 * k + u * 32 * k, u, s, (17 * k, 9 * k, 25 * k), b)


def toy(w, c, f, k, q):
    if q == 0:
        duck_(w, c, f, k); return
    f = W.unit(f); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    if q == 1:
        w.plate(c + u * 6 * k, u, f, (52 * k, 24 * k, 56 * k), JADE); w.plate(c + f * 42 * k + u * 8 * k, u, f, (24 * k, 20 * k, 26 * k), JADE)
        for e in (-1, 1):
            w.plate(c + s * 38 * k * e + f * 10 * k, u, W.unit(s * e + f * 0.5), (15 * k, 8 * k, 26 * k), JADE)
    elif q == 2:
        w.plate(c, u, f, (50 * k, 30 * k, 50 * k), W.BLUE)
        for e in (-1, 1):
            w.plate(c + u * 24 * k + s * 15 * k * e + f * 14 * k, u, f, (16 * k, 18 * k, 16 * k), W.BLUE); w.plate(c + s * 36 * k * e - f * 16 * k, u, W.unit(f + s * e * 0.5), (16 * k, 14 * k, 40 * k), W.BLUE)
    else:
        w.plate(c, u, f, (42 * k, 34 * k, 56 * k), RUBY); w.plate(c + f * 24 * k + u * 32 * k, u, f, (32 * k, 30 * k, 32 * k), RUBY); w.plate(c - f * 50 * k, u, f, (28 * k, 9 * k, 42 * k), RUBY)


def big(w):
    w.part = "duck"
    coat(w, lambda x, y, d: None if y < -0.80 else GOLD, 1900, 484)
    w.part = "beak"
    for i in range(-5, 6):
        g = 0.105 * i; d = np.array([math.sin(g), 0, math.cos(g)]); L = 200 - 5 * i * i
        for e in (1, -1):
            y = -72 + 20 * e + 2.6 * i * i; w.plate(d * (512 + L / 2) + UP * y, W.unit(UP + d * (0.22 if e > 0 else -0.10)), d, (54, 24, L), RUBY)
    for e in (-1, 1):
        w.plate(np.array([26.0 * e, -34, 610]), W.unit(UP + Z * 0.3), Z, (13, 12, 32), JADE)
    w.part = "eye of the duck"
    for e in (-1, 1):
        d = W.unit(np.array([0.40 * e, 0.27, 0.87])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.ring(d * 520, d, 86, 40, 22, 18, W.BLUE)
        for q in range(3):
            for k in range(max(1, 6 * q)):
                g = math.tau * k / max(1, 6 * q); w.plate(d * 526 + (s * math.cos(g) + u * math.sin(g)) * 27 * q, d, u, (25, 14, 25), JADE)
        w.plate(d * 544 + u * 26 - X * 20, d, u, (30, 12, 34), W.BLUE)
    w.part = "tuft on the top"
    for i in range(3):
        w.rod([np.array([0, 505.0, -20.0 * i]), np.array([24.0 * (i - 1), 590, -60 - 30.0 * i]), np.array([60.0 * (i - 1), 640, -150 - 30.0 * i])], 34, 16, 60, GOLD, normal=X)
    w.part = "body of the duck"
    for j, (y, R) in enumerate(((-318, 520), (-352, 625), (-405, 715), (-470, 765), (-538, 770))):
        m = int(math.tau * R / 92)
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; ez = 1.0 + 0.05 * (math.sin(a) < 0); w.plate(on_(a, y, R) * np.array([0.96, 1, ez]), W.unit(on_(a, (1.9, 1.1, 0.6, 0.2, -0.1)[j], 1)), on_(a + 1.57, 0, 1), ((96, 88, 84, 78, 70)[j], 18, math.tau * R / m * 0.95), GOLD)
    w.part = "wing of the duck"
    for e in (-1, 1):
        for i in range(6):
            for j in range(3 - i // 3):
                a = -0.15 - 0.17 * i; c = on_(a, -430 + 50 * j + 16 * i, 805 - 14 * j); c[0] *= e; o = W.unit(np.array([c[0], 130.0, c[2]])); t = on_(a - 1.57, 0.25, 1); t[0] *= e; w.plate(c, o, W.unit(t), (52, 18, 132), RUBY if j == 0 else GOLD)
    w.part = "tail of the duck"
    for i in range(-3, 4):
        a = -math.pi / 2 + 0.10 * i
        for j in range(3):
            w.plate(on_(a, -360 + 62 * j, 800 + 34 * j), W.unit(on_(a, 1.0, 1)), W.unit(UP + on_(a, 0, 0.6)), (74 - 14 * j, 18, 76), RUBY if j == 2 else GOLD)


def sea(w):
    w.part = "wave"
    for R in range(838, 1030, 58):
        m = int(math.tau * R / 118)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 58) % 2)) / m; x, z = R * math.cos(a), R * math.sin(a); y = wave_(x, z); n = W.unit(np.array([-(wave_(x + 5, z) - y) / 5, 1, -(wave_(x, z + 5) - y) / 5]))
            if math.sin(a) > 0.90 and R > 900:
                continue
            w.plate(np.array([x, y, z]), n, on_(a + 1.57, 0, 1), (53, 14, 113), JADE if (k * 3 + R // 58) % 7 == 0 else W.BLUE)
    w.part = "white top of a wave"
    for q in range(34):
        a = 2.39996 * q; R = 850 + 150 * ((q * 5) % 34) / 34; x, z = R * math.cos(a), R * math.sin(a)
        if math.sin(a) > 0.88 and R > 880:
            continue
        w.plate(np.array([x, wave_(x, z) + 64, z]), W.unit(UP + on_(a, 0, 0.2)), on_(a + 1.57 + 0.2 * math.sin(q), 0, 1), (15, 13, 92), JADE)


def toys(w):
    w.part = "toy going round"
    for q in range(116):
        a = 0.30 * q ** 0.94 + 0.05 * math.sin(3 * q); R = 850 + 1.2 * q + 16 * math.sin(2.1 * q); x, z = R * math.cos(a), R * math.sin(a)
        if math.sin(a) > 0.93:
            continue
        k = 0.92 + 0.18 * math.sin(5 * q); toy(w, np.array([x, wave_(x, z) + 30, z]), on_(a + 1.57, 0.12 * math.sin(q), 1), k, (0, 1, 0, 3, 2)[q % 5])


def spill(w):
    w.part = "steel box with its doors open"
    c = np.array([-770.0, 60.0, 330.0]); f = W.unit(np.array([0.70, -0.42, 0.30])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(6):
        for e in (-1, 1):
            w.plate(c + f * (-125 + 50 * i) + s * 78 * e, s, u, (46, 14, 150), RUBY if i % 2 else JADE); w.plate(c + f * (-125 + 50 * i) + u * 82 * e, u, s, (46, 14, 146), RUBY if i % 2 else JADE)
    w.plate(c - f * 158, f, u, (150, 14, 150), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 190 + s * 122 * e, W.unit(s - f * 0.75 * e), u, (96, 13, 152), RUBY)
    for q in range(17):
        t = q / 16; p = c + f * (90 + 200 * t) + UP * (-380 * t * t) + s * 46 * math.sin(2.4 * q) + u * 32 * math.cos(3.1 * q)
        if float(np.linalg.norm(p)) > 590:
            toy(w, p, W.unit(np.array([math.sin(q), 0.6 * math.cos(2 * q), math.cos(q)])), 0.85, q % 4)
    w.part = "ship that is leaning over"
    c = np.array([458.0, -350.0, -800.0]); f = W.unit(np.array([0.867, 0.06, 0.498])); u = W.unit(UP + np.array([-0.1, 0, 0.42])); u = W.unit(u - f * float(u @ f)); s = np.cross(u, f)
    for i in range(-5, 6):
        h = 1 - max(0, abs(i) - 3) * 0.28
        for e in (-1, 1):
            w.plate(c + f * 78 * i + s * 74 * h * e - u * 60, W.unit(s * e - u * 0.2), f, (100, 16, 75), RUBY)
        w.plate(c + f * 78 * i, u, f, (140 * h, 14, 75), JADE)
        if -3 <= i <= 4:
            for j in range(3):
                for e in (-1, 1):
                    if (i * 3 + j * 5 + e) % 7:
                        w.plate(c + f * 78 * i + s * 33 * e + u * (38 + 54 * j), u, f, (60, 50, 73), (GOLD, JADE, RUBY)[(i + j + e) % 3])
    w.plate(c - f * 318 + u * 110, u, f, (130, 200, 62), W.BLUE); w.plate(c - f * 318 + u * 226, u, s, (52, 26, 168), GOLD)


def edges(w):
    w.part = "ice with a duck in it"
    c = np.array([800.0, -470.0, 440.0])
    for q in range(16):
        g = 2.39996 * q; d = np.array([math.cos(g), 0.9 * (1 - 2 * (q + 0.5) / 16), math.sin(g)]); w.plate(c + d * np.array([112, 118, 112]) + UP * 50, W.unit(d), W.unit(np.cross(d, UP)), (76, 12, 90), W.BLUE)
    duck_(w, c + UP * 34, np.array([-0.3, 0, 1.0]), 1.35)
    w.part = "beach"
    b = np.array([450.0, -520.0, 800.0])
    for i in range(-3, 4):
        for j in range(-1, 2):
            p = b + np.array([80.0 * i, 20 * (1 - j) * 0 + 6 * math.sin(i), 72.0 * j - 0.0006 * (80 * i) ** 2])
            if float(np.linalg.norm(p)) < 1110:
                w.plate(p, W.unit(UP + Z * 0.08 * j), X, (68, 18, 76), W.BLUE if (i + j) % 3 else GOLD)
    for i in range(6):
        toy(w, b + np.array([-210.0 + 64 * i, 28, -62]), Z, 0.72, (0, 1, 0, 2, 3, 0)[i])
    w.part = "man with a notebook"
    p, f, u, s = man(w, b + np.array([-60.0, 12, 26]), W.unit(np.array([-0.2, 0, -1])), RUBY, 0.62, GOLD, ((0.8, 0.8), (0.8, 0.8)), JADE); w.plate(p(74, 196, 0), W.unit(f - u), s, (54, 8, 74), JADE)
    w.part = "lady with a bucket"
    p, f, u, s = man(w, b + np.array([90.0, 12, 20]), W.unit(np.array([-0.5, 0, -1])), JADE, 0.58, GOLD, ((0.2, 0.2), (0.7, 0.3)), JADE); w.ring(p(0, 56, 0), u, 60, 90, 13, 12, JADE); w.ring(p(66, 96, -48), u, 25, 44, 9, 9, RUBY)
    w.part = "gull who has been sitting next to one"
    c = np.array([-300.0, 0, 850.0]); c[1] = wave_(c[0], c[2]) + 40; w.plate(c, W.unit(UP + X * 0.1), X, (34, 32, 74), W.BLUE); w.plate(c + np.array([30.0, 36, 0]), UP, X, (24, 30, 26), W.BLUE); w.plate(c + np.array([52.0, 36, 0]), UP, X, (9, 9, 28), GOLD); w.plate(c + np.array([-48.0, 8, 0]), UP, X, (24, 10, 40), JADE); duck_(w, c + np.array([110.0, -4, 6]), np.array([-1.0, 0, 0.1]), 0.95)
    w.part = "whale who came up to look"
    P = [np.array([-520.0, -640, 420]), np.array([-330.0, -585, 560]), np.array([-100.0, -545, 660]), np.array([150.0, -560, 660]), np.array([360.0, -640, 560]), np.array([520.0, -745, 400])]
    for i in range(len(P) - 1):
        a, b2 = P[i], P[i + 1]; d = W.unit(b2 - a); L = float(np.linalg.norm(b2 - a)); r = (74, 116, 124, 92, 48)[i]; m = 10
        for h in range(3):
            for k in range(m):
                g = math.tau * k / m; e1 = W.unit(np.cross(d, UP)); e2 = np.cross(e1, d); o = e1 * math.cos(g) + e2 * math.sin(g); rr = r * (1 - 0.0 * h); w.plate(a + d * L * (h + 0.5) / 3 + o * rr, o, d, (math.tau * rr / m * 0.94, 15, L / 3 * 0.95), JADE if o[1] > -0.3 else W.BLUE)
    w.ring(np.array([-330.0, -560.0, 672.0]), W.unit(np.array([-0.4, 0.2, 1.0])), 15, 11, 11, 8, GOLD)
    for e in (-1, 1):
        w.plate(P[-1] + np.array([50.0, -20, 58.0 * e]), W.unit(UP + X * 0.3), W.unit(Z * e + X * 0.5), (56, 13, 112), JADE)


def build(w):
    big(w)
    spill(w)
    edges(w)
    toys(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "duck", "beak", "eye of the duck", "tuft on the top", "body of the duck", "wing of the duck", "tail of the duck", "wave", "white top of a wave", "toy going round", "steel box with its doors open", "ship that is leaning over", "ice with a duck in it", "beach", "man with a notebook", "lady with a bucket", "gull who has been sitting next to one", "whale who came up to look")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Turtles", "cytoplasm": ("Longshipweather", "rings"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Sargassum", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Leatherback", "element": "Mass", "count": 3},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Porpita", "element": "Charge", "count": 4},
    {"species": "Albatross", "element": "Space", "count": 3},
]
HIVES = []
