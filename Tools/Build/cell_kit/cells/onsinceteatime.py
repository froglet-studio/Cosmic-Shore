"""A fire station in a small town, with a light bulb that has been on since 1901."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onsinceteatime"
SEED = 5144
NAME = "Nobody Knows Where the Switch Is"
DESCRIPTION = "It was only put up so that they could see the horses. It is a small bulb, and a man blew it by mouth, and he did not write down what he had done. It has been on ever since. There are no horses now. They have had eleven chiefs and nine fire engines, and the bulb has seen all of them come in and all of them go out. It used to be as bright as a room. Now it is about as bright as a child who has been told to go to sleep. In 1937 it went out for a week, when they did the roof, and nobody likes to talk about it. There is a birthday party every ten years. People come on a coach. They sing to it, and then they all stand about, very quietly, in case it was that. Everybody walks a bit softly underneath it. If the bell goes then they slide down the pole on their toes. There is a new man, and on Monday he asked what this switch was for. They have put a chair in front of it now, and somebody sits on it. The factory that made it shut in 1914. They made very good bulbs. That was the trouble. The core is the bulb. The dog looks at it at night. She thinks that it is a very small moon, and that they have done well to catch it."
ORIGIN = {
    "maker": "one man with good lungs, who did not write it down",
    "today": "if you make something that never goes wrong then you go out of business",
    "needs": "a tall old brick engine house with two huge fire engines with ladders and big wheels nose out on either side, brass poles coming down through holes in the ceiling with a man sliding down one on tiptoe, rows of hooks with helmets and coats and boots under them, hoses coiled on the wall, a bell, a birthday cake with a great many candles, bunting, a spotted dog looking up, a man on a chair guarding a switch, and in the middle an enormous old glass light bulb hanging by its brass cap, with a loop of glowing wire inside",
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


def bulb(w):
    """About as bright as a child who has been told to go to sleep."""
    w.part = "glass"
    def skin_(x, y, d):
        if -0.62 < x + 0.25 * y < -0.52 and -0.15 < y < 0.55:
            return W.BLUE
        return JADE
    coat(w, skin_, 1500, 488)
    w.part = "glowing wire"
    wire = [(-0.30, 0.62), (-0.33, 0.35), (-0.36, 0.05), (-0.30, -0.22), (-0.17, -0.33), (-0.05, -0.22), (-0.03, 0.0), (-0.10, 0.17), (0.0, 0.27), (0.10, 0.17), (0.03, 0.0), (0.05, -0.22), (0.17, -0.33), (0.30, -0.22), (0.36, 0.05), (0.33, 0.35), (0.30, 0.62)]
    tt = np.linspace(0, len(wire) - 1, 52)
    pts = [spot(FACE, float(np.interp(t, range(len(wire)), [p[0] for p in wire])), float(np.interp(t, range(len(wire)), [p[1] for p in wire])), 520)[0] for t in tt]
    w.rod(pts, 40, 30, 38, GOLD, normal=lambda p: W.unit(p))
    w.rod([W.unit(p) * 548 for p in pts], 13, 18, 38, RUBY, normal=lambda p: W.unit(p))
    w.part = "where it was blown"
    for j in range(4):
        w.ring(-UP * (508 + 22 * j), UP, 46 - 11 * j, 21, 16, 11 - j, JADE)
    w.part = "brass cap"
    for j in range(9):
        r = 210 - 7 * j if j else 236; w.ring(UP * (474 + 40 * j), UP, r - 14 * (j % 2), 38, 22, int(math.tau * r / 62), GOLD if j % 2 == 0 else RUBY)
    w.ring(UP * 842, UP, 100, 34, 60, 14, W.BLUE)
    w.rod([UP * 880, UP * 1090], 30, 30, 50, RUBY, normal=Z)
    w.part = "bit of light"
    for k in range(20):
        g = math.tau * (k + 0.5) / 20; d = X * math.cos(g) + UP * math.sin(g)
        if d[1] < 0.72:
            for j in range(2):
                w.plate(d * (585 + 86 * j) - Z * 40, Z, d, (17 - 5 * j, 11, 58 - 14 * j), GOLD)


def engine(w, x):
    """It has seen nine of them come in."""
    e = np.sign(x); f = W.unit(Z - X * 0.18 * e); s = np.cross(UP, f); c = np.array([float(x), FL, -60.0])
    def p(a, b, z):
        return c + f * a + UP * b + s * z
    red = RUBY if e < 0 else GOLD; trim = GOLD if e < 0 else RUBY
    w.part = "fire engine"
    pan(w, p(250, 240, 0), f, UP, 250, 270, red); pan(w, p(-40, 380, 0), UP, f, 560, 270, red, 80)
    for z in (-1, 1):
        pan(w, p(-40, 250, 142 * z), s * z, f, 560, 220, lambda i, j: trim if j == 1 and i % 2 else red, 76)
    w.part = "windscreen"
    pan(w, p(264, 318, 0), f, UP, 90, 220, JADE, 70, 12)
    w.part = "grille"
    for j in range(5):
        w.plate(p(268, 150 + 24 * j, 0), f, s, (12, 14, 130), W.BLUE)
    w.part = "headlamp"
    for z in (-1, 1):
        w.ring(p(272, 190, 100 * z), f, 32, 24, 14, 12, trim); w.ring(p(276, 190, 100 * z), f, 15, 18, 13, 7, JADE)
    w.plate(p(284, 104, 0), f, s, (30, 24, 300), trim)
    w.part = "engine wheel"
    for a in (160, -210):
        for z in (-1, 1):
            q = p(a, 82, 166 * z); w.ring(q, s, 72, 44, 24, 18, W.BLUE); w.ring(q, s, 40, 34, 16, 11, trim)
            for k in range(6):
                g = math.tau * k / 6; w.plate(q + (f * math.cos(g) + UP * math.sin(g)) * 20, s, f * math.cos(g) + UP * math.sin(g), (10, 22, 26), trim)
    w.part = "ladder"
    for z in (-1, 1):
        w.rod([p(-300, 420, 46 * z), p(330, 470, 46 * z)], 18, 24, 80, W.BLUE, normal=UP)
    for k in range(13):
        w.plate(p(-270 + 48 * k, 422 + 4 * k, 0), UP, s, (13, 13, 78), W.BLUE)
    w.part = "bell"
    q = p(200, 420, -96)
    for j in range(3):
        w.ring(q + UP * 22 * j, UP, 40 - 11 * j, 21, 12, 11 - 2 * j, GOLD if red != GOLD else JADE)


def station(w):
    w.part = "brick"
    r = np.random.default_rng(1)
    for j in range(17):
        y = -650 + 82 * j; R = min(1050, math.sqrt(1112 ** 2 - (abs(y) + 41) ** 2) - 10); n = int(math.tau * R / 132)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) < 0.72:
                w.plate(on_(a, y, R), on_(a, 0, 1), UP, (123, 16, 75), W.BLUE if r.random() > 0.05 else RUBY)
    w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            if i * i + j * j < 70:
                w.plate(np.array([96.0 * i, FL - 10, 96.0 * j]), UP, X, (91, 14, 91), JADE if (i in (-4, 4) and j > -5) else W.BLUE)
    w.part = "pole"
    for x, z in ((-560, -640), (560, -640), (0, -800)):
        w.rod([np.array([float(x), FL, float(z)]), np.array([float(x), 640.0, float(z)])], 30, 30, 92, GOLD, normal=Z); w.ring(np.array([float(x), 600.0, float(z)]), UP, 84, 22, 34, 17, JADE)
    w.part = "helmet on a hook"
    for k in range(26):
        a = math.tau * (k + 0.5) / 26
        if math.sin(a) > 0.68:
            continue
        o = on_(a, 0, 1); c = on_(a, 330, 972); tm = (GOLD, RUBY, GOLD, JADE)[k % 4]
        w.ring(c, UP, 60, 13, 28, 14, tm); w.ring(c + UP * 26, UP, 42, 34, 14, 11, tm); w.plate(c + UP * 46, UP, o, (52, 12, 52), tm); w.plate(c - o * 48 + UP * 34, W.unit(-o + UP * 0.2), UP, (30, 9, 40), RUBY if tm != RUBY else GOLD)
        t = on_(a + math.pi / 2, 0, 1); tm = (RUBY, W.BLUE, JADE)[k % 3]                     # and the coat under it
        for j in range(4):
            for e in (-1, 1):
                w.plate(c - UP * (76 + 46 * j) + t * 27 * e, o, UP, (48 + 3 * j, 28, 43), tm)
        w.plate(c - UP * 196 - o * 18, o, t, (13, 9, 100), GOLD if tm != GOLD else JADE)
        for e in (-1, 1):
            w.rod([c - UP * 62 + t * 58 * e, c - UP * 200 + t * 76 * e], 24, 24, 46, tm, normal=o)
    w.part = "hose"
    for a in (-0.40, math.pi + 0.40, -1.15, math.pi + 1.15):
        o = on_(a, 0, 1); c = on_(a, -200, 968)
        for R, tm in ((96, JADE), (70, W.BLUE), (44, JADE)):
            w.ring(c, o, R, 28, 23, int(math.tau * R / 34), tm)
        w.rod([c - UP * 96, c - UP * 190 - o * 20], 24, 24, 34, GOLD, normal=o, taper=lambda t: 1.2 - 0.5 * t)
    w.part = "bunting"
    for q in range(4):
        z = -760 + 330 * q; R = math.sqrt(1000 ** 2 - z * z)
        for k in range(15):
            t = (k + 0.5) / 15 * 2 - 1; y = 690 + 110 * t * t
            p = np.array([t * min(R, 640), y, float(z)])
            if abs(p[0]) > 250 or True:
                w.plate(p, Z, UP, (44, 8, 56), (RUBY, JADE, GOLD)[(k + q) % 3])


def everybody(w):
    w.part = "man on tiptoe"
    c = np.array([-560.0, 60.0, -596.0]); p, f, u, s = man(w, c, -Z, RUBY, 1.3, W.BLUE, ((0.5, 0.7), (0.5, 0.5)), W.BLUE)
    w.part = "cake"
    c = np.array([-260.0, FL, 640.0])
    for j, (R, h, t) in enumerate(((118, 40, W.BLUE), (118, 86, RUBY), (84, 134, W.BLUE), (84, 176, RUBY))):
        w.ring(c + UP * h, UP, R, 42, 18, int(math.tau * R / 40), t)
    w.ring(c + UP * 110, UP, 96, 12, 40, 18, W.BLUE); w.ring(c + UP * 200, UP, 50, 12, 64, 12, W.BLUE)
    w.part = "candle"
    for R, h, n in ((102, 118, 15), (62, 208, 9)):
        for k in range(n):
            q = c + on_(math.tau * k / n, h, R); w.plate(q + UP * 22, Z, UP, (9, 9, 40), JADE); w.plate(q + UP * 54, Z, UP, (13, 9, 20), GOLD)
    w.part = "dog who thinks that it is a moon"
    c = np.array([230.0, FL, 640.0]); f = W.unit(-Z * 0.5 - X * 0.8); s = np.cross(UP, f)
    w.rod([c - f * 30 + UP * 26, c + UP * 96 + f * 8, c + UP * 160 + f * 26], 92, 78, 42, W.BLUE, normal=f, taper=lambda t: 1.2 - 0.45 * t); ball(w, c + UP * 214 + f * 36, 44, UP, W.BLUE, 22, 12); w.rod([c + UP * 226 + f * 68, c + UP * 246 + f * 116], 40, 34, 28, W.BLUE, normal=UP, taper=lambda t: 1.1 - 0.3 * t); w.plate(c + UP * 256 + f * 130, f, UP, (18, 13, 16), RUBY)
    for e in (-1, 1):
        w.rod([c + UP * 240 + s * 40 * e + f * 20, c + UP * 190 + s * 56 * e + f * 6], 30, 14, 34, RUBY, normal=s); w.plate(c + UP * 236 + s * 24 * e + f * 74, f, UP, (12, 10, 14), GOLD)
        w.rod([c + UP * 100 + f * 44 + s * 24 * e, c + UP * 10 + f * 66 + s * 24 * e], 24, 24, 36, W.BLUE, normal=f)
    for k in range(9):
        g = 2.4 * k; q = c + UP * (50 + 13 * k) + (f * math.cos(g) + s * math.sin(g)) * (58 - 2.6 * k); w.plate(q, f * math.cos(g) + s * math.sin(g), UP, (22, 11, 22), RUBY)
    w.rod([c - f * 60 + UP * 12, c - f * 110 + UP * 30, c - f * 140 + UP * 80], 17, 17, 34, RUBY, normal=s)
    w.part = "man who is sitting in front of the switch"
    c = np.array([-430.0, FL, 420.0]); f = W.unit(X * 0.6 + Z * 0.7); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + UP * 120 + s * 32 * e, c + UP * 124 + s * 34 * e + f * 100, c + UP * 14 + s * 34 * e + f * 108], 46, 44, 46, W.BLUE, normal=lambda p: UP + f * 0.4)
    for j in range(4):
        for e in (-1, 1):
            w.plate(c + UP * (150 + 38 * j) + s * 32 * e + f * 14, f, UP, (58, 60, 35), JADE)
    ball(w, c + UP * 340 + f * 10, 48, UP, W.BLUE, 24, 13); w.ring(c + UP * 372 + f * 10, UP, 60, 16, 22, 15, GOLD); w.ring(c + UP * 392 + f * 10, UP, 40, 28, 16, 11, GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 346 + s * 17 * e + f * 58, f, s, (9, 9, 18), RUBY); w.rod([c + UP * 280 + s * 74 * e, c + UP * 210 + s * 84 * e + f * 30, c + UP * 200 + s * 10 * e + f * 66], 32, 32, 38, JADE, normal=UP)
    w.part = "chair"
    w.plate(c + UP * 88, UP, f, (150, 20, 140), GOLD); pan(w, c + UP * 200 - f * 70, f, UP, 200, 150, GOLD, 60, 14)
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([c + UP * 74 + s * 62 * e + f * 58 * g, c + s * 62 * e + f * 58 * g], 18, 18, 40, GOLD, normal=f)
    w.part = "switch"
    q = c - f * 130 + UP * 470; w.plate(q, f, UP, (76, 16, 104), RUBY); w.plate(q + f * 20 + UP * 14, W.unit(f + UP * 0.5), UP, (22, 26, 36), GOLD); w.rod([q - UP * 56, np.array([q[0], FL, q[2]])], 13, 13, 60, W.BLUE, normal=f)


def build(w):
    bulb(w)
    everybody(w)
    engine(w, -690)
    engine(w, 690)
    station(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glass", "glowing wire", "where it was blown", "brass cap", "bit of light", "fire engine", "windscreen", "grille", "headlamp", "engine wheel", "ladder", "bell", "brick", "floor", "pole", "helmet on a hook", "hose", "bunting", "man on tiptoe", "cake", "candle", "dog who thinks that it is a moon", "man who is sitting in front of the switch", "chair", "switch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Streetparty", "cytoplasm": ("Ash", "layers"), "sky": "Hamlet"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Firefly", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "StalkEyedFly", "element": "Space", "count": 4},
]
HIVES = []
