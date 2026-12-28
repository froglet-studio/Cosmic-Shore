"""Eight hundred feet over the mountains in Idaho, in August 1948."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "beaversbyparachute"
SEED = 5270
NAME = "They Had Gone About It the Quick Way"
DESCRIPTION = "There were too many beavers in the town and none in the mountains. They had tried it with a mule. The mule did not like it, and the beavers did not like it, and it took a week. So a man in the office found out that there were a great many parachutes left over from the war. He made a box that stayed shut for as long as somebody was pulling on it, and fell open when it landed. He tried it out with an old beaver called Geronimo. He dropped him on a field, and a man ran up and caught him, and they dropped him again. After a while, when he saw the man coming, he got back in the box by himself. They dropped seventy-six. Seventy-five of them were perfectly all right. They got out, and looked round, and there was a stream, and one of them picked up a stick. Geronimo went on the first aeroplane, with three young ladies, and he stayed in his box for some time after it opened, in case it was going to happen again. The core is Geronimo. He knows what he is doing. He is the most experienced one there has ever been."
ORIGIN = {
    "maker": "a man in an office with a lot of parachutes",
    "today": "if it lands and falls open then you are home",
    "needs": "the air over some mountains, full of parachutes, striped ones, each with a wooden box under it on strings, and a beaver looking out of each box with its front teeth showing, a small aeroplane with its door open and a man leaning out and counting, one box that has landed and come open, one beaver already carrying a stick, a dam with a pond behind it that was not there last week, pine trees, a mule watching with its mouth open, a man running with his arms out, clouds, and in the middle one old beaver in flying goggles",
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


def geronimo(w):
    w.part = "old beaver"
    F = lambda x, y, r: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])) * r
    coat(w, lambda x, y, d: W.BLUE if d[2] > 0.2 and (x / 0.62) ** 2 + ((y + 0.42) / 0.40) ** 2 < 1 else RUBY, 1100, 490, size=(44, 19, 72), along=lambda d: W.unit(np.array([0.0, -1.0, -0.5]) - d * float(d @ np.array([0.0, -1.0, -0.5])))); w.part = "round ear"
    for e in (-1, 1):
        c = np.array([350.0 * e, 452, 60]); w.ring(c, W.unit(np.array([0.2 * e, 0.1, 1])), 62, 32, 34, 13, RUBY); w.plate(c, W.unit(np.array([0.2 * e, 0.1, 1])), UP, (84, 20, 84), GOLD)
    w.part = "nose"
    for i in range(5):
        for j in range(3):
            if j == 2 and i in (0, 4):
                continue
            p = F(-0.17 + 0.085 * i, -0.09 - 0.062 * j, 548 - 9 * abs(i - 2)); w.plate(p, W.unit(p), X, (31, 46, 41), JADE)
    w.part = "two front teeth"
    for e in (-1, 1):
        for j in range(4):
            p = F(0.072 * e, -0.41 - 0.075 * j, 548 - 4 * j); w.plate(p, W.unit(p + UP * 60), UP, (64, 24, 38), GOLD)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(4):
            A = F(0.34 * e, -0.22 - 0.075 * q, 520); w.rod([A, A + np.array([130.0 * e, 30 - 26 * q, 66]), A + np.array([250.0 * e, 24 - 52 * q, 74])], 9, 9, 52, W.BLUE, normal=Z, taper=lambda t: 1 - 0.3 * t)
    w.part = "flying goggles"
    for e in (-1, 1):
        c = F(0.36 * e, 0.28, 1.0); s = W.unit(np.cross(UP, c)); u = np.cross(c, s)
        w.ring(c * 528, c, 118, 42, 46, 20, JADE)
        for d in W.fibonacci(60):
            if d[2] > 0.0:
                q = c * 510 + (s * d[0] + u * d[1]) * 92; w.plate(q, c, s, (26, 12, 28), W.BLUE)
        w.ring(c * 520 - s * 10 * e, c, 38, 27, 14, 9, RUBY); w.plate(c * 524 - s * 10 * e, c, u, (42, 13, 42), RUBY); w.plate(c * 534 + u * 16 + s * 6, c, u, (15, 9, 15), GOLD)
    for i in range(34):
        g = math.tau * i / 34; d = W.unit(np.array([math.sin(g), 0.30, math.cos(g)]))
        if d[2] < 0.80:
            w.plate(d * 518, d, np.cross(UP, d), (62, 18, 88), GOLD if i % 6 == 0 else JADE)


def chute(w, c, k, T, U, seed):
    """a parachute with stripes, its strings, and a box with somebody in it. c is the box"""
    r = np.random.default_rng(seed); u = W.unit(UP + X * r.uniform(-0.22, 0.22) + Z * r.uniform(-0.22, 0.22)); s = W.unit(np.cross(u, Z)); f = np.cross(s, u); top = c + u * 235 * k; m = 12; w.part = "parachute"
    for q in range(m):
        g = math.tau * (q + 0.5) / m; o = s * math.cos(g) + f * math.sin(g)
        for j in range(4):
            h = 0.22 + 0.40 * j; n = o * math.sin(h) + u * math.cos(h); w.plate(top + (o * math.sin(h) * 1.08 + u * math.cos(h) * 0.80) * 118 * k, n, o * math.cos(h) - u * math.sin(h), (math.tau * math.sin(h) * 127 * k / m * 0.96, 9, 50 * k), T if q % 2 else U)
    w.part = "string"
    for q in range(6):
        g = math.tau * q / 6; o = s * math.cos(g) + f * math.sin(g); A = c + u * 40 * k + o * 14 * k; B = top + o * 122 * k + u * 12 * k; w.plate((A + B) / 2, o, W.unit(B - A), (7, 7, float(np.linalg.norm(B - A))), W.BLUE)
    w.part = "wooden box"
    for e in (-1, 1):
        w.plate(c + s * 38 * k * e, s, u, (58 * k, 9, 66 * k), GOLD); w.plate(c + u * 34 * k * e, u, s, (58 * k, 9, 84 * k), GOLD)
    w.plate(c - f * 30 * k, f, u, (64 * k, 9, 58 * k), GOLD); beaver(w, c - u * 4 * k + f * 6 * k, f, u, 0.62 * k)


def beaver(w, c, f, u, k):
    """just the head of one"""
    w.part = "beaver looking out"; f = W.unit(f); s = np.cross(u, f); ball(w, c, 36 * k, u, RUBY, 24 * k, 15); w.plate(c + f * 38 * k - u * 8 * k, f, s, (20 * k, 16 * k, 30 * k), W.BLUE); w.plate(c + f * 38 * k - u * 27 * k, f, s, (21 * k, 9 * k, 17 * k), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 26 * e * k + u * 30 * k, f, u, (17 * k, 10 * k, 18 * k), RUBY); w.plate(c + f * 34 * k + s * 14 * e * k + u * 10 * k, f, u, (10 * k, 8, 12 * k), JADE)


def sky(w):
    P = ((0.62, 330, 830, 1.25), (0.95, -60, 800, 1.0), (0.30, 60, 860, 1.05), (-0.05, 380, 820, 1.2), (-0.35, -120, 850, 1.1), (-0.75, 250, 820, 1.15), (-1.15, -30, 840, 1.1), (-1.60, 350, 800, 1.2), (-2.05, 20, 850, 1.1), (-2.45, 300, 830, 1.1), (math.pi - 0.62, 160, 850, 1.25), (math.pi - 0.95, -150, 790, 1.0), (math.pi - 0.28, 420, 800, 1.15), (math.pi + 0.05, -40, 850, 1.1), (math.pi + 0.35, 260, 840, 1.1))
    for i, (a, y, R, k) in enumerate(P):
        T, U = ((RUBY, GOLD), (JADE, W.BLUE), (GOLD, JADE), (W.BLUE, RUBY), (JADE, GOLD))[i % 5]; chute(w, on_(a, y - 90, R), k, T, U, i)
    w.part = "small aeroplane"; c = np.array([-120.0, 760.0, 330.0]); f = W.unit(np.array([1.0, 0.03, 0.18])); s = np.cross(UP, f); u = np.cross(f, s)
    for i in range(9):
        x = -170 + 42 * i; r = (17, 25, 34, 42, 47, 48, 47, 42, 30)[i]; w.ring(c + f * x, f, r, math.tau * r / 11, 40, 11, W.BLUE if i not in (3, 7) else RUBY)
    for e in (-1, 1):
        for i in range(6):
            w.plate(c + f * 40 + s * e * (62 + 46 * i) + u * 34, u, s, (92 - 6 * i, 12, 44), JADE if i % 5 else RUBY)
        w.plate(c - f * 164 + s * 46 * e, u, s, (46, 9, 76), JADE); w.ring(c + f * 92 + s * 112 * e + u * 22, f, 19, 13, 50, 9, GOLD)
        for q in range(3):
            g = q * 2.0944; w.plate(c + f * 122 + s * 112 * e + u * 22 + (s * math.cos(g) + u * math.sin(g)) * 28, f, s * math.cos(g) + u * math.sin(g), (10, 7, 50), RUBY)
    w.plate(c - f * 166 + u * 52, s, u, (56, 9, 74), RUBY); w.part = "man leaning out and counting"; q = c + s * 58 - f * 18 - u * 30 if s[2] > 0 else c - s * 58 - f * 18 - u * 30; man(w, q, Z, GOLD, 0.40, JADE, ((0.9, 0.1), (0.3, 0.8)), RUBY)
    w.part = "cloud"; r = np.random.default_rng(76)
    for i in range(9):
        a = 0.15 - 0.43 * i; C = on_(a, r.uniform(-330, 560), 900)
        for q in range(4):
            b = C + on_(a + 1.5708, 0, (q - 1.5) * 62) + UP * r.uniform(-14, 18); R = 58 - 11 * abs(q - 1.5)
            if np.linalg.norm(b) < 1070:
                ball(w, b, R, UP, W.BLUE, 38, 14)


def ground(w):
    r = np.random.default_rng(1948); hill = lambda x, z: 46 * math.sin(x * 0.0058 + 1) * math.cos(z * 0.0066) + 64 * max(0.0, (math.hypot(x, z) - 560) / 320) ** 1.5; w.part = "mountain meadow"; pond = lambda x, z: ((x + 40) / 250) ** 2 + ((z - 640) / 120) ** 2 < 1
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 100.0 * i + 50 * (j % 2), 100.0 * j
            if x * x + z * z > 910 ** 2:
                continue
            if pond(x, z):
                w.part = "pond that was not there last week"; w.plate(np.array([x, FL - 16, z]), UP, Z, (96, 12, 96), JADE); w.part = "mountain meadow"; continue
            y = FL + hill(x, z); n = W.unit(np.array([hill(x - 8, z) - hill(x + 8, z), 16, hill(x, z - 8) - hill(x, z + 8)])); w.plate(np.array([x, y - 10, z]), n, W.unit(Z - n * n[2]), (97, 18, 97), W.BLUE)
    w.part = "pine tree"
    for i in range(46):
        a = r.uniform(0, math.tau); R = r.uniform(620, 900); x, z = R * math.cos(a), R * math.sin(a)
        if (z > 420 and abs(x) < 330) or pond(x, z):
            continue
        c = np.array([x, FL + hill(x, z), z]); k = r.uniform(0.9, 1.6); T = JADE if i % 4 else GOLD
        for q in range(4):
            b = (44 - 10 * q) * k
            for g in range(4):
                o = on_(g * 1.5708 + 0.785 * (q % 2), 0, 1); w.plate(c + UP * (36 + 34 * q) * k + o * b * 0.6, W.unit(UP * 0.65 + o * 0.85), o, (b * 0.95, 9, b * 0.8), T)
        w.plate(c + UP * 12 * k, X, UP, (13, 13, 32 * k), RUBY)
    w.part = "dam"
    for i in range(30):
        g = -0.2 + 3.5 * i / 29; p = np.array([-40 + 262 * math.cos(g), FL + 6 + 13 * (i % 3), 640 + 128 * math.sin(g)]); w.plate(p, UP, W.unit(np.array([-math.sin(g) * 2 + r.uniform(-0.5, 0.5), r.uniform(-0.3, 0.3), math.cos(g) + r.uniform(-0.4, 0.4)])), (17, 17, r.uniform(66, 100)), GOLD if i % 3 else RUBY)
    w.part = "box that has come open"; c = np.array([330.0, FL + 8, 700.0])
    for q in range(4):
        o = on_(q * 1.5708 + 0.3, 0.12, 1); w.plate(c + o * 62, UP, o, (66, 10, 62), GOLD)
    beaver(w, c + UP * 34, W.unit(np.array([-0.4, 0, 1.0])), UP, 0.95); w.part = "parachute"
    for q in range(9):
        w.plate(c + np.array([90.0 + 26 * (q % 3), 8 + 7 * (q % 2), -70.0 + 34 * (q // 3)]), W.unit(UP + 0.4 * r.normal(size=3)), W.unit(X + 0.5 * r.normal() * Z), (40, 9, 46), RUBY if q % 2 else W.BLUE)
    w.part = "beaver who has already picked up a stick"; c = np.array([-190.0, FL + 34, 800.0]); f = W.unit(np.array([0.9, 0, 0.35])); s = np.cross(UP, f); ball(w, c, 44, UP, RUBY, 28, 17); beaver(w, c + f * 54 + UP * 20, f, UP, 0.85); w.part = "beaver who has already picked up a stick"; w.plate(c + f * 92 + UP * 8, UP, s, (13, 13, 150), GOLD); w.plate(c - f * 74 - UP * 16, UP, f, (46, 10, 72), JADE)
    w.part = "mule with its mouth open"; c = np.array([480.0, FL + 30, 560.0]); f = W.unit(np.array([-0.6, 0, 0.7])); s = np.cross(UP, f)
    for i in range(4):
        w.plate(c + f * (-66 + 34 * i) + UP * 92, f, s, (62, 32, 52), W.BLUE)
    for e in (-1, 1):
        for x in (-66, 36):
            w.rod([c + f * x + s * 20 * e + UP * 62, c + f * x + s * 20 * e], 14, 14, 32, W.BLUE, normal=f)
        w.plate(c + f * 78 + s * 15 * e + UP * 196, f, W.unit(UP + s * e * 0.3), (14, 9, 58), RUBY)
    w.rod([c + f * 44 + UP * 106, c + f * 78 + UP * 158], 32, 28, 32, W.BLUE, normal=s); w.plate(c + f * 106 + UP * 160, W.unit(UP + f * 0.1), f, (32, 22, 66), W.BLUE); w.plate(c + f * 100 + UP * 128, W.unit(UP - f * 0.4), f, (26, 13, 50), RUBY)
    w.part = "man running with his arms out"; man(w, np.array([90.0, FL + 10, 850.0]), W.unit(np.array([0.9, 0, -0.35])), JADE, 0.62, GOLD, ((0.9, 0.3), (0.9, 0.3)), RUBY)


def build(w):
    geronimo(w)
    sky(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "old beaver", "round ear", "nose", "two front teeth", "whisker", "flying goggles", "parachute", "string", "wooden box", "beaver looking out", "small aeroplane", "man leaning out and counting", "cloud", "mountain meadow", "pond that was not there last week", "pine tree", "dam", "box that has come open", "beaver who has already picked up a stick", "mule with its mouth open", "man running with his arms out")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Justthelastbit", "cytoplasm": ("Pappus", "even"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.43},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Beaver", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Stag", "element": "Charge", "count": 4},
    {"species": "Kingfisher", "element": "Space", "count": 4},
]
HIVES = []
