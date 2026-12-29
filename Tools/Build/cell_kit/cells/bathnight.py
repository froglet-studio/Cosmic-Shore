"""A bathroom with the taps left on: ducks afloat on a tiled floor, and bubbles going up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "bathnight"
SEED = 281
NAME = "Bath Night"
DESCRIPTION = "Somebody has left the taps running. Rubber ducks as big as ships ride on the water, and the bubbles over them are hoops to fly through. Climb a falling stream to the tap it comes from, thread the teeth of a comb, and mind the toothbrushes."
ORIGIN = {
    "maker": "run, and forgotten: two taps, a great deal of soap, and nobody watching",
    "today": "motes drift through a cell and mean nothing; a bubble is a mote that holds a shape",
    "needs": "a bubble that lets one wing through and bursts behind it, and a tap that makes more",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.52, 0.80, -0.30]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def duck(w, d, face):
    """A rubber duck afloat, and hollow, with a way in under its tail."""
    side = np.cross(d, face)
    w.part = "duck"
    c = d * (FLOOR + 92)
    neck = c + d * 104 + face * 92
    tail = c - face * 190 + d * 40
    hull(w, c, face, d, [(-226, 8, 16, 104), (-196, 36, 52, 76), (-140, 74, 98, 30), (-50, 100, 126, 4), (50, 104, 128, 0), (130, 80, 100, 4), (176, 34, 48, 8)],
         GOLD, 50, 12, lambda q: np.linalg.norm(q - neck) < 62 or np.linalg.norm(q - tail) < 66)
    h = c + d * 176 + face * 92
    turned(w, h - d * 78, d, [(0, 58), (30, 80), (76, 88), (124, 74), (158, 36), (166, 10)], lambda t, f: GOLD, course=42, pane=44, thick=11)
    w.part = "beak"
    for e, long in ((1, 74), (-1, 58)):
        w.plate(h + face * (92 + long / 2) - d * (6 - e * 14), d + face * 0.16 * e, face, (80, 21, long), RUBY)
    w.part = "duck"
    for e in (-1, 1):
        w.ring(h + face * 66 + side * e * 62 + d * 26, face + side * e, 14, 13, 11, 6, W.BLUE)
        for k in range(3):                                     # a wing, in three feathers
            w.plate(c + side * e * (142 - 4 * k) + d * (30 - 26 * k) - face * (12 + 20 * k), side * e, face - d * 0.22, (24, 10, 118 - 20 * k), GOLD)


def bubble(w, c, r, team):
    """A bubble: four hoops that cross, and a bright patch where a window shows in it."""
    a, b = W.tangent_pair(W.unit(c))
    u = W.unit(c)
    w.part = "bubble"
    n = max(14, int(math.tau * r / 40))
    w.ring(c, u, r, 13, 11, n, team, fill=0.94)
    for k in range(3):
        f = math.pi * k / 3
        w.ring(c, a * math.cos(f) + b * math.sin(f), r - 13 - 12 * k, 12, 10, n, team, fill=0.94)
    o = W.unit(-u + 0.8 * a)
    w.plate(c + o * (r + 11), o, b, (r * 0.30, 6, r * 0.42), W.BLUE)


def tap(w, d, face, team):
    """A tap standing out from the wall, with a cross for a handle, and the water falling from it to the floor."""
    side = np.cross(face, d)
    p = lambda x, y, z=0.0: d * (WALL - y) + face * x + side * z
    w.part = "tap"
    w.ring(p(0, 14), d, 72, 24, 30, 16, team, fill=0.94)
    path = [p(0, y) for y in (40, 84, 130)] + [p(12, 172), p(48, 204), p(100, 214), p(152, 214), p(196, 228), p(214, 262), p(216, 300)]
    P = W.resample(np.array(path), 38)
    for i in range(len(P)):
        go = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        w.ring(P[i], go, 42, 35, 13, 9, team, fill=0.95)
    q = p(60, 150)
    w.rod([p(66, 196), q, p(78, 106)], 24, 24, 34, team, normal=side)
    for k in range(4):
        f = math.pi * (0.25 + k / 2)
        o = face * math.cos(f) + side * math.sin(f)
        w.rod([p(78, 96) + o * 14, p(78, 96) + o * 78], 25, 21, 34, team, normal=d, fill=0.95)
        w.add(p(78, 96) + o * 92, W.frame(o, d), (34, 34, 24), W.BLUE)
    w.part = "water"                                           # seven strands that twist round each other as they fall
    top, foot = WALL - 312, FLOOR + 14
    for k in range(7):
        pts = [d * r + face * 216 * r / (WALL - 300) + (face * math.cos(f) + side * math.sin(f)) * (30 + 12 * s)
               for s in np.linspace(0, 1, 20) for r, f in [(top + (foot - top) * s, math.tau * k / 7 + 2.4 * s)]]
        w.rod(pts, 15, 11, 46, JADE, normal=d if k == 9 else side, fill=0.90)


def comb(w, d, face, team):
    """A comb standing on its back, teeth up. One gap in two is wide enough."""
    side = np.cross(d, face)
    w.part = "comb"
    pts = [d * (FLOOR + 40 + 34 * math.cos(x / 200)) + side * x for x in np.linspace(-240, 240, 26)]
    w.rod(pts, 52, 24, 46, team, normal=face, fill=0.96)
    for k in range(9):
        x = -224 + 56 * k
        long = 250 - 60 * abs(x / 240) ** 2
        w.rod([d * (FLOOR + 104) + side * x, d * (FLOOR + 104 + long) + side * x * 1.12], 15, 17, 52, team, normal=face, fill=0.96, taper=lambda t: 1.1 - 0.5 * t)


def mug(w, d, face, team):
    """A tooth mug with two brushes leaning in it."""
    side = np.cross(d, face)
    w.part = "mug"
    turned(w, d * (FLOOR + 6), d, [(0, 82), (190, 96)], lambda t, f: W.BLUE if 0.35 < t < 0.65 else JADE, course=38, pane=42, thick=12)
    w.part = "toothbrush"
    for e in (-1, 1):
        a = W.unit(d + side * e * 0.34)
        o = np.cross(a, face)
        foot = d * (FLOOR + 40) - side * e * 40 + face * e * 24
        w.rod([foot, foot + a * 430], 27, 15, 50, team, normal=face, fill=0.96)
        w.rod([foot + a * 440, foot + a * 560], 42, 18, 42, team, normal=face, fill=0.96)
        for k in range(6):
            for z in (-1, 1):
                w.rod([foot + a * (446 + 22 * k) + face * 12 + o * z * 11, foot + a * (446 + 22 * k) + face * 62 + o * z * 11], 14, 14, 52, W.BLUE, normal=a, fill=0.95)


def shower(w, d, face):
    """A shower head hung from the roof, and the drops under it."""
    side = np.cross(d, face)
    w.part = "shower"
    c = d * (WALL - 170)
    turned(w, c, d, [(0, 140), (20, 144), (54, 90), (84, 34), (164, 26)], lambda t, f: RUBY, course=36, pane=44, thick=12)
    for r, n in ((100, 12), (56, 7), (14, 2)):
        for k in range(n):
            f = math.tau * k / n
            o = face * math.cos(f) + side * math.sin(f)
            w.plate(c + o * r, d, o, (34, 9, 34), W.BLUE)
            for j in range(3):
                z = 70 + 92 * j + 40 * ((k * 0.618) % 1)
                w.part = "drop"
                w.plate(c - d * z + o * (r + 0.16 * z), o, d, (11, 11, 40), JADE)
                w.part = "shower"


def soap(w, d, face):
    """A cake of soap in its dish, with a name pressed into it that has nearly worn away."""
    side = np.cross(d, face)
    w.part = "soap"
    for e in (-1, 1):
        w.rod([d * (FLOOR + 26 + 30 * abs(x / 150) ** 3) + side * x + face * e * 82 for x in np.linspace(-170, 170, 15)], 20, 18, 42, JADE, normal=d, fill=0.94)
    for x in range(-3, 4):
        w.rod([d * (FLOOR + 20) + side * x * 46 + face * z for z in (-76, 76)], 16, 12, 48, JADE, normal=d, fill=0.94)
    for a in range(-2, 3):
        for b in range(-1, 2):
            edge = max(abs(a) / 2, abs(b))
            q = d * (FLOOR + 92 - 10 * (edge == 1)) + side * a * 52 + face * b * 44
            w.plate(q, d + 0.35 * (edge == 1) * W.unit(side * a / 2 + face * b + 1e-6 * d), side, (41, 46, 49), RUBY if edge == 1 or b else W.BLUE)


DUCKS = choose(6, 0.98, lambda d: True, 300)
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
TAPS = choose(5, 0.95, lambda d: rest(d, 0.52, DUCKS), 1400)
MUGS = choose(4, 0.90, lambda d: rest(d, 0.62, DUCKS) and rest(d, 0.52, TAPS), 2100)
COMBS = choose(4, 0.90, lambda d: rest(d, 0.60, DUCKS) and rest(d, 0.48, TAPS) and rest(d, 0.56, MUGS), 2600)
SOAPS = choose(5, 0.70, lambda d: rest(d, 0.60, DUCKS) and rest(d, 0.42, TAPS) and rest(d, 0.48, MUGS, COMBS), 3000)
SHOWERS = choose(4, 1.0, lambda d: rest(d, 0.50, TAPS) and rest(d, 0.50, MUGS), 1700)
WINDOWS = [(d, 0.17) for d in choose(5, 0.95, lambda d: rest(d, 0.40, TAPS, SHOWERS), 900)]
off = lambda d, a: all(angle(d, m) > r + a for m, r in WINDOWS)
FROTH = choose(17, 0.44, lambda d: rest(d, 0.32, TAPS, SHOWERS, MUGS), 1500)


def build(w):
    for i, d in enumerate(DUCKS):
        duck(w, d, line(d, i * 2.1))
    for i, d in enumerate(TAPS):
        tap(w, d, line(d, i * 1.3), (RUBY, GOLD)[i % 2])
    for i, d in enumerate(MUGS):
        mug(w, d, line(d, i * 1.7), (RUBY, GOLD)[i % 2])
    for i, d in enumerate(COMBS):
        comb(w, d, line(d, i * 1.9), RUBY)
    for i, d in enumerate(SOAPS):
        soap(w, d, line(d, i * 1.1))
    for i, d in enumerate(SHOWERS):
        shower(w, d, line(d, i * 0.8))
    for i, d in enumerate(FROTH):
        r = 58 + 46 * ((i * 0.618) % 1)
        bubble(w, d * (1040 - r - 45 * (i % 3)), r, (JADE, JADE, RUBY)[i % 3])
    w.part = "window"                                          # round, and open to let the steam out
    for m, a in WINDOWS:
        for j in range(2):
            w.ring(m * (WALL - 30 + 26 * j) * math.cos(a), m, (WALL - 30) * math.sin(a) - 24 * j, 25, 30, 26, (GOLD, W.BLUE)[j], fill=0.94)
    w.part = "tiles"                                           # square tiles, and one course of them raised for a border
    rows = 34
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 106)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if off(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 12, math.tau * math.cos(la) * WALL / n * 0.93), W.BLUE)
    w.part = "ripple"                                          # rings on the water where each stream comes down
    for d in TAPS:
        for r in (92, 150):
            w.ring(d * (FLOOR + 6), d, r, 12, 10, int(r / 6), JADE, fill=0.9)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.36, DUCKS, MUGS, COMBS, SOAPS, TAPS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if off(x, 0.1) and rest(x, 0.26, TAPS, SHOWERS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(DUCKS[1], 3.93, 760, 560, 640, 0),
    "duck": front(DUCKS[5], 5.76, 690, 400, 620, 0),
    "tap": front(TAPS[2], 4.19, 860, 430, 860, 0),
    "mug": front(MUGS[0], 4.0, 740, 430, 720, 0),
    "comb": front(COMBS[1], 4.98, 690, 400, 610, 0),
    "shower": front(SHOWERS[2], 3.0, 700, 330, 870, 0),
}
PARTS = {"nucleus": "Splash", "cytoplasm": ("Breakfast", "clumps"), "sky": "Raindrop"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "StarMoss", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GhostBells", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Haircap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Space"), ("Copepod", "Time"), ("Isopod", "Mass"), ("Glasscud", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
