"""Three hundred buildings in Hong Kong with no streets between them, in 1985."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "postmanoverroofs"
SEED = 5278
NAME = "The Postman Went Over the Roofs"
DESCRIPTION = "There was a fort, and everybody forgot who it belonged to. So nobody was in charge of it, so people moved in, and they built a house, and then somebody built one against it so as to save a wall. In the end there were three hundred, all holding each other up, and thirty-three thousand people, and it was about as big as three football pitches. There was no architect. There was hardly a street. At the bottom it was so dark that the lights were on all day, and it always rained, even when it was not raining, because of the pipes, so you took an umbrella to go indoors. There was a dentist, and another dentist. There was a noodle factory. You could go from one end to the other and never touch the ground. So the postman did not bother with the ground. He went up, and he went over the tops, from roof to roof, with the bag, past the washing and the chickens and somebody's homework, and he knew where everybody was. And about every ten minutes a jumbo jet went over with its wheels down, so low that people said that it took the washing. They pulled it all down, and it is a park. The core is everybody's front room. There was no outside, so they had a lot of inside."
ORIGIN = {
    "maker": "thirty-three thousand people and no architect",
    "today": "if there is not any room then go up",
    "needs": "tall thin buildings leaning on each other all the way round, every one its own colour and its own height, hundreds of windows with a cage on each, signs sticking out with teeth on, pipes and cables hanging between the walls, a forest of aerials on the roofs, washing on lines, a postman with a bag in the middle of a jump from one roof to the next, children with a kite, a chicken, an old man with a caged bird, somebody far down in the alley under an umbrella, an enormous aeroplane just over the top with its wheels down, and in the middle a ball that is all small rooms with somebody in most of them",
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



FL = -640.0


def rooms(w):
    """the core: small rooms facing outwards, a frame, a back wall and whoever is at home"""
    r = np.random.default_rng(33)
    for i, d in enumerate(W.fibonacci(250)):
        s = W.unit(np.cross(UP + 0.01 * X, d)); u = np.cross(d, s); T = (GOLD, JADE, RUBY)[int(r.integers(3))]; a, b = r.uniform(46, 54), r.uniform(38, 46); c = d * (494 + r.uniform(0, 26)); w.part = "back wall of a small room"; w.plate(c - d * 12, d, u, (2 * a, 10, 2 * b), W.BLUE); w.part = "small room"
        for e in (-1, 1):
            w.plate(c + d * 14 + u * e * b, u, s, (40, 9, 2 * a + 8), T); w.plate(c + d * 14 + s * e * a, s, u, (40, 9, 2 * b - 10), T)
        k = i % 4; O = JADE if T == GOLD else GOLD
        if k in (0, 1):
            w.part = "somebody at home"; x = s * r.uniform(-16, 16); w.plate(c + x - u * 14 + d * 6, d, u, (25, 14, 32), O); w.plate(c + x + u * 13 + d * 6, d, u, (17, 14, 17), W.BLUE if O != W.BLUE else GOLD)
        elif k == 2:
            w.part = "lamp"; w.plate(c + u * 24 + d * 8, u, s, (22, 10, 30), O); w.plate(c - u * 16 + d * 8, u, s, (22, 8, 58), O)


def buildings(w):
    r = np.random.default_rng(300); n = 27
    for i in range(n):
        a = math.tau * (i + 0.5) / n; big = math.sin(a) <= 0.62
        if math.sin(a) > 0.80:
            continue
        T = (GOLD, W.BLUE, RUBY, W.BLUE, JADE, W.BLUE)[i % 6]; R = 850 + 60 * (i % 2); o = -on_(a, 0, 1); s = np.cross(UP, o); lean = s * r.uniform(-0.07, 0.07) + o * r.uniform(-0.01, 0.07); h = 88.0; wd = math.tau * R / n * 0.86; F = int(r.integers(9, 13)) if big else int(r.integers(5, 8))
        for q in range(F):
            y = FL + h * (q + 0.5); c = on_(a, y, R) + lean * (y - FL)
            if np.linalg.norm(c) > 1080:
                break
            w.part = "building with no architect"; g = 34.0
            w.plate(c + UP * 34, o, s, (18, 26, wd), T); w.plate(c - UP * 34, o, s, (18, 26, wd), T)
            for x in (-1, 0, 1):
                w.plate(c + s * x * wd * 0.46, o, UP, (18, 26, 48), T)
            for e in (-1, 1):
                w.plate(c + s * e * wd * 0.47 - o * 62, s, o, (84, 13, 92), T); w.part = "light left on"
                if r.random() < 0.6:
                    w.plate(c + s * e * (wd * 0.47 + 11) - o * 62, s, UP, (44, 7, 44), GOLD if T != GOLD else JADE)
                w.part = "building with no architect"
            for e in (-1, 1):
                if r.random() < 0.72:
                    w.part = "cage on a window"; k = c + s * e * wd * 0.23 + o * 30; C = JADE if T in (GOLD, RUBY) else GOLD
                    for z in (-1, 0, 1):
                        w.plate(k + s * z * 20, s, UP, (22, 6, 44), C)
                    w.plate(k - UP * 25, UP, s, (26, 6, 52), C)
                elif r.random() < 0.6:
                    w.part = "light left on"; w.plate(c + s * e * wd * 0.23 - o * 4, o, UP, (wd * 0.32, 8, 46), GOLD if T != GOLD else JADE)
            if r.random() < 0.13 and q < F - 1:
                w.part = "sign sticking out"; k = c + o * 84 + s * wd * 0.5; w.plate(k, s, UP, (84, 13, 118), RUBY if T != RUBY else GOLD); w.plate(k + s * 11, s, UP, (52, 7, 30), W.BLUE)
                for z in range(4):
                    w.plate(k + s * 11 + o * (13 * z - 19) - UP * 27, s, UP, (9, 7, 24), W.BLUE)
        top = FL + h * q + (h if q == F - 1 else 0); c = on_(a, top + 6, R) + lean * (top - FL)
        if np.linalg.norm(c) < 1040:
            w.part = "aerial"
            for z in range(3):
                p = c + s * (z - 1) * wd * 0.30; H = r.uniform(70, 120); w.plate(p + UP * H / 2, o, UP, (8, 8, H), GOLD)
                for v in range(3):
                    w.plate(p + UP * (H - 18 * v - 4) + o * 10, UP, s, (6, 6, 58 - 13 * v), GOLD)


def cables(w):
    r = np.random.default_rng(12); w.part = "cable"
    for i in range(26):
        a = r.uniform(0.95, 2.19) + math.pi if i % 2 else r.uniform(-0.55, 0.55) + (math.pi if i % 4 == 0 else 0); b = a + r.uniform(0.35, 0.7); y0, y1 = r.uniform(-420, 220, 2); P = []
        for q in range(9):
            t = q / 8; P.append(on_(a + (b - a) * t, y0 + (y1 - y0) * t - 150 * t * (1 - t), 790 - 60 * math.sin(math.pi * t)))
        w.rod(P, 9, 9, 54, (JADE, RUBY, W.BLUE)[i % 3], normal=UP)


def roofs(w):
    R1, R2 = -455.0, -500.0
    for part, x0, y, nx, z0 in (("near roof", -395.0, R1, 4, 640.0), ("near roof", 300.0, R2, 4, 640.0)):
        w.part = part; T = W.BLUE
        for i in range(nx):
            for j in range(3):
                w.plate(np.array([x0 + 74 * (i - 0.0) * (1 if x0 > 0 else 1), y, z0 + 72 * j]), UP, X, (69, 16, 71), T)
        for i in range(nx):
            for v in range(2):
                w.plate(np.array([x0 + 74 * i, y - 42 - 60 * v, z0 + 184]), Z, X, (54, 14, 71), (RUBY if x0 < 0 else JADE) if v % 2 == 0 else W.BLUE)
    w.part = "postman in the middle of a jump"; c = np.array([90.0, -395.0, 740.0]); f = X; k = 1.0; w.plate(c + UP * 92, W.unit(UP + X * 0.25), X, (40, 58, 34), JADE); w.plate(c + UP * 142 + X * 16, X, UP, (34, 32, 36), GOLD); w.plate(c + UP * 164 + X * 20, UP, X, (38, 9, 50), JADE)
    w.rod([c + UP * 66, c + UP * 52 + X * 52, c + UP * 14 + X * 92], 18, 18, 34, RUBY, normal=Z); w.rod([c + UP * 62 - X * 8, c + UP * 40 - X * 52, c + UP * 48 - X * 98], 18, 18, 34, RUBY, normal=Z); w.rod([c + UP * 108 + X * 14 + Z * 26, c + UP * 116 + X * 62 + Z * 30], 13, 13, 28, GOLD, normal=Z); w.rod([c + UP * 108 - X * 12 - Z * 26, c + UP * 96 - X * 62 - Z * 30], 13, 13, 28, GOLD, normal=Z)
    w.part = "bag of letters"; w.plate(c + UP * 74 - X * 34 + Z * 34, Z, UP, (52, 20, 40), GOLD)
    for q in range(5):
        w.plate(c + UP * (108 + 14 * q) - X * (70 + 34 * q) + Z * (26 + 8 * (q % 3)), W.unit(Z + 0.4 * UP * (q % 2)), W.unit(X + UP * 0.3 * (q - 2)), (20, 6, 31), W.BLUE)
    w.part = "washing on a line"; A, B = np.array([-420.0, R1 + 150, 690.0]), np.array([-160.0, R1 + 140, 660.0])
    for p in (A, B):
        w.plate(p - UP * 68, Z, UP, (9, 9, 146), W.BLUE)
    w.rod([A, B], 6, 6, 50, W.BLUE, normal=UP)
    for q in range(5):
        p = A + (B - A) * (q + 0.5) / 5 - UP * 38; w.plate(p, Z, UP, (36, 7, 62), (RUBY, GOLD, JADE)[q % 3])
    w.part = "children with a kite"; g = R1 + 9
    for x, z, T in ((-330.0, 770.0, GOLD), (-240.0, 790.0, JADE)):
        man(w, np.array([x, g, z]), W.unit(np.array([0.4, 0, 1.0])), T, 0.42, GOLD if T == JADE else JADE, ((0.4, 0.95), (0.3, 0.9)), RUBY)
    k = np.array([-380.0, 60.0, 760.0]); w.rod([np.array([-318.0, g + 88, 778.0]), np.array([-330.0, -170.0, 790.0]), k - UP * 40], 5, 5, 50, W.BLUE, normal=Z); w.plate(k, Z, W.unit(UP + X * 0.3), (66, 8, 66), RUBY); w.plate(k + Z * 9, Z, W.unit(UP + X * 0.3), (9, 6, 88), GOLD)
    w.part = "chicken"; c = np.array([330.0, R2 + 9, 770.0]); w.plate(c + UP * 24, UP, X, (20, 22, 32), W.BLUE); w.plate(c + UP * 46 - X * 16, X, UP, (13, 13, 22), W.BLUE); w.plate(c + UP * 61 - X * 16, X, UP, (6, 14, 8), RUBY); w.plate(c + UP * 46 - X * 28, UP, X, (6, 6, 10), GOLD); w.plate(c + UP * 38 + X * 20, W.unit(X + UP), UP, (18, 8, 24), W.BLUE)
    w.part = "old man with a caged bird"; c = np.array([450.0, R2 + 9, 720.0]); man(w, c, W.unit(np.array([-0.6, 0, 0.8])), RUBY, 0.62, GOLD, ((0.8, 0.5), (0.3, -0.5)), JADE); b = c + np.array([-72.0, 84.0, 50.0])
    for q in range(8):
        a = math.tau * q / 8; w.plate(b + on_(a, 0, 22), on_(a, 0, 1), UP, (5, 5, 50), GOLD)
    w.plate(b - UP * 28, UP, X, (44, 6, 44), GOLD); w.plate(b + UP * 28, UP, X, (34, 6, 34), GOLD); w.plate(b, UP, X, (12, 12, 20), JADE)
    w.part = "somebody under an umbrella"; c = np.array([90.0, FL + 40, 730.0]); man(w, c, Z, W.BLUE, 0.6, GOLD, ((0.3, 0.8), (0.2, -0.6)), JADE)
    for q in range(8):
        a = math.tau * q / 8; w.plate(c + UP * 146 + on_(a, 0, 34), W.unit(on_(a, 1.4, 0.6)), on_(a, -0.4, 1), (30, 7, 46), RUBY)
    w.part = "alley"
    for x in range(-2, 3):
        for j in range(4):
            w.plate(np.array([90.0 + 78 * x, FL + 28, 500 + 88.0 * j]), UP, X, (83, 15, 74), W.BLUE)


def jet(w):
    """a jumbo coming over from side to side, seen from below"""
    w.part = "enormous aeroplane"; c = np.array([-20.0, 655.0, 250.0]); f = W.unit(np.array([-1.0, -0.10, 0.42])); s = W.unit(np.cross(UP, f)); s = W.unit(s - UP * 0.16); u = np.cross(f, s)
    for i in range(12):
        x = -300 + 58 * i; rr = 62 * math.sqrt(max(0.10, 1 - max(0.0, (i - 8) / 3.6) ** 2)) * (1 if i > 2 else 0.55 + 0.15 * i); w.ring(c + f * x, f, rr, 56, 14, 14, RUBY if i % 6 == 5 else W.BLUE)
    w.plate(c + f * 356, f, u, (26, 16, 26), GOLD)
    for e in (-1, 1):
        for q in range(6):
            w.plate(c + s * e * (92 + 66 * q) + f * (70 - 40 * q) - u * (24 - 7 * q), u, W.unit(s * e - f * 0.6), (118 - 14 * q, 14, 80), W.BLUE if q < 5 else RUBY)
        for x, b in ((170, 10), (320, -82)):
            w.ring(c + s * e * x + f * (b + 66) - u * 54, f, 27, 62, 11, 10, GOLD)
        w.plate(c + s * e * 74 - f * 280 + u * 14, u, s, (62, 11, 100), RUBY); w.part = "wheel that is down"
        for z in (-30, 30):
            w.ring(c + s * e * 62 + f * z - u * 112, s, 17, 18, 11, 9, JADE)
        w.plate(c + s * e * 62 - u * 80, f, u, (11, 11, 52), GOLD); w.part = "enormous aeroplane"
    w.plate(c - f * 280 + u * 96, s, u, (74, 13, 106), RUBY); w.part = "wheel that is down"; w.ring(c + f * 250 - u * 108, s, 15, 20, 10, 9, JADE); w.plate(c + f * 250 - u * 76, f, u, (10, 10, 44), GOLD)


def build(w):
    rooms(w)
    roofs(w)
    jet(w)
    buildings(w)
    cables(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "back wall of a small room", "small room", "somebody at home", "lamp", "building with no architect", "cage on a window", "light left on", "sign sticking out", "aerial", "cable", "near roof", "postman in the middle of a jump", "bag of letters", "washing on a line", "children with a kite", "chicken", "old man with a caged bird", "somebody under an umbrella", "alley", "enormous aeroplane", "wheel that is down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Casements", "cytoplasm": ("Drop", "rays"), "sky": "Rooftops"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Heron", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
