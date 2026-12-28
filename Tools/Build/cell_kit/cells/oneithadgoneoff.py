"""A laboratory in a small town in Illinois in 1943, where everything has got something growing on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "oneithadgoneoff"
SEED = 5148
NAME = "She Asked for One That Had Gone Off"
DESCRIPTION = "They had found the stuff by accident, on a dish by a window, and it could make people better. The trouble was that it made about as much in a year as you could get on a spoon. They gave it to a policeman, and it worked, and then they had not got any more. So they grew it in everything that they could think of. They grew it in baths. They grew it in milk churns, and biscuit tins, and six hundred bedpans, which are just the right shape. They wrote to the army and said, wherever you go, please send us some dirt. It came from all over the world in little bags. And there was a woman at the laboratory called Mary, and every morning she went round the shops and she asked for the worst one that they had. The greengrocer thought that it was a very sad story. They called her Mouldy Mary, and I do not think that she minded. One day there was a melon. It had a sort of a golden fur on it, and it smelt all right. They cut off the furry bit, and they ate the rest. The core is that melon. It made two hundred times as much as the one on the dish. Nearly all of the medicine in the whole world has come from that one furry bit. If you have ever had the pink one, off a spoon, then you have had some of the melon."
ORIGIN = {
    "maker": "a woman with a shopping bag, and a greengrocer who felt sorry for her",
    "today": "if it has gone off in the right way then keep it",
    "needs": "a laboratory with tall windows and long benches crowded with flasks, milk churns, biscuit tins and stacks of bedpans, each with a round patch of coloured fur growing in it, dishes with clear rings in them, a bath full of it, sacks of dirt with labels from all over the world, a woman in a hat with a shopping bag and a cabbage that is very bad, two men in white coats eating slices of melon, a spoon, a clock, and in the middle an enormous round melon with a net all over its skin, a stalk on top, one slice gone, and thick patches of golden fur",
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



FL = -720.0


def fur(w, c, n, R, t1, t2, m=0):
    """A round patch of it, with a clear ring."""
    n = W.unit(n); s, v = W.tangent_pair(n); k = 0
    while k < m:
        g = 2.39996 * k; q = R * math.sqrt((k + 0.5) / m); d = s * math.cos(g) + v * math.sin(g); w.plate(c + d * q + n * 9 * (1 - (q / R) ** 2), W.unit(n + d * 0.5 * q / R), W.unit(np.cross(n, d) + 0.2 * d), (R * 1.5 / math.sqrt(m), 13, R * 1.5 / math.sqrt(m)), t2 if q > R * 0.72 else t1); k += 1


def melon(w):
    """It had a sort of a golden fur on it, and it smelt all right."""
    patches = [spot(FACE, x, y, 1.0)[1] for x, y in ((-0.36, 0.26), (0.34, -0.28), (-0.72, -0.40))] + [W.unit(np.array(h)) for h in ((-0.8, 0.3, -0.5), (0.7, 0.4, -0.6), (0.1, -0.3, -0.95))]; sizes = (0.36, 0.30, 0.22, 0.35, 0.40, 0.45)
    cut0, cut1 = 0.42, 0.98                                            # the slice that they ate
    def inp(d):
        return any(math.acos(max(-1, min(1, float(d @ p)))) < z * (1 + 0.12 * math.sin(7 * math.atan2(d[1], d[0]))) for p, z in zip(patches, sizes))
    def lon(d):
        return math.atan2(d @ np.cross(UP, FACE), d @ FACE)
    def gone(d):
        return cut0 < lon(d) < cut1 and d[1] > -0.02 and d[1] < 0.93
    w.part = "melon"
    def skin_(x, y, d):
        if gone(d) or inp(d):
            return None
        return JADE if abs(math.sin(5 * lon(d))) > 0.16 else W.BLUE
    coat(w, skin_, 1500, 488)
    w.part = "net on the skin"
    r = np.random.default_rng(4)
    for k in range(210):
        d = W.fibonacci(210)[k] if k == 0 else NET[k]
        if gone(d) or inp(d) or d @ FACE < -0.35:
            continue
        s, v = W.tangent_pair(d); g = r.uniform(0, math.pi)
        for e in (0, 1.05, 2.1):
            q = s * math.cos(g + e) + v * math.sin(g + e); p = W.unit(d * 506 + q * 22) * 508
            w.plate(p, W.unit(p), q, (8, 13, 40), W.BLUE)
    w.part = "inside of the melon"
    for i in range(12):
        for j in range(10):
            a = cut0 + (cut1 - cut0) * (i + 0.5) / 12; y = 0.02 + 0.92 * (j + 0.5) / 10; h = math.asin(min(0.999, y)); d = spot(FACE, 0, 0, 1)[1]; side = np.cross(UP, FACE); o = W.unit(FACE - UP * (FACE @ UP)); d = (o * math.cos(a) + side * math.sin(a)) * math.cos(h) + UP * math.sin(h); w.plate(d * 432, d, UP - d * d[1], (20 * math.cos(h) + 1, 13, 38), RUBY)
    for k in range(13):
        a = cut0 + 0.06 + (cut1 - cut0 - 0.12) * ((k * 0.618) % 1); y = 0.12 + 0.62 * k / 13; h = math.asin(y); side = np.cross(UP, FACE); o = W.unit(FACE - UP * (FACE @ UP)); d = (o * math.cos(a) + side * math.sin(a)) * math.cos(h) + UP * math.sin(h); w.plate(d * 446, d, UP, (13, 11, 24), GOLD)
    w.part = "golden fur"
    for p, z in zip(patches, sizes):
        R = math.tan(z) * 480; s, v = W.tangent_pair(p); m = int(150 * (z / 0.36) ** 2)
        for k in range(m):
            g = 2.39996 * k; q = z * math.sqrt((k + 0.5) / m); d = W.unit(p * math.cos(q) + (s * math.cos(g) + v * math.sin(g)) * math.sin(q)); h = 34 + 30 * (1 - (q / z) ** 2) * (0.7 + 0.3 * math.sin(5 * k)); w.plate(d * (484 + h / 2 + 8), W.unit(np.cross(d, s + 0.3 * v)), W.unit(d + 0.35 * (s * math.sin(3 * k) + v * math.cos(2 * k))), (17, 14, h), GOLD if k % 9 else W.BLUE)
    w.part = "stalk"
    w.rod([UP * (500 + 60 * t) + X * 70 * t * t for t in np.linspace(0, 1.5, 6)], 52, 48, 34, GOLD, normal=Z, taper=lambda t: 1.3 - 0.5 * t); w.ring(UP * 506, UP, 70, 18, 30, 12, W.BLUE)


NET = W.fibonacci(210)


def flask(w, c, k, t):
    for h, r, b in ((12, 52, t), (36, 46, t), (60, 34, JADE), (84, 20, JADE), (108, 14, JADE), (126, 18, JADE)):
        w.ring(c + UP * h * k, UP, r * k, 22 * k, 9, max(7, int(r / 4)), b)


def churn(w, c, k, t, f):
    for h, r in ((20, 62), (62, 62), (104, 62), (144, 54), (176, 36), (206, 44)):
        w.ring(c + UP * h * k, UP, r * k, 38 * k if h < 140 else 28 * k, 12, max(8, int(r / 4.4)), W.BLUE if h not in (176,) else JADE)
    fur(w, c + UP * 214 * k, UP, 42 * k, t, W.BLUE, 18)
    for e in (-1, 1):
        w.rod([c + UP * 190 * k + np.cross(UP, f) * 40 * k * e, c + UP * 160 * k + np.cross(UP, f) * 78 * k * e, c + UP * 126 * k + np.cross(UP, f) * 62 * k * e], 12, 12, 30, JADE, normal=f)


def bedpan(w, c, n, k, t):
    n = W.unit(n); w.ring(c, n, 56 * k, 26, 15, 15, W.BLUE); w.ring(c - n * 14, n, 40 * k, 10, 22, 11, JADE); fur(w, c - n * 2, n, 34 * k, t, t, 13); s = np.cross(UP, n) if abs(n[1]) < 0.9 else X; w.rod([c + W.unit(s) * 62 * k, c + W.unit(s) * 112 * k], 24, 16, 26, W.BLUE, normal=n)


def lab(w):
    w.part = "wall"
    n = 40
    for j in range(13):
        y = -640 + 100 * j; R = min(1045, math.sqrt(1112 ** 2 - (abs(y) + 50) ** 2) - 10)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.73:
                continue
            win = k % 5 in (1, 2, 3) and 4 <= j <= 9
            if not win:
                w.part = "wall"; w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 14, 95), W.BLUE)
            else:
                w.part = "tall window"; w.plate(on_(a, y, R + 6), on_(a, 0, 1), UP, (math.tau * R / n * 0.80, 9, 84), JADE if (j + k) % 4 else W.BLUE)
    w.part = "floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            if i * i + j * j < 70:
                w.plate(np.array([96.0 * i, FL - 10, 96.0 * j]), UP, X, (91, 14, 91), W.BLUE if (i + j) % 6 else JADE)
    m = 0
    for y, R in ((-420, 900), (-160, 940), (330, 930)):
        w.part = "bench"
        for k in range(46):
            a = math.tau * (k + 0.5) / 46
            if math.sin(a) < 0.70:
                w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (130, 9, 118), GOLD)
        for k in range(24):
            a = math.tau * (k + 0.5) / 24; m += 1
            if math.sin(a) > 0.66:
                continue
            o = on_(a, 0, 1); c = on_(a, y + 14, R - 12); t = (RUBY, GOLD, JADE)[(m // 2) % 3]
            if m % 3 == 0:
                w.part = "flask"; flask(w, c, 1.15, t)
            elif m % 3 == 1:
                w.part = "bedpan"; bedpan(w, c + UP * 62, W.unit(-o + UP * 0.25), 1.0, t)
            else:
                w.part = "milk churn"; churn(w, c, 0.85, t, -o)
    w.part = "bath full of it"
    c = np.array([660.0, FL, 300.0])
    for h, rx, rz, t in ((40, 96, 170, W.BLUE), (84, 112, 190, W.BLUE), (126, 124, 204, JADE)):
        for k in range(26):
            g = math.tau * k / 26; q = np.array([rx * math.cos(g), float(h), rz * math.sin(g)]); w.plate(c + q, W.unit(np.array([math.cos(g) / rx, 0, math.sin(g) / rz])), UP, (math.tau * (rx + rz) / 2 / 26 * 0.95, 14, 41), t)
    for k in range(60):
        g = 2.39996 * k; q = math.sqrt((k + 0.5) / 60); w.plate(c + np.array([104 * q * math.cos(g), 118 + 12 * math.sin(2 * k), 180 * q * math.sin(g)]), W.unit(UP + 0.4 * on_(3 * k, 0, 1)), X, (30, 22, 30), RUBY if q < 0.7 else GOLD)


def people(w):
    w.part = "Mary"
    c = np.array([-470.0, FL, 480.0]); p, f, u, s = man(w, c, W.unit(X * 0.7 + Z * 0.5), RUBY, 1.3, GOLD, ((0.5, -0.5), (0.6, 0.35)), W.BLUE)
    w.part = "skirt and hat"
    for j in range(3):
        w.ring(p(0, 160 - 40 * j), UP, 72 + 13 * j, 37, 14, 16, RUBY)
    w.ring(p(4, 424), UP, 66, 13, 40, 17, JADE); w.ring(p(4, 446), UP, 40, 30, 16, 12, JADE); w.rod([p(0, 440, 44), p(-30, 500, 70), p(-70, 520, 80)], 20, 9, 30, GOLD, normal=f)
    w.part = "shopping bag"
    q = p(80, 150, -92)
    for a, b, n_ in ((f, 100, s), (f, 100, -s), (s, 60, f), (s, 60, -f)):
        w.plate(q + n_ * (30 if abs(n_ @ s) > 0.5 else 50), n_, a, (110, 10, b), GOLD)
    w.rod([q + UP * 54 - f * 34, q + UP * 110, q + UP * 54 + f * 34], 9, 9, 32, GOLD, normal=s); ball(w, q + UP * 74, 36, UP, JADE, 20, 10)
    w.part = "very bad cabbage"
    q = p(92, 344, 66); ball(w, q, 44, UP, JADE, 22, 11); fur(w, q + f * 40 + UP * 14, f + UP * 0.4, 26, GOLD, GOLD, 12)
    w.part = "man who is eating the rest"
    for x, z, k in ((-770, 60, 1.1), (790, -60, 1.1)):
        p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(-X * np.sign(x) + Z * 0.8), W.BLUE, k, GOLD, ((0.75, 0.35), (0.7, 0.35)), W.BLUE)
        q = p(150 * k, 292 * k)
        w.rod([q + s * 66 * math.sin(t) - u * 62 * math.cos(t) + u * 40 for t in np.linspace(-1.2, 1.2, 8)], 24, 22, 24, JADE, normal=f); w.rod([q + s * 44 * math.sin(t) - u * 40 * math.cos(t) + u * 40 for t in np.linspace(-1.2, 1.2, 6)], 24, 18, 20, RUBY, normal=f); w.part = "man who is eating the rest"
    w.part = "dish by the window"
    for x, z, t in ((120, 760, GOLD), (300, 690, JADE)):
        c = np.array([float(x), FL + 14, float(z)]); w.ring(c, UP, 92, 24, 13, 24, JADE if t != JADE else W.BLUE); fur(w, c + UP * 2, UP, 38, t, W.BLUE, 24)
        for k in range(15):
            g = math.tau * k / 15; w.ring(c + on_(g, 0, 70), UP, 8, 9, 6, 6, RUBY)
    w.part = "bag of dirt"
    for k, (x, z) in enumerate(((-250, 740), (-130, 790), (-660, 250), (560, -470), (-520, -520))):
        c = np.array([float(x), FL, float(z)]); ball(w, c + UP * 44, 48, UP, (W.BLUE, RUBY, GOLD)[k % 3], 24, 13, tall=0.95); w.ring(c + UP * 98, UP, 18, 26, 12, 8, GOLD if k % 3 != 2 else RUBY); w.plate(c + UP * 56 + Z * 52, Z, X, (30, 8, 46), JADE)


def build(w):
    melon(w)
    people(w)
    lab(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "melon", "net on the skin", "inside of the melon", "golden fur", "stalk", "wall", "tall window", "floor", "bench", "flask", "bedpan", "milk churn", "bath full of it", "Mary", "skirt and hat", "shopping bag", "very bad cabbage", "man who is eating the rest", "dish by the window", "bag of dirt")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Foam", "cytoplasm": ("Laboratory", "clumps"), "sky": "Laboratory"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Vorticella", "element": "Mass", "count": 4},
    {"species": "Paramecium", "element": "Time", "count": 4},
    {"species": "Tardigrade", "element": "Charge", "count": 4},
    {"species": "Rotifer", "element": "Space", "count": 4},
]
HIVES = []
