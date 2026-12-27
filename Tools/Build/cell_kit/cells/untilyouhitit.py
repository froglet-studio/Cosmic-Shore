"""A deep pit in the yard of a bell maker, on the night of the pour."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "untilyouhitit"
SEED = 3877
NAME = "You Do Not Know Until You Hit It"
DESCRIPTION = "First you make a bell out of mud. Then you make another one, bigger, that fits over the top of it, and there is a gap between them, and the gap is the bell. It is only a gap yet. You bury the whole thing in a pit, so that it does not burst, and you stamp on the earth. The whole village comes, and they throw in their spoons. Then it is dark, and you knock out the plug, and it comes. It is as bright as the sun and it runs like milk. Nobody talks. If it stops half way, then it is all to do again. Then you have to leave it alone for a week, and that is the hard part. And then you dig it up, and clean it, and hang it, and you still do not know. You do not know until you hit it. The core is the gap. It is just being filled in, and it says that it can feel a note."
ORIGIN = {
    "maker": "mud, spoons, and nerve",
    "today": "if you leave the right gap then it can turn into a song",
    "needs": "a round brick pit with a bright channel of molten gold winding down round it from a roaring furnace at the top and pouring in at the crown of the core, big finished bells of all sizes hung from beams, men with long poles and aprons, a crowd round the rim holding out spoons, and scaffolds and ladders",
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


def bell(w, c, up, k, team, band):
    """You still do not know."""
    prof = ((0, 26), (14, 58), (52, 74), (96, 82), (138, 94), (176, 122))
    w.part = "bell"
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        r = (r0 + r1) / 2
        n = max(7, int(math.tau * r / 40))
        slope = W.unit(np.array([r1 - r0, h1 - h0]))
        a, b = W.tangent_pair(up)
        for q in range(n):
            f = math.tau * q / n
            o = a * math.cos(f) + b * math.sin(f)
            v = W.unit(o * slope[0] - up * slope[1])
            w.plate(c + (o * r - up * (h0 + h1) / 2) * k, np.cross(v, np.cross(o, v)) if False else W.unit(o * slope[1] + up * slope[0]), v, (math.tau * r / n * k * 0.94, 13, math.hypot(r1 - r0, h1 - h0) * k * 0.92), band if h0 == 138 or h0 == 52 else team)
    w.ring(c + up * 20 * k, W.tangent_pair(up)[0], 17 * k, 17 * k, 13, 8, band)
    ball(w, c - up * 184 * k, 19 * k, up, band, 17 * k, 9)


def run_at(t):
    """It runs like milk."""
    a = -math.pi / 2 + 1.35 * math.tau * t
    la = 0.62 - 0.62 * t
    return at(0.70 - 0.10 * t + 0.05 * math.sin(3 * a), a) * (1010 - 330 * t)


def pour(w):
    pts = [run_at(t) for t in np.linspace(0, 1, 72)]
    end = pts[-1]
    pts += [end * (1 - t) + UP * 640 * t for t in (0.33, 0.66)] + [UP * 640.0]
    w.part = "metal"
    w.rod(pts, 52, 14, 60, GOLD, normal=lambda q: UP)
    w.part = "channel"
    for a, b in zip(pts[:-1:1], pts[1::1]):
        go = b - a
        L = float(np.linalg.norm(go))
        if L < 1:
            continue
        go = go / L
        s = W.unit(np.cross(UP, go))
        for e in (-1, 1):
            w.plate((a + b) / 2 + s * 47 * e + UP * 4, s, go, (42, 17, L * 0.93), RUBY)
    w.part = "metal"
    for k in range(3):                                           # and down in at the crown
        w.ring(UP * (606 - 42 * k), UP, 30 + 5 * k, 38, 14, 7, GOLD)


def furnace(w):
    """You knock out the plug, and it comes."""
    d = at(0.70, -math.pi / 2)
    c = np.array([0, 610.0, -730.0])
    w.part = "furnace"
    for h in range(6):
        w.ring(c + UP * (52 * h - 60), UP, 175 - 16 * h, 47, 20, 18, JADE if h % 2 else W.BLUE)
    w.part = "metal"
    for q in range(11):
        a = math.tau * q / 11
        g = c + (X * math.cos(a) + Z * math.sin(a)) * 60 + UP * 225
        w.rod([g, g + UP * 50, g + UP * 98 + X * 14 * math.sin(q)], 34, 13, 48, GOLD if q % 2 else RUBY, normal=Z)


def bells(w):
    w.part = "beam_"
    spots = ((-790, 330, 270, 1.65, JADE), (790, 330, 270, 1.65, RUBY), (-880, 90, -130, 1.35, RUBY), (880, 90, -130, 1.35, JADE),
             (-650, 130, -640, 1.55, JADE), (650, 130, -640, 1.55, RUBY), (0, 60, -920, 1.5, JADE), (-800, -260, 330, 1.05, RUBY), (800, -260, 330, 1.05, JADE))
    for x, y, z, k, team in spots:
        c = np.array([float(x), float(y), float(z)])
        o = W.unit(np.array([x, 0, z]))
        s = np.cross(UP, o)
        w.part = "beam_"
        w.rod([c + UP * 52 * k - s * 165 * k, c + UP * 52 * k + s * 165 * k], 30, 28, 78, GOLD, normal=UP)
        bell(w, c, UP, k, team, GOLD)


def crowd(w):
    """They throw in their spoons."""
    coats = ((RUBY, JADE), (JADE, GOLD), (GOLD, RUBY))
    w.part = "step"
    for j, (y, R) in enumerate(((-560.0, 850), (-690.0, 740))):
        n = int(math.tau * R / 100)
        for k in range(n):
            lo = math.tau * k / n
            o = X * math.cos(lo) + Z * math.sin(lo)
            w.plate(o * R + UP * y, UP, o, (math.tau * R / n * 0.94, 24, 118), W.BLUE if k % 4 else JADE)
    for k in range(26):
        lo = math.tau * (k + 0.5) / 26
        o = X * math.cos(lo) + Z * math.sin(lo)
        coat, legs = coats[k % 3]
        w.part = "people"
        c = o * 850 + UP * -546
        person(w, c, UP, -o, coat, legs, 1.45, ((0.9, 0.8), (0.4, -0.5)))
        w.part = "spoon"
        g = c - o * 78 + UP * 160
        s = np.cross(UP, o)
        w.rod([g - UP * 26, g + UP * 26], 9, 9, 48, W.BLUE, normal=o)
        w.ring(g + UP * 44, o, 11, 14, 9, 7, W.BLUE)


def mould(w):
    """It says that it can feel a note."""
    w.part = "band"
    for la, team in ((0.92, RUBY), (0.50, JADE), (-0.46, JADE), (-0.86, RUBY)):
        n = int(math.tau * math.cos(la) * 482 / 60)
        for k in range(n):
            d = at(la, math.tau * k / n)
            w.plate(d * 482, d, np.cross(UP, d), (34, 19, 55), team)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.12 * e, 0.10), (0.21 * e, 0.15), (0.30 * e, 0.10)], 25, 18, GOLD, lift=488)
    w.ring(spot(FACE, 0, -0.13, 486)[0], FACE, 26, 22, 17, 9, GOLD)


def build(w):
    mould(w)
    pour(w)
    furnace(w)
    bells(w)
    crowd(w)
    w.part = "pit"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if d[1] > 0.93 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "metal", "band", "bell", "people", "spoon", "channel", "furnace", "beam_")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Fangs", "cytoplasm": ("Ringing", "streams"), "sky": "Wellshaft"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
