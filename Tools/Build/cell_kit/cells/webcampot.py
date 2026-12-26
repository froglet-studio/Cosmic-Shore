"""The corridor outside a computer laboratory in Cambridge, in 1991."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "webcampot"
SEED = 5356
NAME = "Four Floors Down and There Is None Left"
DESCRIPTION = "There was one coffee pot for the whole building. If you worked upstairs you could walk down all the stairs to it, and find that somebody else had just had the last of it, and walk up all the stairs again. So they pointed a camera at the pot, and two of them wrote a program, which took about a day, and after that there was a very small grey picture of the coffee pot in the corner of everybody's screen. It moved about three times a minute, which is as fast as coffee does. Then they let the rest of the world look at it too. More than two million people did, and a lot of them were a long way from Cambridge and could not have had any. Somebody left a lamp on at night for the ones in other countries. Ten years later the pot was switched off, and that was in the newspapers, and somebody paid three thousand pounds for it and mended it. The core is the pot, and it is about a third full. You had better hurry."
ORIGIN = {
    "maker": "somebody who was tired of the stairs",
    "today": "look before you go down",
    "needs": "a very big glass coffee pot with a handle and a lid and about a third left in it, drips coming down into it, a hot plate with a lamp, a camera on a stand that never takes its eye off it, screens in rings all round with the same little grey pot on every one, stairs with people running down them with mugs, somebody at the front who has got there and is pouring, somebody who is about to be too late, racks of computers with lights on, cables across the floor, a sack of beans, a tin with money in it, biscuits, a lamp left on for people in other countries, a waste paper basket, a cat on the warm computer, and a wall clock at eleven",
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
LAB = -790.0


def pot(w):
    w.part = "coffee"
    for i in range(300):
        v = -1 + 0.62 * (i + 0.5) / 300; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 480, d, W.unit(np.cross(d, X) + 0.001), (49, 12, 56), RUBY)
    w.part = "top of the coffee"
    for k in range(3):
        w.ring(UP * (-178 - 3 * k), UP, 468 - 18 * k, 17, 12, 58, GOLD)
    w.part = "glass"
    for q in range(10):
        a = math.tau * (q + 0.5) / 10
        for k in range(9):
            t = -0.28 + 0.16 * k; d = np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)]); w.plate(d * 486, d, W.unit(UP - d * d[1]), (12, 7, 70), W.BLUE)
    w.part = "mark on the glass"
    for k in range(6):
        t = -0.28 + 0.14 * k
        for q in range(3 if k % 2 else 5):
            a = 1.2 + 0.075 * q; d = np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)]); w.plate(d * 494, d, W.unit(np.cross(UP, d)), (12, 7, 33), JADE)
    w.part = "collar of the pot"
    for k in range(3):
        w.ring(UP * (404 + 28 * k), UP, 312 + 4 * k, 25, 18, 40, W.BLUE)
    w.part = "lid"
    for k in range(6):
        w.ring(UP * (492 + 12 * math.sqrt(k)), UP, 322 - 56 * k, 52, 14, max(6, 44 - 7 * k), JADE)
    w.ring(UP * 540, UP, 40, 34, 14, 12, GOLD); w.plate(UP * 566, UP, X, (74, 16, 74), GOLD); w.part = "spout"
    for k in range(5):
        for e in (-1, 1):
            c = np.array([-330.0 - 28 * k, 420 + 17 * k, 40 * e * (1 - k / 6)]); w.plate(c, W.unit(np.array([0.25, 0.3, e])), X, (52 - 5 * k, 12, 34), W.BLUE)
        w.plate(np.array([-330.0 - 28 * k, 392 + 17 * k, 0]), W.unit(np.array([-0.5, -1, 0])), X, (74 - 12 * k, 12, 32), W.BLUE)
    w.part = "handle"; P = [np.array(p, float) for p in ((340, 440, 30), (500, 462, 34), (640, 400, 40), (690, 250, 44), (660, 60, 44), (590, -110, 40), (478, -200, 36))]
    w.rod(P, 74, 46, 42, JADE, normal=Z)
    for p in (P[2], P[3], P[4]):
        w.plate(p + Z * 30, Z, UP, (20, 9, 20), GOLD)


def machine(w):
    w.part = "hot plate"
    for k in range(3):
        w.ring(UP * (-500 - 26 * k), UP, 330 + 44 * k, 24, 40, 44, W.BLUE if k else GOLD)
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 400:
                w.plate(np.array([x, -594, z]), UP, X, (71, 18, 71), W.BLUE)
    for q in range(4):
        a = math.pi / 4 + math.pi / 2 * q
        w.rod([on_(a, -604, 370), on_(a, -700, 370), on_(a, LAB, 370)], 44, 44, 60, W.BLUE, normal=Z)
    w.part = "lamp that says it is on"; w.ring(np.array([190.0, -548, 402]), W.unit(X * 0.4 + Z), 17, 13, 9, 9, GOLD); w.part = "drip"
    for k in range(5):
        y = 600 + 82 * k; w.plate(UP * y, Z, UP, (20 - 2 * k, 20 - 2 * k, 40), RUBY); w.plate(UP * (y - 24), Z, X, (22, 22, 24), RUBY)
    w.part = "machine over the pot"; w.ring(UP * 1000, UP, 60, 40, 14, 14, W.BLUE); w.ring(UP * 1024, UP, 110, 14, 54, 18, GOLD)
    for k in range(8):
        a = math.tau * k / 8; w.plate(on_(a, 1040, 170), UP, on_(a, 0, 1), (90, 22, 100), W.BLUE)


def screen(w, c, f, s=1.0, big=False):
    """A fat old screen with a little grey picture of the pot on it."""
    u = W.unit(UP - f * f[1]); r = np.cross(u, f); w.part = "screen"; k = 62 * s
    for e in (-1, 1):
        w.plate(c + r * k * e, f, u, (15 * s, 26, 112 * s), W.BLUE); w.plate(c + u * 52 * s * e, f, r, (15 * s, 26, 108 * s), W.BLUE)
    w.plate(c - f * 26, f, u, (112 * s, 22, 96 * s), JADE); w.plate(c - f * 62, f, u, (76 * s, 44, 66 * s), W.BLUE); w.part = "pot on a screen"; g = c - f * 8
    for x, y, a, b, T in ((0, -18, 52, 26, RUBY), (0, 6, 46, 18, W.BLUE), (0, 24, 34, 10, GOLD), (33, 4, 9, 36, GOLD), (0, -38, 60, 9, GOLD)):
        w.plate(g + r * x * s + u * y * s, f, u, (a * s, 7, b * s), T)


def screens(w):
    for q in range(15):
        a = 2.55 + 4.35 * q / 14 + 0.0; p = on_(a, 170 + 110 * math.sin(2.6 * q), 770); screen(w, p, W.unit(-p * np.array([1, 0.5, 1])), 1.15)
    for q in range(12):
        a = 2.62 + 4.2 * q / 11; p = on_(a, -190 + 60 * math.cos(3.1 * q), 790); screen(w, p, W.unit(-p * np.array([1, 0.3, 1])), 1.05)
    w.part = "cable"
    for q in range(12):
        a = 2.62 + 4.2 * q / 11; p = on_(a, -270 + 60 * math.cos(3.1 * q), 830); e = on_(a + 0.1, LAB + 8, 690); w.rod([p, (p + e) / 2 + on_(a, -40, 60), e], 8, 8, 74, (GOLD, JADE, RUBY)[q % 3], normal=UP)


def laboratory(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 74.0 * i, 74.0 * j
            if math.hypot(x, z) < 780:
                w.part = "carpet"; w.plate(np.array([x, LAB - 10, z]), UP, X, (71, 13, 71), JADE if (i + j) % 4 == 0 else W.BLUE)
    y = LAB; w.part = "rack of computers"
    for a in (-0.45, -0.1, 3.25, 3.6):
        c = on_(a, y, 700); f = on_(a + math.pi, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + s * 52 * e + UP * 130, s, UP, (74, 10, 256), W.BLUE)
        for k in range(7):
            w.plate(c + UP * (20 + 36 * k) + f * 30, f, s, (30, 13, 90), RUBY if k == 3 else W.BLUE)
            for q in range(4):
                w.plate(c + UP * (24 + 36 * k) + f * 39 + s * (17 * q - 30), f, UP, (8, 6, 8), (GOLD, JADE)[(q + k) % 2])
    w.part = "cat on the warm computer"; c = on_(3.25, y + 272, 700); w.plate(c, UP, Z, (52, 26, 74), RUBY); w.plate(c + np.array([12.0, 12, 34]), UP, X, (30, 24, 30), RUBY); w.rod([c - Z * 34, c - Z * 44 + X * 34 - UP * 24, c - Z * 40 + X * 44 - UP * 66], 10, 10, 26, RUBY, normal=X)
    for e in (-1, 1):
        w.plate(c + np.array([12.0 + 10 * e, 30, 34]), Z, UP, (10, 7, 14), RUBY)
    w.part = "stairs"; P = []
    for q in range(26):
        a = 2.98 - 0.037 * q; c = on_(a, y + 24 + 25 * (25 - q), 830 - 5 * q); P.append(c)
        if np.linalg.norm(c) < 1110:
            w.plate(c, UP, on_(a, 0, 1), (33, 12, 150), GOLD if q % 5 == 0 else W.BLUE); w.plate(c - UP * 13 + on_(a + 1.57, 0, 15), on_(a + 1.57, 0, 1), on_(a, 0, 1), (22, 9, 146), RUBY)
    w.part = "person running down the stairs"
    for n, q in enumerate((3, 8, 14, 20)):
        a = 2.98 - 0.037 * q; c = P[q] + UP * 8 - on_(a, 0, 20); g = on_(a - 1.57, 0, 1); folk(w, c, W.unit(g), (JADE, RUBY, GOLD, W.BLUE)[n], 0.85, GOLD, ((0.9, 0.7), (0.2, 0.6)), W.BLUE); m = c + g * 46 + UP * 118; w.ring(m, UP, 9, 19, 5, 7, (GOLD, JADE, W.BLUE, RUBY)[n])
    w.part = "person who has got there"; c = np.array([110.0, y, 650.0]); g = W.unit(np.array([-1.0, 0, 0.25])); folk(w, c, g, JADE, 1.05, GOLD, ((0.8, 0.4), (0.8, 0.0)), W.BLUE); m = c + g * 66 + UP * 118; w.ring(m, UP, 20, 34, 8, 10, W.BLUE); w.ring(m - UP * 22, UP, 22, 13, 8, 10, RUBY); w.plate(m - g * 30, UP, g, (12, 28, 22), JADE); w.rod([m + g * 12, m + g * 28 - UP * 26, m + g * 30 - UP * 54], 7, 7, 26, RUBY, normal=Z); w.ring(c + g * 62 + UP * 46, UP, 13, 26, 7, 9, GOLD)
    w.part = "person who is about to be too late"; c = np.array([-90.0, y, 690.0]); folk(w, c, W.unit(np.array([1.0, 0, 0.1])), RUBY, 1.0, GOLD, ((0.9, 0.9), (0.3, 1.0)), W.BLUE); w.ring(c + np.array([46.0, 150, 14]), UP, 11, 22, 6, 8, W.BLUE)
    w.part = "camera"; c = np.array([360.0, y, 560.0]); f = W.unit(-(c + UP * 260)); s = W.unit(np.cross(UP, f))
    for q in range(3):
        a = 0.4 + math.tau * q / 3; w.rod([c + UP * 236, c + UP * 120 + on_(a, 0, 30), c + on_(a, 0, 62)], 9, 9, 60, RUBY, normal=UP + 0.1 * X)
    k = c + UP * 262; w.plate(k, W.unit(np.cross(f, s)), f, (50, 50, 92), W.BLUE)
    for q in range(3):
        w.ring(k + f * (56 + 17 * q), f, 22 + 4 * q, 16, 8, 11, GOLD if q == 2 else JADE)
    w.plate(k + UP * 34 - f * 24, UP, f, (12, 9, 12), RUBY); w.part = "table"; c = np.array([110.0, y, 490.0]); w.plate(c + UP * 72, UP, X, (92, 11, 230), W.BLUE)
    for e in (-1, 1):
        w.plate(c + X * 104 * e + UP * 34, X, Z, (62, 11, 84), W.BLUE)
    w.part = "tin with money in it"; w.ring(c + UP * 94 + X * 82, UP, 17, 34, 6, 9, RUBY)
    for q in range(5):
        w.plate(c + UP * (116 + 7 * q) + X * (82 + 4 * (q % 2)), W.unit(UP + X * 0.3 * (q % 3 - 1)), X, (13, 4, 13), GOLD)
    w.part = "biscuit"
    for q in range(7):
        w.ring(c + UP * (83 + 7 * (q // 3)) + np.array([-10.0 + 21 * (q % 3), 0, 12 - 5 * (q // 3)]), UP, 6, 6, 8, 6, GOLD)
    w.part = "sack of beans"; b = c + X * -76 + UP * 78
    for k in range(4):
        w.ring(b + UP * (14 + 22 * k), UP, (30, 34, 28, 19)[k], 21, 9, 10, GOLD if k % 2 else RUBY)
    for q in range(9):
        w.plate(b + on_(0.7 * q, 7, 44 + 5 * (q % 3)), UP, on_(q, 0, 1), (7, 6, 11), RUBY)
    w.part = "lamp left on"; c = np.array([-500.0, y, 420.0]); w.rod([c, c + UP * 110, c + UP * 214], 9, 9, 54, GOLD, normal=Z)
    for k in range(4):
        w.ring(c + UP * (224 + 17 * k), UP, 58 - 11 * k, 17, 7, 12, GOLD)
    for q in range(8):
        a = math.tau * q / 8; w.plate(c + on_(a, 178, 46), W.unit(on_(a, 0.6, 1)), W.unit(on_(a, -1.2, 1)), (6, 5, 34), W.BLUE)
    w.part = "waste paper basket"; c = np.array([500.0, y, 440.0])
    for q in range(12):
        a = math.tau * q / 12; w.plate(c + on_(a, 34, 32), W.unit(on_(a, -0.2, 1)), UP, (10, 5, 66), JADE)
    for q in range(7):
        w.plate(c + on_(2.4 * q, 62 + 7 * (q % 3), 15 if q < 5 else 62) - UP * (56 if q >= 5 else 0), on_(q, 1, 1), on_(q * 2, 0.3, 1), (17, 14, 17), W.BLUE)
    w.part = "clock at eleven"; c = np.array([0.0, 330, -700.0]); w.ring(c, Z, 92, 18, 16, 26, GOLD)
    for q in range(12):
        a = math.tau * q / 12; w.plate(c + np.array([math.cos(a), math.sin(a), 0]) * 72, Z, np.array([math.cos(a), math.sin(a), 0]), (7, 7, 18), W.BLUE)
    w.plate(c + UP * 30, Z, UP, (7, 7, 62), RUBY); w.plate(c + np.array([13.0, 20, 0]), Z, np.array([0.5, 0.87, 0]), (9, 9, 34), RUBY)


def build(w):
    pot(w)
    machine(w)
    screens(w)
    laboratory(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coffee", "top of the coffee", "glass", "mark on the glass", "collar of the pot", "lid", "spout", "handle", "hot plate", "lamp that says it is on", "drip", "machine over the pot", "screen", "pot on a screen", "cable", "carpet", "rack of computers", "cat on the warm computer", "stairs", "person running down the stairs", "person who has got there", "person who is about to be too late", "camera", "table", "tin with money in it", "biscuit", "sack of beans", "lamp left on", "waste paper basket", "clock at eleven")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Steam", "cytoplasm": ("Teacup", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Willow", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Micromys", "element": "Mass", "count": 3},
    {"species": "Lycosa", "element": "Time", "count": 3},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Musca", "element": "Space", "count": 3},
]
HIVES = []
