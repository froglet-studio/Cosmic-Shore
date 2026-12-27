"""The moon, on the sixth of February 1971, just before it was time to go."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "moongolf"
SEED = 5349
NAME = "He Said That It Had Gone Miles and Miles and Miles"
DESCRIPTION = "They had done all of the work. They had got the rocks, and they had pulled the little cart up the hill, and they had put up the flag. There were a few minutes left. Then he said to the camera that he had something in his hand that might look familiar, and he took two golf balls out of a sock. He had made the club out of a stick for picking up dirt, and had put the end of a real one on it. The suit was so stiff that he could only use one arm. He missed. He hit more moon than ball. He had another go, and it went a few feet, sideways, and somebody at home said that it looked like a slice. Then he hit one properly. He said that it had gone miles and miles and miles. Fifty years later a man looked at the photographs very carefully with a computer, and he found both of them, and it was forty yards. But nobody had ever hit one on the moon before, and nobody has done it since, and it is still the best place for it, as there is no wind and there is nobody waiting behind you. The core is the ball, on its way."
ORIGIN = {
    "maker": "the only person who has played there",
    "today": "take a sock",
    "needs": "a huge golf ball with dimples all over it, flying, with a trail of dust behind it, an astronaut swinging a club with one arm, a second one watching with his hands on his hips, a javelin in a small crater next to the other ball, grey ground with craters and round edges, footprints everywhere, a lander with four legs and gold foil and a ladder, a flag with a stick along the top, a cart with two wheels and rocks in it, a camera on three legs, a sock, a small flag on a pin with a hole beside it that was not there before, low round hills, boulders, stars, and the Earth",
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
def golf_ball(w):
    n = 330; w.part = "dimple"
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.part = "dimple"; w.ring(d * 494, d, 31, 17, 13, 8, W.BLUE); w.part = "bottom of a dimple"; w.plate(d * 476, d, W.unit(np.cross(d, UP) + 0.01 * X), (38, 10, 38), JADE)
    w.part = "stripe on the ball"
    for q in range(7):
        a = -0.33 + 0.11 * q; d = W.unit(np.array([-math.sin(a), 0.30, math.cos(a)])); w.plate(d * 514, d, W.unit(np.cross(UP, d)), (24, 13, 50), RUBY)


def trail(w):
    r = np.random.default_rng(80); w.part = "trail of dust"
    for q in range(130):
        t = (q + 0.5) / 130; p = np.array([380.0 + 640 * t, -250 - 330 * t ** 1.5, 300 + 260 * t]) + r.normal(size=3) * (20 + 34 * t) * np.array([1, 1, 1])
        if np.linalg.norm(p) > 540 and p[1] > FL + 8 and np.linalg.norm(p) < 1100:
            d = W.unit(r.normal(size=3)); k = 30 - 16 * t; w.plate(p, d, W.tangent_pair(d)[0], (k, k * 0.5, k * 1.3), GOLD if q % 3 else W.BLUE)


def moon(w):
    r = np.random.default_rng(81); holes = [(-330.0, 640.0, 92.0), (520.0, 380.0, 110.0), (-600.0, 330.0, 100.0), (120.0, 470.0, 60.0), (-120.0, 860.0, 50.0), (-300.0, -600.0, 150.0), (430.0, -560.0, 130.0)]
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 78.0 * i + 39 * (j % 2), 78.0 * j
            if math.hypot(x, z) > 880:
                continue
            dip = 0.0; n = UP
            for a, b, R in holes:
                g = math.hypot(x - a, z - b)
                if g < R:
                    dip = -26.0; n = W.unit(UP + 0.35 * np.array([a - x, 0, b - z]) / R)
            w.part = "bottom of a crater" if dip else "ground of the moon"; w.plate(np.array([x, FL - 18 + dip + 9 * math.sin(x / 120) * math.cos(z / 100), z]), W.unit(n + 0.06 * r.normal(size=3)), X, (75, 15, 75), RUBY if dip else W.BLUE)
    w.part = "edge of a crater"
    for a, b, R in holes:
        m = int(R / 7)
        for q in range(m):
            t = math.tau * q / m; o = np.array([math.cos(t), 0, math.sin(t)]); p = np.array([a, FL + 2, b]) + o * R
            if math.hypot(p[0], p[2]) < 900:
                w.plate(p, W.unit(UP * 0.9 + o * 0.5), np.array([-o[2], 0, o[0]]), (34, 24, math.tau * R / m * 0.92), GOLD if R < 70 else JADE if q % 3 == 0 else W.BLUE)
    w.part = "low round hill"; n = 44
    for i in range(n):
        a = 2.36 + 4.72 * i / n; h = 120 + 130 * math.sin(1.4 * a) ** 2 + 40 * math.sin(3 * a)
        if math.sin(a) > 0.74:
            continue
        for y in range(int(h / 54) + 1):
            w.plate(on_(a, FL + 18 + 54 * y, 980 - 30 * y), on_(a, 0.45, 1), on_(a + 1.57, 0, 1), (52, 22, 4.72 * 1000 / n * 0.92), W.BLUE)
    w.part = "boulder"
    for q in range(26):
        a = 2.399963 * q; R = 600 + 260 * ((q * 0.618) % 1); d = W.unit(r.normal(size=3) + UP)
        if 0.9 < a % math.tau < 2.3:
            continue
        k = 24 + 34 * r.random(); w.plate(on_(a, FL + k * 0.3, R), d, W.tangent_pair(d)[0], (k, k * 0.8, k * 1.2), JADE if q % 3 == 0 else W.BLUE)
    w.part = "footprint"
    for q in range(60):
        t = q / 59; p = np.array([-560 + 960 * t + 14 * (-1) ** q, FL - 2, 640 + 110 * math.sin(4.2 * t) + 14 * (-1) ** q]); w.plate(p, UP, W.unit(np.array([1, 0, 0.5 * math.cos(4.2 * t)])), (14, 9, 26), RUBY)
    w.part = "star"
    for q in range(60):
        a = r.uniform(0, math.tau); y = r.uniform(120, 1000); p = on_(a, y, math.sqrt(1090 ** 2 - y * y)); w.plate(p, W.unit(-p), UP, (13, 6, 13), GOLD if q % 4 == 0 else W.BLUE)
    w.part = "Earth"; c = on_(2.44, 480, 800); R = 78
    for i in range(110):
        v = 1 - 2 * (i + 0.5) / 110; q = math.sqrt(1 - v * v); t = 2.399963 * i; d = np.array([q * math.cos(t), v, q * math.sin(t)]); land = math.sin(3 * t + 1) + math.sin(6 * v - t) > 0.55; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (25, 8, 25), GOLD if land else JADE if i % 5 else W.BLUE)


def astronaut(w, c, f, k, T):
    f = W.unit(f); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 17 * e * k + UP * 9 * k + f * 5 * k, UP, f, (25 * k, 17 * k, 42 * k), JADE)
        for q in range(2):
            w.ring(c + s * 17 * e * k + UP * (32 + 25 * q) * k, UP, 14 * k, 23 * k, 9 * k, 8, W.BLUE)
    for q in range(3):
        w.ring(c + UP * (82 + 24 * q) * k, UP, 32 * k, 23 * k, 13 * k, 10, W.BLUE if q != 1 else T)
    w.plate(c + UP * 112 * k - f * 46 * k, f, UP, (56 * k, 32 * k, 78 * k), T)
    for i in range(34):
        y = 1 - 2 * (i + 0.5) / 34; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 172 * k + d * 31 * k, d, W.unit(np.cross(d, UP) + 0.01 * X), (19 * k, 8 * k, 19 * k), GOLD if float(d @ f) > 0.35 and abs(d[1]) < 0.75 else W.BLUE)


def arm(w, c, f, k, e, P):
    s = np.cross(UP, W.unit(f)); Q = [c + UP * 134 * k + s * 40 * e * k] + P
    for a, b in zip(Q[:-1], Q[1:]):
        g = W.unit(b - a); L = np.linalg.norm(b - a); m = max(1, int(L / (24 * k)))
        for q in range(m):
            w.ring(a + g * L * (q + 0.5) / m, g, 11 * k, L / m * 0.92, 8 * k, 7, W.BLUE)


def everybody(w):
    w.part = "astronaut swinging a club"; c = np.array([330.0, FL + 6, 620.0]); f = W.unit(np.array([-0.35, 0, 0.94])); s = np.cross(UP, f); k = 1.6; astronaut(w, c, f, k, RUBY); h = c + UP * 176 * k - X * 92 * k; arm(w, c, f, k, -1 if s[0] > 0 else 1, [c + UP * 140 * k - X * 74 * k, h]); arm(w, c, f, k, 1 if s[0] > 0 else -1, [c + UP * 100 * k + X * 62 * k, c + UP * 66 * k + X * 56 * k])
    w.part = "club made of a stick"; g = W.unit(np.array([-0.55, 0.80, 0.15])); w.rod([h, h + g * 90 * k, h + g * 180 * k], 10, 10, 66, GOLD, normal=Z); w.plate(h + g * 188 * k - X * 13, Z, W.unit(X * -0.9 + UP * 0.2), (26, 24, 56), RUBY)
    w.part = "astronaut watching"; c = np.array([-190.0, FL + 6, 700.0]); f = W.unit(np.array([0.5, 0, -0.85])); s = np.cross(UP, f); k = 1.35; astronaut(w, c, f, k, GOLD)
    for e in (-1, 1):
        arm(w, c, f, k, e, [c + s * 76 * e * k + UP * 108 * k, c + s * 42 * e * k + UP * 84 * k])
    w.part = "javelin and the other ball"; c = np.array([-330.0, FL - 10, 640.0]); w.rod([c - X * 30, c + X * 30 + UP * 40, c + X * 90 + UP * 82], 8, 8, 50, W.BLUE, normal=Z)
    for i in range(14):
        v = 1 - 2 * (i + 0.5) / 14; q = math.sqrt(1 - v * v); t = 2.399963 * i; d = np.array([q * math.cos(t), v, q * math.sin(t)]); w.plate(c + np.array([-34.0, 14, 30]) + d * 13, d, W.unit(np.cross(d, UP) + 0.01 * X), (11, 5, 11), GOLD)
    w.part = "lander"; c = np.array([-560.0, FL, 420.0])
    for q in range(4):
        a = 0.785 + 1.571 * q; o = on_(a, 0, 1); w.rod([c + o * 66 + UP * 100, c + o * 118 + UP * 50, c + o * 146 + UP * 12], 13, 13, 50, GOLD, normal=on_(a + 1.57, 0, 1)); w.ring(c + o * 148 + UP * 6, UP, 20, 8, 20, 9, RUBY)
    for y in range(2):
        w.ring(c + UP * (72 + 46 * y), UP, 84, 43, 22, 8, GOLD)
    for y in range(3):
        w.ring(c + UP * (164 + 44 * y), UP, (66, 72, 50)[y], 41, 20, 9, W.BLUE if y % 2 else JADE)
    w.ring(c + UP * 34, UP, 30, 30, 9, 10, RUBY); f = W.unit(np.array([0.6, 0, 0.8])); s = np.cross(UP, f)
    for q in range(6):
        w.plate(c + f * (120 + 10 * (5 - q)) + UP * (20 + 24 * q), f, s, (7, 7, 40), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 62 + UP * 214 + s * 24 * e, f, UP, (26, 9, 24), RUBY)
    w.part = "flag with a stick along the top"; b = np.array([60.0, FL, 860.0]); w.rod([b, b + UP * 100, b + UP * 200], 9, 9, 60, W.BLUE, normal=Z); w.rod([b + UP * 200, b + UP * 200 - X * 60, b + UP * 200 - X * 120], 7, 7, 58, W.BLUE, normal=Z)
    for q in range(5):
        w.plate(b + UP * (186 - 15 * q) - X * 62 + Z * 4 * math.sin(2 * q), Z, X, (13, 5, 112), RUBY if q % 2 == 0 else GOLD)
    w.part = "cart with two wheels"; c = np.array([520.0, FL + 4, 700.0]); g = W.unit(np.array([-0.7, 0, 0.6])); s = np.cross(UP, g); w.plate(c + UP * 46, UP, g, (52, 9, 116), GOLD); w.rod([c - g * 58 + UP * 50, c - g * 100 + UP * 90, c - g * 140 + UP * 106], 8, 8, 40, GOLD, normal=s)
    for e in (-1, 1):
        w.ring(c + s * 40 * e + UP * 24, s, 25, 15, 11, 11, JADE)
    for q in range(4):
        w.plate(c + UP * 66 + g * (-36 + 24 * q), W.unit(UP + s * 0.3 * (-1) ** q), g, (26, 24, 20), W.BLUE if q % 2 else RUBY)
    w.part = "camera on three legs"; c = np.array([-420.0, FL + 4, 800.0])
    for q in range(3):
        o = on_(0.5 + 2.094 * q, 0, 1); w.rod([c + UP * 110, c + UP * 56 + o * 24, c + o * 50 + UP * 3], 7, 7, 50, GOLD, normal=on_(2.07 + 2.094 * q, 0, 1))
    g = W.unit(np.array([0.7, 0, -0.5])); w.plate(c + UP * 128, UP, g, (30, 32, 56), JADE); w.ring(c + UP * 128 + g * 38, g, 12, 20, 7, 8, RUBY)
    w.part = "sock"; c = np.array([210.0, FL + 6, 790.0]); w.plate(c + UP * 8, UP, X, (24, 15, 50), RUBY); w.plate(c + UP * 8 - X * 32 + Z * 14, UP, Z, (22, 15, 40), GOLD)
    w.part = "small flag on a pin"; b = np.array([-120.0, FL - 20, 860.0]); w.rod([b, b + UP * 70, b + UP * 150], 6, 6, 50, W.BLUE, normal=Z)
    for q in range(3):
        w.plate(b + UP * 134 - X * (14 + 18 * q), Z, UP, (17, 5, 36 - 11 * q), GOLD)


def build(w):
    golf_ball(w)
    trail(w)
    everybody(w)
    moon(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dimple", "bottom of a dimple", "stripe on the ball", "trail of dust", "ground of the moon", "bottom of a crater", "edge of a crater", "low round hill", "boulder", "footprint", "star", "Earth", "astronaut swinging a club", "club made of a stick", "astronaut watching", "javelin and the other ball", "lander", "flag with a stick along the top", "cart with two wheels", "camera on three legs", "sock", "small flag on a pin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Moonshot", "cytoplasm": ("Overhead", "layers"), "sky": "Lowpass"}
FLORA = [
    {"species": "Moonwort", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.48},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Gerrothorax", "element": "Mass", "count": 3},
    {"species": "Caprella", "element": "Time", "count": 2},
    {"species": "Clio", "element": "Charge", "count": 3},
    {"species": "Kerygmachela", "element": "Space", "count": 3},
]
HIVES = []
