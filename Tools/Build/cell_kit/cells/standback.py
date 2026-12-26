"""The inside of a popcorn machine, a second after it got going."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "standback"
SEED = 557
NAME = "Stand Back"
DESCRIPTION = "The inside of a popcorn machine, a second after it got going. Every one of these was sitting quietly at the bottom of the pan and thinking that it was a seed, and then it was in the air and six times the size and inside out. They are still coming. There is always one that stays at the bottom and does not go, and everybody who looks in thinks the same thing about it, which is that it is about to."
ORIGIN = {
    "maker": "wheeled into a foyer in the good years, and never once since then completely clean",
    "today": "a seed in a cell waits for room and then grows; these had no room at all, and that is what did it",
    "needs": "a plant that opens all at once from a hard seed when a pilot comes close, and never closes",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.05]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


WINDOW = at(0.02, 0.35)
PAN = AXIS * 800


def flake(w, c, r, i, tone):
    """Popped. Lobes every way, and the split skin still stuck in the middle of it."""
    w.part = "flake"
    a = W.unit(np.array([math.sin(2.1 * i), math.cos(3.3 * i), math.sin(1.3 * i + 1)]))
    b = W.unit(np.cross(a, _x if abs(float(a @ _x)) < 0.8 else _y))
    e = np.cross(a, b)
    lobes = [a, W.unit(b - a * 0.35), W.unit(e * 0.87 - b * 0.5 - a * 0.35), W.unit(-e * 0.87 - b * 0.5 - a * 0.35)]
    for k, g in enumerate(lobes):
        q = r * (0.60 if k else 0.68)
        ball_of(w, c + g * r * 0.72, q, g, tone, max(17, q * 0.52), max(7, q * 0.16), skip=lambda o, g=g: float(o @ g) < -0.32)
    w.part = "skin"
    g = W.unit(-a + b * 0.2)
    w.ring(c + g * r * 0.52, g, r * 0.30, r * 0.22, r * 0.12, 7, GOLD, fill=0.95)


def seed(w, c, r, g, tone=GOLD):
    """Not popped."""
    s = W.unit(np.cross(g, _x if abs(float(g @ _x)) < 0.8 else _y))
    turned(w, c - g * r, g, [(0, r * 0.28), (r * 0.5, r * 0.72), (r * 1.2, r * 0.92), (r * 1.8, r * 0.62), (r * 2.1, r * 0.2)], lambda t, f: tone if t > 0.24 else JADE, course=max(20, r * 0.42), pane=max(20, r * 0.46), thick=max(8, r * 0.13))


def pan(w):
    """The kettle, tipped, with its lid thrown open and the lot of them on their way out of it."""
    up = W.unit(AXIS + _x * 0.62)
    s = W.unit(np.cross(up, _y))
    c = PAN
    w.part = "pan"
    turned(w, c - up * 100, up, [(0, 128), (30, 182), (110, 200), (190, 200)], lambda t, g: GOLD if t > 0.82 else RUBY, course=38, pane=46, thick=15)
    for r in (96, 48):
        w.ring(c - up * 102, up, r, 44, 14, max(6, int(r / 7)), RUBY, face="axis", fill=0.95)
    for e in (-1, 1):                                          # the arms it swings on
        q = c + _y * e * 220
        w.rod([q - _y * e * 14, q + _y * e * 60, W.unit(q + _y * e * 90 + AXIS * 40) * 1060], 40, 32, 48, GOLD, normal=_x, fill=0.95)
        w.ring(q + _y * e * 14, _y, 44, 26, 20, 11, JADE, fill=0.95)
    w.part = "lid"
    h = c + up * 96
    for e in (-1, 1):
        lift = W.unit(up * 0.8 + _y * e * 0.75)
        for r, n in ((150, 15), (100, 10), (52, 6)):
            for k in range(n):
                f = math.pi * (k + 0.5) / n - math.pi / 2
                o = W.unit(np.cross(lift, s)) * (1 if float(np.cross(lift, s) @ _y) * e > 0 else -1)
                q = h + _y * e * 206 + (lift * math.cos(f) + s * math.sin(f)) * r
                w.plate(q, W.unit(np.cross(lift, s)), W.unit(-lift * math.sin(f) + s * math.cos(f)), (46, 13, math.pi * r / n * 0.92), RUBY)
    w.part = "steam"
    for k in range(3):
        o = line(up, 2.1 * k + 0.4)
        w.rod([c + up * (196 + 60 * t) + o * (170 + 20 * math.sin(1.9 * t + k)) for t in np.linspace(0, 0.9, 6)], 13, 12, 28, W.BLUE, normal=o, fill=0.85)


def carton(w, d, i):
    """Striped, as they all are, and overfull, as they never are."""
    w.part = "carton"
    f = line(d, 1.1 * i)
    s = np.cross(d, f)
    for q, o in ((f, s), (s, -f), (-f, -s), (-s, f)):
        for k in range(5):
            y = 24 + 42 * k
            wide = 66 + 0.20 * y
            lean = W.unit(d + q * 0.20)
            for j in range(4):
                u = (j - 1.5) * wide * 0.49
                tall = 40 if k < 4 else 40 + (14 if j in (1, 2) else -8)
                w.plate(d * (FLOOR + 10 + y + (tall - 40) / 2) + q * wide + o * u, W.unit(q - d * 0.2), lean, (wide * 0.49 * 0.93, 12, tall * 0.94), RUBY if j % 2 else GOLD)
    top = d * (FLOOR + 246)
    for k in range(5):
        o = line(d, 1.257 * k + i) if k else d * 0
        flake(w, top + o * 72 + d * (24 if k else 66), 40, 7 * i + k, JADE)


def scoop(w, d):
    """The big tin shovel, left stuck in the heap."""
    f = line(d, 0.9)
    s = np.cross(d, f)
    go = W.unit(f * 0.80 + d * 0.60)
    c = d * (FLOOR + 90)
    up = np.cross(go, s)
    up = up if float(up @ d) > 0 else -up
    w.part = "scoop"
    for k in range(6):
        for j in range(-3, 4):
            a = j * 0.40
            q = c + go * (-150 + 46 * k) + s * math.sin(a) * 92 - up * math.cos(a) * 60
            w.plate(q, W.unit(s * math.sin(a) * 0.65 - up * math.cos(a)), go, (35, 12, 43), JADE)
    w.rod([c + go * 128 - up * 20, c + go * 340 - up * 10], 40, 36, 46, RUBY, normal=up, fill=0.95)
    w.ring(c + go * 116 - up * 14, go, 46, 24, 20, 11, GOLD, fill=0.95)


SCOOP = at(-0.35, 4.4)
CARTONS = [at(0.25, 1.75), at(-0.40, 2.65), at(0.10, 5.45)]
LAST = at(0.05, 3.55)
HEAP = choose(14, 0.33, lambda d: rest(d, 0.40, CARTONS) and rest(d, 0.52, [SCOOP]) and rest(d, 0.30, [LAST]) and float(d @ AXIS) < 0.72, 1300)
_tilt = W.unit(AXIS + _x * 0.62)
FLYING = []                                                    # each on the arc that it was thrown on
for _k in range(17):
    _lo = 2.39996 * _k
    _t = 0.32 + 0.62 * ((_k * 7) % 17) / 17
    _la = 1.15 - 1.75 * _t
    FLYING.append((at(_la, _lo) * (840 + 130 * math.sin(math.pi * _t) - 90 * _t), _t, _lo, _la))


def cut(d, more=0.0):
    z = float(d @ WINDOW)
    if z < 0.4:
        return False
    s = W.unit(np.cross(AXIS, WINDOW))
    return abs(float(d @ s)) / z < 0.62 + more and abs(float(d @ np.cross(WINDOW, s))) / z < 0.44 + more


def build(w):
    pan(w)
    for i, (x, y, z) in enumerate(((0, 118, 0), (110, 128, 40), (-96, 150, 66), (-30, 176, -118), (84, 226, -60), (-150, 60, -210), (30, 70, 250))):
        flake(w, PAN + _tilt * y + _y * z + np.cross(_y, _tilt) * x, 62, 60 + i, (JADE, RUBY)[i == 3])   # the ones that are going now
    scoop(w, SCOOP)
    for i, d in enumerate(CARTONS):
        carton(w, d, i)
    for i, (p, t, lo, la) in enumerate(FLYING):
        if any(np.linalg.norm(p - d * 640) < 230 for d in CARTONS) or np.linalg.norm(p - PAN) < 380:
            continue
        flake(w, p, 84 + 15 * (i % 3), i, (JADE, JADE, RUBY)[i % 3])
    for i, d in enumerate(HEAP):
        r = 52 + 10 * (i % 3)
        flake(w, d * (FLOOR + r * 0.92), r, 40 + i, JADE if i % 4 else RUBY)
    w.part = "seed"
    seed(w, LAST * (FLOOR + 88), 78, W.unit(LAST + line(LAST, 0.4) * 0.25))
    for i, d in enumerate(choose(22, 0.21, lambda d: rest(d, 0.26, HEAP) and rest(d, 0.36, CARTONS) and rest(d, 0.46, [SCOOP]) and rest(d, 0.26, [LAST]), 1700)):
        seed(w, d * (FLOOR + 36), 33, W.unit(d * 0.4 + line(d, 1.9 * i)))
    n = 0                                                      # thrown up with the rest, and not gone yet
    for i in range(60):
        q = at(1.0 - 1.9 * ((i * 11) % 23) / 23, 2.39996 * i + 1.1) * (760 + 40 * (i % 5))
        if n < 13 and all(np.linalg.norm(q - f[0]) > 215 for f in FLYING) and np.linalg.norm(q - PAN) > 360 and all(np.linalg.norm(q - c * 640) > 250 for c in CARTONS + [SCOOP]):
            seed(w, q, 48, W.unit(np.array([math.sin(i), math.cos(2.3 * i), math.sin(1.7 * i)])))
            FLYING.append((q, 0, 0, 0))
            n += 1
    del FLYING[17:]
    w.part = "frame"                                           # the window, and the lights round it
    s = W.unit(np.cross(AXIS, WINDOW))
    u = np.cross(WINDOW, s)
    ed = [(-0.67, -0.49), (-0.67, 0.49), (0.67, 0.49), (0.67, -0.49), (-0.67, -0.49)]
    for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
        n = 17 if y0 == y1 else 12
        w.rod([W.unit(WINDOW + s * (x0 + (x1 - x0) * t) + u * (y0 + (y1 - y0) * t)) * (WALL - 20) for t in np.linspace(0.03, 0.97, n)], 58, 44, 62, RUBY, normal=WINDOW, fill=0.95)
        w.part = "bulb"
        for t in np.linspace(0.08, 0.92, 7 if y0 == y1 else 5):
            q = W.unit(WINDOW + s * (x0 + (x1 - x0) * t) * 1.12 + u * (y0 + (y1 - y0) * t) * 1.16)
            w.ring(q * (WALL - 40), q, 21, 24, 18, 9, GOLD, fill=0.95)
        w.part = "frame"
    w.part = "tile"
    rows = 27
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not cut(d, 0.03):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.24, HEAP) and rest(d, 0.38, CARTONS) and rest(d, 0.5, [SCOOP]) and rest(d, 0.3, [LAST])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "skin", "bulb")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.16, 2.95) * 930, at(0.40, 1.35) * 660, AXIS, 100),
    "pan": eye(at(0.62, 0.45) * 860, PAN - AXIS * 40, AXIS, 92),
    "carton": eye(at(0.32, 2.25) * 820, CARTONS[0] * 620, AXIS, 88),
    "last": eye(at(0.32, 3.95) * 800, LAST * 540, AXIS, 86),
    "scoop": eye(at(-0.62, 4.95) * 800, SCOOP * 600, AXIS, 90),
    "window": eye(at(0.10, 1.10) * 640, WINDOW * 1100, AXIS, 98),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Grain", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
    {"species": "Armadillo", "element": "Mass", "count": 3},
]
HIVES = []
