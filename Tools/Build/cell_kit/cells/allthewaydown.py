"""The inside of a stocking, some time after midnight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "allthewaydown"
SEED = 587
NAME = "All the Way Down to the Toe"
DESCRIPTION = "The inside of a stocking, some time after midnight. There is an orange in the toe, because there is always an orange in the toe, and nobody has ever eaten it. A hand has just come in at the top with one more parcel, and is trying to find a place for it without making a noise. The bear has seen all of this. The bear has been asked not to say anything, and will not, and has also seen who ate the biscuit."
ORIGIN = {
    "maker": "knitted by somebody's grandmother, much too big, on purpose",
    "today": "crystals in a cell are won from something; these were left there by somebody who hoped not to be seen",
    "needs": "a gift that a pilot can leave in a cell for whoever comes next, and never learn who found it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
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



def parcel(w, c, d, a, size, tone, tie):
    """Paper, string and a bow."""
    s = np.cross(d, a)
    x, z, y = size
    w.part = "parcel"
    box(w, c, a, s, d, (x, z, y), tone)
    w.part = "ribbon"
    for q, long, n in ((a, x, s), (s, z, a)):
        w.rod([c + d * (y / 2 + 13) - q * long * 0.5, c + d * (y / 2 + 13) + q * long * 0.5], 26, 11, 42, tie, normal=d, fill=0.95)
        for e in (-1, 1):
            w.rod([c + q * e * (long / 2 + 13) - d * y * 0.48, c + q * e * (long / 2 + 13) + d * y * 0.48], 26, 11, 42, tie, normal=q, fill=0.95)
    top = c + d * (y / 2 + 20)
    for e in (-1, 1):
        w.rod([top + a * e * 40 * math.sin(f) * 1.5 + d * (30 - 30 * math.cos(f)) + a * e * 12 * f for f in np.linspace(0.1, math.pi * 1.5, 9)], 28, 10, 24, tie, normal=s, fill=0.94)


def orange(w, d):
    """There is always one."""
    r = 122
    c = d * (FLOOR + r)
    w.part = "orange"
    ball_of(w, c, r, d, GOLD, 37, 14)
    w.part = "leaf"
    w.ring(c + d * (r + 8), d, 17, 17, 13, 6, JADE, fill=0.95)
    a = line(d, 0.4)
    for e in (-1, 1):
        w.rod([c + d * (r + 12), c + d * (r + 42) + a * e * 56, c + d * (r + 26) + a * e * 116], 46, 11, 36, JADE, normal=d, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def bear(w, d, f):
    """It will not say anything."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: d * (FLOOR + 8 + y) + f * x + s * z
    w.part = "bear"
    ball_of(w, p(0, 104), 88, d, JADE, 33, 13, tall=1.15)
    h = p(16, 262)
    ball_of(w, h, 74, d, JADE, 30, 12)
    for e in (-1, 1):
        w.ring(h + d * 62 + s * e * 60, f, 28, 24, 16, 9, JADE, fill=0.95)
        w.ring(h + d * 62 + s * e * 60 + f * 4, f, 10, 17, 11, 6, GOLD, face="axis", fill=0.95)
        limb(w, [p(20, 48, e * 56), p(110, 36, e * 84), p(168, 34, e * 94)], 34, JADE, 34)
        w.ring(p(186, 36, e * 96), f, 19, 32, 13, 7, GOLD, face="axis", fill=0.95)
        limb(w, [p(10, 176, e * 76), p(56, 140, e * 122), p(112, 136, e * 116)], 26, JADE, 31)
        w.ring(h + W.unit(f + s * e * 0.36 + d * 0.22) * 78, W.unit(f + s * e * 0.36 + d * 0.22), 10, 12, 11, 7, RUBY, fill=0.95)
    ball_of(w, h + f * 64 - d * 16, 32, f, GOLD, 23, 10, skip=lambda o: float(o @ f) < -0.1)
    w.ring(h + f * 98 - d * 8, f, 9, 11, 12, 6, RUBY, fill=0.95)
    w.part = "bow tie"
    for e in (-1, 1):
        w.rod([p(78, 188, e * 10), p(82, 194, e * 62)], 40, 14, 40, RUBY, normal=f, taper=lambda t: 0.6 + 0.6 * t, fill=0.95)


def cane(w, d, a, tall):
    """Stripes, and a crook to hang it by."""
    w.part = "cane"
    lean = W.unit(d + a * 0.22)
    b = d * (FLOOR + 10)
    pts = [b + lean * y for y in np.linspace(0, tall, 14)]
    top = pts[-1]
    pts += [top + a * 64 * (1 - math.cos(f)) + lean * 64 * math.sin(f) for f in np.linspace(0.3, math.pi * 1.1, 10)]
    pts = W.resample(np.array(pts, float), 32)
    for k in range(len(pts) - 1):
        w.ring((pts[k] + pts[k + 1]) / 2, W.unit(pts[k + 1] - pts[k]), 27, 29, 12, 9, RUBY if k % 2 else GOLD, fill=0.95)


def soldier(w, d, f):
    """He cracks nuts. He has opinions about the orange."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: d * (FLOOR + 8 + y) + f * x + s * z
    w.part = "soldier"
    for e in (-1, 1):
        turned(w, p(0, 6, e * 32), d, [(0, 30), (24, 26), (118, 24)], lambda t, g: JADE, course=30, pane=26, thick=11)
        w.rod([p(24, 12, e * 32), p(52, 12, e * 34)], 40, 24, 30, JADE, normal=d, fill=0.95)
        limb(w, [p(0, 232, e * 74), p(6, 176, e * 86), p(10, 128, e * 82)], 18, RUBY, 28)
    turned(w, p(0, 124), d, [(0, 58), (40, 48), (120, 66)], lambda t, g: GOLD if 0.25 < t < 0.45 else RUBY, course=29, pane=32, thick=12)
    turned(w, p(0, 252), d, [(0, 40), (70, 42)], lambda t, g: GOLD, course=24, pane=27, thick=11)
    turned(w, p(0, 326), d, [(0, 50), (96, 58)], lambda t, g: JADE if t > 0.2 else RUBY, course=32, pane=32, thick=12)
    w.ring(p(0, 424), d, 28, 50, 12, 9, JADE, face="axis", fill=0.95)
    for e in (-1, 1):
        w.ring(p(44, 306, e * 17), f, 8, 11, 9, 6, RUBY, fill=0.95)
    for k in range(5):
        w.plate(p(46, 270, (k - 2) * 12), f, d, (9, 9, 24), RUBY)
    w.rod([p(-56, 262), p(-108, 214)], 24, 18, 36, JADE, normal=s, fill=0.95)     # the handle that works him


def coin(w, c, n, i):
    """Chocolate."""
    w.part = "coin"
    w.ring(c, n, 70, 25, 16, 16, GOLD, fill=0.95)
    for r in (47, 19):
        w.ring(c, n, r, 25, 15, max(6, int(r / 4.2)), GOLD, face="axis", fill=0.95)


def top(w, d, i):
    w.part = "top"
    lean = W.unit(d + line(d, 1.2) * 0.32)
    turned(w, d * (FLOOR + 8), lean, [(0, 8), (30, 26), (92, 104), (122, 104), (164, 40), (176, 14), (238, 13)], lambda t, g: (RUBY, GOLD, JADE)[int(t * 5.99) % 3], course=27, pane=32, thick=12)


def hand(w):
    """In at the top, very quietly."""
    w.part = "sleeve"
    turned(w, AXIS * 962, AXIS, [(0, 104), (130, 116)], lambda t, g: RUBY, course=42, pane=42, thick=14)
    w.part = "fur"
    for k in range(13):
        f = math.tau * k / 13
        ball_of(w, AXIS * 944 + (_x * math.cos(f) + _y * math.sin(f)) * 112, 38, AXIS, JADE, 26, 10)
    w.part = "glove"
    turned(w, AXIS * 838, AXIS, [(0, 80), (50, 88), (96, 62)], lambda t, g: GOLD, course=32, pane=36, thick=13)
    for k, y in enumerate((-60, -20, 20, 60)):
        limb(w, [AXIS * 846 + _x * 58 + _y * y, AXIS * 792 + _x * 104 + _y * y * 1.12, AXIS * 722 + _x * 112 + _y * y * 1.12], 20, GOLD, 29)
    limb(w, [AXIS * 850 - _x * 60, AXIS * 798 - _x * 112, AXIS * 728 - _x * 112], 23, GOLD, 29)
    parcel(w, AXIS * 742, AXIS, _y, (186, 176, 124), JADE, RUBY)


TOE = at(-0.80, 1.9)
BEAR = at(0.12, 3.4)
SOLDIER = at(0.0, 5.0)
SPIN = at(-0.62, 4.1)
CANES = [at(0.42, 0.35), at(-0.25, 2.75), at(-0.70, 5.75)]
GIFTS = [(at(0.10, 1.35), (210, 170, 150), RUBY, GOLD), (at(-0.32, 0.55), (170, 170, 190), JADE, RUBY), (at(0.50, 4.2), (190, 140, 110), RUBY, JADE), (at(-1.15, 3.2), (180, 180, 130), GOLD, RUBY), (at(0.55, 2.35), (160, 160, 160), GOLD, JADE)]
KEEP = [TOE, BEAR, SOLDIER, SPIN] + [g[0] for g in GIFTS]
COINS = [at(0.55 - 1.3 * ((k * 5) % 11) / 11, 2.39996 * k + 0.9) * (850 + 45 * (k % 3)) for k in range(11)]


def cut(d, more=0.0):
    return angle(d, AXIS) < 0.40 + more


def build(w):
    hand(w)
    orange(w, TOE)
    bear(w, BEAR, line(BEAR, 1.9))
    soldier(w, SOLDIER, W.unit(TOE - SOLDIER * float(TOE @ SOLDIER)))
    top(w, SPIN, 0)
    for i, d in enumerate(CANES):
        cane(w, d, line(d, 2.2 * i + 0.5), 300)
    for i, (d, size, tone, tie) in enumerate(GIFTS):
        parcel(w, d * (FLOOR + 8 + size[2] / 2), d, line(d, 1.1 * i), size, tone, tie)
    for i, c in enumerate(COINS):
        coin(w, c, W.unit(np.array([math.sin(2.1 * i), math.cos(1.3 * i), 0.4])), i)
    for i, d in enumerate(choose(9, 0.24, lambda d: rest(d, 0.42, KEEP) and rest(d, 0.22, CANES), 1300)):
        w.part = "nut"
        ball_of(w, d * (FLOOR + 40), 38, line(d, i), GOLD if i % 3 else RUBY, 24, 10, tall=1.2)
    w.part = "cuff"
    for k, la in enumerate((1.10, 1.02)):
        w.ring(AXIS * math.sin(la) * 1090, AXIS, math.cos(la) * 1090, 78, 50, 32 + 6 * k, RUBY if k else JADE, fill=0.95)
    rows = 31                                                  # and every stitch of it, a V upon a V
    for r in range(rows):
        la = -1.50 + 2.46 * (r + 0.5) / rows
        n = max(5, int(round(math.tau * math.cos(la) * WALL / 134)))
        tall = 2.46 / rows * WALL
        for b in range(n):
            lo = math.tau * b / n
            d = at(la, lo)
            east = W.unit(np.cross(AXIS, d))
            north = np.cross(d, east)
            wide = math.tau * math.cos(la) * WALL / n
            tone = W.BLUE
            if r in (21, 23) or (r == 22 and b % 2):
                tone = RUBY if r != 22 else GOLD
            if r in (9, 10, 11) and (b + r) % 4 == 0:
                tone = JADE
            w.part = "stitch" if tone == W.BLUE else "pattern"
            for e in (-1, 1):
                w.plate(d * (WALL + 4) + east * e * wide * 0.245, d, W.unit(north + east * e * 0.52), (wide * 0.40, 15, tall * 1.02), tone)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.42, KEEP) and rest(d, 0.2, CANES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "leaf", "ribbon", "bow tie", "glove")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_f = line(BEAR, 1.9)
SHOTS = {
    "whole": eye(at(-0.12, 2.35) * 900, at(0.40, 3.55) * 700, AXIS, 104),
    "bear": eye(BEAR * 700 + _f * 440 + np.cross(BEAR, _f) * 130, BEAR * 620, BEAR, 84),
    "hand": eye(at(0.62, 0.95) * 860, AXIS * 830, AXIS, 92),
    "toe": eye(at(-0.45, 2.55) * 850, TOE * 570, AXIS, 88),
    "soldier": eye(at(-0.12, 4.35) * 850, SOLDIER * 680, AXIS, 88),
    "up": eye(at(0.02, 0.2) * 620, AXIS * 1050 + _x * 200, _x, 100),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Whereistherestofme", "cytoplasm": ("Laundry", "clumps"), "sky": "Pulledrightback"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Tumbleweed", "element": "Mass", "count": 4},
    {"species": "Monitor", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
