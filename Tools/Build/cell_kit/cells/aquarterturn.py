"""Lake Street in Chicago, in the spring of 1861, and all of it is going up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "aquarterturn"
SEED = 5284
NAME = "Nobody in the Hotel Noticed"
DESCRIPTION = "They had built it on a swamp. The mud came over your boots, and then it came over the horse. There was a sign stuck in one hole that said the way down to China. You could not put the drains under the street, because there was not any under. So they put the drains on the top and covered them with earth, and then the street was higher than the front doors. So they thought, well, we shall have to lift the town. They dug out under a hotel, a brick one, with five floors, and they put in five thousand screws. There was one man to every ten. A man blew a whistle, and everybody gave each of their screws a quarter of a turn. Then he blew it again. It went up six feet in the end. The hotel did not close. The people in it went up and down the front steps, and it did cross the mind of one of them that there had been fewer steps on Monday. They did a whole street at once after that, shops and offices and a bank, thirty-five thousand tons, and the ladies went on looking at hats. Not one window broke. The core is a screw. It has got a bit more to go."
ORIGIN = {
    "maker": "a man with a whistle",
    "today": "if the street is too high then lift everything else",
    "needs": "one gigantic screw with its thread winding round and round it, bars through it with men pushing on them, and a whole brick hotel standing on the top, with five floors of windows and people in them having tea, a street of tall brick shops all the way round standing on rows of small screws, with a man bent down at every few of them, mud underneath, a horse that is in it up to the middle, a man on a box with a whistle, a lady looking at hats in a window, front steps that do not reach the front door any more, a sign stuck in a hole that points down, a cat on a window sill, and a little boy who has noticed",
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



FL, UPF = -590.0, -400.0


def screw(w):
    r = np.random.default_rng(1861); w.part = "gigantic screw"; coat(w, lambda x, y, d: W.BLUE, 760, 470, size=(56, 13, 70)); n = 330; turns = 7.5
    for i in range(n):
        t = (i + 0.5) / n; y = -0.93 + 1.86 * t; q = math.sqrt(1 - y * y); a = -math.tau * turns * t; a2 = a - math.tau * turns / n; y2 = y + 1.86 / n; A = np.array([q * math.cos(a), y, q * math.sin(a)]); B = np.array([math.sqrt(max(0.01, 1 - y2 * y2)) * math.cos(a2), y2, math.sqrt(max(0.01, 1 - y2 * y2)) * math.sin(a2)]); g = W.unit(B - A); L = float(np.linalg.norm(B - A)) * 520
        w.part = "thread of the screw"; w.plate(A * 512, W.unit(np.cross(g, A)) , g, (62, 31, L * 0.97), GOLD)
    w.part = "bottom of the screw"
    for q in range(3):
        w.ring(UP * (-505 - 34 * q), UP, 150 + 62 * q, 30, 60, 16 + 6 * q, W.BLUE if q % 2 else RUBY)
    for k in range(4):
        a = 0.78 + math.pi / 2 * k; o = on_(a, 0, 1); t = on_(a + 1.5708, 0, 1); w.part = "bar through the screw"; w.rod([on_(a, -340, 440), on_(a, -340, 800)], 27, 27, 74, JADE, normal=UP)
        for q in range(2):
            c = on_(a, UPF - 74, 640 + 96 * q) + t * 62; w.part = "man pushing"; man(w, c, -t, (RUBY, GOLD)[q], 0.72, W.BLUE, ((0.8, 0.0), (0.8, 0.0)), JADE); w.part = "plank to push from"; w.plate(c - UP * 12 + t * 10, UP, o, (110, 14, 92), W.BLUE)


def window(w, c, o, s, T, k, r):
    """a window with a frame, and now and then somebody in it"""
    w.part = "window"; w.plate(c + o * 17, o, UP, (30 * k, 7, 46 * k), T)
    if r.random() < 0.38:
        w.part = "somebody having tea"; w.plate(c + o * 29 - UP * 11 * k, o, UP, (22 * k, 12, 17 * k), RUBY if T != RUBY else JADE); w.plate(c + o * 29 + UP * 8 * k, o, UP, (13 * k, 12, 14 * k), GOLD if T != GOLD else JADE)


def hotel(w):
    r = np.random.default_rng(5); w.part = "hotel on the top"; b = 556.0
    for i in range(4):
        for j in range(4):
            w.plate(np.array([-150.0 + 100 * i, b - 14, -150 + 100.0 * j]), UP, X, (97, 17, 97), W.BLUE)
    for q in range(5):
        y = b + 34 + 64 * q; k = 178.0
        for n in (Z, -Z, X, -X):
            s = np.cross(UP, n)
            for i in range(5):
                w.part = "hotel on the top"; c = n * k + s * (72 * (i - 2)) + UP * y; door = q == 0 and i == 2
                w.plate(c, n, s, (62, 17, 70), GOLD if door else RUBY)
                if not door:
                    window(w, c, n, s, W.BLUE if (i + q) % 5 else GOLD, 0.95, r)
    w.part = "roof of the hotel"; w.plate(UP * (b + 362), UP, X, (392, 16, 392), JADE); w.ring(UP * (b + 383), UP, 90, 24, 16, 14, GOLD)


def street(w):
    r = np.random.default_rng(35000); n = 20; R = 850.0
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.70:
            continue
        o = -on_(a, 0, 1); s = np.cross(UP, o); T = (RUBY, W.BLUE, GOLD, W.BLUE, JADE)[i % 5]; F = 5 + (i * 3 % 4); wd = math.tau * R / n * 0.92; w.part = "beam under the shops"; w.plate(on_(a, UPF, R + 20), UP, s, (150, 24, wd), W.BLUE)
        for q in range(F):
            y = UPF + 58 + 84 * q; c = on_(a, y, R)
            if np.linalg.norm(c) > 1070:
                break
            for v in range(3):
                w.part = "brick shop"; p = c + s * wd / 3 * (v - 1); w.plate(p, o, s, (81, 18, wd / 3 * 0.98), T)
                if q == 0 and v != 1:
                    w.part = "shop window"; w.plate(p + o * 14, o, s, (56, 7, wd / 3 * 0.7), GOLD if T != GOLD else JADE)
                elif q:
                    window(w, p, o, s, W.BLUE if T != W.BLUE else GOLD, 1.0, r)
                else:
                    w.part = "front door"; w.plate(p + o * 14 - UP * 6, o, UP, (36, 7, 66), RUBY if T != RUBY else W.BLUE)
            for e in (-1, 1):
                w.part = "brick shop"; w.plate(c + s * e * wd * 0.48 - o * 62, s, o, (81, 13, 104), T); window(w, c + s * e * wd * 0.48 - o * 62, s * e, o, W.BLUE if T != W.BLUE else GOLD, 1.0, r)
        w.part = "roof edge"; w.plate(on_(a, UPF + 58 + 84 * F - 34, R - 14), UP, s, (44, 17, wd), JADE if T != JADE else GOLD)
        for v in range(5):
            for z in range(2):
                w.part = "small screw"; p = on_(a, 0, R - 36 + 96 * z) + s * wd * 0.2 * (v - 2)
                for h in range(6):
                    w.plate(p + UP * (UPF - 22 - 15 * h), UP, o, (29 if h % 2 else 16, 13, 29 if h % 2 else 16), JADE)
                w.plate(p + UP * (FL + 58), UP, o, (40, 26, 40), GOLD)
        if i % 2 == 0:
            w.part = "man bent down at a screw"; p = on_(a, FL + 8, R - 92) + s * r.uniform(-40, 40); f = -o; w.plate(p + UP * 64 + f * 14, W.unit(UP - f * 0.6), f, (34, 25, 54), W.BLUE if T != W.BLUE else RUBY); w.plate(p + UP * 78 + f * 52, UP, f, (25, 25, 27), GOLD); w.plate(p + UP * 95 + f * 52, UP, f, (32, 9, 38), RUBY); w.rod([p + UP * 66 + f * 38, p + UP * 58 + f * 84], 11, 11, 28, GOLD, normal=s)
            for e in (-1, 1):
                w.rod([p + s * 11 * e + UP * 46 - f * 12, p + s * 13 * e + UP * 24 + f * 12, p + s * 13 * e], 14, 14, 26, JADE if T != JADE else RUBY, normal=s)
        elif i % 4 == 1:
            w.part = "front steps that do not reach"
            for q in range(4):
                w.plate(on_(a, FL + 16 + 26 * q, R - 150 + 25 * q), UP, s, (28, 24, 84), W.BLUE)


def mud(w):
    r = np.random.default_rng(6); w.part = "mud"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92.0 * i + 46 * (j % 2), 92.0 * j
            if x * x + z * z < 890 ** 2:
                w.plate(np.array([x, FL - 12 + r.uniform(-7, 7), z]), W.unit(UP + 0.13 * r.normal(size=3)), W.unit(Z + 0.3 * r.normal(size=3)), (90, 17, 90), W.BLUE if r.random() < 0.93 else GOLD)
    w.part = "horse in it up to the middle"; c = np.array([-330.0, FL, 640.0]); f = W.unit(np.array([0.85, 0, 0.5])); s = np.cross(UP, f)
    for q in range(4):
        w.plate(c + f * (-62 + 38 * q) + UP * 34, f, UP, (58, 36, 64), RUBY)
    for q in range(3):
        w.plate(c + f * (76 + 19 * q) + UP * (64 + 34 * q), W.unit(f * 0.8 - UP * 0.6), UP, (44 - 7 * q, 32, 42), RUBY)
    w.plate(c + f * 144 + UP * 142, W.unit(f - UP * 0.3), s, (30, 60, 30), RUBY); w.plate(c + f * 178 + UP * 132, f, s, (24, 9, 27), W.BLUE)
    for q in range(5):
        w.plate(c + f * (66 + 13 * q) + UP * (92 + 25 * q), s, UP, (12, 8, 27), GOLD)
    for e in (-1, 1):
        w.plate(c + f * 122 + s * 10 * e + UP * 170, f, UP, (10, 8, 22), RUBY); w.plate(c + f * 140 + s * 18 * e + UP * 150, s, UP, (9, 6, 9), JADE)
    w.rod([c - f * 78 + UP * 52, c - f * 108 + UP * 34, c - f * 112 + UP * 4], 14, 13, 26, GOLD, normal=s)
    w.part = "man on a box with a whistle"; c = np.array([60.0, FL, 760.0]); w.plate(c + UP * 26, UP, X, (74, 50, 74), GOLD); f = W.unit(np.array([0.25, 0, 1.0])); man(w, c + UP * 52, f, JADE, 0.84, GOLD, ((0.2, 0.95), (0.42, 0.72)), RUBY); w.plate(c + UP * 226, UP, X, (58, 10, 58), RUBY); w.plate(c + UP * 246, UP, X, (38, 30, 38), RUBY); w.ring(c + UP * 192 + f * 44, X, 9, 12, 7, 8, W.BLUE)
    w.part = "sign stuck in a hole"; c = np.array([310.0, FL, 700.0]); w.ring(c + UP * 6, UP, 52, 14, 24, 12, RUBY); w.plate(c + UP * 74, Z, UP, (12, 12, 150), GOLD); w.plate(c + UP * 118 + Z * 12, Z, X, (54, 9, 150), W.BLUE); w.part = "arrow that points down"; w.plate(c + UP * 122 + Z * 20, Z, UP, (11, 6, 36), RUBY)
    for e in (-1, 1):
        w.plate(c + UP * 108 + Z * 20 + X * 10 * e, Z, W.unit(UP + X * e), (9, 6, 26), RUBY)
    w.part = "lady looking at hats"; a = 0.64; c = on_(a, UPF + 14, 742); o = on_(a, 0, 1); s = np.cross(UP, o); w.plate(c - UP * 8, UP, s, (96, 15, 230), W.BLUE)
    w.ring(c + UP * 22, UP, 42, 44, 12, 11, JADE); w.ring(c + UP * 62, UP, 27, 36, 12, 9, JADE); w.plate(c + UP * 100, o, UP, (40, 26, 44), JADE); w.plate(c + UP * 136, o, UP, (26, 25, 28), GOLD); w.plate(c + UP * 156, UP, s, (56, 8, 56), RUBY); w.plate(c + UP * 169, W.unit(UP + s), o, (10, 19, 32), GOLD)
    w.part = "hat in the window"
    for q in range(3):
        p = on_(a, UPF + 58 + 30 * (q % 2), 806) + s * (q - 1) * 52; w.plate(p, UP, s, (38, 7, 38), (RUBY, JADE, RUBY)[q]); w.plate(p + UP * 12, UP, s, (22, 16, 22), (RUBY, JADE, RUBY)[q])
    w.part = "little boy who has noticed"; c = np.array([-120.0, FL, 780.0]); man(w, c, W.unit(np.array([0.3, 0, -1.0])), RUBY, 0.56, GOLD, ((0.6, 1.0), (0.2, -0.6)), JADE)
    w.part = "cat on a window sill"; c = np.array([110.0, 594.0, 212.0]); w.plate(c - UP * 14, UP, X, (30, 7, 52), GOLD); w.plate(c + UP * 6, UP, X, (19, 26, 31), JADE); w.plate(c + UP * 26 + X * 12, Z, UP, (19, 17, 18), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 39 + X * (12 + 6 * e), Z, UP, (7, 6, 9), JADE)


def build(w):
    screw(w)
    hotel(w)
    mud(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gigantic screw", "thread of the screw", "bottom of the screw", "bar through the screw", "man pushing", "plank to push from", "window", "somebody having tea", "hotel on the top", "roof of the hotel", "beam under the shops", "brick shop", "shop window", "front door", "roof edge", "small screw", "man bent down at a screw", "front steps that do not reach", "mud", "horse in it up to the middle", "man on a box with a whistle", "sign stuck in a hole", "arrow that points down", "lady looking at hats", "hat in the window", "little boy who has noticed", "cat on a window sill")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Casements", "cytoplasm": ("Fixings", "rays"), "sky": "Callboxes"}
FLORA = [
    {"species": "FanPalm", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.44},
]
FAUNA = [
    {"species": "WaterStrider", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
