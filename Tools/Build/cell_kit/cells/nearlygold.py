"""An alchemist's cellar in the small hours: glass, copper, candles and books, and something nearly ready."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "nearlygold"
SEED = 283
NAME = "Nearly Gold"
DESCRIPTION = "The alchemist has gone to bed and left everything bubbling. Go down the neck of a flask and out through the side, corkscrew down a copper coil, and fly between the rings of a model of the heavens. The skull on the floor is only there for company."
ORIGIN = {
    "maker": "one old and patient person, who has been one night away from it for forty years",
    "today": "every prism belongs to one of three colours, and nothing in the game can turn one into another",
    "needs": "a flask that a pilot can pour one colour into, and that gives another back",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([-0.48, 0.82, 0.31]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def flask(w, d, face, team, kind):
    """A flask on an iron ring, half full: round below or straight-sided. There is a window in it, and no cork."""
    foot = d * (FLOOR + 64)
    w.part = "stand"
    w.ring(foot - d * 6, d, 92, 14, 16, 16, W.BLUE, fill=0.94)
    side = np.cross(d, face)
    for k in range(3):
        f = math.tau * k / 3 + 0.5
        o = face * math.cos(f) + side * math.sin(f)
        w.rod([foot + o * 92 - d * 14, foot + o * 124 - d * 60], 13, 13, 44, W.BLUE, normal=side)
    w.part = "flask"
    round_one = [(0, 52), (24, 108), (76, 146), (132, 152), (190, 128), (232, 78), (258, 44), (380, 42), (392, 60), (404, 60)]
    cone = [(0, 150), (22, 160), (250, 58), (268, 44), (370, 42), (382, 60), (394, 60)]
    gap = foot + d * 138 + face * (146 if kind == 0 else 116)
    turned(w, foot, d, (round_one, cone)[kind], lambda t, f: team, course=43, pane=50, thick=11, skip=lambda c: np.linalg.norm(c - gap) < 80)


def retort(w, d, face, team):
    """A round belly whose neck bends over and runs down to a drop. It is a tube all the way."""
    side = np.cross(d, face)
    c = d * (FLOOR + 190)
    w.part = "retort"
    R = 124
    for o in W.fibonacci(96):
        if float(o @ W.unit(d + face * 0.25)) < 0.88:
            w.plate(c + o * R, o, W.tangent_pair(o)[0], (46, 11, 46), team)
    p = lambda x, y: c + face * x + d * y
    P = W.resample(np.array([p(34, 118), p(48, 168), p(92, 204), p(150, 200), p(212, 160), p(280, 106), p(350, 48), p(410, -4)]), 40)
    for i in range(len(P)):
        go = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        w.ring(P[i], go, 58 - 32 * i / len(P), 37, 11, 10 if i < 6 else 7, team, fill=0.95)
    for e in (-1, 1):
        w.rod([c - d * 116 + side * e * 40, d * (FLOOR + 6) + side * e * 84], 15, 15, 40, W.BLUE, normal=face)


def coil(w, d, team):
    """A copper coil from the roof almost to the floor. The way down is through the middle of it."""
    u, v = W.tangent_pair(d)
    w.part = "coil"
    turns, top, foot = 6.5, WALL - 40, FLOOR + 130
    pts = [d * (top + (foot - top) * t) + (u * math.cos(math.tau * turns * t) + v * math.sin(math.tau * turns * t)) * 104 for t in np.linspace(0, 1, 260)]
    w.rod(pts, 29, 29, 42, team, normal=lambda p: W.unit(p - d * float(p @ d)), fill=0.95)


def candle(w, d, tall, team):
    """A fat candle on a saucer, run down on one side, and its flame."""
    u, v = W.tangent_pair(d)
    w.part = "candle"
    w.ring(d * (FLOOR + 8), d, 92, 13, 44, 18, team, fill=0.94)
    turned(w, d * (FLOOR + 16), d, [(0, 60), (22, 48), (tall, 44)], lambda t, f: W.BLUE, course=44, pane=38, thick=11)
    for k in range(5):
        o = u * math.cos(k * 1.3) + v * math.sin(k * 1.3)
        long = 40 + 26 * (k * 7 % 4)
        w.plate(d * (FLOOR + 14 + tall - long / 2) + o * 57, o, d, (19, 11, long), W.BLUE)
    w.part = "flame"
    turned(w, d * (FLOOR + 40 + tall), d, [(0, 12), (34, 36), (66, 34), (118, 14), (150, 4)], lambda t, f: GOLD, course=31, pane=34, thick=10)


def book(w, d, face, team):
    """A book lying open, with its pages lifting."""
    side = np.cross(d, face)
    w.part = "book"
    for e in (-1, 1):
        w.plate(d * (FLOOR + 12) + side * e * 102, d, side, (264, 12, 196), team)
        for j, lift in enumerate((0.16, 0.42, 0.80)):          # three leaves a side, each standing further up
            for k in range(4):
                a = lift * (1 - 0.55 * k / 4) + 0.10
                x = 22 + 44 * k
                h = 26 + sum(44 * math.sin(lift * (1 - 0.55 * q / 4) + 0.10) for q in range(k)) + 22 * math.sin(a) + 9 * j
                go = side * e * math.cos(a) + d * math.sin(a)
                w.plate(d * (FLOOR + h) + side * e * x * (1 - 0.12 * j), np.cross(face, go), go, (244, 5, 41), W.BLUE)
                if j == 2 and k:
                    for z in (-2, -1, 0, 1, 2):                # lines of writing on the top leaf
                        w.plate(d * (FLOOR + h + 9) + side * e * x * (1 - 0.12 * j) + face * z * 42, np.cross(face, go), go, (13, 5, 34), team)


def skull(w, d, face, team):
    """A skull with its jaw on the floor. In at an eye, and out at the back."""
    side = np.cross(d, face)
    c = d * (FLOOR + 172)
    w.part = "skull"
    eyes = [c + face * 122 + side * e * 56 - d * 8 for e in (-1, 1)]
    nose = c + face * 146 - d * 52
    hull(w, c, d, -face, [(-84, 92, 66, -34), (-50, 128, 92, -10), (10, 146, 118, 0), (64, 128, 108, 4), (106, 84, 74, 6), (126, 26, 24, 6)],
         team, 44, 12, lambda q: any(np.linalg.norm(q - e - face * float((q - e) @ face)) < 47 for e in eyes) or np.linalg.norm(q - nose) < 27)
    for e in eyes:
        w.ring(e + face * 4, W.unit(face + 0.35 * W.unit(e - c - face * 122 + d * 8)), 43, 17, 19, 12, W.BLUE, fill=0.94)
    jaw = [d * (FLOOR + 14 + 74 * max(0.0, (abs(f) - 1.0)) ** 1.2) + face * (34 + 106 * math.cos(f)) + side * 104 * math.sin(f) for f in np.linspace(-1.9, 1.9, 19)]
    w.rod(jaw, 34, 14, 36, team, normal=lambda p: W.unit(p - c), fill=0.94)
    for r, h, n in ((74, 78, 8), (74, 44, 7)):                 # teeth, two rows of them
        for k in range(n):
            f = (k - (n - 1) / 2) * 0.27
            o = face * math.cos(f) + side * math.sin(f)
            w.plate(d * (FLOOR + h) + face * 46 + o * r, o, d, (17, 14, 31), W.BLUE)


def heavens(w, d, r, team):
    """A model of the heavens: rings within rings, each tilted from the last, with a small sun held in the middle."""
    u, v = W.tangent_pair(d)
    c = d * r
    w.part = "heavens"
    for k, (R, tilt) in enumerate(((168, 0.0), (142, 0.75), (116, 1.5), (90, 2.3))):
        w.ring(c, u * math.cos(tilt) + W.unit(v + d * 0.5) * math.sin(tilt), R, 19, 15, int(math.tau * R / 38), team if k % 2 == 0 else RUBY, fill=0.95)
    w.rod([c - d * 150, c + d * 150], 8, 8, 46, W.BLUE, normal=u, fill=0.95)
    for o in W.fibonacci(16):
        w.plate(c + o * 26, o, W.tangent_pair(o)[0], (20, 9, 20), GOLD)
    w.rod([c + d * 186, d * (WALL - 6)], 11, 11, 46, W.BLUE, normal=u, fill=0.95)


FLASKS = choose(8, 0.68, lambda d: True, 420)
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
SKULLS = choose(3, 1.4, lambda d: rest(d, 0.60, FLASKS), 1300)
RETORTS = choose(3, 1.3, lambda d: rest(d, 0.62, FLASKS, SKULLS), 1900)
BOOKS = choose(4, 0.90, lambda d: rest(d, 0.60, FLASKS, SKULLS, RETORTS), 2400)
COILS = choose(5, 0.90, lambda d: rest(d, 0.44, FLASKS, SKULLS, RETORTS, BOOKS), 2900)
CANDLES = choose(12, 0.36, lambda d: rest(d, 0.42, FLASKS, RETORTS, BOOKS) and rest(d, 0.46, SKULLS) and rest(d, 0.28, COILS), 3300)
MODELS = choose(5, 0.95, lambda d: rest(d, 0.40, COILS, FLASKS), 1700)
DOORS = [(d, 0.18) for d in choose(4, 1.05, lambda d: rest(d, 0.36, COILS, MODELS), 900)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in DOORS)
RIBS = [np.cross(W.unit(AXIS * math.cos(k) + (_x * math.cos(k * 2.1) + _y * math.sin(k * 2.1)) * math.sin(k)), AXIS + 0.3 * _x) for k in range(1, 6)]


def build(w):
    for i, d in enumerate(SKULLS):
        skull(w, d, line(d, i * 2.0), RUBY)
    for i, d in enumerate(FLASKS):
        flask(w, d, line(d, i * 1.8), (JADE, RUBY)[i % 3 == 2], i % 2)
    for i, d in enumerate(RETORTS):
        retort(w, d, line(d, i * 1.4), JADE)
    for i, d in enumerate(BOOKS):
        book(w, d, line(d, i * 1.2), RUBY)
    for i, d in enumerate(COILS):
        coil(w, d, GOLD)
    for i, d in enumerate(CANDLES):
        candle(w, d, 90 + 66 * (i % 4), JADE)
    for i, d in enumerate(MODELS):
        heavens(w, d, 860, GOLD)
    w.part = "arch"                                            # doorways: three steps of cut stone
    for m, a in DOORS:
        for j in range(3):
            w.ring(m * (WALL - 64 + 30 * j), m, WALL * math.sin(a) - 24 * j, 25, 27, 26, (JADE, W.BLUE, GOLD)[j], fill=0.95)
    w.part = "rib"                                             # the vault's ribs go right round
    for n in RIBS:
        u, v = W.tangent_pair(W.unit(n))
        for k in range(120):
            f = math.tau * k / 120
            d = u * math.cos(f) + v * math.sin(f)
            if off(d, 0.05):
                w.plate(d * (WALL - 20), d, np.cross(W.unit(n), d), (46, 30, 54), W.BLUE)
    w.part = "vault"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 142)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if off(d, 0.03):
                w.plate(d * (WALL + 10), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 12, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.36, FLASKS, SKULLS, RETORTS, BOOKS) and rest(d, 0.24, CANDLES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if off(x, 0.1) and rest(x, 0.2, COILS, MODELS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(FLASKS[2], 2.9, 720, 480, 660, 0),
    "skull": front(SKULLS[0], 0.12, 620, 350, 600, 0),
    "retort": front(RETORTS[2], 1.31, 700, 440, 660, 0),
    "coil": front(COILS[2], 5.4, 800, 450, 800, 0),
    "book": front(BOOKS[3], 3.93, 700, 330, 500, 0),
    "heavens": front(MODELS[2], 1.83, 800, 390, 860, 0),
}
PARTS = {"nucleus": "Bismuth", "cytoplasm": ("Scriptorium", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "DevilsFingers", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.0},
    {"species": "RootCurtain", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 1.3},
    {"species": "StarMoss", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("WhipSpider", "Mass"), ("Firefly", "Charge"), ("Firefly", "Space"), ("Harvestman", "Charge"))]
HIVES = []
