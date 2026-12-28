"""The inside of a bank vault, some time after it was locked."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "afterhours"
SEED = 397
NAME = "After Hours"
DESCRIPTION = "The inside of a bank vault, some time after it was locked. Three doors a yard thick stand open that ought to be shut, and there is a hole in the wall that is on nobody's plans. Half the little drawers have been pulled. Go through the beams, not into them, and touch nothing on the way out."
ORIGIN = {
    "maker": "poured in one piece round everything a town was afraid of losing",
    "today": "a cell keeps its crystals in the open; this one tried locking them up",
    "needs": "a cell that shuts at a certain hour, with a way in for those who know it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.22, 0.95, 0.21]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def bars(w, d, f, i):
    """Bars of gold stacked the way they are always stacked."""
    a = line(d, f)
    b = np.cross(d, a)
    w.part = "bar"
    base = 5 - i % 2
    for k in range(base):
        for j in range(base - k):
            for e in (-1, 1):
                w.add(d * (FLOOR + 24 + 42 * k) + b * (j - (base - k - 1) / 2) * 52 + a * e * 58, W.frame(a, d), (43, 37, 106), GOLD)


def sack(w, d, i):
    """A sack tied at the neck, with a coin stamped on it."""
    f = line(d, 3.93 + (i - 7) * 1.7)
    lean = W.unit(d + 0.16 * line(d, i * 2.3))
    S = 1.0 + 0.16 * (i % 3)
    foot = d * (FLOOR + 6)
    w.part = "sack"
    turned(w, foot, lean, [(0, 40 * S), (14 * S, 92 * S), (76 * S, 112 * S), (136 * S, 84 * S), (176 * S, 34 * S), (214 * S, 66 * S)], lambda t, g: RUBY, course=42, pane=46,
           skip=lambda p: angle(W.unit(p - foot - lean * 76 * S), f) < 0.46)
    w.part = "tie"
    w.ring(foot + lean * 178 * S, lean, 58 * S, 20, 16, 11, GOLD, fill=0.95)
    w.part = "stamp"
    w.ring(foot + lean * 76 * S + f * 112 * S, f, 42 * S, 14, 14, 11, JADE, fill=0.95)
    w.add(foot + lean * 76 * S + f * 112 * S, W.frame(lean, f), (15, 14, 48 * S), JADE)


def coins(w, d, i):
    """A stack of coins, not quite straight."""
    n = 4 + i % 4
    w.part = "coin"
    for k in range(n):
        c = d * (FLOOR + 24 + 36 * k) + line(d, i + k * 2.1) * 11
        w.ring(c, d, 60, 30, 12, 13, (GOLD, JADE)[i % 2], fill=0.93)
    c = d * (FLOOR + 24 + 36 * (n - 1) + 8)
    w.ring(c, d, 32, 9, 30, 8, (GOLD, JADE)[i % 2], fill=0.93)


def drawer(w, d, i):
    """One of the little drawers, pulled out as far as it goes and left. You can fly in at the top."""
    a = W.unit(np.cross(AXIS, d))
    b = np.cross(d, a)
    deep = 150 + 50 * (i % 3)
    team = (JADE, RUBY, GOLD)[i % 3]
    c = d * (WALL - 16 - deep / 2)
    w.part = "drawer"
    box(w, c, a, b, d, (132, 96, deep), team, cut=((1, 1),))
    f = d * (WALL - 16 - deep - 10)
    w.part = "handle"
    w.rod([f + a * 34 * math.cos(t) - d * 26 * math.sin(t) for t in np.linspace(0, math.pi, 8)], 14, 12, 18, GOLD if team != GOLD else JADE, normal=b, fill=0.95)


def door(w, m, f):
    """A round door a yard thick, swung in on its hinge, with its bolts still out and its wheel still turned."""
    s = line(m, f)
    R = 246
    hinge = W.unit(m + s * 0.30) * (WALL - 30)
    n = W.unit(s * 0.95 + m * 0.30)                            # which way its face looks
    inward = W.unit(-m + n * float(m @ n))
    up = np.cross(n, inward)
    c = hinge + inward * (R + 24)
    w.part = "door"
    for z, r in ((-34, R), (34, R)):
        for k, q in enumerate((r, r * 0.76, r * 0.52)):
            w.ring(c + n * z, n, q - 28, 12, 54, max(8, int(round(math.tau * (q - 28) / 66))), JADE if k != 1 else W.BLUE, fill=0.95)
    w.ring(c, n, R + 2, 56, 14, 24, JADE, fill=0.95)
    w.part = "bolt"
    for k in range(12):
        o = inward * math.cos(math.tau * (k + 0.5) / 12) + up * math.sin(math.tau * (k + 0.5) / 12)
        if o @ inward > -0.85:
            w.rod([c + o * (R + 14), c + o * (R + 62)], 32, 32, 24, GOLD, normal=n, fill=0.96)
    w.part = "wheel"
    h = c - n * 92
    w.ring(h, n, 104, 22, 20, 20, GOLD, fill=0.95)
    for k in range(5):
        o = inward * math.cos(math.tau * k / 5) + up * math.sin(math.tau * k / 5)
        w.rod([h + o * 24, h + o * 146], 18, 18, 30, GOLD, normal=n, fill=0.95)
    w.add(h, W.frame(n, up), (44, 44, 30), RUBY)
    w.rod([c - n * 42, h], 30, 30, 26, RUBY, normal=up)
    w.part = "frame"
    for r, team in ((0.292, JADE), (0.345, RUBY)):
        q = math.tan(r)
        u, v = W.tangent_pair(m)
        w.rod([W.unit(m + (u * math.cos(t) + v * math.sin(t)) * q) * (WALL - 22) for t in np.linspace(0, math.tau, 37)[:-1]], 48, 44, 60, team, normal=lambda p: p, closed=True, fill=0.95)


def beam(w, a, b):
    """A beam from one lamp to another. It is a danger prism from end to end."""
    p, q = a * 980, b * 980
    go = W.unit(q - p)
    w.part = "lamp"
    for c, o in ((p, go), (q, -go)):
        w.ring(c, o, 30, 40, 14, 9, JADE, fill=0.95)
        w.rod([c, W.unit(c) * (WALL - 14)], 16, 16, 40, JADE, normal=o)
    w.part = "beam"
    w.rod([p + go * 30, q - go * 30], 13, 13, 62, RUBY, W.DANGER, normal=W.unit(p + q), fill=0.93)


def trolley(w, d, f):
    """A trolley, loaded, and pointing at the hole."""
    a = line(d, f)
    b = np.cross(d, a)
    c = d * (FLOOR + 74)
    w.part = "trolley"
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            w.plate(c + a * x * 54 + b * z * 50, d, a, (46, 14, 50), JADE)
    w.rod([c - a * 134 + b * 70, c - a * 164 + b * 70 + d * 170, c - a * 164 - b * 70 + d * 170, c - a * 134 - b * 70], 18, 18, 36, JADE, normal=a, fill=0.95)
    for x in (-88, 88):
        for z in (-1, 1):
            w.ring(c + a * x + b * z * 78 - d * 30, b, 32, 14, 14, 10, RUBY, fill=0.95)
    w.part = "bar"
    for k in range(3):
        for j in range(3 - k):
            for e in (-1, 0, 1):
                w.add(c + d * (28 + 40 * k) + b * (j - (2 - k) / 2) * 50 + a * e * 84, W.frame(a, d), (42, 36, 78), GOLD)


def ladder(w, m, f):
    """How they came in: a rope ladder down from the hole."""
    s = line(m, f)
    t = np.cross(m, s)
    p = lambda y, x: m * y + s * (40 * math.sin(y / 90) + 60) + t * x
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([p(y, 52 * e) for y in np.linspace(1090, 560, 24)], 15, 15, 32, GOLD, normal=s, fill=0.95)
    for y in range(590, 1090, 48):
        w.rod([p(y, -44), p(y, 44)], 18, 18, 44, GOLD, normal=s, fill=0.96)


DOORS = [at(0.55, 0.3), at(-0.35, 2.45), at(0.15, 4.35)]
HOLE = at(-0.75, 5.5)
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def jag(d):
    u, v = W.tangent_pair(HOLE)
    f = math.atan2(float(d @ v), float(d @ u))
    return 0.25 + 0.05 * math.sin(3 * f + 1) + 0.035 * math.sin(7 * f)


def cut(d, more=0.0):
    return any(angle(d, m) < 0.27 + more for m in DOORS) or angle(d, HOLE) < jag(d) + more


TROLLEY = W.unit(HOLE + 0.62 * line(HOLE, 2.2))
SACKS = choose(8, 0.56, lambda d: rest(d, 0.50, [TROLLEY]), 300)
BARS = choose(7, 0.56, lambda d: rest(d, 0.50, SACKS) and rest(d, 0.52, [TROLLEY]), 1300)
COINS = choose(10, 0.38, lambda d: rest(d, 0.35, SACKS) and rest(d, 0.39, BARS) and rest(d, 0.45, [TROLLEY]), 2300)
DRAWERS = [d for d in choose(26, 0.27, lambda d: rest(d, 0.52, DOORS, [HOLE]) and abs(d @ AXIS) < 0.93, 1900)]
_l = choose(24, 0.42, lambda d: rest(d, 0.44, DOORS, [HOLE]) and rest(d, 0.13, DRAWERS), 2700)
BEAMS = []
for _i, _a in enumerate(_l):
    for _b in _l[_i + 1:]:
        if 0.62 < angle(_a, _b) < 0.98 and len(BEAMS) < 13 and not any(_a is x or _b is x for y in BEAMS for x in y):
            BEAMS.append((_a, _b))


def build(w):
    for m, f in zip(DOORS, (0.6, 2.4, 4.1)):
        door(w, m, f)
    trolley(w, TROLLEY, 1.0)
    ladder(w, HOLE, 2.2)
    for a, b in BEAMS:
        beam(w, a, b)
    for i, d in enumerate(SACKS):
        sack(w, d, i)
    for i, d in enumerate(BARS):
        bars(w, d, i * 1.1, i)
    for i, d in enumerate(COINS):
        coins(w, d, i)
    for i, d in enumerate(DRAWERS):
        drawer(w, d, i)
    w.part = "rubble"
    for i, d in enumerate(x for x in W.fibonacci(900) if jag(x) + 0.02 < angle(x, HOLE) < jag(x) + 0.09):
        w.add(d * (WALL - 30 - 26 * (i % 3)), W.frame(line(d, i * 1.3), W.unit(d + 0.5 * line(d, i * 2.2))), (46, 34, 58), RUBY)
    w.part = "locker"                                          # drawers all the way round, every one with its keyhole
    rows = 28
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 13, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
                if (a * 7 + b * 5) % 3 == 0 and rest(d, 0.13, DRAWERS):
                    w.add(d * (WALL - 9), W.frame(AXIS - d * float(AXIS @ d), d), (20, 9, 40), (JADE, RUBY)[(a + b) % 2])
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.28, SACKS, BARS) and rest(d, 0.20, COINS) and rest(d, 0.34, [TROLLEY])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.14, DRAWERS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(DOORS[0], 3.7, 640, 560, 860, 0),
    "door": front(DOORS[1], 5.5, 760, 500, 860, 0),
    "bars": front(BARS[2], 3.8, 680, 380, 520, 0),
    "sack": front(SACKS[7], 3.93, 680, 380, 540, 0),
    "drawers": front(DRAWERS[2], 5.1, 760, 440, 960, 0),
    "hole": front(HOLE, 2.2 + math.pi, 600, 480, 940, 0),
}
PARTS = {"nucleus": "Tumblers", "cytoplasm": ("Vespers", "clumps"), "sky": "Office"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Raccoon", "element": "Mass", "count": 3},
]
HIVES = []
