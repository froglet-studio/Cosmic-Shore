"""The busiest street in Paris, at eight in the morning, in the spring of 1838, and it is empty."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "stoodstill"
SEED = 5177
NAME = "He Was the Only One Who Stood Still"
DESCRIPTION = "It was not empty. There were carts, and carriages, and people going to work, and a dog or two, and a woman shouting about fish. But the man at the window up on the top floor had a new kind of box, and a sheet of silver, and the light had to go on falling on it for about five minutes. If you went past it did not see you. If you stopped to blow your nose it did not see you. When he took it out, and held it over some hot mercury, which is a bad idea, there were the houses, and the trees, and every single tile, and nobody. The whole street had gone. And then somebody looked down in the corner. There was a man, with one leg up. He was having his boots cleaned. He had stood quite still, because you do, and so he is the first person that there ever was in a photograph, and you can just see the other one, a bit blurred, brushing. He put his foot down after that, and paid, and went off to wherever it was. Nobody ever found out what he was called. He never knew. The core is the boot. It is the left one. It has come up beautifully."
ORIGIN = {
    "maker": "a man at a window with a box",
    "today": "if it moves then it was not there",
    "needs": "a wide round street with tall houses and shutters and rows of small trees, with carts and horses and people and a dog all going along it, thin and see-through as ghosts, lines where the wheels went, lamp posts, one man standing on one leg and quite solid, another man kneeling with a brush in each hand, a tin of polish, a window high up with a wooden box looking out of it, and in the middle an enormous shining boot with a bright spot on the toe, laces, a sole with nails and somebody's reflection",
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
FACE = Z


def boot(w):
    """It is the left one. It has come up beautifully."""
    hi = W.unit(X * 0.42 + UP * 0.55 + Z * 0.75)
    def skin_(x, y, d):
        if d[1] < -0.62:
            return None
        g = math.acos(max(-1, min(1, float(d @ hi))))
        if g < 0.20:
            return GOLD
        if 0.27 < g < 0.36:
            return JADE
        return RUBY
    w.part = "shiny toe"
    coat(w, skin_, 2500, 490)
    F = W.unit(X * 0.95 + Z * 0.31); S = np.cross(UP, F); A = -F * 585
    def inside(x, z, more=0.0):
        """How far a point of the sole is in from its edge: a wide toe and a narrow heel."""
        q = np.array([x, 0.0, z]); t = max(0.0, min(1.0, float(-(q @ F)) / 620)); half = 520 - 420 * t + 190 * t * t * 1.0; return half + more - float(np.linalg.norm(q + F * 620 * t))
    w.part = "sole"
    step = 66
    for i in range(-14, 15):
        for j in range(-10, 11):
            p = F * (step * i) + S * (step * (j + 0.5 * (i % 2))); d = inside(p[0], p[2])
            if d > -18 and float(np.linalg.norm(p + UP * -470)) < 1100:
                w.plate(p - UP * 470, UP, F, (62, 34, 62), GOLD)
    w.part = "nail in the sole"
    for i in range(-14, 15, 2):
        for j in range(-10, 11, 2):
            p = F * (step * i) + S * (step * j)
            if inside(p[0], p[2]) > 40:
                w.plate(p - UP * 497, UP, F, (17, 14, 17), W.BLUE)
    w.part = "heel"
    for j in range(3):
        w.ring(A - F * 40 - UP * (512 + 42 * j), UP, 190, 39, 40, 18, GOLD)
    w.part = "edge of the sole"
    E_ = []
    for k in range(180):
        g = math.tau * k / 180; o = F * math.cos(g) + S * math.sin(g); R = 1000.0
        while inside(o[0] * R, o[2] * R, 26) < 0 and R > 300:
            R -= 5
        E_.append(o * R - UP * 432)
    w.rod(E_, 34, 34, 52, JADE, normal=UP, closed=True)
    w.part = "toe cap"
    for k in range(40):
        g = math.pi * (k + 0.5) / 40; h = lambda g: W.unit(F * (0.30 + 0.0 * g) + S * math.cos(g) + UP * (1.25 * math.sin(g) - 0.45)); d, d2 = h(g), h(g + 0.08); w.plate(d * 518, d, d2 - d, (24, 22, 38), JADE)
    w.part = "leg of the boot"
    for j in range(21):
        y = -400.0 + 62 * j; r_ = 212 + 26 * abs(j / 20 - 0.45); C = A + UP * y + F * 34 * math.sin(math.pi * j / 20)
        for k in range(24):
            g = math.tau * (k + 0.5 * (j % 2)) / 24; o = F * math.cos(g) + S * math.sin(g); c = C + o * r_
            if not 520 < float(np.linalg.norm(c)) < 1120 or (math.cos(g) > 0.90 and y > 330):
                continue
            w.plate(c, o, UP, (math.tau * r_ / 24 * 0.92, 18, 57), RUBY)
    w.part = "top of the foot"
    for j in range(6):
        t = (j + 0.5) / 6; C = A * (0.25 + 0.55 * t); r_ = 455 - 150 * t
        for k in range(22):
            g = math.pi * (k + 0.5) / 22; o = S * math.cos(g) + UP * math.sin(g); c = C + o * r_ - UP * 90 * (1 - t) * 0
            if float(np.linalg.norm(c)) > 530 and float(np.linalg.norm(c - A - UP * float(c @ UP))) > 262:
                w.plate(c, W.unit(o - F * 0.2), F, (math.pi * r_ / 22 * 0.92, 18, 66), RUBY)
    w.part = "tongue"
    top = lambda j: A + F * (226 + 34 * math.sin(math.pi * (12 + j) / 20)) + UP * (372 + 62 * j)
    for j in range(8):
        w.plate(top(j) - F * 6, F, UP, (150, 16, 57), W.BLUE)
    w.part = "lace"
    for j in range(8):
        for e in (-1, 1):
            w.rod([top(j) + F * 14 + S * 116 * e - UP * 22, top(j) + F * (30 + 9 * e), top(j) + F * 14 - S * 116 * e + UP * 22], 18, 14, 50, GOLD, normal=F)
    for e in (-1, 1):
        c = top(1) + F * 76 + S * 66 * e
        w.ring(c, W.unit(F + UP * 0.2), 62, 18, 16, 14, GOLD); w.rod([c - S * 44 * e, c + S * 10 * e - UP * 60 + F * 24, c + S * 40 * e - UP * 96 + F * 50], 16, 14, 36, GOLD, normal=F)


def street(w):
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = np.cross(UP, o)
        if math.sin(a) > 0.74:
            continue
        for j in range(11):
            y = -640 + 112 * j; R = min(1050, math.sqrt(1125 ** 2 - (abs(y) + 58) ** 2) - 12)
            if j % 2 == 1 and k % 2 == 1:
                w.part = "shutter"; c = on_(a, y, R - 10)
                for e in (-1, 1):
                    w.plate(c + t * 58 * e, o, UP, (32, 11, 96), JADE)
                continue
            if j == 10 and (k // 4) % 2:
                continue
            w.part = "house"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.95, 14, 107), W.BLUE)
    w.part = "small tree"
    for q in range(12):
        a = -math.pi / 2 + (q - 5.5) * 0.36; c = on_(a, FL, 830); w.rod([c, c + UP * 190], 17, 17, 46, RUBY, normal=X); ball(w, c + UP * 262, 78, UP, JADE, 40, 13)
    w.part = "lamp post"
    for a in (0.42, math.pi - 0.42, -0.2, math.pi + 0.2):
        c = on_(a, FL, 760); w.rod([c, c + UP * 360], 14, 14, 58, GOLD, normal=X)
        for e in range(4):
            g = math.tau * e / 4; w.plate(c + UP * 400 + on_(g, 0, 26), on_(g, 0, 1) + UP * -0.2, UP, (40, 8, 62), GOLD)
        w.plate(c + UP * 444, UP, X, (62, 13, 62), RUBY)
    w.part = "cobble"
    for R in range(80, 800, 72):
        m = int(math.tau * R / 82)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 72) % 2)) / m; w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (76, 14, 66), W.BLUE)
    w.part = "line where a wheel went"
    for R in (590, 640, 700):
        for k in range(70):
            a = math.tau * k / 70
            if math.sin(a) < 0.55:
                w.plate(on_(a, FL + 1 + 0.05 * R, R), UP, on_(a + math.pi / 2, 0, 1), (6, 6, math.tau * R / 70 * 0.92), W.BLUE)


def ghosts(w):
    """If you went past it did not see you."""
    w.part = "somebody who did not stand still"
    r = np.random.default_rng(4)
    for q in range(15):
        a = 0.45 - q * (math.pi + 0.9) / 14; c = on_(a, FL + 20, 690 + 40 * (q % 2)); f = np.cross(UP, on_(a, 0, 1)) * (1 if q % 3 else -1)
        if q % 4 == 2:
            continue
        for s_ in range(3):
            b = c - f * 26 * s_
            for j in range(4):
                w.ring(b + UP * (40 + 52 * j), UP, (34, 30, 38, 24)[j], 6, 5, 9, W.BLUE)
            w.ring(b + UP * 262, UP, 26, 6, 5, 8, W.BLUE); w.ring(b + UP * 262, f, 26, 6, 5, 8, W.BLUE)
    w.part = "carriage that was not there"
    for a in (-0.45, -math.pi / 2 - 0.9):
        c = on_(a, FL, 660); f = np.cross(UP, on_(a, 0, 1)); o = on_(a, 0, 1)
        for s_ in range(2):
            b = c - f * 40 * s_
            for x in (-90, 90):
                for e in (-1, 1):
                    w.ring(b + f * x + o * 60 * e + UP * 62, o, 56, 7, 6, 16, W.BLUE)
            for y in (110, 230):
                P = [b + f * 120 * i + o * 56 * j + UP * y for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; w.rod(P, 7, 7, 58, W.BLUE, normal=UP)


def people(w):
    w.part = "man who stood still"
    c = np.array([-560.0, FL, 560.0]); f = W.unit(X * 0.75 + Z * 0.35); p, f, u, s = man(w, c, f, GOLD, 1.25, GOLD, ((0.2, -0.9), (0.3, -0.8)), GOLD)
    w.ring(p(-6, 425, 0), u, 62, 12, 17, 13, GOLD); w.ring(p(-6, 470, 0), u, 40, 74, 16, 10, GOLD)
    w.rod([p(20, 116, 36), p(120, 150, 40), p(130, 96, 40)], 50, 50, 44, GOLD, normal=s); w.plate(p(150, 78, 40), u, f, (52, 24, 96), RUBY)
    pan(w, p(140, 34, 40), u, f, 110, 80, RUBY, 60, 58)
    w.part = "man with two brushes"
    p2, f2, u2, s2 = loose(np.array([-270.0, FL, 730.0]), UP, W.unit(c - np.array([-270.0, FL, 730.0])))
    for e in (-1, 1):
        w.rod([p2(-60, 14, 26 * e), p2(20, 18, 26 * e), p2(4, 90, 24 * e)], 34, 34, 40, W.BLUE, normal=s2)
    for j in range(3):
        w.ring(p2(4 + 12 * j, 112 + 36 * j, 0), u2, 46 - 2 * j, 33, 19, 11, JADE)
    ball(w, p2(48, 244, 0), 38, u2, GOLD, 21, 11); w.plate(p2(50, 284, 0), W.unit(u2 + f2 * 0.2), f2, (66, 13, 86), JADE)
    for e in (-1, 1):
        w.rod([p2(26, 190, 54 * e), p2(66, 150, 72 * e), p2(108, 140, 46 * e)], 24, 24, 34, JADE, normal=u2); w.plate(p2(122, 128, 46 * e), W.unit(u2 + f2 * 0.3), f2, (34, 24, 72), RUBY); w.plate(p2(122, 108, 46 * e), W.unit(u2 + f2 * 0.3), f2, (28, 13, 64), W.BLUE)
    w.part = "tin of polish"
    c = np.array([-130.0, FL + 16, 800.0]); w.ring(c, UP, 38, 26, 12, 12, JADE); w.ring(c + UP * 8, UP, 16, 8, 20, 7, RUBY); w.ring(c + X * 90 + UP * -6, UP, 38, 10, 24, 11, JADE)
    w.part = "box at a window"
    c = on_(0.36, 330, 930); f = W.unit(-c); s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + s * 58 * e, s, f, (106, 12, 130), RUBY); w.plate(c + UP * 58 * e, UP, f, (106, 12, 130), RUBY)
    for j in range(3):
        w.ring(c + f * (80 + 26 * j), f, 38 - 4 * j, 24, 13, 11 - j, GOLD)
    w.ring(c + f * 134, f, 14, 9, 18, 6, JADE)


def build(w):
    boot(w)
    people(w)
    street(w)
    ghosts(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shiny toe", "sole", "nail in the sole", "heel", "edge of the sole", "toe cap", "leg of the boot", "top of the foot", "tongue", "lace", "house", "shutter", "small tree", "lamp post", "cobble", "line where a wheel went", "somebody who did not stand still", "carriage that was not there", "man who stood still", "man with two brushes", "tin of polish", "box at a window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Trams", "cytoplasm": ("Threeatonce", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Mayfly", "element": "Charge", "count": 4},
    {"species": "Camel", "element": "Space", "count": 4},
]
HIVES = []
