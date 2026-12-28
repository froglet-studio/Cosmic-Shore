"""The drum of a washing machine between one turn and the next, with the whole wash in the air."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line, tube

KEY = "oddsock"
SEED = 311
NAME = "The Odd Sock"
DESCRIPTION = "The drum of a washing machine, stopped between one turn and the next with the whole wash in the air. Fly up a trouser leg, in at a sleeve and out at the collar, and leave by the round glass door. Every sock in here has its pair but one."
ORIGIN = {
    "maker": "loaded in a hurry on a Sunday night, whites and colours together",
    "today": "nothing in a cell is ever carried round; this one stops with everything still in the air",
    "needs": "a cell whose loose things turn slowly round one axis, all together",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.26, 0.40, 0.88]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def sock(w, c, up, face, team, S=1.0, stripe=None):
    """A sock, open at the top, with its heel and toe in another colour."""
    p = lambda x, y: c + (face * x + up * y) * S
    pts = [p(0, 150), p(0, 60), p(4, -30), p(24, -84), p(74, -112), p(140, -120), p(196, -118)]
    w.part = "sock"
    tube(w, pts, lambda t: S * (50 if t < 0.86 else 38), lambda t: S * (56 if t < 0.86 else 40), np.cross(up, face),
         lambda t, f: (JADE if stripe else GOLD) if t < 0.12 or t > 0.84 or 0.48 < t < 0.60 else stripe if stripe and int(t * 14) % 2 else team)


def shirt(w, c, up, face, team):
    """A T-shirt with nobody in it, open at the hem, the neck and both sleeves."""
    side = np.cross(up, face)
    p = lambda x, y, z=0.0: c + side * x + up * y + face * z
    w.part = "shirt"
    tube(w, [p(0, -170, 26), p(0, -90, -8), p(0, 0, 0), p(0, 96, 6)], lambda t: 124 - 14 * math.sin(math.pi * t), lambda t: 60, side, lambda t, f: W.BLUE if 0.36 < t < 0.54 else team)
    for e in (-1, 1):
        tube(w, [p(e * 122, 86), p(e * 170, 58, 10), p(e * 232, 6, 24)], lambda t: 48 + 6 * t, lambda t: 44, up, lambda t, f: W.BLUE if t > 0.72 else team)
        w.rod([p(e * 112, 124), p(e * 62, 150)], 84, 11, 26, team, normal=up, fill=0.94)
    w.ring(p(0, 156), up, 54, 24, 12, 12, W.BLUE, fill=0.94)


def trousers(w, c, up, face, team):
    """Trousers in the middle of a stride, open at the waist and at both feet."""
    side = np.cross(up, face)
    p = lambda x, y, z=0.0: c + side * x + up * y + face * z
    w.part = "trousers"
    tube(w, [p(0, 190), p(0, 60)], lambda t: 104 + 14 * t, lambda t: 62 + 8 * t, side, lambda t, f: W.BLUE if t < 0.3 else team)
    for e in (-1, 1):
        tube(w, [p(e * 62, 34, e * 8), p(e * 72, -60, e * 60), p(e * 80, -150, e * 62), p(e * 86, -250, e * 6)], lambda t: 56 - 6 * t, lambda t: 56 - 6 * t, side,
             lambda t, f: W.BLUE if t > 0.86 else team)


def towel(w, c, along, over, f, team):
    """A striped towel caught by the turn, rolling over like a wave."""
    side = np.cross(along, over)
    w.part = "towel"
    for i in range(11):
        s = (i - 5) * 44
        h = 62 * math.sin(s / 82 + f)
        n = W.unit(over - along * 62 / 82 * math.cos(s / 82 + f))
        for j in range(5):
            w.plate(c + along * s * 0.86 + over * h + side * (j - 2) * 50, n, side, (43, 11, 47), W.BLUE if i in (1, 9) else team)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
DOOR = 0.44
SHIRTS = choose(5, 1.0, lambda d: d @ AXIS < 0.80, 300)
TROUSERS = choose(5, 0.95, lambda d: d @ AXIS < 0.80 and rest(d, 0.60, SHIRTS), 1400)
SOCKS = choose(15, 0.42, lambda d: d @ AXIS < 0.84 and rest(d, 0.46, SHIRTS, TROUSERS), 2100)
TOWELS = choose(6, 0.60, lambda d: d @ AXIS < 0.86 and rest(d, 0.50, SHIRTS, TROUSERS) and rest(d, 0.40, SOCKS), 2900)
ODD = 3
HOLES = [d for d in W.fibonacci(96) if d @ AXIS < 0.80]


def spin(d, lean=0.0):
    """The way round the drum at a direction, which is the way everything was going."""
    go = np.cross(AXIS, d)
    go = W.unit(go) if np.linalg.norm(go) > 0.15 else line(d, 0.0)
    return W.unit(go * math.cos(lean) + np.cross(d, go) * math.sin(lean))


def build(w):
    for i, d in enumerate(SHIRTS):
        a = line(d, i * 1.4)
        shirt(w, d * (760 + 40 * (i % 2)), W.unit(d + 0.35 * np.cross(d, a) * (i % 3 - 1)), a, (JADE, GOLD)[i % 2])
    for i, d in enumerate(TROUSERS):
        a = line(d, i * 1.7)
        trousers(w, d * (800 + 30 * (i % 2)), W.unit(d + 0.3 * np.cross(d, a) * (i % 3 - 1)), a, RUBY)
    for i, d in enumerate(SOCKS):                              # seven pairs, and one
        a = line(d, 6.5 if i == ODD else i * 1.1)
        up = W.unit(d + a * 0.4 * (i % 3 - 1))
        face = W.unit(a - up * float(a @ up))
        sock(w, d * (720 if i == ODD else 680 + 120 * (i % 3)), up, face, GOLD if i == ODD else (JADE, RUBY)[(i - (i > ODD)) // 2 % 2], 1.45 if i == ODD else 0.92, RUBY if i == ODD else None)
    for i, d in enumerate(TOWELS):
        towel(w, d * 880, spin(d, 0.4 * i), d, i * 1.3, (GOLD, JADE)[i % 2])
    w.part = "door"                                            # a round glass door in a fat rubber lip
    c = AXIS * WALL * math.cos(DOOR)
    R = WALL * math.sin(DOOR)
    w.ring(c - AXIS * 30, AXIS, R - 34, 60, 44, 44, GOLD, fill=0.95)
    w.ring(c + AXIS * 14, AXIS, R - 88, 26, 26, 40, W.BLUE, fill=0.94)
    w.part = "paddle"                                          # the three long fins that lift the wash
    for k in range(3):
        for e in (-1, 1):
            pts = [at(la, math.tau * k / 3 + e * 0.028) * (WALL - 52) for la in np.linspace(-1.12, 0.78, 40)]
            w.rod(pts, 40, 92, 56, JADE, normal=lambda p: p, fill=0.95)
    w.part = "hole"
    fins = lambda d: min(abs((math.atan2(float(d @ _y), float(d @ _x)) - math.tau * k / 3 + math.pi) % math.tau - math.pi) for k in range(3)) * math.sqrt(1 - float(d @ AXIS) ** 2)
    holes = [d for d in HOLES if fins(d) > 0.17]
    for d in holes:
        w.ring(d * (WALL - 8), d, 62, 26, 14, 12, W.BLUE, fill=0.94)
    w.part = "drum"
    rows = 40
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 96)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if angle(d, AXIS) > DOOR + 0.045 and all(angle(d, h) > 0.092 for h in holes):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = list(W.fibonacci(90))
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if angle(x, AXIS) > DOOR + 0.2 and all(angle(x, h) > 0.12 for h in holes)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(SHIRTS[4], 2.36, 800, 560, 740, 0),
    "shirt": front(SHIRTS[3], 0.85, 780, 480, 750, 0),
    "trousers": front(TROUSERS[1], 1.83, 790, 500, 770, 0),
    "sock": front(SOCKS[ODD], 4.97, 760, 460, 720, 0),
    "door": eye(AXIS * 480, AXIS * 1110, _x, 96),
    "towel": eye(TOWELS[1] * 560, TOWELS[1] * 880, line(TOWELS[1], 1.0), 90),
}
PARTS = {"nucleus": "Washingline", "cytoplasm": ("Laundry", "funnel"), "sky": "Robots"}
FLORA = [
    {"species": "GhostBells", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Space"), ("Copepod", "Mass"), ("Isopod", "Time"), ("Firefly", "Charge"), ("Copepod", "Time"))]
HIVES = []
