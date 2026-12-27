"""The sea ice off Alaska, in the dark, on the last day of January 1925."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "mostlytogo"
SEED = 5250
NAME = "It Was Mostly Togo"
DESCRIPTION = "There were a lot of ill children in a town called Nome, and the medicine was six hundred and seventy miles away, and it was fifty below. The aeroplanes could not fly in that. So twenty men with sledges stood along the way in the snow, and the medicine went from one to the next to the next, wrapped up in a fur. Most of them did about thirty miles. Togo did ninety one, and he had run a hundred and seventy just to get to where it started. He was twelve, which is old for a dog. He was not very big. When he was a puppy they had given him away to be a pet, and he had jumped out through a window and run home. He took them straight over the sea, because it was shorter, at night, with the ice cracking, and he did it by listening. Then somebody else had it, and then somebody else, and the dog who came into the town with it at the very end was called Balto. So it is Balto who has got the statue. The children got better. Somebody asked the man who drove the sledge which of them it was who had really done it. The core is Togo. He has heard something, over there, and he has decided to go round."
ORIGIN = {
    "maker": "a small dog with very good ears",
    "today": "if the ice is making a noise then listen to it",
    "needs": "a big dog in the middle with his ears up, one of them listening to something else, and blue eyes and a dark mask, a team of twelve dogs in pairs going over the ice and round behind him on a long line, a sledge with a man at the back and a box on it wrapped up in fur, ice in big flat pieces with black water in the cracks, green curtains of light hanging down out of the sky, snow blowing past sideways, a row of little huts all the way round the edge with a lamp in each and somebody waiting at the door with their own dogs, a doctor with a bed and a child in it, and a dog on a stone block on the other side with a wreath round his neck and people having their photograph taken with him",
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


def dog(w, c, f, k, team, harness=None, up=UP, gait=0.0, part="dog in the team"):
    """a dog who is going somewhere"""
    p, f, u, s = loose(c, up, f); w.part = part
    for i in range(4):
        w.plate(p((-48 + 32 * i) * k, (82 + 3 * i) * k, 0), f, u, (46 * k, 30 * k, (48 + 4 * i) * k), team)
    for a in (-1, 1):
        for b in (-1, 1):
            g = 0.75 * math.sin(gait + (1.6 if a * b > 0 else 0)); w.plate(p((44 * a + 18 * g) * k, 34 * k, 17 * b * k), s, W.unit(u - f * g), (15 * k, 14 * k, 66 * k), team)
    w.plate(p(66 * k, 116 * k, 0), s, W.unit(f + u), (34 * k, 30 * k, 50 * k), team)
    ball(w, p(92 * k, 142 * k), 27 * k, u, team, 19 * k, 9 * k); w.plate(p(122 * k, 134 * k, 0), u, f, (20 * k, 18 * k, 34 * k), W.BLUE); w.plate(p(142 * k, 138 * k, 0), u, f, (11 * k, 11 * k, 10 * k), RUBY if team != RUBY else GOLD)
    for e in (-1, 1):
        w.plate(p(86 * k, 176 * k, 15 * e * k), f, W.unit(u + s * 0.2 * e), (17 * k, 9 * k, 30 * k), team)
    for i in range(4):
        g = 0.5 + 0.75 * i; w.plate(p((-74 - 22 * math.sin(g)) * k, (112 + 26 * i - 4.2 * i * i) * k, 0), s, W.unit(u * math.cos(g - 0.4) - f * math.sin(g - 0.4)), (22 * k, 20 * k, 27 * k), team)
    if harness is not None:
        for x in (-22, 34):
            w.plate(p(x * k, 88 * k, 0), f, u, (56 * k, 9 * k, 66 * k), harness)
    return p


def togo(w):
    def fur(x, y, d):
        if d[2] < 0.05:
            return RUBY if y > -0.5 else W.BLUE
        if any(math.hypot(x - 0.40 * e, y - 0.20) < 0.20 for e in (-1, 1)):
            return None
        mask = abs(x) < 0.13 and y > 0.0 or y > 0.33 + 0.10 * math.cos(3.2 * x) or abs(x) > 0.80 and y > -0.35
        return RUBY if mask else W.BLUE
    w.part = "Togo"; coat(w, fur, 1150, 492, size=(50, 15, 66), along=lambda d: d * d[1] - UP + 1e-3 * X)
    for e in (-1, 1):
        w.part = "blue eye"
        for i in range(13):
            g = math.tau * i / 13; q, n = spot(Z, 0.40 * e + 0.185 * math.cos(g), 0.20 + 0.155 * math.sin(g) + 0.05 * e * math.cos(g), 514); q2, _ = spot(Z, 0.40 * e + 0.185 * math.cos(g + 0.1), 0.20 + 0.155 * math.sin(g + 0.1) + 0.05 * e * math.cos(g + 0.1), 514); w.plate(q, n, W.unit(q2 - q), (22, 18, 40), RUBY)
        for i in range(8):
            g = math.tau * i / 8; q, n = spot(Z, 0.41 * e + 0.085 * math.cos(g), 0.20 + 0.085 * math.sin(g), 524); w.plate(q, n, W.unit(-X * math.sin(g) + UP * math.cos(g)), (46, 14, 34), JADE)
        q, n = spot(Z, 0.41 * e, 0.20, 532); w.plate(q, n, UP, (30, 14, 30), RUBY)
        w.part = "brow"
        for i in range(3):
            q, n = spot(Z, (0.28 + 0.10 * i) * e, 0.50 - 0.02 * i * i, 518); w.plate(q, n, W.unit(X * e + UP * (0.3 - 0.3 * i)), (32, 16, 46), GOLD)
        w.part = "ear"; b = np.array([255.0 * e, 385, 150]); a = W.unit(np.array([0.10 * e, 1.0, 0.05])) if e > 0 else W.unit(np.array([0.80 * e, 0.66, 0.0])); f = W.unit(np.array([0.10 * e, 0, 1.0]) - a * float(np.array([0.10 * e, 0, 1.0]) @ a)); s = np.cross(a, f)
        for i in range(7):
            wd = 330 * (1 - i / 7.3) ** 0.85; x = 20 + 54 * i
            for h in (-1, 1):
                w.plate(b + a * x + s * h * wd * 0.37 - f * 12, W.unit(f + s * h * 0.25), a, (wd * 0.27, 26, 52), RUBY)
            if i < 6:
                w.plate(b + a * x + f * 4, f, a, (wd * 0.42, 12, 50), GOLD)
    w.part = "nose"
    for j in range(5):
        for e in (-1, 1):
            q = np.array([44.0 * e * (1 - 0.08 * j), 30 - 26 * j, 520 + 32 * j]); w.plate(q, W.unit(np.array([0.5 * e, 1, 0.3])), Z, (84 - 6 * j, 18, 62), GOLD)
            w.plate(q + np.array([40.0 * e, -62, 0]), W.unit(np.array([1.0 * e, 0.1, 0.1])), Z, (88 - 10 * j, 18, 62), GOLD)
    for i, (wd, y) in enumerate(((96, -46), (128, -76), (76, -106))):
        w.plate(np.array([0.0, y, 692 - 4 * i]), Z, X, (28, 40, wd), RUBY)
    for e in (-1, 1):
        w.rod([np.array([0.0, -122, 684]), np.array([40.0 * e, -156, 672]), np.array([92.0 * e, -142, 640])], 13, 13, 42, RUBY, normal=Z)
    for i in range(3):
        w.plate(np.array([18.0, -180 - 36 * i, 668 + 6 * i]), W.unit(Z + UP * 0.3), UP, (62 - 8 * i, 12, 34), GOLD)


def trail(t):
    """where the team runs: from the front, round the left, to the sledge at the back on the right"""
    a = 1.22 - 2.35 * t; return on_(a, FL + 14, 760 - 30 * math.sin(3 * t)), a


def team(w):
    P = []
    for i in range(6):
        t = 0.03 + 0.125 * i; c, a = trail(t); f = W.unit(trail(t - 0.02)[0] - c); s = np.cross(UP, f); P.append(c + UP * 68)
        for e in (-1, 1):
            dog(w, c + s * 52 * e, f, 0.88, (GOLD, JADE, RUBY)[(i + (e > 0)) % 3], RUBY if (i + (e > 0)) % 3 else JADE, gait=1.3 * i + e)
    c, a = trail(0.83); P.append(c + UP * 50); w.part = "long line"
    for u_, v in zip(P, P[1:]):
        w.rod([u_, v], 9, 9, 46, GOLD, normal=UP)
    f = W.unit(trail(0.81)[0] - c); s = np.cross(UP, f); w.part = "sledge"
    for e in (-1, 1):
        w.rod([c + s * 48 * e - f * 150 + UP * 6, c + s * 48 * e + f * 110 + UP * 6, c + s * 48 * e + f * 160 + UP * 52], 14, 14, 54, GOLD, normal=s)
        w.rod([c + s * 48 * e - f * 110 + UP * 16, c + s * 46 * e - f * 140 + UP * 160], 12, 12, 48, GOLD, normal=s)
    for i in range(6):
        w.plate(c + f * (-100 + 38 * i) + UP * 46, UP, s, (28, 12, 104), GOLD)
    w.plate(c - f * 141 + UP * 164, UP, s, (14, 14, 108), GOLD); w.part = "box wrapped up in fur"
    for j in range(2):
        for x in range(3):
            w.plate(c + f * (-44 + 46 * x) + UP * (78 + 42 * j), W.unit(UP + f * 0.1), s, (43, 38, 84), RUBY)
    w.ring(c + f * 2 + UP * 98, f, 62, 16, 9, 11, JADE); w.part = "man at the back"
    man(w, c - f * 176 + UP * 4, f, JADE, 0.92, GOLD, ((0.7, -0.35), (0.7, -0.35)), GOLD)


def shore(w):
    r = np.random.default_rng(1925); w.part = "ice"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 98.0 * i + 46 * (j % 2), 92.0 * j
            if x * x + z * z < 880 ** 2 and (i * 3 + j * 5) % 9:
                w.plate(np.array([x, FL - 14 + r.uniform(-7, 7), z]), W.unit(np.array([r.uniform(-0.05, 0.05), 1, r.uniform(-0.05, 0.05)])), on_(r.uniform(-0.12, 0.12), 0, 1), (84 + r.uniform(-16, 6), 20, 78 + r.uniform(-14, 8)), W.BLUE)
    w.part = "ice standing on end"
    for i in range(26):
        a = math.tau * i / 26 + r.uniform(-0.05, 0.05); R = r.uniform(560, 860); q = on_(a, FL + 44, R)
        if math.sin(a) > 0.75 or abs(R - 755) < 90 and -1.3 < math.atan2(math.sin(a), math.cos(a)) < 1.3:
            continue
        w.plate(q, on_(a + r.uniform(-0.6, 0.6), 0.2, 1), W.unit(UP + on_(a, 0, r.uniform(-0.6, 0.6))), (r.uniform(40, 84), 18, r.uniform(60, 120)), W.BLUE)
    for i in range(11):
        a = 1.02 - 5.10 * i / 10; o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, FL - 6, 905)
        if i in (4,):
            continue
        w.part = "hut"
        for e in (-1, 1):
            for j in range(4):
                w.plate(c + s * 78 * e + UP * (20 + 38 * j) - o * 26, o, s, (34, 26, 62), GOLD if (i + j) % 2 else RUBY)
                w.plate(c + s * 104 * e + UP * (20 + 38 * j) + o * 22, s, o, (34, 14, 84), GOLD)
            w.plate(c + s * 58 * e + UP * 196, W.unit(UP + s * 0.62 * e), o, (142, 20, 150), W.BLUE)
        w.plate(c + UP * 178 - o * 24, o, s, (42, 24, 96), GOLD); w.part = "lamp"; w.plate(c + s * 78 + UP * 108 - o * 46, o, UP, (40, 12, 40), JADE)
        w.part = "somebody waiting at the door"; man(w, c - o * 58 - s * 4, W.unit(-o + s * 0.5), (JADE, RUBY)[i % 2], 0.52, GOLD, ((0.4, 1.5), (0.3, -0.4)), GOLD)
        for q in (0, 1):
            dog(w, c - o * (72 + 30 * q) + s * (-86 - 14 * q), s, 0.42, (RUBY, JADE)[(i + q) % 2], None, gait=0.2, part="dog waiting")
    w.part = "curtain of light"
    for q in range(3):
        for k in range(46):
            t = k / 45; a = 0.62 - 4.45 * t; R = 660 + 80 * math.sin(7 * t + 2 * q) + 40 * q; y = 520 + 80 * q + 36 * math.sin(11 * t + q); L = 300 + 80 * math.sin(17 * t + q)
            if R * R + (y + L / 2 + 20) ** 2 < 1150 ** 2 and math.sin(a) < 0.72:
                w.plate(on_(a, y, R), W.unit(on_(a + 0.5 * math.cos(7 * t + 2 * q), 0, 1)), UP, (4.45 * R / 45 * 0.62, 9, L), JADE)
    w.part = "bank of snow"; n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.78:
            continue
        for j in range(4):
            y = -590 + 96 * j; w.plate(on_(a, y + 22 * math.sin(3 * a + j), min(990, math.sqrt(1140 ** 2 - (abs(y) + 60) ** 2)) + 6 * j), W.unit(on_(a, -0.35, 1)), UP, (math.tau * 990 / n * 0.94, 18, 90), W.BLUE)


def town(w):
    w.part = "stone block"; c = np.array([-520.0, FL, 560.0])
    for j in range(3):
        w.plate(c + UP * (24 + 46 * j), UP, X, (150 - 18 * j, 43, 220 - 26 * j), W.BLUE)
    p = dog(w, c + UP * 140, W.unit(np.array([0.75, 0, 0.6])), 1.35, GOLD, None, gait=0.0, part="dog on a stone block"); w.part = "wreath"; w.ring(p(74, 142, 0), W.unit(np.array([0.6, 0.6, 0.5])), 54, 22, 18, 13, JADE)
    w.part = "people having a photograph"
    man(w, c + np.array([164.0, 0, 90]), W.unit(np.array([0.1, 0, 1.0])), RUBY, 0.62, GOLD, ((0.2, 1.6), (0.2, -0.6)), JADE); man(w, c + np.array([246.0, 0, 60]), W.unit(np.array([0.0, 0, 1.0])), JADE, 0.50, GOLD, ((0.2, 1.6), (0.2, 1.6)), RUBY)
    w.part = "bed with a child in it"; c = np.array([-215.0, FL + 6, 690.0]); f = W.unit(np.array([0.25, 0, 1.0])); s = np.cross(UP, f)
    for e in (-1, 1):
        for x in (-78, 78):
            w.plate(c + f * x + s * 46 * e + UP * 52, f, UP, (11, 11, 116 if x < 0 else 82), GOLD)
    for i in range(4):
        w.plate(c + f * (-54 + 38 * i) + UP * 50, UP, s, (35, 22, 84), RUBY if i else W.BLUE)
    ball(w, c - f * 58 + UP * 82, 22, UP, GOLD, 15, 8); w.part = "doctor"; p, f2, u, s2 = man(w, c + np.array([-140.0, 0, -10]), W.unit(np.array([1.0, 0, 0.25])), W.BLUE, 0.72, GOLD, ((0.9, -0.3), (0.5, 0.3)), JADE); w.plate(p(92, 246, 28), u, f2, (11, 9, 44), JADE)
    r = np.random.default_rng(7); w.part = "blowing snow"
    for i in range(90):
        q = W.unit(r.normal(size=3)) * r.uniform(640, 1050)
        if q[1] > -520 and not (q[2] > 560 and abs(q[0]) < 330):
            w.plate(q, W.unit(np.array([0, 1, 0.3])), W.unit(np.array([1, -0.16, 0.1])), (7, 7, r.uniform(26, 60)), W.BLUE)


def build(w):
    togo(w)
    team(w)
    town(w)
    shore(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Togo", "blue eye", "brow", "ear", "nose", "dog in the team", "long line", "sledge", "box wrapped up in fur", "man at the back", "ice", "ice standing on end", "hut", "lamp", "somebody waiting at the door", "dog waiting", "curtain of light", "bank of snow", "stone block", "dog on a stone block", "wreath", "people having a photograph", "bed with a child in it", "doctor", "blowing snow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Skaters", "membrane": "Sleddogs", "cytoplasm": ("Snowflake", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Spruce", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.43},
    {"species": "Aurora", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Wolf", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Snakefly", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
