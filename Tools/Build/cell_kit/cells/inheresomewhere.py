"""The inside of a handbag, while its owner looks for something."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "inheresomewhere"
SEED = 673
NAME = "In Here Somewhere"
DESCRIPTION = "The inside of a handbag, while its owner looks for her glasses. Everything is in here. There are the keys, and the other keys, and a lipstick, a sandwich, a comb, a receipt as long as a street, and a spanner that she has needed twice. The hand has been all the way round and has come back with a mint. The glasses are on top of her head."
ORIGIN = {
    "maker": "stitched by somebody who was asked for one with plenty of pockets, and gave it one, and lost the pattern",
    "today": "a cell is made with nothing in it that is not wanted; nobody has ever turned this one out",
    "needs": "a wall that is soft and sewn in diamonds, and an opening that can be done up",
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


AX, AY, AZ = 1105.0, 890.0, 1060.0                              # it is a flat sort of bag


def skin(d):
    """The lining in a direction: where it is, and which way it faces."""
    a, b, c = float(d @ _x), float(d @ _y), float(d @ AXIS)
    r = 1 / math.sqrt((a / AX) ** 2 + (b / AY) ** 2 + (c / AZ) ** 2)
    return d * r, W.unit(_x * a / AX ** 2 + _y * b / AY ** 2 + AXIS * c / AZ ** 2)


def slot(x):
    """Half the width of the opening, along the top. It is done up at one end."""
    t = (x + 90) / 830
    return 300 * math.sqrt(max(0.0, 1 - t * t)) if abs(t) < 1 else 0.0


def lid(x, y):
    """A point on the top of the bag."""
    return _x * x + _y * y + AXIS * AZ * math.sqrt(max(0.0, 1 - (x / AX) ** 2 - (y / AY) ** 2))


def lining(w):
    """Sewn in diamonds, with a button where the lines cross."""
    rows, n = 24, 40
    for k in range(rows):
        la = -1.32 + 2.70 * (k + 0.5) / rows
        for j in range(n):
            if math.cos(la) < 0.5 and j % 2 or math.cos(la) < 0.26 and j % 4:
                continue
            wide = math.tau * math.cos(la) / n * (4 if math.cos(la) < 0.26 else 2 if math.cos(la) < 0.5 else 1)
            f = math.tau * (j + 0.5) / n
            q, m = skin(at(la, f))
            if float(q @ AXIS) > 400 and abs(float(q @ _y)) < slot(float(q @ _x)) + 44:
                continue
            a, b = (j + k) % 8, (j - k) % 8
            seam = a == 0 or b == 0
            puff = 0 if seam else 26 * min(1.0, min(a, 8 - a, b, 8 - b) / 3)
            stud = a == 0 and b == 0
            if seam and not stud:
                continue                                        # the stitching: the dark shows along it
            w.part = "stud" if stud else "lining"
            L = np.linalg.norm(q)
            w.plate(q + m * (puff - 14), m, W.unit(np.cross(m, np.cross(AXIS, m))), (wide * L * 0.92, 14, 2.70 / rows * L * 0.92), GOLD if stud else W.BLUE)


def zip_(w):
    """Every tooth of it."""
    w.part = "zip"
    xs = np.linspace(-900, 730, 52)
    for e in (-1, 1):
        for i, x in enumerate(xs):
            y = e * slot(x) + (6 * e if slot(x) else 0) + (13 if i % 2 else -13) * (slot(x) < 40)
            q = lid(x, y)
            m = W.unit(_x * x / AX ** 2 + _y * y / AY ** 2 + AXIS * float(q @ AXIS) / AZ ** 2)
            if slot(x) < 1 and e < 0:
                continue
            w.plate(q - m * 6, m, np.cross(m, _x), (20, 22, 52), GOLD)
        w.rod([lid(x, e * (slot(x) + 40)) for x in np.linspace(-900, 720, 26)], 46, 12, 62, JADE, normal=AXIS, fill=0.94)
    q = lid(-905, 0)
    w.part = "pull"
    w.rod([lid(-930, 0) * 0.985, lid(-850, 0) * 0.985], 74, 26, 40, GOLD, normal=q / np.linalg.norm(q), fill=0.95)
    w.rod([lid(-900, 0) * 0.965, lid(-900, 0) * 0.965 - AXIS * 130 + _x * 60], 38, 13, 38, RUBY, normal=_x, fill=0.95)


def hand(w):
    """Second time round."""
    w = Big(w, _x * 200 + _y * 30 + AXIS * 1020, 1.2)
    w.part = "arm"
    for k in range(3):
        w.ring(_x * (230 - 26 * k) + _y * 30 + AXIS * (1010 - 62 * k), W.unit(AXIS - _x * 0.4), 82 - 5 * k, 58, 15, 15, GOLD, fill=0.94)
    for k in range(2):
        w.part = "bangle"
        w.ring(_x * (218 - 26 * k) + _y * 30 + AXIS * (978 - 56 * k), W.unit(AXIS - _x * (0.2 + 0.3 * k)), 108, 17, 17, 22, (JADE, RUBY)[k], fill=0.95)
    w.part = "hand"
    c = _x * 120 + _y * 30 + AXIS * 806
    up = W.unit(AXIS - _x * 0.45)
    for i in range(4):                                          # the back of it
        for j in range(-2, 3):
            for e in (-1, 1):
                w.plate(c + up * (54 - 40 * i) + _y * j * 37 + np.cross(up, _y) * e * 26, np.cross(up, _y) * e, up, (35, 14, 38), GOLD)
    reach = [(-0.9, -96, 1.0), (-0.32, -40, 1.16), (0.22, 18, 1.1), (0.75, 74, 0.86)]
    for k, (a_, y, long) in enumerate(reach):
        b = c - up * 100 + _y * y
        g1 = W.unit(-up * 0.75 - _x * 0.65 + _y * a_ * 0.6)
        g2 = W.unit(-up * 0.35 - _x * 0.95 + _y * a_ * 0.5) if k != 1 else W.unit(-up * 1.0 - _x * 0.2)
        pts = [b, b + g1 * 78 * long, b + g1 * 78 * long + g2 * 74 * long, b + g1 * 78 * long + g2 * 74 * long + W.unit(g2 - AXIS * 0.5) * 48 * long]
        w.part = "hand"
        limb(w, pts, 21, GOLD, 27)
        w.part = "nail"
        g = W.unit(pts[-1] - pts[-2])
        w.rod([pts[-1] - g * 14 + np.cross(g, _y) * 20, pts[-1] + g * 40 + np.cross(g, _y) * 12], 30, 11, 26, RUBY, normal=np.cross(g, _y), taper=lambda t: 1 - 0.5 * t, fill=0.95)
        if k == 2:
            w.part = "bangle"
            w.ring(pts[0] * 0.45 + pts[1] * 0.55, W.unit(pts[1] - pts[0]), 28, 14, 10, 9, JADE, fill=0.95)
    w.part = "hand"
    limb(w, [c - _x * 30 - up * 10 + _y * -100, c - _x * 120 - up * 80 + _y * -132, c - _x * 190 - up * 122 + _y * -96], 23, GOLD, 28)


def key(w, c, u, n, k, tone):
    s = np.cross(u, n)
    w.ring(c, n, 34 * k, 17 * k, 14, 13, tone, fill=0.95)
    w.rod([c - u * 38 * k, c - u * 168 * k], 18 * k, 14, 32, tone, normal=n, fill=0.95)
    for y in (-118, -152):
        w.rod([c + u * y * k, c + u * y * k + s * 40 * k], 17 * k, 13, 38, tone, normal=n, fill=0.95)


def keys(w):
    p, f, u, s = loose(_x * 740 + _y * 60 + AXIS * 250, AXIS + _y * 0.2, -_x)
    w = Big(w, p(0, 0), 1.45)
    w.part = "keys"
    w.ring(p(0, 60), f, 76, 13, 13, 22, GOLD, fill=0.95)
    for k, a_ in enumerate((-0.85, -0.25, 0.35, 0.95)):
        g = W.unit(u * math.cos(a_) + s * math.sin(a_))
        key(w, p(10 * (k - 1.5), 60) - g * 108, g, W.unit(f + s * 0.3 * (k - 1.5)), 1.05, JADE if k == 1 else GOLD)
    ball_of(w, p(0, 172), 36, u, RUBY, 21, 11)


def lipstick(w):
    p, f, u, s = loose(_x * -720 + _y * -170 + AXIS * -210, AXIS * 0.75 + _x * 0.35 - _y * 0.45, _x)
    w = Big(w, p(0, 0), 1.7)
    w.part = "lipstick"
    turned(w, p(0, -130), u, [(0, 52), (96, 52)], lambda t, q: JADE, course=32, pane=27, thick=12)
    turned(w, p(0, -30), u, [(0, 41), (52, 41)], lambda t, q: GOLD, course=26, pane=22, thick=11)
    for k in range(5):
        for j in range(9):
            g = math.tau * j / 9
            o = f * math.cos(g) + s * math.sin(g)
            y = 36 + 27 * k
            if y > 116 + 46 * math.cos(g):
                continue
            w.plate(p(0, y) + o * 31, o, u, (21, 11, 25), RUBY)
    for j in range(-1, 2):
        w.plate(p(j * 20, 128 + 26 * j * 0.9), W.unit(u - f * 0.95), s, (28, 11, 50 - 14 * abs(j)), RUBY)


def sandwich(w):
    """From Tuesday."""
    p, f, u, s = loose(_x * 560 + _y * -330 + AXIS * -520, AXIS + _x * 0.35 + _y * 0.3, _y)
    w = Big(w, p(0, 0), 1.7)
    w.part = "sandwich"
    for y, tone, big in ((-54, JADE, 1.0), (-22, RUBY, 1.12), (0, GOLD, 1.18), (22, RUBY, 1.08), (54, JADE, 1.0)):
        for i in range(6):
            for j in range(6 - i):
                if abs(y) < 30 and 0 < j < 5 - i and 0 < i:
                    continue
                w.plate(p((-70 + 42 * i) * big, y, (-105 + 42 * j + 21 * i) * big), u, f, (39 * big, 26 if abs(y) > 30 else 15, 39 * big), tone)


def comb(w):
    p, f, u, s = loose(_x * -470 + _y * 420 + AXIS * -500, AXIS * 0.6 + _x * 0.8, -_y)
    w = Big(w, p(0, 0), 1.35)
    w.part = "comb"
    w.rod([p(0, 26 * math.sin(math.pi * t), -230 + 460 * t) for t in np.linspace(0, 1, 11)], 46, 18, 44, RUBY, normal=f, fill=0.95)
    for k in range(17):
        if k in (6, 11):
            continue
        z = -216 + 27 * k
        w.rod([p(0, -6, z), p(0, -122, z)], 13, 12, 38, RUBY, normal=f, taper=lambda t: 1 - 0.4 * t, fill=0.95)


def receipt(w):
    """It comes to four pounds ten."""
    w.part = "receipt"
    pts = []
    for k in range(64):
        t = k / 63
        g = 2.2 + 5.4 * t
        r = 640 + 90 * math.sin(3.1 * g)
        pts.append(_x * math.cos(g) * r * 1.16 + _y * math.sin(g) * r * 0.93 + AXIS * (-330 + 620 * t + 70 * math.sin(2 * g)))
    for k in range(len(pts) - 1):
        a_, b_ = pts[k], pts[k + 1]
        c, go = (a_ + b_) / 2, W.unit(b_ - a_)
        m = W.unit(c - go * float(c @ go))
        m = W.unit(m + np.cross(go, m) * 0.5 * math.sin(k * 0.35))
        v = np.cross(go, m)
        for x in (-1, 0, 1):
            w.plate(c + v * x * 42, m, go, (39, 9, np.linalg.norm(b_ - a_) * 0.90), RUBY if x == (k % 3) - 1 and k % 2 else JADE)


def spanner(w):
    """You would be surprised."""
    p, f, u, s = loose(_x * -640 + _y * -90 + AXIS * 430, _x * 0.7 + AXIS * 0.5 + _y * 0.2, _y)
    w = Big(w, p(0, 0), 1.5)
    w.part = "spanner"
    w.rod([p(0, -150), p(0, 120)], 40, 22, 44, JADE, normal=f, fill=0.95)
    w.ring(p(0, -196), f, 50, 24, 24, 14, JADE, fill=0.95)
    for k in range(9):
        g = 0.75 + (math.tau - 1.5) * k / 8
        w.plate(p(0, 178) + (u * math.cos(g) + s * math.sin(g)) * 52, W.unit(u * math.cos(g) + s * math.sin(g)), np.cross(f, u * math.cos(g) + s * math.sin(g)), (24, 34, 31), JADE)


def phone(w):
    """Fourteen calls. They are all from her, looking for it."""
    p, f, u, s = loose(_x * 250 + _y * 560 + AXIS * -480, AXIS * 0.8 + _x * 0.4, -_y + AXIS * 0.3)
    w = Big(w, p(0, 0), 1.5)
    w.part = "phone"
    for x in range(-2, 3):
        for y in range(-4, 5):
            edge = abs(x) == 2 or abs(y) == 4
            lit = abs(x) < 2 and (abs(y - 1) + abs(x) == 1 or (x, y) == (0, -2))
            w.plate(p(4 if edge else 0, y * 36, x * 36), f, u, (34, 24 if edge else 14, 34), RUBY if edge else GOLD if lit else JADE)


def purse(w):
    p, f, u, s = loose(_x * 330 + _y * 560 + AXIS * 330, AXIS * 0.9 - _x * 0.2, -_y)
    w = Big(w, p(0, 0), 1.45)
    w.part = "purse"
    ball_of(w, p(0, -40), 96, u, RUBY, 30, 12, skip=lambda o: float(o @ u) > 0.62)
    w.rod([p(0, 40, -84), p(26, 62, 0), p(0, 40, 84)], 17, 15, 34, GOLD, normal=u, fill=0.95)
    w.rod([p(0, 40, -84), p(-60, 92, 0), p(0, 40, 84)], 17, 15, 34, GOLD, normal=u, fill=0.95)
    for e in (-1, 1):
        ball_of(w, p(24 if e > 0 else -62, 80 if e > 0 else 112, e * 9), 15, u, GOLD, 13, 9)
    w.part = "coin"
    for k in range(9):
        q = p(60 + 34 * k, 30 - 40 * k + 12 * k * math.sin(k), 60 * math.sin(k * 1.9))
        n = W.unit(f * math.cos(k) + u * math.sin(k * 1.7) + s * 0.5)
        w.ring(q, n, 26, 17, 12, 11, GOLD, fill=0.95)
        w.ring(q, n, 9, 15, 10, 6, JADE if k % 3 == 0 else GOLD, face="axis", fill=0.95)


def mints(w):
    """What the hand came back with, the first time."""
    p, f, u, s = loose(_x * 60 + _y * -650 + AXIS * 180, _x + AXIS * 0.35, _y)
    w = Big(w, p(0, 0), 1.2)
    w.part = "mint"
    for k in range(9):
        tilt = 0.0 if k < 7 else 0.6 * (k - 6)
        c = p(0, -150 + 40 * k + (30 * (k - 6) if k > 6 else 0), 34 * max(0, k - 6))
        w.ring(c, W.unit(u + s * tilt), 58, 30, 24, 15, JADE if k < 5 else GOLD, fill=0.95)
        if k >= 5:
            w.ring(c, W.unit(u + s * tilt), 30, 26, 22, 9, GOLD, face="axis", fill=0.95)
    w.part = "foil"
    for k in range(20):
        g = 0.55 * k
        w.plate(p(0, 60 + 5.5 * k) + (f * math.cos(g) + s * math.sin(g)) * (66 + 4 * k), W.unit(f * math.cos(g) + s * math.sin(g)), W.unit(np.cross(u, f * math.cos(g) + s * math.sin(g)) + u * 0.3), (38, 9, 36 + 2 * k), RUBY)


def cut(d, more=0.0):
    return False


def build(w):
    hand(w)
    for f in (keys, lipstick, sandwich, comb, spanner, phone, purse, mints, receipt, zip_, lining):
        f(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(40):                                        # the bag is flat, so they hang on the lining itself
        d = at(-0.7 + 1.1 * i / 39, 2.4 * i)
        q, m = skin(d)
        w.sow(q - m * 26, -m, W.WATER)
    Q.first(w, "nail", "bangle", "keys", "coin", "comb", "spanner", "lipstick")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(_x * -640 + _y * -250 + AXIS * 330, _x * 330 + _y * 90 + AXIS * 560, AXIS, 108),
    "hand": eye(_x * -330 + _y * -420 + AXIS * 660, _x * 60 + _y * 20 + AXIS * 780, AXIS, 92),
    "keys": eye(_x * 430 + _y * -300 + AXIS * 420, _x * 760 + _y * 120 + AXIS * 230, AXIS, 92),
    "lipstick": eye(_x * -520 + _y * -480 + AXIS * 140, _x * -710 + _y * -160 + AXIS * -190, AXIS, 92),
    "purse": eye(_x * -160 + _y * 520 + AXIS * 480, _x * 330 + _y * 540 + AXIS * 270, AXIS, 92),
    "bottom": eye(_x * -120 + _y * -470 + AXIS * -480, _x * 420 + _y * -130 + AXIS * -560, AXIS, 100),
    "spanner": eye(_x * -330 + _y * 400 + AXIS * 480, _x * -640 + _y * -90 + AXIS * 430, AXIS, 92),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Dust", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
