"""Inside a vending machine on a station platform, after the last train."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "exactchange"
SEED = 479
NAME = "Exact Change"
DESCRIPTION = "Inside a vending machine on a station platform, after the last train. Most of the spirals are empty and you can fly straight down them. One bag of crisps has come all the way to the end and stopped there, leaning on the glass, and somebody has put an arm up through the flap to talk to it. Neither of them is going to let go first."
ORIGIN = {
    "maker": "filled on Tuesdays, emptied by Thursday, and hit on the side at the weekend",
    "today": "a coil in the game is a trail; this one turns, and what it holds moves along by one",
    "needs": "a long screw that carries a pilot forward for as long as it is turning",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.02, 0.99, -0.12]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
COIL, PITCH, ROAD = 100.0, 104.0, 742.0


def lane(la, lo, x):
    """A spot `x` along the shelf that starts at (la, lo): the point, along, out, across."""
    lon = lo + x / (ROAD * math.cos(la))
    d = at(la, lon)
    go = W.unit(np.cross(AXIS, d))
    return d * ROAD, go, d, np.cross(d, go)


def coil(w, la, lo, long, tone):
    """The spiral. It is wide enough to fly down where the stock has gone."""
    w.part = "coil"
    turns = long / PITCH
    pts = []
    for t in np.linspace(0, 1, int(turns * 22)):
        c, go, d, s = lane(la, lo, t * long)
        f = math.tau * turns * t
        pts.append(c + (d * math.cos(f) + s * math.sin(f)) * COIL)
    w.rod(pts, 17, 17, 33, tone, normal=lambda q: q, fill=0.93)


def can(w, c, go, d, s, tone, i):
    w.part = "can"
    for k in range(3):
        w.ring(c + d * (k - 1) * 34, d, 36, 31, 11, 9, GOLD if k == 1 and tone != GOLD else RUBY if k == 1 else tone, fill=0.94)
    w.ring(c + d * 54, d, 22, 24, 9, 7, tone, face="axis", fill=0.94)


def crisps(w, c, go, d, s, tone, i, S=1.0):
    """A bag, mostly air."""
    w.part = "crisps"
    for x in range(3):
        for y in range(4):
            for e in (-1, 1):
                b = 1 - ((x - 1) / 2.0) ** 2 - ((y - 1.5) / 2.6) ** 2
                w.plate(c + (s * (x - 1) * 40 + d * (y - 1.5) * 38 + go * e * (8 + 20 * b)) * S, W.unit(go * e + s * (x - 1) * 0.3 + d * (y - 1.5) * 0.18), d, (37 * S, 9, 35 * S), RUBY if y in (1, 2) and tone != RUBY and x == 1 else tone)
    for e in (-1, 1):
        w.rod([c + (d * e * 86 - s * 58) * S, c + (d * e * 86 + s * 58) * S], 17 * S, 9, 23 * S, GOLD if tone != GOLD else JADE, normal=go, fill=0.92)


def bar(w, c, go, d, s, tone, i):
    """A chocolate bar with the end torn off."""
    w.part = "bar"
    box(w, c - d * 18, d, s, go, (112, 62, 34), tone, cut=((0, 1),))
    for x in (-1, 1):
        for y in (0, 1):
            w.add(c + d * (48 + 26 * y) + s * x * 14, W.frame(d, go), (24, 18, 22), GOLD if tone != GOLD else RUBY)


def bottle(w, c, go, d, s, tone, i):
    w.part = "bottle"
    turned(w, c - d * 74, d, [(0, 34), (86, 36), (112, 15), (142, 15)], lambda t, g: GOLD if 0.35 < t < 0.55 and tone != GOLD else tone, course=30, pane=31, thick=9)


def arm(w, m, aim):
    """Somebody's, up through the flap as far as the shoulder."""
    up = W.unit(aim - m * float(aim @ m))
    s = np.cross(up, m)
    a, b, c = m * 1100, m * 930 + up * 130, m * 800 + up * 330
    w.part = "sleeve"
    for p, q, r0, r1 in ((a, b, 104, 88), (b, (b + c) / 2, 86, 74)):
        g = W.unit(q - p)
        for t in np.linspace(0.1, 0.9, max(2, int(np.linalg.norm(q - p) / 46))):
            r = r0 + (r1 - r0) * t
            w.ring(p + (q - p) * t, g, r, 41, 14, int(r / 5), JADE, fill=0.94)
    w.part = "arm"
    g = W.unit(c - b)
    q = (b + c) / 2
    for t in np.linspace(0.0, 1, 4):
        w.ring(q + (c - q) * t + g * 24, g, 56 - 12 * t, 33, 13, 11, GOLD, fill=0.94)
    w.part = "hand"
    n = W.unit(m - g * float(m @ g))
    s = np.cross(g, n)
    h = c + g * 90
    for k in range(4):
        w.rod([h + s * (k - 1.5) * 27 - g * 34, h + s * (k - 1.5) * 27 + g * 34], 24, 30, 34, GOLD, normal=n, fill=0.95)
        z = h + s * (k - 1.5) * 29
        w.rod([z + g * 42, z + g * (104 + 10 * (k in (1, 2))) + s * (k - 1.5) * 9, z + g * (140 + 14 * (k in (1, 2))) - n * 26 + s * (k - 1.5) * 12], 22, 23, 32, GOLD, normal=n, fill=0.94)
    w.rod([h - g * 22 + s * 62, h + g * 22 + s * 94, h + g * 62 + s * 96], 25, 25, 32, GOLD, normal=n, fill=0.94)


def keypad(w, m):
    """Letters and numbers. The seven does not work."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    p = lambda x, y, r: W.unit(m * WALL + s * x + up * y) * r
    w.part = "key"
    for y in range(4):
        for x in range(3):
            q = p((x - 1) * 104, 110 - y * 104, WALL - 40)
            w.ring(q, m, 34, 34, 28, 10, RUBY if (x, y) != (0, 2) else JADE, face="axis", fill=0.95)
    w.part = "panel"
    for e in (-1, 1):
        w.rod([p(e * 184, y, WALL - 20) for y in np.linspace(-270, 390, 13)], 34, 30, 54, GOLD, normal=m, fill=0.95)
        w.rod([p(x, 60 + e * 335, WALL - 20) for x in np.linspace(-160, 160, 7)], 34, 30, 52, GOLD, normal=m, fill=0.95)
    for x in range(-2, 3):
        for y in range(2):
            w.plate(p(x * 60, 250 + 60 * y, WALL - 22), m, up, (54, 12, 54), JADE)
    w.part = "slot"
    w.rod([p(-30, 212, WALL - 44), p(30, 212, WALL - 44)], 16, 30, 58, GOLD, normal=m)


def coin(w, d, i):
    """Change. It is the wrong change."""
    a = W.unit(line(d, 1.7 * i) + d * 0.25 * math.sin(i))
    R = 74 + 14 * (i % 3)
    c = d * (FLOOR + R + 16)
    w.part = "coin"
    w.ring(c, a, R, 24, 26, int(R / 4.6), GOLD if i % 3 else JADE, fill=0.95)
    for r in (R - 26, R - 56):
        if r > 9:
            w.ring(c, a, r, 27, 10, max(5, int(r / 4.4)), GOLD if i % 3 else JADE, face="axis", fill=0.94)


FRONT = 1.6                                                     # the way the glass faces, round the axis
SHELVES = [(a, FRONT + b, c) for a, b, c in (
    (0.62, -1.02, 900), (0.62, 0.72, 900), (0.05, -1.52, 1010), (0.05, 0.14, 1010), (0.05, 1.86, 1010), (-0.50, -1.30, 960), (-0.50, 0.62, 960))]
TONES = (JADE, RUBY, JADE, GOLD, RUBY, JADE, RUBY)
STOCK = (can, bar, crisps, bottle, can, bottle, crisps)
LEFT = (4, 3, 0, 5, 4, 3, 5)                                    # how many are left at the far end of each
FLAP = at(-1.02, FRONT)
PAD = at(0.10, FRONT + 2.75)
COINS = choose(10, 0.42, lambda d: angle(d, FLAP) > 0.5, 900)


GLASS = at(0.12, FRONT)
_gu = W.unit(AXIS - GLASS * float(AXIS @ GLASS))
_gs = np.cross(_gu, GLASS)


def cut(d, more=0.0):
    z = float(d @ GLASS)
    if z > 0.25 and abs(float(d @ _gs)) / z < 0.98 + 1.6 * more and -0.70 - 1.4 * more < float(d @ _gu) / z < 1.02 + 1.6 * more:
        return True
    return angle(d, FLAP) < 0.20 + more


def build(w):
    for k, (la, lo, long) in enumerate(SHELVES):
        coil(w, la, lo, long, TONES[k])
        for j in range(LEFT[k]):
            c, go, d, s = lane(la, lo, long - PITCH * (j + 0.6))
            tone = (GOLD, JADE, GOLD, RUBY, GOLD, RUBY, GOLD)[k]
            STOCK[k](w, c - d * 6, go, d, s, tone, j)
    la, lo, long = SHELVES[2]                                  # the one that stopped
    c, go, d, s = lane(la, lo, long + 74)
    tip = W.unit(d + go * 0.55)
    crisps(w, c + d * 26, W.unit(go - tip * float(go @ tip)), tip, s, GOLD, 0, 1.55)
    arm(w, FLAP, c + d * 26 - FLAP * 800)
    keypad(w, PAD)
    for i, d in enumerate(COINS):
        coin(w, d, i)
    w.part = "shelf"                                           # a wire tray under each row
    for la in (0.62, 0.05, -0.50):
        for x in (-0.12, 0.12):
            ln = [at(la + x, FRONT + b) * (ROAD - 128) for b in np.linspace(-1.75, 2.75, 70)]
            w.rod(ln, 14, 14, 52, W.BLUE, normal=lambda q: q, fill=0.9)
    w.part = "frame"
    ed = [(-1.03, -0.75), (1.03, -0.75), (1.03, 1.07), (-1.03, 1.07), (-1.03, -0.75)]
    for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
        pts = [W.unit(GLASS + _gs * (x0 + (x1 - x0) * t) + _gu * (y0 + (y1 - y0) * t)) * (WALL - 18) for t in np.linspace(0.015, 0.985, 24)]
        w.rod(pts, 46, 40, 62, GOLD, normal=lambda q: q, fill=0.95)
    w.part = "flap"
    w.ring(FLAP * (WALL - 22), FLAP, 262, 50, 40, 28, RUBY, fill=0.95)
    w.part = "lamp"                                            # the tube in the top that flickers
    w.rod([at(1.12, FRONT + x) * 1040 for x in np.linspace(-1.5, 1.5, 30)], 40, 40, 44, JADE, normal=lambda q: q, fill=0.80)
    w.part = "wall"
    rows = 25
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 140)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 6), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.26, COINS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.44, [PAD])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "hand", "slot", "coil")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_c, _g, _d, _s = lane(SHELVES[2][0], SHELVES[2][1], SHELVES[2][2] + 74)
_e = lane(SHELVES[2][0], SHELVES[2][1], -130)
SHOTS = {
    "whole": eye(at(0.12, FRONT) * 1090, at(0.02, FRONT) * 300, AXIS, 100),
    "stuck": eye(_d * 1060 + _s * 200 + _g * 470, _c + _d * 30, AXIS, 88),
    "coil": eye(_e[0], lane(SHELVES[2][0], SHELVES[2][1], 260)[0], _e[2], 96),
    "arm": eye(at(-0.25, FRONT - 0.35) * 1090, FLAP * 560 + _c * 0.40, AXIS, 92),
    "keypad": eye(at(0.45, FRONT + 2.75) * 560, PAD * 1100, AXIS, 88),
    "coins": front(COINS[3], 0.6, 640, 330, 520, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Splinter", "even"), "sky": "Murk"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mantid", "element": "Mass", "count": 2},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "Longhorn", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
    {"species": "Ant", "element": "Mass", "count": 3},
]
HIVES = []
