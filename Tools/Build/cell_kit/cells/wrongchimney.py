"""A hearth on the one night somebody is expected."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, tube, turned

KEY = "wrongchimney"
SEED = 389
NAME = "The Wrong Chimney"
DESCRIPTION = "A hearth on the one night of the year when somebody is expected. The stockings are up, the parcels are down, and nobody remembered to let the fires go out. There is a pair of boots in the flue. They have been there for some time, and they are being very quiet about it."
ORIGIN = {
    "maker": "built brick by brick round a fire, by people who wanted a visitor",
    "today": "a pilot comes into a cell by its wall; so did this one, very nearly",
    "needs": "a visitor who comes once a year, leaves something, and is gone by morning",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([-0.14, 0.97, 0.20]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def fire(w, d, i):
    """Logs laid across each other, and tongues of flame between them. The heart of a flame is a danger prism."""
    w.part = "log"
    for k in range(5):
        a = line(d, i * 0.9 + (0, 0, math.pi / 2, math.pi / 2, 0.8)[k])
        b_ = np.cross(d, a)
        c = d * (FLOOR + (46, 46, 134, 134, 222)[k]) + b_ * (-72, 72, -58, 58, 0)[k]
        n, m = 5, 8
        u, v = d, np.cross(d, a)
        for x in range(n):
            for b in range(m):
                o = u * math.cos(math.tau * b / m) + v * math.sin(math.tau * b / m)
                w.plate(c + a * (x - 2) * 52 + o * 34, o, a, (25, 11, 48), RUBY)
    for k in range(2):
        f = d * (FLOOR + 176) + line(d, i * 0.9 + 0.8 + math.pi / 2 + k * math.pi) * (92 + 20 * k)
        lean = W.unit(d + 0.22 * line(d, i * 0.9 + 0.8 + math.pi / 2 + k * math.pi))
        H = 230 + 60 * ((i + k) % 3)
        w.part = "flame"
        turned(w, f, lean, [(0, 18), (H * 0.24, 56), (H * 0.45, 50), (H * 0.75, 22), (H, 6)], lambda t, g: GOLD, course=42, pane=38)
        w.part = "heart"
        w.rod([f + lean * H * 0.18, f + lean * H * 0.58], 18, 18, 38, GOLD, W.DANGER, normal=line(d, 0.3), taper=lambda t: 1 - 0.6 * t)


def stocking(w, d, face, team, i):
    """A stocking hung from a nail in the bricks, open at the top, with something in the toe."""
    p = lambda x, y: d * (WALL - 46 - y) + face * x
    side = np.cross(d, face)
    w.part = "stocking"
    tube(w, [p(0, 40), p(0, 130), p(4, 230), p(24, 290), p(78, 322), p(150, 326)], lambda t: 60 if t < 0.8 else 44, lambda t: 56 if t < 0.8 else 42, side,
         lambda t, f: GOLD if t > 0.86 or 0.55 < t < 0.66 else team)
    w.part = "cuff"
    for y in (18, 46):
        w.ring(p(0, y), d, 78, 26, 18, 12, GOLD, fill=0.95)
    w.part = "treat"
    if i % 2:                                                  # a stick of candy with its hook over the top
        q = [p(20, 90), p(20, 0)] + [p(20 - 30 + 30 * math.cos(a), -30 * math.sin(a)) for a in np.linspace(0.3, math.pi, 7)]
        w.rod(q, 17, 17, 22, lambda k, n: (RUBY if team == JADE else JADE) if k % 2 else GOLD, normal=side, fill=0.95)
    else:
        w.ring(p(-14, -14), side, 34, 24, 16, 10, JADE if team == RUBY else RUBY, fill=0.95)


def parcel(w, d, f, i):
    """A parcel with a ribbon round it both ways and a bow. Every other one has been opened."""
    a = line(d, f)
    b = np.cross(d, a)
    A, B, H = (150, 120, 110) if i % 3 == 0 else (110, 110, 160) if i % 3 == 1 else (180, 104, 84)
    team = (JADE, RUBY)[i % 2]
    c = d * (FLOOR + 8 + H / 2)
    w.part = "parcel"
    box(w, c, a, b, d, (A, B, H), team, cut=((2, 1),) if i % 2 else ())
    w.part = "ribbon"
    top = H / 2 + 8
    for x, half in ((a, A / 2 + 8), (b, B / 2 + 8)):
        lines = [[c + x * half * e - d * top, c + x * half * e + d * top] for e in (-1, 1)]
        if not i % 2:
            lines.append([c - x * half + d * top, c + x * half + d * top])
        for q in lines:
            w.rod(q, 24, 9, 40, GOLD, normal=(lambda p: d) if len(lines) == 3 and q is lines[2] else (lambda p, x=x: x), fill=0.96)
    if not i % 2:
        for e in (-1, 1):
            w.rod([c + d * (top + 8) + a * e * (32 - 32 * math.cos(t)) + d * 30 * math.sin(t) for t in np.linspace(0.2, math.tau - 0.4, 12)], 22, 9, 22, GOLD, normal=b, fill=0.95)


def boots(w, d, face):
    """Somebody's legs, from the knee down, and that is as far as they have got."""
    side = np.cross(d, face)
    for e in (-1, 1):
        p = lambda x, y: d * y + face * x + side * e * (92 + 10 * e)
        k = 40 * e
        w.part = "leg"
        tube(w, [p(-10, 1160), p(0, 1060), p(6 + k * 0.4, 960), p(k * 0.6, 868)], lambda t: 76 - 8 * t, lambda t: 72 - 8 * t, side, lambda t, f: RUBY)
        w.part = "trim"
        for y in (858, 832):
            w.ring(p(k * 0.6, y), d, 84, 28, 20, 13, GOLD, fill=0.95)
        w.part = "boot"
        tube(w, [p(k * 0.6, 814), p(k * 0.6, 740), p(k * 0.6 + 6, 670), p(k * 0.6 + 60, 640), p(k * 0.6 + 146, 636)], lambda t: 66, lambda t: 64 - 14 * t, side, lambda t, f: JADE)
        w.part = "sole"
        for x in range(-1, 5):
            for z in (-1, 1):
                w.plate(p(k * 0.6 + x * 40, 576) + side * z * 30, d, face, (54, 16, 37), GOLD)
        w.plate(p(k * 0.6 - 26, 552), d, face, (100, 40, 60), GOLD)


def kettle(w, d, i):
    """A kettle on a chain, swung off the fire."""
    c = d * 740
    f = line(d, i * 1.3)
    side = np.cross(d, f)
    w.part = "kettle"
    turned(w, c, d, [(0, 20), (6, 96), (54, 122), (108, 104), (140, 58)], lambda t, g: JADE, course=40, pane=44)
    w.rod([c + f * 112 + d * 44, c + f * 168 + d * 86, c + f * 196 + d * 138], 38, 38, 34, JADE, normal=side, taper=lambda t: 1 - 0.4 * t)
    w.rod([c + f * math.cos(a) * 104 + d * (110 + 118 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 14)], 20, 15, 26, GOLD, normal=side, fill=0.95)
    w.part = "chain"
    for k in range(5):
        w.ring(c + d * (252 + 27 * k), f if k % 2 else side, 19, 10, 9, 7, W.BLUE, fill=0.95)


def bellows(w, d, face):
    """A pair of bellows left lying on their edge."""
    side = np.cross(d, face)
    c = d * (FLOOR + 122)
    w.part = "bellows"
    out = [(math.cos(a) * 118 - 20, math.sin(a) * (92 - 26 * math.cos(a))) for a in np.linspace(0, math.tau, 19)[:-1]]
    for e in (-1, 1):
        for r in (1.0, 0.62, 0.26):
            q = [c + face * x * r + d * y * r + side * e * (38 + 24 * (0.5 - x * r / 240)) for x, y in out]
            w.rod(q, 32, 12, 30, JADE, normal=side, closed=True, fill=0.94)
        w.rod([c - face * 136 + side * e * 60, c - face * 226 + side * e * 72], 32, 16, 40, JADE, normal=side)
    for z in (-24, 0, 24):
        w.rod([c + face * x * 0.9 + d * y * 0.9 + side * z for x, y in out], 18, 9, 30, GOLD, normal=lambda p: W.unit(p - c), closed=True, fill=0.94)
    w.rod([c + face * 104, c + face * 214], 34, 34, 34, GOLD, normal=d, taper=lambda t: 1 - 0.5 * t)


FLUE = at(0.62, 0.5)
FLUES = [FLUE, at(-0.45, 2.7), at(0.10, 4.4)]
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def cut(d, more=0.0):
    """The flues are square, because bricks are."""
    for m in FLUES:
        z = float(d @ m)
        if z > 0.5:
            s, t = W.tangent_pair(m)
            if max(abs(float(d @ s)), abs(float(d @ t))) / z < 0.29 + more:
                return True
    return False


FIRES = choose(4, 1.2, lambda d: rest(d, 0.75, [FLUE]), 300)
PARCELS = choose(11, 0.46, lambda d: rest(d, 0.55, FIRES), 1100)
STOCKINGS = choose(12, 0.48, lambda d: rest(d, 0.66, FLUES) and rest(d, 0.40, FIRES), 1700)
KETTLES = choose(4, 0.8, lambda d: rest(d, 0.40, FIRES, STOCKINGS) and rest(d, 0.62, FLUES), 2300) or choose(4, 0.8, lambda d: rest(d, 0.32, FIRES) and rest(d, 0.60, FLUES), 2300)
BELLOWS = choose(3, 1.0, lambda d: rest(d, 0.40, FIRES, PARCELS), 2900) or choose(3, 1.0, lambda d: rest(d, 0.33, PARCELS), 2900)


def build(w):
    boots(w, FLUE, line(FLUE, 1.0))
    for i, d in enumerate(FIRES):
        fire(w, d, i)
    for i, d in enumerate(PARCELS):
        parcel(w, d, i * 0.8, i)
    for i, d in enumerate(KETTLES):
        kettle(w, d, i)
    for i, d in enumerate(BELLOWS):
        bellows(w, d, line(d, i * 1.7))
    for i, d in enumerate(STOCKINGS):
        stocking(w, d, line(d, i * 1.9), (RUBY, JADE)[i % 2], i)
    w.part = "mantel"
    for m in FLUES:                                            # a stone surround to each flue
        s, t = W.tangent_pair(m)
        for r, team in ((0.335, GOLD), (0.40, JADE)):
            q = [W.unit(m + (s * x + t * y) * r) * (WALL - 24) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for a, b in zip(q, q[1:] + q[:1]):
                w.rod([a, b], 46, 40, 74, team, normal=m, fill=0.95)
    w.part = "brick"
    rows = 34
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 160)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.88, 14, math.tau * math.cos(la) * WALL / n * 0.93), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.36, FIRES) and rest(d, 0.26, PARCELS, BELLOWS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.14, STOCKINGS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(FLUE, 1.15, 640, 510, 850, 0),
    "boots": front(FLUE, 1.0, 700, 440, 800, 0),
    "fire": front(FIRES[1], 4.7, 740, 470, 650, 0),
    "stocking": front(STOCKINGS[0], 2.6, 760, 420, 900, 0),
    "parcel": front(PARCELS[9], 4.2, 690, 380, 540, 0),
    "kettle": front(KETTLES[0], 1.3, 800, 400, 830, 0),
}
PARTS = {"membrane": "Cranes", "nucleus": "Luggage", "cytoplasm": ("Bloodstream", "clumps"), "sky": "Rooftops"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Stag", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
