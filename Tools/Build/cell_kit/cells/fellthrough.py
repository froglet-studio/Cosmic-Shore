"""The space underneath a merry-go-round, with the horses going round on top."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "fellthrough"
SEED = 5141
NAME = "That Is Where They All Fall Through"
DESCRIPTION = "If you have ever dropped something at the fair, it is down here. The floor has a gap in it for every horse, so that the pole can go up and down, and the gap is as wide as a shoe. There are eleven shoes. They are all lefts, because of the way that it goes round. There is a mitten, and a good many teeth, and somebody's glasses, and a bear who was very much loved, and about nine pounds in pennies. The horses do not know. All that they know about is up and down. It is a big wheel that does it, with teeth, and fourteen iron arms, and every arm has a bend in it like an elbow, and the horse stands on the elbow. That is the whole secret of horses. The organ upstairs knows four tunes, and from down here you only get the thumps. A man called Walter comes down on a Monday with a torch and a bag. He puts everything on a table by the gate with a label on, and you can have it back if you can say what it is. Nobody has ever asked for the teeth. The core is a toffee apple. She had one lick and one bite, and then it went round a corner. That was in August. It has got hair on it now, and a ticket, and a wasp. It is stuck in the works, and it goes round when they do. Walter says that it is what is holding the whole thing up."
ORIGIN = {
    "maker": "one bite, one corner and a gap as wide as a shoe",
    "today": "if you let go of it on a corner then it goes down the gap",
    "needs": "the dim space under the turning floor of a merry-go-round, with a ring of planks overhead, painted horses going up and down on brass poles above it with their hooves through the gaps, iron arms with elbows in them reaching out from a big toothed wheel, light bulbs, trailer wheels with spokes, striped boards round the outside with daylight between them, a man with a torch and a bag, and on the grass a lot of left shoes, a bear, false teeth, glasses, a mitten, an upside down ice cream, a balloon caught under the floor, and in the middle a huge red toffee apple with a bite out of it, a stick, hair, a ticket and a wasp",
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


FL = -735.0; TOP = 190.0; NH = 10; CUT = 0.60


def apple(w):
    """She had one lick and one bite."""
    B = spot(FACE, -0.52, 0.10, 1.0)[1]
    def bite(d):
        s = W.unit(np.cross(UP, B)); a = math.atan2(d @ UP - B @ UP, d @ s); return 0.40 + 0.035 * abs(math.sin(4 * a))
    w.part = "toffee"
    def skin_(x, y, d):
        if math.acos(max(-1, min(1, float(d @ B)))) < bite(d):
            return None
        if 0.16 < x < 0.50 and 0.30 < y < 0.62 and abs(x - 0.33) > 0.035 and abs(y - 0.46) > 0.03:
            return W.BLUE                                            # it shines like a window
        return RUBY
    coat(w, skin_, 1650, 494)
    w.part = "bite"
    for d in W.fibonacci(1500):
        g = math.acos(max(-1, min(1, float(d @ B))))
        if g < bite(d) - 0.02:
            w.plate(d * (436 + 34 * (g / 0.42) ** 2), d, W.unit(np.cross(UP, d)), (37, 14, 48), W.BLUE)
    w.part = "skin at the edge"
    s = W.unit(np.cross(UP, B)); v = np.cross(B, s)
    for k in range(48):
        a = math.tau * k / 48; t = 0.41 + 0.045 * abs(math.sin(4 * a)); d = W.unit(B * math.cos(t) + (s * math.cos(a) + v * math.sin(a)) * math.sin(t)); w.plate(d * 512, d, W.unit(np.cross(B, d)), (22, 26, 26), GOLD)
    w.part = "toffee that ran"
    for k in range(26):
        a = math.tau * k / 26; L = 0.30 + 0.20 * abs(math.sin(2.3 * k)); w.rod([at(1.02 - L * t, a) * 512 for t in np.linspace(0, 1, 6)], 46, 20, 40, GOLD, normal=lambda p: W.unit(p), taper=lambda t: 1.0 - 0.35 * t)
    w.part = "stick"
    for y in range(7):
        w.ring(UP * (520 + 56 * y), UP, 40, 53, 18, 9, W.BLUE if y != 4 else JADE)
    w.part = "hair"
    r = np.random.default_rng(4)
    for k in range(9):
        x, y = ((0.62, -0.10), (0.42, -0.36), (0.05, 0.42), (-0.15, -0.50), (0.75, 0.30), (-0.70, -0.42), (0.10, -0.22), (0.30, 0.10), (-0.32, 0.66))[k]; g = float(r.uniform(0, 3)); w.rod([spot(FACE, x + 0.16 * t * math.cos(g) + 0.04 * math.sin(4 * t + k), y + 0.16 * t * math.sin(g), 520 + 26 * (1 - t * t))[0] for t in np.linspace(-1, 1, 9)], 9, 9, 22, JADE, normal=FACE)
    w.part = "ticket"
    c, n = spot(FACE, 0.36, -0.20, 528); u = W.unit(UP + X * 0.4); u = W.unit(u - n * (u @ n)); 
    for i in (-1, 0, 1):
        w.plate(c + np.cross(n, u) * 0 + u * 0 + np.cross(u, n) * 50 * i, n, u, (47, 12, 84), JADE)
    for i in range(-2, 3):
        w.plate(c + n * 10 + np.cross(u, n) * 24 * i, n, u, (11, 9, 40 if i % 2 else 54), RUBY)
    w.part = "wasp"
    c, n = spot(FACE, 0.02, 0.17, 556); s = W.unit(X - n * (X @ n))
    for j in range(5):
        w.ring(c + s * (26 * j - 30), s, (20, 30, 31, 25, 13)[j], 23, 12, 10, GOLD if j % 2 else W.BLUE)
    ball(w, c - s * 74, 23, n, GOLD, 15, 9)
    for e in (-1, 1):
        for q in range(2):
            w.plate(c + n * 42 + UP * e * 34 - s * (4 - 26 * q), W.unit(n + UP * -0.5 * e), W.unit(UP * e + s * (0.3 + 0.5 * q)), (27, 7, 74 - 18 * q), W.BLUE)
        w.rod([c - s * 88 + n * 8, c - s * 116 + n * 20 + UP * 15 * e], 6, 6, 18, RUBY, normal=n)


def horse(w, c, f, team, K=1.5):
    """The horses do not know."""
    s = np.cross(UP, f)
    def q(x, y, z=0.0):
        return c + (f * x + UP * y + s * z) * K
    def rod(pts, a, b, l, t, **k):
        w.rod(pts, a * K, b * K, l * K, t, **k)
    def plate(p, n, g, size, t):
        w.plate(p, n, g, tuple(K * z for z in size), t)
    t2 = GOLD if team != GOLD else RUBY; t3 = RUBY if team != RUBY else JADE
    w.part = "horse"
    rod([q(-74, 0), q(-30, -4), q(20, -2), q(70, 8)], 62, 72, 44, team, normal=UP)
    rod([q(74, 26), q(102, 74), q(112, 116)], 46, 36, 38, team, normal=f, taper=lambda t: 1.2 - 0.4 * t)
    rod([q(112, 122), q(150, 104), q(178, 84)], 34, 32, 30, team, normal=UP, taper=lambda t: 1.15 - 0.4 * t)
    for e in (-1, 1):
        plate(q(108, 148, 11 * e), f, UP, (11, 11, 24), team); plate(q(138, 118, 19 * e), s, UP, (13, 7, 13), t3)
        rod([q(62, -24, 20 * e), q(96 + 16 * e, -62, 20 * e), q(74 + 16 * e, -104, 20 * e)], 20, 20, 40, team, normal=s); rod([q(-66, -24, 20 * e), q(-88 - 16 * e, -70, 20 * e), q(-116 - 14 * e, -104, 20 * e)], 20, 20, 40, team, normal=s)
        plate(q(72 + 16 * e, -112, 20 * e), UP, f, (24, 16, 28), t2); plate(q(-118 - 14 * e, -112, 20 * e), UP, f, (24, 16, 28), t2)
    w.part = "mane and tail"
    for i in range(5):
        plate(q(60 + 11 * i, 58 + 20 * i), W.unit(-f + UP * 0.4), UP, (12, 26, 23), t2)
    rod([q(-84, 14), q(-124, 0), q(-136, -52)], 24, 22, 32, t2, normal=s)
    w.part = "saddle"
    plate(q(-10, 41), UP, f, (60, 12, 62), t3)
    for e in (-1, 1):
        plate(q(-10, 8, 38 * e), s, UP, (56, 9, 52), t3)


def works(w):
    """That is the whole secret of horses."""
    w.part = "big wheel"
    for R, t, b in ((560, GOLD, 34), (598, GOLD, 34)):
        n = int(math.tau * R / 74)
        for k in range(n):
            a = math.tau * k / n
            if math.sin(a) < 0.30:
                w.plate(on_(a, 92, R), UP, on_(a + math.pi / 2, 0, 1), (b, 38, 68), t)
    for k in range(56):
        a = math.tau * k / 56
        if math.sin(a) < 0.30:
            w.plate(on_(a, 92, 634), UP, on_(a, 0, 1), (32, 36, 32), RUBY)
    for k in range(NH):
        a = math.tau * (k + 0.5) / NH - math.pi / 2; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1); dy = 58 * math.sin(2.4 * k + 1); Y = 92
        if math.sin(a) > 0.75:
            continue
        w.part = "iron arm with an elbow"
        w.rod([o * 662 + UP * Y, o * 740 + UP * Y, o * 746 + UP * (Y + dy), o * 850 + UP * (Y + dy), o * 856 + UP * Y, o * 990 + UP * Y], 26, 26, 40, GOLD, normal=t); w.ring(o * 674 + UP * Y, o, 40, 26, 17, 12, RUBY)
        w.part = "pole"
        w.rod([on_(a, Y + dy + 24, 800), on_(a, 330 + dy, 800)], 18, 18, 58, GOLD, normal=o); w.rod([on_(a, 520 + dy, 800), on_(a, 745, 800)], 18, 18, 40, GOLD, normal=o)
        h = W.unit(t + (1.9 * np.sign(t[0]) * X if k in (3, 6) else 0.5 * np.sign(t[0]) * X)); horse(w, on_(a, 430 + dy, 800) - (UP * 40 + o * 40 if k in (3, 6) else 0 * o), h, (RUBY, GOLD, JADE, RUBY, JADE, RUBY, JADE, GOLD, RUBY, JADE)[k], 1.6)
    w.part = "floor from underneath"
    for j, r in enumerate((676, 730, 868, 924, 980)):
        n = int(math.tau * r / 92)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) < CUT:
                w.plate(on_(a, TOP, r), UP, on_(a + math.pi / 2, 0, 1), (49, 18, 87), JADE if j in (0, 4) and k % 2 else W.BLUE)
    for k in range(50):                                              # and a gap for every horse
        a = math.tau * (k + 0.5) / 50 - math.pi / 2
        if math.sin(a) < CUT and k % 5 != 2:
            w.plate(on_(a, TOP, 799), UP, on_(a + math.pi / 2, 0, 1), (76, 18, 88), W.BLUE)
    w.part = "edge of the roof"
    for k in range(44):
        a = math.tau * k / 44; o = on_(a, 0, 1)
        w.plate(on_(a, 846, 700), o, UP, (86, 16, 62), RUBY if k % 2 else W.BLUE); w.ring(on_(a, 795, 706), o, 17, 20, 15, 8, GOLD)
    for k in range(22):
        a = math.tau * (k + 0.5) / 22; o = on_(a, 0, 1); w.rod([on_(a, 900, 640), on_(a, 1040, 330), on_(a, 1100, 90)], 74, 14, 90, RUBY if k % 2 else W.BLUE, normal=UP, taper=lambda t: 1.35 - 1.1 * t)


def under(w):
    w.part = "striped board"
    n = 62
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.74:
            continue
        for j in range(6):
            y = -640 + 112 * j; r = min(1032, math.sqrt(1112 ** 2 - (abs(y) + 59) ** 2) - 14); w.plate(on_(a, y, r), on_(a, 0, 1), UP, (math.tau * r / n * 0.70, 16, 111), W.BLUE if k % 6 else JADE)
    w.part = "trailer wheel"
    for a in (0.10, math.pi - 0.10, -0.85, math.pi + 0.85):
        o = on_(a, 0, 1); c = on_(a, -500, 810); n = W.unit(o + on_(a + math.pi / 2, 0, 1) * 0.15); u, v = UP, np.cross(n, UP)
        w.ring(c, n, 206, 50, 28, 26, RUBY); w.ring(c, n, 176, 40, 20, 22, GOLD); w.ring(c, n, 42, 64, 24, 11, GOLD)
        for k in range(12):
            g = math.tau * k / 12; d = u * math.cos(g) + v * math.sin(g); w.rod([c + d * 58, c + d * 164], 18, 18, 50, W.BLUE, normal=n)
    w.part = "grass"
    r = np.random.default_rng(3)
    for d in W.fibonacci(520):
        if d[1] > 0.0:
            a = math.atan2(d[2], d[0]); R = 830 * math.sqrt(1 - d[1]); w.plate(on_(a, FL - 8, R), W.unit(UP + 0.05 * r.normal(0, 1, 3)), X, (70, 14, 62), W.BLUE if r.random() > 0.12 else JADE)
    for k in range(60):
        a = 2.39996 * k; R = 820 * math.sqrt((k + 0.5) / 60)
        for e in (-1, 0, 1):
            w.plate(on_(a, FL + 26, R) + X * 12 * e, Z, W.unit(UP + X * 0.4 * e), (9, 9, 50), JADE)


def shoe(w, c, f, team, k=1.0):
    s = np.cross(UP, f); w.plate(c + UP * 8 * k, UP, f, (56 * k, 14 * k, 150 * k), GOLD if team != GOLD else RUBY); w.rod([c - f * 48 * k + UP * 26 * k, c - f * 48 * k + UP * 78 * k], 54 * k, 52 * k, 26 * k, team, normal=f); w.plate(c + f * 22 * k + UP * 32 * k, UP, f, (54 * k, 32 * k, 84 * k), team)
    for i in range(3):
        w.plate(c + f * (6 + 20 * i) * k + UP * 54 * k, UP, s, (9 * k, 9 * k, 50 * k), W.BLUE if team != W.BLUE else JADE)


def dropped(w):
    w.part = "left shoe"
    for x, z, a, t, k in ((60, 800, 0.4, RUBY, 1.0), (-130, 690, 2.0, JADE, 0.9), (300, 640, -0.6, GOLD, 1.0), (-620, 350, 1.0, RUBY, 1.0), (640, 300, 2.6, JADE, 1.0), (-560, -380, 0.2, GOLD, 1.0), (520, -430, 1.4, RUBY, 1.0)):
        shoe(w, np.array([float(x), FL, float(z)]), on_(a, 0, 1), t, k * 1.1)
    w.part = "false teeth"
    c = np.array([230.0, FL + 40, 790.0])
    for e, y in ((-1, 0), (1, 58)):
        for k in range(9):
            g = math.pi * (k + 0.5) / 9; d = X * math.cos(g) + Z * math.sin(g); w.plate(c + d * 58 + UP * y, d, UP, (19, 15, 26), W.BLUE); w.plate(c + d * 56 + UP * (y + 24 * e), d, UP, (21, 24, 20), RUBY)
    w.part = "bear who was very much loved"
    c = np.array([440.0, FL + 30, 520.0]); f = W.unit(Z * 0.8 - X * 0.5); s = np.cross(UP, f); ball(w, c + UP * 60, 70, UP, GOLD, 26, 14); ball(w, c + UP * 168, 54, UP, GOLD, 24, 13)
    for e in (-1, 1):
        w.ring(c + UP * 214 + s * 44 * e, f, 17, 16, 12, 9, GOLD); w.rod([c + UP * 96 + s * 62 * e, c + UP * 60 + s * 108 * e + f * 20], 34, 34, 28, GOLD, normal=f); w.rod([c + UP * 10 + s * 40 * e + f * 40, c + UP * 4 + s * 60 * e + f * 104], 40, 38, 32, GOLD, normal=UP); w.plate(c + UP * 180 + s * 20 * e + f * 54, f, UP, (13, 10, 13), RUBY)
    w.plate(c + UP * 158 + f * 60, f, s, (20, 14, 28), RUBY)
    w.part = "upside down ice cream"
    c = np.array([-560.0, FL, 80.0])
    for j in range(5):
        w.ring(c + UP * (70 + 40 * j), UP, 54 - 11 * j, 37, 12, 12 - j, GOLD)
    w.ring(c + UP * 22, UP, 74, 34, 40, 15, JADE); w.ring(c + UP * 4, UP, 104, 10, 60, 17, JADE)
    w.part = "balloon under the floor"
    c = np.array([-690.0, -20.0, 330.0]); ball(w, c, 82, UP, JADE, 32, 12, tall=1.15); w.rod([c - UP * 104 + X * 14 * math.sin(5 * t) - UP * 340 * t for t in np.linspace(0, 1, 9)], 7, 7, 42, GOLD, normal=Z)
    w.part = "penny"
    r = np.random.default_rng(8)
    for k in range(30):
        a = 2.39996 * k + 0.8; w.ring(on_(a, FL + 10, 380 + 14 * k), UP, 15, 9, 13, 7, GOLD)
    w.part = "Walter"
    c = np.array([-430.0, FL, 560.0]); p, f, u, s = loose(c, UP, W.unit(X * 0.7 + Z * 0.45)); k = 1.15
    for e in (-1, 1):
        w.rod([p(0, 8, 34 * e), p(0, 130, 30 * e)], 52, 54, 42, W.BLUE, normal=f); w.plate(p(22, 10, 36 * e), u, f, (48, 20, 86), RUBY)
    for j in range(4):
        for e in (-1, 1):
            for g in (-1, 1):
                w.plate(p(26 * g, 156 + 37 * j, 31 * e), f, u, (58, 46, 34), JADE)
    ball(w, p(4, 338), 47, u, W.BLUE, 24, 13); w.ring(p(4, 372), UP, 50, 20, 18, 14, JADE); w.plate(p(4, 390), UP, f, (72, 14, 72), JADE); w.plate(p(66, 368), UP, s, (40, 9, 70), JADE)
    for e in (-1, 1):
        w.plate(p(52, 346, 17 * e), f, u, (12, 10, 15), RUBY)
    w.rod([p(54, 326, -32), p(60, 318, 0), p(54, 326, 32)], 20, 14, 24, GOLD, normal=f)
    w.rod([p(0, 276, 76), p(60, 236, 90), p(136, 262, 70)], 34, 34, 38, JADE, normal=u); w.rod([p(0, 276, -76), p(-10, 200, -98), p(0, 130, -96)], 34, 34, 38, JADE, normal=f)
    w.part = "torch"
    w.rod([p(140, 270, 66), p(210, 292, 56)], 28, 28, 36, GOLD, normal=u); w.ring(p(226, 298, 54), W.unit(f + u * 0.3), 28, 20, 14, 11, RUBY)
    w.part = "bag"
    c = p(0, 60, -110); ball(w, c, 58, UP, GOLD, 28, 13, tall=1.1); w.ring(c + UP * 66, UP, 24, 24, 14, 9, RUBY)


def build(w):
    apple(w)
    dropped(w)
    works(w)
    under(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "toffee", "bite", "skin at the edge", "toffee that ran", "stick", "hair", "ticket", "wasp", "horse", "mane and tail", "saddle", "big wheel", "iron arm with an elbow", "pole", "floor from underneath", "light bulb", "striped board", "trailer wheel", "grass", "left shoe", "false teeth", "bear who was very much loved", "upside down ice cream", "balloon under the floor", "penny", "Walter", "torch", "bag")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Horses", "membrane": "Horseshoes", "cytoplasm": ("Farriery", "braid"), "sky": "Nowherefast"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ladybird", "element": "Mass", "count": 2},
    {"species": "Badger", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Grasshopper", "element": "Space", "count": 4},
]
HIVES = []
