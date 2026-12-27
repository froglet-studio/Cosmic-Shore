"""A compartment for six on a night train going north, with the light off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "moonfollows"
SEED = 5393
NAME = "It Has Been Following Us Since Crewe"
DESCRIPTION = "Everybody else is asleep. You were told to be asleep as well. You looked out to see if there was a castle, and there it was, just over the hedge, and it was going at the same speed as the train. It went behind a wood and came out the other side. It went behind a gasworks. When the train stopped at a station it stopped too, and looked at something else. When the train set off so did it. It has been doing that since Crewe. You have waved to it, and you do not think it saw. It is a long way, and it has got no legs, and it is starting to go a bit pink. You do not know what it wants. You have half a cheese sandwich left. The core is the moon. It has seen you. It is hoping that you get off soon."
ORIGIN = {
    "maker": "a railway, and somebody who was meant to be asleep",
    "today": "wave",
    "needs": "a round moon puffing with its cheeks out and a drop of sweat on it, a window with a leather strap and a curtain each side, a small person kneeling on the seat with a hand up, five people asleep, a big man with his mouth open, a lady whose hat has slipped, a sailor on a kitbag, a nun, a gentleman whose head has come down on the nun, long seats with buttons, nets over them with cases and a birdcage and a trombone and a teddy bear in them, a chain that costs five pounds, a table with a flask and a sandwich, a lamp, a small dog, a ticket on the floor, telegraph poles going past with their wires going up and down, hills, a church, a wood, a cow who is awake, a signal, a village with one light on, clouds, and an owl who is keeping up as well",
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


def moon(w):
    N = 450; H = [(W.unit(np.array(h[:3])), h[3]) for h in ((0.02, 0.72, 0.68, 0.17), (-0.62, 0.52, 0.58, 0.13), (0.72, 0.42, 0.54, 0.12), (0.10, -0.86, 0.5, 0.14))]
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if any(np.linalg.norm(d - h) < r for h, r in H):
            continue
        w.part = "moon"; w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.01 * X), (57, 13, 57), W.BLUE)
    w.part = "hole in the moon"
    for h, r in H:
        w.ring(h * 500, h, 505 * r, 28, 22, int(505 * r * math.tau / 42), JADE)
    w.part = "eye of the moon"
    for e in (-1, 1):
        d = W.unit(np.array([0.34 * e, 0.22, 0.91])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 510; w.ring(c, d, 96, 26, 26, 21, GOLD); w.plate(c + d * 10 - s * 20 - u * 8, d, u, (56, 24, 76), RUBY); w.plate(c + d * 26 - s * 6 + u * 14, d, u, (18, 10, 22), W.BLUE)
        for q in range(4):
            w.plate(c + s * 42 * (q - 1.5) + u * (134 - 13 * (q - 1.5) * e) + d * 6, d, W.unit(s - u * 0.35 * e), (26, 26, 42), RUBY)
    w.part = "cheek puffed out"
    for e in (-1, 1):
        d = W.unit(np.array([0.46 * e, -0.22, 0.86])); orb(w, d * 520, np.array([104, 96, 80]), 44, RUBY, 14)
    w.part = "mouth puffing"; d = W.unit(np.array([0, -0.30, 0.95]))
    for k in range(2):
        w.ring(d * (536 + 34 * k), d, 58 - 16 * k, 30, 20, 11, RUBY)
    w.part = "puff"
    for q in range(5):
        p = d * (630 + 34 * q) + X * 44 * q - UP * 6 * q; w.ring(p, W.unit(d + X * 0.9), 20 + 9 * q, 10, 10, 9 + 2 * q, W.BLUE)
    w.part = "drop of sweat"
    for x, y in ((0.60, 0.60), (-0.74, 0.34), (0.86, 0.10)):
        d = W.unit(np.array([x, y, 0.62])); w.plate(d * 545, d, W.unit(UP - d * d[1]), (44, 26, 48), JADE); w.plate(d * 545 + UP * 40, d, W.unit(UP - d * d[1]), (22, 20, 36), JADE)


def pane(w):
    w.part = "wall of the compartment"
    for i in range(-9, 10):
        for j in range(-7, 9):
            x, y = 90.0 * i, 84.0 * j; p = np.array([x, y, 470.0])
            if (abs(x) > 660 or y > 560 or y < -400) and np.linalg.norm(p) < 1095:
                w.plate(p, Z, UP, (85, 22, 79), RUBY if j < -5 else GOLD if (i + j) % 2 else W.BLUE)
    w.part = "frame of the window"
    for e in (-1, 1):
        for j in range(11):
            w.plate(np.array([612.0 * e, -345 + 86.0 * j, 488.0]), Z, UP, (44, 46, 82), GOLD)
        for i in range(-6, 7):
            w.plate(np.array([92.0 * i, 80 + 445.0 * e, 488.0]), Z, X, (46, 46, 88), GOLD)
    w.part = "leather strap"
    for j in range(5):
        w.plate(np.array([0, -430.0 - 40 * j, 508.0 + 6 * (j % 2)]), Z, UP, (54, 11, 37), RUBY); w.plate(np.array([0, -430.0 - 40 * j, 517.0]), Z, UP, (11, 9, 11), W.BLUE)
    w.part = "curtain"
    for e in (-1, 1):
        for i in range(5):
            for j in range(10):
                pull = 1 - 0.55 * math.exp(-((j - 3.2) / 1.7) ** 2); x = (590 - 38 * i * pull) * e; w.plate(np.array([x, -320 + 88.0 * j, 540.0 + 17 * (i % 2)]), W.unit(Z + X * 0.7 * (-1) ** i), UP, (36, 11, 84), JADE)


def seats(w):
    y = -500.0; w.part = "long seat"
    for e in (-1, 1):
        for k in range(6):
            z = 540.0 + 84 * k
            for i in range(3):
                p = np.array([(520.0 + 86 * i) * e, y + 4 * i, z])
                if np.linalg.norm(p) < 1100:
                    w.plate(p, UP, Z, (82, 34, 80), RUBY)
            for j in range(6):
                p = np.array([(748.0 + 9 * j) * e, y + 60 + 78 * j, z])
                if np.linalg.norm(p) < 1095:
                    w.plate(p, W.unit(X * e + UP * 0.1), Z, (74, 30, 80), RUBY); w.plate(p - X * 21 * e, X, UP, (15, 11, 15), GOLD)
    w.part = "net over the seat"
    for e in (-1, 1):
        for k in range(12):
            z = 520.0 + 44 * k
            for t in range(4):
                p = np.array([(560.0 + 62 * t) * e, 330.0 - 26 * math.sin(math.pi * t / 3), z])
                if np.linalg.norm(p) < 1090:
                    w.plate(p, UP, X, (5, 5, 60), W.BLUE)
                    if t:
                        w.plate(p, UP, Z, (5, 5, 42), W.BLUE)
        w.rod([np.array([528.0 * e, 338, 510]), np.array([528.0 * e, 338, 900])], 13, 13, 64, GOLD, normal=UP)
    w.part = "floor of the compartment"
    for i in range(-4, 5):
        for k in range(5):
            p = np.array([98.0 * i, -735.0, 500.0 + 92 * k])
            if np.linalg.norm(p) < 1105:
                w.plate(p, UP, X, (86, 14, 93), W.BLUE if (i + k) % 2 else JADE)


def sleeper(w, c, f, T, hair, name, tilt, mouth=False, k=1.0):
    """Sitting, with the head gone over to one side."""
    f = W.unit(f); s = np.cross(UP, f); w.part = name
    for q in range(3):
        w.plate(c + UP * (52 + 52 * q) * k - f * 6 * q, f, UP, ((112 - 12 * q) * k, (78 - 8 * q) * k, 49 * k), T)
    for e in (-1, 1):
        w.plate(c + f * 74 * k + s * 31 * e * k + UP * 26 * k, UP, f, (46 * k, 44 * k, 118 * k), T); w.plate(c + f * 126 * k + s * 31 * e * k - UP * 66 * k, f, UP, (36 * k, 38 * k, 140 * k), T); w.plate(c + f * 146 * k + s * 31 * e * k - UP * 146 * k, UP, f, (36 * k, 27 * k, 74 * k), RUBY if T != RUBY else GOLD); w.plate(c + f * 40 * k + s * 54 * e * k + UP * 84 * k, s, W.unit(f - UP * 0.7), (24 * k, 24 * k, 88 * k), T)
    u = W.unit(UP + s * tilt - f * 0.15); g = W.unit(f - u * (f @ u)); t = np.cross(u, g); h = c + UP * 186 * k + u * 40 * k - f * 14 * k
    for i in range(40):
        v = 1 - 2 * (i + 0.5) / 40; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = t * m * math.cos(a) + u * v + g * m * math.sin(a); w.plate(h + d * 54 * k, d, W.unit(np.cross(d, u) + 0.01 * t), (27 * k, 11, 27 * k), hair if v > 0.45 or (d @ g) < -0.1 else GOLD if hair != GOLD else W.BLUE)
    for e in (-1, 1):
        w.plate(h + (g * 57 + t * 21 * e + u * 8) * k, g, W.unit(t + u * 0.2 * e), (7 * k, 9, 25 * k), RUBY)
    w.plate(h + (g * 64 - u * 6) * k, g, u, (15 * k, 19 * k, 21 * k), GOLD if hair != GOLD else W.BLUE)
    if mouth:
        w.ring(h + (g * 57 - u * 27) * k, g, 14 * k, 10, 8, 9, RUBY)
    else:
        w.plate(h + (g * 56 - u * 25) * k, g, t, (7 * k, 9, 22 * k), RUBY)
    return h, g, u, t


def people(w):
    y = -480.0; L, R = X, -X; h, g, u, t = sleeper(w, np.array([-630.0, y, 760.0]), L, GOLD, RUBY, "big man asleep", 0.15, True, 1.2); w.part = "snore"
    for q in range(4):
        p = h + g * (90 + 26 * q) + UP * (50 + 44 * q); k = 13 + 6 * q; w.plate(p + UP * k, Z, X, (7, 7, 2 * k), JADE); w.plate(p, Z, W.unit(X + UP), (7, 7, 2.5 * k), JADE); w.plate(p - UP * k, Z, X, (7, 7, 2 * k), JADE)
    h, g, u, t = sleeper(w, np.array([-640.0, y, 600.0]), L, JADE, W.BLUE, "lady whose hat has slipped", -0.4); w.part = "hat that has slipped"; w.ring(h + g * 26 + u * 40, W.unit(u + g * 0.9), 66, 12, 38, 15, RUBY); w.ring(h + g * 40 + u * 56, W.unit(u + g * 0.9), 31, 36, 20, 9, RUBY)
    h, g, u, t = sleeper(w, np.array([630.0, y, 620.0]), R, W.BLUE, RUBY, "nun asleep", 0.0); w.part = "nun asleep"
    for q in range(9):
        b = math.pi * q / 8; w.plate(h + (t * math.cos(b) + u * math.sin(b)) * 74 - g * 6, t * math.cos(b) + u * math.sin(b), g, (30, 13, 70), W.BLUE)
    sleeper(w, np.array([640.0, y, 770.0]), R, JADE, GOLD, "gentleman whose head has come down on her", 0.95, True, 1.05); w.part = "sailor on a kitbag"; c = np.array([140.0, -680.0, 720.0]); w.plate(c, UP, X, (92, 88, 220), GOLD); w.plate(c + np.array([-20.0, 66, 0]), UP, X, (70, 48, 130), W.BLUE); orb(w, c + np.array([76.0, 72, 10]), 42, 26, GOLD, 10); w.ring(c + np.array([112.0, 84, 10]), X, 40, 17, 13, 10, W.BLUE); w.plate(c + np.array([-130.0, 34, 0]), UP, W.unit(X + UP * 0.5), (60, 40, 110), W.BLUE)
    w.part = "small person at the window"; c = np.array([-330.0, -480.0, 640.0]); f = W.unit(np.array([0.45, 0.0, -0.9])); s = np.cross(UP, f)
    for q in range(3):
        w.plate(c + UP * (24 + 46 * q), f, UP, (88 - 9 * q, 60, 43), RUBY if q % 2 else W.BLUE)
    orb(w, c + UP * 182, 56, 38, JADE, 12); w.rod([c + UP * 110 + s * 40, c + UP * 190 + s * 86 + f * 24, c + UP * 280 + s * 80 + f * 34], 26, 26, 44, RUBY, normal=f)
    for q in range(4):
        w.plate(c + UP * (306 - 2 * q) + s * (66 + 11 * q) + f * 36, f, W.unit(UP + s * 0.14 * (q - 1.5)), (8, 10, 32), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 6 - f * 60 + s * 25 * e, UP, f, (31, 30, 84), GOLD); w.rod([c + UP * 172 + s * 52 * e - f * 10, c + UP * 130 + s * 74 * e - f * 20], 18, 18, 24, JADE, normal=f)


def rack(w):
    y = 352.0; w.part = "suitcase"
    for x, z, a, T in ((640.0, 560.0, 150, RUBY), (-640.0, 660.0, 150, GOLD)):
        c = np.array([x, y + 44, z]); w.plate(c, UP, Z, (120, 76, a), T); w.plate(c + UP * 46, UP, Z, (12, 14, 44), W.BLUE)
        for e in (-1, 1):
            w.plate(c + Z * a * 0.3 * e, Z, UP, (126, 13, 82), W.BLUE)
    w.part = "birdcage"; c = np.array([640.0, y + 6, 730.0])
    for q in range(12):
        a = math.tau * q / 12; w.plate(c + on_(a, 54, 48), on_(a, 0, 1), UP, (5, 5, 100), GOLD); w.plate(c + on_(a, 118, 30), on_(a, 1, 0.8), W.unit(UP - on_(a, 0, 0.9)), (5, 5, 48), GOLD)
    w.ring(c + UP * 6, UP, 50, 9, 40, 13, GOLD); w.plate(c + UP * 52, Z, UP, (27, 25, 46), JADE); w.plate(c + UP * 80 + X * -8, Z, X, (24, 22, 26), JADE); w.part = "trombone"; c = np.array([-650.0, y + 36, 520.0])
    for e in (-1, 1):
        w.rod([c + np.array([16.0 * e + 30, 20, -40]), c + np.array([16.0 * e + 30, 24, 100])], 10, 10, 40, GOLD, normal=UP)
    for q in range(4):
        w.ring(c + np.array([46.0, 24, 108 + 15 * q]), Z, 14 + 11 * q, 13, 6, 6 + q, GOLD)
    w.part = "teddy bear"; c = np.array([-560.0, y + 40, 790.0]); orb(w, c, np.array([40, 44, 36]), 24, JADE, 11); orb(w, c + UP * 66, 32, 22, JADE, 11)
    for e in (-1, 1):
        w.plate(c + np.array([0, 98, 25.0 * e]), X, UP, (24, 15, 22), JADE); w.plate(c + np.array([42.0, -14, 26.0 * e]), UP, X, (24, 24, 44), JADE); w.plate(c + np.array([36.0, 76, 12.0 * e]), X, UP, (8, 7, 10), RUBY)
    w.part = "chain that costs five pounds"
    for q in range(23):
        w.ring(np.array([-560.0 + 51 * q, 596.0 - 16 * math.sin(math.pi * q / 22), 580.0]), UP if q % 2 else Z, 19, 7, 7, 8, RUBY)
    w.part = "lamp"; c = np.array([0.0, 690.0, 640.0]); w.ring(c, UP, 66, 24, 20, 15, GOLD); w.ring(c - UP * 30, UP, 44, 28, 16, 12, W.BLUE); w.part = "table with a flask on it"; c = np.array([0.0, -545.0, 610.0])
    for i in range(-1, 2):
        w.plate(c + X * 84 * i, UP, Z, (81, 16, 150), GOLD)
    w.ring(c + np.array([78.0, 64, 0]), UP, 25, 104, 11, 9, JADE); w.ring(c + np.array([78.0, 128, 0]), UP, 21, 22, 11, 8, RUBY); w.part = "half a cheese sandwich"; o = c + np.array([-50.0, 16, 20])
    for q, T in enumerate((W.BLUE, GOLD, W.BLUE)):
        w.plate(o + UP * 15 * q, UP, W.unit(X + Z), (74, 13, 74), T)
    w.part = "small dog"; c = np.array([-150.0, -690.0, 830.0]); w.plate(c, UP, X, (58, 48, 112), RUBY); w.plate(c + np.array([74.0, 6, 14]), UP, X, (46, 40, 52), RUBY); w.plate(c + np.array([104.0, -2, 16]), UP, X, (22, 20, 26), W.BLUE); w.plate(c + np.array([66.0, 0, 44]), Z, W.unit(UP - X * 0.2), (24, 10, 48), GOLD); w.part = "ticket"; w.plate(np.array([330.0, -724.0, 850.0]), UP, W.unit(X + Z * 0.4), (40, 6, 72), JADE)


def outside(w):
    """Everything out there is going past except the moon."""
    w.part = "dark hill"
    for k in range(5):
        for q in range(46):
            a = math.pi + math.pi * (q + 0.5) / 46; R = 640 + 86 * k; y = -330 - 20 * k + 46 * math.sin(3 * a + 0.7 * k) + 40 * math.sin(5 * a); p = on_(a, y, R)
            if 560 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(UP + on_(a, 0, 0.3)), on_(a + 1.57, 0, 1), (88, 15, R * math.pi / 46 - 4), JADE if (q + k) % 3 else W.BLUE)
    w.part = "telegraph pole"
    for q in range(6):
        x = -800.0 + 320 * q; z = 250.0; c = np.array([x, 0, z])
        if np.linalg.norm(c) < 540:
            continue
        w.rod([np.array([x, -430, z]), np.array([x, 420, z])], 22, 22, 84, GOLD, normal=Z)
        for m in range(2):
            w.plate(np.array([x, 380.0 - 56 * m, z]), Z, X, (14, 15, 120), GOLD)
    w.part = "wire going up and down"
    for m in range(2):
        for q in range(48):
            x = -820 + 1640 * (q + 0.5) / 48; t = ((x + 800) / 320) % 1; y = 392 - 56 * m - 74 * 4 * t * (1 - t); p = np.array([x, y, 268.0])
            if np.linalg.norm(p) > 520:
                w.plate(p, Z, W.unit(np.array([320, -74 * 4 * (1 - 2 * t), 0])), (5, 5, 36), W.BLUE)
    w.part = "church"; c = on_(5.62, -330, 880); f = -on_(5.62, 0, 1); s = np.cross(UP, f)
    for j in range(3):
        w.plate(c + UP * (34 + 66 * j), f, UP, (74, 60, 63), GOLD)
    w.plate(c + s * 86 + UP * 40, f, UP, (90, 60, 78), GOLD)
    for q in range(4):
        w.ring(c + UP * (216 + 42 * q), UP, 34 - 8 * q, 40, 13, max(4, 7 - q), RUBY)
    w.part = "wood"
    for q in range(9):
        a = 3.35 + 0.10 * q; c = on_(a, -310, 900 - 34 * (q % 2)); h = 110 + 34 * (q % 3); w.plate(c + UP * 34, on_(a, 0, 1), UP, (19, 19, 68), GOLD)
        for m in range(3):
            w.ring(c + UP * (76 + h * 0.36 * m), UP, 62 - 18 * m, h * 0.34, 16, 9 - 2 * m, JADE)
    w.part = "village with one light on"
    for q in range(6):
        a = 6.02 + 0.075 * q; c = on_(a, -330, 860 + 24 * (q % 2)); f = -on_(a, 0, 1); s = np.cross(UP, f); w.plate(c + UP * 34, f, UP, (58, 54, 66), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 80 + s * 19 * e, W.unit(UP + s * e), f, (46, 11, 62), RUBY)
        if q == 2:
            w.plate(c + UP * 36 + f * 32, f, UP, (21, 9, 25), GOLD)
    w.part = "cow who is awake"; c = np.array([-470.0, -330.0, 330.0]); w.plate(c + UP * 60, UP, X, (48, 62, 116), W.BLUE); w.plate(c + np.array([-14.0, 62, 27]), Z, UP, (40, 9, 34), RUBY); w.plate(c + np.array([82.0, 88, 6]), UP, X, (36, 40, 50), W.BLUE); w.plate(c + np.array([106.0, 78, 8]), X, UP, (30, 11, 26), RUBY)
    for m in (-40, 40):
        for e in (-1, 1):
            w.plate(c + np.array([m, 12.0, 16 * e]), Z, UP, (14, 13, 44), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([72.0, 118, 6 + 17.0 * e]), X, W.unit(UP + Z * 0.5 * e), (8, 8, 26), GOLD)
    w.part = "signal"; c = np.array([500.0, -400.0, 330.0]); w.rod([c, c + UP * 430], 20, 20, 72, W.BLUE, normal=Z); w.plate(c + np.array([-62.0, 420, 0]), Z, W.unit(X * -1 + UP * 0.5), (31, 10, 130), RUBY); w.ring(c + np.array([20.0, 386, 0]), Z, 19, 12, 11, 8, JADE); w.part = "cloud"
    for m, (a, y, k) in enumerate(((3.6, 330, 1.0), (4.3, 560, 1.2), (5.2, 520, 1.1), (5.9, 250, 0.9))):
        o = on_(a, y, 760)
        for q in range(4):
            c = o + on_(a + 1.57, 0, 78 * (q - 1.5) * k) + UP * 20 * (q % 2); R = (56 + 13 * (q in (1, 2))) * k
            for i in range(16):
                v = 1 - 2 * (i + 0.5) / 16; j = math.sqrt(1 - v * v); b = 2.4 * i; d = np.array([j * math.cos(b), v * 0.7, j * math.sin(b)]); w.plate(c + d * R, W.unit(d), W.unit(np.cross(d, UP) + 0.01 * X), (R * 0.62, 12, R * 0.66), W.BLUE)
    w.part = "owl who is keeping up"; c = np.array([430.0, 330.0, 330.0]); g = W.unit(np.array([-0.95, 0.1, 0.3])); s = W.unit(np.cross(UP, g)); w.plate(c, UP, g, (46, 44, 92), GOLD); w.plate(c + g * 58 + UP * 8, g, UP, (56, 34, 52), GOLD)
    for e in (-1, 1):
        w.ring(c + g * 80 + UP * 12 + s * 14 * e, g, 11, 8, 6, 7, RUBY)
        for q in range(3):
            w.plate(c + s * (54 + 44 * q) * e + UP * (20 + 24 * q) - g * 10 * q, W.unit(UP - s * 0.5 * e), W.unit(s * e + UP * 0.5), (62 - 11 * q, 9, 46), RUBY if q == 2 else GOLD)


def build(w):
    moon(w)
    pane(w)
    seats(w)
    people(w)
    rack(w)
    outside(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moon", "hole in the moon", "eye of the moon", "cheek puffed out", "mouth puffing", "puff", "drop of sweat", "wall of the compartment", "frame of the window", "leather strap", "curtain", "long seat", "net over the seat", "floor of the compartment", "big man asleep", "snore", "lady whose hat has slipped", "hat that has slipped", "nun asleep", "gentleman whose head has come down on her", "sailor on a kitbag", "small person at the window", "suitcase", "birdcage", "trombone", "teddy bear", "chain that costs five pounds", "lamp", "table with a flask on it", "half a cheese sandwich", "small dog", "ticket", "dark hill", "telegraph pole", "wire going up and down", "church", "wood", "village with one light on", "cow who is awake", "signal", "cloud", "owl who is keeping up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Telegraph", "cytoplasm": ("Midnight", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Birch", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Spruce", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.43},
]
FAUNA = [
    {"species": "Acherontia", "element": "Mass", "count": 2},
    {"species": "BarnOwl", "element": "Time", "count": 4},
    {"species": "Fox", "element": "Charge", "count": 4},
    {"species": "Actias", "element": "Space", "count": 2},
]
HIVES = []
