"""A barn in Kent, in May 1944, where they are blowing up an army."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "fourmencouldlift"
SEED = 5168
NAME = "Do Not Lean on the Tank"
DESCRIPTION = "There were two armies. One of them was real, and it was hiding. The other one was in Kent, and it was made of rubber. It had tanks that came in a bag, and you blew them up with a pump, and it had aeroplanes made of old scaffolding and bed sheets, and boats that floated on oil drums. There was a whole dock at Dover, and a film studio had made it, and the king came to look at it, and he said that it was very good. The people who did it were painters, and people who made hats, and a man who did windows for shops. They had a lorry with an enormous loudspeaker on it, and it played the noise of an army going past. They used to go round to the pubs in the evening and talk too loudly. One morning a farmer's bull went for a tank, and it got it, and the tank said pssssst, and went down on top of him. Another time two Frenchmen on bicycles came round a corner and saw four soldiers pick up a tank and turn it round. One of the soldiers said, the Americans are very strong. It worked. The people on the other side kept their best soldiers waiting opposite Dover for seven weeks. Nobody was allowed to say a word about it for fifty years. The core is a tank. It has got a slow puncture. It would like everybody to go on looking frightened."
ORIGIN = {
    "maker": "painters, people who made hats, and a man who did shop windows",
    "today": "if you cannot be big then be blown up",
    "needs": "a big wooden barn with beams and a hay loft and doors open on a field, rubber tanks in every state, flat, half way up with a drooping gun, and tight as a drum, with seams and a valve and a stopper, foot pumps and hoses across the floor, a wooden aeroplane with bed sheet wings hung from the roof, a lorry with a loudspeaker like a giant flower, stencils and pots of paint, a rack of hats, four soldiers carrying a tank over their heads, a bull with a very surprised face and a bit of rubber on its horn, two Frenchmen with bicycles in the door, and in the middle an enormous round rubber tank with a little turret, a star, stitches, a patch, and a gun with a bend in it",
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



FL = -690.0


def tank(w):
    """It would like everybody to go on looking frightened."""
    w.part = "rubber tank"
    rows = 21
    for i in range(rows):
        la = -1.45 + 2.9 * (i + 0.5) / rows; m = max(6, int(math.tau * 500 * math.cos(la) / 74))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m; d = at(la, a); w.plate(d * (500 + 7 * math.cos(8 * a)), d, np.cross(UP, d), (62, 18, math.tau * 500 * math.cos(la) / m * 0.93), JADE if math.sin(3.1 * d[0] + 2 * d[1] + 1.4 * math.sin(4 * d[2])) + 0.7 * math.sin(6 * d[1] - 4 * d[0]) < 0.62 else W.BLUE)
    w.part = "seam"
    for la in (-0.42, 0.55):
        m = 62
        for k in range(m):
            d = at(la, math.tau * k / m); w.plate(d * 524, d, np.cross(UP, d), (24, 20, math.tau * 524 * math.cos(la) / m * 0.93), GOLD)
    w.part = "stitch"
    for k in range(46):
        d = at(0.62 + 0.05 * (k % 2), math.tau * k / 46); w.plate(d * 522, d, UP, (9, 14, 34), RUBY)
    w.part = "track"
    for e in (-1, 1):
        c = np.array([555.0 * e, -210.0, -20.0]); P = [c + np.array([0.0, 190 * math.sin(g) * (1 if abs(math.cos(g)) > 0.5 else 1), 380 * math.copysign(abs(math.cos(g)) ** 0.6, math.cos(g))]) for g in np.linspace(0, math.tau, 45)]
        for q in range(44):
            a, b = P[q], P[q + 1]; m_ = (a + b) / 2; t = b - a; L = float(np.linalg.norm(t)); w.plate(m_, np.cross(W.unit(t), X), t, (110, 26, L * 0.86), RUBY if q % 2 else W.BLUE)
        w.part = "wheel"
        for z in (-250, -85, 85, 250):
            w.ring(c + Z * z + X * 34 * e, X, 66, 30, 22, 16, GOLD); w.ring(c + Z * z + X * 36 * e, X, 20, 24, 18, 8, JADE)
        w.part = "track"
    w.part = "turret"
    for j in range(5):
        w.ring(UP * (520 + 40 * j), UP, (262, 270, 262, 232, 176)[j], 38, 26, (26, 27, 26, 22, 17)[j], JADE if j != 1 else W.BLUE)
    w.ring(UP * 716, UP, 92, 13, 62, 14, JADE); w.ring(UP * 742, UP, 70, 30, 17, 13, GOLD)
    w.part = "gun with a bend in it"
    P = [np.array([60.0 * t * t, 610 + 60 * t - 210 * t * t, 270.0 + 330 * t]) for t in np.linspace(0, 1, 9)]
    for q in range(8):
        a, b = P[q], P[q + 1]; w.ring((a + b) / 2, W.unit(b - a), 46 - 1.5 * q, 0.88 * float(np.linalg.norm(b - a)), 18, 11, GOLD if q % 4 == 3 else RUBY)
    w.part = "star"
    c, n = spot(FACE, 0, -0.02, 530); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
    V = [(math.sin(math.pi * k / 5) * (190 if k % 2 == 0 else 78), math.cos(math.pi * k / 5) * (190 if k % 2 == 0 else 78)) for k in range(11)]
    def on(x, y, h=532):
        p = n * 500 + s * x + u * y; return W.unit(p) * h
    for k in range(10):
        a, b = V[k], V[k + 1]
        for q in range(3):
            p0 = on(a[0] + (b[0] - a[0]) * q / 3, a[1] + (b[1] - a[1]) * q / 3); p1 = on(a[0] + (b[0] - a[0]) * (q + 1) / 3, a[1] + (b[1] - a[1]) * (q + 1) / 3); w.plate((p0 + p1) / 2, W.unit(p0 + p1), p1 - p0, (24, 24, 0.94 * float(np.linalg.norm(p1 - p0))), GOLD)
    w.part = "patch"
    p, n2 = spot(FACE, 0.50, -0.46, 530); w.plate(p, n2, UP + X * 0.4, (112, 22, 112), RUBY)
    w.part = "stopper"
    p, n2 = spot(FACE, -0.46, -0.44, 520); w.ring(p + n2 * 24, n2, 34, 48, 14, 11, GOLD); w.rod([p + n2 * 34, p + n2 * 60 - UP * 70 + X * -40, p + n2 * 40 - UP * 130 + X * -20], 11, 11, 40, RUBY, normal=X); w.ring(p + n2 * 40 - UP * 158 + X * -20, n2, 24, 22, 16, 9, RUBY)
    w.part = "air coming out"
    p, n2 = spot(FACE, 0.62, -0.30, 540)
    for q in range(5):
        d = W.unit(n2 + X * 0.2 * (q - 2) + UP * 0.12 * ((q * 2) % 5 - 2)); w.rod([p + d * 40, p + d * 90, p + d * 150], 9, 9, 40, W.BLUE, normal=UP)


def barn(w):
    n = 46
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(6):
            y = -570 + 210 * j; R = min(1035, math.sqrt(max(1, 1110 ** 2 - (abs(y) + 104) ** 2)) - 12)
            if abs(math.cos(a + math.pi / 2)) > 0.93 and math.sin(a) < 0 and y < 100:
                continue
            w.part = "barn board"; w.plate(on_(a, y, R), o, UP, (math.tau * R / n * 0.90, 15, 204), W.BLUE)
    w.part = "post"
    for a in (-0.15, -0.75, math.pi + 0.15, math.pi + 0.75, 0.42, math.pi - 0.42):
        w.rod([on_(a, y, 935 - 0.18 * max(0, y - 100)) for y in np.linspace(-670, 540, 13)], 48, 48, 92, GOLD, normal=on_(a, 0, 1)); w.rod([on_(a, 280, 890), on_(a + 0.22, 520, 800)], 34, 34, 90, GOLD, normal=UP)
    w.part = "rafter"
    for z in (-420, -140, 140):
        for e in (-1, 1):
            w.rod([np.array([e * 720.0 * (1 - t) + e * 20, 560 + 370 * t, z * 1.0]) for t in np.linspace(0, 1, 9)], 40, 48, 96, RUBY, normal=Z)
    w.part = "hay"
    r = np.random.default_rng(6)
    for q in range(150):
        a = (-0.55 if q % 2 else math.pi + 0.55) + 0.8 * (r.random() - 0.5); c = on_(a, 60 + 110 * r.random(), 800 + 110 * r.random()); d = W.unit(r.normal(0, 1, 3)); w.plate(c, np.cross(d, X), d, (9, 9, 60), GOLD)
    for a0 in (-0.55, math.pi + 0.55):
        for k in range(-4, 5):
            w.part = "hay loft"; w.plate(on_(a0 + 0.115 * k, 30, 850), UP, on_(a0 + 0.115 * k, 0, 1), (94, 16, 210), W.BLUE)
    w.part = "floor"
    for i in range(-8, 9):
        h = math.sqrt(max(0, 800 ** 2 - (96 * i) ** 2)); m = max(1, int(h / 160))
        for j in range(-m, m):
            w.plate(np.array([96.0 * i, FL - 12, 160.0 * (j + 0.5)]), UP, Z, (90, 14, 154), W.BLUE)


def army(w):
    def small(c, f, up, k, t, flat=1.0, droop=0.0):
        f = W.unit(f); up = W.unit(up); s = np.cross(up, f)
        for e in (-1, 1):
            for z in range(-2, 3):
                w.plate(c + s * 66 * k * e + f * 40 * k * z + up * 26 * k * flat, up, f, (34 * k, 46 * k * flat, 37 * k), RUBY if t != RUBY else W.BLUE)
        for z in range(-2, 2):
            for e in (-1, 1):
                w.plate(c + s * 24 * k * e + f * (40 * z + 20) * k + up * 44 * k * flat, up, f, (45 * k, 52 * k * flat, 37 * k), t)
        w.ring(c + up * 92 * k * flat, up, 42 * k, 36 * k * flat, 22 * k, 10, t)
        P = [c + up * (92 - droop * 90 * q * q) * k * flat + f * (56 + 90 * q) * k for q in np.linspace(0, 1, 4)]; w.rod(P, 17 * k, 17 * k, 28 * k, GOLD, normal=up)
    w.part = "tank being blown up"
    small(np.array([400.0, FL, 620.0]), -X * 0.7 + Z * 0.7, UP, 1.2, JADE, 0.75, 1.0)
    small(np.array([-690.0, FL, -160.0]), X * 0.9 + Z * 0.4, UP, 1.2, JADE); small(np.array([690.0, FL, -200.0]), -X * 0.9 + Z * 0.4, UP, 1.2, JADE, 0.4, 1.0)
    w.part = "four men and a tank"
    c = np.array([-470.0, FL, 520.0]); small(c + UP * 250, X * 0.6 + Z * 0.8, UP + X * 0.12, 1.25, JADE); f = W.unit(X * 0.6 + Z * 0.8); s = np.cross(UP, f)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            q = c + f * 84 * a_ + s * 70 * b_
            for e in (-1, 1):
                w.rod([q + s * 16 * e + UP * 6, q + s * 14 * e + UP * 88], 24, 24, 40, GOLD, normal=f); w.rod([q + s * 24 * e + UP * 150, q + s * 36 * e + UP * 200, q + s * 30 * e + UP * 244], 17, 17, 40, GOLD, normal=f)
            w.rod([q + UP * 96, q + UP * 158], 50, 38, 30, GOLD, normal=f); ball(w, q + UP * 188, 24, UP, RUBY, 15, 10)
    w.part = "pump and hose"
    c = np.array([210.0, FL, 760.0]); w.plate(c + UP * 12, UP, X, (70, 22, 110), RUBY); w.plate(c + UP * 50, W.unit(UP + X * 0.4), X, (66, 13, 100), GOLD); w.rod([c + X * 60 + UP * 16, c + X * 120 + UP * 12 - Z * 30, c + X * 150 + UP * 14 - Z * 90], 17, 17, 34, W.BLUE, normal=UP)
    w.part = "bull"
    c = np.array([-90.0, FL, 750.0]); f = W.unit(X * 0.75 + Z * 0.65); s = np.cross(UP, f)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + f * 66 * a_ + s * 28 * b_ + UP * 6, c + f * 62 * a_ + s * 26 * b_ + UP * 78], 24, 24, 35, RUBY, normal=f)
    w.rod([c - f * 88 + UP * 112, c + f * 74 + UP * 122], 84, 78, 40, RUBY, normal=UP); h = c + f * 126 + UP * 116; w.rod([h - f * 26 + UP * 8, h + f * 34 - UP * 14], 56, 54, 30, RUBY, normal=UP); w.plate(h + f * 54 - UP * 20, f, UP, (44, 13, 34), GOLD)
    for e in (-1, 1):
        w.rod([h + s * 28 * e + UP * 28, h + s * 64 * e + UP * 36, h + s * 78 * e + UP * 74], 15, 15, 30, W.BLUE, normal=f); w.ring(h + s * 26 * e + f * 20 + UP * 30, W.unit(s * e + f + UP * 0.4), 11, 11, 9, 7, GOLD)
    w.plate(h + s * 80 + UP * 92, f, s, (40, 8, 46), JADE)
    w.part = "aeroplane made of bed sheets"
    c = np.array([-330.0, 640.0, 300.0]); f = W.unit(Z * 0.8 + X * 0.5); s = np.cross(UP, f)
    w.rod([c - f * 150, c + f * 130], 46, 46, 46, GOLD, normal=UP, taper=lambda t: 0.6 + 0.5 * t)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + f * 40 + s * (56 + 56 * q) * e + UP * 8, UP, f, (52, 9, 92 - 10 * q), W.BLUE if q % 2 else JADE)
        w.plate(c - f * 146 + s * 40 * e, UP, f, (62, 8, 40), JADE)
    w.plate(c - f * 146 + UP * 44, s, UP, (44, 8, 64), JADE); w.rod([c + f * 146 - s * 60, c + f * 146 + s * 60], 13, 13, 58, RUBY, normal=f)
    w.part = "loudspeaker"
    c = np.array([500.0, 250.0, 330.0]); d = W.unit(-X * 0.5 + Z * 0.7)
    for q in range(6):
        w.ring(c + d * 34 * q, d, 18 + 22 * q, 31, 11, 8 + 3 * q, GOLD if q % 2 else RUBY)


def build(w):
    tank(w)
    army(w)
    barn(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rubber tank", "seam", "stitch", "track", "wheel", "turret", "gun with a bend in it", "star", "patch", "stopper", "air coming out", "barn board", "post", "rafter", "hay", "hay loft", "floor", "tank being blown up", "four men and a tank", "pump and hose", "bull", "aeroplane made of bed sheets", "loudspeaker")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Bakehouse", "cytoplasm": ("Burr", "clumps"), "sky": "Downabitleftabit"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Longhorn", "element": "Time", "count": 4},
    {"species": "Stag", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
