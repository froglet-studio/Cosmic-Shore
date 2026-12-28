"""A race track in Manitoba, at about half past eight in the evening on the 23rd of July 1983."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "workeditoutinpounds"
SEED = 5253
NAME = "They Had Worked It Out in Pounds"
DESCRIPTION = "It was a brand new aeroplane and it ran on kilograms. Nobody had ever had one of those before. So somebody asked for twenty two thousand of them, and somebody else worked it out, and he worked it out in pounds, which are only about half as big, and everybody checked the sum and it was the same sum. It got to eight miles up in the middle of Canada. Then it made a noise that nobody on it had ever heard, which was no noise. All the screens went off. It is a hundred and thirty tons and it does not say in the book what you do. But the captain flew gliders at the weekend. And the other one said, I used to be in the air force near here, there was a runway. There was. They had turned it into a race track. It was family day. There were cars and tents and a lot of sausages, and two boys on bicycles in the middle of it, and nobody heard anything coming, because there was nothing to hear. He had to fly it sideways for a bit, to get it down, as you do with a glider. The boys pedalled as hard as they could. It stopped just short of the sausages. Everybody got off. The core is the aeroplane. It has got its nose on the ground and it is sorry about the noise."
ORIGIN = {
    "maker": "somebody who did a sum very carefully",
    "today": "if it says kilograms then ask what they mean by that",
    "needs": "a wide flat race track with a white line down it and tyres along the sides, a very big aeroplane sitting on it with its nose on the ground and its wings going right across, with two people looking out of the front windows, sparks along the ground behind it, two boys on bicycles who are going the other way, a man with a sausage on a fork who has not moved, a barbecue with smoke, tents and a row of cars with the boots open, racing cars parked anyhow, a man in a crash helmet with a fire extinguisher, a yellow slide coming down out of a door with people on it with their arms up, a flag with squares on, a very big sun going down, and a set of scales with one kilogram on one side and two pounds and a bit on the other",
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



FL = -660.0


def plane(w):
    w.part = "front of the aeroplane"
    def skin(x, y, d):
        if d[2] > 0 and 0.27 < y < 0.60 and abs(x) < 1.02:
            return None
        if d[2] < -0.35:
            return None
        return GOLD if -0.10 < y < 0.02 else W.BLUE if y > -0.10 else RUBY
    coat(w, skin, 1050, 492, size=(54, 16, 66), along=lambda d: d * d[2] - Z + 1e-3 * UP)
    w.part = "nose"
    for q in range(5):
        R = 235 - 46 * q; c = np.array([0.0, -90, 452 + 44 * q - 3 * q * q]); m = max(6, int(math.tau * R / 74))
        for i in range(m):
            g = math.tau * i / m; o = X * math.cos(g) + UP * math.sin(g); w.plate(c + o * R, W.unit(o * 0.55 + Z), -X * math.sin(g) + UP * math.cos(g), (52, 18, math.tau * R / m * 0.94), RUBY if q > 2 else W.BLUE)
    w.part = "front window"
    for e in (-1, 1):
        for i in range(3):
            x = (0.16 + 0.30 * i) * e; p, n = spot(Z, x, 0.43, 506); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
            for a in (-1, 1):
                w.plate(p + s * 64 * a, n, u, (16, 26, 148), GOLD); w.plate(p + u * 70 * a, n, s, (16, 26, 116), GOLD)
            if i == 0:
                w.part = "somebody at the front window"; ball(w, p - n * 26 - u * 10, 44, UP, GOLD if e < 0 else JADE, 26, 12)
                for h in (-1, 1):
                    w.plate(p + n * 20 + s * 17 * h - u * 2, n, u, (12, 9, 20), RUBY); w.plate(p + n * 20 + s * 18 * h + u * 24, n, W.unit(s + u * 0.4 * h), (8, 8, 24), RUBY)
                w.plate(p + n * 16 - u * 32, n, s, (8, 9, 22), RUBY); w.plate(p + n * 8 + u * 38, u, s, (64, 14, 82), RUBY); w.part = "front window"
    w.part = "long body"
    for j in range(7):
        z = -80 - 88 * j; R = 500 - 0.00062 * (z + 80) ** 2; R2 = R - 60 * (j / 6); m = 30
        for i in range(m):
            g = math.tau * i / m; o = X * math.cos(g) + UP * math.sin(g)
            if o[1] < -0.55 and j > 3:
                continue
            dark = -0.10 < o[1] < 0.02
            w.plate(o * R2 + Z * z + UP * 26 * j / 6, o, Z, (math.tau * R2 / m * 0.93, 16, 82), GOLD if dark else W.BLUE if o[1] > -0.10 else RUBY)
            if 0.10 < o[1] < 0.24:
                w.part = "round little window"; w.plate(o * (R2 + 14) + Z * z + UP * 26 * j / 6, o, UP, (30, 9, 40), JADE); w.part = "long body"
    w.part = "wing"
    for e in (-1, 1):
        for i in range(9):
            x = 470 + 62 * i; ch = 330 - 26 * i; z = -60 - 34 * i; y = -190 + 40 * i
            if math.hypot(x + 30, math.hypot(y, abs(z) + ch / 2)) > 1150:
                continue
            for q in range(3):
                w.plate(np.array([x * e, y, z + ch * (q - 1) / 3]), W.unit(UP - X * 0.60 * e), Z, (68, 24 - 5 * abs(q - 1), ch / 3 * 0.95), JADE if q else GOLD)
        w.part = "engine that has stopped"; c = np.array([690.0 * e, -262, 100.0])
        for q in range(4):
            w.ring(c - Z * 58 * q, Z, (92, 100, 94, 72)[q], 54, 16, 15, JADE if q == 0 else W.BLUE)
        for i in range(12):
            g = math.tau * i / 12; o = X * math.cos(g) + UP * math.sin(g); w.plate(c + o * 48 + Z * 4, W.unit(Z + np.cross(Z, o) * 0.8), o, (20, 7, 64), GOLD)
        ball(w, c + Z * 8, 18, UP, RUBY, 14, 7); w.plate(c + UP * 118 - Z * 70, X, Z, (52, 18, 130), W.BLUE); w.part = "wing"
    w.part = "tail"
    for i in range(6):
        w.plate(np.array([0.0, 520 + 74 * i, -560 - 26 * i]), X, UP, (230 - 26 * i, 24, 70), RUBY if i % 3 else GOLD)


def track(w):
    w.part = "race track"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i, 104.0 * j
            if x * x + z * z < 880 ** 2:
                w.part = "white line" if i == 0 and j % 2 else "race track"; w.plate(np.array([x, FL - 14, z]), UP, Z, (100, 16, 100), GOLD if i == 0 and j % 2 else JADE if abs(i) > 5 else W.BLUE)
    w.part = "tyre"
    for e in (-1, 1):
        for i in range(12):
            z = -640 + 118 * i; x = 590.0 * e
            if math.hypot(x, z) < 890:
                for q in range(2):
                    w.ring(np.array([x, FL + 16 + 32 * q, z]), UP, 36, 27, 17, 9, (RUBY, W.BLUE)[(i + q) % 2])
    r = np.random.default_rng(1983); w.part = "spark"
    for i in range(80):
        g = r.uniform(-1, 1); t = r.uniform(0, 1); q = np.array([(150 + 330 * t) * (1 if i % 2 else -1), FL + 14 + 210 * t * r.uniform(0.1, 1), 520 - 420 * t]); w.plate(q, W.unit(np.array([0, 1, 0.5])), W.unit(np.array([0.9 * (1 if i % 2 else -1), 0.6, -0.8])), (8, 8, 40), GOLD)
    w.part = "edge of the grass"; n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        for j in range(3):
            y = FL + 20 + 92 * j; w.plate(on_(a, y, min(950 + 12 * j, math.sqrt(1150 ** 2 - (abs(y) + 52) ** 2))), W.unit(on_(a, -0.3 - 0.2 * j, 1)), UP, (math.tau * 950 / n * 0.95, 14, 90), JADE if (k + j) % 3 == 0 else W.BLUE)
    w.part = "very big sun"; c = np.array([-560.0, 420.0, -720.0]); f = W.unit(-c); s = np.cross(UP, f); u = np.cross(f, s)
    for q in range(6):
        m = max(1, int(math.tau * 40 * q / 52))
        for i in range(m):
            g = math.tau * i / m; o = s * math.cos(g) + u * math.sin(g); w.plate(c + o * 40 * q, f, -s * math.sin(g) + u * math.cos(g), (37, 12, 48), GOLD)
    for i in range(18):
        g = math.tau * i / 18; o = s * math.cos(g) + u * math.sin(g); w.plate(c + o * (262 + 14 * (i % 2)), f, o, (18, 10, 52 + 30 * (i % 2)), RUBY)


def bike(w, c, f, coat_, face):
    f = W.unit(f); s = np.cross(UP, f); w.part = "bicycle"
    for e in (-1, 1):
        w.ring(c + f * 62 * e + UP * 42, s, 40, 9, 9, 14, RUBY)
        for i in range(2):
            g = math.pi * i / 2 + 0.4; w.plate(c + f * 62 * e + UP * 42 + s * 0.1 * i, s, f * math.cos(g) + UP * math.sin(g), (5, 5 + 4 * i, 66), W.BLUE)
    A, B, C_, D = c + f * -62 + UP * 42, c - f * 4 + UP * 44, c + f * -26 + UP * 108, c + f * 44 + UP * 114
    for p, q in ((A, B), (B, C_), (C_, A), (B, D), (C_, D), (D, c + f * 62 + UP * 42)):
        w.rod([p + (q - p) * 0.12, q - (q - p) * 0.12], 9, 9, 30, GOLD, normal=s)
    w.rod([D + UP * 24 - s * 32, D + UP * 28 + s * 32], 9, 9, 30, GOLD, normal=UP); w.part = "boy on a bicycle"
    for i in range(3):
        w.plate(c + f * (-18 + 16 * i) + UP * (134 + 24 * i), W.unit(f - UP * 0.5), s, (28, 34, 50), coat_)
    ball(w, c + f * 38 + UP * 218, 30, UP, face, 20, 10); w.plate(c + f * 30 + UP * 246, W.unit(UP - f * 0.3), s, (44, 12, 50), RUBY)
    for e in (-1, 1):
        w.rod([c + f * 12 + UP * 178 + s * 28 * e, c + f * 44 + UP * 142 + s * 30 * e], 14, 14, 30, coat_, normal=s); w.rod([c - f * 20 + UP * 118 + s * 18 * e, c + f * (24 * e + 10) + UP * (84 + 14 * e) + s * 20 * e, c + f * (18 * e) + UP * (28 + 16 * e) + s * 20 * e], 16, 16, 34, JADE if coat_ != JADE else RUBY, normal=s)
        w.plate(c + f * 66 + UP * 224 + s * 12 * e, f, UP, (11, 9, 14), RUBY)


def day(w):
    bike(w, np.array([-150.0, FL, 790.0]), np.array([0.55, 0, 0.85]), JADE, GOLD); bike(w, np.array([165.0, FL, 750.0]), np.array([-0.35, 0, 0.9]), GOLD, JADE)
    w.part = "man with a sausage on a fork"
    p, f, u, s = man(w, np.array([-400.0, FL, 640.0]), W.unit(np.array([0.7, 0, 0.55])), RUBY, 0.88, GOLD, ((0.8, 0.8), (0.3, -0.5)), JADE); w.rod([p(96, 296, -40), p(122, 392, -40)], 8, 8, 34, W.BLUE, normal=f); w.rod([p(110, 412, -76), p(126, 420, -40), p(110, 412, -4)], 24, 24, 34, GOLD, normal=u)
    w.part = "barbecue"; c = np.array([-505.0, FL, 700.0]); w.ring(c + UP * 104, UP, 58, 34, 12, 13, RUBY)
    for i in range(3):
        o = on_(math.tau * i / 3, 0, 1); w.rod([c + o * 34 + UP * 84, c + o * 58 + UP * 4], 10, 10, 38, W.BLUE, normal=np.cross(UP, o))
    for i in range(5):
        w.plate(c + UP * 126 + X * (-38 + 19 * i), UP, Z, (12, 14, 76), GOLD if i % 2 else JADE)
    w.part = "smoke"
    for i in range(12):
        w.plate(c + np.array([26 * math.sin(0.8 * i) - 8 * i, 164 + 42 * i, -10 * i]), W.unit(Z + X * 0.4 * math.sin(i)), W.unit(UP + X * 0.5 * math.cos(0.8 * i)), (26 + 3 * i, 9, 34), W.BLUE)
    for x, z, t in ((-770.0, 230.0, JADE), (-760.0, -80.0, GOLD), (770.0, 180.0, RUBY)):
        w.part = "tent"; c = np.array([x, FL, z]); d = W.unit(np.array([-x, 0, 0]))
        for e in (-1, 1):
            for i in range(3):
                for j in range(2):
                    w.plate(c + Z * e * (74 - 52 * j) + d * (58 - 58 * i) + UP * (48 + 78 * j), W.unit(Z * e + UP * 0.7), d, (92, 10, 55), t if (i + j) % 2 else W.BLUE)
    for x, z, t, dx in ((745.0, 430.0, JADE, -0.3), (770.0, -140.0, GOLD, 0.2), (-745.0, 470.0, RUBY, 0.3)):
        w.part = "car with the boot open"; c = np.array([x, FL + 40, z]); f = W.unit(np.array([math.copysign(1, x), 0, dx])); s = np.cross(UP, f)
        for i in range(4):
            w.plate(c + f * (-78 + 52 * i) + UP * 20, UP, f, (94, 48, 49), t)
        for e in (-1, 1):
            for z2 in (-1, 1):
                w.ring(c + f * 62 * e + s * 58 * z2 - UP * 10, s, 24, 16, 12, 9, RUBY if t != RUBY else W.BLUE)
        w.plate(c + UP * 72 + f * 16, UP, f, (80, 38, 96), W.BLUE); w.plate(c - f * 98 + UP * 82, W.unit(f - UP * 0.5), s, (74, 9, 88), t)
    w.part = "racing car"
    for x, z, t, a in ((420.0, 640.0, RUBY, 2.4), (-330.0, 480.0, JADE, 0.6)):
        c = np.array([x, FL + 26, z]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for i in range(5):
            w.plate(c + f * (-84 + 42 * i) + UP * (16 - 2 * i), UP, f, (54 - 7 * i, 30 - 3 * i, 40), t)
        for e in (-1, 1):
            w.ring(c - f * 66 + s * 52 * e + UP * 6, s, 30, 28, 14, 10, W.BLUE); w.ring(c + f * 72 + s * 44 * e, s, 22, 18, 11, 9, W.BLUE)
        w.plate(c - f * 104 + UP * 58, W.unit(UP - f * 0.3), s, (30, 8, 112), GOLD); w.plate(c - f * 20 + UP * 44, W.unit(UP + f * 0.4), s, (30, 14, 40), GOLD)
    w.part = "man in a crash helmet"
    p, f, u, s = man(w, np.array([385.0, FL, 480.0]), W.unit(np.array([-0.85, 0, 0.35])), GOLD, 0.84, W.BLUE, ((0.8, 0.0), (0.8, 0.0)), GOLD); ball(w, p(0, 256, 0), 48, u, RUBY, 26, 11, skip=lambda d: float(d @ f) > 0.5); w.part = "fire extinguisher"
    for i in range(3):
        w.ring(p(98, 160 + 30 * i, 0), u, 22, 28, 10, 8, RUBY)
    for i in range(8):
        w.plate(p(130 + 26 * i, 236 - 9 * i, 12 * math.sin(2.1 * i)), f, W.unit(u + s * math.sin(i)), (16 + 5 * i, 14, 16 + 5 * i), W.BLUE)
    w.part = "yellow slide"
    A, B = np.array([455.0, -60, 210.0]), np.array([800.0, FL + 26, 330.0]); d = W.unit(B - A); s = W.unit(np.cross(UP, d)); n = np.cross(d, s); L = float(np.linalg.norm(B - A))
    for i in range(9):
        c = A + d * L * (i + 0.5) / 9; w.plate(c, n, d, (84, 14, L / 9 * 0.94), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 50 * e + n * 18, s, d, (34, 16, L / 9 * 0.94), GOLD)
    w.part = "somebody on the slide"
    for i, t in enumerate((0.2, 0.45, 0.72)):
        c = A + d * L * t + n * 12; ball(w, c + UP * 92, 22, UP, GOLD if i % 2 else JADE, 16, 9); w.plate(c + UP * 42, d, UP, (44, 34, 56), (RUBY, JADE, RUBY)[i])
        for e in (-1, 1):
            w.rod([c + UP * 62 + s * 24 * e, c + UP * 134 + s * 42 * e], 12, 12, 36, (RUBY, JADE, RUBY)[i], normal=d)
    w.part = "flag with squares on"
    a = np.array([-640.0, FL, 590.0]); w.rod([a, a + UP * 400], 13, 13, 66, GOLD, normal=Z)
    for i in range(5):
        for j in range(4):
            w.plate(a + UP * (386 - 36 * j) + X * (26 + 36 * i) + Z * 14 * math.sin(1.1 * i), W.unit(Z + X * 0.4 * math.cos(1.1 * i)), UP, (34, 8, 34), RUBY if (i + j) % 2 else W.BLUE)
    w.part = "set of scales"
    c = np.array([0.0, FL, 900.0]); w.rod([c + UP * 8, c + UP * 150], 14, 14, 44, GOLD, normal=Z); w.plate(c + UP * 4, UP, X, (60, 14, 90), GOLD); w.rod([c - X * 92 + UP * 142, c + UP * 154, c + X * 92 + UP * 142], 12, 12, 40, GOLD, normal=Z)
    for e in (-1, 1):
        q = c + X * 92 * e; w.ring(q + UP * 66, UP, 36, 9, 26, 10, W.BLUE)
        for g in (-1, 1):
            w.rod([q + UP * 136, q + UP * 72 + X * 32 * g], 5, 5, 26, W.BLUE, normal=Z)
        if e < 0:
            w.ring(q + UP * 92, UP, 20, 40, 14, 8, RUBY)
        else:
            for x in (-17, 17):
                w.ring(q + X * x + UP * 86, UP, 12, 28, 9, 7, JADE)


def build(w):
    plane(w)
    day(w)
    track(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "front of the aeroplane", "nose", "front window", "somebody at the front window", "long body", "round little window", "wing", "engine that has stopped", "tail", "race track", "white line", "tyre", "spark", "edge of the grass", "very big sun", "bicycle", "boy on a bicycle", "man with a sausage on a fork", "barbecue", "smoke", "tent", "car with the boot open", "racing car", "man in a crash helmet", "fire extinguisher", "yellow slide", "somebody on the slide", "flag with squares on", "set of scales")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Hurdles", "cytoplasm": ("Prizegiving", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kestrel", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Swift", "element": "Space", "count": 4},
]
HIVES = []
