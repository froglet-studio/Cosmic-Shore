"""The back room of a house in a very old city, where a man who sold copper kept all of his letters."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "senthismanfourtimes"
SEED = 4637
NAME = "I Have Sent My Man Four Times"
DESCRIPTION = "They are made of mud. You had a lump of it as big as a biscuit, and you poked it with the end of a reed, and you put it in the sun, and that was a letter. He has kept every one. There are a great many. They are not nice letters. One says, you said that you would give me good copper, and look at what you gave my man. One says, who do you think I am. One says, I have sent my man for my money four times now and he had to go through the war to get there, and you were rude to him. It is three thousand and seven hundred years ago and he is still very cross. Nobody knows why the man who sold the copper kept them. He put them up on shelves. The core is him. He has got a beautiful beard and he is looking at something over there. He has not seen any letters. What letters? It is lovely copper. Feel the weight of that."
ORIGIN = {
    "maker": "mud, reeds and a great many cross customers",
    "today": "if you have bought some copper then you may write a letter",
    "needs": "a round store with shelves all the way up it, packed with hundreds of small mud letters covered in little wedge marks, copper lumps the shape of a pulled hide stacked on the floor with one that is plainly bad, a pair of scales that is not level, a scribe poking a wet letter with a reed, a queue of four cross men with bags on their backs shaking their fists, a donkey, oil lamps, big jars, a ladder, and in the middle a broad face with a square curled beard, a round hat and eyes looking firmly the other way",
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


def him(w):
    """What letters?"""
    w.part = "skin"
    def tone(x, y, d):
        f = d @ FACE
        if f > 0.2 and y < 0.62 and y > -0.02 and abs(x) < 0.78:
            return None if math.hypot(abs(x) - 0.33, y - 0.20) < 0.23 else W.BLUE
        return W.BLUE if y < 0.44 else None
    coat(w, tone, 1000, 490)
    w.part = "hat"
    for i in range(6):
        y = 262 + 52 * i
        R = math.sqrt(max(0, 516 ** 2 - min(y, 400) ** 2)) * (1.05 if i in (0, 1) else 0.93)
        w.ring(UP * y, UP, R, 46, 26, int(math.tau * R / 82), GOLD if i < 2 else RUBY if i % 2 else JADE)
    for k in range(24):
        g = math.tau * k / 24
        w.plate(on_(g, 288, 470), on_(g, 0, 1), UP, (40, 24, 60), JADE)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.33 * e, 0.20, ((112, 28, GOLD), (78, 30, W.BLUE)), 515)
        p, n = spot(FACE, 0.33 * e + 0.105, 0.23, 542)               # over there
        w.ring(p, n, 32, 24, 46, 8, RUBY)
        for q in range(9):                                           # eyebrows
            t = (q - 4) / 4
            p, n = spot(FACE, 0.33 * e + 0.24 * t, 0.47 + 0.05 * (1 - t * t) + 0.05 * e * t, 526)
            p2, _ = spot(FACE, 0.33 * e + 0.24 * t + 0.01, 0.47 + 0.05 * (1 - (t + 0.04) ** 2) + 0.05 * e * (t + 0.04), 526)
            w.plate(p, n, p2 - p, (38, 18, 29), JADE)
    w.part = "nose"
    for q in range(5):
        p, n = spot(FACE, 0.02, 0.27 - 0.085 * q, 520 + 13 * q)
        w.plate(p, n, X, (38, 28 + 6 * q, 40 + 13 * q), GOLD)
    w.part = "beard"                                                 # beautiful
    for j in range(7):
        y = -0.24 - 0.165 * j
        for k in range(-6, 7):
            x = 0.152 * k / max(0.55, math.cos(y))
            if abs(x) > 1.25 or (j == 0 and abs(k) < 2):
                continue
            p, n = spot(FACE, x, y, 520 + 13 * min(j, 3))
            a, b = W.tangent_pair(n)
            t = (GOLD, JADE)[j % 2]
            for q in range(7):
                g = math.tau * q / 7
                o = a * math.cos(g) + b * math.sin(g)
                w.plate(p + o * 25, n, -a * math.sin(g) + b * math.cos(g), (15, 20, 20), t)
    w.part = "mouth"
    for q in range(9):
        t = (q - 4) / 4
        p, n = spot(FACE, 0.18 * t, -0.215 - 0.03 * (1 - t * t) + 0.03 * t, 534)
        w.plate(p, n, X, (24, 16, 24), RUBY)


def letters(w):
    """He has kept every one."""
    n = 0
    for j, y in enumerate((-470, -235, 0, 235, 470, 690)):
        R = math.sqrt(1096 ** 2 - y * y)
        w.part = "shelf"
        m = int(math.tau * R / 132)
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            if math.sin(a) * R > 790:
                continue
            w.plate(on_(a, y - 74, R - 62), UP, on_(a + math.pi / 2, 0, 1), (112, 18, 122), W.BLUE)
        m = int(math.tau * R / 126)
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            n += 1
            if math.sin(a) * R > 790 or n % 9 == 0:
                continue
            o = on_(a, 0, 1)
            s = on_(a + math.pi / 2, 0, 1)
            tip = 0.12 * math.sin(4.7 * n)
            u = W.unit(UP + s * tip + o * 0.22)
            v = W.unit(s - u * (s @ u))
            f = W.unit(np.cross(u, v))
            f = f if f @ o < 0 else -f
            c = on_(a, y + 8, R - 58)
            w.part = "letter"
            w.plate(c, f, u, (88, 25, 128), GOLD if n % 4 else (RUBY if n % 8 else JADE))
            w.part = "mark"                                          # poked with a reed
            for q in range(6):
                x, h = 23 * (q % 3 - 1), 28 - 48 * (q // 3)
                g = 0.5 * math.pi * ((q * 7 + n) % 3) / 2
                w.plate(c + f * 20 + v * x + u * h, f, u * math.cos(g) + v * math.sin(g), (10, 9, 30), W.BLUE)
    w.part = "wall"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=118, wide=156)


def shop(w):
    w.part = "copper"                                                # the shape of a pulled hide
    def hide(c, n, u, t, k=1.0, bad=False):
        s = np.cross(u, n)
        for i in range(-2, 3):
            for j in range(-1, 2):
                if bad and (i * 3 + j) % 4 == 0:
                    continue
                w.plate(c + s * 42 * i * k * (1 + 0.13 * abs(j)) + u * 44 * j * k * (1 + 0.10 * abs(i)), n, s, (39 * k, 26, 38 * k), t)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + s * 128 * a * k + u * 82 * b * k, n, W.unit(s * a + u * b), (34 * k, 24, 54 * k), t)
    for q in range(5):
        hide(np.array([-420.0, -640 + 32 * q, 560.0 + 8 * (q % 2)]), W.unit(np.array([0, 1, 0.12])), Z, RUBY if q < 4 else GOLD, 1.0)
    hide(np.array([-300.0, -440.0, 700.0]), W.unit(np.array([0.2, 0.35, 0.9])), W.unit(np.array([0.1, 0.93, -0.35])), JADE, 0.85, True)
    w.part = "scales"                                                # not level
    b = np.array([420.0, -620.0, 560.0])
    w.rod([b, b + UP * 330], 17, 17, 66, GOLD, normal=Z)
    o = W.unit(X + UP * 0.28)
    w.rod([b + UP * 330 - o * 170, b + UP * 330 + o * 170], 15, 15, 62, GOLD, normal=Z)
    for e in (-1, 1):
        t = b + UP * 330 + o * 170 * e
        for g in (0, 2.1, 4.2):
            w.plate(t - UP * 62 + np.array([math.cos(g), 0, math.sin(g)]) * 24, on_(g, 0, 1), W.unit(UP * 124 - on_(g, 0, 48)), (6, 6, 128), W.BLUE)
        w.ring(t - UP * 134, UP, 44, 13, 44, 10, JADE)
        if e > 0:
            w.plate(t - UP * 112, UP, X, (40, 34, 52), RUBY)
    w.part = "queue"                                                 # four times now
    for i in range(4):
        a = 2.62 + 0.30 * i
        c = on_(a, -560, 700)
        g = W.unit(on_(a - math.pi / 2, 0, 1) + on_(a, 0, -0.5))
        person(w, c, UP, g, (JADE, RUBY, GOLD, JADE)[i], k=1.95, arms=((1.0, 1.4), (0.5, -0.4)))
        ball(w, c + UP * 112 - g * 44, 36, UP, (GOLD, JADE, RUBY, GOLD)[i], 24, 11)
    w.part = "scribe"
    c = np.array([610.0, -470.0, 150.0])
    p, f, u, s = loose(c, UP, W.unit(np.array([-0.6, 0, 0.8])))
    person(w, p(0, 0), UP, f, RUBY, k=1.95, arms=((1.2, -0.2), (1.2, 0.2)))
    w.plate(p(86, 104), W.unit(u + f * -0.5), s, (64, 18, 84), GOLD)
    w.rod([p(76, 126, 30), p(66, 200, 44)], 9, 9, 40, JADE, normal=s)
    w.part = "donkey"
    p, f, u, s = loose(on_(3.95, -560, 690), UP, on_(3.95 - math.pi / 2, 0, 1))
    ball(w, p(0, 130), 58, f, W.BLUE, 32, 13, tall=1.55)
    limb(w, [p(78, 158), p(124, 214)], 30, W.BLUE, 30)
    limb(w, [p(118, 222), p(186, 196)], 25, W.BLUE, 28)
    for e in (-1, 1):
        w.plate(p(110, 278, 22 * e), s, W.unit(u - f * 0.25 + s * 0.2 * e), (20, 10, 78), GOLD)
        for x in (-62, 56):
            limb(w, [p(x, 86, 30 * e), p(x + 4, 0, 30 * e)], 13, W.BLUE, 32)
        ball(w, p(-4, 118, 82 * e), 40, u, RUBY, 28, 12)
    w.part = "jar"
    for i, a in enumerate((5.35, 5.72, 6.08)):
        c = on_(a, -640, 720)
        for q, r_ in enumerate((38, 62, 78, 80, 66, 42, 50)):
            w.ring(c + UP * 38 * q, UP, r_, 34, 14, max(7, int(math.tau * r_ / 40)), JADE if q == 3 else (GOLD if q == 6 else W.BLUE))
    w.part = "lamp"
    for a, y in ((0.35, 330), (2.80, 330), (4.70, 330)):
        c = on_(a, y, 800)
        w.ring(c, UP, 36, 22, 30, 9, RUBY)
        for q in range(4):
            g = math.tau * q / 4
            w.plate(c + UP * 46 + np.array([math.cos(g), 0, math.sin(g)]) * 10, on_(g, 0, 1), UP, (16, 7, 58), GOLD)
        w.rod([c + UP * 78, c + UP * 330], 5, 5, 66, W.BLUE, normal=X)


def build(w):
    him(w)
    shop(w)
    letters(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "hat", "eye", "nose", "beard", "mouth", "shelf", "letter", "mark", "wall", "copper", "scales", "queue", "scribe", "donkey", "jar", "lamp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Clockwork", "cytoplasm": ("Samara", "rings"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
