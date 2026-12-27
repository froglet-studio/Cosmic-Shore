"""Under a field just outside Paris, in about 1787, at two o'clock in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "donotguardthem"
SEED = 5182
NAME = "Please Do Not Guard Them Too Well"
DESCRIPTION = "Nobody would eat them. They were lumpy, and they were not in the Bible, and everybody knew that they gave you spots. There was a chemist who knew better, because he had been in prison in Prussia for three years, and had had nothing else, and was very well. He tried giving dinners. He gave the queen the flowers to put in her hair. People said, how nice, and had some bread. So he asked the king for a field, a bad one, all sand, and he planted it, and then he asked for some soldiers to go round it. They had bayonets, and they were told to look as fierce as they could, and not to let anybody near. And they were told that at six o'clock they could all go home. And that if anyone offered them money, to take it. People came and looked at the soldiers. They thought, well, whatever it is, it must be good. After it got dark the field was full of people, in their stockings, with sacks, all being terribly quiet, and all bumping into each other. He came out in the morning, and there were holes everywhere, and he was so happy that he cried. The core is the best one. Somebody has just got two fingers on it."
ORIGIN = {
    "maker": "a chemist who wanted to be robbed",
    "today": "if it is guarded then it must be worth having",
    "needs": "under the ground, looking up, a round space in sandy soil with stones and long roots and stalks hanging down, potatoes of every size on strings with eyes and small sprouts, worms, a mole with its hands over its nose, a beetle, hands coming down through the roof in a ring with the fingers open, holes with moonlight in them and faces looking in, the soles of a lot of stockings, leaves and white flowers along the top, two soldiers walking off home with their backs turned, a sack, and in the middle one enormous potato with dents and a sprout and a very calm look",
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


def potato(w):
    """Somebody has just got two fingers on it."""
    r = np.random.default_rng(14); eyes = [W.unit(d + r.normal(0, 0.16, 3)) for d in W.fibonacci(19)]
    w.part = "best potato"
    def skin_(x, y, d):
        m = max(float(d @ q) for q in eyes)
        if m > 0.9935:
            return None
        return GOLD if m < 0.9995 else None
    coat(w, skin_, 2500, 492)
    w.part = "eye of the potato"
    for q in eyes:
        s, v = W.tangent_pair(q); up_ = W.unit(UP - q * float(UP @ q) + 1e-3 * X); side = np.cross(up_, q)
        for k in range(7):
            g = -1.25 + 2.5 * k / 6; o = up_ * math.cos(g) * 0.7 + side * math.sin(g); w.plate(q * 508 + o * 62, q + o * 0.2, np.cross(q, o), (17, 26, 25), RUBY)
        w.plate(q * 492 - up_ * 8, q, side, (20, 18, 28), JADE)
    w.part = "sprout"
    for a, y in ((0.7, 0.75), (2.3, 0.95), (4.4, 0.60)):
        d = W.unit(on_(a, 0, math.cos(y)) + UP * math.sin(y)); s, v = W.tangent_pair(d); P = [d * (505 + 210 * t) + s * 46 * math.sin(4 * t) for t in np.linspace(0, 1, 7)]; w.rod(P, 30, 26, 38, JADE, normal=s, taper=lambda t: 1.1 - 0.4 * t)
        for e in (-1, 1):
            w.plate(P[-1] + d * 26 + s * 26 * e, W.unit(v + d * 0.2), d + s * 0.7 * e, (32, 9, 58), JADE)
    w.part = "stalk"
    w.rod([np.array([14 * math.sin(5 * t), 505 + 390 * t, 10 * math.cos(6 * t)]) for t in np.linspace(0, 1, 9)], 26, 26, 48, JADE, normal=Z)


def soil(w):
    r = np.random.default_rng(9)
    w.part = "sandy soil"
    for d in W.fibonacci(760):
        if d[1] > 0.55 or (d[2] > 0.70 and abs(d[1]) < 0.60) or d[1] < -0.80:
            continue
        R = 1040 + 42 * r.random(); w.plate(d * R, W.unit(d + 0.20 * r.normal(size=3)), np.cross(UP, d), (96, 22, 112), W.BLUE)
    w.part = "stone in the soil"
    for q in range(16):
        a = 0.62 - q * (math.pi + 1.24) / 15; y = -420 + 180 * math.sin(2.3 * q); c = on_(a, y, 900); ball(w, c, 40 + 14 * (q % 3), UP, W.BLUE, 25, 11, tall=0.75)
    w.part = "floor of sand"
    for R in range(80, 800, 84):
        m = int(math.tau * R / 98)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 84) % 2)) / m; w.plate(on_(a, FL - 13 + 10 * math.sin(3 * a + 0.02 * R), R), UP + on_(a, 0, 0.1 * math.sin(5 * a)), on_(a, 0, 1), (90, 15, 78), W.BLUE)
    w.part = "smaller potato on a string"
    for q in range(15):
        a = 0.52 - q * (math.pi + 1.04) / 14; R = 790 - 70 * (q % 3); y = -60 - 200 * (q % 3) + 90 * math.sin(q); c = on_(a, y, R); r_ = 58 + 18 * ((q * 2) % 3); ball(w, c, r_, W.unit(UP + X * math.sin(q)), GOLD, 27, 13, tall=1.25)
        for k in range(3):
            g = 2.1 * k + q; o = W.unit(-on_(a, 0, 1) + UP * 0.6 * math.sin(g) + np.cross(UP, on_(a, 0, 1)) * 0.7 * math.cos(g)); w.plate(c + o * (r_ * 1.1 + 11), o, np.cross(UP, o), (11, 12, 22), RUBY)
        w.rod([c + UP * (r_ * 1.25 + 10), c + UP * 230 + X * 30 * math.sin(q), on_(a, 520, R * 0.93)], 11, 11, 44, JADE, normal=on_(a, 0, 1))
    w.part = "root"
    for q in range(22):
        a = 0.6 - q * (math.pi + 1.2) / 21; P = [on_(a + 0.09 * math.sin(5 * t + q), 520 - (420 + 160 * (q % 3)) * t, 950 - 40 * t) for t in np.linspace(0, 1, 9)]; w.rod(P, 17, 14, 46, JADE if q % 2 else W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 1.0 * t)


def hands(w):
    """In their stockings, with sacks, all being terribly quiet."""
    for q in range(8):
        a = 0.46 - q * (math.pi + 0.92) / 7; K = 1.75; low = 60 - 190 * (q % 2); base = on_(a, 660, 790); aim = W.unit(on_(a, low, 670) - base); s = W.unit(np.cross(aim, Z - on_(a, 0, 0.35))); n = np.cross(s, aim); L = 660.0 - low - 40; t = RUBY
        w.part = "sleeve"; m = int((L - 190) / 52)
        for j in range(m):
            w.ring(base + aim * (26 + 52 * j), aim, 66 - 2 * j, 48, 14, 13, t)
        w.part = "hand coming down"; p = base + aim * (L - 120)
        w.rod([base + aim * (26 + 52 * m - 20), p - aim * 30], 74, 52, 44, JADE, normal=n); pan(w, p + aim * 26, n, aim, 104, 118, JADE, 54, 34)
        for k in range(4):
            b = p + aim * 84 + s * (-46 + 31 * k); v = W.unit(aim + s * 0.20 * (k - 1.5)); w.rod([b, b + v * 62, b + v * 112 - n * 30], 25, 25, 36, JADE, normal=n)
        b = p + s * 74; w.rod([b, b + W.unit(aim * 0.5 + s * 0.9) * 84], 27, 26, 38, JADE, normal=n)
    w.part = "two fingers on it"
    for x in (-74, 0, 74):
        up_ = 0 if x < 74 else 120
        w.rod([np.array([190.0 + x, 800.0, 330.0]), np.array([170.0 + x, 680.0 + 0.5 * up_, 350.0 + up_]), np.array([150.0 + 0.8 * x, 545.0 + up_, 250.0 + 1.6 * up_])], 58, 54, 62, JADE, normal=Z, taper=lambda t: 1.1 - 0.25 * t)
    pan(w, np.array([196.0, 830.0, 320.0]), Z, X, 220, 90, JADE, 60, 60)
    for j in range(3):
        w.ring(np.array([206.0 + 14 * j, 900.0 + 46 * j, 310.0]), UP + X * 0.3, 104 + 4 * j, 44, 18, 17, RUBY)


def top(w):
    w.part = "edge of a hole"
    for k in range(44):
        a = math.tau * k / 44
        if math.sin(a) < 0.80:
            w.plate(on_(a, 610, 860 + 14 * math.sin(5 * a)), UP - on_(a, 0, 0.4), on_(a, 0, 1), (110, 24, 90), W.BLUE)
    w.part = "leaf and flower"
    for q in range(20):
        a = 0.66 - q * (math.pi + 1.32) / 19; c = on_(a, 650, 800); h = 120 + 40 * (q % 3); u = W.unit(UP - on_(a, 0, 0.35)); w.rod([c, c + u * h], 13, 13, 40, JADE, normal=on_(a, 0, 1))
        for k in range(4):
            g = math.tau * k / 4 + q; o = on_(g, 0, 1); p = c + u * h * (0.5 + 0.12 * k) + o * 48
            if float(np.linalg.norm(p)) < 1100:
                w.plate(p, UP + o * 0.4, o, (42, 9, 76), JADE)
        if q % 2 == 0:
            p = c + u * (h + 14)
            for k in range(5):
                g = math.tau * k / 5; o = on_(g, 0, 1); w.plate(p + o * 27, u - o * 0.3, o, (30, 9, 38), W.BLUE)
            w.plate(p + u * 12, u, X, (17, 20, 17), GOLD)
    w.part = "soldier going home"
    for a, t in ((-1.25, RUBY), (-1.90, RUBY)):
        c = on_(a, 640, 640); f = on_(a, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            w.rod([c + s * 20 * e, c + s * 18 * e + UP * 88 + f * 14 * e], 26, 26, 42, W.BLUE, normal=f)
        for j in range(3):
            w.ring(c + UP * (112 + 33 * j), UP, 40, 30, 16, 10, t)
        for e in (-1, 1):
            w.rod([c + UP * 112 + s * 34 * e - f * 42, c + UP * 184 - s * 34 * e - f * 42], 11, 8, 40, GOLD, normal=f)
        ball(w, c + UP * 226, 28, UP, GOLD, 17, 10); w.plate(c + UP * 262, UP, s, (44, 15, 110), RUBY); w.rod([c + s * 56 + UP * 100, c + s * 60 + UP * 330], 9, 9, 52, W.BLUE, normal=f)
    w.part = "mole with its hands over its nose"
    c = np.array([-330.0, FL + 30, 740.0]); f = W.unit(X * 0.35 + Z); s = np.cross(UP, f); ball(w, c + UP * 54, 74, UP, RUBY, 31, 14); w.rod([c + UP * 62 + f * 70, c + UP * 66 + f * 122], 24, 24, 27, GOLD, normal=UP)
    for e in (-1, 1):
        w.rod([c + UP * 40 + s * 62 * e, c + UP * 58 + s * 40 * e + f * 92], 24, 22, 34, RUBY, normal=UP)
        for k in range(4):
            w.plate(c + UP * (72 + 0 * k) + s * (24 * e) + f * 108 + UP * (13 * (k - 1.5)), s, f, (10, 10, 44), GOLD)
    w.part = "worm"
    for x, z, y in ((350, 720, FL + 26), (520, 560, FL + 26)):
        w.rod([np.array([x + 130.0 * (t - 0.5) * 2, y + 24 * abs(math.sin(5 * t)), z + 36 * math.sin(6 * t)]) for t in np.linspace(0, 1, 14)], 27, 27, 25, lambda k, n: GOLD if k == n // 3 else RUBY, normal=UP)


def build(w):
    potato(w)
    hands(w)
    top(w)
    soil(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "best potato", "eye of the potato", "sprout", "stalk", "sandy soil", "stone in the soil", "floor of sand", "smaller potato on a string", "root", "sleeve", "hand coming down", "two fingers on it", "edge of a hole", "leaf and flower", "soldier going home", "mole with its hands over its nose", "worm")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flasks", "membrane": "Windmill", "cytoplasm": ("Grain", "braid"), "sky": "Scarecrows"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Warthog", "element": "Time", "count": 4},
    {"species": "Rootvole", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
