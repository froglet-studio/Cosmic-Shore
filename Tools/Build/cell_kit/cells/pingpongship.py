"""The bottom of a harbour in Kuwait, in 1964."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, hull, line

KEY = "pingpongship"
SEED = 5351
NAME = "The Duck Had Done It First"
DESCRIPTION = "A ship had gone down in the harbour, and a man was asked if he could get her up again without breaking her in two. He pumped twenty seven million little plastic balls down a pipe and into the ship. They all wanted to go up. So she had to come up with them. There is a story that he could not get a patent for it, because somebody in the office had a comic from 1949 with a duck in it, who had got a ship up in the very same way with ping-pong balls and three nephews. People who have looked for the letter have not found it. It is a very good comic, though. The core is a ball. It went down the pipe with all of the others, and it has got a bit bigger than it was meant to."
ORIGIN = {
    "maker": "a duck in a comic, or else a man from Denmark",
    "today": "fill it with things that would rather be at the top",
    "needs": "a ship coming up off the bottom of a harbour with little balls pouring out of every hole, portholes, a funnel, a bridge with a wheel in it, a long bent pipe with balls going down it, a boat on top with a man who is pouring in another sack, two divers with lamps, a comic open on a rock with a duck in it, a clerk at a desk under the water with a rubber stamp, an anchor, crates, weed, crabs, a shark who has bitten a ball, bubbles, and a seagull on the only bit of the ship that is out of the water",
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
BED = -800.0
TOP = 880.0
ROLL, PITCH = 0.20, 0.13


def ship(p):
    """A place on the ship, once she has leaned over and lifted her bow."""
    x, y, z = p; y, z = y * math.cos(ROLL) - z * math.sin(ROLL), y * math.sin(ROLL) + z * math.cos(ROLL)
    return np.array([x * math.cos(PITCH) - y * math.sin(PITCH), x * math.sin(PITCH) + y * math.cos(PITCH), z])


def hull(t, f):
    k = max(0.03, 1 - abs(t) ** 2.4); return np.array([985.0 * t, 60 * t * t - 40 - 580 * k ** 0.45 * math.sin(f) ** 0.8, 590 * k ** 0.6 * math.cos(f)])


def bead(w, c, r, T, n=7):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(c + d * r, d, W.unit(np.cross(d, UP) + 0.01 * X), (r * 1.25, r * 0.3, r * 1.25), T)


def wreck(w):
    n, m = 34, 17
    for i in range(n):
        for j in range(m):
            t, f = -1 + 2 * (i + 0.5) / n, math.pi * (j + 0.5) / m; h, k = 1 / n, math.pi / m / 2; c = ship(hull(t, f)); a = ship(hull(t + h, f)) - ship(hull(t - h, f)); b = ship(hull(t, min(3.14, f + k))) - ship(hull(t, max(0.001, f - k))); g = W.unit(np.cross(a, b))
            if np.linalg.norm(c) < 520:
                c = W.unit(c) * 524
            w.part = "porthole"
            if j == 0 and i % 3 == 1:
                w.ring(c + W.unit(c * np.array([0, 0, 1])) * 15, Z, 24, 21, 12, 11, GOLD)
            w.part = "side of the ship"
            w.plate(c, g, W.unit(a), (np.linalg.norm(b) * 0.92, 15, np.linalg.norm(a) * 0.93), JADE if j in (1, 15) else RUBY if 5 <= j <= 11 else W.BLUE)
    w.part = "rail"
    for i in range(30):
        t = -0.95 + 1.9 * i / 29
        for f in (0.02, 3.12):
            p = hull(t, f); w.plate(ship(p + UP * 30), ship(Z), ship(UP), (7, 7, 50), JADE); w.plate(ship(p + UP * 58), ship(UP), ship(X), (8, 7, 58), JADE)
    w.part = "deck"
    for i in range(22):
        t = -0.93 + 1.86 * i / 21; q = hull(t, 0.02)
        for j in range(9):
            z = q[2] * (j - 4) / 4.5; p = np.array([q[0], q[1] - 4, z])
            if np.linalg.norm(p) > 575:
                w.plate(ship(p), ship(UP), ship(X), (max(12, q[2] / 4.8), 10, 78), GOLD if (i + j) % 5 == 0 else W.BLUE)
    w.part = "bridge of the ship"
    for k in range(5):
        for q in range(26):
            a = math.tau * q / 26; e = np.array([760 + 105 * np.clip(1.5 * math.cos(a), -1, 1), 40 + 34 * k, 190 * np.clip(1.5 * math.sin(a), -1, 1)]); g = W.unit(np.array([math.cos(a), 0, math.sin(a)]))
            if k == 3 and q % 2:
                continue
            w.plate(ship(e), ship(g), ship(UP), (40, 10, 31), JADE if k == 3 else W.BLUE)
    w.part = "wheel"; c = np.array([640.0, 235.0, 0.0]); w.ring(ship(c), ship(X), 36, 14, 8, 14, GOLD)
    for q in range(4):
        d = np.array([0, math.cos(0.785 * q), math.sin(0.785 * q)]); w.plate(ship(c), ship(X), ship(d), (6, 5, 100), GOLD)
    w.part = "funnel"
    for k in range(6):
        w.ring(ship(np.array([790.0, 225 + 36 * k, 0])), ship(UP), 54, 34, 11, 14, GOLD if k in (3, 4) else RUBY)
    w.part = "mast"; w.rod([ship(np.array([-560.0, 0, 0])), ship(np.array([-560.0, 440, 0])), np.array([-560.0, 975, 60])], 18, 18, 70, GOLD, normal=Z); w.plate(np.array([-560.0, 700, 40]), Z, X, (14, 14, 240), GOLD)
    w.part = "seagull"; c = np.array([-560.0, 996, 60]); w.plate(c, UP, X, (22, 20, 50), W.BLUE); w.plate(c + UP * 18 + X * 26, UP, X, (17, 17, 20), W.BLUE); w.plate(c + UP * 16 + X * 44, UP, X, (7, 6, 16), GOLD)
    for e in (-1, 1):
        w.plate(c + Z * 34 * e + UP * 10, W.unit(UP - 0.3 * e * Z), Z, (20, 5, 50), JADE)


def pouring(w):
    r = np.random.default_rng(27); w.part = "little ball"; done = []
    for _ in range(4000):
        if len(done) >= 185:
            break
        k = r.random(); a = r.uniform(0, math.tau); y = -20 + 860 * k; R = (560 + 60 * r.random()) if y < 400 else r.uniform(120, 600); p = np.array([R * math.cos(a) * 1.15, y, R * math.sin(a)])
        if not 535 < np.linalg.norm(p) < 1120 or (abs(p[0]) < 330 and p[2] > 330 and y < 330) or any(np.linalg.norm(p - q) < 46 for q in done) or (p[0] > 560 and y < 480):
            continue
        done.append(p); bead(w, p, 17, (W.BLUE, W.BLUE, GOLD, JADE, RUBY)[len(done) % 5])
    w.part = "ball out of a porthole"
    for i in range(1, 34, 3):
        t = -1 + 2 * (i + 0.5) / 34; b = ship(hull(t, math.pi * 0.5 / 17))
        for k in range(3):
            p = b + Z * (32 + 26 * k) + UP * (6 + 30 * k * k * 0.8)
            if np.linalg.norm(p) < 1140:
                bead(w, p, 14, (GOLD, W.BLUE, JADE)[k])


def pump(w):
    P = [np.array(p, float) for p in ((420, 860, 330), (560, 700, 420), (470, 500, 450), (330, 380, 500), (300, 210, 560), (330, 60, 560), (350, -10, 510))]; w.part = "pipe"
    for a, b in zip(P, P[1:]):
        g = W.unit(b - a); L = np.linalg.norm(b - a); m = max(1, int(L / 42))
        for q in range(m):
            w.ring(a + g * L * (q + 0.5) / m, g, 30, L / m * 0.55, 8, 9, GOLD)
            if q % 2:
                bead(w, a + g * L * (q + 0.5) / m, 13, W.BLUE, 6)
    w.part = "boat on top"; b = np.array([400.0, 890.0, 330.0])
    for i in range(-4, 5):
        for j in range(5):
            f = math.pi * (j + 0.5) / 5; k = math.sqrt(1 - (i / 5) ** 2); w.plate(b + np.array([44 * i, -52 * k * math.sin(f), 74 * k * math.cos(f)]), W.unit(np.array([0.25 * i / 4, -math.sin(f), math.cos(f) * 0.8])), X, (44 * k, 10, 42), RUBY if j % 2 else W.BLUE)
    w.part = "man who is pouring in another sack"; folk(w, b + np.array([-20.0, -10, 0]), W.unit(X + Z * 0.7), JADE, 0.75, GOLD, ((0.8, 0.3), (0.8, 0.3)), W.BLUE); w.plate(b + np.array([44.0, 66, 34]), W.unit(X + UP), Z, (40, 34, 34), GOLD)
    for q in range(4):
        bead(w, b + np.array([72.0 + 8 * q, 44 - 26 * q, 40]), 9, W.BLUE, 6)
    w.part = "top of the water"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 72.0 * i, 72.0 * j; R = math.hypot(x, z)
            if R < 700 and (i + j) % 2 and math.hypot(x - 400, z - 330) > 175 and math.hypot(x + 560, z - 60) > 50:
                w.plate(np.array([x, TOP + 12 * math.sin(0.9 * i + 0.6 * j), z]), W.unit(np.array([0.2 * math.cos(i), 1, 0.2 * math.sin(j)])), X, (56, 7, 62), JADE if (i * 2 + j) % 3 == 0 else W.BLUE)


def bed(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 76.0 * i, 76.0 * j
            if math.hypot(x, z) < 770:
                w.part = "sand"; w.plate(np.array([x, BED + 9 * math.sin(1.1 * i + 0.7 * j), z]), W.unit(np.array([0.12 * math.cos(1.1 * i), 1, 0.1])), X, (72, 14, 72), GOLD if (3 * i + 5 * j) % 11 == 0 else W.BLUE)
    y = BED + 12; w.part = "clerk at a desk under the water"; c = np.array([-250.0, y, 610.0]); folk(w, c - Z * 46, Z, RUBY, 0.95, GOLD, ((0.9, 1.0), (0.5, -0.1)), W.BLUE); w.plate(c + UP * 66 + Z * 14, UP, X, (64, 9, 150), W.BLUE); w.plate(c + UP * 73 + Z * 18, UP, X, (32, 4, 42), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 30 + X * 62 * e + Z * 14, X, UP, (54, 9, 58), W.BLUE)
    w.part = "rubber stamp"; w.plate(c + np.array([-48.0, 150, 8]), UP, X, (22, 11, 34), RUBY); w.plate(c + np.array([-48.0, 172, 8]), X, UP, (11, 11, 32), GOLD)
    w.part = "comic open on a rock"; c = np.array([230.0, y + 84, 610.0]); f = W.unit(Z + UP * 0.75); u = W.unit(UP - f * f[1])
    for k in range(9):
        a = 0.7 * k; w.plate(np.array([230 + 92 * math.cos(a) * (0.4 + 0.07 * k), y + 20 + 5 * k, 575 + 60 * math.sin(a)]), W.unit(np.array([math.cos(a), 0.6, math.sin(a)])), UP, (72, 36, 52), W.BLUE)
    for e in (-1, 1):
        for i in range(2):
            for j in range(3):
                w.plate(c + X * e * (32 + 58 * i) + u * 48 * (j - 1), W.unit(f - 0.22 * e * X), u, (54, 6, 44), JADE if e > 0 else W.BLUE)
    w.part = "duck in the comic"; d = c + f * 14 + X * 62
    for x, h, a, b in ((0, -26, 66, 38), (24, 12, 32, 32), (24, 36, 30, 12), (-34, -8, 22, 16)):
        w.plate(d + X * x + u * h, f, X, (b, 7, a), W.BLUE if h != 36 else RUBY)
    w.plate(d + X * 50 + u * 10, f, X, (11, 7, 26), GOLD); w.part = "ship in the comic"; d = c + f * 14 - X * 60; w.plate(d - u * 12, f, X, (20, 7, 84), RUBY); w.plate(d + u * 10, f, X, (20, 7, 30), GOLD)
    for q in range(5):
        w.plate(d + X * (18 * q - 36) + u * (36 + 8 * (q % 2)), f, X, (10, 6, 10), RUBY)
    w.part = "diver with a lamp"
    for x, z, s in ((430.0, 500.0, -1), (-450.0, 480.0, 1)):
        c = np.array([x, y + (70 if s > 0 else 4), z]); g = W.unit(np.array([s, 0, 0.55])); folk(w, c, g, JADE, 1.0, GOLD, ((0.9, 0.3), (0.3, 0.4)), GOLD); w.ring(c + UP * 118 + g * 8, g, 21, 26, 10, 9, GOLD); w.plate(c + g * 66 + UP * 92, UP, g, (18, 18, 26), RUBY)
        for k in range(3):
            w.ring(c + g * (92 + 30 * k) + UP * (90 - 6 * k), g, 14 + 9 * k, 14, 5, 9, JADE)
        for k in range(5):
            bead(w, c + UP * (160 + 38 * k) + X * 9 * math.sin(2 * k), 7 + k, W.BLUE, 6)
    w.part = "anchor"; c = np.array([20.0, y + 88, 690.0]); w.plate(c, Z, UP, (18, 16, 130), JADE); w.ring(c + UP * 80, Z, 17, 12, 9, 10, JADE); w.plate(c + UP * 46, Z, X, (15, 14, 90), JADE); w.rod([c + np.array([72.0 * math.cos(a), -6 - 62 * math.sin(a), 0]) for a in np.linspace(0.1, 3.04, 9)], 18, 16, 26, JADE, normal=Z)
    w.part = "crate"
    for x, z, k in ((640.0, 300.0, 0), (690.0, 210.0, 1), (-650.0, 260.0, 0), (-600.0, 340.0, 1)):
        for e in (-1, 1):
            w.plate(np.array([x + 33 * e, y + 36, z]), X, UP, (66, 9, 66), GOLD); w.plate(np.array([x, y + 36, z + 33 * e]), Z, UP, (56, 9, 66), GOLD)
        w.plate(np.array([x, y + 74, z]), UP, X, (74, 8, 74), RUBY)
    w.part = "weed"
    for q in range(20):
        a = math.tau * q / 20 + 0.1; b = on_(a, y, 700)
        if 1.05 < a < 2.1:
            continue
        w.rod([b + UP * 40 * k + X * 16 * math.sin(1.1 * k + q) for k in range(6)], 18, 6, 36, JADE, normal=on_(a, 0, 1), taper=lambda t: 1 - 0.6 * t)
    w.part = "crab"
    for x, z in ((120.0, 740.0), (-110.0, 720.0), (380.0, 640.0)):
        c = np.array([x, y + 14, z]); w.plate(c, UP, X, (26, 13, 38), RUBY)
        for e in (-1, 1):
            w.plate(c + X * 30 * e + Z * 12 + UP * 9, UP, Z, (15, 9, 20), RUBY)
            for k in range(3):
                w.plate(c + X * 27 * e + Z * (-12 + 9 * k) - UP * 5, Z, W.unit(X * e - UP * 0.6), (5, 5, 20), RUBY)
    w.part = "shark who has bitten a ball"; c = np.array([-790.0, 330.0, 420.0]); g = W.unit(np.array([0.86, 0.1, 0.35])); s = np.cross(UP, g)
    for k in range(9):
        R = 44 * math.sin(math.pi * (k + 1.4) / 10.5) ** 0.8; w.ring(c + g * (118 - 34 * k), g, R, 32, 9, 11, W.BLUE if k % 3 else JADE)
    w.plate(c + UP * 62 - g * 10, s, W.unit(UP - g * 0.5), (44, 9, 60), JADE); w.plate(c - g * 192 + UP * 26, s, W.unit(UP - g * 0.6), (30, 8, 74), JADE); w.plate(c - g * 184 - UP * 22, s, W.unit(-UP - g * 0.6), (26, 8, 50), JADE)
    for e in (-1, 1):
        w.plate(c + s * 60 * e - UP * 20 + g * 20, W.unit(UP + s * e * 0.4), W.unit(s * e - g * 0.6), (32, 8, 62), JADE); w.plate(c + g * 104 + s * 26 * e + UP * 15, s, UP, (10, 6, 10), RUBY)
    bead(w, c + g * 156, 26, GOLD, 12)


def big_ball(w):
    w.part = "seam of the ball"
    for q in range(66):
        a = math.tau * q / 66; d = W.unit(np.array([math.cos(a), math.sin(a) * 0.82, math.sin(a) * 0.57])); g = W.unit(np.cross(d, np.array([0, -0.57, 0.82])))
        w.plate(d * 492, d, g, (15, 9, 43), JADE)
    w.part = "face of the ball"
    for e in (-1, 1):
        d = W.unit(np.array([0.30 * e, 0.27, 1.0])); w.ring(d * 492, d, 46, 30, 9, 13, W.BLUE); d = W.unit(np.array([0.30 * e + 0.02, 0.32, 1.0])); w.plate(d * 494, d, UP, (36, 9, 40), RUBY)
    for q in range(7):
        a = -0.75 + 0.25 * q; d = W.unit(np.array([0.24 * math.sin(a) / 0.7, 0.06 - 0.11 * math.cos(a) / 0.9, 1.0])); w.plate(d * 492, d, np.array([math.cos(a), 0.9 * math.sin(a), 0]) + 0.001, (11, 8, 30), RUBY)


def build(w):
    big_ball(w)
    wreck(w)
    pump(w)
    bed(w)
    pouring(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "porthole", "side of the ship", "rail", "deck", "bridge of the ship", "wheel", "funnel", "mast", "seagull", "little ball", "ball out of a porthole", "pipe", "boat on top", "man who is pouring in another sack", "top of the water", "sand", "clerk at a desk under the water", "rubber stamp", "comic open on a rock", "duck in the comic", "ship in the comic", "diver with a lamp", "anchor", "crate", "weed", "crab", "shark who has bitten a ball", "seam of the ball", "face of the ball")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hesqueaks", "membrane": "Dinghies", "cytoplasm": ("Duckling", "streams"), "sky": "Billfull"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "TableCoral", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Aix", "element": "Mass", "count": 2},
    {"species": "Symphysodon", "element": "Time", "count": 3},
    {"species": "Balistoides", "element": "Charge", "count": 2},
    {"species": "Chelmon", "element": "Space", "count": 2},
]
HIVES = []
