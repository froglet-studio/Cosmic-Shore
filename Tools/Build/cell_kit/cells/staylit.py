"""The inside of a pumpkin on the last night of October, lit."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, local, polygon, turned

KEY = "staylit"
SEED = 367
NAME = "Stay Lit"
DESCRIPTION = "The inside of a pumpkin on the last night of October, with every candle going. Nobody scraped it very well. Pull through the strings and the seeds, go round the flames, and look out at the street through an eye. It is smiling, but only from this side can you see how hard."
ORIGIN = {
    "maker": "scooped by somebody small with a spoon that was too big",
    "today": "a cell shows its outside to those outside; this one was given a face to do it with",
    "needs": "a cell with a face, that looks at whoever comes near it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.10, 0.98, 0.16]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def candle(w, d, i):
    """A stub of candle with the wax running down it. The flame is a danger prism, and the glow round it is not."""
    u, v = W.tangent_pair(d)
    H = 190 + 56 * (i % 3)
    w.part = "candle"
    turned(w, d * (FLOOR + 5), d, [(0, 92), (16, 80), (H, 74), (H + 6, 44)], lambda t, f: JADE, course=42, pane=42)
    w.part = "drip"
    for k in range(5):
        a = math.tau * k / 5 + i
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([d * (FLOOR + H + 2) + o * 92, d * (FLOOR + H - 60 - 26 * (k % 3)) + o * 95], 24, 14, 36, RUBY, normal=o, taper=lambda t: 0.7 + 0.5 * t, fill=0.95)
    c = d * (FLOOR + H + 24)
    w.part = "flame"
    turned(w, c, d + 0.14 * line(d, i * 2.0), [(0, 16), (46, 60), (88, 56), (150, 26), (192, 7)], lambda t, f: GOLD, course=38, pane=36)
    w.part = "heart"
    w.rod([c + d * 34, c + d * 112], 18, 18, 38, GOLD, W.DANGER, normal=u, taper=lambda t: 1 - 0.6 * t)


def seed(w, c, up, face, team=JADE):
    """A pumpkin seed: a flat drop, hollow, with a rim."""
    hull(w, c, W.unit(up), face, [(-86, 14, 9, 0), (-52, 46, 22, 0), (0, 62, 28, 0), (46, 46, 22, 0), (88, 10, 7, 0)], team, 45, 10)


def strand(w, d, f, i):
    """A string of pulp from the roof to the floor, with seeds still on it."""
    u, v = W.tangent_pair(d)
    top, low = WALL - 30, FLOOR + 10 if i % 3 else FLOOR + 250
    at_ = lambda t: d * (top + (low - top) * t) + (u * math.sin(5.2 * t + f) + v * math.sin(3.7 * t + 2 * f)) * 62 * math.sin(math.pi * min(1, t * 1.15 + 0.02))
    w.part = "pulp"
    w.rod([at_(t) for t in np.linspace(0, 1, 60)], 21, 21, 38, RUBY, normal=u, taper=lambda t: 1.25 - 0.5 * t, fill=0.96)
    w.part = "seed"
    for k in range(2):
        t = 0.26 + 0.36 * k
        o = W.unit(u * math.cos(f + 2.3 * k) + v * math.sin(f + 2.3 * k))
        seed(w, at_(t) + o * 86, d + 0.5 * o, np.cross(d, o))


def spoon(w, d, face):
    """The spoon, standing where it was left."""
    side = np.cross(d, face)
    a = W.unit(d + 0.30 * side)
    base = d * (FLOOR + 20)
    w.part = "spoon"
    q = base + a * 96
    for i in range(-2, 3):
        for j in range(-2, 3):
            x, y = i * 37, j * 42
            if (x / 88) ** 2 + (y / 104) ** 2 < 1:
                z = 30 * ((x / 88) ** 2 + (y / 104) ** 2)
                w.plate(q + np.cross(a, face) * x + a * y + face * z, W.unit(face - (np.cross(a, face) * x / 88 + a * y / 104) * 0.5), a, (35, 11, 39), GOLD)
    w.rod([base + a * 206, base + a * 330 - face * 22, base + a * 560 - face * 6], 30, 15, 46, GOLD, normal=face, taper=lambda t: 0.8 + 0.5 * t, fill=0.95)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
FACE = _x                                                      # it looks out along this line, right way up
SMILE = ([(x, -0.36 + 0.42 * x * x - (0.13 if 0.15 < abs(x) < 0.30 else 0)) for x in (-0.62, -0.50, -0.40, -0.31, -0.299, -0.151, -0.14, 0.0, 0.14, 0.151, 0.299, 0.31, 0.40, 0.50, 0.62)]
         + [(x, -0.68 + 1.25 * x * x + (0.13 if abs(x) < 0.09 else 0)) for x in (0.52, 0.42, 0.32, 0.20, 0.10, 0.089, -0.089, -0.10, -0.20, -0.32, -0.42, -0.52)])
CARVED = [(FACE, AXIS, polygon(p)) for p in (
    SMILE, [(-0.58, 0.14), (-0.16, 0.14), (-0.30, 0.52)], [(0.58, 0.14), (0.16, 0.14), (0.30, 0.52)], [(-0.10, -0.12), (0.10, -0.12), (0.0, 0.06)])]
STAR = [(r * math.sin(a), r * math.cos(a)) for k in range(10) for a, r in ((math.pi * k / 5, 0.36 if k % 2 == 0 else 0.15),)]
MOON = [(0.32 * math.cos(a), 0.32 * math.sin(a)) for a in np.linspace(0.75, math.tau - 0.75, 26)] + [(0.09 + 0.24 * math.cos(a), 0.24 * math.sin(a)) for a in np.linspace(math.tau - 1.0, 1.0, 20)]
CARVED += [(W.unit(-_x + 0.8 * _y), AXIS, polygon(STAR)), (W.unit(-_x - 0.8 * _y), AXIS, polygon(MOON))]


def cut(d, more=0.0):
    """Is a direction in something that was carved, or within `more` of it?"""
    return any((q := local(d, m, go)) and hole(*q, more) for m, go, hole in CARVED)


SHAPES = (SMILE, [(-0.58, 0.14), (-0.16, 0.14), (-0.30, 0.52)], [(0.58, 0.14), (0.16, 0.14), (0.30, 0.52)], [(-0.10, -0.12), (0.10, -0.12), (0.0, 0.06)], STAR, MOON)
LID = 0.46
LIGHTS = choose(6, 0.80, lambda d: d @ AXIS < 0.9 and angle(d, FACE) > 0.95, 300)   # nothing stands in front of the face
SPOONS = choose(2, 1.6, lambda d: rest(d, 0.60, LIGHTS), 900)
HANGS = choose(13, 0.46, lambda d: not cut(d, 0.10) and angle(d, FACE) > 0.85 and angle(d, AXIS) > 0.25 and rest(d, 0.32, LIGHTS) and rest(d, 0.40, SPOONS), 1500)


def build(w):
    for i, d in enumerate(LIGHTS):
        candle(w, d, i)
    for i, d in enumerate(SPOONS):
        spoon(w, d, line(d, i * 2.0))
    for i, d in enumerate(HANGS):
        strand(w, d, i * 1.7, i)
    w.part = "carving"
    for (m, go, _), shape in zip(CARVED, SHAPES):
        side = np.cross(m, go)
        ring = np.array([W.unit(m + side * x + go * y) for x, y in shape])
        n = len(ring)
        for k in range(n):
            a, b = ring[k] * (WALL - 24), ring[(k + 1) % n] * (WALL - 24)
            if np.linalg.norm(b - a) > 12:
                w.rod([a, b], 26, 30, 40, GOLD, normal=lambda p: p, fill=0.92)
    w.part = "rib"                                             # the grooves between its lobes, seen from inside as ridges
    for k in range(14):
        lo = math.tau * (k + 0.5) / 14
        run = []
        for la in np.linspace(-1.42, 1.06, 90):
            d = at(la, lo)
            if cut(d, 0.07):
                if len(run) > 3:
                    w.rod(run, 24, 34, 46, RUBY if k % 2 else GOLD, normal=lambda p: p, fill=0.95)
                run = []
            else:
                run.append(d * (WALL - 24))
        if len(run) > 3:
            w.rod(run, 24, 34, 46, RUBY if k % 2 else GOLD, normal=lambda p: p, fill=0.95)
    w.part = "lid"                                             # cut in a zigzag, so that it only goes back one way
    zig = [at(math.pi / 2 - LID + (0.035 if k % 2 else -0.035), math.tau * k / 28) * (WALL - 24) for k in range(28)]
    w.rod(np.array(zig), 26, 30, 48, JADE, normal=lambda p: p, closed=True, fill=0.93)
    hull(w, AXIS * (WALL - 118), AXIS, _x, [(0, 34, 34, 0), (30, 58, 58, 0), (90, 74, 74, 0)], JADE, 30, 10)
    w.part = "skin"
    rows = 32
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = 14 * max(1, int(round(math.tau * math.cos(la) * WALL / 124 / 14)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5) / n)
            if not cut(d, 0.040) and abs(la - (math.pi / 2 - LID)) > 0.06:
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.32, LIGHTS) and rest(d, 0.24, SPOONS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10) and rest(x, 0.12, HANGS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "heart", "carving")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(W.unit(FACE + _y * 1.25 + AXIS * 0.12) * 860, FACE * 1080 - _y * 60 - AXIS * 60, AXIS, 92),
    "spoon": front(SPOONS[0], 0.2, 790, 440, 720, 0),
    "candle": front(LIGHTS[3], 0.65, 780, 430, 700, 0),
    "seeds": front(HANGS[0], 3.0, 800, 420, 800, 0),
    "star": eye(CARVED[4][0] * 520, CARVED[4][0] * 1110, AXIS, 88),
    "lid": eye(AXIS * 520, AXIS * 1110, _x, 96),
}
PARTS = {"nucleus": "Segments", "cytoplasm": ("Lamplight", "clumps"), "sky": "Rime"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Silkmoth", "Time"), ("Firefly", "Charge"), ("Weaver", "Space"), ("Harvestman", "Time"))]
HIVES = []
