"""The cellar of a cake shop, at night, where somebody is printing something that they are not allowed to."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "wrongwayround"
SEED = 4729
NAME = "It Is Supposed to Be the Wrong Way Round"
DESCRIPTION = "The cake shop shuts at six. Then they move the flour. There is a door behind the flour, and nine steps, and it is hot and it smells of ink. They have to get two thousand done before the milk comes. One of them picks the letters out of the box, and he does it without looking, and backwards. One of them pulls the big handle. One of them hangs up the sheets to dry, on strings, all over the ceiling, like washing, and the cat walks along underneath and gets the news on its back. Every time there are boots going over the grating everybody stops, with the handle half way. Then the boots go away. It is only one page. It says what really happened. The core is a letter e. It has been used four hundred times on every single sheet and it is worn quite smooth. People tell it that it is the wrong way round. It is supposed to be the wrong way round. It comes out right in the end."
ORIGIN = {
    "maker": "four brave people and a cake shop",
    "today": "if you hear boots then stop",
    "needs": "a low brick cellar hung all over with strings of drying sheets, each with a big heading and lines of print, a great iron press with a wheel and a long handle, wide shallow boxes with letters in every hole, a man choosing letters, a woman pulling the handle, a boy on a ladder with pegs, sacks of flour, a grating in the roof with light and two boots on it, a cat with print on its back, paw prints, a pot of ink, and in the middle one enormous metal letter e, back to front",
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


def e_(w):
    """It comes out right in the end."""
    w.part = "metal"
    coat(w, lambda x, y, d: None if d @ FACE > 0.3 and math.hypot(x, y) < 0.92 else (W.BLUE if d @ FACE > -0.2 or int(8 * d[1]) % 2 else JADE), 900, 488)
    w.part = "letter"
    def dab(x, y, x2, y2, b, long_):
        p, n = spot(FACE, x, y, 522)
        p2, _ = spot(FACE, x2, y2, 522)
        w.plate(p, n, p2 - p, (b, 46, long_), GOLD)
    N = 27
    for i in range(N):                                               # round, with a gap, and back to front
        g = 0.0 + 5.55 * (i + 0.5) / N
        x, y = 0.60 * math.cos(g), 0.60 * math.sin(g)
        g2 = g + 0.06
        dab(x, y, 0.60 * math.cos(g2), 0.60 * math.sin(g2), 92 - 26 * abs(math.sin(g)) - 30 * max(0, (g - 4.9) / 0.65), 0.60 * 522 * 5.55 / N * 0.95)
    for i in range(8):
        x = -0.47 + 0.94 * (i + 0.5) / 8
        dab(x, 0.02, x + 0.05, 0.02, 62, 0.94 * 522 / 8 * 0.94)


def sheet(w, c, n, up, k, i):
    s = np.cross(up, n)
    w.part = "sheet"
    w.plate(c, n, up, (104 * k, 9, 146 * k), W.BLUE if i % 4 else (RUBY, JADE)[(i // 4) % 2])
    w.part = "print"
    for e in (1,):
        w.plate(c + n * 12 * e + up * 50 * k, n, s, (20 * k, 8, 78 * k), GOLD)
        for q in range(4):
            w.plate(c + n * 12 * e + up * (20 - 22 * q) * k - s * (6 if q == 3 else 0) * k, n, s, (7 * k, 7, (78 if q != 3 else 50) * k), GOLD if i % 4 else W.BLUE)


def washing(w):
    """All over the ceiling."""
    n = 0
    for j, (a, y0) in enumerate(((0.30, 560), (0.95, 700), (1.62, 760), (2.25, 690), (2.85, 540), (0.05, 300), (3.05, 290))):
        o = on_(a + math.pi / 2, 0, 1)                               # each string runs across the room
        q0 = on_(a, 0, 1)
        m = 8
        pts = []
        off = 520 if y0 < 400 else 300 * math.cos(1.7 * j)
        for i in range(m + 1):
            x = 720 * (2 * i / m - 1)
            y = y0 - 130 * (1 - (x / 720) ** 2) + (0 if y0 > 400 else 120)
            c = o * x + q0 * off + UP * y
            pts.append(c)
        ok = [p for p in pts if 640 < np.linalg.norm(p) < 1080 and not (p[2] > 560 and abs(p[0]) < 360 and p[1] < 480)]
        if len(ok) > 1:
            w.part = "string"
            for p, q in zip(pts, pts[1:]):
                if all(np.linalg.norm(z) < 1090 and np.linalg.norm(z) > 600 for z in (p, q)):
                    w.rod([p, q], 6, 6, 74, W.BLUE, normal=UP)
        for p in ok:
            n += 1
            sheet(w, p - UP * 86, W.unit(q0 * (1 if off < 0 else -1) + UP * -0.25 + o * 0.12 * math.sin(3 * n)), UP, 1.12, n)
    for i in range(34):                                              # and round the walls
        a = math.tau * i / 34
        for y in (120, -120):
            if math.sin(a) > 0.74:
                continue
            n += 1
            if n % 6 == 0:
                continue
            sheet(w, on_(a, y + 20 * math.sin(2.1 * n), 1010), W.unit(-on_(a, 0, 1)), W.unit(UP + on_(a + math.pi / 2, 0, 1) * 0.07 * math.sin(1.7 * n)), 1.0, n)


def shop(w):
    w.part = "press"
    c = np.array([-600.0, -640.0, 470.0])
    p, f, u, s = loose(c, UP, W.unit(np.array([0.72, 0, 0.7])))
    for e in (-1, 1):
        w.rod([p(0, 0, 130 * e), p(0, 330, 130 * e)], 44, 38, 66, RUBY, normal=f)
    w.rod([p(0, 338, -160), p(0, 338, 160)], 54, 48, 64, RUBY, normal=u)
    w.rod([p(0, 300), p(0, 190)], 38, 38, 36, GOLD, normal=f)
    for y, t in ((166, JADE), (112, W.BLUE)):
        for q in (-1, 0, 1):
            w.plate(p(0, y, 72 * q), u, f, (68, 26, 150), t)
    w.rod([p(10, 238, 0), p(80, 238, 80), p(150, 238, 150)], 17, 17, 46, GOLD, normal=u)
    w.part = "puller"
    person(w, p(170, -10, 150), UP, W.unit(-f * 0.3 - s), JADE, k=2.0, arms=((1.2, 0.8), (1.2, 0.8)))
    w.part = "case"                                                  # letters in every hole
    c = np.array([560.0, -560.0, 520.0])
    p, f, u, s = loose(c, W.unit(np.array([-0.5, 0.75, 0.3])), W.unit(np.array([0.5, 0.5, 0.1])))
    for i in range(5):
        for j in range(7):
            q = p(46 * (i - 2), 0, 46 * (j - 3))
            w.plate(q, u, f, (42, 11, 42), W.BLUE)
            if (i * 3 + j) % 4:
                w.plate(q + u * 17, u, f, (19, 17, 27), (GOLD, RUBY, JADE)[(i + 2 * j) % 3])
    w.part = "picker"
    person(w, np.array([400.0, -690.0, 600.0]), UP, W.unit(np.array([0.9, 0, -0.35])), RUBY, k=2.1, arms=((1.2, 0.3), (1.0, -0.1)))
    w.part = "sack"
    for i in range(6):
        a = 3.55 + 0.20 * i
        ball(w, on_(a, -620 + 100 * (i % 2), 800), 66, UP, W.BLUE if i % 2 else GOLD, 34, 14, tall=1.15)
    w.part = "cat"                                                   # it has got the news on its back
    p, f, u, s = loose(np.array([60.0, -770.0, 600.0]), W.unit(np.array([0, 0.93, 0.36])), X)
    limb(w, [p(-74, 66), p(0, 72), p(66, 70)], 34, RUBY, 28)
    ball(w, p(106, 104), 34, u, RUBY, 22, 10)
    for e in (-1, 1):
        w.plate(p(104, 146, 20 * e), f, u, (22, 9, 34), RUBY)
        for x in (-60, 56):
            limb(w, [p(x, 50, 18 * e), p(x, 0, 18 * e)], 11, RUBY, 26)
    w.rod([p(-90, 76), p(-140, 110), p(-140, 176), p(-108, 206)], 17, 17, 34, RUBY, normal=s)
    for q in range(4):
        w.plate(p(-52 + 34 * q, 116), u, s, (10, 9, 46), GOLD)
    for i in range(13):
        a = 0.35 - 0.32 * i
        w.plate(on_(a, -735 + 40 * abs(math.sin(a)), 640 + 22 * (-1) ** i), UP, on_(a - math.pi / 2, 0, 1), (25, 9, 30), GOLD)
    w.part = "grate"                                                 # boots
    g = at(1.05, 4.71)
    a, b = W.tangent_pair(g)
    for i in range(-3, 4):
        w.rod([g * 1050 + a * 40 * i - b * 170, g * 1050 + a * 40 * i + b * 170], 15, 15, 80, GOLD, normal=g)
    for e in (-1, 1):
        w.plate(g * 1092 + a * 62 * e, g, b, (62, 30, 190), RUBY)


def brick(w):
    w.part = "brick"
    courses(w, lambda d, i, k: W.BLUE if (7 * i + 3 * k) % 29 else RUBY, base=1152, tall=92, wide=150)


def build(w):
    e_(w)
    shop(w)
    washing(w)
    brick(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "metal", "letter", "sheet", "print", "string", "press", "puller", "case", "picker", "sack", "cat", "grate", "brick")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Circuit", "cytoplasm": ("Bakery", "rings"), "sky": "Pantry"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
