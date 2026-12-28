"""The inside of an engine, stopped on the stroke, with every part in its place."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "underthebonnet"
SEED = 331
NAME = "Under the Bonnet"
DESCRIPTION = "The inside of an engine, stopped between one bang and the next. Fly up through a piston and out past its rings, slip between the spokes of the gears, and dive through the coils of the valve springs. The gap in a spark plug is just wide enough, and it is not live at the moment."
ORIGIN = {
    "maker": "put together by somebody who wiped each part before it went in",
    "today": "machines in a cell are only shapes; the parts of this one all fit the parts beside them",
    "needs": "a cell whose parts take one step round together each time a pilot goes through",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.18, 0.93, 0.32]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def piston(w, d, face):
    """A piston on its rod, with the crank under it. Hollow all the way up."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "piston"
    turned(w, p(0, 316), d, [(0, 106), (96, 106)], lambda t, f: JADE, course=46, pane=46)
    for k, h in enumerate((430, 456, 482)):
        w.ring(p(0, h), d, 108, 17, 15, 16, W.BLUE if k != 1 else GOLD, fill=0.95)
    w.ring(p(0, 512), d, 100, 26, 18, 16, JADE, fill=0.95)
    w.part = "rod"
    for e in (-1, 1):
        w.rod([p(e * 38, 126), p(e * 24, 352)], 18, 44, 44, GOLD, normal=side, fill=0.95)
    w.ring(p(0, 372), face, 34, 50, 16, 9, GOLD, fill=0.95)
    w.ring(p(0, 88), face, 52, 50, 20, 12, GOLD, fill=0.95)
    w.part = "crank"
    for e in (-1, 1):
        for j in range(5):
            for i in range(-2, 3):
                x, y = i * 36, 16 + j * 33
                if math.hypot(x, y - 84) < 92 and math.hypot(x, y - 88) > 26:
                    w.plate(p(x, y, e * 52), face * e, d, (34, 15, 31), RUBY)


def plug(w, d, team):
    """A spark plug hanging from the roof, its gap over nothing."""
    u = W.tangent_pair(d)[0]
    at_h = lambda h: d * (WALL - 40 - h)
    w.part = "plug"
    turned(w, at_h(0), -d, [(0, 30), (40, 30), (52, 48), (66, 40), (80, 48), (94, 40), (108, 48), (122, 44), (134, 74)], lambda t, f: W.BLUE, course=30, pane=34, thick=10)
    turned(w, at_h(136), -d, [(0, 80), (52, 80)], lambda t, f: team, course=50, pane=80, thick=14)
    for k in range(4):
        w.ring(at_h(206 + 21 * k), d, 52, 15, 15, 11, team if k % 2 else GOLD, fill=0.95)
    w.rod([at_h(284), at_h(318)], 24, 24, 32, W.BLUE, normal=u)
    w.rod([at_h(284) + u * 58, at_h(352) + u * 58, at_h(376) + u * 34, at_h(376) - u * 22], 28, 14, 34, team, normal=np.cross(d, u), fill=0.95)


def gear(w, c, axis, R, teeth, team, turn=0.0):
    """A gear wheel with open spokes."""
    u, v = W.tangent_pair(axis)
    w.part = "gear"
    w.ring(c, axis, R - 22, 44, 30, max(14, teeth), team, fill=0.95)
    w.ring(c, axis, 34, 56, 18, 10, W.BLUE, fill=0.95)
    for k in range(teeth):
        a = turn + math.tau * k / teeth
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(c + o * (R + 12), o, axis, (math.tau * R / teeth * 0.5, 30, 42), team)
    for k in range(5):
        a = turn + math.tau * k / 5
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([c + o * 48, c + o * (R - 42)], 26, 20, 44, W.BLUE, normal=axis, fill=0.95)


def valve(w, d, face, lift):
    """A valve in its spring: a stem, a mushroom foot, and a coil to fly down."""
    side = np.cross(d, face)
    base = d * (FLOOR + 4)
    w.part = "valve"
    turned(w, base, d, [(0, 34), (12, 96), (24, 96), (44, 44), (74, 18)], lambda t, f: JADE, course=30, pane=38)
    w.rod([base + d * 80, base + d * (348 + lift)], 20, 20, 42, JADE, normal=face, fill=0.95)
    w.part = "spring"
    n = 5.5
    pts = [base + d * (112 + (212 + lift) * t) + (side * math.cos(math.tau * n * t) + face * math.sin(math.tau * n * t)) * 80 for t in np.linspace(0, 1, 170)]
    w.rod(pts, 18, 18, 34, GOLD, normal=lambda p: d, fill=0.95)
    w.ring(base + d * (346 + lift), d, 72, 16, 44, 14, RUBY, fill=0.94)


def fan(w, d, face):
    """The cooling fan on its post, six blades and a ring."""
    side = np.cross(d, face)
    c = d * (FLOOR + 236)
    w.part = "fan"
    for k in range(6):
        a = math.tau * k / 6
        o = d * math.cos(a) + side * math.sin(a)
        x = np.cross(face, o)
        for j in range(3):
            w.plate(c + o * (66 + 44 * j), W.unit(face + x * 0.7), o, (40 + 12 * j, 11, 42), RUBY if k % 2 else JADE)
    w.ring(c, face, 204, 56, 16, 30, W.BLUE, fill=0.95)
    hull(w, c, face, d, [(-26, 26, 26, 0), (4, 34, 34, 0), (30, 20, 20, 0)], GOLD, 28, 7)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
PORTS = choose(6, 1.0, lambda d: True, 300)
PISTONS = choose(6, 0.95, lambda d: True, 700)
VALVES = choose(8, 0.52, lambda d: rest(d, 0.52, PISTONS), 1400)
FANS = choose(4, 0.90, lambda d: rest(d, 0.66, PISTONS) and rest(d, 0.56, VALVES), 2100)
PLUGS = choose(9, 0.55, lambda d: rest(d, 0.34, PORTS) and rest(d, 0.30, PISTONS), 2600)
TRAINS = choose(6, 0.80, lambda d: rest(d, 0.42, PISTONS, PLUGS), 3100)
PORT = 0.17


def build(w):
    for i, d in enumerate(PISTONS):
        piston(w, d, line(d, i * 1.4))
    for i, d in enumerate(VALVES):
        valve(w, d, line(d, i * 1.9), 34 * (i % 2))
    for i, d in enumerate(FANS):
        fan(w, d, line(d, i * 2.0))
    for i, d in enumerate(PLUGS):
        plug(w, d, (RUBY, JADE)[i % 2])
    for i, d in enumerate(TRAINS):                             # two wheels in mesh, the small one turning the large
        go = line(d, i * 1.2)
        axis = W.unit(d + 0.35 * np.cross(d, go))
        go = W.unit(go - axis * float(go @ axis))
        c = d * (850 + 30 * (i % 2))
        u, v = W.tangent_pair(axis)
        a = math.atan2(float(go @ v), float(go @ u))
        gear(w, c - go * 66, axis, 122, 16, (GOLD, RUBY)[i % 2], a)
        gear(w, c + go * 146, axis, 74, 10, (JADE, GOLD)[i % 2], a + math.pi + math.pi / 10)
    w.part = "port"
    for k, d in enumerate(PORTS):
        for h, s, t in ((26, 40, GOLD), (72, 24, W.BLUE)):
            w.ring(d * (WALL - h), d, WALL * math.sin(PORT) - 6, s, 34, 26, t, fill=0.95)
    w.part = "belt"                                            # one ribbed belt that runs right round the works
    n = 150
    path = [W.unit(_x * math.cos(t) + _y * math.sin(t) + AXIS * 0.30 * math.sin(3 * t)) for t in np.linspace(0, math.tau, n + 1)[:-1]]
    keep = [all(angle(d, p) > PORT + 0.08 for p in PORTS) and all(angle(d, p) > 0.10 for p in PLUGS) for d in path]
    for i, d in enumerate(path):
        if keep[i]:
            go = W.unit(path[(i + 1) % n] - path[i - 1])
            w.plate(d * (WALL - 44), d, go, (76, 13, 44), GOLD if i % 2 else RUBY)
    w.part = "block"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 124)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if all(angle(d, p) > PORT + 0.045 for p in PORTS):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, PISTONS) and rest(d, 0.30, VALVES, FANS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if rest(x, PORT + 0.12, PORTS) and rest(x, 0.14, PLUGS, path)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(PISTONS[0], 0.3, 780, 560, 700, 0),
    "piston": front(PISTONS[1], 1.6, 740, 440, 700, 0),
    "valve": front(VALVES[7], 3.8, 740, 420, 640, 0),
    "fan": front(FANS[0], 0.0, 710, 420, 670, 0),
    "gears": eye(TRAINS[0] * 520, TRAINS[0] * 850, line(TRAINS[0], 1.0), 90),
    "plug": front(max(PLUGS, key=lambda d: min(angle(d, x) for x in PISTONS)), 0.4, 700, 420, 860, 0),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Contraption", "cytoplasm": ("Workbench", "clumps"), "sky": "Robots"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "LanternCap", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Firefly", "Charge"), ("WhipSpider", "Space"), ("Isopod", "Charge"), ("Harvestman", "Mass"))]
HIVES = []
