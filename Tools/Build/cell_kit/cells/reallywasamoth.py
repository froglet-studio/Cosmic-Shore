"""A computer as big as a room, in 1947, at a quarter to four in the afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "reallywasamoth"
SEED = 5149
NAME = "There Really Was a Moth"
DESCRIPTION = "It is fifty-one feet long and you can go inside it. That is how you mend it. It does sums. It has got thirteen thousand little switches, and they all go up and down by themselves, and it sounds like a room full of ladies knitting. At ten in the morning it was right. At a quarter to four it was wrong. They tried it with a different sum. They tried it with an easy one, and it said that two and two was very nearly four. So they turned it off, and they got a torch and a mirror on a stick, and they went in. It was in panel F, in number seventy. It had come in at the window, because they had left it open, because it is so hot in here. It only wanted to look at the lights. It had put its head in a switch, and then it was a one. They got it out with tweezers. Somebody got the sticky tape, and stuck it in the book, and wrote the time next to it, and put, first actual case of bug being found. They thought that it was the funniest thing that had ever happened. They were right. The book is in a museum, and it is still in there, and so is the tape. The core is all the paper that the sum was on, wound up in a ball. It is four miles long and it has got holes in it. The moth is on the front. It got the next one right."
ORIGIN = {
    "maker": "thirteen thousand switches, and somebody who had left the window open",
    "today": "if it was right in the morning and wrong in the afternoon then have a look inside",
    "needs": "the inside of an enormous old computer, tall racks of round relays in hundreds with little lamps, a long shaft with cogs turning along the floor, loops of punched paper tape running over rollers from one side to the other, thick bundles of wire, a chattering typewriter, an open window, a woman in uniform with tweezers and a man with a mirror on a stick, a big open log book with a square of tape on the page, a cold cup of coffee, and in the middle an enormous ball of wound punched paper tape with a great golden moth sitting on the front of it, its wings spread",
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



FL = -720.0


def tape(w):
    """It is four miles long, and it has got holes in it."""
    r = np.random.default_rng(3)
    w.part = "ball of paper tape"
    axes = [W.unit(np.array(v)) for v in ((0.15, 1.0, 0.25), (0.9, 0.5, 0.1), (-0.7, 0.75, 0.2))]
    def skin_(x, y, d):
        return W.BLUE
    coat(w, skin_, 1250, 478)
    for q, (ax, team) in enumerate(zip(axes, (JADE, W.BLUE, JADE))):
        s, v = W.tangent_pair(ax)
        for i, la in enumerate((-0.62, -0.36, -0.10, 0.16, 0.42, 0.68)):
            R = 492 + 11 * q; n = int(math.tau * R * math.cos(la) / 58)
            for k in range(n):
                g = math.tau * k / n; d = ax * math.sin(la) + (s * math.cos(g) + v * math.sin(g)) * math.cos(la)
                if (i + q) % 3 == 0:
                    continue
                w.plate(d * R, d, np.cross(ax, d), (64, 9, 54), team)
                if q == 2 or (i + q) % 3 == 2:
                    for h in (-1, 0, 1):
                        if r.random() < 0.55:
                            w.plate(d * (R + 7) + W.unit(np.cross(d, np.cross(ax, d))) * 18 * h, d, np.cross(ax, d), (9, 8, 11), RUBY)
    w.part = "end of the tape"
    pts = [spot(FACE, 0.55 + 0.30 * t, -0.30 - 0.5 * t, 515 + 260 * t * t)[0] - UP * 120 * t for t in np.linspace(0, 1, 11)]; w.rod(pts, 60, 9, 42, JADE, normal=lambda p: W.unit(p + UP * 200))


def moth(w):
    """It only wanted to look at the lights."""
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s); c = n * 560
    def P(x, y, z=0.0):
        return c + s * x + u * y + n * z
    w.part = "wing"
    for e in (-1, 1):
        for i in range(7):                                           # the big ones, in rows of scales
            for j in range(5):
                L = 60 + 44 * i; a = 0.62 - 0.235 * j - 0.02 * i; p = P(e * L * math.cos(a), 40 + L * math.sin(a), 26 - 0.10 * L); wd = 11 + L * 0.225
                w.plate(p, W.unit(n - s * e * 0.22), W.unit(s * e * math.cos(a) + u * math.sin(a)), (wd, 11, 42), (RUBY if i == 6 or i == 3 else GOLD))
        for i in range(5):
            for j in range(4):
                L = 60 + 42 * i; a = -0.62 - 0.27 * j; p = P(e * L * math.cos(a), 10 + L * math.sin(a), 16 - 0.10 * L); wd = 11 + L * 0.25
                w.plate(p, W.unit(n - s * e * 0.15), W.unit(s * e * math.cos(a) + u * math.sin(a)), (wd, 10, 40), RUBY if i in (2, 4) else GOLD)
        w.part = "eye on the wing"
        for x, y, R in ((206, 120, 34), (150, -128, 27)):
            w.ring(P(e * x, y, 26), n, R, 13, 12, 13, JADE); w.ring(P(e * x, y, 28), n, R * 0.42, 14, 10, 7, W.BLUE)
        w.part = "wing"
    w.part = "furry body"
    for j in range(9):
        w.ring(P(0, 74 - 26 * j, 34), u, (34, 42, 42, 36, 32, 29, 25, 20, 13)[j], 25, 14, 12, W.BLUE if j % 2 == 0 else GOLD)
    ball(w, P(0, 118, 38), 34, u, W.BLUE, 18, 11)
    for e in (-1, 1):
        w.ring(P(24 * e, 126, 62), n, 13, 16, 10, 8, RUBY); w.part = "feather on its head"
        pts = [P(e * (14 + 90 * t), 146 + 96 * t - 30 * t * t, 44) for t in np.linspace(0, 1, 7)]; w.rod(pts, 9, 9, 22, GOLD, normal=n)
        for k, p in enumerate(pts[1:]):
            for g in (-1, 1):
                w.plate(p + (u * 0.6 * g + s * e * 0.5) * 17, n, W.unit(u * g + s * e * 0.7), (7, 7, 30 - 3 * k), GOLD)
        w.part = "furry body"
    w.part = "sticky tape"
    for k in range(9):
        w.plate(P(-250 + 62 * k, -10 - 9 * k + 0.0, 74 if 2 < k < 6 else 34), n, s, (44, 8, 58), JADE) if k in (0, 1, 7, 8) else None


def inside(w):
    w.part = "rack"
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.72:
            continue
        win = k in (24, 25)
        for j in range(12):
            y = -640 + 102 * j; R = min(1040, math.sqrt(1112 ** 2 - (abs(y) + 51) ** 2) - 12); wd = math.tau * R / n
            if win and 5 <= j <= 8:
                w.part = "open window"; w.plate(on_(a, y, R + 6), o, UP, (wd * 0.8, 9, 88), JADE); continue
            w.part = "rack"; w.plate(on_(a, y, R), o, UP, (wd * 0.95, 14, 97), W.BLUE)
            if j in (0, 11):
                continue
            if k % 5 == 4:
                w.part = "bundle of wire"
                for e in (-1, 0, 1):
                    w.plate(on_(a, y, R - 26) + t * 28 * e, o, UP, (18, 18, 98), (RUBY, GOLD, JADE)[e + 1])
            elif (j + k) % 2 == 0:
                w.part = "switch that goes up and down"; w.ring(on_(a, y, R - 22), o, 34, 26, 13, 11, (GOLD, RUBY, JADE)[(3 * j + k) % 3]); w.plate(on_(a, y, R - 30), o, UP if (j * k) % 3 else t, (12, 18, 40), W.BLUE)
            else:
                w.part = "little lamp"
                for e in (-1, 1):
                    w.ring(on_(a, y + 18, R - 18) + t * 26 * e, o, 12, 15, 10, 7, (JADE, RUBY, JADE, GOLD)[(j + 2 * k + e) % 4])
                w.plate(on_(a, y - 24, R - 16), o, t, (16, 11, 84), JADE if (j + k) % 3 == 0 else W.BLUE)
    w.part = "floor"
    for r in range(60, 850, 92):
        m = max(5, int(math.tau * r / 104))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((r // 92) % 2)) / m; w.plate(on_(a, FL - 12, r), UP, on_(a, 0, 1), (98, 14, 87), W.BLUE)
    w.part = "long shaft with cogs"
    for e in (-1, 1):
        x = 590.0 * e; w.rod([np.array([x, FL + 74, -560.0]), np.array([x, FL + 74, 330.0])], 28, 28, 86, W.BLUE, normal=UP)
        for k in range(6):
            q = np.array([x, FL + 74, -500.0 + 150 * k]); w.ring(q, Z, 50, 24, 18, 15, RUBY if k % 2 else JADE)
            for g in range(10):
                h = math.tau * g / 10; d = X * math.cos(h) + UP * math.sin(h); w.plate(q + d * 66, Z, d, (16, 22, 17), RUBY if k % 2 else JADE)
    w.part = "paper tape running over rollers"
    for q, (y, z) in enumerate(((610, -300), (560, 120), (650, -600))):
        X0 = math.sqrt(max(1, 960 ** 2 - y ** 2 - z ** 2)); pts = [np.array([X0 * t, y - 60 * math.cos(t * math.pi * 1.5) * (0.4 if q else 1), float(z)]) for t in np.linspace(-1, 1, 34)]
        w.rod(pts, 84, 9, 58, (JADE, W.BLUE, JADE)[q], normal=UP)
        for k, p in enumerate(pts[1:-1]):
            for h in (-1, 0, 1):
                if (k * 5 + h * 3) % 4 < 2:
                    w.plate(p - UP * 10 + Z * 24 * h, UP, X, (11, 8, 13), RUBY)
        for t in (-0.5, 0.5):
            w.ring(np.array([X0 * t, y + 44.0, float(z)]), Z, 34, 100, 12, 11, GOLD)


def people(w):
    w.part = "woman with the tweezers"
    c = np.array([-500.0, FL, 440.0]); p, f, u, s = man(w, c, W.unit(X * 0.8 + Z * 0.3), JADE, 1.35, GOLD, ((0.9, 0.55), (0.2, -0.8)), JADE)
    w.part = "cap"
    w.ring(p(2, 440), UP, 58, 24, 14, 15, W.BLUE); w.ring(p(2, 462), UP, 50, 14, 40, 13, W.BLUE); w.plate(p(66, 432), UP, s, (34, 9, 84), RUBY)
    w.part = "tweezers"
    q = p(170, 400, -62)
    for e in (-1, 1):
        w.rod([q, q + f * 60 + s * 16 * e + u * 8, q + f * 122 + s * 4 * e + u * 18], 11, 11, 34, RUBY, normal=u)
    w.part = "man with a mirror on a stick"
    c = np.array([640.0, FL, 250.0]); p, f, u, s = man(w, c, W.unit(-X * 0.8 + Z * 0.5), RUBY, 1.2, GOLD, ((0.7, 0.9), (0.6, 0.6)), W.BLUE); q = p(110, 390, 0); w.rod([q, q + f * 60 + u * 170], 13, 13, 44, GOLD, normal=s); w.ring(q + f * 66 + u * 214, W.unit(f - u * 0.5), 44, 15, 16, 14, JADE)
    w.part = "log book"
    c = np.array([190.0, FL + 50, 720.0]); U = W.unit(UP + Z * 0.55)
    for e in (-1, 1):
        pan(w, c + X * 118 * e, W.unit(U - X * 0.12 * e), X, 226, 280, W.BLUE, 76, 14)
        for j in range(6):
            w.plate(c + X * 118 * e + U * 15 + W.unit(np.cross(X, U)) * (-100 + 40 * j), U, X, (7, 6, 150 - 30 * (j % 3)), GOLD if e < 0 else RUBY)
    q = c + X * 128 + U * 24 + np.cross(X, U) * 60; w.plate(q, U, X, (64, 6, 84), JADE)
    for e in (-1, 1):
        w.plate(q + U * 9 + X * 17 * e, U, W.unit(X * e + np.cross(X, U) * 0.5), (22, 7, 32), GOLD)
    w.part = "cold coffee"
    c = np.array([-90.0, FL, 780.0])
    for j in range(3):
        w.ring(c + UP * (14 + 26 * j), UP, 38 + 3 * j, 25, 11, 12, RUBY)
    w.ring(c + UP * 40 - X * 56, Z, 20, 11, 9, 9, RUBY); w.ring(c + UP * 62, UP, 20, 8, 28, 8, GOLD)
    w.part = "typewriter"
    c = np.array([-230.0, FL, 700.0]); w.plate(c + UP * 20, UP, X, (150, 34, 170), W.BLUE); w.rod([c + UP * 84 - Z * 40 - X * 110, c + UP * 84 - Z * 40 + X * 110], 40, 40, 54, W.BLUE, normal=Z); w.plate(c + UP * 150 - Z * 52, W.unit(Z + UP * 0.2), UP, (130, 8, 110), JADE)
    for i in range(3):
        for j in range(5):
            w.ring(c + UP * (48 - 5 * i) + Z * (10 + 24 * i) + X * (-56 + 28 * j), UP, 9, 13, 8, 6, RUBY)


def build(w):
    tape(w)
    moth(w)
    people(w)
    inside(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of paper tape", "end of the tape", "wing", "eye on the wing", "furry body", "feather on its head", "sticky tape", "rack", "open window", "bundle of wire", "switch that goes up and down", "little lamp", "floor", "long shaft with cogs", "paper tape running over rollers", "woman with the tweezers", "cap", "tweezers", "man with a mirror on a stick", "log book", "cold coffee", "typewriter")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Circuit", "cytoplasm": ("Midnight", "streams"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "MoonMoth", "element": "Time", "count": 3},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Silkmoth", "element": "Space", "count": 4},
]
HIVES = []
