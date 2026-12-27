"""The inside of a barrel, on the river above Niagara Falls, in October 1901."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "catwentfirst"
SEED = 5166
NAME = "The Cat Went First"
DESCRIPTION = "She was a schoolteacher, and it was her birthday, and she was sixty-three, and she said that she was forty-three. She had no money. So she thought about what nobody had ever done. She drew a barrel, and she had it made, out of oak, with seven hoops on. They tried it with a cat first. The cat went over, and it came out at the bottom seventeen minutes later, and somebody took its photograph sitting on the top. It has a face like thunder. So then she got in. She had her best hat on, and she took that off. She had a cushion in the shape of a heart, for luck, and there was a mattress all round, and an anvil at the bottom, so that she would come out the right way up. They pumped in some air with a bicycle pump, and they put a cork in the hole. A man called Truesdale cut the rope. Then there was only the noise. It went on getting louder for eighteen minutes. Then it stopped, which was much worse. She said afterwards that she had been praying the whole time except for a bit when she was unconscious. They sawed the top off. She walked along a plank, and she said that nobody ought ever to do that again. Her manager ran away with the barrel. The core is the cushion. It is just about to be the longest drop in the world. The cat is on the bank, and it is not going to say anything."
ORIGIN = {
    "maker": "a schoolteacher who had thought about it carefully",
    "today": "if the cat comes back then it is probably all right",
    "needs": "the inside of a tall oak barrel, long curved planks and iron hoops, with water spurting in at the cracks in thin cold jets, a mattress strapped all round and padded in buttons, leather straps with buckles flying loose, a cork on a string, a bicycle pump, an iron anvil, a hat with a feather and pins, a pair of button boots, a handbag, green water and white foam showing through the gaps, a ring of light at the top where the lid does not quite fit, a rather annoyed cat, and in the middle an enormous padded heart, stitched round the edge, with a button in it",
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



FL = -700.0


def heart(w):
    """For luck."""
    def edge(g):
        """How far the heart goes out in the direction g, in the plane that is looked at."""
        P = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, math.tau, 181)]
        return P
    P = np.array(edge(0)) * 47.0; P[:, 1] += 60
    w.part = "seam"
    n = len(P) - 1
    for k in range(0, n, 3):
        a = np.array([P[k][0], P[k][1], 0.0]); b = np.array([P[k + 3][0], P[k + 3][1], 0.0]); m = (a + b) / 2; L = float(np.linalg.norm(b - a))
        if L > 8 and float(np.linalg.norm(m)) > 470:
            t = W.unit(b - a); w.plate(m, np.cross(t, Z), t, (62, 44, L * 0.93), GOLD)
    from math import hypot
    poly = P
    def inside(x, y):
        c = False; j = len(poly) - 1
        for i in range(len(poly)):
            if (poly[i][1] > y) != (poly[j][1] > y) and x < (poly[j][0] - poly[i][0]) * (y - poly[i][1]) / (poly[j][1] - poly[i][1] + 1e-9) + poly[i][0]:
                c = not c
            j = i
        return c
    def dist(x, y):
        return float(np.min(np.hypot(poly[:, 0] - x, poly[:, 1] - y)))
    w.part = "heart"
    s = 52.0
    for front in (1, -1):
        for i in range(-16, 17):
            for j in range(-17, 15):
                x, y = s * (i + 0.5 * (j % 2)), s * j + 20
                if not inside(x, y):
                    continue
                e = dist(x, y)
                if e < 26:
                    continue
                q = min(1, e / 330); z = 60 + 470 * math.sqrt(1 - (1 - q) ** 2); rr = math.sqrt(x * x + y * y + z * z)
                if rr < 492:
                    z = math.sqrt(max(0, 492 ** 2 - x * x - y * y))
                nn = W.unit(np.array([x * 0.9, y * 0.8, z * 1.15 * 1.0])); nn[2] *= front; quilt_ = (i + j) % 4 == 0 or (i - j) % 4 == 0
                w.plate(np.array([x, y, z * front]), nn, UP, (48, 17, 48), RUBY)
    w.part = "button in it"
    c = np.array([0.0, 20.0, 556.0]); w.ring(c, Z, 34, 20, 20, 11, GOLD); w.ring(c, Z, 11, 22, 11, 6, JADE)
    w.part = "stitch"
    for q in range(34):
        g = math.tau * q / 34; x, y = 210 * math.cos(g), 40 + 190 * math.sin(g); z = math.sqrt(max(100, 540 ** 2 - x * x - y * y)) + 6; w.plate(np.array([x, y, z]), W.unit(np.array([x, y, z])), np.array([-math.sin(g), math.cos(g), 0.0]), (11, 13, 28), JADE)
    w.part = "ball inside the cushion"
    for d in W.fibonacci(420):
        w.plate(d * 474, d, np.cross(d, UP) if abs(d[1]) < 0.95 else X, (62, 9, 62), W.BLUE)


def barrel(w):
    N = 40
    def R_(y):
        return min(1000 - 150 * (abs(y) / 760) ** 2, math.sqrt(max(1, 1104 ** 2 - (abs(y) + 62) ** 2)) - 12)
    for k in range(N):
        a = math.tau * k / N; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        gap = k % 5 == 0
        for j in range(12):
            y = -660 + 120 * j; R = R_(y); w.part = "oak plank"; w.plate(on_(a, y, R), W.unit(o + UP * y / 2600), UP, (math.tau * R / N * (0.72 if gap else 0.95), 22, 116), GOLD if k % 10 == 3 else W.BLUE)
            if gap:
                w.part = "green water outside"; w.plate(on_(a + math.pi / N, y, R + 24), o, UP, (30, 9, 100), JADE)
        if gap:
            w.part = "jet of cold water"; y = (-420 + 173 * (k // 5) * 1.0) % 1000 - 420; R = R_(y); c = on_(a + math.pi / N, y, R - 14)
            for z in range(3):
                d = W.unit(-o + UP * (0.25 - 0.2 * z) + on_(a + math.pi / 2, 0, 0.25 * (z - 1))); w.rod([c + d * 230 * t - UP * 150 * t * t for t in np.linspace(0.04, 1, 7)], 11, 11, 32, JADE, normal=UP, taper=lambda t: 0.8 + 0.9 * t)
    w.part = "iron hoop"
    for y in (-560, -380, -60, 260, 440, 640):
        R = R_(y) - 26; m = 56
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) < 0.76:
                w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (46, 15, math.tau * R / m * 0.95), JADE)
    w.part = "mattress"
    for k in range(36):
        a = math.tau * (k + 0.5) / 36
        if math.sin(a) > 0.72:
            continue
        for y in (-300, -220, -140):
            R = 920; w.plate(on_(a, y, R), W.unit(on_(a, 0, 1) + UP * 0.10 * (y + 220) / 80), on_(a + math.pi / 2, 0, 1), (74, 46, math.tau * R / 36 * 0.94), RUBY if (k + y // 80) % 2 else W.BLUE)
            if k % 2:
                w.part = "button"; w.ring(on_(a, y, R - 32), on_(a, 0, 1), 11, 13, 10, 7, GOLD); w.part = "mattress"
    w.part = "light where the lid does not fit"
    for k in range(38):
        a = math.tau * k / 38; w.plate(on_(a, 850, 560), W.unit(UP + on_(a, 0, 0.5)), on_(a + math.pi / 2, 0, 1), (22, 11, 84), GOLD)
    for R in (90, 180, 270, 360, 450):
        w.part = "lid"; m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * k / m; w.plate(on_(a, 900, R), UP, on_(a, 0, 1), (90, 18, 84), W.BLUE)
    w.part = "bottom of the barrel"
    for R in range(80, 780, 88):
        m = int(math.tau * R / 104)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 88) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (98, 16, 83), W.BLUE)


def things_(w):
    w.part = "strap"
    for a, h in ((0.30, 90), (math.pi - 0.30, 60), (-0.5, 120), (math.pi + 0.5, 100)):
        o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); P = [on_(a, h - 40 * q + 60 * math.sin(1.2 * q), 900 - 46 * q) + t * 26 * math.sin(1.6 * q) for q in np.linspace(0, 4.4, 11)]; w.rod(P, 40, 11, 42, GOLD, normal=UP); c = P[-1]
        for e in (-1, 1):
            w.plate(c - o * 26 + t * 30 * e, UP, o, (11, 13, 56), JADE); w.plate(c - o * (26 + 28 * e), UP, t, (11, 13, 50), JADE)
    w.part = "anvil"
    c = np.array([360.0, FL, 560.0]); w.plate(c + UP * 22, UP, X, (110, 42, 170), W.BLUE); w.plate(c + UP * 74, UP, X, (66, 58, 90), W.BLUE); w.plate(c + UP * 132, UP, X, (92, 52, 170), JADE); w.rod([c + UP * 136 - X * 92, c + UP * 142 - X * 176], 66, 42, 28, JADE, normal=UP, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "annoyed cat"
    c = np.array([-340.0, FL, 600.0]); f = W.unit(X * 0.35 + Z * 0.9); s = np.cross(UP, f)
    w.rod([c + UP * 16, c + UP * 130 + f * 10], 118, 100, 37, GOLD, normal=f, taper=lambda t: 1.1 - 0.35 * t); h = c + UP * 196 + f * 20; ball(w, h, 62, UP, GOLD, 29, 13)
    for e in (-1, 1):
        w.plate(h + UP * 66 + s * 40 * e, f, UP + s * 0.25 * e, (38, 14, 52), GOLD); w.plate(h + f * 66 + s * 25 * e + UP * 12, f, s, (17, 13, 28), JADE); w.plate(h + f * 70 + s * 26 * e + UP * 30, f, s - UP * 0.42 * e, (11, 13, 40), RUBY)
        for k in (-1, 0, 1):
            w.rod([h + f * 58 + s * 30 * e - UP * 18, h + f * 60 + s * 96 * e - UP * (18 + 14 * k)], 6, 6, 32, W.BLUE, normal=f)
        w.rod([c + f * 58 + s * 30 * e + UP * 74, c + f * 64 + s * 30 * e + UP * 8], 28, 28, 32, GOLD, normal=s)
    w.plate(h + f * 68 - UP * 14, f, s, (13, 14, 17), RUBY)
    for j in range(3):
        w.plate(c + f * (60 - 5 * j) + UP * (60 + 32 * j), f, s, (10, 9, 60 - 9 * j), RUBY)
    w.rod([c - f * 50 + UP * 20, c - f * 90 + s * 60 + UP * 40, c - f * 60 + s * 120 + UP * 100, c - f * 40 + s * 126 + UP * 180], 24, 24, 36, GOLD, normal=f)
    w.part = "best hat"
    c = np.array([90.0, FL + 20, 740.0]); w.ring(c, UP, 82, 13, 52, 20, RUBY)
    for j in range(3):
        w.ring(c + UP * (22 + 26 * j), UP, 44 - 3 * j, 24, 13, 13, RUBY if j else GOLD)
    w.rod([c + UP * 26 + X * 44, c + UP * 90 + X * 80, c + UP * 130 + X * 60, c + UP * 140 + X * 24], 32, 9, 32, JADE, normal=Z)
    w.part = "bicycle pump"
    c = np.array([-120.0, FL + 20, 780.0]); w.rod([c, c + X * 130], 26, 26, 42, JADE, normal=UP); w.rod([c + X * 132, c + X * 186], 13, 13, 26, W.BLUE, normal=UP); w.rod([c + X * 196 - Z * 26, c + X * 196 + Z * 26], 22, 22, 24, RUBY, normal=UP)
    w.part = "button boot"
    for q in range(2):
        c = np.array([200.0 + 62 * q, FL, 660.0 - 20 * q]); w.rod([c + UP * 14, c + UP * 104], 42, 38, 32, RUBY, normal=Z); w.plate(c + UP * 12 + Z * 40, UP, Z, (36, 24, 50), RUBY)
        for j in range(4):
            w.plate(c + UP * (24 + 23 * j) + Z * 24, Z, UP, (8, 8, 8), GOLD)
    w.part = "cork on a string"
    c = np.array([210.0, 560.0, 420.0]); w.rod([c + UP * 200 - Z * 60, c + UP * 90, c + UP * 34], 7, 7, 38, W.BLUE, normal=X); w.rod([c + UP * 26, c - UP * 34], 44, 44, 28, GOLD, normal=X, taper=lambda t: 1.1 - 0.3 * t)


def build(w):
    heart(w)
    things_(w)
    barrel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "seam", "heart", "button in it", "stitch", "ball inside the cushion", "oak plank", "green water outside", "jet of cold water", "iron hoop", "mattress", "button", "light where the lid does not fit", "lid", "bottom of the barrel", "strap", "anvil", "annoyed cat", "best hat", "bicycle pump", "button boot", "cork on a string")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Skulls", "cytoplasm": ("Overboard", "braid"), "sky": "Barrel"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
