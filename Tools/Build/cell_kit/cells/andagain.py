"""The inside of an accordion, half way through being opened."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "andagain"
SEED = 571
NAME = "And Again From the Top"
DESCRIPTION = "The inside of an accordion, half way through being opened. The walls are folds, and they are all moving away from each other, and the air is coming in to see what the matter is. Up there is the end with the buttons and down there is the end with the other buttons. There is one reed that is not quite the same as the rest of them. Everybody at the wedding knows which one it is, and here it comes."
ORIGIN = {
    "maker": "worn across the chest of one family for four generations, and never put down gently",
    "today": "the wall of a cell keeps one shape; this one was made to be a room that breathes",
    "needs": "a wall that opens and shuts slowly, and carries the pilots that are near it in and out",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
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


N = 11                                                          # folds
ZS = np.linspace(-800, 800, N * 2 + 1)
SIDES = 8                                                       # an accordion has corners, and gold on them


def side(z, k):
    """How far out the fold is at this height, and the peaks come in towards the pilot."""
    out = math.sqrt(1112.0 ** 2 - z * z)
    return out if k % 2 == 0 else max(500.0, out - 215)


def fold(w):
    for k in range(N * 2):
        z0, z1 = ZS[k], ZS[k + 1]
        r0, r1 = side(z0, k), side(z1, k + 1)
        for j in range(SIDES):
            f = math.tau * (j + 0.5) / SIDES
            o = _x * math.cos(f) + _y * math.sin(f)
            t = np.cross(AXIS, o)
            slope = o * (r1 - r0) + AXIS * (z1 - z0)
            long = np.linalg.norm(slope)
            n = W.unit(np.cross(t, slope))
            rows = 3
            for a in range(rows):
                u = (a + 0.5) / rows
                r = r0 + (r1 - r0) * u
                half = r * math.tan(math.pi / SIDES) * 0.93
                inner = a == (rows - 1 if k % 2 == 0 else 0)
                w.part = "edge" if inner else "fold"
                m = max(3, int(round(2 * half / 128)))
                for b in range(m):
                    v = (b - (m - 1) / 2) * 2 * half / m
                    q = o * r * 0.965 + AXIS * (z0 + (z1 - z0) * u) + t * v
                    w.plate(q, n, t, (long / rows * 0.90, 13, 2 * half / m * 0.95), (RUBY if k % 2 else JADE) if inner else W.BLUE)   # violet from one end, cyan from the other
        if k % 2:                                              # a gold cap on every corner that comes in
            w.part = "corner"
            for j in range(SIDES):
                f = math.tau * j / SIDES
                o = _x * math.cos(f) + _y * math.sin(f)
                w.ring(o * (r0 - 8) + AXIS * z0, o, 32, 34, 22, 8, GOLD, fill=0.95)


def reeds(w, e):
    """A block of tongues in a row, each a bit longer than the last. One of them is going."""
    c = AXIS * e * 830
    w.part = "block"
    for row, y in enumerate((-190, 0, 190)):
        for k in range(9):
            x = (k - 4) * 84
            if math.hypot(x, y) > 400:
                continue
            long = 150 + 17 * k
            q = c + _x * x + _y * y
            for s in (-1, 1):
                w.rod([q + _x * s * 31 + AXIS * e * 64, q + _x * s * 31 - AXIS * e * long * 0.62], 13, 24, 46, JADE, normal=_y, fill=0.94)
            loud = (row, k) == (1, 5)
            w.part = "reed"
            w.rod([q + AXIS * e * (56 - (long + (90 if loud else 0)) * t) + _y * ((150 if loud else 15) * t * t) for t in np.linspace(0, 1, 7)], 38, 12, 40, RUBY if loud else GOLD, normal=_y, fill=0.94)
            w.part = "block"
    w.part = "board"
    for x in range(-4, 5):
        for y in range(-4, 5):
            if math.hypot(x, y) < 4.7 and y not in (-2, 0, 2) and math.hypot(x, y) > 0.5:
                w.plate(c + AXIS * e * 100 + _x * x * 92 + _y * y * 92, AXIS, _x, (86, 16, 86), W.BLUE)


def button(w, o, z, i, down):
    """Pushed in from outside, by somebody's finger."""
    r = side(z, 1) + 120
    deep = 300 if down else 150
    w.part = "button"
    base = o * r + AXIS * z
    g = -o
    turned(w, base, g, [(0, 30), (deep - 40, 30), (deep - 38, 62), (deep, 62)], lambda t, f: JADE if t < 0.7 else (RUBY if i % 3 == 0 else GOLD), course=44, pane=38, thick=12)
    w.ring(base + g * deep, g, 30, 44, 14, 7, RUBY if i % 3 == 0 else GOLD, face="axis", fill=0.95)


def note(w, p, i):
    """One of the tunes that it knows. A head, a stem, and a tail that flies."""
    d = W.unit(p)
    u = W.unit(AXIS - d * float(AXIS @ d)) if abs(float(d @ AXIS)) < 0.95 else _x
    s = np.cross(u, d)
    u = W.unit(u + s * 0.25 * math.sin(1.7 * i))
    s = W.unit(np.cross(u, d))
    tone = (JADE, GOLD, JADE, RUBY)[i % 4]
    w.part = "note"
    heads = (0, 1) if i % 2 else (0,)
    for h in heads:
        c = p + s * h * 140 + u * h * 24
        ball_of(w, c, 42, W.unit(s + u * 0.35), tone, 24, 11, tall=1.32)
        w.rod([c + s * 40 + u * 14, c + s * 40 + u * 212], 17, 17, 48, tone, normal=d, fill=0.95)
    top = p + s * 40 + u * 206
    if len(heads) == 2:
        for y in (0, -44):
            w.rod([top + u * y, top + u * (y + 24) + s * 140], 30, 20, 47, tone, normal=d, fill=0.95)
    else:
        w.rod([top, top + s * 46 - u * 40, top + s * 82 - u * 96, top + s * 66 - u * 150], 32, 14, 42, tone, normal=d, taper=lambda t: 1 - 0.5 * t, fill=0.95)


NOTES = []
for _k in range(40):
    _d = at(0.85 - 1.75 * ((_k * 7) % 19) / 19, 2.39996 * _k + 0.4)
    _p = _d * (640 + 48 * (_k % 3))
    if len(NOTES) < 13 and all(np.linalg.norm(_p - q) > 330 for q in NOTES) and abs(float(_p @ AXIS)) < 560:
        NOTES.append(_p)
VALVE = at(0.0, math.pi / 8 * 9)


def cut(d, more=0.0):
    return angle(d, VALVE) < 0.26 + more


def build(w):
    fold(w)
    for e in (-1, 1):
        reeds(w, e)
    for i in range(10):
        f = math.tau * (i % 5) / SIDES + 0.18 + (math.pi if i > 4 else 0)
        button(w, _x * math.cos(f) + _y * math.sin(f), ZS[16 if i > 4 else 6], i, i in (1, 3, 7))
    for i, p in enumerate(NOTES):
        note(w, p, i)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if True][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "reed", "corner", "note", "button")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(-0.05, 1.45) * 800, at(0.12, 2.75) * 720, AXIS, 104),
    "folds": eye(at(0.0, 1.1) * 640, at(0.05, 2.3) * 1050, AXIS, 98),
    "reeds": eye(at(0.45, 4.4) * 700, AXIS * 860, _y, 96),
    "wrong": eye(AXIS * 560 + _y * 330 - _x * 120, AXIS * 760 + _x * 60, AXIS, 92),
    "notes": eye(at(0.25, 3.3) * 800, at(-0.05, 4.1) * 640, AXIS, 96),
    "buttons": eye(at(-0.12, 5.7) * 700, at(-0.36, 0.7) * 900, AXIS, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Cicada", "element": "Mass", "count": 4},
    {"species": "Grasshopper", "element": "Time", "count": 4},
    {"species": "Manis", "element": "Charge", "count": 2},
    {"species": "Armadillo", "element": "Space", "count": 3},
    {"species": "Hummingbird", "element": "Mass", "count": 3},
]
HIVES = []
