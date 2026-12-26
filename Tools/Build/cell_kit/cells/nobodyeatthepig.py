"""A tunnel in the snow at the very bottom of the world, with the pipes in it, and some shelves."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "nobodyeatthepig"
SEED = 4621
NAME = "Nobody Has Ever Got Hungry Enough"
DESCRIPTION = "It is sixty below in here and it is never any warmer. The tunnel is for the water pipes. But when somebody goes home they are allowed to leave one thing, in a hole in the wall, and it stays as it is for ever. There is a very big fish that was meant for a dinner. There is a pig made of soap. There are some roses that somebody grew in a bucket, and they are still red, and if you touched one it would go off like a light bulb. There is a string of popcorn. There is a sign that says keep the door shut. The core is the last of the strawberry ice cream. The machine broke in the year that they built it, and there was one scoop left, and nobody would have it, and nobody would let anybody else have it. So it got a shelf. It has not melted at all. It has seen forty winters, which down there is about forty nights. It is really very proud."
ORIGIN = {
    "maker": "cold people, with a tunnel and a shovel",
    "today": "if you go home then you may leave one thing",
    "needs": "a long square tunnel cut in blue snow with a wide ring of frost needles all round it, pipes along the walls in wrappings, niches lit from inside with one thing in each, a great whiskery fish on a plank, a round pig, a bunch of roses in a bucket, a string of popcorn, a very small house, a trophy cup, two people in enormous coats with lamps on their heads, a hatch with a ladder, a sledge, and in the middle a giant scoop of ice cream in a dish with a cherry, a wafer and a contented face",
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


def scoop(w):
    """It is really very proud."""
    w.part = "scoop"
    def pink(x, y, d):
        f = d @ FACE
        if f > 0.3 and (math.hypot(abs(x) - 0.36, y - 0.10) < 0.20):
            return None
        edge = -0.42 + 0.09 * math.sin(9 * math.atan2(d[2], d[0]))
        if y < edge:
            return W.BLUE
        return RUBY if math.sin(17 * y + 3 * math.sin(3 * x)) > -0.72 else GOLD
    coat(w, pink, 1200)
    w.part = "dish"
    for y, R, t in ((-300, 470, JADE), (-352, 446, JADE), (-404, 410, JADE)):
        w.ring(UP * y, UP, R + 34, 44, 18, int(math.tau * R / 74), t)
    for k in range(26):                                              # a scalloped edge
        g = math.tau * k / 26
        w.plate(on_(g, -256, 516), on_(g, 0, 1), UP, (64, 16, 48), JADE if k % 2 else W.BLUE)
    w.part = "cherry"
    ball(w, UP * 580 + FACE * 50, 74, UP, GOLD, 32, 14)
    w.rod([UP * 648 + FACE * 50, UP * 720 + FACE * 40 + X * 24, UP * 780 + X * 80], 13, 13, 40, JADE, normal=Z)
    w.part = "wafer"
    b = UP * 470 - X * 360 + Z * 60
    o = W.unit(UP * 0.86 - X * 0.5)
    s = W.unit(np.cross(o, Z))
    for i in range(-2, 3):
        for j in range(7):
            w.plate(b + s * i * 38 + o * j * 48, W.unit(Z), o, (34, 24, 43), GOLD if (i + j) % 2 else W.BLUE)
    w.part = "face"
    for e in (-1, 1):
        for q in range(9):                                           # eyes shut, very pleased
            t = (q - 4) / 4
            p, n = spot(FACE, 0.36 * e + 0.135 * t, 0.12 + 0.085 * (1 - t * t), 524)
            p2, _ = spot(FACE, 0.36 * e + 0.135 * t + 0.01, 0.12 + 0.085 * (1 - (t + 0.05) ** 2), 524)
            w.plate(p, n, p2 - p, (25, 16, 21), JADE)
        w.ring(*[v for v in (spot(FACE, 0.62 * e, -0.10, 518))], 40, 14, 26, 9, GOLD)
    for q in range(13):
        t = (q - 6) / 6
        p, n = spot(FACE, 0.27 * t, -0.17 - 0.10 * (1 - t * t), 526)
        p2, _ = spot(FACE, 0.27 * t + 0.01, -0.17 - 0.10 * (1 - (t + 0.037) ** 2), 526)
        w.plate(p, n, p2 - p, (25, 16, 25), JADE)


def tunnel(w):
    """The tunnel is for the water pipes."""
    w.part = "snow"
    courses(w, lambda d, i, k: JADE if (3 * i + 7 * k) % 37 == 0 else W.BLUE, base=1148, tall=112, wide=150, hole=lambda d: any(d @ n > 0.962 for n in NICHES))
    w.part = "frost"                                                 # needles, all round
    for j, z in enumerate((560, 120, -340, -760)):
        R = math.sqrt(max(0, 1060 ** 2 - z * z))
        m = int(math.tau * R / 74)
        for k in range(m):
            g = math.tau * (k + 0.5 * (j % 2)) / m
            o = X * math.cos(g) + UP * math.sin(g)
            c = Z * z + o * R
            if any(W.unit(c) @ n > 0.955 for n in NICHES):
                continue
            L = 74 + 62 * abs(math.sin(2.7 * k + j))
            w.plate(c - o * (L / 2 + 14), Z, o, (15, 13, L), W.BLUE if k % 3 else JADE)
    w.part = "pipe"
    for y, t in ((-330, GOLD), (-405, RUBY)):
        for e in (-1, 1):
            pts = [np.array([e * math.sqrt(max(0, 985 ** 2 - y * y - z * z)), y, z]) for z in range(-760, 641, 100)]
            w.rod(pts, 40, 34, 66, t, normal=UP)
            for i in range(0, len(pts) - 1, 3):
                w.ring(pts[i], W.unit(pts[i + 1] - pts[i]), 33, 20, 12, 8, JADE)


NICHES = [at(la, a) for la, a in ((0.13, 0.42), (0.13, 2.72), (0.12, 3.62), (0.12, 5.80), (0.16, 4.71), (0.72, 3.35), (0.72, 6.07))]


def shelf(w, d):
    n = -d
    s = W.unit(np.cross(UP, n))
    v = np.cross(n, s)
    w.part = "niche"
    for q in range(16):
        g = math.tau * (q + 0.5) / 16
        o = s * math.cos(g) + v * math.sin(g)
        w.plate(d * 1050 + o * 238, o, n, (86, 26, 118), GOLD)
    for i in range(-2, 3):
        w.plate(d * 1010 + s * 74 * i - v * 150, v, n, (68, 20, 108), W.BLUE)
    c = d * 1006 - v * 138
    return lambda x, y, z=0.0: c + s * x + v * y + n * z, n, v, s


def things(w):
    """One thing, in a hole in the wall."""
    P = [shelf(w, d) for d in NICHES]
    p, n, v, s = P[0]
    w.part = "fish"
    X_ = np.linspace(-1, 1, 11)
    for i, x in enumerate(X_):                                       # whiskers and all
        h = 62 * (1 - 0.55 * abs(x + 0.2) ** 1.6)
        for q in range(3):
            y = 84 + 24 * math.sin(2.2 * x) + (q - 1) * h * 0.62
            w.plate(p(205 * x, y, 40 - 12 * abs(q - 1)), W.unit(n + v * 0.5 * (q - 1)), s, (h * 0.58, 26, 38), JADE if q else W.BLUE)
        w.plate(p(205 * x, 84 + 24 * math.sin(2.2 * x) + h + 13, 30), n, v, (20, 14, 22), RUBY)
    for e in (-1, 1):
        w.plate(p(228, 104 + 40 * e, 30), n, s * 0.5 + v * e, (26, 13, 80), RUBY)
        w.rod([p(-200, 50, 50), p(-232, 20 + 16 * e, 60), p(-240, -4 + 12 * e, 60)], 7, 7, 24, GOLD, normal=n)
    w.ring(p(-168, 76, 62), n, 11, 12, 9, 7, GOLD)
    p, n, v, s = P[1]
    w.part = "pig"                                                   # made of soap
    ball(w, p(0, 84, 20), 82, s, RUBY, 32, 14, tall=1.2)
    ball(w, p(108, 112, 24), 47, v, RUBY, 25, 12)
    w.ring(p(156, 106, 30), s, 14, 24, 14, 8, GOLD)
    for e in (-1, 1):
        w.plate(p(104, 166, 24 + 28 * e), s, v, (26, 10, 34), GOLD)
        w.plate(p(56 * e, 6, 46), n, v, (24, 24, 44), RUBY)
        w.plate(p(56 * e, 6, -10), n, v, (24, 24, 44), RUBY)
    for q in range(8):
        w.plate(p(-104 - 5 * q, 96 + 17 * math.sin(0.9 * q), 20 + 17 * math.cos(0.9 * q)), s, v * math.cos(0.9 * q) - n * math.sin(0.9 * q), (8, 8, 17), GOLD)
    p, n, v, s = P[2]
    w.part = "rose"
    for y, R in ((14, 44), (44, 50), (74, 56)):
        w.ring(p(0, y, 20), v, R, 26, 13, 10, W.BLUE)
    for i in range(7):
        g = 2.39996 * i
        R = 26 * math.sqrt(i)
        c = p(R * math.cos(g) * 1.35, 214 + 24 * math.sin(2 * g) - R * 0.4, 26 + R * math.sin(g) * 0.5)
        w.rod([p(0, 84, 20), c - v * 24], 7, 7, 52, JADE, normal=n)
        for r_, m, y in ((30, 6, 0), (17, 4, 9)):
            for q in range(m):
                z = math.tau * (q + 0.5 * (r_ < 20)) / m
                o = s * math.cos(z) + n * math.sin(z)
                w.plate(c + o * r_ + v * y, W.unit(o + v * 0.5), W.unit(-s * math.sin(z) + n * math.cos(z)), (25, 8, r_ * 0.95), RUBY)
        w.plate(c + v * 8, v, s, (14, 14, 14), GOLD)
    p, n, v, s = P[3]
    w.part = "corn"                                                  # a string of popcorn
    for i in range(26):
        x = -1 + 2 * i / 25
        for r_ in (0, 1):
            c = p(190 * x, 226 - 130 * (1 - x * x) - 62 * r_ + 10 * math.sin(5 * i), 20 + 20 * r_)
            w.plate(c, W.unit(n + v * math.sin(3 * i) + s * math.cos(2 * i)), W.unit(s + v * math.cos(3 * i)), (22, 18, 25), GOLD if (i + r_) % 3 else W.BLUE)
    p, n, v, s = P[4]
    w.part = "cup"
    for y, R in ((12, 60), (36, 26), (66, 18), (98, 36), (130, 64), (164, 80), (198, 88)):
        w.ring(p(0, y, 30), v, R, 30, 14, max(8, int(math.tau * R / 34)), GOLD)
    for e in (-1, 1):
        for q in range(9):
            g = math.pi * (q + 0.5) / 9
            w.plate(p(e * (88 + 52 * math.sin(g)), 156 + 48 * math.cos(g), 30), n, s * e * math.cos(g) - v * math.sin(g), (14, 14, 18), JADE)
    p, n, v, s = P[5]
    w.part = "home"                                                  # a very small house
    for e in (-1, 1):
        for i in range(4):
            w.plate(p(75 * e, 14 + 32 * i, 20), s, n, (28, 14, 112), JADE)
        for i in range(4):
            w.plate(p(e * (22 + 27 * i), 206 - 24 * i, 20), W.unit(v + s * e * 0.86), n, (32, 14, 134), RUBY)
    for i in range(4):
        for x in (-46, 46) if i in (1, 2) else (-46, 0, 46):
            w.plate(p(x, 14 + 32 * i, 74), n, s, (28, 12, 42), JADE)
    w.plate(p(0, 62, 72), n, v, (38, 10, 56), GOLD)
    p, n, v, s = P[6]
    w.part = "duck"
    ball(w, p(0, 58, 24), 64, s, GOLD, 27, 13, tall=1.25)
    ball(w, p(56, 148, 24), 41, v, GOLD, 23, 12)
    w.plate(p(108, 140, 24), v, s, (40, 14, 40), RUBY)
    w.plate(p(-84, 92, 24), W.unit(v + s), W.unit(v - s), (44, 13, 58), GOLD)


def folk(w):
    for j, (c, f) in enumerate(((np.array([-500.0, -560.0, 560.0]), np.array([-0.3, 0, -1.0])), (np.array([540.0, -560.0, 480.0]), np.array([-0.9, 0, 0.35])))):
        p, f, u, s = loose(c, UP, W.unit(f))
        t = (RUBY, JADE)[j]
        w.part = "coat"                                              # enormous coats
        for e in (-1, 1):
            limb(w, [p(0, 0, 26 * e), p(0, 60, 24 * e)], 24, W.BLUE, 32)
        ball(w, p(0, 128), 66, u, t, 31, 13, tall=1.25)
        for e in (-1, 1):
            w.rod([p(10, 168, 60 * e), p(50, 128, 86 * e), p(92, 134, 60 * e)], 34, 34, 36, t, normal=u)
            ball(w, p(104, 136, 56 * e), 19, u, GOLD, 19, 9)
        w.part = "hood"
        for r_, x in ((50, 6), (44, -22)):
            w.ring(p(x, 238), f, r_, 27, 17, 11, GOLD if x > 0 else t)
        ball(w, p(6, 236), 25, u, W.BLUE, 20, 8)
        w.part = "beam"
        w.ring(p(44, 268), f, 13, 18, 10, 7, GOLD)
        for q in range(5):
            for g in (0, math.tau / 3, 2 * math.tau / 3):
                r_ = 14 + 13 * q
                w.plate(p(86 + 46 * q, 268 - 6 * q + r_ * math.cos(g), r_ * math.sin(g)), u * math.cos(g) + s * math.sin(g), f, (10, 5, 40), GOLD)
    w.part = "sledge"
    p, f, u, s = loose(np.array([40.0, -680.0, 610.0]), W.unit(np.array([0, 0.93, 0.35])), X)
    for e in (-1, 1):
        w.rod([p(-150, 0, 52 * e), p(120, 0, 52 * e), p(168, 26, 52 * e), p(172, 60, 52 * e)], 14, 14, 58, RUBY, normal=s)
    for i in range(6):
        w.plate(p(-130 + 48 * i, 26), u, s, (38, 12, 128), JADE)
    for i in range(3):
        w.plate(p(-90 + 78 * i, 62), f, u, (74, 62, 54), GOLD if i % 2 else W.BLUE)


def build(w):
    scoop(w)
    folk(w)
    things(w)
    tunnel(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scoop", "dish", "cherry", "wafer", "face", "snow", "frost", "pipe", "niche", "fish", "pig", "rose", "corn", "cup", "home", "duck", "coat", "hood", "beam", "sledge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Bunting", "cytoplasm": ("Snowflake", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
