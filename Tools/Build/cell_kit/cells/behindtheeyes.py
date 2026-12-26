"""The inside of a giant robot's head, with the crew at their posts."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "behindtheeyes"
SEED = 421
NAME = "Behind the Eyes"
DESCRIPTION = "The inside of a giant robot's head, with the crew at their posts. The two round windows are its eyes and the bars below them are its mouth. Every lever moves something a mile away. They have been driving it for years, very carefully, and nobody has liked to ask where it is going."
ORIGIN = {
    "maker": "bolted together by a crew too small to be noticed any other way",
    "today": "a creature is steered by its crystal; this one is steered by committee",
    "needs": "a giant that turns to look at whatever its crew has seen",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


M = at(0.0, 0.0)                                                # straight ahead
SIDE = np.cross(AXIS, M)
EYES = [W.unit(M + SIDE * e * 0.54 + AXIS * 0.20) for e in (-1, 1)]


def crew(w, d, face, i):
    """One of the crew, in a seat that turns, with headphones on."""
    side = np.cross(d, face)
    c = d * (FLOOR + 146)
    R = 50
    look = [W.unit(face + side * e * 0.42 + d * 0.12) for e in (-1, 1)]
    w.part = "crew"
    for o in W.fibonacci(52):
        if all(angle(o, e) > 0.42 for e in look):
            w.plate(c + o * R, o, W.unit(np.cross(o, d) + 1e-6), (20, 10, 20), JADE)
    w.part = "eye"
    for e in look:
        w.ring(c + e * (R + 4), e, 14, 12, 9, 8, GOLD, fill=0.94)
    w.part = "headphones"
    w.rod([c + (side * math.cos(a) + d * math.sin(a)) * (R + 16) for a in np.linspace(0, math.pi, 12)], 18, 12, 20, RUBY, normal=face, fill=0.95)
    for e in (-1, 1):
        w.ring(c + side * e * (R + 14), side, 17, 22, 11, 8, RUBY, fill=0.94)
        w.rod([c + side * e * 40 - d * 34 + face * 26, c + side * e * 52 - d * 40 + face * 92], 17, 17, 28, JADE, normal=d, fill=0.95)
    w.part = "seat"
    for x in (-1, 0, 1):
        w.plate(d * (FLOOR + 82) + side * x * 38 - face * 6, d, face, (34, 15, 96), RUBY)
        for y in range(3):
            w.plate(d * (FLOOR + 104 + 40 * y) + side * x * 36 - face * 72, face, d, (32, 13, 37), RUBY)
    w.rod([d * (FLOOR + 6), d * (FLOOR + 72)], 30, 30, 32, RUBY, normal=face)


def desk(w, d, face, i):
    """A curved desk of buttons in front of a seat."""
    side = np.cross(d, face)
    c = d * (FLOOR + 74) + face * 128
    w.part = "desk"
    for k in range(-3, 4):
        a = 0.26 * k
        q = d * (FLOOR + 74) + face * 158 * math.cos(a) + side * 158 * math.sin(a)
        o = face * math.cos(a) + side * math.sin(a)
        g = np.cross(d, o)
        w.plate(q, W.unit(d - 0.55 * o), g, (74, 13, 40), RUBY)
        w.plate(q + o * 24 - d * 40, o, d, (38, 12, 58), RUBY)
        w.part = "knob"
        for z in (-20, 6):
            w.add(q + W.unit(d - 0.55 * o) * 14 + W.unit(o + 0.55 * d) * z, W.frame(d, o), (13, 13, 13), (GOLD, JADE)[(k + (z > 0)) % 2])
        w.part = "desk"


def lever(w, d, face, i):
    """A lever as tall as a tower, in its slot."""
    side = np.cross(d, face)
    f = d * (FLOOR + 6)
    w.part = "lever"
    for e in (-1, 1):
        w.rod([f + side * e * 30 + (face * math.cos(a) + d * math.sin(a)) * 92 for a in np.linspace(0.05, math.pi - 0.05, 10)], 26, 15, 34, RUBY, normal=lambda p: W.unit(p - f), fill=0.95)
    lean = W.unit(d + face * (0.75, -0.6, 0.15)[i % 3])
    w.rod([f + lean * 10, f + lean * 236], 21, 21, 42, JADE, normal=side, fill=0.95)
    for o in W.fibonacci(18):
        w.plate(f + lean * 264 + o * 32, o, W.unit(np.cross(o, d) + 1e-6), (25, 11, 25), GOLD)


def dial(w, d, i):
    """A dial on the wall. The needle is in the wrong part of it."""
    up = W.unit(AXIS - d * float(AXIS @ d))
    s = np.cross(up, d)
    c = d * (WALL - 24)
    R = 96 + 22 * (i % 2)
    w.part = "dial"
    w.ring(c, d, R, 40, 18, 22, (JADE, RUBY)[i % 2], fill=0.95)
    for k in range(9):
        a = math.pi * (-0.15 + 1.3 * k / 8)
        o = s * math.cos(a) + up * math.sin(a)
        w.add(c + o * (R - 32), W.frame(o, d), (12, 10, 26), GOLD if k > 1 else RUBY)
    a = math.pi * (0.1 + 0.27 * (i * 5 % 4))
    o = s * math.cos(a) + up * math.sin(a)
    w.part = "needle"
    w.rod([c - o * 22 - d * 14, c + o * (R - 26) - d * 14], 16, 10, 36, GOLD, normal=d, fill=0.95)


def valve(w, d, i):
    """A glass valve with a glow in it. The glow is a danger prism."""
    H = 190 + 40 * (i % 2)
    foot = d * (FLOOR + 6)
    w.part = "valve"
    turned(w, foot, d, [(0, 66), (34, 66)], lambda t, g: RUBY, course=40, pane=40)
    turned(w, foot + d * 42, d, [(0, 52), (60, 72), (H * 0.62, 70), (H * 0.9, 34), (H, 6)], lambda t, g: JADE, course=44, pane=50, skip=lambda p: angle(W.unit(p - foot - d * (42 + H * 0.4)), line(d, i)) < 0.55)
    w.part = "glow"
    w.rod([foot + d * 66, foot + d * (H * 0.72)], 17, 17, 36, GOLD, W.DANGER, normal=line(d, 0.4), fill=0.9)


def gear(w, c, axis, R, teeth, team, turn=0.0):
    u, v = W.tangent_pair(axis)
    w.part = "gear"
    w.ring(c, axis, R - 18, 32, 26, max(10, int(R / 9)), team, fill=0.95)
    w.ring(c, axis, 22, 34, 18, 7, team, fill=0.94)
    for k in range(teeth):
        a = math.tau * k / teeth + turn
        o = u * math.cos(a) + v * math.sin(a)
        w.add(c + o * (R + 8), W.frame(o, axis), (24, 28, 22), team)
    for k in range(5):
        a = math.tau * k / 5 + turn
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([c + o * 34, c + o * (R - 34)], 18, 18, 40, team, normal=axis, fill=0.95)


def cable(w, a, b, sag, team):
    """A fat cable from the wall to the floor, with room to fly under it."""
    w.part = "cable"
    ts = np.linspace(0, 1, 40)
    s = W.unit(np.cross(a, b))
    pts = [W.unit(a * (1 - t) + b * t + s * 0.12 * math.sin(3 * math.pi * t)) * ((WALL - 26) * (1 - t) ** 1.5 + (FLOOR + 14) * (1 - (1 - t) ** 1.5) + sag * math.sin(math.pi * t)) for t in ts]
    w.rod(pts, 32, 32, 44, team, normal=lambda p: W.unit(p), fill=0.94)
    for q, n in ((pts[0], -W.unit(pts[0])), (pts[-1], W.unit(pts[-1]))):
        w.ring(q, n, 40, 24, 13, 10, GOLD, fill=0.94)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def grille(d, more=0.0):
    z = float(d @ M)
    if z < 0.3:
        return False
    x, y = float(d @ SIDE) / z, float(d @ AXIS) / z
    return abs(x) < 0.66 + more and -0.66 - more < y < -0.40 + more


def cut(d, more=0.0):
    return any(angle(d, e) < 0.36 + more for e in EYES) or grille(d, more)


CREW = [W.unit(M * 0.86 + SIDE * x + AXIS * y) for x, y in ((0.0, 0.52), (-0.80, 0.30), (0.80, 0.30))] + choose(4, 0.95, lambda d: float(d @ M) < 0.25, 500)
FACES = [W.unit(M - d * float(M @ d)) for d in CREW]
FACES[3] = line(CREW[3], 1.9)                                  # one of them has heard you come in
DESKS = [W.unit(d * FLOOR + f * 150) for d, f in zip(CREW, FACES)]
LEVERS = choose(7, 0.62, lambda d: rest(d, 0.46, CREW, DESKS), 1500)
VALVES = choose(6, 0.5, lambda d: rest(d, 0.40, CREW, DESKS, LEVERS), 2300)
DIALS = choose(12, 0.50, lambda d: rest(d, 0.60, EYES) and not grille(d, 0.16) and abs(float(d @ AXIS)) < 0.90, 1900)
TRAINS = choose(4, 1.1, lambda d: rest(d, 0.27, DIALS) and rest(d, 0.66, EYES) and not grille(d, 0.25), 2700)
PLUGS = choose(4, 1.2, lambda d: rest(d, 0.22, DIALS, TRAINS) and rest(d, 0.42, EYES) and not grille(d, 0.12), 3100)


def build(w):
    for i, (d, f) in enumerate(zip(CREW, FACES)):
        crew(w, d, f, i)
        desk(w, d, f, i)
    for i, d in enumerate(LEVERS):
        lever(w, d, line(d, i * 1.4), i)
    for i, d in enumerate(VALVES):
        valve(w, d, i)
    for i, d in enumerate(DIALS):
        dial(w, d, i)
    for i, d in enumerate(TRAINS):                             # three wheels in mesh, standing off the wall
        u, v = W.tangent_pair(d)
        c = d * (WALL - 120)
        gear(w, c, d, 104, 14, GOLD)
        gear(w, c + (u * math.cos(i) + v * math.sin(i)) * 190, d, 64, 9, JADE, 0.2)
        gear(w, c - (u * math.cos(i + 0.9) + v * math.sin(i + 0.9)) * 172, d, 46, 7, RUBY, 0.3)
    for i, d in enumerate(PLUGS):
        q = min(W.fibonacci(200), key=lambda x: abs(angle(x, d) - 0.75) + (0 if rest(x, 0.27, CREW, DESKS, LEVERS, VALVES) else 2) + 0.05 * abs(math.sin(i + float(x @ AXIS))))
        cable(w, d, q, 40, RUBY)
    w.part = "lens"
    for e in EYES:
        u, v = W.tangent_pair(e)
        for r, team, wide in ((0.39, JADE, 58), (0.45, GOLD, 40)):
            w.rod([W.unit(e + (u * math.cos(a) + v * math.sin(a)) * math.tan(r)) * (WALL - 22) for a in np.linspace(0, math.tau, 41)[:-1]], wide, 46, 64, team, normal=lambda p: p, closed=True, fill=0.95)
        for k in range(8):                                     # the leaves of the iris, drawn half back
            a = math.tau * k / 8
            p = lambda r, b: W.unit(e + (u * math.cos(b) + v * math.sin(b)) * math.tan(r)) * (WALL + 4)
            w.rod([p(0.36, a), p(0.23, a + 0.62)], 34, 13, 60, RUBY, normal=e, taper=lambda t: 1 - 0.6 * t, fill=0.94)
    w.part = "grille"
    for x in np.linspace(-0.60, 0.60, 9):
        w.rod([W.unit(M + SIDE * x + AXIS * y) * (WALL - 16) for y in np.linspace(-0.68, -0.38, 6)], 30, 40, 60, GOLD, normal=lambda p: p, fill=0.95)
    for y in (-0.70, -0.36):
        w.rod([W.unit(M + SIDE * x + AXIS * y) * (WALL - 18) for x in np.linspace(-0.72, 0.72, 20)], 44, 44, 64, JADE, normal=lambda p: p, fill=0.95)
    w.part = "plate"
    rows = 24
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 13, math.tau * math.cos(la) * WALL / n * 0.96), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.30, CREW, DESKS, LEVERS, VALVES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.12) and rest(x, 0.2, DIALS, PLUGS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "eye", "needle", "glow")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


def look(p, q, fov=84):
    return eye(p, q, AXIS, fov)


SHOTS = {
    "whole": look(-M * 130 + AXIS * 800 + SIDE * 150, M * 1000 + AXIS * 30, 92),
    "crew": front(CREW[3], 1.57, 690, 330, 580, 0),
    "eye": look(AXIS * 640 + M * 330 - SIDE * 100, EYES[0] * 1000),
    "levers": front(LEVERS[1], 3.0, 720, 420, 620, 0),
    "valve": front(VALVES[1], 3.7, 720, 420, 620, 0),
    "gears": front(TRAINS[0], 1.57, 700, 420, 1000, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Splinter", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Panda", "element": "Mass", "count": 4},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Lemur", "element": "Charge", "count": 3},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Skunk", "element": "Mass", "count": 3},
]
HIVES = []
