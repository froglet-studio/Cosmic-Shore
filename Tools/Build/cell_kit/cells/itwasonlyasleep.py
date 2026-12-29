"""The drawers of the British Museum, in March 1850, in the wall where they keep the shells."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "itwasonlyasleep"
SEED = 5169
NAME = "Helix Desertorum, Egypt, Dead"
DESCRIPTION = "Somebody sent it from Egypt, in a box with a lot of other ones. A man took it out and looked it up. He put some glue on it, and stuck it on a card, and he wrote on the card in very small writing, and it went in the case. It was there for four years. People came past and looked at it. There was a school. Then one morning a man was dusting, and he saw that there was something on the paper. It was a sort of a shine, and it went round in a circle. He thought about it for a bit. Then he went and got a bowl of warm water, and he put the card in, and everybody stood round. For ten minutes nothing happened. Then it put its head out. It looked at them. It had been walking about on that card in the night, looking for the way off, and there was not one, and it had gone back in and shut the door and waited. They gave it some cabbage. It lived for another two years, in a jar, and somebody came and painted its portrait, and it is in a book. They did not send it back to Egypt. After that they went along all of the drawers, and they tapped on every single one. The core is the snail. It is looking at you, and it would like to know what year it is."
ORIGIN = {
    "maker": "a man who was good at labels",
    "today": "if nothing is happening then shut the door and wait",
    "needs": "a tall round room that is nothing but drawers and glass cases, thousands of them, some pulled out, with shells in rows on cards, cones, scallops, towers, stars and combs, each with a small label, ladders on rails, gas lamps, men with side whiskers and magnifying glasses crowding in, one with a feather duster and his mouth open, a bowl of warm water steaming, a cabbage with a bite out of it, a shiny track going round and round on a white card, and in the middle an enormous banded snail with its head out and two long eyes, stuck to a corner of its card, and rather cross",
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


def snail(w):
    """It would like to know what year it is."""
    c0 = np.array([90.0, 0.0, 0.0]); n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    w.part = "shell"
    def skin_(x, y, d):
        rr = math.acos(max(-1, min(1, float(d @ n)))); b = math.atan2(d @ u, d @ s); v = (b / math.tau + 1.55 * math.sqrt(rr + 0.02)) % 1.0
        if v < 0.10:
            return None                                              # the seam of the spiral
        return GOLD if v < 0.45 else RUBY if v < 0.58 else GOLD if v < 0.86 else W.BLUE
    coat(w, skin_, 2500, 488)
    w.part = "edge of the spiral"
    P = []
    for q in range(150):
        rr = 0.03 + 1.66 * q / 149; b = -math.tau * (1.55 * math.sqrt(rr + 0.02) - 0.05); d = n * math.cos(rr) + (s * math.cos(b) + u * math.sin(b)) * math.sin(rr); P.append(d * (512 + 10 * rr))
    Q = [P[0]]
    for p in P[1:]:
        if float(np.linalg.norm(p - Q[-1])) > 34:
            Q.append(p)
    w.rod(Q, 34, 30, 44, JADE, normal=lambda p: W.unit(p))
    w.part = "foot of the snail"
    for q in range(17):
        t = q / 16; x = -560 + 1130 * t; wd = 150 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.6; y = -556 + 40 * max(0, t - 0.75) ** 1 * 4
        for e in (-1, 0, 1):
            w.plate(np.array([x, y - 12 * abs(e), 90.0 + e * wd * 0.66]), W.unit(UP + Z * 0.35 * e), X, (wd * 0.62, 46, 66), JADE)
    w.part = "neck and head"
    H = [np.array(p) for p in ((540.0, -500, 100), (640.0, -430, 120), (700.0, -330, 140), (720.0, -220, 160), (705.0, -120, 190))]
    for q in range(4):
        a, b = H[q], H[q + 1]; w.ring((a + b) / 2, W.unit(b - a), 92 - 5 * q, 0.86 * float(np.linalg.norm(b - a)), 24, 14, JADE)
    h = H[-1] + UP * 14; ball(w, h, 92, UP, JADE, 33, 14)
    f = W.unit(Z * 0.85 - X * 0.25); t_ = np.cross(UP, f)
    w.part = "long eye"
    for e in (-1, 1):
        A = h + UP * 80 + t_ * 40 * e; B = A + UP * 190 + t_ * 60 * e + f * 40; w.rod([A + (B - A) * q + f * 24 * math.sin(math.pi * q) for q in np.linspace(0, 1, 6)], 26, 26, 36, JADE, normal=f); ball(w, B + UP * 26, 34, UP, W.BLUE, 18, 12); w.ring(B + UP * 28 + f * 38, f, 14, 13, 13, 8, RUBY)
        w.rod([h - UP * 20 + f * 84 + t_ * 40 * e, h - UP * 60 + f * 130 + t_ * 60 * e], 18, 18, 30, JADE, normal=UP)
        w.plate(B + UP * 62 + f * 26, W.unit(f + UP), t_ + UP * 0.45 * -e, (15, 14, 56), RUBY)
    w.part = "rather cross mouth"
    w.rod([h + f * 98 - UP * (30 + 18 * q * q) + t_ * 44 * q for q in np.linspace(-1, 1, 6)], 13, 17, 19, RUBY, normal=f)


def card(w):
    w.part = "card"
    for i in range(-7, 8):
        for j in range(-2, 5):
            c = np.array([92.0 * i, -628.0, 92.0 * j + 40])
            if float(np.linalg.norm(c)) < 1090:
                w.plate(c, UP, X, (88, 13, 88), W.BLUE)
    w.part = "glue"
    for q in range(11):
        g = 2.4 * q; w.plate(np.array([-420.0, -608.0, 160.0]) + on_(g, 0, 26 * math.sqrt(q)), UP, on_(g, 0, 1), (42, 16, 48), GOLD)
    w.part = "shiny track"
    P = [np.array([(420 + 120 * math.sin(1.9 * t)) * math.cos(t), -614.0, 230 + (170 + 60 * math.sin(2.7 * t)) * math.sin(t)]) for t in np.linspace(0, math.tau * 1.0, 60)]
    w.rod(P, 26, 9, 46, JADE, normal=UP)
    w.part = "very small writing"
    r = np.random.default_rng(2)
    for row in range(3):
        x = -330.0
        while x < 330:
            L = 20 + 46 * r.random(); w.plate(np.array([x + L / 2, -616.0, 470.0 + 34 * row - 60]), UP, X, (9, 10, L), RUBY if row else GOLD); x += L + 17


def drawers(w):
    n = 44; r = np.random.default_rng(21); TT = (GOLD, RUBY, JADE)
    def shell(c, o, kind, t, k):
        s = np.cross(UP, o)
        if kind == 0:
            for j in range(5):
                w.ring(c + UP * (-30 + 16 * j) * k, UP, (20 - 3.7 * j) * k, 14 * k, 9 * k, max(6, 9 - j), t)
        elif kind == 1:
            for q in range(-3, 4):
                g = 0.36 * q; d = UP * math.cos(g) + s * math.sin(g); w.rod([c - UP * 24 * k + d * 12 * k, c - UP * 24 * k + d * 62 * k], 13 * k, 10, 24 * k, t, normal=o, taper=lambda z: 0.6 + 0.6 * z)
        elif kind == 2:
            for q in range(5):
                g = math.tau * q / 5; d = UP * math.cos(g) + s * math.sin(g); w.rod([c + d * 8 * k, c + d * 44 * k], 17 * k, 11, 19 * k, t, normal=o, taper=lambda z: 1.2 - 0.7 * z)
        else:
            P = [c + (UP * math.cos(g) + s * math.sin(g)) * (6 + 5.2 * g) * k for g in np.linspace(0, 6.6, 11)]; w.rod(P, 13 * k, 13, 19 * k, t, normal=o)
    for k in range(n):
        a = math.tau * (k + 0.5) / n; o = on_(a, 0, 1); t = on_(a + math.pi / 2, 0, 1)
        if math.sin(a) > 0.74:
            continue
        for j in range(11):
            y = -620 + 118 * j; R = min(1035, math.sqrt(1108 ** 2 - (abs(y) + 60) ** 2) - 16); wd = math.tau * R / n
            case = (k // 2 + j) % 3 == 0 and 2 < j < 9
            if case:
                w.part = "glass case"; w.plate(on_(a, y, R + 8), o, UP, (wd * 0.94, 9, 112), W.BLUE); w.part = "shell on a card"; shell(on_(a, y + 4, R - 14), o, (k + 2 * j) % 4, TT[(k // 2 + j * 2) % 3], 0.95)
            else:
                out = r.random() < 0.13 and 1 < j < 9; q = 70 if out else 0; w.part = "drawer"; w.plate(on_(a, y, R - q), o, UP, (wd * 0.90, 18, 104), W.BLUE)
                if out:
                    w.plate(on_(a, y - 44, R - 34), UP, o, (wd * 0.84, 11, 56), JADE)
                w.part = "knob"; w.plate(on_(a, y - 16, R - q - 16), o, UP, (17, 15, 17), GOLD)
                w.part = "label"; w.plate(on_(a, y + 24, R - q - 13), o, t, (17, 8, wd * 0.42), RUBY if (k + j) % 4 == 0 else JADE)
    w.part = "ladder on a rail"
    for a in (-0.30, math.pi + 0.55):
        t = on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            w.rod([on_(a, FL + 60 + 980 * z, 800 + 70 * math.sin(math.pi * z)) + t * 34 * e for z in np.linspace(0, 1, 16)], 15, 15, 60, GOLD, normal=t)
        for q in range(13):
            z = (q + 0.5) / 13; c = on_(a, FL + 60 + 980 * z, 800 + 70 * math.sin(math.pi * z)); w.rod([c - t * 30, c + t * 30], 11, 11, 54, GOLD, normal=UP)
    w.part = "floor"
    for R in range(560, 800, 84):
        m = int(math.tau * R / 100)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 12, R), UP, on_(a, 0, 1), (94, 14, 79), W.BLUE)


def men(w):
    H = ((-640, 250, 0.9, 0.3, RUBY, 1.2, ((0.9, 0.4), (0.3, -0.7))), (-700, -120, 0.9, 0.3, GOLD, 1.15, ((0.6, 0.9), (0.6, 0.2))), (650, -260, -0.8, 0.5, RUBY, 1.15, ((0.7, 0.9), (0.7, 0.9))), (-560, 560, 0.7, 0.4, JADE, 1.1, ((0.9, 0.9), (0.4, -0.7))))
    for q, (x, z, fx, fz, t, k, hands) in enumerate(H):
        w.part = "man with whiskers"; p, f, u, s = man(w, np.array([float(x), FL, float(z)]), W.unit(X * fx + Z * fz), t, k, W.BLUE, hands, W.BLUE)
        for e in (-1, 1):
            w.plate(p(20, 276, 44 * e), s, u, (30, 13, 50), GOLD if t != GOLD else RUBY)
        if q == 0:
            w.part = "magnifying glass"; w.ring(p(150, 256, 60), f, 38, 13, 13, 13, GOLD); w.rod([p(134, 214, 60), p(118, 180, 60)], 15, 15, 32, GOLD, normal=f)
        if q == 3:
            w.part = "feather duster"; w.rod([p(110, 262, 56), p(170, 330, 56)], 13, 13, 42, GOLD, normal=u)
            for z_ in range(9):
                g = math.tau * z_ / 9; d = W.unit(np.array([math.cos(g), 0.9, math.sin(g)])); w.rod([p(174, 336, 56) + d * 34, p(174, 336, 56) + d * 88], 17, 9, 48, RUBY, normal=UP)
    w.part = "bowl of warm water"
    c = np.array([330.0, FL, 720.0])
    for j in range(3):
        w.ring(c + UP * (20 + 30 * j), UP, 60 + 14 * j, 28, 13, 17 + 3 * j, GOLD)
    for i in range(-1, 2):
        w.plate(c + UP * 76 + X * 42 * i, UP, Z, (39, 11, 104 - 24 * abs(i)), JADE)
    for e in (-1, 1):
        w.rod([c + UP * (110 + 110 * t) + X * (30 * e + 24 * math.sin(5 * t + e)) for t in np.linspace(0, 1, 6)], 16, 9, 21, W.BLUE, normal=Z)
    w.part = "cabbage"
    c = np.array([-250.0, FL + 60, 760.0])
    for q, d in enumerate(W.fibonacci(40)):
        if d @ W.unit(X + Z) > 0.72:
            continue
        w.plate(c + d * (62 + 8 * (q % 2)), W.unit(d + UP * 0.4), np.cross(d, UP) if abs(d[1]) < 0.9 else X, (40, 9, 46), JADE)


def build(w):
    snail(w)
    card(w)
    men(w)
    drawers(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shell", "edge of the spiral", "foot of the snail", "neck and head", "long eye", "rather cross mouth", "card", "glue", "shiny track", "very small writing", "glass case", "shell on a card", "drawer", "knob", "label", "ladder on a rail", "floor", "man with whiskers", "magnifying glass", "feather duster", "bowl of warm water", "cabbage")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Dinohall", "membrane": "Ascent", "cytoplasm": ("Barb", "whorl"), "sky": "Theycantseeme"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Shieldbug", "element": "Time", "count": 4},
    {"species": "Scallop", "element": "Charge", "count": 4},
    {"species": "Cassida", "element": "Space", "count": 4},
]
HIVES = []
