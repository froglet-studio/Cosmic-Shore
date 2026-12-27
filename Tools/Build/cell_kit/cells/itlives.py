"""A laboratory at the top of a tower, at the moment the lightning comes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "itlives"
SEED = 461
NAME = "It Lives"
DESCRIPTION = "A laboratory at the top of a tower, at the moment the lightning comes. There are six jars and something in each that used to be something else. The switch is down. On the table a very large hand has just closed, quite gently, on nothing. It would like to know what a flower is."
ORIGIN = {
    "maker": "put together out of spare parts, at night, by one person who was not asked to",
    "today": "a creature is born from an egg or a seed; this one was sewn, and then woken all at once",
    "needs": "a spark that jumps between two points of a cell and wakes what it passes",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.05, 0.99, -0.10]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def eyeball(w, c, d, s):
    t = np.cross(d, s)
    w.part = "eyeball"
    for o in W.fibonacci(70):
        if angle(o, s) > 0.62:
            w.plate(c + o * 62, o, W.unit(np.cross(o, d) + 1e-6), (28, 9, 28), JADE)
    w.ring(c + s * 56, s, 30, 14, 15, 12, RUBY, face="axis", fill=0.95)
    w.ring(c + s * 60, s, 12, 14, 12, 7, GOLD, fill=0.95)
    for k in range(4):
        w.rod([c - s * 60 + t * 12 * (k - 1.5), c - s * 96 + t * 24 * (k - 1.5) - d * 40], 11, 9, 26, RUBY, normal=d, fill=0.9)


def brain(w, c, d, s):
    t = np.cross(d, s)
    w.part = "brain"
    for e in (-1, 1):                                          # two halves, each a fold wound back and forth
        for j in range(5):
            y = -34 + 24 * j
            r = 70 * math.sqrt(max(0.05, 1 - (y / 74) ** 2))
            w.rod([c + d * y + s * r * 1.12 * math.cos(x) + t * e * (9 + r * 0.72 * abs(math.sin(x))) for x in np.linspace(0.08, math.pi - 0.08, 9)], 19, 15, 25, RUBY if j % 2 else GOLD, normal=d, fill=0.92)
    w.rod([c - d * 46 - s * 20, c - d * 96 - s * 30], 26, 24, 24, GOLD, normal=s, fill=0.92)


def hand(w, c, d, s):
    t = np.cross(d, s)
    w.part = "hand"
    w.rod([c - d * 92, c - d * 50], 52, 34, 22, JADE, normal=s, fill=0.94)
    for k in range(4):
        q = c + t * (k - 1.5) * 27
        w.rod([q - d * 44, q - d * 2], 24, 28, 22, JADE, normal=s, fill=0.94)
        w.rod([q + d * 4 + t * (k - 1.5) * 3, q + d * (58 + 10 * (k in (1, 2))) + t * (k - 1.5) * 13], 20, 20, 24, JADE, normal=s, fill=0.93)
    w.rod([c - d * 30 + t * 54, c + d * 4 + t * 84, c + d * 30 + t * 86], 21, 21, 23, JADE, normal=s, fill=0.94)


def twofish(w, c, d, s):
    """It got two heads and no tail. It has never been sure which way it is going."""
    w.part = "fish"
    hull(w, c, s, d, [(-104, 14, 12, 0), (-70, 38, 28, 0), (0, 50, 34, 0), (70, 38, 28, 0), (104, 14, 12, 0)], GOLD, pane=34, thick=10)
    for e in (-1, 1):
        for g in (-1, 1):
            w.ring(c + s * e * 74 + np.cross(d, s) * g * 31 + d * 14, np.cross(d, s) * g, 11, 10, 8, 7, RUBY, fill=0.94)
    w.rod([c + d * 54 - s * 22, c + d * 92, c + d * 54 + s * 22], 26, 9, 22, RUBY, normal=np.cross(d, s), fill=0.94)


def heart(w, c, d, s):
    t = np.cross(d, s)
    w.part = "heart"
    for j in range(7):
        y = 48 - 21 * j
        r = 58 * math.sqrt(max(0.05, 1 - ((y - 18) / 108) ** 2))
        w.ring(c + d * y, d, max(12, r), 19, 13, max(6, int(r / 4.6)), RUBY, fill=0.93)
    for e, h in ((-1, 58), (1, 40)):
        w.rod([c + d * 52 + t * e * 22, c + d * (70 + h) + t * e * 30, c + d * (76 + h) + t * e * 64], 24, 22, 24, (JADE if e > 0 else GOLD), normal=s, fill=0.93)


def moon(w, c, d, s):
    """Nobody has asked how it got in."""
    w.part = "moon"
    for o in W.fibonacci(96):
        if all(angle(o, x) > 0.36 for x in (W.unit(s + d * 0.4), W.unit(-s + 0.6 * d), W.unit(np.cross(d, s) - 0.4 * d))):
            w.plate(c + o * 74, o, W.unit(np.cross(o, d) + 1e-6), (28, 10, 28), GOLD)
    for x in (W.unit(s + d * 0.4), W.unit(-s + 0.6 * d), W.unit(np.cross(d, s) - 0.4 * d)):
        w.ring(c + x * 72, x, 24, 13, 12, 9, JADE, fill=0.94)


KINDS = (eyeball, brain, hand, twofish, heart, moon)


def jar(w, d, i):
    """A jar with a brass foot and lid. The glass has gaps wide enough to fly in by."""
    foot = d * (FLOOR + 6)
    s = W.unit(-AXIS + d * float(AXIS @ d))
    w.part = "jar brass"
    w.ring(foot + d * 16, d, 138, 40, 26, 24, RUBY, face="axis", fill=0.95)
    w.ring(foot + d * 336, d, 138, 26, 26, 24, RUBY, fill=0.95)
    for r, y in ((104, 356), (62, 366)):
        w.ring(foot + d * y, d, r, 38, 16, int(r / 6), RUBY, face="axis", fill=0.95)
    w.part = "glass"
    for k in range(12):
        if k % 3:
            o = line(d, math.tau * k / 12)
            w.rod([foot + o * 138 + d * 34, foot + o * 138 + d * 318], 50, 8, 71, W.BLUE, normal=o, fill=0.94)
    KINDS[i](w, foot + d * 172, d, s)
    w.part = "bubble"
    for k in range(5):
        w.ring(foot + d * (70 + 52 * k) + line(d, 2.3 * k + i) * 100, d, 11, 8, 7, 6, JADE, fill=0.94)


def monster(w, d, go):
    """On the table, twice as long as anyone should be, and sitting up a little."""
    s = np.cross(d, go)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + go * x + s * z
    bow = lambda x: FLOOR - math.sqrt(FLOOR ** 2 - min(400, abs(x)) ** 2)
    w.part = "table"
    for x in range(-5, 6):
        for z in (-1, 0, 1):
            w.plate(p(x * 58, 92, z * 68), d, go, (64, 16, 55), GOLD)
    for x in (-200, 0, 200):
        for z in (-1, 1):
            w.rod([p(x, 82, z * 74), p(x, 14 - bow(x) * 0.9, z * 74)], 22, 22, 34, GOLD, normal=s, fill=0.92)
    w.part = "monster"
    hull(w, p(20, 158), go, d, [(-120, 40, 64, 0), (-40, 50, 76, 0), (60, 58, 98, 4), (112, 40, 84, 8)], JADE, pane=42, thick=12)
    for z in (-1, 1):
        w.rod([p(-126, 146, 36 * z), p(-220, 160, 42 * z), p(-296, 134, 44 * z)], 50, 46, 38, JADE, normal=d, fill=0.93)
        w.rod([p(-306, 134, 44 * z), p(-314, 190, 44 * z)], 56, 34, 28, RUBY, normal=go, fill=0.93)
    w.rod([p(86, 160, -116), p(0, 148, -138), p(-70, 140, -120)], 44, 42, 36, JADE, normal=d, fill=0.93)
    w.rod([p(86, 172, 116), p(80, 250, 152), p(48, 336, 142)], 44, 42, 36, JADE, normal=s, fill=0.93)
    w.part = "fist"                                            # it is holding the flower somebody left
    for k in range(4):
        w.rod([p(20 + 22 * k, 352, 116), p(20 + 22 * k, 388, 118), p(20 + 22 * k, 390, 152)], 20, 20, 22, JADE, normal=go, fill=0.93)
    w.part = "head"
    h = p(214, 206)
    box(w, h, go, d, s, (112, 92, 100), JADE)
    w.part = "hair"
    for k in range(5):
        w.rod([h + go * 66 + s * (k - 2) * 22 - d * 40, h + go * 70 + s * (k - 2) * 22 + d * 34], 19, 17, 25, RUBY, normal=go, fill=0.93)
    w.part = "face"
    for z in (-1, 1):
        w.ring(h + d * 54 + go * 18 + s * z * 26, d, 14, 11, 9, 8, GOLD, fill=0.94)
        w.rod([h + go * (-46) + s * z * 58, h + go * (-46) + s * z * 96], 20, 20, 19, GOLD, normal=d, fill=0.93)
    w.rod([h + d * 54 - go * 26 - s * 30, h + d * 54 - go * 26 + s * 30], 10, 11, 20, RUBY, normal=d, fill=0.9)
    w.part = "stitch"
    for k in range(7):
        q = p(-70 + 26 * k, 222 + 0.05 * k, 0)
        w.rod([q - s * 22, q + s * 22], 9, 9, 22, RUBY, normal=d, fill=0.9)


def flower(w, d, go):
    s = np.cross(d, go)
    c = d * (FLOOR + 372) + go * 54 + s * 134
    w.part = "flower"
    w.rod([c + d * 30, c + d * 92], 9, 9, 22, JADE, normal=s, fill=0.92)
    w.ring(c + d * 106, s, 9, 12, 9, 6, GOLD, fill=0.94)
    for k in range(7):
        o = d * math.cos(math.tau * k / 7) + go * math.sin(math.tau * k / 7)
        w.rod([c + d * 106 + o * 18, c + d * 106 + o * 44], 17, 9, 24, RUBY, normal=s, fill=0.92)


def coil(w, d):
    """A tower wound with wire, and a ring on top for the lightning to sit on."""
    w.part = "coil"
    for k in range(11):
        w.ring(d * (FLOOR + 20 + 27 * k), d, 62 - 2.4 * k, 22, 13, 14, JADE if k % 2 else GOLD, fill=0.95)
    w.part = "crown"
    for j in range(8):
        f = math.tau * j / 8
        w.ring(d * (FLOOR + 356 + 24 * math.sin(f)), d, 84 + 24 * math.cos(f), 17, 17, 20, RUBY, fill=0.93)
    return d * (FLOOR + 372)


def bolt(w, a, b, seed, dom=GOLD, kind=W.DANGER, out=70.0):
    """Lightning: from a to b, and it does not go straight."""
    mid = np.cross(b - a, W.unit(a + b))
    mid = W.unit(mid)
    up = W.unit(a + b)
    pts = [a + (b - a) * t + (mid * math.sin(9 * k + seed) * 0.6 + up * math.sin(1.0 + 5 * k + seed)) * out * (0 < k < 9) + up * 70 * math.sin(math.pi * t) for k, t in enumerate(np.linspace(0, 1, 10))]
    w.part = "bolt"
    w.rod(pts, 15, 13, 34, dom, kind, normal=up, fill=0.90)


def switch(w, m):
    """The switch on the wall. It is down."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    p = lambda x, y, r: W.unit(m * WALL + s * x + up * y) * r
    w.part = "switch"
    for x in range(-2, 3):
        for y in range(-3, 4):
            w.plate(p(x * 58, y * 62, WALL - 24), m, up, (54, 18, 58), GOLD)
    for x in (-1, 1):
        for y in (-150, 130):
            w.ring(p(x * 64, y, WALL - 54), m, 26, 24, 14, 9, JADE, fill=0.95)
        w.rod([p(x * 64, 0, WALL - 60), p(x * 64, -90, WALL - 190), p(x * 64, -170, WALL - 250)], 30, 18, 36, RUBY, normal=s, fill=0.94)
    w.rod([p(-110, -196, WALL - 268), p(110, -196, WALL - 268)], 36, 36, 40, RUBY, normal=up, fill=0.94)


def bench(w, d):
    """Glassware: a flask over a flame, a pipe that goes round far more than it has to, and a flask at the end."""
    a = line(d, 0.6)
    s = np.cross(d, a)
    foot = d * (FLOOR + 4)
    for e, tone in ((-1, RUBY), (1, JADE)):
        w.part = "flask"
        turned(w, foot + a * e * 118 + d * 40, d, [(0, 40), (24, 70), (70, 76), (112, 46), (138, 22), (188, 22)], lambda t, g, tone=tone: tone, course=30, pane=36, thick=10, skip=lambda q, e=e: float((q - foot) @ s) > 44 and 60 < float((q - foot) @ d) < 146)
    w.part = "pipe"
    pts = [foot - a * 118 + d * (246 + 20 * t) for t in np.linspace(0, 1, 3)]
    pts += [foot - a * (96 - 190 * t) + d * (276 + 40 * math.sin(math.tau * 4 * t)) + s * 40 * (math.cos(math.tau * 4 * t) - 1) for t in np.linspace(0, 1, 60)]
    pts += [foot + a * 118 + d * 246]
    w.rod(pts, 15, 14, 27, GOLD, normal=lambda q: q, fill=0.92)
    w.part = "flame"
    w.ring(foot - a * 118 + d * 14, d, 26, 26, 13, 9, GOLD, fill=0.94)


MONSTER = at(0.10, 1.2)
COILS = [at(0.78, 1.2 + 1.35), at(0.78, 1.2 - 1.35)]
SWITCH = at(0.20, 4.3)
BENCH = at(0.30, 4.3)
JARS = [at(-0.62, 1.2 + math.tau * (k + 0.5) / 6) for k in range(6)]
ROOF = at(1.25, 1.2)
WINDOWS = [at(0.05, 1.2 + 1.05), at(0.05, 1.2 - 1.05), at(-0.1, 2.9 + 2.95)]


def cut(d, more=0.0):
    if angle(d, ROOF) < 0.36 + more:
        return True
    for m in WINDOWS:                                          # tall, with a pointed top
        up = W.unit(AXIS - m * float(AXIS @ m))
        z = float(d @ m)
        if z > 0.5:
            x, y = float(d @ np.cross(up, m)) / z, float(d @ up) / z
            if abs(x) < 0.17 + more - max(0, y - 0.10) * 0.62 and -0.30 - more < y < 0.42 + more:
                return True
    return False


def build(w):
    go = W.unit(np.cross(AXIS, MONSTER))
    monster(w, MONSTER, go)
    flower(w, MONSTER, go)
    tips = [coil(w, d) for d in COILS]
    bolt(w, tips[0], tips[1], 0.4)
    for k, t in enumerate(tips):                               # and down to the bolts in its neck
        bolt(w, t + W.unit(MONSTER * 900 - t) * 120, MONSTER * (FLOOR + (206 if k == 0 else 236)) + go * (168 if k == 0 else -312) + W.unit(np.cross(MONSTER, go)) * (122 if k == 0 else 50), 2.0 + k, out=44)
    bolt(w, ROOF * 1070, W.unit(COILS[0] + COILS[1]) * 1010, 1.2, RUBY, W.PLAIN, 60)
    switch(w, SWITCH)
    bench(w, BENCH)
    for i, d in enumerate(JARS):
        jar(w, d, i)
    w.part = "frame"
    for m in WINDOWS:
        up = W.unit(AXIS - m * float(AXIS @ m))
        s = np.cross(up, m)
        out = [(-0.19, -0.32), (0.19, -0.32), (0.19, 0.12), (0.0, 0.43), (-0.19, 0.12), (-0.19, -0.32)]
        for a, b in zip(out, out[1:]):
            w.rod([W.unit(m + s * (a[0] + (b[0] - a[0]) * t) + up * (a[1] + (b[1] - a[1]) * t)) * (WALL - 16) for t in np.linspace(0.04, 0.96, 6)], 40, 36, 60, GOLD, normal=lambda q: q, fill=0.95)
        w.rod([W.unit(m + up * y) * (WALL + 6) for y in np.linspace(-0.28, 0.36, 8)], 14, 14, 56, JADE, normal=m, fill=0.92)
    for k in range(20):
        a = math.tau * k / 20
        u, v = W.tangent_pair(ROOF)
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(W.unit(ROOF + o * math.tan(0.385)) * (WALL - 14), ROOF, W.unit(np.cross(ROOF, o)), (60, 40, 124), GOLD if k % 2 else RUBY)
    w.part = "chain"
    for k, d in enumerate(choose(7, 0.42, lambda d: not cut(d, 0.2) and rest(d, 0.45, [SWITCH, MONSTER], COILS) and float(d @ AXIS) > -0.1, 900)):
        for j in range(6 + k % 3):
            n = line(d, 0.4 + (j % 2) * math.pi / 2)
            w.ring(d * (WALL - 40 - 46 * j), n, 27, 13, 11, 8, JADE, fill=0.92)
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
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, JARS, [BENCH]) and rest(d, 0.26, COILS) and rest(d, 0.80, [MONSTER])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.40, [SWITCH])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "face", "stitch", "flower", "bolt")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_go = W.unit(np.cross(AXIS, MONSTER))
SHOTS = {
    "whole": eye(MONSTER * 760 - AXIS * 620 + _go * 150, MONSTER * 560 + AXIS * 330, MONSTER * 0.6 + AXIS, 96),
    "monster": eye(MONSTER * 880 - _go * 330 - AXIS * 300, MONSTER * 600 + _go * 60, MONSTER, 86),
    "face": eye(MONSTER * 930 + _go * 60 - AXIS * 60, MONSTER * 640 + _go * 220, _go, 84),
    "jars": eye(JARS[0] * 640 + W.unit(np.cross(JARS[0], AXIS)) * 560 - AXIS * 120, JARS[0] * 640, JARS[0], 84),
    "coils": eye(MONSTER * 300 + AXIS * 900 - _go * 300, W.unit(COILS[0] + COILS[1]) * 760, AXIS, 92),
    "switch": eye(SWITCH * 560 + AXIS * 520, SWITCH * 1000 - AXIS * 20, AXIS, 88),
}
PARTS = {"nucleus": "Scaffold", "cytoplasm": ("Bolt", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Panda", "element": "Time", "count": 4},
    {"species": "Skunk", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Raccoon", "element": "Mass", "count": 3},
]
HIVES = []
