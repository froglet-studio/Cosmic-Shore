"""A shed on the plain outside Colorado Springs, in the summer of 1899, with the roof rolled back."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "bulbsinthegrass"
SEED = 5316
NAME = "The Bulbs Are in the Grass and They Are Not Plugged In"
DESCRIPTION = "He had come up here for the thunder. They built him a shed with a roof that slid, and a mast through the middle of it with a copper ball on the top, and round the floor of the shed there was a coil fifty feet across. There was a sign on the fence that said to keep out, and that there was great danger. He put cork on the bottom of his shoes. He told the man at the switch to close it, and not to open it until he said. It began as a snapping sound. Then there was lightning coming out of the ball, and it was going up, and it got to be over a hundred feet long, and you could hear it fifteen miles away. People walking in the town saw sparks between their feet and the road. Horses felt it through their shoes, and left. The butterflies went round and round with blue light on the ends of their wings. Two hundred lamps were standing in the ground out in the field, and nobody had joined them to anything, and they all came on. Then it stopped, and he shouted at the man that he had not said to stop. The man had not touched it. It was the power station. It was on fire. The core is the copper ball, and he is sitting under it on a chair, in his good coat, with a book."
ORIGIN = {
    "maker": "a man who had come up here for the thunder",
    "today": "if he has not said to stop then do not stop",
    "needs": "a great ball of copper with rings round it and lightning going out of it in branches, a mast below it in bands, a wide coil on the ground, a shed with its roof slid back on rails, light bulbs standing in the grass in rows with rays round them, a man on a chair with one leg over the other reading, a man at a big switch, butterflies with bright edges, two horses leaving, a fence with a sign that has a spark on it, a small town with its windows dark, a power station with flames, mountains, a storm cloud, a jar with a spark in it, a pair of shoes with thick soles, and a dog under a barrel",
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


def ball_of_copper(w):
    w.part = "copper ball"
    for j in range(19):
        t = -1.42 + 2.84 * (j + 0.5) / 19; R = 480 * math.cos(t); n = max(5, int(math.tau * R / 70))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; d = on_(a, math.sin(t), math.cos(t)); w.plate(d * 478, d, W.unit(UP - d * d[1] + 0.001 * X), (62, 12, 66), GOLD if (3 * i + 5 * j) % 13 else W.BLUE)
    w.part = "ring round the ball"
    for y, T in ((-250, RUBY), (0, JADE), (250, RUBY)):
        w.ring(UP * y, UP, math.sqrt(506 ** 2 - y * y), 30, 20, 60, T)


def lightning(w):
    r = np.random.default_rng(1899)

    def bolt(p, d, L, wide, deep):
        P = [p]; n = max(3, int(L / 62))
        for q in range(n):
            s = W.unit(np.cross(d, r.normal(size=3))); v = P[-1] + d * L / n + s * (24 + 14 * r.random()) * (1 if q % 2 else -1)
            if np.linalg.norm(v) > 1135 or np.linalg.norm(v) < 512 or v[1] < FL + 40:
                break
            P.append(v)
            if deep and q in (1, 3, 5) and r.random() < 0.85:
                bolt(v, W.unit(d + 0.85 * s), L * (0.42 - 0.03 * q), wide * 0.6, deep - 1)
        for u, v in zip(P[:-1], P[1:]):
            g = v - u; k = int(max(1, round(np.linalg.norm(g) / 52)))
            for m in range(k):
                w.plate(u + g * (m + 0.5) / k, W.unit(np.cross(g, UP + 0.3 * Z)), W.unit(g), (wide, wide * 0.75, np.linalg.norm(g) / k * 0.97), JADE)
    w.part = "lightning going out of the ball"
    for i, d in enumerate(((-0.8, 0.75, 0.35), (0.8, 0.72, 0.35), (-0.15, 1.0, 0.25), (0.35, 1.0, -0.2), (-1.0, 0.22, 0.15), (1.0, 0.25, 0.1), (-0.5, 0.9, -0.6), (0.6, 0.6, -0.8), (-0.8, 0.1, -0.7), (0.1, 0.5, -1.0), (0.9, -0.10, -0.5), (-0.45, 0.85, 0.7), (0.5, 0.85, 0.65))):
        d = W.unit(np.array(d)); bolt(d * 520, d, 600, 22, 2)


def shed(w):
    w.part = "mast in bands"
    for q in range(3):
        w.ring(UP * (-508 - 34 * q), UP, 60 + 12 * q, 32, 22, 12, W.BLUE if q % 2 else RUBY)
    w.part = "wide coil on the ground"
    for q in range(4):
        w.ring(UP * (FL + 22 + 26 * q), UP, 452 + 5 * q, 13, 26, 56, RUBY if q % 2 else GOLD)
    w.part = "post of the coil"
    for i in range(16):
        a = math.tau * (i + 0.5) / 16; w.plate(on_(a, FL + 60, 484), on_(a, 0, 1), UP, (22, 16, 118), W.BLUE)
    w.part = "wall of the shed"
    for i in range(22):
        a = -2.75 + 2.30 * (i + 0.5) / 22
        for j in range(5):
            w.plate(on_(a, FL + 34 + 64 * j, 700), on_(a, 0, 1), UP, (62, 14, 61), W.BLUE if (i + j) % 6 else RUBY)
    w.part = "roof slid back on its rails"
    for e in (-1, 1):
        for x in range(4):
            for z in range(4):
                w.plate(np.array([e * (540 + 62 * x), -205.0 + 20 * x, -420 + 92 * z]), W.unit(UP - X * 0.32 * e), Z, (62, 12, 88), RUBY)


def field(w):
    r = np.random.default_rng(200); w.part = "grass of the plain"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.05 * r.normal(size=3)), Z, (85, 16, 85), W.BLUE if (i + 2 * j) % 5 else JADE)
    w.part = "light bulb in the grass"
    for q, R in enumerate((580.0, 668.0, 756.0, 836.0)):
        for i in range(-7, 8):
            a = math.pi / 2 + i * 84 / R + (0.5 * 84 / R) * (q % 2)
            if q == 2 and i in (-3, -2, 2, 3) or q == 1 and i in (-3, 4) or abs(i) == 7 and q == 0 or q == 0 and i == 0 or q == 1 and i in (-1, 0):
                continue
            c = on_(a, FL, R); w.part = "light bulb in the grass"; w.ring(c + UP * 12, UP, 8, 20, 7, 7, W.BLUE); w.ring(c + UP * 34, UP, 17, 20, 7, 9, GOLD); w.ring(c + UP * 54, UP, 14, 17, 7, 9, GOLD); w.plate(c + UP * 66, UP, X, (17, 6, 17), GOLD); w.part = "light round a bulb"
            for m in range(5):
                b = math.pi * (m + 0.5) / 5; g = X * math.cos(b) + UP * math.sin(b); w.plate(c + UP * 46 + g * 40, Z, g, (5, 5, 17), GOLD)
    w.part = "mountain"; n = 58
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.74:
            continue
        h = 130 + 210 * abs(math.sin(2.2 * a + 0.8)) + 60 * abs(math.sin(7 * a)); R = 1010
        for j in range(int(h / 70) + 1):
            w.plate(on_(a, FL + 38 + 70 * j, R - 24), on_(a, 0.25, 1), on_(a + 1.57, 0, 1), (64, 24, math.tau * R / n * 0.92), W.BLUE if (i + 2 * j) % 7 else RUBY)
    w.part = "town with its windows dark"
    for i in range(9):
        a = 2.62 + 0.062 * i; c = on_(a, FL, 890); f = -on_(a, 0, 1); h = 1 + (i * 3) % 3
        for y in range(h + 1):
            w.part = "town with its windows dark"; w.plate(c + UP * (26 + 48 * y), f, UP, (46, 40, 45), W.BLUE); w.part = "dark window"; w.plate(c + UP * (26 + 48 * y) + f * 24, f, UP, (18, 5, 22), JADE)
        w.part = "roof in the town"; s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + UP * (58 + 48 * h + 8) + s * 13 * e, W.unit(UP + s * 0.9 * e), f, (34, 8, 46), RUBY)
    w.part = "power station"; a = 0.32; c = on_(a, FL, 850); f = -on_(a, 0, 1); s = np.cross(f, UP)
    for x in range(-2, 3):
        for y in range(3):
            w.plate(c + UP * (30 + 54 * y) + s * 54 * x, f, UP, (51, 34, 51), RUBY if (x, y) not in ((-1, 1), (1, 1)) else GOLD)
    w.ring(c + UP * 250 + s * 96, UP, 26, 160, 15, 9, W.BLUE); w.part = "flame"
    for q in range(12):
        h = 66 + 40 * abs(math.sin(2.1 * q)); w.plate(c + UP * (168 + h / 2) + s * (-124 + 16 * q) + f * 12 * math.sin(3 * q), W.unit(f + 0.3 * s * math.sin(q)), W.unit(UP + s * 0.25 * math.sin(1.7 * q)), (20, 10, h), GOLD)


def everybody(w):
    c = np.array([-30.0, FL + 2, 650.0]); f = W.unit(np.array([0.35, 0, 0.94])); s = np.cross(f, UP); w.part = "chair"; w.plate(c + UP * 52, UP, f, (56, 9, 54), RUBY); w.plate(c + UP * 92 - f * 26, f, UP, (56, 8, 84), RUBY)
    for x in (-22, 22):
        for z in (-21, 21):
            w.plate(c + s * x + f * z + UP * 24, f, UP, (8, 8, 46), RUBY)
    w.part = "man reading under it"; w.plate(c + UP * 88 - f * 2, f, UP, (46, 30, 62), W.BLUE); w.plate(c + UP * 138, f, UP, (30, 30, 34), GOLD); w.plate(c + UP * 158 - f * 3, UP, f, (34, 10, 34), JADE); w.rod([c + UP * 62 + s * 13 + f * 10, c + UP * 64 + s * 13 + f * 54, c + UP * 16 + s * 13 + f * 60], 17, 17, 30, W.BLUE, normal=s); w.rod([c + UP * 72 - s * 12 + f * 14, c + UP * 82 + s * 6 + f * 58, c + UP * 58 + s * 32 + f * 74], 17, 17, 30, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.rod([c + UP * 108 + s * 30 * e, c + UP * 90 + s * 34 * e + f * 24, c + UP * 100 + s * 14 * e + f * 44], 13, 13, 24, W.BLUE, normal=f); w.plate(c + UP * 112 + s * 14 * e + f * 54, W.unit(f * -1 + s * 0.3 * e + UP * 0.2), UP, (25, 5, 36), GOLD)
    w.part = "man at the big switch"; c = np.array([400.0, FL + 2, 600.0]); f = W.unit(np.array([-0.9, 0, 0.45])); folk(w, c, f, JADE, 1.1, GOLD, ((0.9, 0.5), (0.5, -0.4)), RUBY); w.part = "big switch"; b = c + f * 74; w.plate(b + UP * 86, f, UP, (76, 12, 170), W.BLUE)
    for e in (-1, 1):
        w.plate(b + UP * 116 + np.cross(UP, f) * 20 * e - f * 16, f, UP, (10, 9, 80), GOLD); w.plate(b + UP * 58 + np.cross(UP, f) * 20 * e - f * 14, f, UP, (18, 13, 20), GOLD)
    w.plate(b + UP * 160 - f * 18, f, np.cross(UP, f), (13, 13, 66), RUBY)
    w.part = "butterfly with bright edges"
    for i in range(11):
        a = 0.35 + 0.255 * i; c = on_(a + 0.15 * math.sin(3 * i), -250 + 110 * math.sin(2.3 * i), 780); f = W.unit(Z + 0.5 * X * math.sin(i)); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (7, 7, 40), RUBY)
        for e in (-1, 1):
            n = W.unit(f + s * 0.45 * e); t = W.unit(s * e - f * 0.45 + UP * 0.25)
            w.plate(c + t * 25 + UP * 13, n, t, (34, 5, 38), W.BLUE); w.plate(c + t * 21 - UP * 18, n, t, (24, 5, 28), W.BLUE); w.plate(c + t * 50 + UP * 20, n, W.unit(UP + t * 0.2), (7, 7, 38), JADE)
    w.part = "horse leaving"
    for a, R in ((3.42, 700.0), (3.66, 780.0)):
        c = on_(a, FL + 26, R); g = W.unit(np.array([-0.85, 0, 0.5])); s = np.cross(UP, g); w.part = "horse leaving"; w.plate(c + UP * 74, UP, g, (38, 44, 100), RUBY); w.plate(c + UP * 112 + g * 60, W.unit(g * 0.7 - UP), W.unit(g + UP * 0.7), (24, 28, 58), RUBY); w.plate(c + UP * 134 + g * 98, UP, W.unit(g - UP * 0.2), (20, 22, 48), RUBY); w.plate(c + UP * 92 - g * 74, UP, g, (9, 9, 52), GOLD)
        for x, t in ((38, 1.0), (44, 0.6), (-40, -1.0), (-46, -0.6)):
            w.plate(c + g * (x + 20 * t) + s * (12 if abs(x) < 42 else -12) + UP * 30, s, W.unit(UP - g * 0.9 * t), (12, 12, 58), RUBY)
        w.part = "spark from a shoe"
        for x in (-86, 86):
            for m in range(3):
                w.plate(c + g * (x + 9 * m) - UP * (6 + 8 * (m % 2)), s, W.unit(g + UP * (1 - m)), (5, 5, 20), JADE)
    w.part = "fence"
    for i in range(9):
        c = np.array([-560.0 + 46 * i, FL + 42, 600.0 + 22 * i]); w.plate(c, Z, UP, (13, 9, 90), GOLD)
    w.rod([np.array([-590.0, FL + 60, 578.0]), np.array([-370.0, FL + 60, 684.0]), np.array([-170.0, FL + 60, 780.0])], 9, 9, 50, GOLD, normal=UP); w.part = "sign with a spark on it"; c = np.array([-400.0, FL + 122, 690.0]); f = W.unit(np.array([0.25, 0.1, 1.0])); s = W.unit(np.cross(f, UP)); u = np.cross(s, f); w.plate(c, f, s, (88, 10, 124), W.BLUE)
    for x, y, vx, vy, L in ((10, 22, -0.45, 1, 40), (2, 2, 1, 0.10, 34), (-8, -22, -0.45, 1, 38)):
        w.plate(c + f * 11 + s * x + u * y, f, W.unit(s * vx + u * vy), (11, 8, L), RUBY)
    w.part = "jar with a spark in it"; c = np.array([170.0, FL + 4, 700.0]); w.ring(c + UP * 34, UP, 26, 60, 8, 12, W.BLUE); w.plate(c + UP * 70, UP, X, (44, 10, 44), RUBY); w.rod([c + UP * 74, c + UP * 104], 7, 7, 28, GOLD, normal=Z); w.ring(c + UP * 112, UP, 6, 14, 8, 7, GOLD); w.rod([c + UP * 10, c + UP * 28 + X * 10, c + UP * 42 - X * 8, c + UP * 60], 6, 6, 18, JADE, normal=Z)
    w.part = "shoe with a thick sole"
    for x in (-150.0, -112.0):
        c = np.array([x, FL + 4, 830.0]); w.plate(c + UP * 9, UP, Z, (24, 17, 62), GOLD); w.plate(c + UP * 25 - Z * 8, UP, Z, (22, 14, 42), RUBY); w.plate(c + UP * 41 - Z * 18, UP, Z, (22, 16, 22), RUBY)
    w.part = "dog under a barrel"; c = np.array([300.0, FL + 6, 790.0]); w.ring(c + UP * 62 - Z * 8, Z, 40, 76, 10, 14, RUBY); w.plate(c + UP * 34 + Z * 34, Z, X, (26, 20, 32), W.BLUE); w.plate(c + UP * 28 + Z * 48, Z, X, (13, 13, 16), W.BLUE); w.plate(c + UP * 30 + Z * 57, Z, X, (7, 6, 8), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 40 + Z * 47 + X * 8 * e, Z, UP, (6, 5, 6), GOLD); w.plate(c + UP * 6 + Z * 46 + X * 15 * e, UP, Z, (12, 9, 30), W.BLUE)
    w.part = "storm cloud"
    for a, y in ((0.55, 560), (2.5, 590), (4.0, 600), (5.3, 560)):
        c = on_(a, y, 760); s = on_(a + 1.57, 0, 1)
        for q in range(5):
            w.ring(c + s * (-124 + 62 * q) + UP * 20 * (q % 2), UP, 42 + 9 * (2 - abs(q - 2)), 28, 28, 11, W.BLUE)


def build(w):
    ball_of_copper(w)
    lightning(w)
    shed(w)
    everybody(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "copper ball", "ring round the ball", "lightning going out of the ball", "mast in bands", "wide coil on the ground", "post of the coil", "wall of the shed", "roof slid back on its rails", "grass of the plain", "light bulb in the grass", "light round a bulb", "mountain", "town with its windows dark", "dark window", "roof in the town", "power station", "flame", "chair", "man reading under it", "man at the big switch", "big switch", "butterfly with bright edges", "horse leaving", "spark from a shoe", "fence", "sign with a spark on it", "jar with a spark in it", "shoe with a thick sole", "dog under a barrel", "storm cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Allotments", "cytoplasm": ("Bulb", "clumps"), "sky": "Beacon"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Spruce", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Torpedo", "element": "Mass", "count": 3},
    {"species": "Antilope", "element": "Time", "count": 2},
    {"species": "Phrynosoma", "element": "Charge", "count": 3},
    {"species": "Zeus", "element": "Space", "count": 3},
]
HIVES = []
