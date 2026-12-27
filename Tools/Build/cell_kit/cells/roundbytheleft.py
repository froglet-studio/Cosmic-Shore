"""The place under the fountains, where the taps are."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "roundbytheleft"
SEED = 5132
NAME = "The King Is Coming Round by the Left"
DESCRIPTION = "There is not enough water. Nobody has told the king. There are one thousand and four hundred fountains, and there is enough water for about nine of them. So there is a boy behind every hedge with a whistle. When the king comes round the corner the boy blows it, and a man down here puts his whole back into a wheel, and up it all goes, very high, with a rainbow in it, and the king says, ah. Then he walks on. Then the next boy blows, and it all has to go off again quick. The king has never seen one start and he has never seen one stop. He thinks that is what they are like. It is a very wet job. There are twenty miles of pipe, and it is all lead, and it all leaks on Gerard. The core is the big ball in the middle where the water comes to. Every pipe that there is goes into it or comes out of it, and it hums. It is the only one that knows how much there is left. The king is coming round by the left. He said that he would go round by the right. He has never once gone round by the left, and there is only one whistle going, and it is going and going."
ORIGIN = {
    "maker": "eleven men with wheels, and a boy with a whistle",
    "today": "if he has gone past then you can turn it off",
    "needs": "a round stone vault under a garden, packed with fat pipes with bolted collars running up and down and round and bending into each other, big spoked valve wheels with men hauling on them, brass dials with a needle in the red, jets of water going up through holes in the roof, the undersides of round basins with the feet of stone dolphins and tritons standing in them, drips and puddles and buckets, a man with an umbrella, a long board with a map of the garden and small flags, a ladder up to a grating with a boy looking down it, and in the middle a huge riveted metal ball with pipes coming out of it on every side",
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


def pipe(w, P, r, t, collar=GOLD, every=150, n=8):
    """A fat pipe: eight long sides, with a collar now and then."""
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(1, int(L[-1] / 74)); Q = np.array([[np.interp(s, L, P[:, i]) for i in range(3)] for s in np.linspace(0, L[-1], m + 1)]); done = 0
    for k in range(m):
        d = W.unit(Q[k + 1] - Q[k]); c = (Q[k] + Q[k + 1]) / 2; ln = np.linalg.norm(Q[k + 1] - Q[k])
        if np.linalg.norm(c) - r > 500 and np.linalg.norm(c) + r < 1165:
            w.ring(c, d, r, ln * 0.93, 13, n, t)
            if int((L[-1] * k / m) / every) != done and np.linalg.norm(Q[k]) - r > 520:
                done = int((L[-1] * k / m) / every); w.ring(Q[k], d, r + 17, 24, 24, n + 2, collar)


def bend(pts, r=90, n=5):
    out = [np.array(pts[0], float)]
    for i in range(1, len(pts) - 1):
        a, b, c = (np.array(q, float) for q in pts[i - 1:i + 2]); p, q = b + W.unit(a - b) * r, b + W.unit(c - b) * r
        out += [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in np.linspace(0, 1, n)]
    return out + [np.array(pts[-1], float)]


def wheel(w, c, n, r, t):
    w.part = "valve wheel"
    u = W.unit(np.cross(n, UP if abs(n[1]) < 0.9 else X)); v = np.cross(n, u); w.ring(c, n, r, 24, 24, max(12, int(math.tau * r / 40)), t); w.ring(c, n, r * 0.2, 34, 18, 7, W.BLUE)
    for k in range(5):
        g = math.tau * k / 5; d = u * math.cos(g) + v * math.sin(g); w.plate(c + d * r * 0.58, n, d, (20, 16, r * 0.62), t)
    w.rod([c - n * 14, c - n * 80], 24, 24, 40, W.BLUE, normal=u)


def ball_(w):
    """It is the only one that knows how much there is left."""
    w.part = "big ball"
    coat(w, lambda x, y, d: JADE if int((d[1] + 1) * 5.2) % 2 else W.BLUE, 1200, 490)
    w.part = "riveted band"
    for y in (-0.62, -0.22, 0.18, 0.56):
        r = math.sqrt(1 - y * y) * 520; w.ring(UP * y * 520, UP, r, 34, 20, int(math.tau * r / 66), GOLD)
        for k in range(int(math.tau * r / 92)):
            g = math.tau * k / int(math.tau * r / 92); p = UP * y * 540 + on_(g, 0, r * 1.04); w.plate(p, W.unit(p), UP, (17, 14, 17), W.BLUE)
    w.part = "dial"
    c, m = spot(FACE, 0, 0.02, 545); u, v = X, W.unit(UP - m * (UP @ m))
    w.ring(c, m, 186, 34, 30, 34, GOLD)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.3:
                w.plate(c + u * 47 * i + v * 47 * j - m * 8, m, v, (45, 10, 45), W.BLUE)
    for k in range(11):
        g = math.pi * (1.25 - 1.5 * k / 10); w.plate(c + (-u * math.cos(g) + v * math.sin(g)) * 140 + m * 12, m, -u * math.cos(g) + v * math.sin(g), (12, 10, 34), RUBY if k < 3 else JADE)
    g = math.pi * 1.12; d = -u * math.cos(g) + v * math.sin(g); w.rod([c + m * 26 - d * 36, c + m * 26 + d * 128], 20, 12, 40, RUBY, normal=m); w.ring(c + m * 28, m, 18, 16, 14, 7, GOLD)


def pipes(w):
    w.part = "pipe"
    T_ = (RUBY, W.BLUE, JADE, W.BLUE)
    for i in range(12):                                              # out of the ball and up to a fountain
        a = math.pi / 2 + math.tau * (i + 0.5) / 12; y = (60, -160, 230)[i % 3]; r1 = 760 + 60 * (i % 2) if i != 10 else 930
        if math.sin(a) > 0.88:
            y = -330
        pipe(w, bend([W.unit(on_(a, y, 520)) * 500, on_(a, y, r1), on_(a, 640, r1 - 90)]), 40 if i % 2 else 52, T_[i % 4])
    for i in range(9):                                               # round the wall
        a0 = math.pi / 2 + 0.62 + 0.10 * (i % 3); a1 = math.pi / 2 + math.tau - 0.62 - 0.13 * (i % 2); y = -560 + 118 * i; r = min(1010, math.sqrt(1105 ** 2 - y * y) - 20)
        pipe(w, [on_(a, y + (40 * math.sin(6 * a) if i % 3 == 1 else 0), r) for a in np.linspace(a0, a1, 60)], 34 + 9 * (i % 3), T_[(i + 1) % 4], collar=(GOLD, RUBY, JADE)[i % 3], every=300, n=6)
    for i in range(9):                                               # and down to the drain
        a = math.pi / 2 + 0.55 + (math.tau - 1.1) * (i + 0.5) / 9; pipe(w, bend([on_(a, 560, 890), on_(a, -420, 890), on_(a + 0.30, -470, 830), on_(a + 0.30, -700, 760)], 70), 36, T_[(i + 2) % 4])
    for i in range(6):
        a = math.pi / 2 + 1.12 + (math.tau - 2.24) * i / 5; c = on_(a, (-60, 210, 90)[i % 3], 742); wheel(w, c, -on_(a, 0, 1), 104 if i % 2 else 82, (RUBY, GOLD, RUBY)[i % 3])
        w.part = "man with his back in it"
        o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1); f = c + s * 118 - UP * 180 + o * 20
        w.rod([f, f + UP * 74], 44, 34, 38, JADE, normal=o); w.rod([f + UP * 80, f + UP * 160 - s * 20], 66, 48, 40, GOLD if i % 2 else RUBY, normal=o); ball(w, f + UP * 200 - s * 30, 32, UP, W.BLUE, 21, 13)
        for e in (0, 1):
            w.rod([f + UP * 150 - s * 40, c + s * (60 - 40 * e) + UP * (40 - 70 * e) + o * 16], 20, 20, 38, GOLD if i % 2 else RUBY, normal=o)
        w.part = "plank to stand on"; w.plate(f - UP * 14, UP, s, (90, 14, 170), W.BLUE)


def above(w):
    w.part = "roof of the vault"
    for q in range(6):
        r = 180 + 122 * q; y = math.sqrt(1105 ** 2 - r * r); n = int(math.tau * r / 118)
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n; w.plate(on_(a, y, r), W.unit(on_(a, y, r)), on_(a, 0, 1), (math.tau * r / n * 0.90, 16, 112), W.BLUE)
    for i in range(6):
        a = math.pi / 2 + math.tau * (i + 0.5) / 6; r = 560; c = on_(a, 830, r)
        w.part = "underneath of a basin"
        for q in range(3):
            w.ring(c - UP * (10 + 16 * q), UP, 142 - 40 * q, 15, 38, 18 - 5 * q, GOLD if q == 0 else W.BLUE)
        w.part = "stone dolphin, from below"
        for j in range(3):
            g = math.tau * j / 3 + i; d = on_(g, 0, 1); w.rod([c + d * 60 + UP * 34, c + d * 96 + UP * 66, c + d * 150 + UP * 50], 42, 34, 36, JADE, normal=UP, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "jet"
        if i % 2 == 0:
            for j in range(5):
                g = math.tau * j / 5; w.rod([c - UP * 60 + on_(g, 0, 14), c - UP * 200 + on_(g, 0, 10)], 9, 9, 60, W.BLUE, normal=Z)
        w.part = "drip"
        for j in range(7):
            p = c - UP * (90 + 74 * j) + on_(1.9 * j, 0, 60 + 8 * j)
            if np.linalg.norm(p) > 590:
                w.plate(p, Z, UP, (10, 10, 26), W.BLUE)
    w.part = "wet floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i + 52 * (j % 2), 92.0 * j
            if 230 < math.hypot(x, z) < 780:
                h = math.sin(12.9898 * i + 78.233 * j) * 43758.5453; h -= math.floor(h); w.plate(np.array([x, -742.0 - 10 * h, z]), UP, X, (98, 14, 86), JADE if h > 0.74 else W.BLUE)
    w.part = "bucket"
    for (x, z) in ((-330, 560), (210, 670), (420, 520), (-90, 700)):
        c = np.array([float(x), -694.0, float(z)]); w.ring(c, UP, 44, 74, 12, 11, RUBY); w.ring(c + UP * 34, UP, 20, 9, 26, 7, W.BLUE); w.rod([c + X * 46 + UP * 40, c + UP * 96, c - X * 46 + UP * 40], 8, 8, 36, GOLD, normal=Z)


def gerard(w):
    w.part = "Gerard"
    c = np.array([-420.0, -700.0, 600.0]); w.rod([c, c + UP * 90], 58, 46, 44, JADE, normal=Z); w.rod([c + UP * 96, c + UP * 190], 80, 56, 46, RUBY, normal=Z); ball(w, c + UP * 236, 38, UP, W.BLUE, 24, 14)
    w.rod([c + UP * 170 + X * 40, c + UP * 160 + X * 66 + Z * 30, c + UP * 220 + X * 60 + Z * 30], 20, 20, 36, RUBY, normal=Z)
    w.part = "umbrella"
    b = c + UP * 330 + X * 50; w.rod([c + UP * 200 + X * 60 + Z * 30, b + UP * 20], 9, 9, 48, GOLD, normal=Z)
    for q in range(3):
        for k in range(12):
            g = math.tau * k / 12; d = on_(g, 0, 1); r = 34 + 48 * q; w.plate(b + UP * (24 - 6 * q * q) + d * r, W.unit(UP + d * 0.28 * q), d, (math.tau * r / 12 * 0.93, 9, 46), RUBY if k % 2 else GOLD)
    w.part = "ladder to the grating"
    a, b = np.array([430.0, -700.0, 520.0]), np.array([400.0, 600.0, 560.0]); s = W.unit(np.cross(b - a, X)); s = X
    for e in (-1, 1):
        w.rod([a + s * 46 * e, b + s * 46 * e], 15, 15, 90, GOLD, normal=Z)
    for q in range(18):
        w.plate(a + (b - a) * (q + 0.5) / 18, Z, s, (13, 13, 82), GOLD)
    w.part = "boy with a whistle"
    c = b + UP * 70 - Z * 10
    for i in range(-2, 3):
        w.plate(c + UP * 90 + X * 40 * i, UP, Z, (13, 13, 170), W.BLUE)
    ball(w, c, 40, UP, W.BLUE, 25, 14); w.ring(c + UP * 26, UP, 42, 18, 16, 12, RUBY); w.rod([c + Z * 40 - UP * 16, c + Z * 78 - UP * 20], 16, 16, 30, GOLD, normal=UP); w.ring(c + Z * 88 - UP * 30, X, 14, 15, 9, 8, GOLD)
    w.part = "map of the garden"
    c = on_(math.pi / 2 + 1.02, -300, 800); o = -on_(math.pi / 2 + 1.02, 0, 1); s = np.cross(UP, o)
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.plate(c + s * 56 * i + UP * 52 * j, o, UP, (53, 12, 49), JADE if (i * j) % 2 else W.BLUE)
    for i in range(6):
        p = c + o * 22 + s * (-150 + 60 * i) + UP * 74 * math.sin(2.2 * i); w.rod([p, p + UP * 40], 6, 6, 34, W.BLUE, normal=o); w.plate(p + UP * 36 + s * 14, o, s, (20, 7, 28), RUBY if i == 4 else GOLD)


def build(w):
    ball_(w)
    gerard(w)
    pipes(w)
    above(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "big ball", "riveted band", "dial", "pipe", "valve wheel", "man with his back in it", "plank to stand on", "roof of the vault", "underneath of a basin", "stone dolphin, from below", "jet", "drip", "wet floor", "bucket", "Gerard", "umbrella", "ladder to the grating", "boy with a whistle", "map of the garden")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Ripples", "cytoplasm": ("Bailing", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "CaveFish", "element": "Space", "count": 4},
]
HIVES = []
