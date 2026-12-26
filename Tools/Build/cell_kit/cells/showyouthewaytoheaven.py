"""The inside of the biggest telescope in the world, in August 1787, before they have put it up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "showyouthewaytoheaven"
SEED = 5157
NAME = "Mind Your Head, My Lord Bishop"
DESCRIPTION = "It was forty feet long. It was so big that you could walk down it. A king came to have a look, and he had an archbishop with him, and the archbishop did not very much want to go in, because it was dark and he had good shoes on. So the king held out his hand. Come along, he said, my lord bishop. I will show you the way to heaven. It was quite a good one, for a king, and he told people about it for years. The man who made it used to play the organ. He had a sister, and she used to sing. He had to rub the mirror to get it smooth, and if you stop then you spoil it, so once he rubbed it for sixteen hours, and she stood there, and she put the food into his mouth, in bits, and read him a story. Then he looked at the sky, and she wrote down what he said, all night, in a garden, and the ink froze. He found a planet. He wanted to call it George. And on the nights when he was away, she used to go up on the roof with a little one of her own, and she found eight comets. The core is the mirror. It has got everything in it. When it got old they hung it in the hall, and they had all of the family inside the tube, at Christmas, and they sang a song. The sheep used to go in when it rained."
ORIGIN = {
    "maker": "a man who played the organ, and his sister",
    "today": "if you stop rubbing then you have to start again",
    "needs": "the inside of a huge iron tube, ring after ring of riveted plates with ladders and ropes outside it, the far end open to the stars, a planet and eight little comets with tails going across it, a king in a crown holding out his hand to an archbishop in a tall pointed hat, a man rubbing with both arms and a woman beside him with a plate of sandwiches, a desk with a lamp and a frozen bottle of ink, a harp and a little organ, sheep who have come in out of the rain, and in the middle an enormous polished metal mirror in an iron ring with the whole sky in it, a spiral and stars, all the wrong way round",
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



FL = -650.0


def mirror(w):
    """It has got everything in it."""
    n = FACE; s = np.cross(UP, FACE); u = np.cross(n, s)
    w.part = "mirror"
    def skin_(x, y, d):
        g = math.acos(max(-1, min(1, float(d @ n))))
        if g > 1.02:
            return W.BLUE
        b = math.atan2(d @ u, d @ s); v = (b * 2 / math.tau - 0.95 * math.log(g + 0.09)) % 1.0
        return JADE if v < 0.42 or g < 0.15 else W.BLUE
    coat(w, skin_, 2300, 488)
    w.part = "star in the mirror"
    r = np.random.default_rng(6)
    for q in range(64):
        g = 0.18 + 0.80 * math.sqrt(r.random()); b = r.random() * math.tau; d = W.unit(n * math.cos(g) + (s * math.cos(b) + u * math.sin(b)) * math.sin(g)); k = 11 + 11 * r.random() ** 2; tt = GOLD if q % 3 else RUBY; a1, a2 = W.tangent_pair(d)
        w.plate(d * 516, d, a1, (k, 13, k * 3.0), tt); w.plate(d * 531, d, a2, (k, 13, k * 3.0), tt)
    w.part = "middle of the spiral"
    ball(w, n * 512, 46, n, GOLD, 20, 14)
    w.part = "iron ring"
    for g, t, b in ((1.06, GOLD, 44), (1.17, RUBY, 44), (1.28, GOLD, 44)):
        m = int(math.tau * math.sin(g) * 520 / 56)
        for k in range(m):
            b_ = math.tau * k / m; o = s * math.cos(b_) + u * math.sin(b_); d = W.unit(n * math.cos(g) + o * math.sin(g)); w.plate(d * 526, d, np.cross(n, o), (b, 34, 52), t)
    w.part = "bolt"
    for k in range(16):
        b_ = math.tau * k / 16; o = s * math.cos(b_) + u * math.sin(b_); d = W.unit(n * math.cos(1.17) + o * math.sin(1.17)); w.ring(d * 556, d, 15, 20, 15, 7, JADE)


def tube(w):
    w.part = "iron plate"
    N = 38
    def R_(z):
        return min(800.0, math.sqrt(1085 ** 2 - (abs(z) + 60) ** 2) - 8)
    zs = [640 - 116 * j for j in range(13)]
    for j, z in enumerate(zs):
        R = R_(z)
        for k in range(N):
            g = math.tau * (k + 0.5 * (j % 2)) / N; o = X * math.cos(g) + UP * math.sin(g)
            if abs(((g - math.pi / 2 + math.pi) % math.tau) - math.pi) < 0.26 and j % 2 == 1 and 2 < j < 9:
                continue
            w.plate(o * R + Z * z, o, Z, (math.tau * R / N * 0.95, 16, 111), W.BLUE)
    w.part = "hoop"
    for j in range(0, 13, 2):
        z = zs[j] - 58; R = R_(z) - 24
        if z < -900:
            continue
        w.ring(Z * z, Z, R, 26, 30, int(math.tau * R / 78), GOLD if j % 4 == 0 else RUBY)
    w.part = "rivet"
    for j in range(12):
        z = zs[j] - 58; R = R_(z) - 16
        if j % 2 == 0:
            continue
        for k in range(38):
            g = math.tau * (k + 0.25) / 38; o = X * math.cos(g) + UP * math.sin(g); w.plate(o * R + Z * z, o, Z, (13, 13, 13), GOLD)
    w.part = "planks to walk on"
    for i in range(9):
        z = 760 - 74 * i
        for e in (-1, 1):
            w.plate(np.array([e * 165.0, FL - 12, float(z)]), UP, X, (68, 15, 318), GOLD if i % 3 == 1 else W.BLUE)
    w.part = "ladder outside"
    for e in (-1, 1):
        for off in (-46, 46):
            w.rod([np.array([e * 700.0 + off * 0.8, -560.0 + 1120 * t, 420.0 + off * 0.4 - 560 * t]) * (1.0 if True else 1) + X * e * 190 for t in np.linspace(0.12, 0.88, 14)], 18, 18, 64, JADE, normal=Z)
        for k in range(15):
            t = 0.14 + 0.72 * k / 14; c = np.array([e * 890.0, -560.0 + 1120 * t, 420.0 - 560 * t]); w.rod([c - X * 34, c + X * 34], 13, 13, 62, JADE, normal=UP)


def sky(w):
    w.part = "comet"
    r = np.random.default_rng(3)
    for q in range(8):
        a = math.tau * q / 8 + 0.3; c = np.array([420.0 * math.cos(a), 420.0 * math.sin(a) + 40, 470.0]) * 1.0
        c = c * (1.0 if float(np.linalg.norm(c)) > 640 else 640 / float(np.linalg.norm(c))); d = W.unit(np.array([math.cos(a + 0.8), math.sin(a + 0.8), 0.0])); ball(w, c, 19, d, GOLD, 13, 11)
        for e in (-1, 0, 1):
            t_ = W.unit(d + np.cross(Z, d) * 0.22 * e); w.rod([c + t_ * 26, c + t_ * 80, c + t_ * (136 - 26 * abs(e))], 11, 8, 32, GOLD if e == 0 else JADE, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "planet he wanted to call George"
    c = np.array([430.0, 560.0, -640.0]); ball(w, c, 84, UP, JADE, 30, 13); w.ring(c, W.unit(X + UP * 0.3), 140, 9, 20, 34, GOLD)


def people(w):
    w.part = "king"
    p, f, u, s = man(w, np.array([-300.0, FL, 400.0]), W.unit(X * 0.9 + Z * 0.5), RUBY, 1.35, W.BLUE, ((0.9, 0.3), (0.4, -0.7)), W.BLUE)
    for q in range(8):
        g = math.tau * q / 8; w.plate(p(56 * math.cos(g), 372, 56 * math.sin(g)), f * math.cos(g) + s * math.sin(g), u, (34, 13, 34 if q % 2 else 62), GOLD)
    w.part = "archbishop"
    p, f, u, s = man(w, np.array([290.0, FL, 420.0]), W.unit(-X * 0.9 + Z * 0.4), GOLD, 1.3, W.BLUE, ((0.5, 0.0), (0.3, -0.8)), JADE)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(16 * e, 356 + 30 * j, 0), f * e, s, (28, 13, (88, 96, 72, 34)[j]), GOLD if j % 2 else JADE)
    w.rod([p(66, 10, -96), p(66, 380, -96)], 15, 15, 52, JADE, normal=f); w.rod([p(66 + 30 * math.sin(g), 400 + 36 * (1 - math.cos(g)), -96) for g in np.linspace(0, 4.6, 9)], 14, 15, 22, JADE, normal=s)
    w.part = "man who must not stop"
    man(w, np.array([-590.0, FL + 150, 210.0]), W.unit(X * 0.9 - Z * 0.3), JADE, 1.1, GOLD, ((0.9, 0.5), (0.9, 0.5)), W.BLUE)
    w.part = "sister with the sandwiches"
    p, f, u, s = man(w, np.array([-560.0, FL + 130, 430.0]), W.unit(X * 0.4 - Z * 0.8 + X * 0.2), GOLD, 1.0, RUBY, ((0.9, 0.3), (0.8, 0.2)), W.BLUE); w.ring(p(110, 210, 0), u, 22, 13, 40, 10, W.BLUE); w.plate(p(110, 228, 0), u, f, (28, 17, 28), JADE)
    w.part = "desk with frozen ink"
    c = np.array([560.0, FL + 90, 380.0]); w.plate(c + UP * 118, UP, Z, (120, 16, 200), RUBY)
    for a_ in (-1, 1):
        for b_ in (-1, 1):
            w.rod([c + X * 48 * a_ + Z * 84 * b_ + UP * 4, c + X * 48 * a_ + Z * 84 * b_ + UP * 108], 16, 16, 50, RUBY, normal=X)
    w.ring(c + UP * 144 + Z * 60, UP, 18, 34, 11, 9, JADE); w.plate(c + UP * 132, UP, Z, (68, 9, 74), W.BLUE); w.ring(c + UP * 146 - Z * 66, UP, 20, 36, 11, 9, GOLD); ball(w, c + UP * 184 - Z * 66, 17, UP, GOLD, 12, 11, tall=1.5)
    w.part = "sheep"
    for q, (x, z, a) in enumerate(((60, 740, 0.5), (190, 690, 2.4), (-130, 770, 1.2), (-20, 640, 2.0))):
        c = np.array([float(x), FL, float(z)]); f = on_(a, 0, 1); s = np.cross(UP, f)
        for a_ in (-1, 1):
            for b_ in (-1, 1):
                w.rod([c + f * 26 * a_ + s * 15 * b_ + UP * 4, c + f * 26 * a_ + s * 15 * b_ + UP * 36], 12, 12, 30, RUBY, normal=f)
        ball(w, c + UP * 68, 38, f, W.BLUE, 22, 13, tall=1.35); w.rod([c + f * 56 + UP * 84, c + f * 84 + UP * 74], 24, 24, 26, RUBY, normal=UP)
        for e in (-1, 1):
            w.plate(c + f * 58 + UP * 94 + s * 22 * e, UP, s, (11, 9, 22), RUBY)


def build(w):
    mirror(w)
    people(w)
    sky(w)
    tube(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mirror", "star in the mirror", "middle of the spiral", "iron ring", "bolt", "iron plate", "hoop", "rivet", "planks to walk on", "ladder outside", "comet", "planet he wanted to call George", "king", "archbishop", "man who must not stop", "sister with the sandwiches", "desk with frozen ink", "sheep")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Constellation", "cytoplasm": ("Snowflake", "rays"), "sky": "Starfield"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Nightjar", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
