"""The inside of a nesting box on an apple tree, with five in it, at breakfast."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "birdhole"
SEED = 5390
NAME = "It Says It Is From the Council"
DESCRIPTION = "There is one room and one hole, and the hole is the door and the window. It is exactly as wide as your mother. That is the whole idea of it. The person who made the box knew about cats. So there is a cat, and it can get one eye to the hole, or it can get one paw in it, and it cannot do both at the same time, and it has been thinking about that since six o'clock. It has tried being quiet. It has tried saying it was somebody else. Your mother is up in the corner with her wings out and is making herself as big as a goose. Your brother thinks that anything that comes to the door has got food, and has his mouth open. The core is the eye. It is very beautiful, in its way. It has not blinked yet."
ORIGIN = {
    "maker": "somebody who knew about cats",
    "today": "do not answer the door",
    "needs": "an eye as big as the door with a green ring and a black slit in it, fur all round it and whiskers coming in at the sides, one paw over the edge with the claws out, a room made of planks with the nails coming through, a round hole with the wood worn smooth, a nest of moss and hair with a cup in the middle, four chicks with their mouths open and one hiding, a mother with her wings out, half an egg shell for a chair, a caterpillar who was going to be breakfast and is now not sure, a spider in the corner who minds her own business, a feather bed, a calendar of twigs, a button and a bit of silver paper and somebody's shoelace, a beam of sun with dust in it, a snail on the ceiling, a crack with an ant looking through, apple blossom, and a bee who has got the wrong box",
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
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def eye_(w):
    """The core is one eye of the cat, looking in: rings round the way in, with the plates laid outward from the slit."""
    for k in range(17):
        th = 0.085 + 0.185 * k; n = max(5, int(math.tau * math.sin(th) * 490 / 62))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; d = np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)]); slit = abs(d[0]) < 0.17 * math.sqrt(max(0, 1 - (d[1] / 0.72) ** 2)) and d[2] > 0 and abs(d[1]) < 0.72; o = W.unit(np.array([d[0], d[1], 0]) - d * (d[0] ** 2 + d[1] ** 2) + 0.001 * X)
            if slit:
                continue
            w.part = "ring of the eye" if th < 0.98 else "white of the eye" if th < 1.3 else "back of the eye"; w.plate(d * 486, d, o, (math.tau * math.sin(th) * 490 / n - 5, 14, 86), (JADE if (q + k) % 5 else GOLD) if th < 0.98 else W.BLUE)
    w.part = "slit of the eye"
    for i in range(-1, 2):
        for j in range(-7, 8):
            y = 0.095 * j; half = 0.155 * math.sqrt(max(0, 1 - (y / 0.70) ** 2)); x = i * half * 0.66; d = np.array([x, y, math.sqrt(1 - x * x - y * y)])
            if half > 0.03:
                w.plate(d * 512, d, W.unit(UP - d * d[1]), (max(12, half * 490 * 0.64), 18, 44), RUBY)
    w.part = "light in the eye"; d = W.unit(np.array([0.27, 0.33, 0.9])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if abs(i) + abs(j) < 2:
                w.plate(d * 522 + s * 34 * i + u * 34 * j, d, u, (32, 14, 32), W.BLUE)


def fur(w):
    r = np.random.default_rng(5); w.part = "fur round the eye"
    for k in range(3):
        n = 44
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(a), math.sin(a), 0]); p = o * (505 + 34 * k) + Z * (212 - 64 * k); g = W.unit(o * 0.9 + Z * 0.5 - UP * 0.2 + r.normal(size=3) * 0.12)
            if np.linalg.norm(p) > 500:
                w.plate(p, W.unit(np.cross(g, np.cross(Z, o))), g, (44, 15, 96), RUBY if (q + k) % 4 else GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(4):
            y = -70 - 62 * q; A = np.array([500.0 * e, y, 330.0]); B = np.array([(650.0 - 20 * q) * e, y - 90 + 40 * (1 - q), 740.0]); M = (A + B) / 2 + np.array([60.0 * e, 34, 0]); w.rod([A, M, B], 9, 9, 60, W.BLUE, normal=UP, taper=lambda t: 1 - 0.6 * t)
    w.part = "paw over the edge"; c = np.array([-330.0, -495.0, 400.0]); w.rod([c + np.array([-20.0, -60, -110]), c, c + np.array([30.0, 20, 90])], 150, 76, 66, RUBY, normal=UP)
    for q in range(4):
        p = c + np.array([-54.0 + 40 * q, 20 - 8 * abs(q - 1.5), 150]); w.plate(p, UP, Z, (37, 52, 70), RUBY); w.part = "claw"; w.rod([p + Z * 32, p + Z * 66 - UP * 8, p + Z * 84 - UP * 40], 15, 13, 24, W.BLUE, normal=X, taper=lambda t: 1 - 0.6 * t); w.part = "paw over the edge"


def box(w):
    w.part = "front of the box"
    for i in range(-8, 9):
        for j in range(-7, 8):
            x, y = 92.0 * i, 88.0 * j; p = np.array([x, y, 330.0 - 10 * ((i + 8) % 2)])
            if math.hypot(x, y) > 640 and np.linalg.norm(p) < 1090:
                w.plate(p, Z, UP, (86, 22, 84), W.BLUE if (i * 3 + j) % 7 else GOLD)
    w.part = "edge of the hole"
    for k in range(2):
        for q in range(48):
            a = math.tau * q / 48; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * (606 + 26 * k) + Z * (352 + 14 * k), W.unit(Z - o * 0.5), np.cross(Z, o), (32, 24, 76), GOLD if k == 0 else JADE)
    w.part = "plank of the wall"
    for e in (-1, 1):
        for j in range(-6, 7):
            for k in range(4):
                p = np.array([(770.0 + 5 * (k % 2)) * e, 96.0 * j, 400.0 + 108 * k])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, X, Z, (90, 20, 103), W.BLUE if (j + 2 * k) % 5 else GOLD)
    w.part = "roof of the box"
    for i in range(-7, 8):
        for k in range(4):
            p = np.array([98.0 * i, 700.0 + 0.06 * 98 * i, 400.0 + 104 * k])
            if np.linalg.norm(p) < 1105:
                w.plate(p, UP, Z, (92, 20, 99), RUBY if (i + k) % 6 == 0 else W.BLUE)
    w.part = "nail coming through"
    for q in range(14):
        e = 1 if q % 2 else -1; p = np.array([740.0 * e, -480 + 74.0 * q, 470.0 + 60 * (q % 3)]); w.plate(p, UP, X, (9, 9, 52), GOLD)
    w.part = "crack in the wall"; c = np.array([752.0, 250.0, 560.0])
    for q in range(6):
        w.plate(c + UP * (31 * q - 80) + Z * 13 * (-1) ** q, X, W.unit(UP + Z * 0.8 * (-1) ** q), (11, 9, 37), RUBY)
    w.part = "ant looking through"
    for m in range(3):
        w.plate(c + np.array([-14.0, 10 + 15 * m, 9 * m]), X, UP, (14, 14, 14), RUBY)


def nest(w):
    r = np.random.default_rng(8); w.part = "nest of moss and hair"
    for k in range(7):
        for q in range(30):
            a = math.tau * (q + r.uniform()) / 30; R = 300 + 62 * k; c = np.array([0, -720.0 + 21 * k - 2.0 * k * k, 640.0]); p = c + np.array([math.cos(a) * R * 1.35, 0, math.sin(a) * R * 0.62])
            if 590 < np.linalg.norm(p) < 1110 and p[2] > 372 and abs(p[0]) < 745:
                w.plate(p, W.unit(UP + r.normal(size=3) * 0.35), W.unit(np.array([-math.sin(a), 0.2 * r.normal(), math.cos(a)]) + r.normal(size=3) * 0.3), (22, 15, 92), (GOLD, JADE, GOLD, W.BLUE)[(q + k) % 4])


def chick(w, c, look, k, wide):
    """A chick is a ball with a mouth: the mouth is most of it."""
    g = W.unit(look); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "chick"
    for i in range(34):
        v = 1 - 2 * (i + 0.5) / 34; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); w.plate(c + d * 70 * k, d, W.unit(np.cross(d, UP) + 0.01 * X), (33 * k, 12, 35 * k), W.BLUE if i % 4 else JADE)
    w.rod([c + UP * 50 * k, c + UP * 100 * k + g * 12 * k], 44 * k, 44 * k, 36 * k, W.BLUE, normal=s); h = c + UP * 122 * k + g * 18 * k; w.plate(h, UP, g, (62 * k, 58 * k, 62 * k), W.BLUE)
    for e in (-1, 1):
        w.plate(h + s * 34 * e * k + u * 12 * k + g * 10 * k, s, u, (16 * k, 10, 16 * k), RUBY)
    if wide:
        w.part = "open mouth of a chick"
        for q in range(12):
            a = math.tau * q / 12; o = s * math.cos(a) + u * math.sin(a) * 1.15
            w.plate(h + g * 62 * k + o * 36 * k, W.unit(o - g * 0.5), W.unit(np.cross(g, o)), (46 * k, 12, 21 * k), GOLD)
        w.plate(h + g * 44 * k, g, u, (50 * k, 12, 58 * k), RUBY)
    else:
        w.part = "chick"; w.plate(h + g * 42 * k, UP, g, (18 * k, 13, 24 * k), GOLD)
    w.part = "tuft on a chick"
    for q in range(4):
        w.plate(h + u * 46 * k + s * 13 * (q - 1.5) * k, g, W.unit(u + s * 0.35 * (q - 1.5)), (6, 6, 40 * k), JADE)


def family(w):
    for x, y, z, k, look in ((-230.0, -560.0, 640.0, 1.15, (0.35, 0.75, -0.7)), (-40.0, -590.0, 740.0, 1.1, (0.05, 0.8, -0.75)), (150.0, -580.0, 660.0, 1.2, (-0.25, 0.8, -0.7)), (330.0, -560.0, 730.0, 1.05, (-0.45, 0.7, -0.6))):
        chick(w, np.array([x, y, z]), np.array(look), k, True)
    chick(w, np.array([600.0, -560.0, 600.0]), np.array([-0.2, 0.1, 1.0]), 0.9, False)
    w.part = "mother with her wings out"; c = np.array([560.0, 380.0, 580.0]); f = W.unit(np.array([-0.55, -0.35, 0.55])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); orb(w, c, np.array([66, 84, 66]), 40, GOLD, 12); orb(w, c + u * 104 + f * 14, 46, 28, RUBY, 11); w.plate(c + u * 100 + f * 72, u, f, (17, 15, 44), W.BLUE); w.plate(c + u * 82 + f * 66, u, f, (15, 11, 30), W.BLUE)
    for e in (-1, 1):
        w.plate(c + u * 116 + f * 50 + s * 21 * e, f, u, (15, 11, 15), W.BLUE); w.part = "wing of the mother"
        for q in range(7):
            b = -0.35 + 0.30 * q; g = s * e * math.cos(b) + u * math.sin(b); L = 170 - 7 * abs(q - 3) * 2; w.plate(c + u * 22 + g * (58 + L / 2), f, g, (32, 9, L), JADE if q % 2 else RUBY)
        w.part = "mother with her wings out"
    for q in range(5):
        w.plate(c - u * 118 + s * 19 * (q - 2) - f * 14, f, W.unit(u - s * 0.18 * (q - 2)), (17, 8, 86), JADE)


def things(w):
    w.part = "half an egg shell"; c = np.array([-560.0, -560.0, 610.0])
    for k in range(3):
        n = (6, 11, 14)[k]; b = 0.45 + 0.45 * k
        for q in range(n):
            a = math.tau * q / n; d = np.array([math.sin(b) * math.cos(a), -math.cos(b), math.sin(b) * math.sin(a)]); w.plate(c + d * 78, d, W.unit(np.cross(UP, d)), (34, 8, 78 * math.sin(b) * math.tau / n - 4), W.BLUE if (q + k) % 4 else RUBY)
    w.part = "caterpillar who is not sure"; c = np.array([430.0, -395.0, 860.0])
    for q in range(8):
        w.plate(c + np.array([-31.0 * q, 40 * math.sin(math.pi * q / 7) ** 2 + 6, 5 * math.sin(q)]), UP, X, (30, 34, 27), JADE if q else GOLD)
        w.plate(c + np.array([-31.0 * q, 40 * math.sin(math.pi * q / 7) ** 2 - 16, 5 * math.sin(q)]), Z, UP, (8, 24, 12), RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([12.0, 34, 9 * e]), Z, W.unit(UP + X * 0.4), (5, 5, 26), RUBY); w.plate(c + np.array([18.0, 10, 9 * e]), X, UP, (9, 6, 11), W.BLUE)
    w.part = "web in the corner"; o = np.array([-690.0, 610.0, 560.0]); arms = [W.unit(np.array([math.cos(b), -math.sin(b), 0.12])) for b in (0.02, 0.40, 0.78, 1.16, 1.54)]
    for g in arms:
        w.plate(o + g * 160, Z, g, (4, 4, 300), W.BLUE)
    for k in range(1, 6):
        for A, B in zip(arms, arms[1:]):
            P, Q = o + A * 56 * k, o + B * 56 * k; w.plate((P + Q) / 2, Z, W.unit(Q - P), (4, 4, np.linalg.norm(Q - P) - 6), W.BLUE)
    w.part = "spider who minds her own business"; c = o + np.array([130.0, -130.0, 34]); orb(w, c, 32, 20, RUBY, 10); w.plate(c + np.array([26.0, 26, 6]), Z, W.unit(X + UP), (28, 24, 28), RUBY)
    for e in (-1, 1):
        for q in range(4):
            g = W.unit(X * e * math.cos(0.5 * q - 0.7) + UP * math.sin(0.5 * q - 0.7)); w.plate(c + g * 54, Z, g, (6, 7, 54), RUBY)
    w.part = "feather bed"; r = np.random.default_rng(12)
    for q in range(9):
        c = np.array([-600.0 + 62 * (q % 3) + 10 * r.normal(), -505.0 + 18 * (q // 3), 480.0 + 50 * (q // 3)]); g = W.unit(np.array([r.normal(), 0.2, r.normal()])); w.plate(c + UP * 30, UP, g, (36, 7, 116), W.BLUE); w.plate(c + UP * 36, UP, g, (6, 7, 130), GOLD)
    w.part = "treasure"; c = np.array([-420.0, -470.0, 800.0]); w.ring(c, W.unit(UP + Z * 0.7), 44, 12, 22, 15, RUBY); w.ring(c, W.unit(UP + Z * 0.7), 14, 12, 10, 6, RUBY); w.plate(c + np.array([110.0, 5, 40]), W.unit(UP + Z * 0.5 + X * 0.2), W.unit(X + Z * 0.3), (62, 5, 74), W.BLUE); w.plate(c + np.array([124.0, 14, 46]), W.unit(UP + Z * 0.3 - X * 0.5), W.unit(X + Z), (40, 5, 40), JADE)
    w.rod([np.array([-700.0, -330, 640]), np.array([-690.0, -430, 700]), np.array([-600.0, -440, 760]), np.array([-520.0, -400, 790]), np.array([-500.0, -340, 780])], 11, 9, 30, JADE, normal=Z); w.part = "calendar of twigs"
    for q in range(12):
        w.plate(np.array([-752.0, 260.0 - 50 * (q // 5) * 1.6, 480.0 + 25 * (q % 5)]), X, W.unit(UP + Z * (0.9 if q % 5 == 4 else 0)), (8, 9, 62), GOLD)
    w.part = "beam of the sun"
    for q in range(9):
        t = q / 8; A = np.array([540.0, 560.0, 350.0]); B = np.array([-330.0, -330.0, 900.0]); g = W.unit(B - A); w.plate(A + (B - A) * t, W.unit(np.cross(g, X)), g, (9, 6, 78), GOLD)
    w.part = "dust in the sun"
    for q in range(34):
        t = r.uniform(); p = np.array([540.0, 560.0, 350.0]) * (1 - t) + np.array([-330.0, -330.0, 900.0]) * t + r.normal(size=3) * 40; w.plate(p, Z, W.unit(X + UP), (7, 6, 7), GOLD)
    w.part = "snail on the ceiling"; c = np.array([-250.0, 650.0, 640.0]); w.plate(c + UP * 12, UP, X, (34, 24, 124), JADE); w.ring(c - UP * 42 - X * 6, Z, 42, 40, 16, 13, GOLD); w.ring(c - UP * 42 - X * 6, Z, 19, 46, 14, 8, RUBY); w.plate(c + X * 70 - UP * 14, Z, W.unit(X - UP), (24, 23, 54), JADE)
    for e in (-1, 1):
        w.plate(c + X * 92 - UP * 48 + Z * 10 * e, Z, W.unit(X * 0.4 - UP), (6, 6, 34), JADE)
    w.part = "apple blossom"
    for q in range(6):
        c = np.array([-330.0 + 130 * q, 610.0 - 26 * (q % 2), 420.0])
        for m in range(5):
            b = math.tau * m / 5 + q; g = X * math.cos(b) + UP * math.sin(b); w.plate(c + g * 25, W.unit(Z + g * 0.4), g, (27, 7, 34), W.BLUE if m % 2 else RUBY)
        w.plate(c + Z * 6, Z, UP, (15, 11, 15), GOLD)
    w.part = "bee who has got the wrong box"; c = np.array([-330.0, 330.0, 700.0]); g = W.unit(np.array([0.9, 0.2, 0.1])); s = W.unit(np.cross(UP, g))
    for q in range(5):
        w.plate(c + g * (44 - 24 * q), g, UP, ((40, 54, 58, 48, 28)[q], 21, (40, 54, 58, 48, 28)[q]), GOLD if q % 2 == 0 else RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 54 + s * 24 * e, W.unit(s * e + UP * 0.2), W.unit(UP - g * 0.5), (34, 6, 74), W.BLUE); w.plate(c + g * 60 + UP * 20 + s * 9 * e, s, W.unit(g + UP), (5, 5, 30), RUBY)


def build(w):
    eye_(w)
    fur(w)
    box(w)
    nest(w)
    family(w)
    things(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ring of the eye", "white of the eye", "back of the eye", "slit of the eye", "light in the eye", "fur round the eye", "whisker", "paw over the edge", "claw", "front of the box", "edge of the hole", "plank of the wall", "roof of the box", "nail coming through", "crack in the wall", "ant looking through", "nest of moss and hair", "chick", "open mouth of a chick", "tuft on a chick", "mother with her wings out", "wing of the mother", "half an egg shell", "caterpillar who is not sure", "web in the corner", "spider who minds her own business", "feather bed", "treasure", "calendar of twigs", "beam of the sun", "dust in the sun", "snail on the ceiling", "apple blossom", "bee who has got the wrong box")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clutch", "membrane": "Shelaiditherself", "cytoplasm": ("Hatchery", "clumps"), "sky": "Whichnumber"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SpindleBerry", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.47},
]
FAUNA = [
    {"species": "Siskin", "element": "Mass", "count": 4},
    {"species": "Dryocopus", "element": "Time", "count": 3},
    {"species": "Agapornis", "element": "Charge", "count": 3},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
