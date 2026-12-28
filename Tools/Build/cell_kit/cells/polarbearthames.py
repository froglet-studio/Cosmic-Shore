"""The river at the foot of the Tower of London, one morning in 1252."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "polarbearthames"
SEED = 5368
NAME = "He Is Allowed Out to Fish"
DESCRIPTION = "The King of Norway sent the King of England a present, and it was white, and it walked down the gangplank and looked at everybody. They called it a pale bear. Nobody had seen one. The king wrote to the sheriffs of London and told them to pay fourpence a day for its food, and the sheriffs worked out what that came to in a year and were not pleased. So the king wrote again. He told them to buy a muzzle and a chain, and one good long strong rope, and let the bear go and catch its own. So most mornings it walked out of the gate of the Tower and down the steps and into the Thames, with a man holding on to the other end, and everybody in London came to look. The bear did not mind London at all. It thought that the water was a bit warm. The core is the bear, and it is mostly breakfast."
ORIGIN = {
    "maker": "a king of Norway who wanted to be remembered",
    "today": "let him get his own breakfast",
    "needs": "a very large white bear sitting in the river up to his middle with a fish just out of reach, a long strong rope with a keeper on the end of it who is leaning back, a tower with four corner turrets and flags, a gate with teeth, steps down to the water with wet footprints, a crowd on the bank pointing, two sheriffs counting pennies, a king with a letter, a boat with a man who has stopped rowing, fish going every way, a bridge with houses all along it, swans moving off, an elephant looking over the wall who has only just come, three leopards who were also a present, a heron who was here first, a muzzle left on a post, a small girl in the front, ripples, and a bucket for what he does not finish",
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
RIVER = -350.0
BANK = -575.0


def egg(w, c, g, R, n, T, part):
    """A round thing made of plates that looks along g."""
    w.part = part; s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); m = W.unit(g * d[2] / R[2] + u * d[1] / R[1] + s * d[0] / R[0]); k = 3.0 * math.sqrt((R[0] * R[1] * R[2]) ** (2 / 3) / n); w.plate(c + g * d[2] * R[2] + u * d[1] * R[1] + s * d[0] * R[0], m, W.unit(np.cross(m, X) + 0.001 * Z), (k * 0.86, 13, k * 0.95), T)


def bear(w):
    """He is sitting down in it. Only the fish are worried."""
    N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.part = "bear"
        if d[1] < 0.86:
            w.plate(d * 484, d, W.unit(-UP + d * d[1] + 0.12 * np.cross(d, UP) * (-1) ** i), (54, 12, 70), W.BLUE if d[1] > -0.62 or i % 3 else JADE)
    h = np.array([0.0, 630.0, 170.0]); g = W.unit(np.array([0.24, -0.40, 0.90])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); egg(w, h, g, (212, 186, 196), 160, W.BLUE, "bear"); egg(w, h + g * 208 - u * 44, g, (92, 72, 92), 44, W.BLUE, "muzzle of the bear"); w.part = "nose of the bear"; w.plate(h + g * 334 - u * 14, g, s, (50, 30, 82), RUBY); w.plate(h + g * 326 - u * 62, g, u, (13, 16, 38), RUBY); w.part = "smile of the bear"
    for e in (-1, 1):
        for q in range(3):
            w.plate(h + g * (322 - 13 * q) - u * (93 - 4.2 * q * q) + s * (15 + 27 * q) * e, g, W.unit(s * e + u * 0.25 * q), (15, 16, 28), RUBY)
        w.part = "eye of the bear"; c = h + g * 178 + s * 84 * e + u * 48; f = W.unit(g + s * 0.42 * e + u * 0.2); w.ring(c + f * 10, f, 34, 14, 12, 11, GOLD); w.plate(c + f * 12, f, u, (40, 16, 44), RUBY); c = h + s * 150 * e + u * 152; w.part = "ear of the bear"; f = W.unit(g + s * 0.3 * e); w.ring(c, f, 52, 40, 24, 13, W.BLUE); w.plate(c - f * 5, f, u, (62, 16, 62), RUBY); w.part = "smile of the bear"
    for tip, e in ((np.array([-600.0, -70.0, 560.0]), -1), (np.array([690.0, 300.0, 440.0]), 1)):
        a = np.array([440.0 * e, 250.0, 180.0]); m = np.array([640.0 * e, 60.0 if e < 0 else 150.0, 330.0]); w.part = "arm of the bear"; w.rod([a, m, tip], 136, 120, 62, W.BLUE, normal=Z, taper=lambda t: 1.0 - 0.15 * t); f = W.unit(tip - m); o = W.unit(np.cross(f, Z)); w.part = "paw of the bear"; c = tip + f * 58; z = W.unit(np.cross(o, f)); w.plate(c, z, f, (132, 92, 92), W.BLUE); w.plate(c + z * 53, z, f, (68, 13, 46), RUBY)
        for q in range(4):
            w.plate(c + f * 33 + o * 31 * (q - 1.5) + z * 53, z, f, (19, 12, 20), RUBY); w.part = "claw"; w.plate(c + f * 68 + o * 32 * (q - 1.5) + z * 18, z, f, (15, 17, 40), GOLD); w.part = "paw of the bear"
    w.part = "collar"; w.ring(np.array([0.0, 452.0, 40.0]), W.unit(UP + Z * 0.12), 216, 40, 24, 30, GOLD); a = np.array([228.0, 446.0, 110.0]); e = np.array([360.0, BANK + 118, 800.0]); b = np.array([980.0, 60, 560.0]); P = [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 40)]; w.part = "rope"; w.rod(P, 17, 17, 30, GOLD, normal=Z); return e


def fish(w):
    """The one that he nearly had."""
    c = np.array([830.0, 590.0, 330.0]); g = W.unit(np.array([0.42, 0.88, 0.1])); o = W.unit(np.cross(g, Z)); z = np.cross(o, g); w.part = "fish he nearly had"
    for k in range(9):
        t = (k - 4) / 4.6; R = 62 * math.sqrt(1 - t * t); w.ring(c + g * 27 * (k - 4), g, R, 23, 11, max(7, int(R / 4.4)), JADE if k % 3 else RUBY)
    w.part = "tail of the fish"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c - g * (142 + 18 * q) + o * (12 + 20 * q) * e, z, W.unit(-g + o * 0.7 * e), (16, 12, 50), RUBY)
    w.part = "eye of the fish"; w.plate(c + g * 70 + z * 58, z, g, (24, 14, 24), GOLD); w.plate(c + g * 70 + z * 69, z, g, (11, 7, 11), RUBY); w.part = "fin of the fish"
    for q in range(4):
        w.plate(c + o * 84 - g * (18 * q - 30), z, W.unit(o - g * 0.5), (14, 9, 46), RUBY); w.plate(c - o * 80 - g * (18 * q - 4), z, W.unit(-o - g * 0.5), (14, 9, 32), RUBY)
    r = np.random.default_rng(6); w.part = "splash"
    for q in range(34):
        p = c - g * (190 + 13 * q) + r.normal(0, 26 + q, 3) * np.array([1, 0.6, 0.7])
        if 640 < np.linalg.norm(p) < 1120:
            w.plate(p, W.unit(r.normal(0, 1, 3)), g, (12, 10, 32), JADE)


def river(w):
    w.part = "river"
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 72.0 * i, 72.0 * j; y = RIVER + 13 * math.sin(0.011 * x + 0.017 * z) + 7 * math.sin(0.03 * z - 0.01 * x)
            if math.hypot(x, z) < 980 and z < 640 and math.hypot(x, z) > 400:
                w.plate(np.array([x, y, z]), W.unit(np.array([-0.14 * math.cos(0.011 * x + 0.017 * z), 1, -0.1 * math.cos(0.03 * z)])), X, (68, 12, 68), JADE if math.sin(0.03 * z - 0.01 * x) > 0.55 else W.BLUE)
    w.part = "ripple"
    for R in (470, 540, 615):
        n = int(R * math.tau / 58)
        for q in range(n):
            a = math.tau * q / n; p = np.array([R * math.cos(a), RIVER + 32, R * math.sin(a)])
            if p[2] < 640 and np.linalg.norm(p) < 1100:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (13, 12, 46), JADE)
    w.part = "splash"; r = np.random.default_rng(4)
    for q in range(110):
        a = r.uniform(0, math.tau); R = r.uniform(500, 640); h = r.uniform(0, 1) ** 1.6 * 230; p = np.array([R * math.cos(a) * 1.05, RIVER + 30 + h, R * math.sin(a)]); k = r.uniform(12, 24)
        if np.linalg.norm(p) > 600 and p[2] < 620:
            w.plate(p, W.unit(r.normal(0, 1, 3)), W.unit(p * np.array([1, 0, 1]) + UP * 200), (k * 0.6, k * 0.5, k * 1.6), JADE if q % 3 else W.BLUE)


def tower(w):
    w.part = "wall of the tower"; C = np.array([-60.0, -130.0, -760.0])
    for side, (o, t) in enumerate(((Z, X), (X, -Z), (-X, Z))):
        for i in range(-3, 4):
            for k in range(8):
                p = C + o * (170 if side == 0 else 230) + t * 66 * i * (1 if side == 0 else 0.72) + UP * (62 * k - 250)
                if np.linalg.norm(p) < 1120:
                    hole = k in (3, 5) and i % 2; w.plate(p, o, t, (58, 22, 62 if side == 0 else 45), W.BLUE if not hole else GOLD)
    for ex in (-1, 1):
        w.part = "turret"; c = C + np.array([235.0 * ex, 0, 175.0])
        for k in range(9):
            w.ring(c + UP * (62 * k - 250), UP, 54, 58, 18, 9, W.BLUE if k % 4 else JADE)
        for k in range(4):
            w.ring(c + UP * (300 + 30 * k), UP, 52 - 14 * k, 28, 13, max(5, 9 - k), RUBY)
        w.part = "flag"; w.plate(c + UP * 440, X, UP, (9, 9, 90), GOLD)
        for k in range(3):
            w.plate(c + UP * (462 - 4 * k) + X * (24 + 36 * k), Z, X, (40 - 8 * k, 8, 33), RUBY if k % 2 == 0 else GOLD)
    w.part = "gate with teeth"; c = np.array([-740.0, RIVER + 16, 400.0]); f = W.unit(np.array([0.55, 0, 0.55])); s = np.cross(UP, f)
    for e in (-1, 1):
        for k in range(4):
            w.plate(c + s * 92 * e + UP * (32 + 60 * k), f, UP, (54, 62, 56), W.BLUE if (k + e) % 3 else JADE)
    for q in range(7):
        a = math.pi * (q + 0.5) / 7; d = s * math.cos(a) + UP * math.sin(a); w.plate(c + UP * 236 + d * 92, d, f, (42, 40, 62), W.BLUE if q % 2 else JADE)
    for q in range(4):
        w.plate(c + UP * 210 + s * 34 * (q - 1.5), f, UP, (11, 11, 128), RUBY); w.plate(c + UP * 138 + s * 34 * (q - 1.5), f, UP, (6, 8, 16), RUBY)
    for k in range(2):
        w.plate(c + UP * (180 + 44 * k) + f * 13, f, s, (10, 9, 126), RUBY)
    w.part = "bridge with houses all along"
    for q in range(13):
        a = -0.62 + 1.24 * q / 12; p = np.array([1010 * math.cos(a) * -1, RIVER + 92, 1010 * math.sin(a) - 40]); g = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([-math.cos(a), 0, math.sin(a)])
        if np.linalg.norm(p) > 1130 or p[2] > 420:
            continue
        w.plate(p, UP, g, (92, 18, 92), W.BLUE); h = 66 + 30 * (q * 5 % 3); w.plate(p + UP * (h / 2 + 10), o, UP, (74, 66, h), (RUBY, W.BLUE, GOLD)[q % 3])
        for e in (-1, 1):
            w.plate(p + UP * (h + 24) + g * 19 * e, W.unit(UP + g * 0.9 * e), o, (56, 9, 82), JADE)
        if q % 3 == 1:
            for k in range(2):
                w.plate(p - UP * (34 + 46 * k), o, UP, (40, 56, 42), W.BLUE)


def london(w, e):
    bank = BANK; w.part = "bank of the river"
    for i in range(-12, 13):
        for j in range(4):
            x, z = 68.0 * i, 690.0 + 66 * j
            if math.hypot(math.hypot(x, z), bank) < 1120:
                w.plate(np.array([x, bank - 12, z]), UP, X, (62, 14, 64), W.BLUE if (i * 3 + j) % 5 else JADE)
    w.part = "steps to the water"
    for k in range(9):
        w.plate(np.array([-420.0, bank + 2 + 23 * (8 - k), 560 + 27.0 * k]), UP, X, (30, 21, 190), W.BLUE if k % 2 else GOLD)
    w.part = "wet footprint"
    for q in range(6):
        c = np.array([-360.0 + 58 * q, bank + 2, 780 + 22.0 * (-1) ** q]); w.plate(c, UP, X, (24, 6, 27), JADE)
        for m in range(3):
            w.plate(c + np.array([21.0, 0, 11.0 * (m - 1)]), UP, X, (7, 6, 9), JADE)
    w.part = "keeper leaning back"; c = np.array([330.0, bank, 850.0]); u = W.unit(UP - X * 0.55); f = W.unit(X + UP * 0.5); s = Z
    for t in (-1, 1):
        w.rod([c - X * 10 + s * 12 * t + UP * 46, c + X * 34 + s * 15 * t + UP * 6], 18, 18, 30, W.BLUE, normal=s); w.plate(c + X * 44 + s * 15 * t + UP * 6, UP, X, (17, 11, 34), RUBY)
    w.plate(c - X * 32 + UP * 76, f, u, (48, 32, 70), RUBY); w.plate(c - X * 62 + UP * 130, f, u, (32, 32, 34), GOLD); w.plate(c - X * 74 + UP * 150, u, f, (38, 11, 40), JADE)
    for t in (-1, 1):
        w.rod([c - X * 42 + UP * 98 + s * 26 * t, e + s * 9 * t - UP * 10], 13, 13, 30, RUBY, normal=UP)
    w.part = "person pointing"
    for q in range(11):
        x = (-250, -190, -130, -70, -10, 50, 110, 170, 460, 520, -310)[q]; z = 740.0 + 46 * (q % 2)
        folk(w, np.array([float(x), bank, z]), W.unit(np.array([0.5 if x < 460 else 0.2, 0, -1.0])), (JADE, RUBY, W.BLUE, GOLD)[q % 4], 0.86 + 0.08 * (q % 3), GOLD, ((0.15, 1.1) if q % 2 else (0.5, 0.2), (0.4, -0.1)), W.BLUE)
    w.part = "small girl in the front"; folk(w, np.array([230.0, bank, 712.0]), W.unit(np.array([0.7, 0, -0.7])), GOLD, 0.6, GOLD, ((0.2, 1.1), (0.2, 1.1)), RUBY); w.part = "sheriff counting pennies"
    for q in range(2):
        c = np.array([-60.0 + 100 * q, bank, 880.0]); folk(w, c, W.unit(np.array([0.5 - q, 0, 0.7])), RUBY, 1.0, GOLD, ((0.7, 0.5), (0.7, 0.5)), JADE)
    for q in range(12):
        w.plate(np.array([-10.0 + 10 * (q % 3) - 5, bank + 5 + 9 * (q // 3), 916.0 + 3 * (q % 2)]), UP, X, (9, 6, 9), GOLD)
    w.part = "king with a letter"; c = np.array([-200.0, bank, 860.0]); folk(w, c, W.unit(np.array([0.6, 0, 0.6])), JADE, 1.15, GOLD, ((0.8, 0.6), (0.4, 0.0)), GOLD)
    for q in range(5):
        a = math.tau * q / 5; w.plate(c + UP * 168 + np.array([17 * math.cos(a), 0, 17 * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), UP, (10, 6, 25), GOLD)
    w.plate(c + np.array([44.0, 96, 60.0]), W.unit(np.array([0.5, 0.4, 0.7])), UP, (42, 5, 54), W.BLUE); w.part = "bucket"; c = np.array([400.0, bank, 760.0])
    for k in range(3):
        w.ring(c + UP * (14 + 21 * k), UP, 22 + 3 * k, 20, 7, 10, GOLD if k % 2 else W.BLUE)
    w.part = "muzzle left on a post"; c = np.array([-330.0, bank, 850.0]); w.plate(c + UP * 46, X, UP, (15, 15, 92), RUBY)
    for k in range(3):
        w.ring(c + UP * 100 + Z * (16 * k - 6), Z, 27 - 5 * k, 7, 6, 10, GOLD)


def others(w):
    y = RIVER + 26; w.part = "boat"; c = np.array([-230.0, y + 10, 590.0]); g = W.unit(np.array([0.9, 0, 0.25])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.rod([c - g * 110 + UP * 22, c - g * 50 + s * 38 * e, c + g * 50 + s * 38 * e, c + g * 110 + UP * 22], 40, 11, 44, RUBY, normal=UP)
    w.plate(c - UP * 14, UP, g, (52, 9, 150), GOLD); folk(w, c - UP * 6, g, W.BLUE, 0.85, GOLD, ((0.8, 0.0), (0.8, 0.0)), JADE)
    for e in (-1, 1):
        w.rod([c + s * 42 * e + UP * 30 + g * 10, c + s * 118 * e - UP * 14 + g * 60], 9, 9, 40, GOLD, normal=UP)
    w.part = "swan moving off"
    for q in range(3):
        c = np.array([-560.0 - 75 * q, y, 240.0 - 90 * q]); g = W.unit(np.array([-0.8, 0, -0.4])); w.plate(c + UP * 18, UP, g, (50, 34, 84), W.BLUE); w.rod([c + UP * 34 + g * 36, c + UP * 80 + g * 34, c + UP * 98 + g * 58], 13, 13, 24, W.BLUE, normal=np.cross(UP, g)); w.plate(c + UP * 94 + g * 82, UP, g, (12, 9, 22), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 46 - g * 14 + np.cross(UP, g) * 22 * e, W.unit(UP + np.cross(UP, g) * e), g, (28, 9, 72), W.BLUE)
    w.part = "fish going every way"; r = np.random.default_rng(9)
    for q in range(26):
        a = r.uniform(0, math.tau); R = r.uniform(620, 900); c = np.array([R * math.cos(a), RIVER - r.uniform(60, 190), R * math.sin(a)]); g = W.unit(np.array([-math.sin(a), r.uniform(-0.2, 0.2), math.cos(a)])) * (-1) ** q; T = (JADE, RUBY, GOLD)[q % 3]
        if c[2] < 600 and np.linalg.norm(c) > 640:
            w.plate(c, np.cross(UP, g), g, (28, 13, 62), T); w.plate(c - g * 44, np.cross(UP, g), W.unit(UP + g * 0.3), (18, 8, 40), T)
    w.part = "elephant looking over the wall"; c = np.array([470.0, 60.0, -640.0]); f = W.unit(np.array([0.1, -0.1, 1.0])); s = W.unit(np.cross(UP, f))
    for i in range(46):
        v = 1 - 2 * (i + 0.5) / 46; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(c + d * 92, d, W.unit(np.cross(d, UP) + 0.01 * X), (42, 15, 42), JADE)
    for e in (-1, 1):
        w.plate(c + f * 100 + s * 44 * e + UP * 22, f, UP, (20, 12, 24), RUBY)
        for i in range(-1, 2):
            for j in range(3):
                w.plate(c + s * (118 + 44 * j) * e + UP * 48 * i, W.unit(f - s * 0.3 * e), UP, (41, 12, 44 if j < 2 or i == 0 else 30), JADE if j < 2 else W.BLUE)
        w.plate(c + f * 120 + s * 46 * e - UP * 62, W.unit(s), W.unit(f - UP * 0.6), (15, 15, 90), W.BLUE)
    w.rod([c + f * 94 - UP * 20, c + f * 140 - UP * 90, c + f * 150 - UP * 180, c + f * 180 - UP * 230], 42, 40, 32, JADE, normal=s, taper=lambda t: 1.0 - 0.5 * t); w.part = "wall for looking over"
    for k in range(9):
        for j in range(4):
            w.plate(np.array([330.0 + 62 * k, -250 - 62.0 * j, -560 - 6.0 * k]), Z, X, (56, 40, 57), W.BLUE if (k + j) % 4 else GOLD)
        if k % 2 == 0:
            w.plate(np.array([330.0 + 62 * k, -192, -560 - 6.0 * k]), Z, X, (46, 40, 57), W.BLUE)
    w.part = "leopard who was also a present"
    for q in range(3):
        c = np.array([590.0 + 105 * q, -150.0, -570 - 15.0 * q]); g = X * (-1) ** q; w.plate(c, UP, g, (34, 32, 78), GOLD); w.plate(c + g * 54 + UP * 20, UP, g, (32, 30, 34), GOLD); w.rod([c - g * 42, c - g * 66 - UP * 30, c - g * 60 - UP * 74], 9, 9, 28, GOLD, normal=Z)
        for m in range(4):
            w.plate(c + g * (18 * m - 28) + UP * (5 * (-1) ** m) + Z * 19, Z, UP, (9, 6, 10), RUBY)
    w.part = "heron who was here first"; c = np.array([420.0, y - 6, 600.0]); w.rod([c, c + UP * 74], 7, 7, 30, GOLD, normal=Z); w.plate(c + UP * 92, W.unit(UP + X * 0.3), X, (26, 24, 62), JADE); w.rod([c + UP * 102 - X * 28, c + UP * 140 - X * 20, c + UP * 160 - X * 34], 10, 10, 24, W.BLUE, normal=Z); w.plate(c + UP * 160 - X * 62, UP, X, (8, 7, 40), GOLD)


def build(w):
    end = bear(w)
    fish(w)
    river(w)
    tower(w)
    london(w, end)
    others(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fish he nearly had", "tail of the fish", "fin of the fish", "eye of the fish", "muzzle of the bear", "smile of the bear", "arm of the bear", "nose of the bear", "eye of the bear", "ear of the bear", "paw of the bear", "claw", "collar", "bear", "rope", "ripple", "splash", "river", "wall of the tower", "turret", "flag", "gate with teeth", "bridge with houses all along", "bank of the river", "steps to the water", "wet footprint", "keeper leaning back", "person pointing", "small girl in the front", "sheriff counting pennies", "king with a letter", "bucket", "muzzle left on a post", "boat", "swan moving off", "fish going every way", "elephant looking over the wall", "wall for looking over", "leopard who was also a present", "heron who was here first")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Belfry", "membrane": "Cataract", "cytoplasm": ("Dryingday", "streams"), "sky": "River"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Willow", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Iris", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Swan", "element": "Mass", "count": 4},
    {"species": "Thunnus", "element": "Time", "count": 2},
    {"species": "Bear", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
