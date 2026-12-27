"""A wheat field in the west of Australia, in November 1932, on the third day of the war."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "emuswon"
SEED = 5193
NAME = "The Emus Won"
DESCRIPTION = "There were twenty thousand of them. They had come in from the desert, as they do, and they had found that somebody had planted eight hundred miles of dinner. They ate it, and they sat on what they did not eat, and they left holes in the fences. The farmers had been in the army, most of them, in the real one, so they knew who to write to. The army sent a major, and two men, and two machine guns, and a man with a film camera. They hid by a dam. A thousand emus came along. The gun fired, and then it stopped, and nine hundred and eighty-eight emus were not there. The major thought that perhaps they should be on a lorry. So they tied the gun on to the lorry. The lorry could not catch them, and it bounced so much that nobody could hit anything, and one emu got caught in the steering wheel, and they went through a fence. By the fourth day the emus had made some arrangements. Each lot of them had a tall one, with black feathers, who stood and kept a look out while the others had breakfast. The major said that if he had some soldiers like that he could face any army in the world. Somebody asked in the parliament if there would be a medal. They said that it should go to the emus. The core is the tall one. It has seen you."
ORIGIN = {
    "maker": "a major who had been in a bigger war than this",
    "today": "if it stops then get off and have a look, they have gone",
    "needs": "a wide round wheat field under a very big sky, wheat in waves, posts and wire with a hole in it the shape of an emu, long lines of emus running away with their knees up, a lorry on two wheels with a gun tied on the back and a man holding his hat, a man on the ground with a film camera, a wind pump, a scoreboard, dust, and in the middle an enormous round shaggy emu with a long blue neck going right up, a flat beak, very orange eyes, untidy hair and big feet, looking straight down at you",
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



FL = -700.0
FACE = Z


def tall_one(w):
    """It has seen you."""
    r = np.random.default_rng(6)
    w.part = "shaggy feathers"
    for q, d in enumerate(W.fibonacci(1500)):
        s = W.unit(np.cross(UP, d) + 1e-4 * X); u = np.cross(d, s); part_ = abs(d[0]) < 0.035 and d[1] > 0.1
        if part_:
            continue
        v = W.unit(-u + s * (0.35 * math.copysign(1, d[0]) + 0.35 * r.normal())); w.plate(d * (494 + 14 * (q % 3)), W.unit(d + v * 0.12), v, (27, 11, 78), (RUBY, RUBY, W.BLUE, RUBY, GOLD)[q % 5])
    w.part = "loose feather"
    for d in W.fibonacci(260):
        if d[1] < 0.45:
            s = W.unit(np.cross(UP, d) + 1e-4 * X); v = W.unit(-UP * 0.9 + d * 0.55 + s * 0.4 * r.normal()); w.rod([d * 522, d * 522 + v * 62, d * 522 + v * 118 - UP * 12], 19, 7, 54, RUBY if r.random() < 0.7 else GOLD, normal=d, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "leg"
    for e in (-1, 1):
        x = 190.0 * e; w.rod([np.array([x, -470.0, 60.0]), np.array([x * 1.05, -590.0, 20.0]), np.array([x * 1.1, FL + 24, 60.0])], 62, 58, 54, JADE, normal=Z)
        for k in range(3):
            v = W.unit(Z + X * 0.62 * (k - 1)); w.rod([np.array([x * 1.1, FL + 22, 70.0]) + v * z for z in (20, 90, 160)], 44, 28, 66, JADE, normal=UP); w.plate(np.array([x * 1.1, FL + 16, 70.0]) + v * 196, UP, v, (24, 20, 50), GOLD)
    w.part = "long neck"
    P = [np.array([26 * math.sin(3.4 * t), 440 + 340 * t, 190 - 100 * t + 50 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, 10)]
    for q in range(9):
        a, b = P[q], P[q + 1]; w.ring((a + b) / 2, b - a, 84 - 3 * q, float(np.linalg.norm(b - a)) * 0.9, 22, 13, JADE if q % 3 else W.BLUE)
    w.part = "head"
    c = P[-1] + UP * 66 + Z * 20; ball(w, c, 98, UP, lambda o: JADE if o[1] < 0.35 else RUBY, 33, 17, tall=0.9)
    w.part = "beak"
    for j in range(4):
        w.plate(c + Z * (106 + 34 * j) - UP * (18 + 9 * j), W.unit(UP + Z * 0.3), X, (36, 22, 92 - 18 * j), GOLD)
    w.plate(c + Z * 120 - UP * 50, W.unit(UP + Z * 0.2), X, (62, 14, 66), RUBY)
    w.part = "very orange eye"
    for e in (-1, 1):
        d = W.unit(X * e * 0.80 + Z * 0.62 + UP * 0.26)
        for R, t in ((36, GOLD),):
            w.ring(c + d * 106, d, R, 18, 15, 10, t)
        w.plate(c + d * 108, d, UP, (24, 16, 24), RUBY)
        w.plate(c + d * 114 + UP * 44, d, np.cross(UP, d) + UP * -0.35 * e, (13, 18, 70), RUBY)
    w.part = "untidy hair"
    for q in range(17):
        g = 2.4 * q; v = W.unit(UP + on_(g, 0, 0.62 * r.random() + 0.1)); b = c + UP * 74 + on_(g, 0, 34)
        if float(np.linalg.norm(b + v * 88)) < 1130:
            w.rod([b, b + v * (46 + 34 * r.random())], 10, 7, 38, RUBY, normal=on_(g, 0, 1))


def emu(w, c, f, k, phase, t):
    s = np.cross(UP, f); b = c + UP * 118 * k
    for o in W.fibonacci(26):
        w.plate(b + (f * o[0] * 1.35 + UP * o[1] + s * o[2]) * 46 * k, f * o[0] / 1.35 + UP * o[1] + s * o[2], f - UP * 0.5, (22 * k, 9 * k, 34 * k), t)
    w.rod([b + f * 48 * k + UP * 22 * k, b + f * 76 * k + UP * 78 * k, b + f * 92 * k + UP * 128 * k], 17 * k, 17 * k, 30 * k, JADE, normal=s); w.rod([b + f * 88 * k + UP * 142 * k, b + f * 136 * k + UP * 134 * k], 20 * k, 17 * k, 24 * k, GOLD, normal=UP)
    for e in (-1, 1):
        g = phase * e; h = b - UP * 44 * k + s * 14 * e * k; kn = h + (f * math.sin(g) - UP * math.cos(g)) * 42 * k; ft = kn + (f * math.sin(g - 0.9 * (e > 0)) - UP * math.cos(g - 0.9 * (e > 0))) * 46 * k; w.rod([h, kn, ft], 11 * k, 11 * k, 30 * k, JADE, normal=s); w.plate(ft + f * 12 * k, UP, f, (15 * k, 7 * k, 32 * k), JADE)


def field(w):
    r = np.random.default_rng(3)
    w.part = "field"
    for R in range(80, 850, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 20, R), UP, on_(a, 0, 1), (92, 14, 79), W.BLUE)
    w.part = "bank of the field"
    n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(5):
            y = -610 + 92 * j; R = 880 + 28 * j; R = min(R, math.sqrt(1122 ** 2 - (abs(y) + 48) ** 2) - 14); w.plate(on_(a, y, R), o + UP * 0.35, UP, (math.tau * R / n * 0.95, 14, 90), W.BLUE)
    w.part = "wheat"
    for q in range(330):
        a = 0.72 - (math.pi + 1.44) * r.random(); j = r.integers(0, 3); R = (800, 850, 878)[j] + 20 * r.random(); y = (-690, -600, -410)[j]; c = on_(a, y, R); u = W.unit(UP + on_(a + 1.57, 0, 0.35 * math.sin(6 * a)))
        h = 74 + 40 * r.random(); w.rod([c, c + u * h], 6, 6, h * 0.5, GOLD, normal=on_(a, 0, 1)); w.plate(c + u * (h + 17), on_(a, 0, 1), u, (13, 11, 36), GOLD)
    w.part = "post and wire"
    for k in range(22):
        a = 0.6 - k * (math.pi + 1.2) / 21; c = on_(a, -225, 975); w.rod([c, c + UP * 170], 20, 20, 52, W.BLUE, normal=on_(a, 0, 1))
        if k < 21 and k != 6:
            a2 = 0.6 - (k + 1) * (math.pi + 1.2) / 21; b = on_(a2, -225, 975)
            for h in (50, 98, 146):
                w.rod([c + (b - c) * t + UP * h for t in (0.1, 0.5, 0.9)], 6, 6, 60, W.BLUE, normal=UP)
    w.part = "wind pump"
    c = on_(-0.28, -220, 900); hub = c + UP * 520 + Z * 60
    for k in range(4):
        w.rod([c + (on_(math.pi / 2 * k + 0.7, 0, 84 * (1 - 0.8 * t)) + UP * 510 * t) for t in np.linspace(0, 1, 9)], 14, 14, 58, JADE, normal=X)
    for k in range(12):
        g = math.tau * k / 12; o = X * math.cos(g) + UP * math.sin(g); w.plate(hub + o * 92, W.unit(Z + np.cross(Z, o) * 0.5), o, (36, 7, 96), JADE if k % 2 else GOLD)
    w.ring(hub, Z, 26, 20, 12, 8, RUBY)


def war(w):
    w.part = "emu running away"
    for q in range(15):
        a = 0.40 - q * (math.pi + 0.8) / 14; R = 690 + 60 * (q % 2)
        if q in (3, 11):
            continue
        d = -1 if q % 5 == 2 else 1; f = on_(a - d * math.pi / 2, 0, 1); emu(w, on_(a, FL + 20, R), f, 0.95 + 0.15 * (q % 3), 0.85, RUBY if q % 3 else W.BLUE)
    w.part = "lorry on two wheels"
    c = np.array([610.0, FL + 70, 490.0]); f = W.unit(X * -0.75 + Z * 0.55); u = W.unit(UP + np.cross(UP, f) * 0.45); s = np.cross(u, f)
    pan(w, c + u * 40, u, f, 290, 120, JADE, 62, 14); pan(w, c + u * 84 + f * 76, f, s, 120, 78, JADE, 60, 12); pan(w, c + u * 76 + f * 112, u, f, 74, 104, JADE, 52, 12)
    for e in (-1, 1):
        pan(w, c + u * 66 - f * 60 + s * 62 * e, s, f, 150, 44, JADE, 50, 10)
        for z in (-92, 92):
            w.ring(c + f * z + s * 66 * e, s, 46, 24, 18, 13, GOLD); w.ring(c + f * z + s * 66 * e, s, 15, 24, 14, 6, RUBY)
    w.rod([c + u * 124 - f * 70, c + u * 150 - f * 190], 17, 17, 40, W.BLUE, normal=s); ball(w, c + u * 150 - f * 34, 27, u, GOLD, 16, 10); w.ring(c + u * 190 - f * 64, u, 32, 9, 26, 9, RUBY); w.ring(c + u * 112 - f * 34, u, 30, 50, 13, 8, RUBY)
    w.part = "man with a film camera"
    p, f, u, s = man(w, np.array([-440.0, FL, 700.0]), W.unit(X * 0.7 - Z * 0.2), RUBY, 0.95, GOLD, ((0.7, 0.4), (0.8, 0.5)), W.BLUE)
    w.ring(p(0, 322, 0), u, 60, 9, 34, 11, JADE); b = p(120, 292, 0); w.plate(b, s, f, (74, 54, 96), JADE); w.ring(b + f * 62, f, 18, 28, 9, 7, GOLD)
    for e in (-1, 1):
        w.ring(b + u * 66 - f * 34 * e, s, 30, 20, 10, 10, GOLD)
    w.part = "scoreboard"
    c = np.array([-720.0, FL + 190, 330.0]); f = W.unit(X * 0.75 + Z * 0.6); s = -np.cross(UP, f); pan(w, c, f, s, 250, 170, W.BLUE, 64, 12)
    for e in (-1, 1):
        w.rod([c + s * 100 * e - UP * 92, c + s * 100 * e - UP * 186], 16, 16, 46, GOLD, normal=f); w.plate(c + UP * 90 * e, f, s, (14, 20, 262), GOLD)
    for q in range(9):
        w.plate(c + f * 13 + s * (-96 + 22 * q + (8 if q > 4 else 0)) + UP * 34, f, UP + s * (0 if q % 5 != 4 else 2.2), (9, 9, 46 if q % 5 != 4 else 90), GOLD)
    w.ring(c + f * 13 - UP * 38 - s * 74, f, 20, 9, 10, 9, RUBY)


def build(w):
    tall_one(w)
    war(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shaggy feathers", "loose feather", "leg", "long neck", "head", "beak", "very orange eye", "untidy hair", "field", "bank of the field", "wheat", "post and wire", "wind pump", "emu running away", "lorry on two wheels", "man with a film camera", "scoreboard")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Harvesthome", "cytoplasm": ("Threshing", "streams"), "sky": "Longgrass"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ostrich", "element": "Mass", "count": 4},
    {"species": "Kangaroo", "element": "Time", "count": 4},
    {"species": "Grasshopper", "element": "Charge", "count": 4},
    {"species": "Echidna", "element": "Space", "count": 4},
]
HIVES = []
