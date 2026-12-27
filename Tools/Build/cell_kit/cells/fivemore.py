"""A crypt, at the time in the evening when the lids come off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "fivemore"
SEED = 563
NAME = "Five More Minutes"
DESCRIPTION = "A crypt, at the time in the evening when the lids come off. One of them is up, more or less, and is sitting on the edge of the box in a nightcap and looking for the other slipper. The teeth are in a glass. The cape is on its hook, and the alarm clock is over there, where it landed. Nobody else has moved. From the far box, quite clearly, comes the sound of somebody pretending to be dead."
ORIGIN = {
    "maker": "dug by a very old family that meant to use it the once each",
    "today": "a thing in a cell that stops is taken back; nothing in here has ever agreed to that",
    "needs": "creatures that hang still and folded until the light goes, and then all of them leave together",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.04, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


DOOR = at(0.10, 0.25)


def outline(L, wide):
    """The shape that everybody knows, head end first."""
    return [(-L, 0.46 * wide), (-L * 0.42, wide), (L, 0.52 * wide), (L, -0.52 * wide), (-L * 0.42, -wide), (-L, -0.46 * wide)]


def coffin(w, c, d, a, tone, lid, big=1.28):
    """Six sides and a bottom. The lid is shut, or ajar, or off."""
    s = np.cross(d, a)
    L, W0, H = 190 * big, 88 * big, 104
    p = lambda x, y, z: c + a * x + d * y + s * z
    ed = outline(L, W0)
    w.part = "coffin"
    for (x0, z0), (x1, z1) in zip(ed, ed[1:] + ed[:1]):
        long = math.hypot(x1 - x0, z1 - z0)
        n = max(2, int(round(long / 46)))
        g = W.unit(a * (x1 - x0) + s * (z1 - z0))
        o = W.unit(np.cross(d, g))
        for k in range(n):
            t = (k + 0.5) / n
            for y in (0, 1):
                w.plate(p(x0 + (x1 - x0) * t, 30 + 48 * y, z0 + (z1 - z0) * t), o, g, (44, 15, long / n * 0.93), tone)
        w.rod([p(x0, H + 4, z0) * 0.97 + p(x1, H + 4, z1) * 0.03, p(x0, H + 4, z0) * 0.03 + p(x1, H + 4, z1) * 0.97], 24, 12, 44, GOLD, normal=o, fill=0.95)
    if lid == "off":
        return p
    w.part = "lid"
    tip = {"shut": 0.0, "ajar": 0.42}[lid]
    up = W.unit(d * math.cos(tip) + s * math.sin(tip))
    sd = np.cross(up, a)
    base = p(0, H + 24, 0) + (up * 30 - s * 20 if tip else d * 0)
    for k in range(8):
        x = -L + (k + 0.5) * L / 4
        z = W0 * (0.46 + 0.54 * (x + L) / (0.58 * L)) if x < -0.42 * L else W0 * (1 - 0.48 * (x + 0.42 * L) / (1.42 * L))
        for j in range(4):
            w.plate(base + a * x + sd * (j - 1.5) * z * 0.5, up, a, (z * 0.5 * 0.92, 15, L / 4 * 0.93), RUBY if (j in (1, 2) and k in (1, 2, 3)) and tone != RUBY else tone)
    return p


def sleeper(w, p, d, a):
    """Up. More or less."""
    s = np.cross(d, a)
    q = lambda x, y, z: p(0, 0, 0) + a * x + d * y + s * z
    w.part = "count"
    turned(w, q(10, 112, 92), d, [(0, 62), (60, 66), (140, 42), (160, 26)], lambda t, g: RUBY, course=30, pane=36, thick=12)
    h = q(10, 318, 92)
    for e in (-1, 1):
        limb(w, [q(10 + e * 30, 126, 120), q(10 + e * 34, 122, 210), q(10 + e * 36, 26, 222)], 22, RUBY, 28)
    limb(w, [q(66, 236, 92), q(104, 190, 130), q(66, 150, 176)], 15, RUBY, 26)
    limb(w, [q(-46, 236, 92), q(-92, 300, 104), q(-60, 356, 122)], 15, RUBY, 26)       # rubbing an eye
    w.part = "face"
    ball_of(w, h, 52, d, JADE, 27, 11, tall=1.18)
    for e in (-1, 1):
        o = W.unit(s + a * e * 0.44 + d * 0.12)
        w.ring(h + o * 55, o, 10, 12, 10, 7, GOLD, fill=0.95)
        w.rod([h + a * e * 50 + d * 8, h + a * e * 78 + d * 44], 26, 11, 36, JADE, normal=s, taper=lambda t: 1 - 0.6 * t, fill=0.95)
        w.rod([h + s * 52 - d * 30 + a * e * 13, h + s * 56 - d * 52 + a * e * 13], 11, 9, 20, GOLD, normal=s, fill=0.95)
    w.part = "cap"
    pts = [h + d * 48, h + d * 100 + a * 6, h + d * 128 + a * 50, h + d * 104 + a * 104, h + d * 60 + a * 120]
    pts = W.resample(np.array(pts, float), 24)
    for k in range(len(pts) - 1):
        t = k / (len(pts) - 1)
        w.ring((pts[k] + pts[k + 1]) / 2, W.unit(pts[k + 1] - pts[k]), 52 * (1 - 0.72 * t), 21, 11, max(6, int(11 - 6 * t)), GOLD if k % 3 else RUBY, fill=0.95)
    ball_of(w, pts[-1] - d * 14, 20, d, RUBY, 16, 9)
    w.part = "slipper"
    turned(w, q(46, 8, 210), W.unit(s + d * 0.1), [(0, 30), (60, 32), (90, 22), (104, 8)], lambda t, g: GOLD, course=24, pane=26, thick=10)


def teeth(w, d):
    """In a glass, by the bed."""
    w.part = "glass"
    turned(w, d * (FLOOR + 6), d, [(0, 78), (62, 82)], lambda t, g: JADE, course=31, pane=44, thick=10)
    a = line(d, 0.3)
    s = np.cross(d, a)
    w.part = "teeth"
    for y, tone in ((112, JADE), (232, JADE)):                 # only the rims of it: glass is not there
        w.ring(d * (FLOOR + y), d, 84 + 0.03 * y, 18, 11, 15, tone, fill=0.95)
    w.part = "teeth"
    c = d * (FLOOR + 170)
    for e in (-1, 1):
        for k in range(9):
            f = math.pi * (k - 4) / 9.5
            o = a * math.sin(f) + s * math.cos(f)
            w.plate(c + o * 46 + d * e * 34, o, np.cross(d, o), (24, 15, 15), RUBY)
            fang = k in (2, 6) and e > 0
            w.rod([c + o * 47 + d * e * 21, c + o * 47 + d * e * (-12 if fang else 6)], 13, 11, 34, GOLD, normal=o, taper=lambda t: 1 - 0.4 * t, fill=0.95)


def alarm(w, d):
    """Where it landed."""
    f = W.unit(line(d, 2.2) + d * 0.55)
    s = W.unit(np.cross(d, f))
    u = np.cross(f, s)
    c = d * (FLOOR + 104)
    w.part = "alarm"
    w.ring(c, f, 92, 62, 16, 19, RUBY, fill=0.95)
    for r in (70, 40):
        w.ring(c - f * 24, f, r, 27, 12, int(r / 4.4), JADE, face="axis", fill=0.95)
    for k in range(12):
        g = math.tau * k / 12
        w.plate(c + f * 30 + (s * math.sin(g) + u * math.cos(g)) * 74, f, s * math.sin(g) + u * math.cos(g), (9, 9, 20), GOLD)
    for g, long in ((2.62, 58), (3.6, 38)):
        w.rod([c + f * 34, c + f * 34 + (s * math.sin(g) + u * math.cos(g)) * long], 11, 9, 30, GOLD, normal=f, fill=0.95)
    for e in (-1, 1):
        o = W.unit(u + s * e * 0.62)
        ball_of(w, c + o * 126, 34, o, GOLD, 21, 10, skip=lambda q, o=o: float(q @ o) < -0.1)
        w.rod([c - u * 86 + s * e * 46, c - u * 124 + s * e * 70], 17, 17, 38, GOLD, normal=f, fill=0.95)


def cape(w, m):
    """On its hook. It has kept the shape."""
    s = W.unit(np.cross(AXIS, m))
    c = m * (WALL - 70)
    w.part = "cape"
    for k in range(9):
        y = 210 - 58 * k
        half = 62 + 21 * k
        n = 6
        for j in range(n):
            z = (j - (n - 1) / 2) / (n / 2) * half
            fold = 17 if j % 2 else -5
            w.plate(c + AXIS * y + s * z - m * (fold + 34 * (1 - (z / half) ** 2)), W.unit(m + s * (0.5 if j % 2 else -0.5) + AXIS * 0.05), AXIS, (half * 2 / n * 1.0, 13, 54), JADE if j in (2, 3) else RUBY)
    for e in (-1, 1):                                          # the collar
        for k in range(3):
            w.rod([c + AXIS * 236 + s * e * (22 + 26 * k) - m * 30, c + AXIS * (330 - 10 * k) + s * e * (50 + 40 * k) - m * 46], 30, 12, 46, RUBY, normal=m, taper=lambda t: 1 - 0.3 * t, fill=0.95)
    w.part = "hook"
    w.rod([c + AXIS * 262 + m * 50, c + AXIS * 262 - m * 26, c + AXIS * 300 - m * 40], 20, 20, 30, GOLD, normal=s, fill=0.95)


def candle(w, d, i):
    tall = 110 + 46 * (i % 3)
    w.part = "candle"
    turned(w, d * (FLOOR + 6), d, [(0, 60), (18, 48), (24, 30), (tall, 26)], lambda t, g: GOLD if t < 0.22 else JADE, course=30, pane=26, thick=10)
    w.part = "flame"
    turned(w, d * (FLOOR + tall + 14), d, [(0, 7), (22, 20), (48, 13), (76, 4)], lambda t, g: GOLD, course=22, pane=17, thick=8)


def chandelier(w):
    """Two hoops of candles. Somebody lights it every evening, and nobody has ever asked who."""
    c = AXIS * 800
    w.part = "chandelier"
    for r, y in ((290, 0), (165, 96)):
        w.ring(c + AXIS * y, AXIS, r, 34, 30, int(r / 9), GOLD, fill=0.95)
        for k in range(int(r / 32)):
            f = math.tau * k / int(r / 32)
            o = _x * math.cos(f) + _y * math.sin(f)
            q = c + AXIS * (y + 22) + o * r
            w.rod([q, q + AXIS * 84], 25, 25, 28, JADE, normal=o, fill=0.95)
            w.rod([q + AXIS * 90, q + AXIS * 136], 17, 17, 23, RUBY, normal=o, taper=lambda t: 1 - 0.6 * t, fill=0.95)
    for k in range(4):
        o = _x * math.cos(k * math.pi / 2 + 0.4) + _y * math.sin(k * math.pi / 2 + 0.4)
        w.rod([c + o * 270, c + o * 165 + AXIS * 96, AXIS * 1080 + o * 20], 15, 15, 44, GOLD, normal=np.cross(o, AXIS), fill=0.92)


def bat(w, c, g, i):
    """Going out already. Some of them have never needed the clock."""
    d = W.unit(c)
    s = W.unit(np.cross(d, g))
    beat = 0.5 * math.sin(1.9 * i)
    w.part = "bat"
    ball_of(w, c, 30, g, RUBY, 21, 10, tall=1.5)
    for e in (-1, 1):
        w.rod([c + g * 40 + s * e * 14, c + g * 62 + s * e * 24 + d * 22], 17, 10, 26, RUBY, normal=d, taper=lambda t: 1 - 0.5 * t, fill=0.95)
        for k in range(5):
            x = 48 + 40 * k
            lift = d * x * (0.26 + beat) * (1 if k < 3 else 1 - 0.14 * (k - 2))
            long = (92, 104, 92, 70, 40)[k]
            w.plate(c + s * e * x + lift - g * (10 + 0.05 * x + (12 if k % 2 else 0)), W.unit(d - s * e * (0.26 + beat)), g, (37, 11, long), RUBY)


BED = at(-0.08, 1.35)
BOXES = [(at(0.62, 2.55), 0.4, "shut", JADE), (at(-0.62, 2.75), 1.4, "ajar", RUBY), (at(0.12, 4.1), 0.2, "shut", JADE), (at(-0.75, 5.0), 2.0, "shut", RUBY), (at(0.85, 5.35), 1.0, "ajar", JADE)]
GLASS = at(0.50, 1.12)
CLOCK = at(-0.55, 0.62)
CAPE = at(0.05, 1.95)
KEEP = [BED] + [b[0] for b in BOXES]
BATS = [(0.35, 0.95, 850), (0.10, 0.52, 930), (0.52, 5.75, 900), (-0.20, 6.05, 880), (0.30, 2.25, 900), (-0.35, 1.85, 900), (0.25, 4.45, 880), (-0.25, 3.3, 860), (-0.15, 5.2, 900), (0.55, 3.45, 880), (-0.75, 0.2, 860)]
CANDLES = choose(9, 0.36, lambda d: rest(d, 0.52, KEEP) and rest(d, 0.34, [GLASS, CLOCK]), 1300)
PIERS = [at(x, y) for x, y in ((0.0, 0.85), (0.0, 2.85), (0.0, 3.55), (0.0, 4.75), (0.0, 5.65))]


def cut(d, more=0.0):
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    z = float(d @ DOOR)
    if z < 0.5:
        return False
    x, y = abs(float(d @ np.cross(up, DOOR))) / z, float(d @ up) / z
    return -0.34 - more < y and x < (0.26 + more) * math.sqrt(max(0.0, 1 - (max(0.0, y) / (0.42 + more)) ** 2))


def build(w):
    a = W.unit(np.cross(AXIS, BED))
    p = coffin(w, BED * (FLOOR + 12), BED, a, JADE, "off", 1.0)
    sleeper(w, p, BED, a)
    w.part = "lid"                                             # his, leaned up against the end of it
    s = np.cross(BED, a)
    g = W.unit(BED + a * 0.34)
    n = W.unit(np.cross(s, g))
    for k in range(8):
        y = (k + 0.5) / 8
        z = 88 * (0.46 + 0.54 * (1 - y) / 0.29) if y > 0.71 else 88 * (0.52 + 0.48 * y / 0.71)
        for j in range(4):
            w.plate(BED * (FLOOR + 10) - a * 330 + g * y * 380 + s * (j - 1.5) * z * 0.5, n, g, (z * 0.5 * 0.92, 15, 44), RUBY if j in (1, 2) and 3 < k < 7 else JADE)
    for d, f, lid, tone in BOXES:
        coffin(w, d * (FLOOR + 12), d, line(d, f), tone, lid)
    teeth(w, GLASS)
    alarm(w, CLOCK)
    cape(w, CAPE)
    for i, d in enumerate(CANDLES):
        candle(w, d, i)
    chandelier(w)
    for i, (x, y, r) in enumerate(BATS):
        bat(w, at(x, y) * r, W.unit(DOOR * 1100 - at(x, y) * r - at(x, y) * float((DOOR * 1100 - at(x, y) * r) @ at(x, y))), i)
    w.part = "pier"                                            # the vault, on its five legs
    for i, d in enumerate(PIERS):
        turned(w, d * (FLOOR + 6), d, [(0, 74), (40, 60), (60, 44), (440, 44), (500, 84)], lambda t, g: GOLD if t < 0.11 or t > 0.9 else W.BLUE, course=62, pane=54, thick=14)
    w.part = "rib"
    for i, d in enumerate(PIERS):
        lo = (0.85, 2.85, 3.55, 4.75, 5.65)[i]
        for e in (-1, 1):
            w.rod([at(e * t * 1.38, lo + e * 0.5 * t) * (985 + 85 * math.sin(math.pi / 2 * min(1.0, 2.2 * t))) for t in np.linspace(0.02, 1, 20)], 28, 28, 62, GOLD, normal=lambda q: q, fill=0.94)
    w.part = "frame"
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    sd = np.cross(up, DOOR)
    arc = [(-0.31, y) for y in np.linspace(-0.38, 0.0, 6)] + [(-0.31 * math.cos(f), 0.47 * math.sin(f)) for f in np.linspace(0.12, math.pi - 0.12, 13)] + [(0.31, y) for y in np.linspace(0.0, -0.38, 6)]
    w.rod([W.unit(DOOR + sd * x + up * y) * (WALL - 24) for x, y in arc], 58, 52, 60, RUBY, normal=DOOR, fill=0.95)
    w.part = "stair"                                           # up to the churchyard
    for k in range(9):
        t = k / 8
        q = W.unit(DOOR - up * (0.62 - 0.30 * t)) * (560 + 530 * t)
        for j in range(-2, 3):
            w.plate(q + sd * j * 62, up, sd, (56, 24, 58), JADE if k % 2 else W.BLUE)
    w.part = "stone"
    rows = 26
    for r in range(rows):
        la = -math.pi / 2 + math.pi * (r + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 176)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (r % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 15, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.50, KEEP) and rest(d, 0.2, CANDLES) and rest(d, 0.34, [GLASS, CLOCK]) and rest(d, 0.24, PIERS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.18) and rest(x, 0.40, [CAPE])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "teeth", "bat", "flame", "face", "cap", "hook")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_a = W.unit(np.cross(AXIS, BED))
_s = np.cross(BED, _a)
SHOTS = {
    "whole": eye(BED * 900 + _s * 520 - _a * 250, BED * 640 + _a * 40, BED, 98),
    "count": eye(BED * 740 + _s * 420 + _a * 100, BED * 660 + _s * 60, BED, 84),
    "teeth": eye(GLASS * 800 + line(GLASS, 0.3) * 60 + np.cross(GLASS, line(GLASS, 0.3)) * 250, GLASS * 545, GLASS, 74),
    "clock": eye(CLOCK * 690 + line(CLOCK, 1.75) * 300, CLOCK * 545, CLOCK, 80),
    "cape": eye(at(0.10, 1.62) * 640, CAPE * 1050, AXIS, 88),
    "boxes": eye(at(0.12, 3.2) * 960, at(0.18, 2.5) * 640, AXIS, 100),
    "out": eye(at(0.22, 0.52) * 620, DOOR * 1100, AXIS, 92),
}
PARTS = {"nucleus": "Ribcage", "cytoplasm": ("Horology", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "SugarGlider", "element": "Charge", "count": 3},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Midge", "element": "Mass", "count": 2},
]
HIVES = []
