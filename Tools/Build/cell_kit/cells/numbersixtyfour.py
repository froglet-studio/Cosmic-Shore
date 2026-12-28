"""A house, just after the wrecking ball came in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "numbersixtyfour"
SEED = 773
NAME = "It Was Number Sixty-Four"
DESCRIPTION = "The inside of a tall thin house, a moment after the wrecking ball came in. Nobody was expecting it. There is a gentleman in the bath on the second floor, who is still holding the duck. There is a cat, who was already leaving. Outside the hole stands the foreman with a piece of paper, and the paper says to knock down number forty-six, and he has just turned it the other way up, and then back."
ORIGIN = {
    "maker": "built by a careful man, brick by brick, to last",
    "today": "the core of a cell has always been there; this one arrived about a second ago",
    "needs": "a wall with a hole in it, and the wall itself still in the air",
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


HOLE = at(0.16, 1.25)
LO, HI = -520.0, 560.0
OUT, SIDE = _x * math.cos(1.25) + _y * math.sin(1.25), -_x * math.sin(1.25) + _y * math.cos(1.25)


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def glass(z):
    return 965.0


def torn(d):
    """How far inside the hole a direction is. Bricks do not break in a circle."""
    u, v = W.tangent_pair(HOLE)
    x, y = float(d @ u), float(d @ v)
    f = math.atan2(y, x)
    return 0.56 + 0.05 * math.sin(5 * f) + 0.04 * math.sin(11 * f + 1) - angle(d, HOLE)


def house(w):
    """Wallpaper."""
    zs = np.linspace(-600, 640, 21)
    for k in range(20):
        z = (zs[k] + zs[k + 1]) / 2
        n = 62
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o, t = round_(f)
            d = W.unit(o * 965 + AXIS * z)
            if torn(d) > 0:
                continue
            if 13 <= k <= 16 and (j // 3) % 5 == 0 or 4 <= k <= 7 and (j // 3) % 5 == 2:
                continue                                        # windows
            rim = torn(d) > -0.10
            stripe = k > 9 and (j // 2) % 4 == 1
            dado = k == 1
            tone = JADE if rim else RUBY if dado else W.BLUE
            w.part = "rim" if rim else "stripe" if stripe or dado else "wall"
            w.plate(o * 965 + AXIS * z, o, t, (57, 24 if rim else 14, math.tau * 965 / n * 0.93), GOLD if stripe and not rim else tone)


def storeys(w):
    """What there was to stand on."""
    w.part = "boards"
    for z, r0 in ((-600, 560), (30, 700)):
        for i in range(8):
            r = r0 + 58 * i
            if r > 925:
                break
            n = int(round(math.tau * r / 110))
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                o, t = round_(f)
                if angle(W.unit(o * r + AXIS * z), HOLE) < 0.62 or (z > 0 and r < 745 and (j * 7) % 3 == 0):
                    continue
                w.plate(o * r + AXIS * z, AXIS, o, (math.tau * r / n * 0.93, 15, 53), W.BLUE if (i + j) % 4 else JADE)


def bricks(w):
    """They have not come down yet."""
    w.part = "brick"
    u, v = W.tangent_pair(HOLE)
    for k in range(120):
        f = 2.39996 * k
        t = (k * 0.61803) % 1
        spread = 0.16 + 0.62 * math.sqrt((k * 0.377) % 1)
        d = W.unit(HOLE + (u * math.cos(f) + v * math.sin(f)) * math.tan(spread * (1.15 - 0.4 * t)))
        c = d * (520 + 470 * t)
        g = W.unit(W.fibonacci(120)[(k * 31) % 120] + d * 0.2)
        w.plate(c, g, W.tangent_pair(g)[0], (30, 24, 56), RUBY if k % 4 else JADE)
    w.part = "chain"                                            # and it is still attached to something
    a_, b_ = W.unit(HOLE + AXIS * 0.9) * 478, HOLE * 800 + AXIS * 480
    for k in range(9):
        q = a_ + (b_ - a_) * (k + 0.5) / 9
        g = W.unit(b_ - a_)
        n = W.tangent_pair(g)[k % 2]
        w.rod([q + g * 40 * math.cos(x) + np.cross(g, n) * 23 * math.sin(x) for x in np.linspace(0, math.tau, 11)[:-1]], 14, 14, 22, GOLD, normal=n, fill=0.95, closed=True)


def crack(w):
    """In the ball. It was a well built house."""
    w.part = "crack"
    pts = [at(0.95 - 0.23 * k, 1.25 + 0.17 * (-1) ** k + 0.03 * k) * 458 for k in range(9)]
    w.rod(pts, 24, 20, 40, GOLD, normal=OUT, fill=0.95)


def bath(w):
    """Second floor."""
    o, t = round_(4.05)
    c = o * 810 + AXIS * 112
    p, f, u, s = loose(c, AXIS, -o * 0.35 + t)
    w.part = "bath"
    for a in range(5):
        for b in range(22):
            g = math.tau * (b + 0.5 * (a % 2)) / 22
            y = -52 + 34 * a
            k = 0.72 + 0.09 * a
            q = lambda x, k=k, y=y: p(190 * k * math.cos(x), y, 98 * k * math.sin(x))
            along = W.unit(q(g + 0.01) - q(g))
            w.plate(q(g), W.unit(np.cross(along, u)), along, (31, 13, np.linalg.norm(q(g + 0.143) - q(g - 0.143)) * 0.92), JADE)
    for e in (-1, 1):
        for x in (-110, 110):
            ball_of(w, p(x, -72, e * 52), 17, u, GOLD, 14, 9)
    w.part = "foam"
    for k in range(13):
        ball_of(w, p(-120 + 22 * k, 92 + 8 * math.sin(2 * k), 46 * math.sin(2.4 * k)), 24 + 7 * (k % 3), u, W.BLUE, 20, 9)
    w = Big(w, p(-96, 110), 1.3)
    w.part = "gentleman"
    ball_of(w, p(-96, 166), 46, u, GOLD, 23, 12)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.12)
        w.ring(p(-96, 166) + n * 58, n, 15, 12, 11, 9, JADE, fill=0.95)
        w.ring(p(-96, 166) + n * 60, n, 5, 12, 10, 4, RUBY, fill=0.95)
        w.rod([p(-46, 146, e * 5), p(-42, 138, e * 24), p(-56, 144, e * 42)], 13, 11, 18, RUBY, normal=f, fill=0.95)
    w.ring(p(-48, 128), f, 10, 11, 10, 6, RUBY, fill=0.95)
    ball_of(w, p(-104, 196), 50, u, RUBY, 23, 11, skip=lambda x: float(x @ u) < 0.15)       # a shower cap
    limb(w, [p(-90, 104, 52), p(-30, 116, 70), p(0, 172, 62)], 15, GOLD, 24)
    limb(w, [p(-90, 104, -52), p(-60, 60, -84), p(-10, 60, -84)], 15, GOLD, 24)
    w.part = "duck"
    ball_of(w, p(4, 212, 62), 30, u, GOLD, 18, 10)
    ball_of(w, p(20, 252, 62), 20, u, GOLD, 14, 9)
    w.rod([p(38, 252, 62), p(60, 248, 62)], 20, 9, 20, RUBY, normal=u, fill=0.95)


def cat(w):
    """Already leaving."""
    o, t = round_(3.05)
    c = o * 700 + AXIS * -330
    f = W.unit(-t + AXIS * 0.30)
    p, f, u, s = loose(c, AXIS - f * 0.3, f)
    w = Big(w, c, 1.35)
    w.part = "cat"
    limb(w, [p(-100, -10), p(0, 14), p(92, 8)], 44, RUBY, 30)
    ball_of(w, p(138, 46), 48, u, RUBY, 24, 12)
    for e in (-1, 1):
        w.rod([p(134, 86, e * 28), p(136, 128, e * 38)], 32, 13, 22, RUBY, normal=f, taper=lambda x: 1 - 0.75 * x, fill=0.95)
        n = W.unit(f + s * e * 0.45 + u * 0.12)
        w.ring(p(138, 46) + n * 60, n, 14, 12, 11, 8, GOLD, fill=0.95)
        limb(w, [p(72, -10, e * 26), p(150, -56, e * 32), p(206, -48, e * 34)], 14, RUBY, 24)
        limb(w, [p(-86, -20, e * 26), p(-160, -70, e * 34), p(-222, -78, e * 34)], 15, RUBY, 24)
    pts = [p(-110, 4), p(-160, 50), p(-176, 120), p(-168, 190)]
    w.rod(pts, 46, 44, 28, RUBY, normal=s, fill=0.94)


def rooms(w):
    """Nothing was put away."""
    o, t = round_(5.3)                                          # breakfast
    c = o * 760 + AXIS * -510
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "table"
    for r, m in ((122, 26), (76, 16), (32, 8)):
        w.ring(p(0, 60), u, r, 42, 14, m, JADE, face="axis", fill=0.95)
    w.rod([p(0, 46), p(0, -66)], 28, 28, 40, JADE, normal=f, fill=0.95)
    turned(w, p(30, 72, 40), u, [(0, 24), (26, 40), (52, 36), (66, 14)], lambda x, q: GOLD, course=20, pane=22, thick=10)
    w.ring(p(-34, 74, -46), u, 34, 18, 11, 11, RUBY, face="axis", fill=0.95)
    ball_of(w, p(-34, 88, -46), 14, u, GOLD, 12, 8)
    for e in (-1, 1):
        for y in range(4):
            w.plate(p(0, 20 + 42 * y, e * 196), s, u, (84, 14, 39), RUBY)
        for x in range(2):
            w.plate(p(-22 + 44 * x, -2, e * 172), u, f, (44, 13, 40), RUBY)
    o, t = round_(5.0)                                          # the piano, upstairs, and one note of it
    c = o * 850 + AXIS * 150
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "piano"
    for x in range(-3, 4):
        for y in range(5):
            w.plate(p(20, -84 + 48 * y, x * 46), f, u, (43, 16, 45), RUBY)
        w.plate(p(66, 0, x * 46), u, f, (43, 14, 62), GOLD if x % 2 else JADE)
        w.plate(p(-20, 160, x * 46), u, f, (43, 14, 74), RUBY)
    o, t = round_(3.35)                                         # a clock, which has stopped
    c = o * 880 + AXIS * 200
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "tallclock"
    for y in range(7):
        for z in (-1, 0, 1):
            w.plate(p(0, -140 + 50 * y, z * 44), f, u, (41, 16, 47), GOLD if y > 4 else RUBY)
    w.ring(p(22, 134), f, 52, 15, 13, 14, JADE, fill=0.95)
    w.rod([p(24, 134), p(24, 172, 8)], 9, 10, 24, JADE, normal=f, fill=0.95)
    w.rod([p(24, 134), p(24, 134, 30)], 9, 10, 24, JADE, normal=f, fill=0.95)


def foreman(w):
    """And then back."""
    q = lambda x, y: W.unit(OUT * 1000 + SIDE * x + AXIS * (150 + y)) * 1132
    line_ = lambda pts, wide, tone, closed=False: w.rod([q(x, y) for x, y in pts], wide, 17, 40, tone, normal=HOLE, fill=0.95, closed=closed)
    w.part = "paper"
    for x in range(-4, 5):
        for y in range(-3, 4):
            if (abs(x) == 4 or abs(y) == 3):
                w.plate(q(x * 58, y * 58 - 90), HOLE, AXIS, (54, 13, 54), JADE)
    line_([(-46, 40 - 90), (-120, 0 - 90), (-150, -70 - 90), (-120, -120 - 90), (-60, -110 - 90), (-50, -56 - 90), (-96, -26 - 90), (-140, -50 - 90)], 27, GOLD)     # 6
    line_([(120, -124 - 90), (120, 50 - 90), (22, -60 - 90), (160, -60 - 90)], 27, GOLD)                    # 4
    w.part = "foreman"
    line_([(196 * math.cos(g), 176 + 180 * math.sin(g)) for g in np.linspace(0, math.pi, 15)], 46, GOLD)
    line_([(x, 172) for x in np.linspace(-240, 240, 11)], 34, GOLD)
    for e in (-1, 1):
        line_([(e * 74 + 40 * math.cos(g), 126 + 32 * math.sin(g)) for g in np.linspace(0, math.tau, 12)[:-1]], 17, JADE, True)
        line_([(e * 74 + 11 * math.cos(g), 116 + 11 * math.sin(g)) for g in np.linspace(0, math.tau, 6)[:-1]], 15, RUBY, True)
        for k in range(4):                                      # his thumbs are somewhere behind
            line_([(e * 262, -20 - 34 * k), (e * 214, -22 - 34 * k)], 25, RUBY)


def cut(d, more=0.0):
    return torn(d) > -more


def build(w):
    bath(w)
    cat(w)
    rooms(w)
    foreman(w)
    crack(w)
    bricks(w)
    storeys(w)
    house(w)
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
    Q.first(w, "gentleman", "duck", "cat", "foreman", "paper", "bath", "chain", "piano", "table", "tallclock", "crack", "foam")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


B_, C_ = round_(4.05)[0], round_(3.05)[0]
SHOTS = {
    "whole": eye(OUT * 440 + AXIS * 450 + SIDE * 170, OUT * 1132 + AXIS * 150, AXIS, 106),
    "foreman": eye(SIDE * -560 + OUT * 120 + AXIS * 330, OUT * 1000 + SIDE * 60 + AXIS * 110, AXIS, 100),
    "bath": eye(round_(3.62)[0] * 500 + AXIS * 330, B_ * 800 + AXIS * 230, AXIS, 92),
    "cat": eye(round_(2.35)[0] * 720 + AXIS * -200, C_ * 700 + AXIS * -300, AXIS, 92),
    "breakfast": eye(round_(4.75)[0] * 620 + AXIS * -330, round_(5.3)[0] * 770 + AXIS * -460, AXIS, 94),
    "bricks": eye(SIDE * 640 + OUT * 330 + AXIS * -260, OUT * 760 + AXIS * 130, AXIS, 100),
    "piano": eye(round_(5.55)[0] * 560 + AXIS * 330, round_(5.0)[0] * 850 + AXIS * 180, AXIS, 92),
}
PARTS = {"nucleus": "Ribcage", "cytoplasm": ("Cavern", "even"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Jerboa", "element": "Mass", "count": 3},
]
HIVES = []
