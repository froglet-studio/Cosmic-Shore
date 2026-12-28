"""A straight bit of road in the desert, outside Lancaster in California, at the end of the afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "singingroad"
SEED = 5382
NAME = "It Is a Very Good Tune and It Is Slightly Wrong"
DESCRIPTION = "In 2008 somebody cut grooves across a road, close together for a high note and far apart for a low one, so that when a car goes over them at fifty-five the whole car hums a tune. It is a famous tune, with galloping in it. It worked at once, and it was wrong. The man had measured the gaps, and he had not counted the grooves. So every note is a bit out, and it gets more out as it goes up. The people in the houses could hear it all night long, because everybody turned round and did it again. They wrote in. The road was filled up, and then other people wrote in, who had liked it, so it was done again two miles further out with nobody near it. They used the same measurements. The core is a small round car. It has been over it nine times and it thinks it might be the car."
ORIGIN = {
    "maker": "a road crew with a saw and a tune",
    "today": "keep to fifty-five and hum",
    "needs": "a round car as big as a hill with headlamps for eyes, its driver and a dog with their heads together behind the glass, a road that goes right round with grooves cut across it, five wires on tall poles with birds sitting on them like a tune, a man with a tape measure who has left something out, a man in a nightcap with a pillow round his head, houses with their windows lit, a lorry going much too fast, a tractor going much too slowly, a coyote singing along, a conductor on a box, a horn player, a steam roller with a tray of tar, a policeman with a notebook, a postman with a sack of letters, tall cactuses with their arms up, a tortoise in dark glasses, a sign with the speed on it, mountains with the sun going down behind them, and notes coming up off the road",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
SAND = -720.0


def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def car(w):
    """The core is a round car: roof, glass all round, a painted body, and a door in the front."""
    for k in range(-9, 10):
        lat = k * 0.163; R = math.cos(lat) * 490; n = max(5, int(math.tau * R / 80)); y = math.sin(lat)
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; d = np.array([math.cos(lat) * math.cos(a), y, math.cos(lat) * math.sin(a)]); near = min(abs((a - b + math.pi) % math.tau - math.pi) for b in (0.52, 2.62, 4.0, 5.4)); glass = 0.22 < y < 0.80 and near > 0.09; pillar = 0.22 < y < 0.80 and not glass; w.part = "glass of the car" if glass else "pillar of the car" if pillar else "roof of the car" if y > 0.7 else "body of the car"; w.plate(d * (484 if glass else 492), d, W.unit(np.cross(UP, d)), (76, 10 if glass else 18, math.tau * R / n - 5), W.BLUE if glass else GOLD if pillar else JADE)
    w.part = "line round the car"
    for q in range(50):
        a = math.tau * q / 50; d = W.unit(on_(a, 0.16, 1)); w.plate(d * 512, d, W.unit(np.cross(UP, d)), (30, 18, 56), GOLD)
    w.part = "headlamp"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, -0.06, 0.93])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 520; w.ring(c, d, 112, 62, 24, 24, GOLD); w.ring(c + d * 24, d, 82, 12, 32, 17, W.BLUE); w.ring(c + d * 24, d, 48, 12, 28, 10, W.BLUE); w.plate(c + d * 36 + u * 12 - s * 22 * e, d, u, (56, 18, 66), RUBY); w.part = "worried eyebrow of the car"
        for q in range(5):
            w.plate(c + d * 24 + s * (34 * q - 68) * 1.0 + u * (150 - 15 * (q - 2) * e), d, W.unit(s - u * 0.44 * e), (30, 20, 38), RUBY)
        w.part = "headlamp"
    w.part = "bumper that is trying to smile"
    for q in range(19):
        t = q / 18 * 2 - 1; d = W.unit(np.array([0.78 * t, -0.60 + 0.10 * t * t, 0.86 - 0.30 * t * t])); w.plate(d * 530, d, W.unit(np.array([1, 0.24 * t, -0.65 * t])), (46, 34, 44), W.BLUE)
    w.part = "number plate"; d = W.unit(np.array([0, -0.40, 0.92])); u = W.unit(UP - d * d[1]); c = d * 522
    for i in range(-2, 3):
        w.plate(c + X * 38 * i, d, u, (35, 14, 74), W.BLUE)
    for x in (-34.0, 34.0):
        for y, z, h, l in ((26, 0, 8, 34), (2, 0, 8, 30), (-24, 0, 8, 34)):
            w.plate(c + X * x + u * y + d * 13, d, X, (h, 10, l), RUBY)
        w.plate(c + X * (x - 15) + u * 14 + d * 13, d, u, (8, 10, 15), RUBY); w.plate(c + X * (x + 15) - u * 11 + d * 13, d, u, (8, 10, 15), RUBY)
    w.part = "handle of the door"; d = W.unit(np.array([-0.30, 0.03, 0.95])); w.plate(d * 516, d, X, (17, 24, 66), RUBY); w.part = "wiper"; d = W.unit(np.array([0.16, 0.36, 0.92])); w.plate(d * 508, d, W.unit(X * 0.9 + UP * 0.35), (9, 10, 190), RUBY)
    w.part = "wheel of the car"
    for x, z in ((-330.0, 330.0), (330.0, 330.0), (-300.0, -340.0), (300.0, -340.0)):
        c = np.array([x, SAND + 142, z]); w.ring(c, X, 112, 84, 40, 22, RUBY); w.ring(c, X, 62, 90, 20, 12, W.BLUE); w.plate(c, X, UP, (62, 98, 62), GOLD)


def inside(w):
    """The driver and the dog, seen through the front glass."""
    for x, T, H, name in ((-112.0, GOLD, RUBY, "driver"), (118.0, RUBY, RUBY, "dog in the car")):
        d = W.unit(np.array([x, 262.0, 420.0])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 512; w.part = name
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 7:
                    w.plate(c + s * 30 * i + u * 31 * j, d, u, (28, 15, 29), T)
        for e in (-1, 1):
            w.part = "eye of the " + ("driver" if x < 0 else "dog"); w.plate(c + s * 25 * e + u * 18 + d * 14, d, u, (24, 10, 27), W.BLUE); w.plate(c + s * (25 * e + (4 if x < 0 else -4)) + u * 15 + d * 23, d, u, (11, 9, 13), RUBY if x < 0 else GOLD)
        w.part = name
        if x < 0:
            for q in range(5):
                w.plate(c + s * 29 * (q - 2) + u * (82 - 4 * abs(q - 2)) + d * 5, d, s, (30, 16, 28), RUBY)
            w.plate(c - u * 22 + d * 13, d, s, (9, 10, 34), RUBY)
            for e in (-1, 1):
                w.plate(c + s * 92 * e - u * 78 + d * 6, d, s, (34, 15, 38), GOLD)
        else:
            for e in (-1, 1):
                w.plate(c + s * 86 * e + u * 22 + d * 8, d, W.unit(u + s * 0.22 * e), (34, 15, 98), GOLD)
            w.plate(c - u * 14 + d * 18, d, s, (24, 16, 32), W.BLUE); w.plate(c - u * 52 + d * 14, d, u, (24, 10, 44), GOLD)
    w.part = "steering wheel"; d = W.unit(np.array([-108.0, 176.0, 450.0])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for q in range(11):
        a = math.pi * q / 10; w.plate(d * 518 + s * 84 * math.cos(a) + u * (54 * math.sin(a) - 18), d, W.unit(-s * 84 * math.sin(a) + u * 54 * math.cos(a)), (13, 14, 24), JADE)


TUNE = (1.0, 1.0, 1.0, 1.35, 1.0, 1.0, 1.0, 1.35, 1.0, 1.0, 1.0, 1.35, 1.7, 2.0, 1.35, 1.0, 1.0, 1.0, 1.35, 1.7, 2.0, 1.7, 1.35, 1.0)


def road(w):
    w.part = "sand"; r = np.random.default_rng(8)
    for k in range(12):
        R = 30 + 72.0 * k; n = max(5, int(R * math.tau / 88))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n
            if not 470 < R < 800:
                w.plate(on_(a, SAND - 9 + 7 * math.sin(3 * a + k), R), UP, on_(a + 1.57, 0, 1), (68, 14, R * math.tau / n - 5), GOLD if r.uniform() < 0.24 else W.BLUE)
    w.part = "road"
    for k in range(4):
        R = 512 + 78.0 * k; n = int(R * math.tau / 96)
        for q in range(n):
            w.plate(on_(math.tau * q / n, SAND - 14, R), UP, on_(math.tau * q / n + 1.57, 0, 1), (74, 14, R * math.tau / n - 4), W.BLUE)
    w.part = "groove in the road"; a = 0.0; note = 0
    while a < math.tau - 0.03:
        gap = 0.030 * TUNE[note % len(TUNE)]
        for _ in range(4):
            if a < math.tau - 0.03:
                w.plate(on_(a, SAND, 548), UP, on_(a, 0, 1), (7, 10, 128), RUBY); w.plate(on_(a, SAND, 708), UP, on_(a, 0, 1), (7, 10, 128), RUBY)
            a += gap
        note += 1
    w.part = "white line"
    for q in range(40):
        a = math.tau * q / 40; w.plate(on_(a, SAND + 1, 628), UP, on_(a + 1.57, 0, 1), (14, 11, 54), GOLD)


def wires(w):
    """Five wires in front of the sky, with the tune sitting on them."""
    def at_(t, k):
        return np.array([-800 + 1600 * t, 650 - 50 * k + 130 * math.sin(math.pi * t) - 26 * math.sin(math.tau * t) ** 2, 250 + 90 * math.sin(math.pi * t)])
    w.part = "wire on the poles"
    for k in range(5):
        for q in range(26):
            A, B = at_(q / 26, k), at_((q + 1) / 26, k); w.plate((A + B) / 2, Z, W.unit(B - A), (6, 6, np.linalg.norm(B - A) - 3), W.BLUE)
    w.part = "tall pole"
    for t, low in ((0.03, SAND), (0.97, SAND)):
        p = at_(t, 2); w.rod([np.array([p[0], low, p[2] - 14]), np.array([p[0], p[1] + 120, p[2] - 14])], 26, 26, 74, GOLD, normal=Z); w.plate(np.array([p[0], p[1] + 84, p[2]]), Z, X, (17, 17, 124), GOLD)
    for q, k in enumerate((4, 4, 4, 2, 4, 4, 4, 2, 3, 2, 1, 0, 2, 1, 3)):
        t = 0.09 + 0.82 * q / 14; p = at_(t, k) + UP * 40 + Z * 6; T = (RUBY, JADE, RUBY, GOLD)[q % 4]; w.part = "bird sitting on the tune"; g = W.unit(X * (1 if q % 3 else -1) + UP * 0.35); w.plate(p, Z, g, (56, 46, 78), T); w.plate(p + g * 48 + UP * 25, Z, X, (42, 42, 42), T); w.plate(p + g * 74 + UP * 28, Z, g, (12, 12, 26), GOLD if T != GOLD else RUBY); w.plate(p - g * 62 - UP * 14, Z, g, (25, 14, 56), T); w.plate(p + g * 50 + UP * 31 + Z * 25, Z, UP, (12, 8, 12), W.BLUE)


def cactus(w, c, k, e):
    w.part = "cactus with its arms up"
    for x, y0, y1, n in ((0, 0, 230, 8), (62 * e, 96, 190, 6), (-60 * e, 130, 208, 6)):
        w.ring(c + X * x * k + UP * (y0 + y1) / 2 * k, UP, (27 if x == 0 else 17) * k, (y1 - y0) * k, 11, n, JADE); w.plate(c + X * x * k + UP * (y1 + 7) * k, UP, X, ((38 if x == 0 else 25) * k, 13, (38 if x == 0 else 25) * k), RUBY)
        if x:
            w.plate(c + X * x * 0.6 * k + UP * (y0 + 7) * k, UP, X, (24 * k, 24 * k, 42 * k), JADE)


def people(w):
    y = SAND + 4; w.part = "man with a tape measure"; c = np.array([-130.0, y, 610.0]); folk(w, c, W.unit(np.array([0.9, -0.0, 0.3])), GOLD, 0.95, JADE, ((0.9, 0.3), (0.9, 0.2)), JADE); w.part = "tape measure"
    for q in range(9):
        w.plate(c + np.array([62.0 + 27 * q, 12, 24]), UP, X, (17, 7, 25), RUBY if q % 2 else GOLD)
    w.part = "conductor on a box"; c = np.array([10.0, y, 400.0]); w.plate(c + UP * 24, UP, X, (66, 46, 66), RUBY); folk(w, c + UP * 48, W.unit(np.array([-0.2, 0, -1.0])), RUBY, 1.0, GOLD, ((0.9, 1.2), (0.9, 1.0)), W.BLUE); w.plate(c + np.array([52.0, 170, -34]), Z, W.unit(X + UP), (6, 6, 62), W.BLUE); w.part = "horn player"; c = np.array([170.0, y, 440.0]); f = W.unit(np.array([-0.7, 0, 0.6])); folk(w, c, f, JADE, 1.0, GOLD, ((0.9, 0.5), (0.8, 0.5)), RUBY); w.ring(c + f * 58 + UP * 82, np.cross(UP, f), 25, 11, 9, 10, GOLD)
    for q in range(4):
        w.ring(c + f * (72 + 11 * q) + UP * (110 + 5 * q), f, 9 + 8 * q, 11, 7, 7 + 2 * q, GOLD)
    w.part = "policeman with a notebook"; c = np.array([-420.0, y, 720.0]); f = W.unit(np.array([0.6, 0, 0.6])); folk(w, c, f, RUBY, 1.05, GOLD, ((0.8, 0.3), (0.6, 0.3)), RUBY); w.plate(c + f * 50 + UP * 84, W.unit(UP - f * 0.6), np.cross(UP, f), (30, 7, 40), W.BLUE)
    w.part = "postman with a sack of letters"; c = np.array([540.0, y, 580.0]); f = W.unit(np.array([-0.5, 0, 0.8])); folk(w, c, f, JADE, 1.0, GOLD, ((0.3, 0.5), (0.5, 0.1)), JADE); orb(w, c - f * 44 + UP * 66, 40, 22, GOLD, 10); w.part = "letter about the noise"; r = np.random.default_rng(4)
    for q in range(16):
        w.plate(c + np.array([r.uniform(-130, 130), r.uniform(4, 46) if q < 9 else r.uniform(130, 330), r.uniform(20, 150)]), W.unit(r.normal(size=3) * 0.5 + Z), W.unit(X + 0.3 * UP * r.normal()), (27, 5, 39), W.BLUE if q % 4 else RUBY)


def houses(w):
    for m, (a, T, U) in enumerate(((2.72, RUBY, GOLD), (3.05, GOLD, RUBY), (0.32, GOLD, RUBY))):
        o = on_(a, 0, 1); f = W.unit(-0.35 * o + Z * 0.8); s = W.unit(np.cross(UP, f)); c = on_(a, SAND + 4, 905) + f * 10; w.part = "house by the road"
        for i in range(-2, 3):
            for j in range(4):
                if (abs(i) == 1 and j == 2) or (i == 0 and j < 2):
                    continue
                w.plate(c + s * 46 * i + UP * (26 + 50 * j), f, UP, (43, 16, 47), T)
        for k in range(4):
            for e in (-1, 1):
                w.plate(c + s * (126 - 32 * k) * e * 0.98 + UP * (222 + 25 * k), W.unit(UP + s * e * 0.8), f, (40, 14, 92), U)
        w.part = "lit window of a house"
        for e in (-1, 1):
            w.plate(c + s * 46 * e + UP * 126 - f * 6, f, UP, (34, 9, 38), GOLD if T != GOLD else W.BLUE)
        if m == 0:
            w.part = "man in a nightcap"; p = c + UP * 278 + f * 40; orb(w, p, 40, 26, GOLD, 11)
            for e in (-1, 1):
                w.plate(p + s * 14 * e + f * 42 + UP * 6, f, s, (7, 9, 21), RUBY)
            w.plate(p - UP * 17 + f * 42, f, s, (10, 9, 25), RUBY); w.part = "pillow round his head"
            for q in range(9):
                b = -0.5 + 4.14 * q / 8; w.plate(p + (s * math.cos(b) + UP * math.sin(b)) * 63, f, s * -math.sin(b) + UP * math.cos(b), (34, 44, 31), W.BLUE)
            w.part = "man in a nightcap"
            for q in range(5):
                w.plate(p + UP * (92 + 17 * q) + s * 7 * q * q * 0.5, f, UP, (46 - 8 * q, 32 - 4 * q, 17), RUBY)
            w.plate(p + UP * 170 + s * 66, f, UP, (19, 19, 19), GOLD)


def traffic(w):
    y = SAND + 4; w.part = "lorry going much too fast"; a = 0.78; c = on_(a, y, 860); g = W.unit(on_(a + 1.57, 0, 1)); s = np.cross(UP, g)
    c = np.array([700.0, y, 380.0]); g = W.unit(np.array([-0.55, 0, 0.8])); s = np.cross(UP, g)
    for i in range(4):
        for j in range(3):
            for e in (-1, 1):
                w.plate(c - g * (18 + 40 * i) + UP * (52 + 37 * j) + s * 44 * e, s, g, (34, 11, 37), RUBY if j != 1 else W.BLUE)
        w.plate(c - g * (18 + 40 * i) + UP * 150, UP, g, (94, 12, 37), RUBY)
    w.plate(c + g * 40 + UP * 74, g, UP, (84, 62, 80), RUBY); w.plate(c + g * 74 + UP * 92, g, UP, (66, 9, 34), W.BLUE); w.plate(c + g * 74 + UP * 46, g, s, (17, 12, 70), GOLD)
    for i in (-120, -70, 42):
        for e in (-1, 1):
            w.ring(c + g * i + UP * 20 + s * 46 * e, s, 18, 17, 9, 8, W.BLUE)
    w.part = "dust behind the lorry"
    for q in range(4):
        p = c - g * (196 + 30 * q) + UP * (40 + 16 * (q % 2))
        if np.linalg.norm(p) < 1120:
            orb(w, p, 34 - 3 * q, 14, GOLD, 9)
    w.part = "tractor going much too slowly"; c = np.array([-640.0, y, 520.0]); g = W.unit(np.array([0.8, 0, 0.45])); s = np.cross(UP, g); w.plate(c + g * 34 + UP * 62, UP, g, (46, 46, 88), JADE); w.plate(c + g * 80 + UP * 62, g, UP, (46, 8, 42), GOLD); w.plate(c - g * 34 + UP * 74, UP, g, (52, 20, 40), JADE); w.rod([c + g * 52 + UP * 88, c + g * 52 + UP * 142], 11, 11, 24, RUBY, normal=s)
    for e in (-1, 1):
        w.ring(c - g * 34 + UP * 50 + s * 46 * e, s, 42, 22, 14, 14, RUBY); w.ring(c + g * 66 + UP * 26 + s * 34 * e, s, 19, 17, 10, 9, RUBY)
    folk(w, c - g * 34 + UP * 84, g, GOLD, 0.7, JADE, ((0.8, 0.4), (0.8, 0.4)), GOLD); w.part = "steam roller"; c = np.array([800.0, y, 90.0]); g = W.unit(np.array([-0.2, 0, 1.0])); s = np.cross(UP, g); w.ring(c + g * 88 + UP * 44, s, 40, 92, 12, 14, W.BLUE); w.plate(c + UP * 76, UP, g, (66, 60, 116), GOLD); w.rod([c + g * 40 + UP * 106, c + g * 40 + UP * 186], 21, 21, 38, GOLD, normal=s)
    for e in (-1, 1):
        w.ring(c - g * 46 + UP * 50 + s * 54 * e, s, 44, 25, 14, 14, W.BLUE)
    w.part = "tray of tar"; w.plate(c + np.array([-120.0, 14, 80]), UP, X, (62, 20, 84), RUBY)


def rest(w):
    y = SAND + 4; w.part = "coyote singing along"; c = np.array([-560.0, y, 710.0]); g = W.unit(np.array([0.8, 0, 0.5])); s = np.cross(UP, g); w.plate(c + UP * 38 - g * 12, W.unit(g + UP * 0.8), W.unit(UP + g * 0.5), (38, 34, 82), GOLD); w.plate(c + g * 22 + UP * 92, W.unit(g + UP * 0.2), W.unit(UP + g * 0.5), (31, 30, 40), GOLD); w.plate(c + g * 33 + UP * 124, s, W.unit(UP + g * 0.6), (17, 17, 44), GOLD); w.plate(c + g * 48 + UP * 108, s, W.unit(UP + g * 1.3), (9, 15, 32), GOLD)
    for e in (-1, 1):
        w.plate(c + g * 2 + UP * 114 + s * 11 * e, g, W.unit(UP - g), (12, 9, 32), RUBY); w.plate(c + g * 22 + UP * 24 + s * 11 * e, g, UP, (11, 11, 48), GOLD)
    w.plate(c - g * 60 + UP * 10, UP, g, (18, 15, 62), GOLD); cactus(w, np.array([-770.0, y, 330.0]), 1.15, 1); cactus(w, np.array([420.0, y, 790.0]), 0.8, -1); cactus(w, np.array([860.0, y, 300.0]), 0.95, -1); cactus(w, np.array([-330.0, y, 860.0]), 0.62, 1); w.part = "tortoise in dark glasses"; c = np.array([30.0, y + 6, 880.0]); g = W.unit(np.array([0.7, 0, 0.7])); s = np.cross(UP, g)
    for R, m in ((12, 4), (32, 9), (48, 13)):
        for q in range(m):
            a = math.tau * q / m; w.plate(c + g * R * 1.12 * math.cos(a) + s * R * math.sin(a) + UP * (52 - 0.012 * R * R), W.unit(UP + (g * math.cos(a) + s * math.sin(a)) * 0.017 * R), g, (20, 11, 20), JADE if q % 2 else RUBY)
    w.plate(c + g * 74 + UP * 40, UP, g, (24, 24, 34), JADE); w.plate(c + g * 90 + UP * 46, g, s, (13, 9, 34), RUBY); w.part = "sign with the speed on it"; c = np.array([-560.0, -330.0, 560.0]); w.plate(c - UP * 230, Z, UP, (13, 13, 310), W.BLUE); w.ring(c, Z, 58, 13, 17, 18, RUBY); w.plate(c, Z, UP, (92, 9, 92), W.BLUE)
    for x in (-21.0, 21.0):
        for q, h in enumerate((27, 2, -25)):
            w.plate(c + np.array([x, h, 11]), Z, X, (7, 9, 26), RUBY)
        w.plate(c + np.array([x - 11, 15, 11]), Z, UP, (7, 9, 17), RUBY); w.plate(c + np.array([x + 11, -12, 11]), Z, UP, (7, 9, 17), RUBY)
    w.part = "note coming up off the road"
    for q in range(18):
        a = 0.25 + 2.65 * q / 17; p = on_(a, -560 + 150 * (q % 3) + 40 * math.sin(2 * q), 700 - 20 * (q % 3)); T = (RUBY, GOLD, JADE)[q % 3]; o = W.unit(on_(a, 0, 1) + Z * 0.6); s = W.unit(np.cross(UP, o)); w.plate(p, o, W.unit(s + UP * 0.35), (24, 13, 33), T); w.plate(p + s * 14 + UP * 40, o, UP, (7, 7, 80), T); w.plate(p + s * 27 + UP * 74, o, W.unit(s - UP * 0.8), (13, 7, 31), T)
    w.part = "mountain at the end of the road"
    for b, R, h in ((3.75, 960, 520), (4.25, 990, 640), (4.75, 980, 560), (5.30, 970, 690), (5.75, 960, 480)):
        for j in range(9):
            for i in range(-(8 - j) // 1, 9 - j):
                a = b + 0.052 * i * (1 + 0.02 * j); p = on_(a, SAND + 40 + j * h / 9, R - 25 * j)
                if np.linalg.norm(p) < 1135:
                    w.plate(p, on_(a, 0, 1), UP, (48, 13, h / 9 - 4), RUBY if j > 6 else W.BLUE if (i + j) % 3 else GOLD)
    w.part = "sun going down"; c = np.array([610.0, 330.0, -560.0]); f = W.unit(-c + Z * 600)
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for k in range(5):
        for q in range(max(1, int(6.3 * k))):
            a = math.tau * q / max(1, int(6.3 * k)); w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 40 * k, f, u, (37, 13, 37), GOLD)


def build(w):
    car(w)
    inside(w)
    road(w)
    wires(w)
    people(w)
    houses(w)
    traffic(w)
    rest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glass of the car", "pillar of the car", "roof of the car", "body of the car", "line round the car", "headlamp", "worried eyebrow of the car", "bumper that is trying to smile", "number plate", "handle of the door", "wiper", "wheel of the car", "driver", "eye of the driver", "dog in the car", "eye of the dog", "steering wheel", "sand", "road", "groove in the road", "white line", "wire on the poles", "tall pole", "bird sitting on the tune", "cactus with its arms up", "man with a tape measure", "tape measure", "conductor on a box", "horn player", "policeman with a notebook", "postman with a sack of letters", "letter about the noise", "house by the road", "lit window of a house", "man in a nightcap", "pillow round his head", "lorry going much too fast", "dust behind the lorry", "tractor going much too slowly", "steam roller", "tray of tar", "coyote singing along", "tortoise in dark glasses", "sign with the speed on it", "note coming up off the road", "mountain at the end of the road", "sun going down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "Wildwest", "cytoplasm": ("Downhillfast", "streams"), "sky": "Saguaro"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Geococcyx", "element": "Mass", "count": 2},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Drongo", "element": "Charge", "count": 3},
    {"species": "Lyrebird", "element": "Space", "count": 3},
]
HIVES = []
