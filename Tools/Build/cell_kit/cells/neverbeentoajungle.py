"""A studio at the top of a house in Paris, in 1910, with a jungle coming out of the canvas."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "neverbeentoajungle"
SEED = 5320
NAME = "He Had Been to the Hothouse on a Sunday"
DESCRIPTION = "He worked at the gate of the city, and he looked in people\'s carts and charged them for what was in them. On Sundays he painted. He told everybody that he had been to Mexico in the army and that he had learned the jungle there, and it was not true, he had played in the band. What he had been to was the hothouse in the botanical garden. He said that when he went in there and saw the strange plants, he thought that he was in a dream. So he went home and made them bigger. He did the leaves one at a time, from the top down, and there are more than fifty different greens. He got the animals out of a book from a department store. If he thought that a tiger was too frightening, he had to go and open the window. People came to the exhibitions to laugh at them. He cut out what the newspapers said and stuck it in an album, and he played the violin for his visitors, and he was not at all worried. A young man called Pablo bought one in a junk shop for five francs, because the canvas was still good, and he kept it for the rest of his life. The core is the moon. He always put one in."
ORIGIN = {
    "maker": "a man who looked in people\'s carts",
    "today": "if it is too frightening then open the window",
    "needs": "a great pale round moon with a quiet face on it, a gold picture frame bigger than a house standing on the floor with leaves coming out over its edges, fans and swords and hands and paddles of leaves in rows, lotus flowers as tall as a man, oranges, a tiger with his teeth showing, a lion with a very surprised look, two monkeys with an orange each, a snake, a flute player, a red sofa in the middle of the jungle, a pink flamingo, the painter with a beret and a palette, a pair of steps, a violin on a chair, a stove with a pipe, an open window with roofs and an iron tower in it, an album of cuttings, and pots of paint",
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


def moon(w):
    K = lambda x, y: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])); w.part = "pale moon"; n = 900
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.399963 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); w.plate(d * 478, d, W.unit(np.cross(d, UP) + 0.001 * X), (41, 10, 41), W.BLUE)
    w.part = "eye of the moon"
    for e in (-1, 1):
        w.rod([K(e * (0.30 + 0.15 * t), 0.14 - 0.06 * (1 - t * t)) * 506 for t in (-1, -0.5, 0, 0.5, 1)], 16, 14, 26, GOLD, normal=Z)
    w.part = "nose of the moon"; w.rod([K(0.03, 0.13) * 504, K(0.05, 0.0) * 506, K(0.07, -0.10) * 510, K(-0.02, -0.12) * 510], 16, 14, 34, GOLD, normal=Z); w.part = "quiet mouth"; w.rod([K(0.17 * t, -0.30 - 0.035 * (1 - t * t)) * 506 for t in (-1, -0.5, 0, 0.5, 1)], 17, 15, 34, RUBY, normal=Z)


def leaf(w, b, tip, bend, wide, T):
    """One blade from b to its tip, widest a third of the way up."""
    m = (b + tip) / 2 + bend; n = max(3, int(np.linalg.norm(tip - b) / 58)); P = [(1 - t) ** 2 * b + 2 * t * (1 - t) * m + t * t * tip for t in np.linspace(0, 1, n + 1)]
    for q in range(n):
        g = P[q + 1] - P[q]; c = (P[q] + P[q + 1]) / 2; h = wide * math.sin(math.pi * ((q + 0.62) / (n + 0.25)) ** 0.8); r = np.linalg.norm(c)
        if 512 < r < 1120:
            w.plate(c, W.unit(np.cross(np.cross(g, Z), g) + 0.35 * W.unit(c)), W.unit(g), (max(9, h), 8, np.linalg.norm(g) * 0.97), T)


def jungle(w):
    r = np.random.default_rng(1910)
    for k in range(30):
        a = 2.36 + 0.158 * k + 0.02 * r.normal()
        if 0.78 < a % math.tau < 2.30:
            continue
        o = on_(a, 0, 1); s = on_(a + 1.57, 0, 1); b = on_(a, FL, 800 + 60 * (k % 2)); kind = k % 5; T = (JADE, JADE, W.BLUE, JADE, RUBY)[(k * 3) % 5]
        if kind == 0:
            w.part = "sword leaf"
            for q in range(7):
                e = (q - 3) / 3; leaf(w, b + s * 12 * e, b + s * 190 * e + UP * (470 - 150 * abs(e)) - o * 30, UP * 70 - s * 40 * e, 40, T)
        elif kind == 1:
            w.part = "fan leaf"; w.rod([b, b + UP * 180 - o * 14, b + UP * 330 - o * 36], 18, 18, 54, JADE, normal=o); c = b + UP * 336 - o * 40
            for q in range(11):
                t = -0.35 + 3.84 * q / 10; g = s * math.cos(t) + UP * math.sin(t); w.plate(c + g * 84, -o, g, (27, 7, 136), T); w.plate(c + g * 172 - o * 6, -o, g, (19, 7, 40), T)
        elif kind == 2:
            w.part = "paddle leaf"
            for q in range(5):
                e = (q - 2) / 2; leaf(w, b + s * 16 * e, b + s * 210 * e + UP * (520 - 120 * abs(e)) - o * 60 * abs(e), UP * 90, 92, T)
        elif kind == 3:
            w.part = "hand leaf"
            for q in range(4):
                t = b + s * (-92 + 61 * q) + UP * (190 + 74 * (q % 2) + 30 * q); w.rod([b + s * (-20 + 13 * q), t], 11, 11, 54, JADE, normal=o)
                for m in range(5):
                    u = -0.25 + 0.91 * m; g = s * math.cos(u) + UP * math.sin(u); w.plate(t + g * 44, W.unit(-o + g * 0.35), g, (21, 6, 70), T)
        else:
            w.part = "tree with oranges on"; w.rod([b, b + UP * 200, b + UP * 410 + s * 16], 34, 30, 60, RUBY, normal=o); c = b + UP * 470 + s * 16
            for q in range(26):
                v = W.unit(r.normal(size=3) * np.array([1, 0.7, 1])); p = c + v * np.array([118, 78, 118])
                if np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(v + 0.4 * r.normal(size=3)), W.unit(np.cross(v, UP) + 0.01), (36, 7, 62), JADE)
            w.part = "orange"
            for q in range(6):
                p = c + on_(1.05 * q, -84 - 13 * (q % 2), 78); w.ring(p, UP, 11, 24, 12, 7, GOLD)
    w.part = "flower as tall as a man"
    for i, a in enumerate((0.52, 0.16, -0.30, 2.62, 3.04, 3.44, 4.3, 5.1)):
        b = on_(a, FL, 700); o = W.unit(on_(a, 0, 1)); h = 190 + 40 * (i % 3); w.part = "flower as tall as a man"; w.rod([b, b + UP * h * 0.5 + X * 9, b + UP * h], 10, 10, 46, JADE, normal=o); c = b + UP * (h + 10); T = (GOLD, W.BLUE, RUBY)[i % 3]
        for q in range(8):
            g = on_(math.tau * q / 8, 0, 1); w.plate(c + g * 27 + UP * 22, W.unit(g - UP * 0.5), W.unit(UP + g * 0.6), (25, 6, 62), T)
        w.plate(c + UP * 12, UP, X, (20, 20, 20), GOLD if T != GOLD else RUBY)
    w.part = "leaf coming out over the frame"
    for e in (-1, 1):
        for q in range(9):
            y = FL + 20 + 26 * q; b = np.array([e * (560 - 10 * q), y, 330.0 - 14 * (q % 3)]); tip = np.array([e * (470 + 58 * q), y + 330 - 24 * q, 500.0 + 24 * (q % 3)]); leaf(w, b, tip, UP * 90 + Z * 50, 58 + 14 * (q % 3), (JADE, W.BLUE, JADE)[q % 3])
        for q in range(6):
            b = np.array([e * 600.0, 440.0 - 60 * q, 340.0]); leaf(w, b, np.array([e * (690 + 26 * q), 330.0 - 118 * q, 520.0]), UP * 60 + Z * 60, 60, JADE if q % 2 else RUBY)
        for q in range(6):
            b = on_(math.pi / 2 - e * (1.05 + 0.19 * q), FL, 640); t = on_(math.pi / 2 - e * (0.95 + 0.20 * q), FL + 330 + 60 * (q % 3), 660); leaf(w, b, t, UP * 50 + X * 40 * e, 84, (JADE, JADE, W.BLUE)[q % 3])
    w.part = "ground of the jungle"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 88.0 * i, 88.0 * j + 44 * (i % 2)
            if x * x + z * z < 880 ** 2:
                w.plate(np.array([x, FL - 14, z]), W.unit(UP + 0.06 * r.normal(size=3)), Z, (85, 16, 85), JADE if z < 420 and (i + 2 * j) % 3 == 0 else RUBY if z > 420 and i % 3 == 0 else W.BLUE)


def frame(w):
    w.part = "gold picture frame"; z = 420.0
    for e in (-1, 1):
        for q in range(12):
            y = FL + 44 + 84 * q
            if math.hypot(700, y) < 1075:
                w.plate(np.array([660.0 * e, y, z]), Z, UP, (72, 40, 82), GOLD); w.plate(np.array([612.0 * e, y, z + 8]), Z, UP, (20, 34, 82), RUBY)
    for q in range(-7, 8):
        w.plate(np.array([92.0 * q, 500.0, z]), Z, X, (72, 40, 90), GOLD)
        if abs(q) < 7:
            w.plate(np.array([92.0 * q, 452.0, z + 8]), Z, X, (20, 34, 90), RUBY)
        w.plate(np.array([92.0 * q, FL + 14, z]), Z, X, (56, 44, 90), GOLD)


def animals(w):
    w.part = "tiger with his teeth showing"; c = np.array([-400.0, FL + 40, 560.0]); g = W.unit(np.array([0.85, 0.12, 0.5])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(7):
        w.plate(c + g * (-90 + 26 * q) + u * (8 * math.sin(0.6 * q)), u, g, (54, 56 - 4 * abs(q - 3), 24), GOLD if q % 2 else RUBY)
    h = c + g * 108 + u * 22; w.plate(h, g, u, (62, 34, 56), GOLD); w.plate(h + g * 24 - u * 12, g, s, (24, 18, 36), W.BLUE); w.plate(h + g * 28 - u * 28, g, s, (13, 13, 34), RUBY)
    for e in (-1, 1):
        w.plate(h + g * 20 + u * 11 + s * 16 * e, g, u, (14, 9, 12), JADE); w.plate(h + u * 36 + s * 23 * e, g, u, (18, 11, 18), RUBY); w.plate(h + g * 38 - u * 20 + s * 11 * e, g, u, (5, 5, 14), W.BLUE); w.plate(c + g * 92 - u * 30 + s * 24 * e, u, g, (20, 17, 62), GOLD); w.plate(c - g * 86 - u * 30 + s * 24 * e, u, g, (20, 17, 52), GOLD)
    w.rod([c - g * 104, c - g * 150 + u * 34, c - g * 160 + u * 92, c - g * 128 + u * 122], 13, 13, 34, RUBY, normal=s)
    w.part = "lion looking surprised"; c = np.array([400.0, FL + 96, 590.0]); f = W.unit(np.array([-0.4, 0, 0.9])); s = np.cross(UP, f)
    for q in range(16):
        b = math.tau * q / 16; g = s * math.cos(b) + UP * math.sin(b); w.plate(c + g * 58, W.unit(f + g * 0.3), g, (24, 15, 52), RUBY)
    w.ring(c + f * 12, f, 22, 36, 24, 10, GOLD); w.plate(c + f * 22, f, UP, (30, 20, 40), GOLD); w.plate(c + f * 36 - UP * 13, f, s, (17, 12, 24), JADE); w.plate(c + f * 34 - UP * 30, f, UP, (15, 10, 14), RUBY); w.plate(c - f * 70 - UP * 40, UP, f, (62, 62, 96), GOLD)
    for e in (-1, 1):
        w.ring(c + f * 38 + UP * 14 + s * 17 * e, f, 8, 7, 7, 8, W.BLUE); w.plate(c - UP * 78 + s * 26 * e + f * 4, f, UP, (20, 22, 40), GOLD)
    w.part = "monkey with an orange"
    for x, y, z in ((250.0, FL + 6, 740.0), (-150.0, FL + 6, 780.0)):
        c = np.array([x, y, z]); w.plate(c + UP * 30, Z, UP, (36, 30, 52), RUBY); w.plate(c + UP * 72, Z, UP, (34, 28, 30), RUBY); w.plate(c + UP * 68 + Z * 17, Z, UP, (24, 7, 21), W.BLUE); w.ring(c + UP * 34 + Z * 34, UP, 9, 20, 10, 7, GOLD)
        for e in (-1, 1):
            w.rod([c + UP * 48 + X * 20 * e, c + UP * 34 + X * 32 * e + Z * 16, c + UP * 32 + X * 17 * e + Z * 32], 9, 9, 20, RUBY, normal=UP); w.plate(c + UP * 6 + X * 20 * e + Z * 18, UP, Z, (13, 11, 40), RUBY)
    w.part = "sofa in the jungle"; c = np.array([0.0, FL, 600.0])
    for q in range(-1, 2):
        w.plate(c + X * 54 * q + UP * 34, UP, X, (62, 28, 52), RUBY); w.plate(c + X * 54 * q + UP * 76 - Z * 28, Z, X, (62 + 16 * (q == 1), 14, 52), RUBY)
    w.plate(c + X * 90 + UP * 56, X, Z, (52, 18, 62), RUBY)
    for x in (-70, 70):
        for z in (-22, 22):
            w.plate(c + np.array([x, 9.0, z]), X, UP, (8, 8, 18), GOLD)
    w.part = "flute player"; c = np.array([-270.0, FL + 2, 680.0]); folk(w, c, W.unit(np.array([0.5, 0, 0.85])), JADE, 1.05, JADE, ((0.7, 0.5), (0.8, 0.45)), JADE); w.plate(c + np.array([36.0, 126, 40]), Z, W.unit(np.array([1.0, -0.2, 0.3])), (7, 7, 72), GOLD); w.part = "snake"; P = [c + np.array([90 + 34 * math.sin(1.25 * q), 6, 60 + 15.0 * q]) for q in range(8)]; w.rod(P, 15, 12, 26, GOLD, normal=UP); w.rod([P[0], P[0] + UP * 40 - X * 6, P[0] + UP * 74 + X * 12], 14, 13, 24, GOLD, normal=Z)
    w.part = "pink flamingo"; c = np.array([540.0, FL, 480.0]); w.plate(c + UP * 122, UP, X, (36, 36, 66), RUBY); w.rod([c + X * -28 + UP * 134, c + X * -58 + UP * 176, c + X * -30 + UP * 208, c + X * -50 + UP * 234], 11, 11, 26, RUBY, normal=Z); w.plate(c + X * -66 + UP * 228, Z, W.unit(X + UP), (11, 10, 28), GOLD)
    for x in (-8, 10):
        w.plate(c + X * x + UP * 52, Z, UP, (6, 6, 104), RUBY)


def studio(w):
    w.part = "painter"; c = np.array([110.0, FL + 2, 790.0]); f = W.unit(np.array([-0.5, 0, -0.85])); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.12, GOLD, ((0.8, 0.8), (0.7, 0.1)), RUBY); w.plate(c + UP * 154, W.unit(UP + s * 0.2), f, (46, 11, 46), JADE); w.part = "palette"; p = c + f * 46 + UP * 100 + s * 36; w.plate(p, UP, f, (44, 6, 58), GOLD)
    for q in range(5):
        w.plate(p + UP * 7 + f * (-18 + 9 * q) + s * 11 * (-1) ** q, UP, f, (8, 6, 8), (JADE, RUBY, W.BLUE)[q % 3])
    w.part = "long brush"; w.plate(c + f * 78 + UP * 158 - s * 32, s, W.unit(f + UP * 0.6), (5, 5, 74), RUBY); w.plate(c + f * 114 + UP * 180 - s * 32, s, W.unit(f + UP * 0.6), (9, 9, 14), JADE)
    w.part = "pair of steps"; c = np.array([330.0, FL, 700.0])
    for e in (-1, 1):
        for q in (-1, 1):
            w.plate(c + X * 42 * e + Z * 24 * q + UP * 72, X, W.unit(UP - Z * 0.33 * q), (9, 8, 146), GOLD)
    for q in range(5):
        w.plate(c + UP * (22 + 27 * q) + Z * (40 - 9 * q), UP, X, (17, 6, 78), GOLD)
    w.part = "pot of paint"
    for i in range(7):
        c = np.array([-60.0 + 40 * i, FL + 3, 850.0 + 9 * (i % 2)]); T = (JADE, GOLD, RUBY)[i % 3]; w.ring(c + UP * 14, UP, 14, 26, 5, 8, W.BLUE); w.plate(c + UP * 24, UP, X, (19, 5, 19), T)
    w.part = "stove with a pipe"; a = 2.86; c = on_(a, FL, 640) + Z * 210; w.plate(c + UP * 50, Z, UP, (58, 56, 84), JADE); w.plate(c + UP * 46 + Z * 32, Z, X, (30, 7, 34), GOLD); w.rod([c + UP * 94, c + UP * 330], 20, 20, 60, JADE, normal=Z)
    w.part = "album of cuttings"; c = np.array([-190.0, FL + 6, 850.0])
    for e in (-1, 1):
        w.plate(c + X * 27 * e + UP * 4, W.unit(UP - X * 0.18 * e), Z, (52, 6, 66), W.BLUE); w.plate(c + X * 26 * e + UP * 11, W.unit(UP - X * 0.18 * e), Z, (26, 5, 34), GOLD)
    w.part = "violin on a chair"; c = np.array([-420.0, FL, 750.0]); w.plate(c + UP * 46, UP, X, (48, 8, 48), GOLD); w.plate(c + UP * 88 - Z * 22, Z, UP, (48, 7, 82), GOLD)
    for x in (-19, 19):
        for z in (-19, 19):
            w.plate(c + np.array([x, 21.0, z]), X, UP, (7, 7, 40), GOLD)
    w.plate(c + UP * 74 + Z * 2, Z, UP, (30, 11, 26), RUBY); w.plate(c + UP * 100 + Z * -2, Z, UP, (24, 11, 22), RUBY); w.plate(c + UP * 138 - Z * 4, Z, UP, (7, 7, 52), JADE)
    w.part = "open window"; a = 0.34; c = on_(a, 30, 960); o = -on_(a, 0, 1); s = np.cross(o, UP)
    for x in range(-2, 3):
        for y in range(-3, 4):
            tower = (x, y) in ((0, -1), (0, 0), (0, 1), (-1, -2), (1, -2), (0, 2)); w.part = "iron tower in the window" if tower else "roofs in the window" if y == -3 or y == -2 else "open window"; w.plate(c + s * 48 * x + UP * 48 * y, o, UP, (45, 8, 45) if not tower else (24, 12, 45), RUBY if tower else GOLD if y < -1 and (x + y) % 2 else W.BLUE if y < -1 else JADE)
    w.part = "open window"
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + s * 164 * e + o * 40 + UP * 112 * (q - 1), W.unit(o * 0.6 + s * e), UP, (76, 9, 106), W.BLUE)


def build(w):
    moon(w)
    frame(w)
    animals(w)
    studio(w)
    jungle(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pale moon", "eye of the moon", "nose of the moon", "quiet mouth", "sword leaf", "fan leaf", "paddle leaf", "hand leaf", "tree with oranges on", "orange", "flower as tall as a man", "leaf coming out over the frame", "ground of the jungle", "gold picture frame", "tiger with his teeth showing", "lion looking surprised", "monkey with an orange", "sofa in the jungle", "flute player", "snake", "pink flamingo", "painter", "palette", "long brush", "pair of steps", "pot of paint", "stove with a pipe", "album of cuttings", "violin on a chair", "open window", "iron tower in the window", "roofs in the window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Easel", "membrane": "Elevenofthem", "cytoplasm": ("Tropics", "streams"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Banana", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "SnakePlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Smilodon", "element": "Mass", "count": 2},
    {"species": "Buceros", "element": "Time", "count": 3},
    {"species": "Rupicola", "element": "Charge", "count": 2},
    {"species": "Hylobates", "element": "Space", "count": 2},
]
HIVES = []
