"""The cabin of an airliner on a long night flight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "windowseat"
SEED = 433
NAME = "Window Seat"
DESCRIPTION = "The cabin of an airliner on a long night flight. The seats go right round and so do the windows, and the trolley has got loose again. Most of the passengers are asleep. The masks have come down and nobody has noticed. You are asked to keep your belt on, and it is much too late for that."
ORIGIN = {
    "maker": "rolled up from a very long cabin, so that nobody would have to sit at the back",
    "today": "creatures cross a cell on their own; these let the cell do it",
    "needs": "a creature that rides inside another and sleeps the whole way",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.08, 0.98, -0.18]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def seat(w, d, face, i, down=False):
    """An aeroplane seat, with its tray up or down."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + y) + face * x + s * z
    w.part = "seat"
    lean = W.unit(d - face * 0.16)
    for z in (-1, 0, 1):
        for x in (-22, 22):
            w.plate(p(x, 52, z * 32), d, face, (30, 18, 41), RUBY)
        for k in range(4):
            w.plate(p(-50, 66, z * 32) + lean * (22 + 39 * k), W.unit(face + d * 0.16), lean, (30, 17, 36), RUBY)
    w.part = "headrest"
    w.plate(p(-46, 66) + lean * 184, W.unit(face + d * 0.16), lean, (72, 22, 40), JADE)
    for e in (-1, 1):
        w.part = "seat"
        w.rod([p(-40, 88, e * 58), p(42, 88, e * 58)], 17, 13, 40, RUBY, normal=d, fill=0.94)
        w.add(p(4, 24, e * 40), W.frame(d, face), (14, 30, 42), RUBY)
    if down:
        w.part = "tray"
        for z in (-0.5, 0.5):
            w.plate(p(-96, 98, z * 44), d, face, (41, 9, 58), JADE)
        turned(w, p(-98, 106, -20), d, [(0, 11), (34, 15)], lambda t, g: GOLD, course=34, pane=20, thick=7)


def sleeper(w, d, face, i):
    """A passenger, asleep, with a mask over its eyes."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + y) + face * x + s * z
    w.part = "sleeper"
    tilt = (-1) ** i * 0.42
    top = W.unit(d + s * tilt)
    for y, r in ((82, 34), (108, 38), (134, 34), (158, 24)):
        w.ring(p(10 - y * 0.12, y), d, r - 4, 23, 11, 9, JADE, fill=0.93)
    c = p(-2, 170) + top * 40
    for o in W.fibonacci(36):
        w.plate(c + o * 36, o, W.unit(np.cross(o, top) + 1e-6), (19, 10, 19), JADE)
    side = W.unit(np.cross(top, face))
    w.part = "eyemask"
    w.rod([c + (face * math.cos(a) + side * math.sin(a)) * 46 for a in np.linspace(-1.3, 1.3, 10)], 24, 10, 19, GOLD, normal=lambda q: W.unit(q - c), fill=0.95)
    for e in (-1, 1):
        w.rod([p(6, 74, e * 18), p(56, 72, e * 20), p(58, 14, e * 20)], 20, 20, 30, JADE, normal=s, fill=0.94)


def grow(w, start, foot, S):
    """Everything laid since `start`, made S times larger about its foot."""
    for k in range(start, len(w.c)):
        w.c[k] = foot + (w.c[k] - foot) * S
        w.s[k] = np.asarray(w.s[k], float) * S


def mask(w, d, i):
    """An oxygen mask on its tube."""
    L = 190 + 60 * (i % 3)
    s = line(d, i)
    w.part = "tube"
    w.rod([d * (WALL - 16 - L * t) + s * 22 * math.sin(7 * t + i) for t in np.linspace(0, 1, 12)], 12, 12, 34, JADE, normal=s, fill=0.94)
    w.part = "mask"
    e = d * (WALL - 16 - L) + s * 22 * math.sin(7 + i)
    turned(w, e, -d, [(0, 10), (12, 30), (52, 38)], lambda t, g: GOLD, course=30, pane=32)


def case(w, d, i):
    """A suitcase that has come out of its locker."""
    c = d * (800 + 60 * (i % 3))
    a = W.unit(line(d, i * 1.3) + d * 0.4 * math.sin(i))
    b = W.unit(np.cross(d, a))
    n = np.cross(a, b)
    team = (RUBY, JADE)[i % 2]
    w.part = "case"
    box(w, c, a, b, n, (164, 116, 58), team)
    for x in (-46, 46):
        w.rod([c + a * x - b * 58 + n * 37, c + a * x + b * 58 + n * 37], 17, 9, 38, GOLD, normal=n, fill=0.95)
        w.rod([c + a * x - b * 58 - n * 37, c + a * x + b * 58 - n * 37], 17, 9, 38, GOLD, normal=n, fill=0.95)
    w.rod([c + b * 66 + a * 30 * math.cos(t) + b * 24 * math.sin(t) for t in np.linspace(0, math.pi, 8)], 13, 13, 17, GOLD, normal=n, fill=0.95)


def trolley(w, d, face, i):
    """The drinks trolley, on its own, going downhill."""
    s = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + y) + face * x + s * z
    w.part = "trolley"
    box(w, p(0, 98), face, s, d, (190, 88, 136), JADE, cut=((0, 1), (0, -1)))
    for y in (68, 112):
        for x in (-1, 0, 1):
            w.plate(p(x * 58, y), d, face, (62, 8, 54), GOLD)
    for x in (-74, 74):
        for z in (-1, 1):
            w.ring(p(x, 16, z * 36), s, 17, 13, 11, 8, RUBY, fill=0.94)
    w.part = "bottle"
    for k, (x, z) in enumerate(((-70, -20), (-34, 22), (4, -18), (42, 20), (76, -14))):
        turned(w, p(x, 172, z), d, [(0, 15), (44, 15), (62, 7), (82, 7)], lambda t, g, k=k: (RUBY, GOLD)[k % 2], course=30, pane=20, thick=8)


def cup(w, c, i):
    """A paper cup, and what was in it, still in the shape of it."""
    up = W.unit(W.unit(c) * math.cos(i) + line(W.unit(c), i * 1.9) * math.sin(i))
    w.part = "cup"
    turned(w, c, up, [(0, 26), (70, 38)], lambda t, g: GOLD, course=35, pane=28)
    w.part = "spill"
    for k in range(4):
        w.add(c + up * (96 + 30 * k) + line(up, i + 1.4 * k) * 9 * k, W.frame(up), (22 - 3 * k, 22 - 3 * k, 24 - 3 * k), JADE)


ROWS = [(e * 0.62, lon) for e in (1, -1) for lon in np.arange(6) * math.tau / 6 + 0.25 * e] + [(0.0, lon) for lon in np.arange(7) * math.tau / 7]
SEATS = [at(la, lo) for la, lo in ROWS]
AHEAD = [W.unit(np.cross(AXIS, d)) for d in SEATS]
PORTS = [at(la, lo + 0.3 * (la > 0)) for la, n in ((0.0, 12), (0.62, 9), (-0.62, 9)) for lo in np.arange(n) * math.tau / n]
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def port(d, m, more=0.0):
    up = W.unit(AXIS - m * float(AXIS @ m))
    z = float(d @ m)
    if z < 0.8:
        return False
    x, y = float(d @ np.cross(up, m)) / z, float(d @ up) / z
    return (abs(x) / (0.105 + more)) ** 3 + (abs(y) / (0.150 + more)) ** 3 < 1


def cut(d, more=0.0):
    return any(port(d, m, more) for m in PORTS)


MASKS = choose(13, 0.46, lambda d: rest(d, 0.225, PORTS), 1500)
CASES = choose(7, 0.7, lambda d: rest(d, 0.17, MASKS), 2300)
TROLLEYS = [W.unit(d) for d in (at(1.18, 0.4), at(-1.2, 2.2))]
CUPS = choose(5, 0.9, lambda d: rest(d, 0.17, MASKS) and rest(d, 0.32, CASES), 2900)


def build(w):
    for i, (d, f) in enumerate(zip(SEATS, AHEAD)):
        start = len(w.c)
        seat(w, d, f, i, i % 3 == 0)
        if i % 5 < 3:
            sleeper(w, d, f, i)
        grow(w, start, d * FLOOR, 1.32)
    for i, d in enumerate(MASKS):
        mask(w, d, i)
    for i, d in enumerate(CASES):
        case(w, d, i)
    for i, d in enumerate(TROLLEYS):
        trolley(w, d, line(d, 1.0 + i), i)
    for i, d in enumerate(CUPS):
        cup(w, d * (690 + 50 * (i % 3)), i)
    w.part = "port"
    for i, m in enumerate(PORTS):
        up = W.unit(AXIS - m * float(AXIS @ m))
        s = np.cross(up, m)
        w.rod([W.unit(m + s * 0.127 * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.67 + up * 0.172 * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.67) * (WALL - 16) for a in np.linspace(0, math.tau, 25)[:-1]], 34, 34, 42, JADE, normal=lambda q: q, closed=True, fill=0.95)
        if i % 4 == 1:                                         # a blind, half down
            for x in (-1, 1):
                w.plate(W.unit(m + s * x * 0.05 + up * 0.08) * (WALL + 6), m, up, (100, 10, 120), RUBY)
    w.part = "lining"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 118)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not cut(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 13, math.tau * math.cos(la) * WALL / n * 0.96), W.BLUE)
    w.part = "strip"                                           # two strips of light along the ceiling
    for la in (0.31, -0.31):
        w.rod([at(la, x) * (WALL - 26) for x in np.linspace(0, math.tau, 91)[:-1]], 26, 15, 60, GOLD, normal=lambda q: q, closed=True, fill=0.90)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.32, SEATS) and rest(d, 0.36, TROLLEYS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10) and rest(x, 0.15, MASKS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "eyemask")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(SEATS[0], 5.5, 800, 600, 640, 0),
    "sleeper": front(SEATS[0], 5.9, 740, 400, 610, 0),
    "windows": front(PORTS[4], 1.7, 820, 420, 1000, 0),
    "trolley": front(TROLLEYS[0], 3.7, 690, 360, 560, 0),
    "masks": front(MASKS[6], 4.0, 720, 380, 900, 0),
    "case": front(CASES[0], 3.0, 780, 360, 820, 0),
}
PARTS = {"nucleus": "Luggage", "cytoplasm": ("Campsite", "clumps"), "sky": "Portholes"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kangaroo", "element": "Mass", "count": 4},
    {"species": "Armadillo", "element": "Time", "count": 3},
    {"species": "DesertLocust", "element": "Charge", "count": 4},
    {"species": "Hopper", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
