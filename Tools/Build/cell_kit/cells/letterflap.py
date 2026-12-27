"""The hall of a small house, from the mat, at ten past nine in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "letterflap"
SEED = 5391
NAME = "He Only Wants to Know If Anybody Is In"
DESCRIPTION = "The bell has gone twice. Everybody in the house is standing very still, because nobody is dressed. Then the flap goes up, and there is somebody looking in. It is the postman. He has a parcel, and it will not go through, and he would like a signature. He can see the bottom half of the stairs and an umbrella. He can see that the kettle is on. He says hello. The dog has been waiting for this all of its life. It has thought about that hand every night. The cat is on the third stair and has decided to know nothing about it. The core is the postman. He can hear somebody breathing. He is going to leave a card that says you were out."
ORIGIN = {
    "maker": "a family with nothing on its feet",
    "today": "nobody move",
    "needs": "a postman's face filling the letterbox from one side to the other, his fingers holding up the flap, a front door with panels and a chain and a bolt and a big lock with the key in it, two panes of coloured glass, a mat with letters on it, a newspaper half way in, a small dog in the air with all four feet off the floor, a cat on the third stair with its eyes shut, a father in a towel, a mother with a toothbrush, a girl with one sock, a grandmother behind the coats, coats on hooks, umbrellas in a pot, boots, a telephone off its hook, a clock, a picture that is not straight, a plant that wants water, a spider in the letterbox who has been put out, a ball, and the corner of a very large parcel",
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
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def postman(w):
    N = 440
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.part = "postman" if d[2] > 0 else "back of the postman"; w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.01 * X), (58, 13, 58), GOLD if d[2] > 0 else W.BLUE)
    w.part = "eye of the postman"
    for e in (-1, 1):
        d = W.unit(np.array([0.40 * e, 0.13, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 510; w.ring(c, d, 96, 24, 26, 22, RUBY); w.ring(c + d * 8, d, 62, 14, 32, 15, W.BLUE); w.plate(c + d * 18 - s * 16 * e - u * 14, d, u, (66, 18, 72), JADE); w.plate(c + d * 30 - s * 16 * e - u * 14, d, u, (32, 14, 36), RUBY); w.part = "eyebrow of the postman"
        for q in range(6):
            t = q / 2.5 - 1; w.plate(c + s * 92 * t + u * (138 - 26 * t * t + 14 * e * t) + d * 8, d, W.unit(s - u * 0.55 * t), (34, 30, 38), RUBY)
        w.part = "eye of the postman"
    w.part = "nose of the postman"; orb(w, np.array([0, -70.0, 540.0]), np.array([84, 96, 92]), 56, GOLD, 14); w.part = "moustache of the postman"
    for e in (-1, 1):
        for q in range(7):
            for k in range(2):
                t = q / 6; p = W.unit(np.array([(0.06 + 0.62 * t) * e, -0.36 - 0.075 * k - 0.10 * math.sin(math.pi * t) + 0.16 * t * t, 0.90 - 0.40 * t * t])); w.plate(p * (536 - 18 * t), p, W.unit(X * e * (1 - 0.3 * t) + UP * (0.6 * t - 0.3)), (44 * (1 - 0.45 * t), 34, 52), RUBY)


SX, SY = 540.0, 330.0


def door(w):
    """The door is a wall across the way in; the letterbox is a wide slot in it and the postman is the other side."""
    w.part = "front door"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, y = 92.0 * i, 84.0 * j; panel = 4 <= abs(j) <= 7 and 1 <= abs(i) <= 4; p = np.array([x, y, 520.0 - 14 * panel]); glass = panel and j > 0
            if abs(y) < SY + 62 and abs(x) < 720 or np.linalg.norm(p) > 1095:
                continue
            w.part = "coloured glass" if glass else "front door"; w.plate(p, Z, UP, (86, 12 if glass else 24, 79), (GOLD, JADE, RUBY)[(i + j) % 3] if glass else JADE if panel else W.BLUE)
    w.part = "edge of the letterbox"; P = []
    for q in range(20):
        P += [(np.array([-SX + 2 * SX * (q + 0.5) / 20, SY, 530]), X, UP), (np.array([-SX + 2 * SX * (q + 0.5) / 20, -SY, 530]), X, -UP)]
    for q in range(9):
        P += [(np.array([SX + 30, -SY + 2 * SY * (q + 0.5) / 9, 530]), UP, X), (np.array([-SX - 30, -SY + 2 * SY * (q + 0.5) / 9, 530]), UP, -X)]
    for c, g, o in P:
        w.plate(c, W.unit(Z + o * -0.4), g, (54, 30, 60 if abs(g[0]) else 67), GOLD); w.plate(c + o * 46 + Z * 9, Z, g, (22, 18, 56), GOLD)
    w.part = "side of the door"
    for e in (-1, 1):
        for j in range(-3, 4):
            w.plate(np.array([(SX + 118) * e, 88.0 * j, 512.0]), Z, UP, (90, 24, 82), W.BLUE)
    w.part = "flap"; f = W.unit(np.array([0, -0.62, 0.78])); u = np.cross(f, X)
    for i in range(-5, 6):
        for k in range(2):
            w.plate(np.array([98.0 * i, SY + 26 + 0, 600]) + W.unit(np.array([0, 0.78, 0.62])) * (52 + 74 * k), f, X, (70, 14, 93), GOLD if k else RUBY)
    w.part = "finger holding up the flap"
    for q in range(4):
        c = np.array([-400.0 + 84 * q, SY - 8 - 7 * abs(q - 1.5), 560.0]); w.plate(c + UP * 10, UP, Z, (66, 50, 116), GOLD); w.plate(c + UP * 34 + Z * 64, W.unit(UP + Z), W.unit(Z - UP), (62, 34, 50), GOLD); w.plate(c + UP * 66 + Z * 70, W.unit(UP + Z), W.unit(Z - UP), (34, 9, 36), W.BLUE)
    w.part = "bolt and lock"; c = np.array([700.0, 380.0, 560.0]); w.plate(c, Z, X, (62, 26, 130), GOLD); w.rod([c + Z * 26 - X * 20, c + Z * 26 + X * 100], 27, 27, 58, RUBY, normal=Z); c = np.array([-700.0, 400.0, 560.0]); w.plate(c, Z, UP, (110, 30, 130), GOLD); w.ring(c + Z * 38 + UP * 22, Z, 30, 40, 15, 11, RUBY); w.plate(c + Z * 40 - UP * 38, Z, UP, (13, 60, 34), RUBY); w.part = "chain on the door"
    for q in range(13):
        t = q / 12; p = np.array([700 - 320 * t, 470 - 74 * math.sin(math.pi * t), 610.0]); w.ring(p, Z if q % 2 else UP, 19, 8, 7, 8, GOLD)


def mat(w):
    r = np.random.default_rng(3); w.part = "floor of the hall"
    for i in range(-6, 7):
        for k in range(4):
            p = np.array([98.0 * i, -680.0, 560.0 + 92 * k])
            if np.linalg.norm(p) < 1115:
                w.plate(p, UP, X, (87, 14, 93), W.BLUE if (i + k) % 2 else RUBY)
    w.part = "door mat"
    for i in range(-14, 15):
        w.plate(np.array([22.0 * i, -660.0, 690.0]), UP, Z, (17, 26, 210), GOLD if abs(i) < 13 else JADE)
    w.part = "letter on the mat"
    for q in range(11):
        c = np.array([-250.0 + 50 * q, -634.0 + 8 * (q % 3), 640.0 + 40 * ((q * 2) % 5)]); g = W.unit(np.array([math.cos(1.9 * q), 0, math.sin(1.9 * q)])); h = np.cross(UP, g); w.plate(c, UP, g, (62, 6, 92), W.BLUE); w.plate(c + UP * 6 + g * 30 + h * 18, UP, g, (16, 6, 19), RUBY)
        for m in range(2):
            w.plate(c + UP * 6 - g * 12 - h * 9 * (2 * m - 1), UP, g, (5, 6, 42), GOLD)
    w.part = "newspaper half way in"; c = np.array([330.0, -300.0, 640.0]); w.rod([c - Z * 90 + UP * 20, c + Z * 90 - UP * 60], 84, 66, 60, W.BLUE, normal=UP); w.part = "corner of a very large parcel"; c = np.array([400.0, -230.0, 500.0])
    for i in range(2):
        for j in range(2):
            w.plate(c + np.array([76.0 * i, 76.0 * j - 40, 20]), Z, UP, (72, 40, 72), JADE)
    w.plate(c + np.array([38.0, -2, 44]), Z, UP, (13, 10, 150), RUBY); w.plate(c + np.array([38.0, -2, 45]), Z, X, (13, 9, 150), RUBY)


def dog(w):
    """In the air, all four feet off the floor, all its teeth out."""
    c = np.array([-330.0, -330.0, 800.0]); g = W.unit(np.array([0.55, 0.72, -0.42])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "small dog in the air"; w.plate(c, u, g, (74, 72, 128), RUBY); h = c + g * 102 + u * 30; w.plate(h, u, g, (70, 66, 66), RUBY); w.plate(h + g * 56 + u * 6, u, g, (38, 22, 56), RUBY); w.plate(h + g * 48 - u * 26, u, W.unit(g - u * 0.6), (32, 13, 48), RUBY); w.plate(h + g * 86 + u * 14, g, s, (20, 13, 25), W.BLUE)
    for e in (-1, 1):
        w.plate(h + s * 26 * e + u * 50 - g * 12, g, W.unit(u + s * 0.3 * e), (25, 13, 48), GOLD); w.plate(h + g * 32 + s * 20 * e + u * 36, u, g, (18, 9, 18), W.BLUE)
        for m, k in ((44, 0.7), (-50, -0.8)):
            w.plate(c + g * m + s * 30 * e - u * 58, s, W.unit(-u + g * k), (20, 20, 66), RUBY)
        for q in range(3):
            w.plate(h + g * (40 + 14 * q) + s * 13 * e - u * 8, s, u, (8, 7, 15), W.BLUE)
    w.plate(c - g * 78 + u * 34, s, W.unit(u - g * 0.6), (15, 15, 66), GOLD); w.part = "ball"; orb(w, np.array([60.0, -600.0, 820.0]), 50, 30, JADE, 12)


def stairs(w):
    w.part = "stair"
    for q in range(7):
        y = -590.0 + 104 * q; p = np.array([-700.0 - 6 * q, y, 800.0 - 26 * q])
        for k in range(2):
            c = p + np.array([-70.0 * k + 40, 0, -8.0 * q])
            if np.linalg.norm(c) < 1105:
                w.plate(c, UP, Z, (68, 22, 150), RUBY if k == 0 else GOLD); w.plate(c - UP * 46, X, Z, (74, 12, 146), W.BLUE)
    w.part = "cat on the third stair"; c = np.array([-655.0, -330.0, 740.0]); f = W.unit(np.array([0.7, 0, 0.6])); s = np.cross(UP, f); orb(w, c, np.array([62, 46, 60]), 34, JADE, 12); h = c + f * 58 + UP * 30; w.plate(h, UP, f, (58, 52, 52), JADE)
    for e in (-1, 1):
        w.plate(h + s * 19 * e + UP * 38, f, W.unit(UP + s * 0.3 * e), (22, 13, 30), JADE); w.plate(h + f * 30 + s * 15 * e + UP * 6, f, s, (5, 7, 20), RUBY)
    w.rod([c - f * 50 - UP * 20, c - f * 40 + s * 70 - UP * 26, c + f * 30 + s * 86 - UP * 26], 21, 21, 34, JADE, normal=UP)


def household(w):
    y = -665.0; w.part = "father in a towel"; c = np.array([620.0, y, 640.0]); f = W.unit(np.array([-0.8, 0, 0.5])); folk(w, c, f, GOLD, 1.6, GOLD, ((0.6, 1.0), (0.6, 0.3)), RUBY); w.ring(c + UP * 66, UP, 48, 74, 14, 14, W.BLUE); w.part = "mother with a toothbrush"; c = np.array([730.0, y + 40, 460.0]); folk(w, c, W.unit(np.array([-0.7, 0, 0.7])), JADE, 1.55, RUBY, ((0.8, 0.9), (0.3, 0.1)), RUBY); w.plate(c + np.array([-54.0, 176, 60]), Z, W.unit(X + UP * 0.2), (8, 8, 66), W.BLUE); w.part = "girl with one sock"; c = np.array([500.0, y, 790.0]); folk(w, c, W.unit(np.array([-0.5, 0, 0.8])), RUBY, 1.05, GOLD, ((0.5, 0.2), (0.7, 0.9)), JADE); w.plate(c + np.array([-50.0, 160, 40]), Z, UP, (17, 9, 44), JADE); w.plate(c + np.array([-42.0, 136, 40]), Z, X, (17, 9, 30), JADE)
    w.part = "coat on a hook"
    for q in range(5):
        c = np.array([770.0 - 4 * q * q, 210.0, 420.0 + 104 * q]); T = (RUBY, JADE, GOLD, W.BLUE, RUBY)[q]
        if np.linalg.norm(c) < 1100:
            for m in range(4):
                w.plate(c + np.array([-14.0, 30 - 74 * m, 0]), X, UP, (62 + 11 * m, 34, 70), T)
            w.plate(c + UP * 88, UP, X, (14, 14, 66), GOLD)
    w.part = "grandmother behind the coats"; c = np.array([742.0, 160.0, 690.0]); orb(w, c, 46, 28, GOLD, 11)
    for e in (-1, 1):
        w.ring(c + np.array([-44.0, 6, 20.0 * e]), X, 16, 8, 6, 9, RUBY)
    w.ring(c + UP * 48, UP, 26, 20, 12, 9, W.BLUE); w.part = "umbrella in a pot"; c = np.array([-560.0, y, 600.0]); w.ring(c + UP * 54, UP, 44, 104, 12, 13, JADE)
    for q in range(3):
        g = W.unit(UP + on_(2.1 * q, 0, 0.28)); w.rod([c + UP * 90, c + UP * 90 + g * 150], 25, 25, 48, (RUBY, GOLD, W.BLUE)[q], normal=Z, taper=lambda t: 1 - 0.6 * t); w.ring(c + UP * 90 + g * 176, Z, 17, 9, 9, 8, GOLD)
    w.part = "boot"
    for x, z in ((330.0, 860.0), (400.0, 850.0)):
        w.ring(np.array([x, y + 62, z]), UP, 27, 88, 11, 9, GOLD); w.plate(np.array([x, y + 20, z - 28]), UP, Z, (48, 34, 88), GOLD)
    w.part = "telephone off its hook"; c = np.array([-770.0, 330.0, 560.0]); w.plate(c, X, UP, (90, 46, 124), RUBY); w.ring(c + X * 34 - UP * 14, X, 32, 11, 12, 11, W.BLUE); p = c + np.array([52.0, -210, 60]); w.plate(p, Z, W.unit(UP + X * 0.4), (26, 26, 116), RUBY)
    for q in range(9):
        w.ring(c + np.array([34.0 + 2 * q, -76 - 9.5 * q, 10 + 5 * q]), UP, 11, 6, 5, 6, GOLD)
    w.part = "picture that is not straight"; c = np.array([-740.0, 90.0, 720.0]); g = W.unit(UP + Z * 0.22); s = np.cross(X, g)
    for e in (-1, 1):
        w.plate(c + g * 84 * e, X, s, (20, 20, 150), GOLD); w.plate(c + s * 66 * e, X, g, (20, 20, 150), GOLD)
    w.plate(c, X, g, (112, 9, 146), W.BLUE); w.plate(c + X * 9 - g * 24, X, s, (44, 8, 100), JADE); w.plate(c + X * 9 + g * 36 + s * 22, X, g, (30, 8, 30), RUBY); w.part = "clock in the hall"; c = np.array([0.0, 640.0, 640.0]); f = W.unit(Z - UP * 0.4); u = np.cross(f, X); w.ring(c, f, 76, 26, 17, 17, GOLD)
    for k in range(3):
        for q in range(max(1, 6 * k)):
            a = math.tau * q / max(1, 6 * k); w.plate(c + (X * math.cos(a) + u * math.sin(a)) * 27 * k, f, u, (25, 12, 25), W.BLUE)
    w.plate(c + f * 14 + X * -22 + u * 4, f, X, (9, 7, 48), RUBY); w.plate(c + f * 20 + X * -22 + u * 26, f, W.unit(u - X * 0.8), (8, 7, 58), RUBY); w.part = "spider who has been put out"; c = np.array([170.0, SY - 74, 610.0]); w.plate(c + UP * 46, Z, UP, (4, 4, 62), W.BLUE); orb(w, c, 21, 14, RUBY, 9)
    for e in (-1, 1):
        for q in range(4):
            g = W.unit(X * e + UP * (0.7 - 0.5 * q)); w.plate(c + g * 38, Z, g, (5, 5, 38), RUBY)
    w.part = "plant that wants water"; c = np.array([-420.0, y, 850.0]); w.ring(c + UP * 34, UP, 36, 60, 11, 11, RUBY)
    for q in range(6):
        o = on_(math.tau * q / 6, 0, 1); w.rod([c + UP * 66, c + UP * 150 + o * 26, c + UP * 120 + o * 74, c + UP * 66 + o * 86], 17, 7, 34, JADE, normal=np.cross(UP, o))


def build(w):
    postman(w)
    door(w)
    mat(w)
    dog(w)
    stairs(w)
    household(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "postman", "back of the postman", "eye of the postman", "eyebrow of the postman", "nose of the postman", "moustache of the postman", "front door", "coloured glass", "edge of the letterbox", "side of the door", "flap", "finger holding up the flap", "bolt and lock", "chain on the door", "floor of the hall", "door mat", "letter on the mat", "newspaper half way in", "corner of a very large parcel", "small dog in the air", "ball", "stair", "cat on the third stair", "father in a towel", "mother with a toothbrush", "girl with one sock", "coat on a hook", "grandmother behind the coats", "umbrella in a pot", "boot", "telephone off its hook", "picture that is not straight", "clock in the hall", "spider who has been put out", "plant that wants water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Chaseindoors", "cytoplasm": ("Envelope", "streams"), "sky": "Winterroom"}
FLORA = [
    {"species": "SpiderPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Corgi", "element": "Mass", "count": 2},
    {"species": "Dachshund", "element": "Time", "count": 2},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Poodle", "element": "Space", "count": 2},
]
HIVES = []
