"""The middle of the world, on a glass bridge, in Boston, in 1935."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "insideoutworld"
SEED = 5347
NAME = "You Can Take Out a Country and Put In a New One"
DESCRIPTION = "If you want to look at the whole world then a globe is no good, because half of it is always round the back. So an architect made one that you go inside. It is as high as a house, and it is made of six hundred and eight pieces of coloured glass with lamps behind them, and you walk in on a bridge, and there it all is, all round you, the right way round, and everything is the same distance away. Every country was a piece of glass, and the clever part was that if a country changed then you could take it out and put in another one. In a few years there were a great many changes. They thought about it, and they left it, and now half of those countries are only there. Nobody had thought about the sound. If you stand at one end of the bridge and whisper, then somebody at the other end hears it as if you had said it in their ear. People find this out by accident. They have usually just said something about their aunt. The core is the lamp in the middle, where all of the melted rock ought to be."
ORIGIN = {
    "maker": "an architect who did not like the back of globes",
    "today": "you cannot see all of the world from outside",
    "needs": "the whole world in coloured glass from the inside, land and sea with thin lead lines between the pieces, a glass bridge straight across the middle with brass rails, a round lamp in a cage of ribs, people on the bridge with their heads back, two people whispering from one end to the other, an aunt, a man with a new country under his arm and a ladder that is not long enough, a class of children all looking for the same place, a guide with a long pointer, a window cleaner on a rope who is doing the Pacific, clocks that all say something different, and a man asleep at the bottom, where it is warm",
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
LAND = (((-168, 66), (-156, 71), (-125, 70), (-95, 72), (-80, 73), (-62, 60), (-56, 52), (-66, 44), (-76, 36), (-81, 26), (-90, 30), (-97, 26), (-96, 18), (-88, 16), (-84, 9), (-79, 8), (-95, 15), (-106, 22), (-117, 32), (-124, 42), (-125, 50), (-140, 60), (-158, 57)),
        ((-55, 82), (-20, 81), (-22, 70), (-43, 60), (-53, 68)),
        ((-79, 9), (-60, 9), (-50, 0), (-35, -7), (-40, -22), (-55, -35), (-66, -45), (-70, -54), (-75, -48), (-71, -20), (-81, -5)),
        ((-17, 15), (-16, 28), (-6, 35), (10, 37), (20, 32), (33, 31), (43, 12), (51, 12), (40, -5), (40, -16), (33, -27), (20, -35), (13, -18), (9, 3), (-8, 5)),
        ((-9, 37), (-9, 43), (0, 44), (-4, 48), (8, 54), (6, 60), (12, 66), (28, 71), (60, 69), (80, 73), (105, 77), (140, 73), (178, 68), (162, 60), (157, 52), (142, 59), (136, 54), (128, 40), (122, 38), (121, 29), (108, 20), (105, 9), (100, 12), (98, 8), (94, 18), (88, 22), (80, 10), (73, 18), (67, 25), (57, 26), (56, 18), (44, 12), (35, 28), (36, 36), (27, 37), (23, 37), (18, 40), (12, 45), (16, 38), (8, 44), (-2, 37)),
        ((-6, 50), (2, 51), (-1, 56), (-5, 59), (-5, 53)), ((130, 31), (141, 35), (143, 45), (137, 38)),
        ((114, -22), (114, -34), (130, -32), (140, -38), (150, -37), (153, -26), (142, -11), (136, -12), (130, -12)), ((43, -16), (50, -13), (47, -26)),
        ((95, 5), (106, -6), (104, 1)), ((109, 1), (117, 7), (118, -3), (110, -4)), ((131, 0), (147, -5), (150, -11), (138, -9)))


def inside(x, y, P):
    hit = False
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


def world(w):
    """The wall of the cell is the world seen from its middle: east is to the reader's right, the far wall is longitude 20."""
    rows = 27
    for i in range(1, rows):
        lat = 180.0 * i / rows - 90; m = max(6, int(76 * math.cos(math.radians(lat))))
        for q in range(m):
            lon = 360.0 * (q + 0.5 * (i % 2)) / m - 180; g = math.radians(lon - 20); b = math.radians(lat); d = np.array([-math.sin(g) * math.cos(b), math.sin(b), -math.cos(g) * math.cos(b)])
            if d[2] > 0.60:
                continue
            k = next((n for n, P in enumerate(LAND) if inside(lon, lat, P)), None); cold = lat < -70; wide = math.tau * 1100 * math.cos(b) / m
            if k is None and not cold:
                w.part = "glass sea"; T = W.BLUE
            else:
                w.part = "glass country"; bit = int((lon + 200) // 19) * 3 + int((lat + 90) // 15) * 5; T = W.BLUE if cold else (JADE, GOLD, RUBY)[bit % 3]
            w.plate(d * 1100, d, W.unit(UP - d * d[1]), (wide * 0.93, 12 if T == W.BLUE else 20, math.pi * 1100 / rows * 0.93), T)
    w.part = "line across the world"
    for lat in (0.0, 23.4, -23.4):
        b = math.radians(lat)
        for q in range(0, 80):
            g = math.tau * q / 80; d = np.array([-math.sin(g) * math.cos(b), math.sin(b), -math.cos(g) * math.cos(b)])
            if d[2] < 0.58 and (lat == 0 or q % 2):
                w.plate(d * 1078, d, W.unit(np.cross(UP, d)), (9, 7, math.tau * 1078 * math.cos(b) / 80 * 0.9), GOLD)


def lamp(w):
    n = 620
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.part = "glass of the lamp"; w.plate(d * 478, d, W.unit(np.cross(d, UP) + 0.01 * X), (38, 9, 38), W.BLUE)
    w.part = "rib of the lamp"
    for q in range(8):
        a = math.pi * q / 8
        for i in range(48):
            t = math.tau * i / 48; d = np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)])
            if abs(d[1]) < 0.95:
                w.plate(d * 504, d, W.unit(UP - d * d[1]), (17, 20, 60), GOLD)
    for y in (-0.62, 0.0, 0.62):
        w.ring(np.array([0.0, 508 * y, 0]), UP, 508 * math.sqrt(1 - y * y) + 13, 22, 22, 52, RUBY)
    for e in (-1, 1):
        w.ring(np.array([0.0, 500.0 * e, 0]), UP, 90, 30, 30, 18, RUBY); w.ring(np.array([0.0, 536.0 * e, 0]), UP, 40, 36, 24, 11, GOLD)
    w.rod([np.array([0.0, 560, 0]), np.array([0.0, 780, 0]), np.array([0.0, 1070, 0])], 20, 20, 70, GOLD, normal=Z)


BY = -420.0


def bridge(w):
    w.part = "glass bridge"
    for i in range(-11, 12):
        for j in range(3):
            p = np.array([78.0 * i, BY + 0.00012 * -(78.0 * i) ** 2, 590.0 + 74 * j])
            if np.linalg.norm(p) < 1090:
                w.plate(p, UP, X, (70, 15, 74), JADE if (i + j) % 2 else W.BLUE)
    w.part = "brass rail"
    for z in (548.0, 780.0):
        for i in range(-22, 23):
            p = np.array([39.0 * i, BY + 0.00012 * -(39.0 * i) ** 2 + 52, z])
            if np.linalg.norm(p) < 1060:
                w.plate(p, Z, UP, (8, 8, 80), GOLD); w.plate(p + UP * 48 + X * 19, UP, X, (15, 12, 37), GOLD)
    w.part = "beam under the bridge"
    for i in range(-10, 11):
        p = np.array([84.0 * i, BY - 44, 664.0]); w.plate(p, Z, W.unit(X + UP * (0.8 if i % 2 else -0.8)), (16, 16, 96), RUBY)


def everybody(w):
    y = BY + 12; w.part = "somebody with their head back"
    for x, z, T, a in ((-150.0, 640.0, JADE, 0.4), (-60.0, 710.0, RUBY, -0.6), (120.0, 640.0, GOLD, 0.8), (230.0, 700.0, RUBY, -0.2), (-270.0, 640.0, GOLD, 0.2)):
        c = np.array([x, y - 0.00012 * x * x, z]); f = W.unit(np.array([math.sin(a), 0, -math.cos(a)])); folk(w, c, f, T, 1.05, GOLD, ((0.3, 0.2), (0.4, 1.2 if x > 0 else 0.2)), W.BLUE); w.plate(c + UP * 138 - f * 14, W.unit(UP - f * 0.9), f, (32, 10, 40), RUBY if T != RUBY else JADE)
    w.part = "somebody whispering"
    for e in (-1, 1):
        c = np.array([620.0 * e, y - 46, 640.0]); f = -X * e; s = np.cross(UP, f); folk(w, c, f, (RUBY, JADE)[e > 0], 1.3, GOLD, ((0.6, 1.3), (0.1, -0.2)) if e > 0 else ((0.2, 0.1), (0.2, 1.4)), W.BLUE); w.ring(c + UP * 176, UP, 34, 8, 17, 12, GOLD if e > 0 else JADE)
    w.part = "aunt"; c = np.array([500.0, y - 30, 720.0]); folk(w, c, W.unit(np.array([-0.4, 0, 0.9])), RUBY, 1.15, GOLD, ((0.2, 0.2), (0.8, 0.5)), RUBY); w.plate(c + UP * 34, Z, UP, (74, 54, 62), RUBY); w.ring(c + UP * 158, UP, 30, 9, 19, 11, JADE); w.plate(c + UP * 178 + X * 12, W.unit(X + UP), UP, (7, 14, 44), GOLD); w.plate(c + X * 52 + UP * 58, X, UP, (34, 17, 30), JADE)
    w.part = "man with a new country"; c = np.array([-440.0, y - 24, 640.0]); f = W.unit(np.array([-0.7, 0, -0.7])); s = np.cross(UP, f); folk(w, c, f, JADE, 1.2, GOLD, ((0.9, 0.8), (0.2, 0.1)), W.BLUE); w.plate(c + s * 56 + UP * 78, W.unit(s), UP, (86, 10, 76), GOLD); w.plate(c + s * 56 + UP * 126 + f * 22, W.unit(s), W.unit(UP + f), (40, 10, 40), GOLD)
    w.part = "ladder that is not long enough"
    p, t = np.array([-560.0, y - 38, 600.0]), np.array([-760.0, 130.0, 420.0]); s = W.unit(np.array([0.6, 0, -0.8]))
    for e in (-1, 1):
        w.rod([p + s * 30 * e, (p + t) / 2 + s * 29 * e, t + s * 28 * e], 11, 11, 66, W.BLUE, normal=Z)
    for q in range(10):
        w.plate(p + (t - p) * (q + 0.7) / 10.6, Z, s, (9, 9, 50), W.BLUE)
    w.part = "child looking for the same place"
    for q in range(8):
        c = np.array([-30.0 + 48 * q - 24 * (q % 2), y, 745.0 - 34 * (q % 2)]); f = W.unit(np.array([0.5, 0, -0.85])); folk(w, c, f, (GOLD, JADE, RUBY)[q % 3], 0.62, GOLD, ((1.1, 1.0), (0.1, 0.1)), W.BLUE)
    w.part = "guide with a long pointer"; c = np.array([370.0, y - 14, 620.0]); f = W.unit(np.array([0.5, 0, -0.85])); folk(w, c, f, W.BLUE, 1.25, GOLD, ((1.1, 0.9), (0.2, 0.0)), RUBY); w.rod([c + f * 66 + UP * 140, c + f * 120 + UP * 220 + X * 40, c + f * 150 + UP * 310 + X * 90], 7, 7, 60, RUBY, normal=Z)
    w.part = "window cleaner on a rope"; c = np.array([-830.0, 250.0, 420.0]); f = W.unit(np.array([-0.9, 0, 0.0])); folk(w, c, f, GOLD, 1.1, GOLD, ((1.1, 0.9), (0.8, 0.3)), JADE); w.rod([c + UP * 150 + X * 20, c + UP * 300 + X * 90, c + UP * 480 + X * 190], 7, 7, 60, W.BLUE, normal=Z); w.ring(c + X * 60 + UP * 10, UP, 20, 30, 7, 9, JADE); w.plate(c - X * 72 + UP * 140, X, Z, (14, 13, 56), RUBY)
    w.part = "clock that says something different"
    for q in range(5):
        c = np.array([-200.0 + 100 * q, BY - 96, 700.0]); w.ring(c, Z, 34, 16, 11, 14, RUBY); w.plate(c, Z, UP, (50, 6, 50), W.BLUE)
        for a, L in ((1.3 * q + 0.5, 17), (0.0, 25)):
            o = UP * math.cos(a) - X * math.sin(a); w.plate(c + Z * 10 + o * L / 2, Z, o, (6, 5, L), JADE)
    w.part = "man asleep"; c = np.array([60.0, -760.0, 420.0]); w.plate(c, UP, X, (50, 26, 76), JADE); w.ring(c + X * 58 + UP * 4, X, 14, 24, 9, 8, GOLD); w.plate(c + X * 62 + UP * 24, UP, X, (40, 9, 36), RUBY); w.plate(c - X * 74, UP, X, (38, 20, 66), W.BLUE)


def build(w):
    lamp(w)
    bridge(w)
    everybody(w)
    world(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glass sea", "glass country", "line across the world", "glass of the lamp", "rib of the lamp", "glass bridge", "brass rail", "beam under the bridge", "somebody with their head back", "somebody whispering", "aunt", "man with a new country", "ladder that is not long enough", "child looking for the same place", "guide with a long pointer", "window cleaner on a rope", "clock that says something different", "man asleep")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Schoolglobe", "membrane": "Contours", "cytoplasm": ("Gull", "rays"), "sky": "Longbridge"}
FLORA = [
    {"species": "Baobab", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.65},
    {"species": "Spruce", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Megaptera", "element": "Mass", "count": 2},
    {"species": "Giraffa", "element": "Time", "count": 2},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Oarfish", "element": "Space", "count": 3},
]
HIVES = []
