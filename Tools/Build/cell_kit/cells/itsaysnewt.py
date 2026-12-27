"""The inside of a cauldron, with three cooks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "itsaysnewt"
SEED = 719
NAME = "It Says Newt"
DESCRIPTION = "The inside of a cauldron, with three cooks. They have been doing this together for four hundred years and have never once agreed about the salt. It is nearly boiling. The carrots have gone in, and the onions, and somebody's boot. The recipe says newt. The newt, who is holding on to a carrot, has asked very politely if he might see the recipe, because he would like to know whether it says how many."
ORIGIN = {
    "maker": "cast in one piece for a village that was hungry, and borrowed, and never given back",
    "today": "things in a cell keep to their places; in here the whole of it goes round and comes up to the top",
    "needs": "a floor that is liquid, bubbles that rise through a cell and break, and a fire under it",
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


def loose(c, up, fwd):
    """Somewhere in the air: forward, up and across."""
    u = W.unit(up)
    f = W.unit(fwd - u * float(np.asarray(fwd) @ u))
    s = np.cross(u, f)
    return (lambda x, y, z=0.0: np.asarray(c, float) + f * x + u * y + s * z), f, u, s


LO, HI = -640.0, 330.0
TOP_ = 250.0                                                    # where the soup comes up to


def glass(z):
    """A pot, fat in the middle."""
    return 930 * math.sqrt(max(0.05, 1 - ((z + 60) / 900) ** 2)) + (30 * math.exp(-((z - 380) / 60) ** 2))


def pot(w):
    """Black iron. What shows is the fire on it."""
    w.part = "iron"
    zs = np.linspace(-800, 400, 25)
    for k in range(24):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 6) - glass(z - 6)) / 12
        n = max(8, int(round(math.tau * r / 98)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            glow = math.sin(2 * f + 0.4 * k) + 0.6 * math.sin(5 * f - 0.3 * k)
            if glow < -0.25 and z < 300:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            t = -_x * math.sin(f) + _y * math.cos(f)
            w.plate(o * r + AXIS * z, W.unit(o - AXIS * slope), t, (50 * math.hypot(1, min(1.6, abs(slope))) * 0.93, 16, math.tau * r / n * 0.93), W.BLUE)
    w.part = "rim"
    w.ring(AXIS * 418, AXIS, glass(400) + 26, 54, 46, 62, RUBY, fill=0.95)
    for e in (-1, 1):                                           # two ears for the hook
        w.rod([_x * e * (glass(330) + 22 + 92 * math.sin(g)) + _y * 105 * math.cos(g) + AXIS * 330 for g in np.linspace(0, math.pi, 9)], 34, 34, 38, RUBY, normal=AXIS, fill=0.94)


def fire(w):
    w.part = "flame"
    for k in range(34):
        f = math.tau * k / 34
        o = _x * math.cos(f) + _y * math.sin(f)
        t = -_x * math.sin(f) + _y * math.cos(f)
        z0 = -900 if k % 2 else -760
        tall = 330 + 150 * ((k * 5) % 7) / 7
        pts = []
        for i in range(8):
            z = z0 + tall * i / 7
            r = min(glass(max(-780, z)) + 78 if z > -780 else 560, math.sqrt(1140.0 ** 2 - z * z))
            if r < 520:
                r = 520
            pts.append(o * r + AXIS * z + t * 34 * math.sin(i * 1.1 + k))
        w.rod(pts, 62, 13, 40, GOLD if k % 2 else RUBY, normal=o, taper=lambda x: (1 - x) ** 0.7 * 0.9 + 0.1, fill=0.94)


def soup(w):
    """Going round."""
    w.part = "soup"
    for i in range(7):
        r = 500 + 58 * i
        n = int(round(math.tau * r / 74))
        for j in range(n):
            f = math.tau * j / n
            if math.sin(3 * f - 0.75 * i) < 0.15:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            t = -_x * math.sin(f) + _y * math.cos(f)
            z = TOP_ + 24 * math.sin(5 * f + i) - (560 - r) * 0.12
            w.plate(o * r + AXIS * z, W.unit(AXIS + o * 0.12 * math.cos(i)), W.unit(t + o * 0.18), (44, 12, 70), JADE if i % 2 else W.BLUE)


def witch(w, f0, i):
    """Four hundred years."""
    o = _x * math.cos(f0) + _y * math.sin(f0)
    c = o * 770 + AXIS * 550
    p, f, u, s = loose(c, AXIS - o * 0.35, -o)
    skin, hat = JADE, (RUBY, GOLD, RUBY)[i]
    w = Big(w, c, 1.25)
    w.part = "witch"
    ball_of(w, c, 92, u, skin, 31, 13)
    w.rod([p(100, -20), p(150, -34), p(190, -66)], 38, 34, 34, skin, normal=s, taper=lambda t: 1 - 0.62 * t, fill=0.95)       # the nose
    ball_of(w, p(158, -6, 12), 10, u, RUBY, 10, 8)
    w.rod([p(62, -92), p(98, -126), p(136, -120)], 44, 36, 30, skin, normal=s, taper=lambda t: 1 - 0.55 * t, fill=0.95)   # and the chin
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.48 + u * 0.10)
        w.ring(c + n * 113, n, 27, 16, 14, 12, GOLD, fill=0.95)
        w.ring(c + n * 115, n, 8, 16, 14, 5, RUBY, fill=0.95)
        for k in range(4):                                      # hair like a hedge
            w.rod([p(-10 - 22 * k, 34, e * 88), p(-20 - 24 * k, -50, e * (122 - 8 * k)), p(6 - 26 * k, -150, e * (112 - 8 * k))], 24, 13, 36, GOLD if hat != GOLD else RUBY, normal=s, taper=lambda t: 1 - 0.4 * t, fill=0.94)
    w.rod([c + W.unit(f - u * 0.62 + s * z) * 110 for z in (-0.42, -0.15, 0.15, 0.42)], 13, 11, 28, RUBY, normal=f, fill=0.95)
    w.part = "hat"
    for r, m in ((172, 32), (118, 22)):
        w.ring(p(-6, 88), u, r, 46, 14, m, hat, face="axis", fill=0.95)
    for k in range(6):
        t = (k + 0.5) / 6
        q = p(-6 - 74 * t * t, 100 + 190 * t)
        if np.linalg.norm(c + (q - c) * 1.25) > 1120:
            break
        w.ring(q, W.unit(u - f * 0.7 * t), 86 * (1 - t) + 12, 34, 13, max(6, int(18 * (1 - t))), JADE if k == 0 and hat != JADE else hat, fill=0.94)


def stir(w):
    """Widdershins. It was in the minutes."""
    o = _x * math.cos(0.35) + _y * math.sin(0.35)
    t = -_x * math.sin(0.35) + _y * math.cos(0.35)
    a_, b_ = o * 640 + t * 200 + AXIS * 500, o * 560 + t * 420 + AXIS * -380
    w.part = "spoon"
    g = W.unit(b_ - a_)
    w.rod([a_ - g * 90, b_], 40, 34, 54, GOLD, normal=o, fill=0.95)
    n = W.unit(o - g * float(o @ g))
    v = np.cross(g, n)
    for x in range(-2, 3):
        for y in range(5):
            if math.hypot(x / 2.4, (y - 2) / 2.6) < 1:
                w.plate(b_ + g * (30 + 46 * y) + v * 46 * x + n * 10 * (x * x + (y - 2) ** 2) * 0.8, W.unit(n - v * x * 0.3 - g * (y - 2) * 0.3), g, (44, 18, 44), GOLD)
    w.part = "hand"
    for k in range(4):
        q = a_ + g * (12 + 30 * k)
        w.ring(q, g, 42, 25, 14, 11, JADE, fill=0.95)
    limb(w, [a_ + g * 60, a_ + g * 20 + o * 120 + AXIS * 60, a_ + o * 210 + AXIS * 70], 34, RUBY, 34)


def newt(w):
    """How many?"""
    f0 = 3.5
    o = _x * math.cos(f0) + _y * math.sin(f0)
    t = -_x * math.sin(f0) + _y * math.cos(f0)
    c = o * 660 + AXIS * (TOP_ + 40)
    p, f, u, s = loose(c, AXIS, -o * 0.4 + t)
    w.part = "carrot"
    ax = W.unit(f * 0.25 + s)
    turned(w, p(40, -60) - ax * 250, ax, [(0, 14), (130, 46), (330, 74), (420, 70), (440, 30)], lambda x, q: GOLD, course=38, pane=36, thick=13)
    for k in range(5):
        g = -0.9 + 0.45 * k
        b_ = p(40, -60) + ax * 188
        w.rod([b_, b_ + ax * 90 + u * 70 * math.sin(g) + f * 60 * math.cos(g * 2), b_ + ax * 170 + u * 150 * math.sin(g)], 28, 11, 34, JADE, normal=f, taper=lambda x: 1 - 0.4 * x, fill=0.94)
    w = Big(w, c, 1.5)
    w.part = "newt"
    limb(w, [p(-60, -40), p(-16, 26), p(4, 84)], 32, RUBY, 24)
    ball_of(w, p(16, 128), 40, u, RUBY, 21, 11)
    w.rod([p(36, 118), p(82, 112)], 48, 26, 32, RUBY, normal=u, taper=lambda x: 1 - 0.3 * x, fill=0.95)
    for e in (-1, 1):
        ball_of(w, p(30, 158, e * 25), 17, u, GOLD, 13, 9)
        ball_of(w, p(44, 162, e * 27), 6, u, JADE, 7, 6)
        limb(w, [p(0, 76, e * 28), p(38, 58, e * 46), p(66, 22, e * 40)], 11, RUBY, 21)
        for g in (-1, 0, 1):
            w.rod([p(66, 18, e * 40), p(84, -2, e * 40 + 16 * g)], 9, 8, 22, RUBY, normal=u, fill=0.95)
    limb(w, [p(-60, -40), p(-130, -50, 20), p(-190, -34, -20), p(-250, -44, 10)], 18, RUBY, 25)
    for k in range(6):                                          # his best crest
        w.rod([p(-52 + 13 * k, -4 + 26 * k), p(-78 + 13 * k, 10 + 27 * k)], 22, 8, 27, GOLD, normal=s, taper=lambda x: 1 - 0.7 * x, fill=0.95)


def vegetables(w):
    """And somebody's boot."""
    for i, (f0, r, z) in enumerate(((1.2, 660, 60), (2.6, 720, -200), (4.6, 700, -60), (5.5, 640, -330))):
        o = _x * math.cos(f0) + _y * math.sin(f0)
        c = o * r + AXIS * z
        p, f, u, s = loose(c, AXIS + o * math.sin(i * 2.0) * 0.8, np.cross(AXIS, o))
        if i % 2 == 0:
            w.part = "onion"
            turned(w, p(0, -78), u, [(0, 16), (24, 66), (76, 92), (128, 60), (160, 18), (204, 10)], lambda x, q: RUBY if int(math.degrees(q) / 24) % 2 else JADE, course=27, pane=32, thick=12)
        elif i == 1:
            w.part = "boot"
            limb(w, [p(0, 150), p(0, 70), p(4, 0)], 56, RUBY, 32)
            limb(w, [p(4, -34), p(70, -44), p(140, -52)], 44, RUBY, 30)
            for k in range(4):
                w.rod([p(56, 120 - 34 * k, -34), p(62, 112 - 34 * k, 34)], 11, 10, 30, GOLD, normal=f, fill=0.95)
            for k in range(6):
                w.plate(p(-34 + 40 * k, -96), u, f, (84, 18, 37), GOLD)
        else:
            w.part = "bone"
            w.rod([p(0, -110), p(0, 110)], 34, 30, 44, JADE, normal=f, fill=0.95)
            for e in (-1, 1):
                for g in (-1, 1):
                    ball_of(w, p(0, e * 124, g * 28), 34, u, JADE, 21, 11)


def bubbles(w):
    """It is nearly boiling."""
    w.part = "bubble"
    for k in range(34):
        f = 2.39996 * k
        t = (k * 0.61803) % 1
        z = -640 + 1080 * t
        r = min(glass(min(330, max(-700, z))) - 120, 540 + 260 * ((k * 0.377) % 1))
        big = 22 + 62 * t * (0.5 + 0.5 * ((k * 0.29) % 1))
        c = (_x * math.cos(f) + _y * math.sin(f)) * max(r, 480 if abs(z) < 400 else 200) + AXIS * z
        if np.linalg.norm(c) < 450 + big:
            continue
        n = max(7, int(math.tau * big / 26))
        tone = (JADE, GOLD, RUBY)[k % 3]
        w.ring(c, AXIS, big, 9, 10, n, tone, fill=0.93)
        w.ring(c, W.unit(_x * math.cos(f) + _y * math.sin(f)), big, 9, 10, n, tone, fill=0.93)


def cut(d, more=0.0):
    return False


def build(w):
    for i, f in enumerate((0.75, 2.75, 4.85)):
        witch(w, f, i)
    stir(w)
    newt(w)
    vegetables(w)
    bubbles(w)
    soup(w)
    pot(w)
    fire(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "newt", "witch", "hat", "spoon", "hand", "carrot", "boot", "onion")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


WHO = [(_x * math.cos(f) + _y * math.sin(f)) * 770 + AXIS * 550 for f in (0.75, 2.75, 4.85)]
SHOTS = {
    "whole": eye(at(0.0, 1.75) * 760 + AXIS * 620, at(0.0, 4.4) * 420 + AXIS * 400, AXIS, 104),
    "witch": eye(at(0.0, 1.9) * 420 + AXIS * 480, WHO[1], AXIS, 92),
    "newt": eye(at(0.0, 4.05) * 620 + AXIS * 480, at(0.0, 3.5) * 660 + AXIS * 330, AXIS, 88),
    "stir": eye(at(0.0, 0.1) * 640 + AXIS * -100, at(0.0, 0.95) * 700 + AXIS * -60, AXIS, 98),
    "below": eye(at(0.0, 2.1) * 560 + AXIS * -330, at(0.0, 2.9) * 700 + AXIS * -160, AXIS, 98),
    "fire": eye(at(0.0, 5.2) * 330 + AXIS * -480, at(0.0, 5.9) * 820 + AXIS * -480, AXIS, 100),
    "surface": eye(at(0.0, 5.75) * 660 + AXIS * 400, at(0.0, 4.3) * 640 + AXIS * 330, AXIS, 98),
}
PARTS = {"nucleus": "Gears", "cytoplasm": ("Tadpole", "clumps"), "sky": "Wizards"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Salamander", "element": "Mass", "count": 4},
    {"species": "TreeFrog", "element": "Time", "count": 4},
    {"species": "Squirrel", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
