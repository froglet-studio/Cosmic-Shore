"""A reef in the Florida Keys, twenty feet down, on the second Saturday in July."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "reefmusic"
SEED = 5383
NAME = "It Is Mostly Bubbles but You Can Dance to It"
DESCRIPTION = "Every summer since 1985 the radio station in the Lower Keys has played music to the fish. Loudspeakers are hung under the boats, and everybody gets in with a tank on and goes down to listen. It is not very loud. It seems to come from inside your own head. People bring instruments, and they are all made to look like something that lives there, and none of them can make a sound. That does not stop anybody. There is a harp, and a violin that is half a trumpet fish, and a man who plays a crab. Between the songs a voice says please do not stand on the coral. The fish come in, in case it is food, and stay for a bit, and are polite about it. The core is a grouper, who is as old as the festival and has come to every one. It has got its own headphones."
ORIGIN = {
    "maker": "a small radio station and the divers who listen to it",
    "today": "do not stand on the coral",
    "needs": "a very large grouper with headphones on and its mouth open, divers in fins with bubbles going up from them, a mermaid with a harp, a violin that is mostly a fish, a man playing a crab, a drummer at a kit of clams, a ray used as a guitar, three boats seen from underneath with loudspeakers hanging down on wires, rings of sound coming out of them, stag coral and brain coral and fans, a cleaner fish at work on the grouper's lip, a barracuda who is waiting for the slow one, parrot fish in a line, a turtle going the other way, an octopus turning somebody's pages, a lobster band behind a rock, garden eels swaying, a jellyfish for a glitter ball, a sign about the coral, an anchor, and somebody dancing",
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


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
BED = -700.0


def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)


def grouper(w):
    """The core is the face of a big fish: mouth open below, eyes high at the sides, headphones over the top."""
    N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); mouth = ((d[0]) / 0.56) ** 2 + ((d[1] + 0.34) / 0.25) ** 2
        if d[2] > 0 and mouth < 1.0:
            continue
        band = math.sin(7.5 * d[0] + 2.0 * d[1] ** 2) > 0.55 and d[1] > -0.1; w.part = "stripe on the grouper" if band else "grouper"; w.plate(d * 488, W.unit(d - UP * 0.16), W.unit(UP - d * d[1] + 0.001 * X), (50, 14, 60), RUBY if band else W.BLUE)
    for m, (k, T, name) in enumerate(((1.10, RUBY, "lip of the grouper"), (1.30, W.BLUE, "lip of the grouper"))):
        w.part = name
        for q in range(34):
            a = math.tau * q / 34; x, y = 0.56 * k * math.cos(a), -0.34 + 0.25 * k * math.sin(a); d = W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])); a2 = a + 0.05; x2, y2 = 0.56 * k * math.cos(a2), -0.34 + 0.25 * k * math.sin(a2); d2 = W.unit(np.array([x2, y2, math.sqrt(max(0.02, 1 - x2 * x2 - y2 * y2))])); w.plate(d * (548 - 22 * m), d, W.unit(d2 - d), (46, 40 - 14 * m, 36 + 18 * abs(math.sin(a))), T)
    w.part = "small teeth"
    for q in range(-6, 7):
        for e in (-1, 1):
            x = 0.077 * q; y = -0.34 + 0.205 * e * math.sqrt(1 - (x / 0.56) ** 2); d = W.unit(np.array([x, y, math.sqrt(1 - x * x - y * y)])); w.plate(d * 512, d, W.unit(UP - d * d[1]), (17, 12, 25), W.BLUE)
    w.part = "eye of the grouper"
    for e in (-1, 1):
        d = W.unit(np.array([0.45 * e, 0.36, 0.82])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 522; w.ring(c, d, 92, 42, 22, 22, GOLD); w.ring(c + d * 16, d, 62, 14, 28, 15, W.BLUE); w.ring(c + d * 16, d, 32, 14, 24, 9, W.BLUE); w.plate(c + d * 28 - s * 14 * e - u * 6, d, u, (50, 16, 60), RUBY)
        for q in range(6):
            b = 0.35 + 0.49 * q; w.plate(c + d * 24 + (s * math.cos(b) + u * math.sin(b)) * 122, d, -s * math.sin(b) + u * math.cos(b), (28, 24, 54), JADE)
    w.part = "headphones"
    for q in range(27):
        a = 0.10 + (math.pi - 0.20) * q / 26; d = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * 542, d, np.array([-math.sin(a), math.cos(a), 0]), (92, 32, 58), GOLD); w.plate(d * 566, d, np.array([-math.sin(a), math.cos(a), 0]), (34, 13, 58), JADE)
    for e in (-1, 1):
        c = np.array([552.0 * e, 0, 0]); w.ring(c, X, 128, 74, 36, 26, GOLD); w.ring(c + X * 30 * e, X, 80, 26, 44, 16, JADE); w.ring(c + X * 30 * e, X, 32, 26, 40, 8, GOLD)
    w.part = "fin of the grouper"
    for e in (-1, 1):
        for q in range(7):
            b = -1.0 + 0.24 * q; g = W.unit(np.array([math.cos(b) * e, math.sin(b), 0.34])); o = np.array([330.0 * e, -330.0, 300.0])
            for k in range(4):
                w.plate(o + g * (100 + 50 * k), W.unit(Z - X * 0.35 * e), g, (18 + 11 * k, 14, 46), JADE if (q + k) % 4 else GOLD)


def bubbles(w, c, n, seed):
    keep = w.part; w.part = "bubbles going up"; r = np.random.default_rng(seed)
    for q in range(n):
        p = c + UP * 38 * q + X * 15 * math.sin(1.1 * q + seed) + Z * 6; R = 8 + 1.7 * q + r.uniform(0, 4)
        if np.linalg.norm(p) > 520:
            w.ring(p, Z, R, 5, 5, max(6, int(R / 2.4)), JADE)
    w.part = keep


def diver(w, c, f, g, T, U, name, arms=(0.7, 0.7), k=1.0, seed=1):
    """A diver: f is the way the face looks, g the way from the feet to the head."""
    g = W.unit(g); s = W.unit(np.cross(g, f)); f = np.cross(s, g); w.part = name; w.plate(c, f, g, (50 * k, 32 * k, 80 * k), T); w.plate(c + g * 66 * k, f, g, (40 * k, 38 * k, 44 * k), GOLD if T != GOLD else JADE); w.plate(c + g * 68 * k + f * 23 * k, f, s, (23 * k, 10 * k, 41 * k), W.BLUE); w.plate(c - f * 30 * k + g * 5 * k, f, g, (28 * k, 26 * k, 72 * k), U)
    for e in (-1, 1):
        w.plate(c - g * 78 * k + s * (15 + 7 * e * math.sin(seed)) * e * k + f * 13 * e * k, f, W.unit(g - f * 0.3 * e), (18 * k, 19 * k, 74 * k), T); w.plate(c - g * 146 * k + s * 16 * e * k + f * 36 * e * k, W.unit(f + g * 0.3), W.unit(g - f * 0.5 * e), (31 * k, 7 * k, 58 * k), U); a = arms[0 if e < 0 else 1]; h = W.unit(s * e * math.cos(a) * 0.9 + f * 0.7 + g * math.sin(a)); w.plate(c + g * 27 * k + s * 26 * e * k + h * 30 * k, np.cross(h, g), h, (15 * k, 15 * k, 58 * k), T)
    bubbles(w, c + g * 78 * k + f * 34 * k + UP * 20, 6, seed)


def players(w):
    w.part = "mermaid"; c = np.array([-650.0, -330.0, 480.0]); f = W.unit(np.array([0.7, 0, 0.6])); s = np.cross(UP, f); w.plate(c + UP * 40, f, UP, (52, 34, 82), GOLD); w.plate(c + UP * 108, f, UP, (42, 40, 48), GOLD)
    for q in range(8):
        t = q / 7; w.plate(c - UP * (18 + 36 * q) + f * 46 * math.sin(2.6 * t) , f, W.unit(UP - f * 0.5 * math.cos(2.6 * t)), (58 - 5 * q, 34 - 2 * q, 35), JADE if q % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(c - UP * 306 + s * 32 * e + f * 24, f, W.unit(-UP + s * 0.9 * e), (34, 9, 74), JADE); w.plate(c + UP * 62 + f * 46 + s * 26 * e, s, f, (14, 14, 62), GOLD)
    w.part = "hair of the mermaid"
    for q in range(12):
        b = 0.2 + 2.75 * q / 11; o = s * math.cos(b) + UP * math.sin(b)
        for k in range(2):
            w.plate(c + UP * 108 - f * 13 + o * (42 + 38 * k), f, o, (15, 20, 37), RUBY)
    w.part = "harp"; h = c + f * 104 - UP * 14
    P = [h - UP * 86 - f * 30, h + UP * 130 - f * 44, h + UP * 172 + f * 14, h + UP * 128 + f * 76, h + UP * 142 + f * 118]
    w.rod(P, 20, 20, 38, GOLD, normal=s); w.rod([h - UP * 86 - f * 30, h + UP * 142 + f * 118], 20, 24, 40, GOLD, normal=s); w.part = "string of the harp"
    for q in range(7):
        t = 0.14 + 0.11 * q; A = (h - UP * 86 - f * 30) * (1 - t) + (h + UP * 142 + f * 118) * t; w.plate(A + UP * (92 - 7 * q) * 0.62, s, UP, (4, 4, 104 - 9 * q), RUBY)
    c = np.array([600.0, -190.0, 560.0]); f = W.unit(np.array([-0.55, 0.0, 0.8])); s = np.cross(UP, f); diver(w, c, f, UP + 0.15 * s, RUBY, GOLD, "diver with a violin", (0.6, 0.5), 1.05, 2); w.part = "violin that is mostly a fish"; g = W.unit(f * 0.9 + s * 0.6 + UP * 0.2); p = c + UP * 50 + f * 60
    for q in range(6):
        w.plate(p + g * (26 * q - 26), UP, g, ((26, 50, 56, 38, 18, 15)[q], 21, 25), GOLD if q % 2 else JADE)
    w.plate(p - g * 54, UP, g, (50, 9, 30), GOLD); w.plate(p + UP * 26 + g * 26, UP, np.cross(UP, g), (5, 5, 124), W.BLUE)
    c = np.array([-260.0, -545.0, 640.0]); f = W.unit(np.array([0.25, 0.2, 1.0])); diver(w, c, f, UP - 0.12 * X, JADE, RUBY, "man playing a crab", (0.1, 0.1), 0.95, 3); w.part = "crab that is being played"; p = c + f * 60 + UP * 6; w.plate(p, f, X, (46, 25, 82), RUBY)
    for e in (-1, 1):
        for q in range(3):
            w.plate(p + X * (54 + 5 * q) * e + UP * (17 - 20 * q), f, W.unit(X * e + UP * (0.5 - 0.6 * q)), (8, 9, 42), RUBY)
        w.plate(p + X * 74 * e + UP * 58, f, W.unit(UP + X * 0.3 * e), (31, 20, 44), RUBY); w.plate(p + X * 15 * e + UP * 34, f, UP, (8, 9, 19), W.BLUE)
    c = np.array([250.0, -520.0, 650.0]); f = W.unit(np.array([-0.3, 0.15, 1.0])); diver(w, c, f, UP, GOLD, JADE, "drummer", (0.7, 0.2), 0.95, 4); w.part = "clam in the drum kit"
    for x, y, z, R in ((-96, -90, 60, 46), (0, -112, 92, 58), (100, -90, 50, 46), (128, -6, 20, 34)):
        o = c + np.array([x, y, z], float)
        for e in (-1, 1):
            for q in range(4):
                b = -1.05 + 0.70 * q; h = W.unit(np.array([math.sin(b), 0.42 * e + 0.2, math.cos(b)])); w.plate(o + h * R * 0.72 + UP * 9 * e, W.unit(np.cross(h, np.array([math.cos(b), 0, -math.sin(b)]))), h, (R * 0.46, 8, R * 0.74), RUBY if e > 0 else W.BLUE)
    w.part = "stick of the drummer"
    for e in (-1, 1):
        w.plate(c + np.array([66.0 * e, 26, 62]), Z, W.unit(X * e - UP * 0.8), (7, 7, 74), W.BLUE)
    c = np.array([-420.0, 130.0, 720.0]); f = W.unit(np.array([0.35, 0.0, 0.8])); diver(w, c, f, UP + 0.35 * X, W.BLUE, GOLD, "diver with a ray for a guitar", (0.0, -0.3), 0.95, 5); w.part = "ray for a guitar"; p = c + f * 54 - UP * 12; g = W.unit(np.array([-0.9, 0.42, 0.3])); u = W.unit(np.cross(f, g))
    for q in range(-3, 4):
        w.plate(p + u * 25 * q, f, g, (23, 13, 96 - 25 * abs(q)), RUBY)
    w.plate(p + g * 104, f, g, (13, 13, 108), RUBY)
    c = np.array([400.0, 90.0, 760.0]); diver(w, c, W.unit(np.array([-0.3, 0, 1.0])), W.unit(np.array([-0.55, 0.8, 0.0])), JADE, GOLD, "somebody dancing", (1.2, -0.7), 0.9, 6)


def boats(w):
    """Three hulls from underneath, each with a loudspeaker hanging below."""
    for m, (x, y, z, b, T) in enumerate(((-560.0, 740.0, 330.0, 0.5, RUBY), (0.0, 860.0, 470.0, -0.3, JADE), (590.0, 720.0, 300.0, 2.5, GOLD))):
        c = np.array([x, y, z]); g = np.array([math.cos(b), 0, math.sin(b)]); s = np.cross(UP, g); w.part = "boat from underneath"
        for q in range(9):
            t = q / 8; wide = 86 * math.sin(math.pi * min(1, 0.22 + 0.74 * t)) ** 0.6
            for e in (-1, 0, 1):
                w.plate(c + g * (44 * q - 176) + s * wide * 0.62 * e + UP * 24 * abs(e), W.unit(-UP + s * 0.6 * e), g, (wide * 0.62, 17, 41), T if e else W.BLUE)
        w.part = "propeller"
        for q in range(3):
            a = math.tau * q / 3; w.plate(c + g * 212 + (UP * math.cos(a) + s * math.sin(a)) * 24, g, UP * math.cos(a) + s * math.sin(a), (19, 8, 38), W.BLUE)
        w.part = "wire of the loudspeaker"; low = y - 210 - 30 * (m == 1); p = np.array([x, low, z + 60]); w.plate(np.array([x, (low + y) / 2 + 22, z + 60]), Z, UP, (6, 6, y - low - 90), W.BLUE); w.part = "loudspeaker"; f = W.unit(np.array([-x * 0.4, -330.0, 420.0])); u = np.cross(f, X); u = W.unit(u); h = np.cross(u, f); w.ring(p, f, 30, 62, 16, 10, T); w.ring(p + f * 44, f, 56, 30, 14, 15, T); w.plate(p + f * 26, f, u, (32, 18, 32), W.BLUE); w.part = "ring of sound"
        for q in range(3):
            o = p + f * (92 + 46 * q); R = 74 + 27 * q
            if np.linalg.norm(o) - R > 560:
                w.ring(o, f, R, 7, 7, 14 + 5 * q, JADE if q % 2 else GOLD)
            else:
                for j in range(14 + 5 * q):
                    a = math.tau * j / (14 + 5 * q); v = o + (h * math.cos(a) + u * math.sin(a)) * R
                    if np.linalg.norm(v) > 590:
                        w.plate(v, f, -h * math.sin(a) + u * math.cos(a), (8, 7, 24), JADE if q % 2 else GOLD)


def reef(w):
    w.part = "sandy bottom"; r = np.random.default_rng(12)
    for k in range(12):
        R = 34 + 74.0 * k; n = max(5, int(R * math.tau / 88))
        for q in range(n):
            a = math.tau * (q + 0.5 * (k % 2)) / n; w.plate(on_(a, BED - 8 + 11 * math.sin(4 * a + 0.8 * k), R), UP, on_(a + 1.57, 0, 1), (70, 14, R * math.tau / n - 5), GOLD if r.uniform() < 0.16 else W.BLUE)
    w.part = "brain coral"
    for a, R, k in ((2.55, 560, 96), (0.75, 640, 84), (1.45, 830, 62), (4.2, 700, 120), (5.4, 720, 105)):
        c = on_(a, BED + 6, R)
        for i in range(46):
            v = (i + 0.5) / 46; m = math.sqrt(1 - v * v); b = 2.399963 * i; d = np.array([m * math.cos(b), v, m * math.sin(b)]); w.plate(c + d * k, d, W.unit(np.cross(d, UP) + 0.4 * math.sin(3 * b) * UP + 0.01 * X), (k * 0.23, 13, k * 0.42), GOLD if i % 3 else RUBY)
    w.part = "stag coral"; r = np.random.default_rng(5)
    for a, R, T in ((2.95, 800, JADE), (0.30, 800, RUBY), (3.6, 840, GOLD), (5.95, 830, JADE), (4.8, 860, RUBY), (2.2, 850, JADE)):
        o = on_(a, BED, R)
        for q in range(9):
            b = math.tau * q / 9; h = W.unit(on_(b, 1.0 + 0.6 * (q % 2), 1)); P = o.copy()
            for k in range(4):
                h = W.unit(h + r.normal(size=3) * 0.16 + UP * 0.18); n = P + h * 52
                if np.linalg.norm(n) < 1090:
                    w.plate((P + n) / 2, W.unit(np.cross(h, on_(b + 1, 0, 1))), h, (22 - 3 * k, 22 - 3 * k, 50), T)
                P = n
    w.part = "fan of the sea"
    for a, R, T, k in ((1.95, 790, RUBY, 1.0), (1.05, 800, GOLD, 1.0), (3.30, 760, RUBY, 1.5), (6.20, 780, GOLD, 1.5)):
        o = on_(a, BED, R); f = W.unit(-on_(a, 0, 1) * 0.5 + Z * 0.7); s = W.unit(np.cross(UP, f))
        for q in range(9):
            b = -0.95 + 0.2375 * q; h = s * math.sin(b) + UP * math.cos(b)
            for j in range(4):
                w.plate(o + h * (48 + 42 * j) * k, f, h, ((8 + 6 * j) * k, 7, 40 * k), T)


def fish(w, c, g, k, T, U, name):
    g = W.unit(g); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = name
    for q in range(5):
        w.plate(c + g * (44 - 24 * q) * k, s, g, ((34, 58, 62, 48, 24)[q] * k, (17, 25, 25, 19, 11)[q] * k, 23 * k), U if q % 2 else T)
    for e in (-1, 1):
        w.plate(c - g * 84 * k + u * 19 * e * k, s, W.unit(-g + u * 0.8 * e), (19 * k, 7 * k, 38 * k), T); w.plate(c + g * 40 * k + u * 7 * k + s * 12 * e * k, s, u, (9 * k, 8 * k, 9 * k), W.BLUE if T != W.BLUE else RUBY)
    w.plate(c + u * 38 * k - g * 6 * k, s, W.unit(-g + u * 0.35), (15 * k, 7 * k, 56 * k), U)


def guests(w):
    fish(w, np.array([196.0, -330.0, 610.0]), np.array([-0.8, 0.5, -0.5]), 0.75, JADE, RUBY, "cleaner fish on the lip"); w.part = "barracuda who is waiting"; c = np.array([720.0, 330.0, 480.0]); g = W.unit(np.array([-0.95, -0.12, 0.35])); s = W.unit(np.cross(UP, g))
    for q in range(9):
        w.plate(c + g * (150 - 38 * q), s, g, ((22, 32, 42, 46, 46, 44, 38, 27, 18)[q], 22, 36), W.BLUE if q % 3 else JADE)
    for e in (-1, 1):
        w.plate(c - g * 186 + UP * 28 * e, s, W.unit(-g + UP * 0.9 * e), (18, 8, 56), JADE)
    for q in range(5):
        w.plate(c + g * (162 - 13 * q) - UP * 14 + s * 9, s, UP, (6, 7, 15), GOLD)
    w.plate(c + g * 112 + UP * 10 + s * 13, s, UP, (15, 8, 15), RUBY)
    for q in range(6):
        a = 2.75 - 0.20 * q; fish(w, on_(a, 330 + 28 * math.sin(1.4 * q), 700 + 30 * (q % 2)), on_(a - 1.57, 0.12 * math.cos(1.4 * q), 1), 0.82, (JADE, RUBY)[q % 2], GOLD, "parrot fish in a line")
    r = np.random.default_rng(3); w.part = "small fish who thought it was food"
    for q in range(46):
        a = 0.45 + 2.2 * r.uniform(); p = on_(a, r.uniform(-330, 60), 1) + UP * 0; p = np.array([r.uniform(-420, 420), r.uniform(-470, -330), r.uniform(560, 760)]) if q % 2 else on_(a, r.uniform(-300, 200), r.uniform(640, 760)); g = W.unit(np.array([math.cos(q), 0.2, 0.3])); s = W.unit(np.cross(UP, g)); w.plate(p, s, g, (17, 9, 34), GOLD if q % 3 else JADE); w.plate(p - g * 24, s, UP, (9, 6, 21), GOLD if q % 3 else JADE)
    w.part = "turtle going the other way"; c = np.array([-760.0, 60.0, 430.0]); g = W.unit(np.array([-0.35, 0.35, 0.7])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for R, m in ((16, 4), (46, 10), (74, 16)):
        for q in range(m):
            a = math.tau * q / m; w.plate(c + g * R * 1.2 * math.cos(a) + s * R * math.sin(a) + u * (28 - 0.006 * R * R), W.unit(u + (g * math.cos(a) + s * math.sin(a)) * 0.011 * R), g, (28, 14, 30), JADE if q % 2 else GOLD)
    w.plate(c + g * 116, u, g, (35, 32, 44), JADE)
    for e in (-1, 1):
        w.plate(c + g * 60 + s * 116 * e, u, W.unit(s * e - g * 0.5), (38, 11, 92), JADE); w.plate(c - g * 74 + s * 78 * e, u, W.unit(s * e - g * 0.9), (27, 10, 52), JADE)
    w.part = "octopus turning the pages"; c = np.array([0.0, -640.0, 790.0]); orb(w, c + UP * 40, np.array([46, 52, 42]), 40, RUBY, 12)
    for q in range(8):
        a = math.tau * q / 8 + 0.2; o = on_(a, 0, 1); w.rod([c + o * 34 + UP * 8, c + o * 82 - UP * 34, c + o * 116 - UP * 14, c + o * 128 + UP * 17], 15, 13, 27, RUBY, normal=np.cross(UP, o), taper=lambda t: 1 - 0.5 * t)
    for e in (-1, 1):
        w.plate(c + np.array([18.0 * e, 52, 44]), Z, UP, (13, 10, 15), W.BLUE)
    w.part = "page of the music"; p = c + np.array([-140.0, 30, 10])
    for e in (-1, 1):
        w.plate(p + X * 29 * e, W.unit(Z - X * 0.3 * e + UP * 0.2), UP, (55, 6, 74), W.BLUE)
        for q in range(4):
            w.plate(p + X * 29 * e + UP * (22 - 15 * q) + Z * 8, W.unit(Z - X * 0.3 * e + UP * 0.2), X, (4, 5, 40), GOLD)
    w.part = "lobster in the band"
    for q in range(3):
        a = 0.95 - 0.14 * q; c = on_(a, BED + 16, 760); g = W.unit(np.array([-0.3, 0, 1.0])); s = np.cross(UP, g)
        for k in range(5):
            w.plate(c - g * 18 * k + UP * (44 - 9 * k), W.unit(g + UP * 0.6), W.unit(UP - g * 0.5), (31 - 4 * k, 22, 20), RUBY)
        for e in (-1, 1):
            w.plate(c + s * 31 * e + g * 20 + UP * 56, g, W.unit(UP + s * 0.5 * e), (19, 14, 40), RUBY); w.plate(c + s * 14 * e + g * 16 + UP * 94, g, W.unit(UP + s * 0.4 * e), (4, 4, 62), GOLD)
    w.part = "garden eel"
    for q in range(12):
        a = 1.15 + 0.075 * q; o = on_(a, BED, 700 + 60 * (q % 2)); w.rod([o, o + np.array([7.0, 40, 0]), o + np.array([-5.0, 78, 4]), o + np.array([10.0, 104, 20])], 10, 10, 20, GOLD if q % 2 else JADE, normal=Z)
    w.part = "jellyfish for a glitter ball"; c = np.array([0.0, 655.0, 330.0])
    for k in range(5):
        b = 0.20 + 0.32 * k
        for q in range(max(4, int(15 * math.sin(b)))):
            a = math.tau * q / max(4, int(15 * math.sin(b))) + k; d = np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)]); w.plate(c + d * 74, d, W.unit(np.cross(UP, d)), (21, 10, 25), (W.BLUE, JADE, GOLD, RUBY)[(q + k) % 4])
    w.part = "sign about the coral"; c = np.array([-430.0, BED + 86, 700.0]); w.plate(c - UP * 44, Z, UP, (13, 13, 88), GOLD); w.plate(c + UP * 32, Z, X, (74, 11, 104), W.BLUE); w.ring(c + UP * 32 + Z * 10, Z, 29, 7, 9, 13, RUBY); w.plate(c + UP * 32 + Z * 10, Z, W.unit(X + UP), (9, 7, 46), RUBY); w.part = "anchor"; c = np.array([600.0, BED + 14, 600.0]); w.rod([c, c + np.array([10.0, 150, -10])], 17, 17, 48, GOLD, normal=Z); w.ring(c + np.array([12.0, 172, -12]), Z, 20, 9, 9, 10, GOLD); w.plate(c + np.array([9.0, 124, -8]), Z, X, (14, 15, 88), GOLD)
    for q in range(9):
        b = -0.2 - 2.74 * q / 8; w.plate(c + UP * 66 + (X * math.cos(b) + UP * math.sin(b)) * 74, Z, -X * math.sin(b) + UP * math.cos(b), (19, 17, 27), GOLD)


def build(w):
    grouper(w)
    players(w)
    boats(w)
    reef(w)
    guests(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "grouper", "stripe on the grouper", "lip of the grouper", "small teeth", "eye of the grouper", "headphones", "fin of the grouper", "bubbles going up", "mermaid", "hair of the mermaid", "harp", "string of the harp", "diver with a violin", "violin that is mostly a fish", "man playing a crab", "crab that is being played", "drummer", "clam in the drum kit", "stick of the drummer", "diver with a ray for a guitar", "ray for a guitar", "somebody dancing", "boat from underneath", "propeller", "wire of the loudspeaker", "loudspeaker", "ring of sound", "sandy bottom", "brain coral", "stag coral", "fan of the sea", "cleaner fish on the lip", "barracuda who is waiting", "parrot fish in a line", "small fish who thought it was food", "turtle going the other way", "octopus turning the pages", "page of the music", "lobster in the band", "garden eel", "jellyfish for a glitter ball", "sign about the coral", "anchor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turtlereef", "membrane": "Seabed", "cytoplasm": ("Reef", "streams"), "sky": "Portholes"}
FLORA = [
    {"species": "TableCoral", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.49},
    {"species": "SeaFan", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BrainCoral", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Amphiprion", "element": "Mass", "count": 3},
    {"species": "Balistoides", "element": "Time", "count": 2},
    {"species": "Zanclus", "element": "Charge", "count": 2},
    {"species": "Cotylorhiza", "element": "Space", "count": 3},
]
HIVES = []
