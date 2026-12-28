"""The inside of an hourglass, somewhere after the half."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "anyminutenow"
SEED = 617
NAME = "Any Minute Now"
DESCRIPTION = "The inside of an hourglass, somewhere after the half. Upstairs they are having a day at the beach, with a deck chair and a parasol and a flask, and have just begun to notice that there is less beach than there was. Downstairs a man who was told that it never rains there has put up an umbrella and fetched a bucket. He has a sandcastle going already. Neither of them has ever thought about the other."
ORIGIN = {
    "maker": "blown in one breath by somebody who was timing an egg, and got interested",
    "today": "a cell has a middle and an edge; this one has a waist, and everything in it has to go through",
    "needs": "a floor that moves from one end of a cell to the other, and a cell that can be turned over",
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



def glass(z):
    """How far out the wall is, at a height. It has a waist, and the core is wearing it."""
    z = abs(z)
    r = 585 + 380 * math.sin(min(1.0, z / 560) * math.pi / 2) ** 2
    return min(r, math.sqrt(max(1.0, 1122.0 ** 2 - z * z)))


def sand(r, up):
    """Upstairs it is a hollow, going down in the middle. Downstairs it is a hill."""
    if up:
        return 455 + 0.36 * (r - 380)
    return -(470 + 0.50 * (r - 200) + 26 * math.sin(r / 60))


def beach(w):
    for up in (True, False):
        lo, hi = (395, 880) if up else (330, 850)
        rows = 8
        for k in range(rows):
            r = lo + (hi - lo) * (k + 0.5) / rows
            z = sand(r, up)
            if math.hypot(r, z) > 1080:
                continue
            n = int(round(math.tau * r / 104))
            slope = (sand(r + 5, up) - sand(r - 5, up)) / 10
            for j in range(n):
                f = math.tau * (j + 0.5 * (k % 2)) / n
                o = _x * math.cos(f) + _y * math.sin(f)
                t = -_x * math.sin(f) + _y * math.cos(f)
                g = W.unit(o + AXIS * slope)
                dip = 9 * math.sin(5 * f + k)
                gold = (j * 2 + k * 3) % 9 < 2 or k == 0
                w.part = "dune" if gold else "sand"
                w.plate(o * r + AXIS * (z + dip), W.unit(np.cross(g, t)), t, ((hi - lo) / rows * 0.94 * math.hypot(1, slope), 12, math.tau * r / n * 0.94), GOLD if gold else W.BLUE)


def falling(w):
    """Down past the core on every side, all day."""
    w.part = "grain"
    for i in range(330):
        f = 2.39996 * i
        t = (i * 0.61803) % 1
        z = 470 - 960 * t
        r = min(math.sqrt(max(0.0, 462.0 ** 2 - z * z)) + 26 + 20 * (i % 4) if abs(z) < 440 else 180 + 60 * (i % 4), glass(z) - 40)
        o = _x * math.cos(f) + _y * math.sin(f)
        c = o * r + AXIS * z
        if np.linalg.norm(c) < 470:
            continue
        w.rod([c - AXIS * 26, c + AXIS * 26], 13, 13, 52, GOLD, normal=o, fill=0.95)


def stand(f, r, up):
    o = _x * math.cos(f) + _y * math.sin(f)
    return o * r + AXIS * sand(r, up), o, -_x * math.sin(f) + _y * math.cos(f)


def parasol(w, c, u, r, i, tones):
    """Eight ribs and eight stripes."""
    s = W.unit(np.cross(u, _x + _y * 0.3))
    v = np.cross(u, s)
    w.part = "parasol"
    w.rod([c, c + u * (r * 1.75)], 15, 15, 44, GOLD, normal=s, fill=0.95)
    for k in range(3):
        a0, a1 = 0.10 + 0.40 * k, 0.10 + 0.40 * (k + 1)
        am = (a0 + a1) / 2
        n = 8 if k == 0 else 16
        for j in range(n):
            f = math.tau * (j + 0.5) / n
            o = s * math.cos(f) + v * math.sin(f)
            m = u * math.cos(am) + o * math.sin(am)
            w.plate(c + u * (r * 0.75) + m * r, m, np.cross(m, np.cross(u, o)), (math.tau * r * math.sin(am) / n * 0.92, 11, r * 0.40 * 0.92), tones[(j * 8 // n) % 2])
    w.rod([c + u * r * 1.76, c + u * r * 1.92], 15, 15, 24, tones[0], normal=s, fill=0.95)


class Big:
    """The same drawing, `k` times the size, about the place where it stands."""

    def __init__(self, w, o, k):
        self.__dict__.update(w=w, o=np.asarray(o, float), k=k)

    def __setattr__(self, name, v):
        setattr(self.w, name, v)

    def __getattr__(self, name):
        return getattr(self.w, name)

    def at(self, q):
        return self.o + (np.asarray(q, float) - self.o) * self.k

    def plate(self, c, n, a, size, team, *more, **kw):
        self.w.plate(self.at(c), n, a, tuple(x * self.k for x in size), team, *more, **kw)

    def rod(self, pts, wide, high, step, team, *more, **kw):
        self.w.rod([self.at(q) for q in pts], wide * self.k, high * self.k, step * self.k, team, *more, **kw)

    def ring(self, c, axis, radius, long, thick, count, team, *more, **kw):
        self.w.ring(self.at(c), axis, radius * self.k, long * self.k, thick * self.k, count, team, *more, **kw)


def person(w, c, u, f, tone, sit=False, hat=None):
    """Somebody on holiday."""
    s = np.cross(u, f)
    p = lambda x, y, z=0.0: c + f * x + u * y + s * z
    w.part = "somebody"
    base = 26 if sit else 92
    turned(w, p(0, base), u, [(0, 36), (50, 40), (92, 26)], lambda t, g: tone, course=24, pane=25, thick=11)
    h = p(4, base + 132)
    ball_of(w, h, 38, u, GOLD, 21, 10)
    for e in (-1, 1):
        if sit:
            limb(w, [p(20, 34, e * 20), p(84, 44, e * 24), p(126, 6, e * 26)], 14, GOLD, 24)
        else:
            limb(w, [p(0, 92, e * 20), p(6, 46, e * 23), p(0, 6, e * 24)], 14, GOLD, 24)
        w.ring(h + W.unit(f + s * e * 0.36) * 41, W.unit(f + s * e * 0.36), 6, 9, 9, 6, RUBY, fill=0.95)
    if hat is not None:
        w.ring(h + u * 24, u, 50, 34, 10, 13, hat, face="axis", fill=0.95)
        turned(w, h + u * 28, u, [(0, 33), (30, 24)], lambda t, g: hat, course=26, pane=22, thick=10)
    return p


def upstairs(w):
    c, o, t = stand(0.9, 640, True)
    plain = w
    w = Big(plain, c, 1.12)
    # a deck chair
    w.part = "chair"
    f = W.unit(t - o * 0.2)
    s = np.cross(AXIS, f)
    p = lambda x, y, z: c + f * x + AXIS * y + s * z
    for e in (-1, 1):
        w.rod([p(-120, 6, e * 58), p(70, 128, e * 58)], 17, 17, 46, JADE, normal=s, fill=0.95)
        w.rod([p(110, 6, e * 58), p(-128, 190, e * 58)], 17, 17, 46, JADE, normal=s, fill=0.95)
    for k in range(7):
        q = k / 6
        for z in (-1, 0, 1):
            w.plate(p(74 - 190 * q, 116 - 90 * math.sin(math.pi * min(1, q * 1.25)) * (1 - q * 0.6) + 62 * q, z * 36), W.unit(AXIS + f * (q - 0.35)), s, (34, 10, 34), RUBY if z else GOLD)
    person(w, p(-26, 44, 0), AXIS, f, RUBY, True, JADE)
    parasol(w, c - o * 40 - f * 170, W.unit(AXIS - f * 0.10), 170, 0, (RUBY, JADE))
    c, o, t = stand(2.3, 610, True)
    w = Big(plain, c, 1.35)
    person(w, c, AXIS, W.unit(-o - t * 0.3), JADE, False, None)                       # looking down the hole
    c, o, t = stand(3.5, 660, True)
    w = Big(plain, c, 1.3)
    w.part = "towel"
    for x in range(-2, 3):
        for z in range(-1, 2):
            w.plate(c + t * x * 54 + o * z * 48 + AXIS * (16 + 0.36 * z * 48), W.unit(AXIS - o * 0.36), t, (45, 10, 50), RUBY if x % 2 else JADE)
    ball_of(w, c + t * 210 + AXIS * 62, 58, W.unit(AXIS + t * 0.4), JADE, 30, 11)       # a beach ball, on its way
    c, o, t = stand(4.9, 600, True)
    w = Big(plain, c, 1.0)
    w.part = "palm"
    pts = [c, c + AXIS * 110 + t * 14, c + AXIS * 210 + t * 52, c + AXIS * 280 + t * 110]
    limb(w, pts, 24, GOLD, 34)
    top = pts[-1]
    for k in range(8):
        g = math.tau * k / 8
        q = _x * math.cos(g) + _y * math.sin(g)
        w.rod([top, top + q * 76 + AXIS * 34, top + q * 150 + AXIS * 4, top + q * 196 - AXIS * 66], 46, 10, 40, JADE, normal=AXIS, taper=lambda x: 1 - 0.6 * x, fill=0.94)


def downstairs(w):
    c, o, t = stand(1.6, 560, False)
    plain = w
    w = Big(plain, c, 1.3)
    u = AXIS
    f = W.unit(t + o * 0.3)
    p = person(w, c + u * 10, u, f, RUBY, False, None)
    parasol(w, c + u * 96 - np.cross(u, f) * 66, u, 128, 1, (JADE, JADE))
    limb(w, [p(0, 170, -30), p(20, 140, -58), p(10, 150, -66)], 11, GOLD, 22)
    w.part = "bucket"
    turned(w, c + f * 130 + u * 14, u, [(0, 32), (74, 48)], lambda q, g: JADE if q < 0.7 else GOLD, course=24, pane=24, thick=10)
    c, o, t = stand(2.5, 600, False)
    w = Big(plain, c, 1.2)
    w.part = "castle"
    for x, z, tall in ((-1, -1, 120), (1, -1, 120), (-1, 1, 120), (1, 1, 120), (0, 0, 190)):
        q = c + t * x * 84 + o * z * 84
        turned(w, q + u * 4, u, [(0, 48 if tall < 150 else 56), (tall, 38 if tall < 150 else 46)], lambda a_, g: RUBY, course=32, pane=30, thick=12)
        for k in range(6):
            g = math.tau * k / 6
            w.rod([q + u * tall + (t * math.cos(g) + o * math.sin(g)) * 38, q + u * (tall + 30) + (t * math.cos(g) + o * math.sin(g)) * 38], 24, 13, 30, RUBY, normal=o, fill=0.95)
    w.rod([c + u * 190, c + u * 306], 11, 11, 38, GOLD, normal=o, fill=0.95)
    w.rod([c + u * 290, c + u * 290 + t * 76], 44, 9, 38, JADE, normal=o, taper=lambda x: 1 - 0.7 * x, fill=0.95)
    for (lo, r, i) in ((3.7, 560, 0), (5.2, 620, 1), (0.4, 640, 2)):                    # what has come down before
        c, o, t = stand(lo, r, False)
        w.part = "sunk"
        if i == 0:                                             # a clock face, half under
            n = W.unit(o * 0.5 + AXIS * 0.6 + t * 0.4)
            w.ring(c + AXIS * 44, n, 104, 32, 20, 18, JADE, fill=0.95)
            for k in range(12):
                g = math.tau * k / 12
                a_ = W.unit(np.cross(n, t))
                b_ = np.cross(n, a_)
                w.plate(c + AXIS * 44 + (a_ * math.cos(g) + b_ * math.sin(g)) * 78, n, a_ * math.cos(g) + b_ * math.sin(g), (13, 11, 26), GOLD)
            for g, long in ((0.5, 66), (2.2, 46)):
                w.rod([c + AXIS * 44, c + AXIS * 44 + (a_ * math.cos(g) + b_ * math.sin(g)) * long], 13, 11, 33, RUBY, normal=n, fill=0.95)
        elif i == 1:                                           # the last deck chair
            for e in (-1, 1):
                w.rod([c + t * e * 54, c + t * e * 54 + AXIS * 120 + o * 90], 17, 17, 46, JADE, normal=t, fill=0.95)
            for k in range(3):
                w.plate(c + AXIS * (46 + 32 * k) + o * (34 + 24 * k), W.unit(AXIS * 0.75 - o), t, (36, 10, 92), RUBY)
        else:                                                  # and a boot
            limb(w, [c + AXIS * 110, c + AXIS * 40, c + AXIS * 26 + t * 60], 32, RUBY, 30)


def frame(w):
    """Two boards, and four turned legs between them."""
    for e in (-1, 1):
        w.part = "board"
        for r, n, tone in ((70, 8, RUBY), (190, 18, GOLD), (310, 28, RUBY)):
            w.ring(AXIS * e * 1090, AXIS, r, 108, 26, n, tone if r != 190 else W.BLUE, face="axis", fill=0.95)
    for k in range(4):
        f = math.pi / 4 + math.pi / 2 * k
        o = _x * math.cos(f) + _y * math.sin(f)
        w.part = "leg"
        for i in range(26):
            z = -700 + 1400 * (i + 0.5) / 26
            r = 24 + 15 * math.sin(i * 1.05) ** 2 + (13 if i in (0, 12, 13, 25) else 0)
            out = max(glass(z) + 66, 745)
            if math.hypot(out, z) < 1125:
                w.ring(o * out + AXIS * z, AXIS, min(r, 40), 50, 14, 9, JADE if i % 13 in (0, 12) else RUBY, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    upstairs(w)
    downstairs(w)
    beach(w)
    falling(w)
    frame(w)
    w.part = "glass"
    zs = np.linspace(-930, 930, 37)
    for k in range(36):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 8) - glass(z - 8)) / 16
        n = int(round(math.tau * r / 104))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            shine = math.sin(2 * f + z / 420) + 0.6 * math.sin(5 * f - z / 300)
            if shine < 0.35:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            t = -_x * math.sin(f) + _y * math.cos(f)
            w.plate(o * (r + 12) + AXIS * z, W.unit(o - AXIS * slope), t, (36 * min(1.3, 0.5 + shine * 0.5) * math.hypot(1, min(1.5, abs(slope))), 11, math.tau * r / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the glass itself
        z = -430 + 860 * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        if abs(z) < 300 or i % 2:
            w.sow(o * (glass(z) - 6) + AXIS * z, -o, W.WATER)
    Q.first(w, "somebody", "parasol", "chair", "castle")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.12, 0.1) * 1150, at(0.0, 0.1) * 300, AXIS, 100),
    "beach": eye(stand(0.2, 560, True)[0] + AXIS * 230, stand(0.95, 660, True)[0] + AXIS * 120, AXIS, 92),
    "waist": eye(_x * -1080 + _y * 120 + AXIS * -120, AXIS * 60, AXIS, 100),
    "castle": eye(stand(2.05, 720, False)[0] + AXIS * 300, stand(2.45, 590, False)[0] + AXIS * 90, AXIS, 92),
    "umbrella": eye(stand(1.0, 760, False)[0] + AXIS * 260, stand(1.62, 560, False)[0] + AXIS * 130, AXIS, 88),
    "palm": eye(stand(4.2, 560, True)[0] + AXIS * 240, stand(4.95, 690, True)[0] + AXIS * 190, AXIS, 92),
}
PARTS = {"nucleus": "Books", "cytoplasm": ("Waiting", "funnel"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crab", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Gull", "element": "Charge", "count": 4},
    {"species": "Midge", "element": "Space", "count": 2},
    {"species": "Olm", "element": "Mass", "count": 3},
]
HIVES = []
