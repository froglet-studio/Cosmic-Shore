"""The gun deck of a pirate ship, on the night that something came to the ports."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "toldtheparrot"
SEED = 541
NAME = "Nobody Told the Parrot"
DESCRIPTION = "The gun deck of a pirate ship, on the night that something came to the ports. Four of the arms are in and it is feeling about for the rest of the way. The crew went up the ladder some time ago. One of them is still in a hammock, with the sort of smile that will not last. The parrot has been left behind and it is telling the thing, over and over, what a pretty boy it is."
ORIGIN = {
    "maker": "stolen twice, painted black once, and never at any point properly paid for",
    "today": "a wall in a cell keeps the outside out; this one had holes cut in it on purpose, to shoot from",
    "needs": "a creature too large for its cell, which reaches in from the sky and takes hold of what it finds",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.03, 1.0, 0.0]))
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


PORTS = [at(0.0, math.tau * k / 9) for k in range(9)]
ARMED = (0, 2, 5, 7)                                            # the ports with something in them


def port(d, m, more=0.0):
    z = float(d @ m)
    return z > 0.5 and abs(float(d @ W.unit(np.cross(AXIS, m)))) / z < 0.15 + more and abs(float(d @ AXIS)) / z < 0.15 + more


def tentacle(w, i):
    """In at the port, along, and round whatever is there. The rings on the near side are all suckers."""
    m = PORTS[i]
    s = W.unit(np.cross(AXIS, m)) * (1 if i % 4 else -1)
    up = AXIS * (1 if i in (0, 5) else -1)
    p = [m * 1130, m * 1000 + up * 20, m * 850 + up * 120 + s * 60, m * 740 + up * 260 + s * 200, m * 660 + up * 330 + s * 380, m * 560 + up * 300 + s * 540]
    end = p[-1]
    g = W.unit(p[-1] - p[-2])
    n = W.unit(np.cross(g, m))
    o = np.cross(n, g)                                         # and it curls up at the tip
    for k in range(1, 13):
        r = 128 * (1 - k / 15)
        f = 0.52 * k
        p.append(end + g * r * math.sin(f) + o * (128 - r * math.cos(f)))
    pts = W.resample(np.array(p, float), 40)
    N = len(pts) - 1
    for k in range(N):
        t = (k + 0.5) / N
        r = 78 * (1 - t) ** 0.8 + 15
        g = W.unit(pts[k + 1] - pts[k])
        c = (pts[k] + pts[k + 1]) / 2
        w.part = "arm"
        w.ring(c, g, r, 38, 14, max(6, int(r / 5)), RUBY, fill=0.94)
        inn = -c / np.linalg.norm(c)
        inn = W.unit(inn - g * float(inn @ g))
        side = np.cross(g, inn)
        if k > 3 and r > 21:
            w.part = "sucker"
            for e in (-1, 1):
                q = W.unit(inn + side * e * 0.48)
                w.ring(c + q * (r + 10), q, 0.21 * r + 5, 13, 9, 7, GOLD, fill=0.94)


def cannon(w, i):
    """Run out, loaded, and pointed exactly at it. There is nobody to light it."""
    m = PORTS[i]
    s = W.unit(np.cross(AXIS, m))
    p = lambda x, y, z=0.0: m * (FLOOR + 12 + y) + AXIS * x + s * z
    ax = W.unit(m * 0.90 + AXIS * 0.44)
    c = p(-40, 74)
    w.part = "cannon"
    turned(w, c - ax * 40, ax, [(0, 22), (12, 58), (60, 62), (170, 50), (320, 40), (346, 54), (372, 50)], lambda t, g: GOLD if 0.13 < t < 0.2 or 0.42 < t < 0.5 or t > 0.9 else JADE, course=34, pane=36, thick=13)
    ball_of(w, c - ax * 62, 24, ax, GOLD, 19, 10)
    w.part = "carriage"
    for e in (-1, 1):
        for k in range(3):
            w.rod([p(-120, 26 + 28 * k, e * 82), p(110 - 52 * k, 26 + 28 * k, e * 82)], 25, 24, 48, GOLD, normal=s, fill=0.94)
        for x in (-86, 78):
            w.ring(p(x, 26, e * 116), s, 36, 25, 17, 10, RUBY, fill=0.95)


def barrel(w, d, i):
    """One of them is not rum."""
    w.part = "barrel"
    if i % 3:
        turned(w, d * (FLOOR + 6), d, [(0, 62), (90, 82), (180, 62)], lambda t, g: RUBY if abs(t - 0.2) < 0.08 or abs(t - 0.8) < 0.08 else GOLD, course=30, pane=38)
        for r in (44, 16):
            w.ring(d * (FLOOR + 176), d, r, 27, 11, max(6, int(r / 4.4)), GOLD, face="axis", fill=0.95)
    else:
        a = line(d, i)
        c = d * (FLOOR + 88)
        turned(w, c - a * 90, a, [(0, 62), (90, 82), (180, 62)], lambda t, g: RUBY if abs(t - 0.2) < 0.08 or abs(t - 0.8) < 0.08 else GOLD, course=30, pane=38)


def parrot(w, d, f):
    """It has a lot to say."""
    s = np.cross(d, f)
    w.part = "perch"
    w.rod([d * (FLOOR + 6), d * (FLOOR + 206)], 24, 24, 40, GOLD, normal=f, fill=0.94)
    w.rod([d * (FLOOR + 214) - s * 100, d * (FLOOR + 214) + s * 100], 20, 20, 40, GOLD, normal=f, fill=0.94)
    p = lambda x, y, z=0.0: d * (FLOOR + 226) + f * x + d * y + s * z
    lean = W.unit(d + f * 0.24)
    w.part = "parrot"
    ball_of(w, p(0, 74), 54, lean, JADE, 25, 11, tall=1.5)
    h = p(24, 182)
    ball_of(w, h, 46, d, JADE, 24, 11)
    for e in (-1, 1):
        for k in range(4):                                     # wings half out, for emphasis
            w.rod([p(-8, 116 - 12 * k, 48 * e), p(-30 - 14 * k, 150 - 36 * k, (136 - 8 * k) * e), p(-66 - 18 * k, 120 - 52 * k, (196 - 24 * k) * e)], 27, 11, 34, (RUBY, RUBY, GOLD, JADE)[k], normal=f, fill=0.94)
        w.ring(p(24, 2, 24 * e), s, 15, 18, 10, 7, GOLD, fill=0.95)
    for k in (-1, 0, 1):
        w.rod([p(-30, 6, 14 * k), p(-88, -110, 26 * k), p(-112, -190, 34 * k)], 25, 11, 38, (GOLD, RUBY, GOLD)[k + 1], normal=f, fill=0.94)
    w.part = "beak"
    w.rod([h + f * 42 + d * 14, h + f * 78 + d * 6, h + f * 86 - d * 26], 32, 26, 22, GOLD, normal=s, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    w.rod([h + f * 42 - d * 22, h + f * 66 - d * 38], 24, 14, 22, GOLD, normal=s, fill=0.95)
    for e in (-1, 1):
        w.ring(h + W.unit(f * 0.6 + s * e + d * 0.25) * 46, W.unit(f * 0.6 + s * e + d * 0.25), 12, 13, 11, 8, RUBY, fill=0.95)
    for k in range(4):
        w.rod([h + d * 44 - f * 10 * k, h + d * (92 - 10 * k) - f * (22 + 24 * k)], 19, 10, 26, RUBY if k % 2 else GOLD, normal=s, fill=0.94)


def hammock(w, d, a):
    """And who is in it."""
    s = np.cross(d, a)
    c = d * 850
    p = lambda x, y, z=0.0: c + a * x + d * y + s * z
    sag = lambda x: -70 + 96 * (x / 210) ** 2
    w.part = "hammock"
    for k in range(10):
        x = -189 + 42 * k
        for z in range(-2, 3):
            w.plate(p(x, sag(x) + 15 * z * z * 0.8, 34 * z), W.unit(d - s * z * 0.42), a, (33, 10, 39), RUBY if k % 2 else W.BLUE)
    for e in (-1, 1):
        for z in (-1, 0, 1):
            w.rod([p(e * 212, 30, 40 * z), p(e * 300, 130, 0)], 10, 10, 34, GOLD, normal=d, fill=0.92)
        w.rod([p(e * 300, 136, 0), W.unit(p(e * 320, 190)) * 1086], 13, 13, 30, GOLD, normal=a, fill=0.9)
    w.part = "sleeper"
    hull(w, p(-10, -8), a, d, [(-130, 24, 38, 14), (-20, 44, 56, 0), (70, 40, 54, 8)], JADE, pane=38, thick=11)
    h = p(116, 46)
    ball_of(w, h, 38, a, GOLD, 23, 10)
    w.rod([h + d * 36 + a * 26 - s * 46, h + d * 40 + a * 34, h + d * 36 + a * 26 + s * 46], 30, 14, 30, RUBY, normal=d, fill=0.94)
    w.rod([h + d * 34 - a * 20 - s * 15, h + d * 40 - a * 27, h + d * 34 - a * 20 + s * 15], 9, 8, 13, RUBY, normal=d, fill=0.94)
    limb(w, [p(40, 0, 50), p(20, -70, 104), p(20, -150, 110)], 15, JADE, 30)


def chest(w, d, a):
    s = np.cross(d, a)
    c = d * (FLOOR + 70)
    w.part = "chest"
    box(w, c, a, s, d, (190, 124, 120), RUBY, cut=((2, 1),))
    for x in (-1, 0, 1):
        w.rod([c + a * x * 80 - s * 72 + d * y for y in (-54, 60)], 22, 14, 38, GOLD, normal=s, fill=0.94)
    for k in range(5):
        f = 0.35 + 0.5 * k
        for x in (-1, 0, 1):
            o = d * math.sin(f) - s * math.cos(f)
            w.plate(c + d * 92 + s * 98 + a * x * 60 + o * 62, o, a, (30, 12, 54), RUBY if x else GOLD)
    w.part = "gold"
    for k in range(16):
        q = c + d * (52 + 30 * math.sin(1.9 * k) ** 2) + a * 74 * math.sin(2.4 * k) + s * 40 * math.sin(3.7 * k + 1)
        w.ring(q, W.unit(d + line(d, k) * 0.7), 15, 9, 13, 7, GOLD, fill=0.94)


HATCH = AXIS
CANNONS = (1, 3, 4, 6, 8)
PARROT = at(0.62, 2.1)
CHEST = at(-0.80, 3.6)
BUNK = at(0.62, 4.4)
BARRELS = choose(7, 0.40, lambda d: rest(d, 0.50, [PORTS[i] for i in CANNONS]) and rest(d, 0.52, [PARROT, CHEST]) and angle(d, HATCH) > 0.45 and abs(float(d @ AXIS)) > 0.3, 1500)


def cut(d, more=0.0):
    if any(port(d, m, more) for m in PORTS):
        return True
    z = float(d @ HATCH)
    return z > 0.5 and max(abs(float(d @ _x)), abs(float(d @ _y))) / z < 0.24 + more


def build(w):
    for i in ARMED:
        tentacle(w, i)
    for i in CANNONS:
        cannon(w, i)
    parrot(w, PARROT, W.unit(PORTS[2] - PARROT * float(PORTS[2] @ PARROT)))
    hammock(w, BUNK, W.unit(np.cross(AXIS, BUNK)))
    chest(w, CHEST, line(CHEST, 0.5))
    for i, d in enumerate(BARRELS):
        barrel(w, d, i)
    w.part = "port"
    for k, m in enumerate(PORTS):
        s = W.unit(np.cross(AXIS, m))
        for e in (-1, 1):
            w.rod([W.unit(m + s * e * 0.18 + AXIS * y) * (WALL - 22) for y in np.linspace(-0.2, 0.2, 7)], 34, 32, 62, GOLD, normal=m, fill=0.95)
            w.rod([W.unit(m + s * x + AXIS * e * 0.18) * (WALL - 22) for x in np.linspace(-0.15, 0.15, 6)], 34, 32, 60, GOLD, normal=m, fill=0.95)
        hinge = W.unit(m + AXIS * 0.21) * (WALL - 60)
        for x in range(-2, 3):                                 # the lid, triced up inside
            for y in range(4):
                w.plate(hinge + s * x * 62 + W.unit(AXIS - m * 0.75) * (34 + 56 * y), W.unit(m + AXIS * 0.75), AXIS, (57, 16, 52), RUBY if (x + y) % 2 else JADE)
    w.part = "hatch"
    for u, v in ((_x, _y), (_y, _x)):
        for e in (-1, 1):
            w.rod([W.unit(HATCH + u * e * 0.28 + v * t) * (WALL - 26) for t in np.linspace(-0.3, 0.3, 11)], 50, 44, 60, JADE, normal=HATCH, fill=0.95)
    w.part = "ladder"
    lean = _x * 250
    for e in (-1, 1):
        w.rod([HATCH * (FLOOR + 14) + lean + _y * 60 * e, HATCH * 1120 - _x * 60 + _y * 60 * e], 20, 26, 48, GOLD, normal=_y, fill=0.94)
    for t in np.linspace(0.06, 0.96, 12):
        q = (HATCH * (FLOOR + 14) + lean) * (1 - t) + (HATCH * 1120 - _x * 60) * t
        w.rod([q - _y * 47, q + _y * 47], 32, 14, 47, GOLD, normal=HATCH, fill=0.94)
    w.part = "beam"                                            # deck beams, and the ribs of her
    for k in range(9):
        lo = math.tau * (k + 0.5) / 9
        w.rod([at(x, lo) * 1072 for x in np.linspace(-1.35, 1.22, 40)], 24, 26, 66, GOLD, normal=lambda q: q, fill=0.94)
    w.part = "plank"
    rows = 27
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 196)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.37 * (a % 3)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 6), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 15, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.45, [PORTS[i] for i in CANNONS]) and rest(d, 0.24, BARRELS) and rest(d, 0.40, [PARROT, CHEST])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.18)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "beak", "sucker", "gold")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_f = W.unit(PORTS[2] - PARROT * float(PORTS[2] @ PARROT))
SHOTS = {
    "whole": eye(at(0.30, 0.62) * 800, at(0.10, 1.9) * 640, AXIS, 100),
    "parrot": eye(PARROT * 740 + _f * 400 + np.cross(PARROT, _f) * 130, PARROT * 720, PARROT, 88),
    "arm": eye(at(-0.42, 1.78) * 800, PORTS[2] * 900 - AXIS * 40, AXIS, 98),
    "cannon": eye(at(0.42, math.tau * 3.55 / 9) * 830, PORTS[3] * 640, AXIS, 90),
    "asleep": eye(at(0.72, 3.85) * 960, BUNK * 830, AXIS, 88),
    "up": eye(HATCH * 560 - _x * 330, HATCH * 1100, _x, 92),
}
PARTS = {"nucleus": "Treasurechest", "cytoplasm": ("Guidinglight", "clumps"), "sky": "Harbour"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Octopus", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Shark", "element": "Space", "count": 4},
    {"species": "Gull", "element": "Mass", "count": 3},
]
HIVES = []
