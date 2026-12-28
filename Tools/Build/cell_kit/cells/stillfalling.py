"""A very deep hole with somebody's furniture falling down it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "stillfalling"
SEED = 419
NAME = "Still Falling"
DESCRIPTION = "A very deep hole, and somebody's furniture falling down it. The walls are all shelves and little doors, and you go past them slowly enough to read the labels. The armchairs have been falling longer than you have and have got used to it. There is still tea in most of the cups."
ORIGIN = {
    "maker": "dug by something small in a hurry, and furnished by everything that followed it down",
    "today": "nothing here has weight; these things have only just found out",
    "needs": "a cell with a down in it, that changes its mind about which way that is",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.16, 0.96, 0.23]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def frame_of(c, i):
    """Which way up a falling thing has got to by now."""
    d = W.unit(c)
    up = W.unit(d * math.cos(0.7 + 1.1 * i) + line(d, 2.3 * i) * math.sin(0.7 + 1.1 * i))
    f = W.tangent_pair(up)[0]
    return up, f, np.cross(up, f)


def armchair(w, c, i):
    """A wing chair with buttons down its back. Somebody has kept the seat warm."""
    up, f, s = frame_of(c, i)
    p = lambda x, y, z=0.0: c + f * x + up * y + s * z
    w.part = "chair"
    box(w, p(8, -34), f, s, up, (150, 126, 52), RUBY)
    box(w, p(-74, 66), f, s, up, (40, 156, 180), RUBY)
    for e in (-1, 1):
        box(w, p(10, 6, e * 88), f, s, up, (150, 40, 104), RUBY)
        w.rod([p(-66, 76, e * 90), p(-20, 90, e * 98), p(-52, 158, e * 88)], 60, 16, 44, RUBY, normal=s, fill=0.95)
        for x in (-60, 66):
            w.add(p(x, -88, e * 74), W.frame(up, f), (24, 24, 42), GOLD)
    w.part = "button"
    for y in (50, 90, 130):
        for z in (-44, 0, 44):
            w.add(p(-50, y, z), W.frame(f, up), (13, 13, 9), GOLD)


def cup(w, c, i):
    """A cup and its saucer, which have drifted apart a little."""
    up, f, s = frame_of(c, i + 2)
    w.part = "cup"
    turned(w, c, up, [(0, 34), (10, 52), (60, 86), (122, 98)], lambda t, g: GOLD if t > 0.80 else JADE, course=38, pane=44)
    w.rod([c + f * (84 + 46 * math.sin(a)) + up * (66 + 36 * math.cos(a)) for a in np.linspace(0.1, math.pi - 0.1, 10)], 18, 16, 24, JADE, normal=s, fill=0.95)
    q = c - up * 52 + s * 24
    for r, n, team in ((116, 24, GOLD), (82, 17, JADE), (48, 10, JADE)):
        w.ring(q + up * (r - 60) * 0.18, up, r, 30, 11, n, team, face="axis", fill=0.94)


def lamp(w, c, i):
    """A standing lamp, still lit."""
    up, f, s = frame_of(c, i + 4)
    w.part = "lamp"
    turned(w, c + up * 90, up, [(0, 104), (44, 86), (104, 52)], lambda t, g: GOLD, course=36, pane=44)
    w.ring(c + up * 84, up, 106, 14, 14, 24, JADE, fill=0.95)
    w.rod([c + up * 130, c - up * 190], 17, 17, 40, JADE, normal=f, fill=0.95)
    w.ring(c - up * 198, up, 52, 34, 16, 12, JADE, face="axis", fill=0.94)


def umbrella(w, c, i):
    """Whoever opened this had the right idea."""
    up = W.unit(W.unit(c) + 0.35 * line(W.unit(c), 1.9 * i))
    f, s = W.tangent_pair(up)
    w.part = "umbrella"
    ribs, R = 8, 172
    p = lambda t, a: c + up * (128 * math.cos(1.25 * t) - 14 * t * t * math.cos(ribs * a)) + (f * math.cos(a) + s * math.sin(a)) * R * math.sin(1.25 * t) / math.sin(1.25)
    for k in range(4):
        t = (k + 0.62) / 4
        n = max(8, 8 * (k + 1))
        for b in range(n):
            a = math.tau * (b + 0.5) / n
            q, along = p(t, a), W.unit(p(t + 0.04, a) - p(t - 0.04, a))
            round_ = p(t, a + 0.03) - p(t, a - 0.03)
            w.plate(q, W.unit(np.cross(along, round_)), along, (np.linalg.norm(round_) / 0.06 * math.tau / n * 0.92, 10, 56), RUBY if int(a / math.tau * ribs) % 2 else GOLD)
    w.rod([c + up * 160, c - up * 150], 12, 12, 40, JADE, normal=f, fill=0.95)
    w.rod([c - up * 150 + f * (30 - 30 * math.cos(a)) - up * 32 * math.sin(a) for a in np.linspace(0, math.pi, 8)], 18, 18, 18, JADE, normal=s, fill=0.95)


def key(w, c, i):
    """A key, a good deal too big for any of the doors."""
    up, f, s = frame_of(c, i + 1)
    w.part = "key"
    for a in (0, math.tau / 3, 2 * math.tau / 3):
        w.ring(c + up * 96 + (up * math.cos(a) + f * math.sin(a)) * 40, s, 36, 18, 15, 13, GOLD, fill=0.94)
    w.rod([c + up * 52, c - up * 130], 24, 24, 40, GOLD, normal=f, fill=0.95)
    for y, L in ((-124, 66), (-92, 40), (-62, 58)):
        w.rod([c + up * y + f * 14, c + up * y + f * (14 + L)], 18, 18, 30, GOLD, normal=s, fill=0.95)


def gate(w, m, i, ajar):
    """A little round-headed door. Some of them are open, and those go right through the wall."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    S = 2.1 if ajar else 1.0
    c = m * (WALL - 18)
    edge = [(-56, -96), (-56, 40)] + [(-56 * math.cos(a), 40 + 56 * math.sin(a)) for a in np.linspace(0.25, math.pi - 0.25, 9)] + [(56, 40), (56, -96)]
    p = lambda x, y: W.unit(c + s * x * S + up * y * S) * (WALL - 18)
    w.part = "jamb"
    w.rod([p(x * 1.18, y * 1.1) for x, y in edge], 24 * S, 34, 34 * S, GOLD, normal=lambda q: q, fill=0.94)
    w.part = "door"
    hinge = p(-50, 0)
    out = -m if ajar else s
    o = W.unit(out + (0.45 * s if ajar else 0 * s))
    n = W.unit(np.cross(o, up))
    for x in range(3):
        for y in range(5):
            X, Y = 18 + 33 * x, -74 + 38 * y
            if Y > 60 and x != 1:
                continue
            w.plate(hinge + o * X * S + up * Y * S - m * (0 if ajar else 4), n if ajar else m, up, (29 * S, 13, 34 * S), RUBY)
    w.add(hinge + o * 84 * S - up * 4 * S - (m * 26 if not ajar else -n * 20), W.frame(n if ajar else m, up), (13 * S, 13 * S, 13 * S), GOLD)


WAYS = [at(0.05, 0.6), at(-0.55, 2.7), at(0.50, 4.7)]
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def cut(d, more=0.0):
    for m in WAYS:
        up = W.unit(AXIS - m * float(AXIS @ m))
        z = float(d @ m)
        if z > 0.5:
            x, y = float(d @ np.cross(up, m)) / z, float(d @ up) / z
            if abs(x) < 0.105 + more and -0.185 - more < y < 0.075 + math.sqrt(max(0.0, 0.0111 - min(x * x, 0.0111))) + more:
                return True
    return False


SHELF = lambda s: at(1.12 * (2 * s - 1), 2 * math.pi * 4.6 * s)
_line = [SHELF(s) for s in np.linspace(0, 1, 420)]
SMALL = choose(9, 0.5, lambda d: rest(d, 0.5, WAYS) and min(angle(d, x) for x in _line) > 0.14, 2600)
SPOTS = choose(27, 0.52, lambda d: True, 1700)


def build(w):
    for i, d in enumerate(SPOTS):
        c = d * (600 + 82 * (i * 7 % 5))
        (armchair, cup, lamp, cup, umbrella, key, armchair, cup, key)[i % 9](w, c, i)
    for i, m in enumerate(WAYS):
        gate(w, m, i, True)
    for i, m in enumerate(SMALL):
        gate(w, m, i, False)
    w.part = "shelf"                                           # one shelf, winding down the whole of the wall
    run = []
    for d in _line + [None]:
        if d is None or not rest(d, 0.30, WAYS) or not rest(d, 0.135, SMALL):
            if len(run) > 3:
                w.rod(run, 62, 13, 62, JADE, normal=AXIS, fill=0.95)
            run = []
        else:
            run.append(d * (WALL - 40))
    w.part = "book"
    k = 0
    for s in np.linspace(0.02, 0.98, 640):
        d = SHELF(s)
        if not rest(d, 0.31, WAYS) or not rest(d, 0.145, SMALL) or (int(s * 60) % 5 == 3):
            continue
        go = W.unit(SHELF(s + 0.001) - SHELF(s - 0.001))
        up = W.unit(np.cross(d, go))
        up = up if float(up @ AXIS) > 0 else -up
        k += 1
        h = 62 + 24 * math.sin(k * 2.4)
        if int(s * 60) % 5 == 1:
            if k % 3 == 0:                                     # jars, with lids
                q = d * (WALL - 42) + up * 42
                w.ring(q, up, 26, 50, 10, 8, RUBY, fill=0.94)
                w.ring(q + up * 36, up, 22, 13, 18, 8, GOLD, fill=0.94)
            continue
        w.add(d * (WALL - 40) + up * (13 + h / 2), W.frame(up, go), (46, 19, h), (RUBY, GOLD, RUBY, JADE)[int(s * 131) % 4])
    w.part = "wall"
    rows = 28
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 128)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 13, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.2, SMALL)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(SPOTS[0], 4.3, 780, 540, 740, 0),
    "chair": front(SPOTS[0], 3.93, 760, 400, 730, 0),
    "cup": front(SPOTS[1], 2.6, 760, 400, 730, 0),
    "umbrella": front(SPOTS[13], 2.4, 760, 420, 760, 0),
    "door": front(WAYS[1], 1.0, 700, 420, 960, 0),
    "shelf": front(SMALL[1], 0.8, 760, 380, 1030, 0),
}
PARTS = {"nucleus": "Divingbell", "cytoplasm": ("Movingday", "funnel"), "sky": "Lookouts"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "BarnOwl", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
