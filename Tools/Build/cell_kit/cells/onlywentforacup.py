"""The front hall of a university, with a funnel in it that has been dripping since 1927."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "onlywentforacup"
SEED = 5145
NAME = "He Only Went for a Cup of Tea"
DESCRIPTION = "It looks like a stone. If you hit it with a hammer then it goes to bits. But it is not a stone, it is only very slow. A professor put it in a funnel to prove it, and he waited three years for it to settle, and then he cut the end off, and he sat down. It has done nine drops. That is one every ten years or so, and nobody has ever seen one go. He never did. The next man looked after it for fifty-two years. In 1979 he had been in on the Saturday, and it went on the Sunday. In 1988 he had stood there all day, and it was hot, and he went to get something to drink, and he was gone for five minutes. In 2000 he was abroad, so there was a camera on it. The camera had not been working. He was very nice about it. So now there are three cameras, and somebody in every country in the world who has got it on a small screen in the corner. There is a drop on the way. It has been on the way since before you started school. It is quite close. Do not shut the door like that. The core is the drop. It is hanging on by a thread. It could be tonight. You have just blinked, have you not?"
ORIGIN = {
    "maker": "a professor with a hammer who wanted to prove something",
    "today": "if you go and put the kettle on then it will fall",
    "needs": "a hushed tall hall with a gallery, and in it one great glass bell on a wooden stand, a glass funnel full of black pitch at the top, a dish at the bottom with nine old drops in a heap, three cameras on three-legged stands, one with its cap still on, a very old professor asleep in a chair with his back to it, hundreds of cold cups of tea on every shelf, a kettle, a wall of clocks and calendars, a hammer, students sitting in rows on the floor with their eyes held open, and in the middle one huge round shining drop that hangs from the funnel by a neck",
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



FL = -740.0


def drop(w):
    """It could be tonight."""
    w.part = "drop"
    def skin_(x, y, d):
        if ((x + 0.42) / 0.13) ** 2 + ((y - 0.36) / 0.22) ** 2 < 1 or ((x + 0.36) / 0.06) ** 2 + ((y + 0.02) / 0.07) ** 2 < 1:
            return None
        return RUBY
    coat(w, skin_, 1700, 490)
    w.part = "window in it"
    for i in range(2):
        for j in range(3):
            c, n = spot(FACE, -0.47 + 0.115 * i, 0.22 + 0.135 * j, 516); w.plate(c, n, UP, (49, 14, 60), JADE)
    c, n = spot(FACE, -0.36, -0.02, 516); w.plate(c, n, UP, (44, 14, 36), JADE)
    w.part = "thread that it hangs by"
    for j in range(12):
        t = j / 11; y = 478 + 27 * j; r = 40 + 170 * (1 - t) ** 2.4 + 34 * t ** 3; w.ring(UP * y, UP, r, 27, 24, max(8, int(math.tau * r / 40)), RUBY)
    w.part = "funnel"
    for j in range(9):
        y = 772 + 34 * j; r = 78 + max(0, j - 2) * 46; R = math.sqrt(max(1, 1110 ** 2 - (y + 20) ** 2))
        if r < R:
            w.ring(UP * y, UP, r + 16, 30, 12, max(12, int(math.tau * r / 52)), JADE)
            if 2 < j < 8:
                w.ring(UP * y, UP, r - 14, 28, 24, max(10, int(math.tau * r / 50)), RUBY)
    w.part = "nine that nobody saw"
    k = 0
    for R, y, n, q in ((190, -668, 5, 74), (84, -600, 3, 68), (0, -556, 1, 40)):
        for i in range(n):
            ball(w, on_(math.tau * (i + 0.3) / n, y, R), q, UP, RUBY if i % 2 == 0 else W.BLUE, 28, 14, tall=0.8)
    w.part = "dish"
    for j in range(3):
        w.ring(UP * (-720 + 32 * j), UP, 300 + 14 * j, 28, 13, 40, JADE)
    w.part = "stand"
    for j, (R, h) in enumerate(((600, -760), (560, -735))):
        w.ring(UP * h, UP, R, 24, 56, int(math.tau * R / 74), GOLD)
    w.part = "glass bell"
    for k in range(24):
        a = math.tau * (k + 0.5) / 24
        if math.sin(a) > 0.55:
            continue
        w.rod([on_(a, y, 570) for y in np.linspace(-715, 330, 14)] + [on_(a, 330 + 340 * math.sin(t), 570 * math.cos(t) + 0.0) for t in np.linspace(0.12, 0.80, 7)], 9, 9, 74, JADE, normal=on_(a, 0, 1))


def cup(w, c, f, t, k=1.0):
    s = np.cross(UP, f)
    for j in range(2):
        w.ring(c + UP * (14 + 25 * j) * k, UP, (24 + 7 * j) * k, 23 * k, 10, 9 + j, t)
    w.ring(c + UP * 1 * k, UP, 38 * k, 8, 17 * k, 11, W.BLUE if t != W.BLUE else JADE); w.ring(c + s * 42 * k + UP * 26 * k, f, 12 * k, 8, 7, 6, t)


def hall(w):
    w.part = "wall of the hall"
    for j in range(14):
        y = -650 + 94 * j; R = min(1050, math.sqrt(1112 ** 2 - (abs(y) + 47) ** 2) - 10); n = 44
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) < 0.72 and k % 4 != 0:
                w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.93, 14, 88), W.BLUE)
            elif math.sin(a) < 0.72:
                w.plate(on_(a, y, R - 26), on_(a, 0, 1), UP, (62, 40, 90), W.BLUE)
    w.part = "shelf"
    for y in (-430, -120, 190, 470):
        R = min(960, math.sqrt(1050 ** 2 - y * y)); n = int(math.tau * R / 110)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) < 0.70:
                w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (110, 16, 103), GOLD)
    w.part = "cold cup of tea"
    m = 0
    for y in (-430, -120, 190, 470):
        R = min(945, math.sqrt(1050 ** 2 - y * y) - 14); n = 34
        for k in range(n):
            a = math.tau * (k + 0.3 * math.sin(3 * k + y)) / n; m += 1
            if math.sin(a) < 0.68 and (m * 7) % 5 != 0:
                cup(w, on_(a, y + 14, R), W.unit(-on_(a, 0, 1) + on_(a + 1.5, 0, 1) * math.sin(m)), (JADE, W.BLUE, RUBY, JADE, GOLD)[m % 5], 1.25)
    w.part = "clock"
    for k in range(9):
        a = math.tau * (k + 0.5) / 9 - math.pi / 2; o = on_(a, 0, 1)
        if math.sin(a) > 0.65:
            continue
        c = on_(a, 40, 990); w.ring(c, o, 74, 26, 18, 18, RUBY); g = 0.9 * k; t = on_(a + math.pi / 2, 0, 1)
        for L, h in ((54, g), (36, 2.3 * g)):
            d = UP * math.cos(h) + t * math.sin(h); w.plate(c - o * 14 + d * L / 2, o, d, (10, 10, L), GOLD)
    w.part = "floor"
    for r in range(660, 860, 92):
        n = int(math.tau * r / 104)
        for k in range(n):
            a = math.tau * (k + 0.5 * (r % 2)) / n; w.plate(on_(a, FL - 20, r), UP, on_(a, 0, 1), (97, 14, 86), JADE if k % 6 == 0 else W.BLUE)


def camera(w, c, team, capped):
    aim = W.unit(-c * np.array([1, 0, 1]) + UP * 330); h = c + UP * 330; s = W.unit(np.cross(UP, aim)); v = np.cross(aim, s)
    w.part = "three-legged stand"
    for k in range(3):
        g = math.tau * k / 3 + 0.4; w.rod([h - UP * 40, c + on_(g, 0, 104)], 17, 17, 70, GOLD, normal=on_(g + 1.57, 0, 1))
    w.part = "camera"
    for i in (-1, 1):
        pan(w, h + s * 56 * i, s * i, aim, 130, 92, team, 60, 14); pan(w, h + v * 50 * i, v * i, aim, 130, 100, team, 60, 14)
    pan(w, h - aim * 66, -aim, v, 92, 100, team, 50, 13)
    for j in range(3):
        w.ring(h + aim * (74 + 30 * j), aim, 38 + 5 * j, 28, 12, 13, W.BLUE if j != 2 else GOLD)
    if capped:
        w.ring(h + aim * 166, aim, 26, 12, 48, 11, RUBY)
    else:
        w.plate(h + v * 66 + aim * 30, v, aim, (17, 22, 17), RUBY)


def everybody(w):
    camera(w, np.array([-540.0, FL, 480.0]), JADE, False)
    camera(w, np.array([690.0, FL, 170.0]), W.BLUE, True)
    camera(w, np.array([-780.0, FL, -200.0]), GOLD, False)
    w.part = "professor who has nodded off"
    c = np.array([330.0, FL, 640.0]); f = W.unit(Z * 0.8 - X * 0.6); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + UP * 104 + s * 34 * e, c + UP * 104 + s * 36 * e + f * 96, c + UP * 12 + s * 40 * e + f * 120], 44, 42, 44, W.BLUE, normal=lambda p: UP + f * 0.4); w.plate(c + UP * 8 + s * 40 * e + f * 140, UP, f, (42, 17, 74), RUBY)
    for j in range(4):
        for e in (-1, 1):
            w.plate(c + UP * (134 + 37 * j) + s * 32 * e + f * (10 - 3 * j), f, UP, (58, 58, 34), JADE)
    q = c + UP * 306 + f * 26 + s * 14; ball(w, q, 48, UP, W.BLUE, 24, 13)
    for k in range(9):
        g = math.pi * k / 8; w.plate(q + s * 54 * math.cos(g) + UP * (4 + 30 * math.sin(g)) - f * 16, s * math.cos(g) + UP * math.sin(g), f, (24, 15, 34), GOLD)
    for e in (-1, 1):
        w.ring(q + f * 48 + s * 18 * e + UP * 5, f, 15, 8, 6, 9, GOLD); w.rod([c + UP * 260 + s * 74 * e, c + UP * 180 + s * 90 * e + f * 20, c + UP * 160 + s * 30 * e + f * 66], 32, 32, 38, JADE, normal=UP)
    w.rod([q + f * 52 - UP * 20 + s * 20 * z for z in (-1, 0, 1)], 20, 14, 20, GOLD, normal=f)
    w.part = "armchair"
    pan(w, c + UP * 180 - f * 62, f, UP, 330, 220, RUBY, 66, 22); w.plate(c + UP * 62, UP, f, (200, 44, 150), RUBY)
    for e in (-1, 1):
        pan(w, c + UP * 110 + s * 118 * e + f * 10, s * e, f, 160, 150, RUBY, 70, 26)
    w.part = "student who is not going to blink"
    for k, (x, z, t) in enumerate(((-330, 700, RUBY), (-190, 750, JADE), (-60, 770, GOLD), (80, 760, RUBY), (-690, 260, GOLD), (-770, 90, RUBY), (760, -80, JADE), (740, -260, GOLD))):
        c = np.array([float(x), FL, float(z)]); f = W.unit(-c * np.array([1, 0, 1])); s = np.cross(UP, f); w.rod([c, c + UP * 74], 82, 60, 38, t, normal=f, taper=lambda t: 1.15 - 0.4 * t); ball(w, c + UP * 112, 32, UP, W.BLUE if k % 2 else GOLD if t != GOLD else JADE, 19, 11)
        for e in (-1, 1):
            w.rod([c + s * 30 * e + f * 14 + UP * 10, c + s * 62 * e + f * 50 + UP * 12, c + s * 6 * e + f * 72 + UP * 10], 24, 22, 36, t, normal=UP); w.rod([c + s * 36 * e + UP * 64, c + s * 52 * e + UP * 90 + f * 14, c + s * 27 * e + UP * 118 + f * 26], 14, 14, 30, t, normal=f)
    w.part = "kettle"
    c = np.array([170.0, FL + 6, 790.0]); ball(w, c + UP * 46, 48, UP, GOLD, 22, 12, tall=0.85); w.rod([c + UP * 44 + X * 46, c + UP * 84 + X * 86], 18, 18, 28, GOLD, normal=Z); w.ring(c + UP * 96, Z, 32, 11, 9, 12, RUBY)
    w.part = "hammer"
    c = np.array([-440.0, FL + 6, 690.0]); w.rod([c, c + X * 120 + Z * 40], 17, 17, 60, GOLD, normal=UP); w.plate(c + X * 126 + Z * 42 + UP * 10, UP, Z - X * 0.3, (36, 34, 84), RUBY)


def build(w):
    drop(w)
    everybody(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drop", "window in it", "thread that it hangs by", "funnel", "nine that nobody saw", "dish", "stand", "glass bell", "wall of the hall", "shelf", "cold cup of tea", "clock", "floor", "three-legged stand", "camera", "professor who has nodded off", "armchair", "student who is not going to blink", "kettle", "hammer")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Bakehouse", "cytoplasm": ("Commuters", "clumps"), "sky": "Chapel"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Cockroach", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
