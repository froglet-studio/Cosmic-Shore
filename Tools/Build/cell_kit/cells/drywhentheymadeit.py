"""A cave under the jungle in the south of Mexico, that is as full as it will go."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "drywhentheymadeit"
SEED = 5233
NAME = "It Was Dry When They Made It"
DESCRIPTION = "The water is so clear that you can not see it. The divers look as if they are flying. There is one round hole in the roof, and at about noon the Sun gets in, and one long bar of light goes all the way down to the floor, and turns round slowly, and goes out again. The trees up there have found the hole as well, and their roots come down through it like hair. All the way along there are icicles of stone, thousands of them, thick ones and thin ones, and that is the odd thing, because they do not grow in water. They grow in air, one drop at a time. So it was empty once. It was empty for a very long time, when there was so much ice in the world that the sea was a long way down. Then the ice went, and it filled up, quite slowly, about as fast as a bath with the tap just dripping. People had been in there before that. Near the wall there is a ring of stones, and black sticks in the middle of it, and they are burned. You can swim over it. Somebody sat there and got warm. There are some bones a bit further along, of a sloth as big as a car. The line on the floor has little arrows on it, and they all point to the way out. The core is where the roots stopped. They could not get any lower, so they went round."
ORIGIN = {
    "maker": "rain, and nobody hurrying",
    "today": "if it can only grow in air then there was air",
    "needs": "a great flooded cave as clear as nothing, stone icicles all over the roof, and stumps under them coming up, and some that have met in the middle, a round hole at the top with leaves looking over the edge, tree roots pouring down through it and winding round and round a ball in the middle, one long bar of light coming down at a slant with dust in it, a shimmer half way up where the sweet water lies on the salt, two divers hanging in the air with lamps, a thin white line along the floor with arrows on it, a ring of black stones with burned sticks in, the bones of a sloth, a clay pot, and a turtle who only came in to look",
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



FL = -680.0


def roots(w):
    r = np.random.default_rng(6); w.part = "root that went round and round"
    for q in range(15):
        n = W.unit(r.normal(size=3) + UP * 0.2); e1 = W.unit(np.cross(n, X + UP * 0.3)); e2 = np.cross(n, e1); m = 44; t = (RUBY, RUBY, GOLD)[q % 3]; wd = 48 - 2 * (q % 6); tw = r.uniform(-0.35, 0.35); lift = 500 + 13 * (q % 3)
        for k in range(m):
            f = lambda g: W.unit(e1 * math.cos(g) + e2 * math.sin(g) + n * (tw + 0.16 * math.sin(3 * g + q)))
            g = math.tau * k / m; p, p2 = f(g) * lift, f(g + math.tau / m) * lift; d = p2 - p; c = (p + p2) / 2; L = float(np.linalg.norm(d)); w.plate(c, W.unit(c), d / L, (wd, 24, L * 0.95), t)
    w.part = "small ball of roots"
    coat(w, lambda x, y, d: JADE if (int(20 * d[0] + 40) + int(20 * d[1] + 40)) % 3 == 0 else RUBY, 900, 480, size=(20, 9, 60))
    w.part = "root coming down"
    for q in range(13):
        g = math.tau * q / 13; top = on_(g, 1010, 130 + 26 * (q % 3)); bot = W.unit(on_(g + 0.9, 0.95, 0.62)) * 520; mid = (top + bot) / 2 + on_(g, 0, 50 + 24 * (q % 2)); w.rod([top, mid, bot], 22 + 6 * (q % 2), 22, 48, RUBY, normal=on_(g + 1.57, 0, 1))


def spike(w, x, z, top, L, r0, t, down=True):
    n = max(2, int(L / 58)); e = -1 if down else 1
    for i in range(n):
        f = 1 - i / n; rr = r0 * (0.16 + 0.84 * f ** 1.2); c = np.array([x, top + e * L * (i + 0.5) / n, z])
        if not 545 < float(np.linalg.norm(c)) < 1140 or float(np.linalg.norm(c)) - rr < 548:
            return
        if rr > 26:
            w.ring(c, UP, rr, L / n * 0.95, min(20, rr * 0.6), max(6, int(math.tau * rr / 44)), t)
        else:
            w.plate(c, X, UP, (rr * 1.5, rr * 1.5, L / n * 0.95), t)


def cave(w):
    r = np.random.default_rng(16); w.part = "rock"; n = 48
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1)
        if math.sin(a) > 0.76:
            continue
        for j in range(15):
            th = -0.60 + 0.125 * j; R = 1090 * math.cos(th)
            if R < 210:
                continue
            b = 20 * math.sin(4 * a + 2 * th) + 12 * r.random(); w.plate(on_(a, (1090 - b) * math.sin(th), (1090 - b) * math.cos(th)), W.unit(o * math.cos(th) + UP * math.sin(th) + r.normal(size=3) * 0.07), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * max(R, 240) / n * 0.93, 15, 126), W.BLUE)
    w.part = "stone icicle"
    for q in range(92):
        g = 2.39996 * q; R = 330 + 640 * math.sqrt((q + 0.5) / 92); x, z = R * math.cos(g), R * math.sin(g)
        if math.sin(g) > 0.78 and R > 620:
            continue
        top = math.sqrt(max(0, 1060 ** 2 - R * R)); spike(w, x, z, top, 110 + 330 * r.random() ** 1.8, 26 + 34 * r.random(), (JADE, JADE, W.BLUE)[q % 3])
    w.part = "stump coming up"
    for q in range(26):
        g = 2.39996 * q + 0.8; R = 560 + 270 * math.sqrt((q + 0.5) / 26); x, z = R * math.cos(g), R * math.sin(g)
        if math.sin(g) > 0.62:
            continue
        spike(w, x, z, FL, 100 + 200 * r.random(), 44 + 26 * r.random(), JADE if q % 3 == 0 else W.BLUE, False)
    w.part = "two that met in the middle"
    for a in (0.12, 2.95, -0.95, -2.2):
        for i in range(22):
            y = FL + 26 + 52 * i; R = 850
            if y > 590:
                break
            rr = 46 + 40 * abs(2 * (y - FL) / (590 - FL) - 1) ** 1.8; w.ring(on_(a, y, R), UP, rr, 49, 20, max(8, int(math.tau * rr / 40)), JADE if i % 4 == 0 else W.BLUE)
    w.part = "floor of silt"
    for R in range(60, 860, 84):
        m = max(6, int(math.tau * R / 100))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 18 + 14 * math.sin(3 * a + R), R), W.unit(UP + r.normal(size=3) * 0.05), on_(a, 0, 1), (math.tau * R / m * 0.95, 16, 79), W.BLUE)
    w.part = "leaf looking over the edge"
    for q in range(26):
        g = math.tau * q / 26; w.plate(on_(g, 1050 - 12 * (q % 3), 210 + 30 * (q % 2)), W.unit(on_(g, 0.8, 0.5)), W.unit(on_(g + 0.4, 0.3, -1)), (40, 9, 92), JADE)


def light(w):
    w.part = "bar of light"
    a, b = np.array([30.0, 1040.0, 60.0]), np.array([-520.0, FL, 560.0]); d = W.unit(b - a); e1 = W.unit(np.cross(d, Z)); e2 = np.cross(d, e1)
    for k in range(9):
        g = math.tau * k / 9; o = e1 * math.cos(g) + e2 * math.sin(g)
        for i in range(20):
            c = a + d * (50 + 91 * i) + o * (78 + 3 * i)
            if 560 < float(np.linalg.norm(c)) < 1110 and (3 * i + 2 * k) % 7:
                w.plate(c, o, d, (40, 6, 84), GOLD)
    w.part = "shimmer where the salt starts"
    for q in range(58):
        g = 2.39996 * q; R = 600 + 380 * math.sqrt((q + 0.5) / 58)
        if math.sin(g) > 0.84:
            continue
        w.plate(on_(g, 90 + 14 * math.sin(3 * g), R), W.unit(UP + on_(g, 0, 0.16 * math.sin(5 * g))), on_(g + 1.57, 0, 1), (22, 6, 92), W.BLUE)


def visitors(w):
    w.part = "diver hanging in the air"
    for q, (x, y, z, f) in enumerate(((640.0, 210.0, 330.0, (-0.8, -0.15, 0.3)), (-640.0, -120.0, 200.0, (0.7, 0.2, 0.4)))):
        c = np.array([x, y, z]); f = W.unit(np.array(f)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); t = (RUBY, JADE)[q]
        for i in range(3):
            w.plate(c - f * 40 * i, u, f, (74 - 6 * i, 50 - 4 * i, 38), t)
        for e in (-1, 1):
            w.ring(c - f * 36 + s * 58 * e, f, 17, 108, 8, 7, GOLD); w.rod([c - f * 104 + s * 20 * e, c - f * 176 + s * 30 * e + u * 18, c - f * 220 + s * 30 * e + u * 60], 25, 25, 38, t, normal=u); w.plate(c - f * 262 + s * 32 * e + u * 86, W.unit(u + f * 0.6), W.unit(-f + u * 0.4), (44, 9, 78), GOLD); w.rod([c + f * 10 + s * 42 * e, c + f * 58 + s * 60 * e - u * 20, c + f * 116 + s * 34 * e - u * 6], 20, 20, 34, t, normal=u)
        ball(w, c + f * 62 + u * 10, 33, u, GOLD, 18, 11); w.plate(c + f * 98 + u * 12, f, s, (22, 9, 46), JADE if t == RUBY else RUBY); p = c + f * 136 - u * 4
        for i in range(8):
            g = math.tau * i / 8; o = s * math.cos(g) + u * math.sin(g); w.plate(p + f * 70 + o * 26, W.unit(o - f * 0.22), W.unit(f + o * 0.24), (7, 6, 110), GOLD)
    w.part = "line with arrows on it"
    P = [np.array([-800 + 88.0 * i, FL + 26, 560 + 130 * math.sin(0.34 * i) - 0.00035 * (-800 + 88.0 * i) ** 2]) for i in range(19)]
    for i in range(18):
        d = P[i + 1] - P[i]; L = float(np.linalg.norm(d)); w.plate((P[i] + P[i + 1]) / 2, UP, d / L, (11, 9, L * 0.96), W.BLUE)
        if i % 3 == 1:
            s = np.cross(UP, d / L); c = P[i] + UP * 22
            for e in (-1, 1):
                w.plate(c + s * 15 * e, UP, W.unit(d / L - s * e * 0.8), (15, 9, 46), RUBY)
    w.part = "ring of stones where there was a fire"
    c = np.array([360.0, FL + 14, 690.0])
    for i in range(12):
        g = math.tau * i / 12; w.plate(c + on_(g, 4 * (i % 2), 104), W.unit(UP + on_(g, 0, 0.4)), on_(g + 1.57, 0, 1), (46, 40, 46), W.BLUE if i % 3 else JADE)
    for i in range(9):
        g = 2.39996 * i; w.plate(c + on_(g, 8 + 7 * (i % 3), 34), W.unit(UP + on_(g, 0, 0.4)), on_(g, 0.25, 1), (15, 13, 84), RUBY)
    w.part = "bones of a sloth as big as a car"
    c = np.array([-420.0, FL + 30, 660.0]); f = W.unit(np.array([0.92, 0, -0.38])); s = np.cross(UP, f)
    for i in range(11):
        w.plate(c + f * (-170 + 33 * i) + UP * (52 + 30 * math.sin(math.pi * i / 10)), UP, f, (30, 26, 25), GOLD)
        if 2 < i < 9:
            for e in (-1, 1):
                b = c + f * (-170 + 33 * i) + UP * (62 + 24 * math.sin(math.pi * i / 10)); w.rod([b + s * 20 * e, b + s * 76 * e - UP * 24, b + s * 74 * e - UP * 84], 11, 11, 40, GOLD, normal=f)
    h = c + f * 238 + UP * 48; w.plate(h, UP, f, (62, 54, 92), GOLD); w.plate(h + f * 62 - UP * 10, UP, f, (46, 36, 40), GOLD)
    for e in (-1, 1):
        w.plate(h + s * 33 * e + UP * 10 + f * 8, s, f, (18, 9, 22), RUBY)
        for k in range(3):
            w.plate(c + f * (110 - 20 * k) + s * (128 + 10 * k) * e - UP * 12, UP, W.unit(f + s * 0.4 * e), (11, 11, 62), GOLD)
    w.part = "clay pot"
    c = np.array([90.0, FL, 800.0])
    for y, R in ((14, 30), (38, 48), (62, 52), (86, 40), (106, 30)):
        w.ring(c + UP * y, UP, R, 22, 12, max(7, int(R / 4)), RUBY)
    w.part = "turtle who only came to look"
    c = np.array([-330.0, 470.0, 470.0]); f = W.unit(np.array([0.8, -0.3, 0.3])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c + f * 38 * i + s * 40 * j * (1 - 0.15 * abs(i)) + u * (22 - 9 * abs(j) - 7 * abs(i)), W.unit(u + s * 0.3 * j + f * 0.2 * i), f, (33, 9, 33), JADE)
    w.plate(c + f * 84, u, f, (28, 24, 38), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 38 + s * 86 * e, W.unit(u + s * 0.4 * e), W.unit(s * e - f * 0.4), (32, 9, 74), GOLD); w.plate(c - f * 60 + s * 52 * e, u, W.unit(s * e - f), (24, 9, 40), GOLD)


def build(w):
    roots(w)
    light(w)
    visitors(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "root that went round and round", "small ball of roots", "root coming down", "bar of light", "shimmer where the salt starts", "diver hanging in the air", "line with arrows on it", "ring of stones where there was a fire", "bones of a sloth as big as a car", "clay pot", "turtle who only came to look", "rock", "stone icicle", "stump coming up", "two that met in the middle", "floor of silt", "leaf looking over the edge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Fangs", "cytoplasm": ("Dust", "streams"), "sky": "Stalagmites"}
FLORA = [
    {"species": "StranglerFig", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Baobab", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.65},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Crocodile", "element": "Mass", "count": 3},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "FlyingFrog", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
