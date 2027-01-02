"""A college in Cambridge, in the autumn of 1805."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bearatcollege"
SEED = 5204
NAME = "There Was Nothing in the Rules about a Bear"
DESCRIPTION = "He was seventeen, and he was a lord, and he wrote poems, and he had got a very large dog. The college said that he could not have the dog. It was in the rules. So he asked if he could see the rules, and he sat down, and he read all of them, which nobody had done since they were written. It said no dogs. It did not say anything about bears. So he went to a fair and he bought one. He kept it up in a tower, over his room, and he took it for a walk in the afternoon, round the court, on a chain, and he was very polite about it. The college had a meeting. They read all of the rules as well. Then they sent somebody to ask him what he was going to do with it, and he said that he thought it should sit for a fellowship. That is what he told his friends in a letter. He said that this answer did not make them happy. It did as well in the exam as some people had. Then he left, and so did the bear. They have fixed the rules now. It says no dogs, and no bears, and then it has got quite a long list. The core is the bear. Somebody has put a hat on it. It has written its name at the top, and it is thinking about the first question."
ORIGIN = {
    "maker": "somebody who read all of the rules",
    "today": "if it does not say that you can not then you can",
    "needs": "an old stone court going round with a great many windows and battlements on the top, a tower with a very big water bowl on the step of it, a fountain, smooth grass with a sign on it about not walking, rows of desks with one candle each, students in black gowns all writing with their heads down and one of them looking, five old professors in a row with a very long roll of paper, looking for it, a chain with nobody on the end, a clock, a large sad dog outside of the gate, pots of ink, a honey jar where a pot of ink should be, and in the middle an enormous brown bear in a flat square hat with a tassel, and small round glasses",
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


def bear(w):
    """It is thinking about the first question."""
    def skin_(x, y, d):
        return RUBY
    w.part = "bear"
    coat(w, skin_, 2400, 490)
    w.part = "snout"
    c = np.array([0.0, -185.0, 450.0]); D = np.array([190.0, 135.0, 200.0])
    def on(x, y, lift):
        o = np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))]); return c + o * (D + lift), W.unit(o / D)
    for o in W.fibonacci(330):
        p = c + o * D
        if o[2] > -0.1 and np.linalg.norm(p) > 515:
            w.plate(p, W.unit(o / D), W.unit(np.cross(o, X + UP * 0.2)), (37, 14, 37), GOLD)
    for i, m in enumerate((5, 4, 2)):
        for k in range(m):
            p, n_ = on(0.17 * (k - (m - 1) / 2), 0.50 - 0.20 * i, 20); w.plate(p, n_, X, (32, 26, 31), JADE)
    for e in (-1, 1):
        for k in range(6):
            g = (k + 0.5) / 6; p, n_ = on(0.62 * e * g, -0.22 - 0.24 * math.sin(math.pi * g * 0.85), 18); w.plate(p, n_, X + UP * e * (-0.8 + 1.5 * g), (14, 20, 25), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        c = np.array([470.0 * e, 350.0, 60.0])
        for R, t, m in ((132, RUBY, 19), (82, GOLD, 12)):
            w.ring(c, W.unit(Z + X * 0.25 * e), R, 40, 44, m, t)
        w.plate(c, W.unit(Z + X * 0.25 * e), UP, (84, 24, 84), GOLD)
    w.part = "small round glasses"
    for e in (-1, 1):
        c, n = spot(FACE, 0.30 * e, 0.17, 566); w.ring(c, n, 92, 20, 18, 20, GOLD); p, n = spot(FACE, 0.28 * e, 0.17, 522)
        for q, (R, t) in enumerate(((26, W.BLUE),)):
            w.ring(p, n, 44, 26, 34, 11, W.BLUE)
        w.plate(p + n * 8, n, UP + X * 0.4, (42, 26, 42), JADE)
        w.rod([spot(FACE, x * e, 0.18, 566)[0] for x in (0.50, 0.66, 0.80, 0.92)], 13, 15, 72, GOLD, normal=UP)
    w.rod([spot(FACE, x, 0.19 + 0.05 * (1 - (x / 0.13) ** 2), 566)[0] for x in np.linspace(-0.13, 0.13, 5)], 14, 16, 30, GOLD, normal=Z)
    w.part = "square hat"
    for j in range(2):
        for k in range(30):
            a = math.tau * k / 30; w.plate(on_(a, 408 + 62 * j, 330), on_(a, 0, 1), UP, (66, 16, 59), JADE)
    q_ = 0.62
    ax, bx = np.array([math.cos(q_), 0.0, math.sin(q_)]), np.array([-math.sin(q_), 0.0, math.cos(q_)])
    for i in range(10):
        for j in range(10):
            w.plate(np.array([0.0, 516.0, 0.0]) + ax * 86 * (i - 4.5) + bx * 86 * (j - 4.5), UP, ax, (83, 20, 83), JADE)
    w.part = "tassel"
    c = np.array([0.0, 542.0, 0.0]); ball(w, c + UP * 6, 26, UP, GOLD, 17, 9); e_ = ax * 420 - bx * 0 + np.array([0, 542.0, 0]); e_ = -bx * -400 + ax * 150 + UP * 542
    w.rod([c + UP * 10 + (e_ - c) * t for t in np.linspace(0.06, 1, 9)], 14, 14, 46, GOLD, normal=UP); g = e_ + (e_ - c) * 0.09; w.rod([g, g - UP * 60], 14, 14, 44, GOLD, normal=X)
    for i in range(8):
        h = math.tau * i / 8; w.rod([g - UP * 62 + on_(h, 0, 9), g - UP * 118 + on_(h, 0, 19), g - UP * 190 + on_(h, 0, 25)], 10, 10, 58, GOLD, normal=X)


def student(w, a, R, t, look):
    c = on_(a, FL, R); f = -on_(a, 0, 1); s = np.cross(UP, f)
    w.part = "desk with a candle"; w.plate(c + f * 78 + UP * 102, W.unit(UP - f * 0.15), s, (72, 11, 124), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * 78 + UP * 50 + s * 54 * e, s, UP, (56, 9, 88), W.BLUE)
    w.plate(c + f * 72 + UP * 111, W.unit(UP - f * 0.15), f, (36, 5, 48), GOLD); q = c + f * 98 + UP * 110 + s * 46; w.rod([q, q + UP * 30], 10, 10, 26, W.BLUE, normal=f); w.plate(q + UP * 44, f, UP, (9, 9, 20), GOLD)
    w.part = "student in a gown"
    for j in range(4):
        w.ring(c + UP * (24 + 38 * j), UP, (58, 54, 48, 38)[j], 36, 16, (11, 11, 10, 8)[j], t)
    h = c + UP * 188 + f * (0 if look else 24); ball(w, h, 29, UP, GOLD, 18, 10); w.plate(h + UP * 37, UP, W.unit(f + s), (72, 8, 72), JADE)


def court(w):
    n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); tower = k in (18, 19, 20, 28, 29, 30, 23, 24, 25)
        if math.sin(a) > 0.74:
            continue
        for j in range(12 if tower else 9):
            y = -650 + 92 * j; R = min(1030, math.sqrt(1125 ** 2 - (abs(y) + 48) ** 2) - 14) - (0 if not tower else 0)
            if k % 2 == 0 and j % 3 == 1 and j < 9:
                w.part = "college window"; t = np.cross(UP, o); b = on_(a, y, R - 8)
                w.rod([b + t * 62 * e_ + UP * v for e_, v in ((-1, -40), (-1, 60), (-0.6, 122), (0, 150), (0.6, 122), (1, 60), (1, -40))], 18, 20, 46, GOLD, normal=o); w.rod([b - UP * 40, b + UP * 130], 10, 10, 56, GOLD, normal=o)
                continue
            if k % 2 == 0 and j % 3 == 2 and j < 9:
                continue
            w.part = "stone wall"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.96, 14, 88), W.BLUE)
        top = -650 + 92 * (12 if tower else 9); R = min(1030, math.sqrt(1125 ** 2 - (abs(top) + 60) ** 2) - 20); w.part = "battlement"
        for e in (-1, 1):
            w.plate(on_(a + e * math.pi / n * 0.52, top - 4, R), o, UP, (54, 20, 62), JADE if tower else W.BLUE)
    w.part = "grass that you may not walk on"
    for R in range(80, 850, 82):
        m = int(math.tau * R / 96)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 82) % 2)) / m
            if math.hypot(R + 40, FL - 20) < 1118:
                w.plate(on_(a, FL - 13, R), UP, on_(a, 0, 1), (90, 13, 77), JADE if R < 420 and (k + R // 82) % 2 else W.BLUE)
    for q in range(21):
        a = 0.95 - q * (math.pi + 1.9) / 20
        student(w, a, 800 if q % 2 else 650, (RUBY, JADE, W.BLUE)[q % 3], q == 4)
    w.part = "professor looking for it"
    for q in range(5):
        a = 1.05 - 0.0 * q; p, f, u, s = man(w, np.array([-330.0 - 74 * q, FL, 730.0 - 60 * q]), W.unit(Z + X * 0.7), (JADE, RUBY)[q % 2], 0.80, GOLD, ((0.45, 1.0), (0.45, 1.0)), W.BLUE); w.rod([p(-34, 268, 44), p(0, 258, 52), p(34, 268, 44)], 26, 14, 24, W.BLUE, normal=f)
    w.part = "very long roll of paper"
    pts = [np.array([-270.0 - 78 * q, FL + 176 - 18 * math.sin(1.7 * q), 830.0 - 62 * q]) for q in range(6)]; w.rod(pts, 74, 6, 70, W.BLUE, normal=W.unit(Z + X * 0.7))
    for q in range(5):
        for j in range(3):
            c = (pts[q] + pts[q + 1]) / 2 + UP * (22 - 20 * j) + W.unit(Z + X * 0.7) * 7; w.plate(c, W.unit(Z + X * 0.7), pts[q + 1] - pts[q], (6, 5, 56 - 12 * j), RUBY)
    w.part = "large sad dog"
    c = np.array([430.0, FL, 740.0]); f = W.unit(Z - X * 0.6); s = np.cross(UP, f)
    for j in range(4):
        w.ring(c + UP * (26 + 40 * j) + f * 12 * j, UP, 62 - 9 * j, 38, 18, 11, W.BLUE if j % 2 else GOLD)
    h = c + UP * 208 + f * 56; ball(w, h, 45, UP, GOLD, 26, 13); w.rod([h + f * 40 - UP * 12, h + f * 88 - UP * 24], 38, 32, 30, W.BLUE, normal=UP); w.plate(h + f * 108 - UP * 14, f, s, (17, 14, 24), RUBY)
    for e in (-1, 1):
        w.rod([h + s * 46 * e + UP * 16, h + s * 62 * e - UP * 24, h + s * 58 * e - UP * 72], 13, 30, 40, RUBY, normal=s); w.plate(h + f * 45 + s * 18 * e + UP * 14, f, UP, (10, 8, 13), RUBY)


def build(w):
    bear(w)
    court(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bear", "snout", "ear", "small round glasses", "square hat", "tassel", "stone wall", "college window", "battlement", "grass that you may not walk on", "student in a gown", "desk with a candle", "professor looking for it", "very long roll of paper", "large sad dog")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Heisnothim", "cytoplasm": ("Hibernation", "even"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
