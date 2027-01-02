"""A tree in the middle of the day, with nine hundred people trying to get to sleep in it, all of them upside down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "fruitcomesout"
SEED = 4861
NAME = "They Are Having an Argument About a Branch"
DESCRIPTION = "That one is his. He has had it since the rains. She has got one foot on it, and she says that she is only resting. Nine hundred others have got something to say about this. They have been out all night, and they are full of figs, and they would like to get to sleep, but you cannot sleep with that going on, so everybody is having a scream about it. It is a very nice day. When it gets hot they undo one wing and fan themselves with it, like somebody's aunt in a theatre. The little ones are inside the other wing, hanging on, and there is a lump, and sometimes the lump looks out. Somebody has a mango. He has it in both feet and he is eating it down, or up. The core is the one at the end, who has just seen you. As far as she is concerned you are hanging from the floor. You must be very strong. Have you come about the branch?"
ORIGIN = {
    "maker": "one tree and a great deal of fruit",
    "today": "if you want to go up then let go",
    "needs": "the crown of an enormous tree with bare branches going out all round and hundreds of fruit bats hanging in rows, wrapped up in their wings like umbrellas with orange ruffs, some with one wing open, some with both, one stretching, a mother with a baby looking out, one eating a mango held in its feet, two nose to nose over the same branch, half-eaten fruit, big leaves, and in the middle the round upside-down face of a flying fox with huge eyes and a dog's nose",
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


def face(w):
    """As far as she is concerned you are hanging from the floor."""
    w.part = "fur"                                                   # the wrong way up, so the chin is at the top
    def fur(x, y, d):
        if d @ FACE > 0.2:
            for e in (-1, 1):
                if math.hypot(x - 0.40 * e, y + 0.16) < 0.20:
                    return None
            if math.hypot(x / 0.34, (y - 0.26) / 0.34) < 1:
                return JADE
        return GOLD if y < -0.35 or abs(x) > 1.15 or y > 0.95 else RUBY
    coat(w, fur, 1250, 492)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.40 * e, -0.16, [(128, 26, W.BLUE), (100, 26, GOLD), (70, 30, GOLD), (38, 28, W.BLUE)], 510)
        p, n = spot(FACE, 0.40 * e - 0.05, -0.05, 530)
        w.plate(p, n, UP, (30, 16, 30), W.BLUE)
    w.part = "muzzle"
    p0, n = spot(FACE, 0, 0.24, 500)
    for q, (R, t) in enumerate(((128, JADE), (118, JADE), (104, JADE), (88, JADE))):
        w.ring(p0 + n * (16 + 34 * q), n, R, 31, 18, int(math.tau * R / 44), t)
    for e in (-1, 1):
        w.ring(p0 + n * 156 + X * 34 * e - UP * 8, W.unit(n + X * 0.4 * e), 26, 24, 16, 9, W.BLUE)
    w.plate(p0 + n * 150 + UP * 44, n, X, (24, 18, 96), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        a, _ = spot(FACE, 0.62 * e, -0.80, 512)
        for q in range(5):
            w.plate(a - UP * (30 + 34 * q) + X * -e * (16 + 11 * q) * -1 * -1 + FACE * 14, W.unit(FACE - UP * 0.2), X, (35, 16, 116 * (1 - (q / 5.2) ** 2) + 10), GOLD if q not in (1, 2) else W.BLUE)


def flyer(w, c, k, t, fwd, mode=0, up=UP):
    """Hanging from c. mode 0 is wrapped up, 1 has one wing out, 2 has both."""
    p, f, u, s = loose(c, -up, fwd)                                  # its own up is down
    P = lambda a, b, z=0.0: p(a * k, b * k, z * k)
    for e in (-1, 1):
        w.rod([P(0, 0, 9 * e), P(2, 30, 10 * e)], 7 * k, 7 * k, 26 * k, W.BLUE, normal=f)
    if mode < 2:
        for h, R in ((40, 24), (70, 33), (102, 36), (134, 31)):
            w.ring(P(0, h), u, R * k, 29 * k, 8 * k, 9, t)
    else:
        limb(w, [P(0, 34), P(0, 84), P(0, 142)], 21 * k, GOLD, 26 * k)
    w.ring(P(0, 158), u, 27 * k, 17 * k, 13 * k, 9, GOLD if t != GOLD else RUBY)     # its ruff
    ball(w, P(8, 182), 20 * k, u, RUBY if t != RUBY else JADE, 13 * k, 7 * k)
    w.rod([P(24, 182), P(42, 178)], 13 * k, 12 * k, 17 * k, W.BLUE, normal=u)
    for e in (-1, 1):
        w.rod([P(4, 198, 10 * e), P(2, 218, 14 * e)], 10 * k, 5 * k, 18 * k, RUBY if t != RUBY else JADE, normal=f, taper=lambda q: 1.2 - 0.7 * q)
        if mode == 2 or mode == 1 and e == 1:
            for q in range(6):
                a = 0.30 + 0.30 * q
                R = (175 - 14 * abs(q - 2)) * k
                b = P(2, 130, 22 * e)
                g = s * e * math.cos(a - 0.55) + u * -math.sin(a - 0.55)
                w.rod([b + g * 20 * k, b + g * R * 0.55, b + g * R], 38 * k, 6 * k, R * 0.42, t if q % 2 else (W.BLUE if t != W.BLUE else JADE), normal=f, taper=lambda x: 0.45 + 0.75 * x)


def tree(w):
    r = np.random.default_rng(21)
    w.part = "trunk"
    for i in range(14):
        a = math.tau * i / 14 + 0.1
        if math.sin(a) > 0.80:
            continue
        P = [on_(a + 0.5 * t, 0, 1) * (330 + 660 * t) + UP * (760 + 190 * math.sin(2.2 * t) - 60 * t) for t in np.linspace(0, 1, 8)]
        P = [p * min(1, 1110 / np.linalg.norm(p)) for p in P]
        w.rod(P, 58, 58, 92, W.BLUE, normal=UP, taper=lambda t: 1.2 - 0.6 * t)
    LINES = ((430, 860, 30, 0.0), (130, 960, 34, 0.09), (-190, 900, 30, 0.03))
    n = 0
    for y, R, m, off in LINES:
        w.part = "branch"
        ps = [on_(math.tau * i / 60 + off, y + 26 * math.sin(3 * math.tau * i / 60 + y), R + 30 * math.sin(5 * math.tau * i / 60)) for i in range(61)]
        for a, b in zip(ps, ps[1:]):
            if W.unit(a) @ Z < 0.80 and W.unit(b) @ Z < 0.80:
                w.rod([a, b], 34, 34, 60, JADE if y != 130 else W.BLUE, normal=UP)
        w.part = "bat"
        for i in range(m):
            a = math.tau * (i + 0.5) / m + off
            if math.sin(a) > 0.80:
                continue
            n += 1
            c = on_(a, y + 26 * math.sin(3 * (a - off) + y) - 16, R + 30 * math.sin(5 * (a - off)) - 10)
            mode = 2 if n % 11 == 5 else 1 if n % 6 == 2 else 0
            g = W.unit(-on_(a, 0, 1) + on_(a + math.pi / 2, 0, 1) * r.uniform(-0.8, 0.8))
            flyer(w, c, 1.05 + 0.18 * r.uniform(-1, 1), (RUBY, W.BLUE, JADE, W.BLUE, GOLD)[n % 5], g, mode)
    w.part = "quarrel"                                               # about the branch
    c = np.array([-620.0, 60.0, 520.0])
    w.rod([c + np.array([-190.0, 260, 40]), c + np.array([0.0, 280, 0]), c + np.array([200.0, 250, 30])], 40, 40, 70, JADE, normal=UP)
    flyer(w, c + np.array([-92.0, 246, 10]), 1.75, RUBY, X, 1)
    flyer(w, c + np.array([110.0, 244, 0]), 1.75, JADE, -X, 0)
    w.part = "mango"                                                 # down, or up
    c = np.array([610.0, 330.0, 560.0])
    flyer(w, c, 1.9, W.BLUE, W.unit(np.array([-0.8, 0, 0.3])), 0)
    ball(w, c + np.array([-62.0, -130, 30]), 42, UP, GOLD, 22, 10, tall=1.25)
    w.part = "leaf"
    for i in range(170):
        d = W.fibonacci(420)[i * 2 + 5]
        if d @ Z > 0.78 or d[1] < -0.35 and i % 3:
            continue
        g = line(d, r.uniform(0, 6))
        t = JADE if i % 4 else GOLD
        w.rod([d * 1115 - g * 62, d * 1085, d * 1100 + g * 62], 60, 9, 56, t, normal=d, taper=lambda q: 0.45 + 0.85 * math.sin(math.pi * q))
    w.part = "fig"
    for i in range(24):
        a = 1.30 - 0.24 * i
        c = on_(a, -760 + 40 * math.sin(2.4 * i), 700)
        ball(w, c, 24, W.unit(UP + r.normal(0, 0.6, 3)), (RUBY, GOLD, JADE)[i % 3], 16, 7, tall=1.2, skip=(lambda q: q @ UP > 0.4) if i % 2 else None)
    w.part = "earth"
    courses(w, lambda d, i, k: W.BLUE, lo=-1.38, hi=-0.44, base=1144, tall=90, wide=94, bump=lambda d: 18 + 18 * math.sin(9 * d[0] + 7 * d[2]))


def build(w):
    face(w)
    tree(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "eye", "muzzle", "ear", "trunk", "branch", "bat", "quarrel", "mango", "leaf", "fig", "earth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Wrongwayround", "cytoplasm": ("Cordial", "clumps"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
