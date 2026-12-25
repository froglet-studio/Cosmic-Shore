"""An attic where somebody paints, with the work left out and the lids off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, tube, turned

KEY = "wetpaint"
SEED = 337
NAME = "Wet Paint"
DESCRIPTION = "A painter's attic, left in the middle of a good afternoon. Fly through a picture before it is finished, follow the paint as it leaves the tube, and go in at a palette's thumb hole. There are windows in the roof, because the light up here is the reason for the rent."
ORIGIN = {
    "maker": "rented by the week, for years, by somebody who meant to sell one",
    "today": "colour in a cell belongs to a side; here it has not been given out yet",
    "needs": "paint that a pilot carries off on the wing and leaves on the next thing touched",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.52, 0.80, 0.30]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


PICTURES = (                                                   # C cyan, V violet, G orange; a dot is not painted yet, and open
    ("......GG.", "......GG.", ".........", "..V......", ".VVV..CC.", "VVVVVCCCC", "CCCCCCCCC"),
    ("....V....", "...GV....", "..GGVV...", ".GGGVVV..", "....V....", "GGGGGGGG.", "CCCCCCCCC"),
    ("...VVV...", "..VVGVV..", "...VVV...", "....C....", ".CC.C.CC.", "..CCCCC..", "....C...."),
    (".G.....G.", ".GG...GG.", ".GGGGGGG.", ".GCGGGCG.", ".GGGVGGG.", "..GGGGG..", "VVVVVVVVV"),
    ("....V....", "...VVV...", "..VVVVV..", "..GGGGG..", "..GCGCG..", "..GGCGG..", "CCCCCCCCC"),
    (".........", "..CCC..C.", ".CCCCCCC.", "CGCCCCCC.", ".CCCCCCC.", "..CCC..C.", "........."))


def easel(w, d, face, i):
    """An easel with a picture on it that is only half there, so there is a way through it."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "easel"
    for e in (-1, 1):
        w.rod([p(e * 128, 4, 10), p(e * 26, 486, -26)], 20, 20, 48, GOLD, normal=face, fill=0.95)
    w.rod([p(0, 4, -196), p(0, 470, -52)], 20, 20, 48, GOLD, normal=side, fill=0.95)
    w.rod([p(-170, 112, 40), p(170, 112, 40)], 22, 40, 46, GOLD, normal=d, fill=0.95)
    w.part = "picture"
    for b, row in enumerate(PICTURES[i % len(PICTURES)]):
        for a, ink in enumerate(row):
            if ink != ".":
                w.plate(p((a - 4) * 39, 414 - b * 39, 44), face, d, (37, 11, 37), {"C": JADE, "V": RUBY, "G": GOLD}[ink])
    w.part = "frame"
    for e in (-1, 1):
        w.rod([p(e * 194, 146, 44), p(e * 194, 448, 44)], 30, 22, 48, W.BLUE, normal=side, fill=0.95)
        w.rod([p(-204, 297 + e * 160, 44), p(204, 297 + e * 160, 44)], 30, 20, 48, W.BLUE, normal=d, fill=0.95)


def palette(w, c, n, go):
    """A palette: a kidney of wood with a hole for the thumb, and heaps of colour round its edge."""
    n = W.unit(n)
    go = W.unit(go - n * float(go @ n))
    s = np.cross(n, go)
    w.part = "palette"
    hole = np.array((-62.0, -18.0))
    for i in range(-5, 6):
        for j in range(-4, 5):
            x, y = i * 41.0, j * 41.0
            r = math.hypot(x / 192, y / 138)
            if r < 1 and math.hypot(x - hole[0], y - hole[1]) > 60 and math.hypot(x + 60, y + 150) > 76:
                w.plate(c + go * x + s * y, n, go, (38, 13, 38), GOLD)
    w.ring(c + go * hole[0] + s * hole[1], n, 44, 26, 12, 12, W.BLUE, fill=0.94)
    w.part = "dab"
    for k, a in enumerate(np.linspace(-0.6, 2.7, 6)):
        q = c + go * 138 * math.cos(a) + s * 94 * math.sin(a)
        hull(w, q, n, go, [(14, 34, 34, 0), (36, 22, 22, 0), (54, 7, 7, 0)], (RUBY, JADE)[k % 2], 24, 6)


def paint_tube(w, c, go, up, team):
    """A tube of paint, rolled up from the end, with what is in it on its way out."""
    go = W.unit(go)
    up = W.unit(up - go * float(up @ go))
    s = np.cross(go, up)
    w.part = "tube"
    tube(w, [c - go * 150, c - go * 60, c + go * 70], lambda t: 78 - 8 * t, lambda t: 14 + 50 * t ** 0.7, s, lambda t, f: W.BLUE if 0.34 < t < 0.68 else team)
    turned(w, c + go * 78, go, [(0, 62), (22, 30), (32, 24), (64, 24)], lambda t, f: W.BLUE, course=28, pane=32)
    w.rod([c - go * 172 - s * 84, c - go * 172 + s * 84], 34, 34, 42, W.BLUE, normal=up, fill=0.95)
    w.part = "paint"
    pts = [c + go * (150 + 170 * t) + (s * math.sin(13 * t) + up * (1 - math.cos(13 * t))) * 58 * t ** 0.6 for t in np.linspace(0, 1, 90)]
    w.rod(pts, 32, 32, 34, team, normal=lambda p: up, taper=lambda t: 1 - 0.5 * t, fill=0.96)


def brush(w, foot, go, team, S=1.0):
    """A brush, wet to the ferrule."""
    go = W.unit(go)
    u, v = W.tangent_pair(go)
    w.part = "brush"
    hull(w, foot, go, u, [(0, 7, 7, 0), (60 * S, 15, 15, 0), (170 * S, 20, 20, 0), (250 * S, 13, 13, 0)], RUBY, 38, 8)
    turned(w, foot + go * 254 * S, go, [(0, 19), (54 * S, 25)], lambda t, f: W.BLUE, course=30, pane=30, thick=10)
    w.part = "bristle"
    for k in range(9):
        a = math.tau * k / 9
        o = u * math.cos(a) + v * math.sin(a)
        b = foot + go * 312 * S
        w.rod([b + o * 21, b + go * 44 * S + o * 27, b + go * 92 * S + o * 5], 15, 11, 34, team, normal=o, fill=0.95)


def jar(w, d, i):
    """A jam jar of brushes, bristles up."""
    x, y = W.tangent_pair(d)
    w.part = "jar"
    turned(w, d * (FLOOR + 5), d, [(0, 60), (4, 104), (150, 104), (176, 84), (198, 90)], lambda t, f: W.BLUE if t > 0.80 else JADE, course=42, pane=44)
    for k in range(3):
        a = math.tau * k / 3 + i
        o = x * math.cos(a) + y * math.sin(a)
        brush(w, d * (FLOOR + 40) + o * 26, W.unit(d + o * 0.30), (JADE, GOLD, JADE)[k], 1.0)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
LIGHTS = choose(5, 1.05, lambda d: True, 300)
EASELS = choose(6, 0.92, lambda d: True, 900)
JARS = choose(6, 0.75, lambda d: rest(d, 0.66, EASELS), 1500)
PALETTES = choose(7, 0.60, lambda d: rest(d, 0.46, EASELS) and rest(d, 0.40, JARS), 2100)
TUBES = choose(9, 0.50, lambda d: rest(d, 0.52, PALETTES) and rest(d, 0.30, JARS) and rest(d, 0.36, EASELS), 2700)
SPLATS = choose(14, 0.42, lambda d: rest(d, 0.44, LIGHTS), 3300)


def pane(d, m, i):
    """Where a direction falls in the skylight at m, in units of its half size: inside is below one."""
    z = float(d @ m)
    if z < 0.5:
        return 9.0
    go = line(m, i * 1.3)
    return max(abs(float(d @ go)) / z / 0.25, abs(float(d @ np.cross(m, go))) / z / 0.19)


def build(w):
    for i, d in enumerate(EASELS):
        easel(w, d, line(d, (0.0, 1.5, 2.88, 2.09, 6.0, 1.31)[i]), i)
    for i, d in enumerate(JARS):
        jar(w, d, i)
    for i, d in enumerate(PALETTES):
        palette(w, d * (900 - 50 * (i % 2)), d + 0.7 * line(d, i * 1.1), line(d, i * 1.1 + 1.6))
    for i, d in enumerate(TUBES):
        go = line(d, i * 1.8)
        paint_tube(w, d * (860 + 40 * (i % 3)), go + d * 0.3 * (i % 3 - 1), d, (RUBY, JADE, GOLD)[i % 3])
    w.part = "skylight"
    for i, m in enumerate(LIGHTS):
        go = line(m, i * 1.3)
        s = np.cross(m, go)
        q = lambda x, y: W.unit(m + go * x * 0.25 + s * y * 0.19) * (WALL - 26)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            w.rod([q(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0.03, 0.97, 12)], 40, 34, 48, GOLD, normal=lambda p: p, fill=0.95)
        w.rod([q(0, t) for t in np.linspace(-0.86, 0.86, 10)], 20, 22, 44, W.BLUE, normal=lambda p: p, fill=0.95)
    w.part = "splat"
    for i, m in enumerate(SPLATS):
        go = line(m, i)
        s = np.cross(m, go)
        colour = (RUBY, GOLD, RUBY, JADE)[i % 4]
        for k in range(9):
            a = math.tau * k / 9
            for j in range(1 + (k * 5 + i) % 4):
                o = go * math.cos(a) + s * math.sin(a)
                w.plate(W.unit(m + o * (0.045 + 0.036 * j)) * (WALL - 18), m, o, (34 - 6 * j, 10, 37), colour)
        w.plate(m * (WALL - 18), m, go, (46, 10, 46), colour)
    w.part = "board"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if all(pane(d, m, i) > 1.26 for i, m in enumerate(LIGHTS)):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.42, EASELS) and rest(d, 0.32, JARS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if rest(x, 0.45, LIGHTS) and rest(x, 0.22, SPLATS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


lone = lambda lot: max(lot, key=lambda d: min(angle(d, x) for x in EASELS + JARS + PALETTES if x is not d))
T, P = lone(TUBES), lone(PALETTES)
SHOTS = {
    "whole": front(EASELS[0], 6.02, 780, 560, 740, 0),
    "easel": front(EASELS[1], 1.57, 760, 430, 735, 0),
    "jar": front(JARS[0], 0.4, 780, 440, 700, 0),
    "palette": eye(P * 540, P * 900, line(P, 1.0), 84),
    "tube": eye(T * 520, T * 880, line(T, 1.0), 96),
    "cat": front(EASELS[3], 2.09, 760, 430, 735, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "Morel", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "Haircap", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Weaver", "Time"), ("Firefly", "Space"), ("Harvestman", "Space"), ("Beetle", "Charge"))]
HIVES = []
