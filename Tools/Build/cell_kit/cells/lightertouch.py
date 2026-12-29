"""A temple with a treasure in it, a few seconds after somebody took the treasure."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, line, turned

KEY = "lightertouch"
SEED = 491
NAME = "A Lighter Touch"
DESCRIPTION = "A temple with a treasure in it, a few seconds after somebody took the treasure. They left a bag of sand on the stand, which was very nearly the right weight. The stone is rolling, the blades are swinging and the door is coming down. There is a hat under the door. They came back for it, and they did have time."
ORIGIN = {
    "maker": "built by people who expected company, and thought about it for years",
    "today": "a danger prism waits to be touched; these were waiting for something to be lifted",
    "needs": "a trap: something that begins to move only when a pilot takes what it was guarding",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 0.99, 0.16]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
DOOR = at(-0.30, 0.0)
ROAD = 690.0


def road(t):
    """The groove the stone runs in, from a hole near the roof down to the door."""
    la = 0.92 - 1.16 * t
    d = at(la, 0.95 + 8.3 * t)
    e = at(0.92 - 1.16 * (t + 0.002), 0.95 + 8.3 * (t + 0.002))
    go = W.unit(e - d)
    return d * ROAD, go, d, np.cross(d, go)


def stone(w, t):
    """The stone. It is hollow, and there is a way in on the side away from where it is going."""
    c, go, d, s = road(t)
    c = c + d * 132
    R = 124
    w.part = "stone"
    a = W.unit(d + s * 0.5)
    u, v = W.tangent_pair(a)
    rows = 10
    for j in range(rows):
        la = -math.pi / 2 + math.pi * (j + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * R / 42)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (j % 2)) / n
            o = a * math.sin(la) + (u * math.cos(f) + v * math.sin(f)) * math.cos(la)
            if angle(o, -go) > 0.60:
                w.plate(c + o * (R + 7 * ((j * 3 + b) % 3)), o, W.unit(np.cross(a, o)), (math.pi * R / rows * 0.93, 18, math.tau * math.cos(la) * R / n * 0.93), GOLD)
    w.ring(c - go * R * 0.86, go, 74, 24, 18, 14, RUBY, fill=0.94)
    w.part = "dust"
    for k in range(9):
        q, g, e, x = road(t - 0.022 - 0.006 * k)
        w.ring(q + e * (36 + 11 * k) + x * 74 * math.sin(2.4 * k), W.unit(g + e * 0.4), 15 + 3 * (k % 4), 12, 9, 7, JADE, fill=0.92)


def track(w):
    n = 150
    for k in range(n):
        t = (k + 0.5) / n
        c, go, d, s = road(t)
        L = np.linalg.norm(road(t + 0.5 / n)[0] - road(t - 0.5 / n)[0])
        w.part = "track"
        for z in (-1, 0, 1):
            if (k * 7 + z * 5) % 19:
                w.plate(c + s * z * 62 + d * 18 * abs(z), W.unit(d - s * z * 0.34), go, (58, 13, L * 0.93), W.BLUE)
        w.part = "kerb"
        for z in (-1, 1):
            w.add(c + s * z * 106 + d * 40, W.frame(go, d), (22, 40, L * 0.90), JADE if (k // 3) % 2 else RUBY)
        if k % 9 == 4 and np.linalg.norm(c) > 500:             # and what holds it up
            w.part = "post"
            q = c - d * 26
            w.rod([d * (FLOOR + 8), q], 34, 34, 46, JADE, normal=go, fill=0.94)


def stand(w, d):
    """The stand, the bag of sand, and four steps up to it."""
    w.part = "step"
    for k in range(3):
        r = 168 - 42 * k
        w.ring(d * (FLOOR + 14 + 26 * k), d, r, 42, 26, int(r / 7), GOLD if k % 2 else RUBY, face="axis", fill=0.95)
    w.part = "stand"
    turned(w, d * (FLOOR + 86), d, [(0, 40), (20, 30), (90, 30), (112, 50)], lambda t, g: GOLD, course=28, pane=34)
    w.part = "bag"
    turned(w, d * (FLOOR + 204), d, [(0, 20), (14, 40), (46, 42), (74, 22), (84, 12), (104, 24)], lambda t, g: JADE, course=22, pane=26, thick=8)


def idol(w, c, d, f, S):
    """The treasure, on its way out under somebody's arm; here it is on the floor, where it was put down to get the hat."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: c + (f * x + d * y + s * z) * S
    w.part = "idol"
    turned(w, p(0, 0), d, [(0, 60 * S), (26 * S, 66 * S), (70 * S, 40 * S), (120 * S, 58 * S), (150 * S, 52 * S)], lambda t, g: GOLD, course=30, pane=32)
    turned(w, p(0, 156), d, [(0, 46 * S), (50 * S, 62 * S), (96 * S, 50 * S), (116 * S, 16)], lambda t, g: GOLD, course=26, pane=30, skip=lambda q: angle(W.unit(q - p(0, 206)), f) < 0.45)
    w.part = "face"
    for e in (-1, 1):
        w.ring(p(62, 226, 24 * e), W.unit(f + s * e * 0.3), 14 * S, 14, 10, 8, RUBY, fill=0.94)
        w.rod([p(30, 118, 52 * e), p(60, 80, 34 * e), p(58, 62, 6 * e)], 20 * S, 17 * S, 24, RUBY, normal=d, fill=0.93)
    w.rod([p(66, 186, -26), p(74, 180, 0), p(66, 186, 26)], 13, 11, 20, RUBY, normal=d, fill=0.92)
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        w.rod([p(0, 226 + 66 * math.sin(a), 66 * math.cos(a)), p(0, 226 + 112 * math.sin(a), 112 * math.cos(a))], 26, 13, 32, RUBY if k % 2 else GOLD, normal=f, fill=0.94)


def blade(w, d, a, lean):
    """An axe on a long arm, swinging across the road. Its edge is the danger."""
    go = W.unit(-d * math.cos(lean) + a * math.sin(lean))
    n = np.cross(d, a)
    s = np.cross(n, go)
    top = d * 1060
    w.part = "arm"
    w.ring(top, n, 36, 40, 17, 11, JADE, fill=0.95)
    w.rod([top + go * 44, top + go * 260], 24, 20, 43, JADE, normal=n, fill=0.94)
    w.part = "blade"
    c = top + go * 250
    for k in range(3):
        r = 40 + 38 * k
        w.rod([c + go * r * math.cos(x) + s * r * math.sin(x) * 1.5 for x in np.linspace(-1.1 + 0.1 * k, 1.1 - 0.1 * k, 10)], 34, 15, 38, RUBY, normal=n, fill=0.95)
    w.part = "edge"
    r = 150
    w.rod([c + go * r * math.cos(x) + s * r * math.sin(x) * 1.42 for x in np.linspace(-0.92, 0.92, 13)], 19, 12, 34, GOLD, W.DANGER, normal=n, fill=0.93)


def mouths(w, m):
    """A row of stone faces in the wall. Darts come out of them."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    for k in (-1, 0, 1):
        q = W.unit(m + s * 0.25 * k)
        x = W.unit(np.cross(up, q))
        c = q * (WALL - 30)
        w.part = "face"
        for r in (106, 72):
            w.ring(c, q, r, 32, 26 if r > 100 else 16, int(r / 5.5), JADE if k else RUBY, face="axis", fill=0.95)
        for e in (-1, 1):
            w.rod([c - q * 34 + up * 40 + x * e * 18, c - q * 34 + up * 56 + x * e * 66], 22, 18, 26, GOLD, normal=q, fill=0.94)
        w.ring(c - q * 24 - up * 14, q, 34, 40, 14, 10, GOLD, fill=0.94)
        w.part = "dart"
        for j in range(2 + (k == 0)):
            y = 960 - 130 * j - 40 * (k + 1)
            w.rod([q * y - up * 12, q * (y - 74) - up * 12], 13, 13, 37, RUBY, W.DANGER, normal=up, fill=0.95)


def snakes(w, d):
    """Of course there are snakes."""
    w.part = "pit"
    w.ring(d * (FLOOR + 20), d, 176, 34, 30, 28, JADE, face="axis", fill=0.95)
    for k in range(6):
        a = line(d, 1.05 * k)
        b = np.cross(d, a)
        o = d * (FLOOR + 26) + a * (52 + 26 * (k % 2))
        w.part = "snake"
        pts = [o + (a * math.cos(x) + b * math.sin(x)) * (34 - 2.4 * x) + d * 9 * x for x in np.linspace(0, 7.4, 22)]
        pts += [pts[-1] + d * 40 * t + a * 34 * t * t for t in np.linspace(0.25, 1.5, 6)]
        w.rod(pts, 21, 19, 24, (RUBY, GOLD, JADE)[k % 3], normal=d, taper=lambda t: 0.5 + 0.6 * min(1, 2.2 * t), fill=0.93)
        w.add(pts[-1] + a * 20, W.frame(a, d), (30, 17, 34), (RUBY, GOLD, JADE)[k % 3])


def torch(w, d, i):
    n = -d
    up = W.unit(AXIS - d * float(AXIS @ d))
    c = d * (WALL - 52)
    w.part = "torch"
    w.rod([c - up * 74, c + n * 20 + up * 14], 26, 24, 34, JADE, normal=n, fill=0.94)
    w.ring(c + n * 24 + up * 26, up, 28, 22, 13, 9, RUBY, fill=0.95)
    for k in range(3):
        w.ring(c + n * 24 + up * (52 + 28 * k), up, 25 - 7 * k, 20, 11, 8 - k, GOLD, fill=0.92)


def hat(w, c, d, f):
    w.part = "hat"
    for r in (92, 60):
        w.ring(c + d * 7 * (r > 80), d, r, 30, 12, int(r / 5), RUBY, face="axis", fill=0.95)
    turned(w, c + d * 12, d, [(0, 46), (52, 42), (62, 14)], lambda t, g: GOLD if t < 0.25 else RUBY, course=24, pane=28, thick=9)


STAND = at(0.95, 2.6)
STONE = 0.66
SNAKES = at(-0.95, 2.2)
FACES = [at(0.16, 2.35), at(-0.35, 4.6)]
HOLE = W.unit(road(0.0)[0])
BLADES = [0.24, 0.44, 0.86]
TORCHES = [at(la, lo) for la, lo in ((0.42, 0.75), (0.42, 5.55), (0.5, 3.4), (-0.72, 0.9), (-0.72, 5.4), (-0.6, 3.3))]
_dup = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
_ds = np.cross(_dup, DOOR)


def cut(d, more=0.0):
    """The door, which is still half open, and the hole the stone came out of."""
    z = float(d @ DOOR)
    if z > 0.4:
        x, y = float(d @ _ds) / z, float(d @ _dup) / z
        if abs(x) < 0.34 + more and -0.30 - more < y < 0.02 + more:
            return True
    return angle(d, HOLE) < 0.20 + more


def build(w):
    track(w)
    stone(w, STONE)
    stand(w, STAND)
    for t, lean in zip(BLADES, (0.5, -0.35, 0.2)):
        c, go, d, s = road(t)
        blade(w, d, s, lean)
    for m in FACES:
        mouths(w, m)
    snakes(w, SNAKES)
    for i, d in enumerate(TORCHES):
        torch(w, d, i)
    w.part = "door"                                            # a slab as thick as a house, coming down in its groove
    for x in range(-4, 5):
        for y in range(6):
            w.plate(W.unit(DOOR + _ds * x * 0.078 + _dup * (0.075 + 0.078 * y)) * (WALL - 34), DOOR, _dup, (82, 40, 82), RUBY if (x + y) % 2 else GOLD)
    for e in (-1, 1):
        w.rod([W.unit(DOOR + _ds * e * 0.40 + _dup * y) * (WALL - 34) for y in np.linspace(-0.36, 0.56, 17)], 62, 58, 62, JADE, normal=DOOR, fill=0.95)
    sill = W.unit(DOOR - _dup * 0.27)
    w.rod([W.unit(DOOR + _ds * x - _dup * 0.35) * (WALL - 40) for x in np.linspace(-0.36, 0.36, 12)], 60, 58, 62, JADE, normal=DOOR, fill=0.95)
    hat(w, sill * (WALL - 60) + _ds * 60, _dup, -DOOR)
    idol(w, DOOR * (FLOOR + 6), DOOR, W.unit(-_dup), 1.05)
    w.part = "mouth"
    u, v = W.tangent_pair(HOLE)
    w.rod([W.unit(HOLE + (u * math.cos(x) + v * math.sin(x)) * math.tan(0.24)) * (WALL - 20) for x in np.linspace(0, math.tau, 25)[:-1]], 58, 50, 62, GOLD, normal=lambda q: q, closed=True, fill=0.94)
    w.part = "block"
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
    clear = [d for d in W.fibonacci(300) if rest(d, 0.50, [STAND, SNAKES]) and rest(d, 0.34, [DOOR])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.42, FACES, [DOOR])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "edge", "dart", "bag", "hat")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_c, _g, _d, _s = road(STONE)
_b = road(BLADES[1])
SHOTS = {
    "whole": eye(_c + _g * 560 + _d * 330, _c - _g * 160 + _d * 60, _d, 98),
    "stone": eye(_c + _g * 420 + _d * 96, _c + _d * 130, _d, 90),
    "blade": eye(_b[0] - _b[1] * 400 + _b[2] * 170, _b[0] + _b[2] * 130, _b[2], 90),
    "door": eye(DOOR * 600 - _dup * 330 + _ds * 330, DOOR * 1080 - _dup * 60, _dup, 92),
    "stand": front(STAND, 0.8, 620, 420, 600, 0),
    "snakes": front(SNAKES, 0.8, 760, 330, 500, 0),
}
PARTS = {"nucleus": "Treasurechest", "cytoplasm": ("Lockandkey", "clumps"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Waxwing", "element": "Mass", "count": 4},
    {"species": "Scarab", "element": "Time", "count": 2},
    {"species": "Cobra", "element": "Charge", "count": 2},
    {"species": "Trapdoor", "element": "Space", "count": 4},
    {"species": "Macaw", "element": "Mass", "count": 3},
]
HIVES = []
