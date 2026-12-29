"""The inside of a very large birthday cake, with one slice gone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "waitforthemusic"
SEED = 661
NAME = "Wait for the Music"
DESCRIPTION = "The inside of a very large birthday cake. He has been in here since two o'clock with a stool, a flask and an alarm clock, and was told to jump out when he heard the music. There has been some music. It may not have been the music. Somebody has already cut a slice, so now they can all see him, and he can see the fork. There is a mouse in the sponge who was here first."
ORIGIN = {
    "maker": "baked in eleven tins by a village, for somebody who had said that they did not want any fuss",
    "today": "the wall of a cell is there to be looked at, and nothing has ever tried to eat one",
    "needs": "a wall in layers, that can be cut, and shows on the cut side what each layer is made of",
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


OUT, LO, HI = 905.0, -620.0, 520.0
GAP, HALF = 0.95, 0.62                                          # where the slice was, and half of how wide it was
LAYERS = [W.BLUE, W.BLUE, W.BLUE, JADE, RUBY, W.BLUE, W.BLUE, W.BLUE, W.BLUE, JADE, RUBY, W.BLUE, W.BLUE, W.BLUE, W.BLUE, JADE, RUBY, W.BLUE, W.BLUE]


def glass(z):
    return OUT


def part_of(tone):
    return {JADE: "cream", RUBY: "jam"}.get(tone, "sponge")


def off(f):
    """How far round from the middle of the gap."""
    return abs((f - GAP + math.pi) % math.tau - math.pi)


HOLES = [(2.55, 6), (3.7, 12), (5.0, 7), (5.55, 14), (4.35, 2), (2.2, 13)]    # what the mouse has had


def eaten(f, k):
    return any(math.hypot(abs((f - g + math.pi) % math.tau - math.pi) * OUT, (k - h) * 60) < 118 for g, h in HOLES)


def cake(w):
    high = (HI - LO) / len(LAYERS)
    n = 58
    for k, tone in enumerate(LAYERS):
        z = LO + high * (k + 0.5)
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            if off(f) < HALF or eaten(f, k):
                continue
            if tone == W.BLUE and (j * 13 + k * 29) % 17 < 2:     # it rose
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            w.part = part_of(tone)
            w.plate(o * (OUT + (0 if tone == W.BLUE else -9)) + AXIS * z, o, AXIS, (math.tau * OUT / n * 0.93, 16, high * 0.92), tone)
        for e in (-1, 1):                                       # the two sides that the knife left
            f = GAP + e * (HALF - 0.01)
            o = _x * math.cos(f) + _y * math.sin(f)
            t = -_x * math.sin(f) + _y * math.cos(f)
            for i in range(6):
                r = 512 + 66 * i
                if tone == W.BLUE and (i * 5 + k * 7) % 11 < 2:
                    continue
                w.plate(o * r + AXIS * z, t, AXIS, (61, 16, high * 0.92), tone)


def icing(w):
    """The top, with a lid in it, and what has run down."""
    w.part = "icing"
    for r in range(4):
        q = 566 + 88 * r
        n = int(round(math.tau * q / 92))
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            if off(f) < HALF * 0.98:
                continue
            o = _x * math.cos(f) + _y * math.sin(f)
            w.plate(o * q + AXIS * (HI + 12), AXIS, o, (math.tau * q / n * 0.94, 18, 83), JADE if r in (0, 3) else W.BLUE)
    for j in range(26):
        f = math.tau * j / 26
        if off(f) < HALF + 0.06:
            continue
        o = _x * math.cos(f) + _y * math.sin(f)
        long = 70 + 90 * ((j * 7) % 5) / 5
        w.rod([o * (OUT + 34) + AXIS * (HI + 10), o * (OUT + 40) + AXIS * (HI - long)], 74, 20, 44, JADE, normal=o, taper=lambda t: 1 - 0.35 * t * t, fill=0.93)
        ball_of(w, o * (OUT + 38) + AXIS * (HI - long - 8), 26, AXIS, JADE, 21, 11)
    for j in range(14):                                         # strawberries, and candles between them
        f = math.tau * j / 14 + 0.1
        if off(f) < HALF + 0.05:
            continue
        o = _x * math.cos(f) + _y * math.sin(f)
        if j % 2:
            w.part = "berry"
            turned(w, o * 790 + AXIS * (HI + 26), AXIS, [(0, 50), (30, 56), (84, 26), (104, 8)], lambda t, g: RUBY, course=25, pane=25, thick=11)
        else:
            w.part = "candle"
            c = o * 700 + AXIS * (HI + 24)
            for k in range(8):
                w.ring(c + AXIS * (17 + 33 * k), AXIS, 24, 31, 11, 9, RUBY if k % 2 else GOLD, fill=0.95)
            w.part = "flame"
            turned(w, c + AXIS * 286, AXIS, [(0, 8), (22, 25), (48, 18), (86, 5)], lambda t, g: GOLD, course=21, pane=15, thick=10)


def plate(w):
    """And a paper mat with holes in."""
    w.part = "mat"
    for r in range(5):
        q = 520 + 92 * r
        n = int(round(math.tau * q / 96))
        n += n % 2
        for j in range(n):
            if r in (1, 3) and j % 2:
                continue
            f = math.tau * (j + 0.5 * (r % 2)) / n
            o = _x * math.cos(f) + _y * math.sin(f)
            w.plate(o * q + AXIS * (LO - 24), AXIS, o, (math.tau * q / n * 0.92, 14, 86), JADE if r == 4 and j % 2 else W.BLUE)


def him(w):
    """Was that it?"""
    p, f, u, s = loose(AXIS * (FLOOR + 6), AXIS, _x * math.cos(GAP) + _y * math.sin(GAP))
    w = Big(w, p(0, 0), 1.22)
    w.part = "him"
    for e in (-1, 1):
        turned(w, p(0, 6, e * 28), u, [(0, 26), (108, 26)], lambda t, q: RUBY, course=27, pane=24, thick=11)
        w.rod([p(14, 14, e * 28), p(58, 14, e * 32)], 36, 24, 34, GOLD, normal=u, fill=0.95)
    turned(w, p(0, 116), u, [(0, 50), (70, 60), (92, 26)], lambda t, q: JADE, course=27, pane=28, thick=12)
    h = p(4, 252)
    ball_of(w, h, 46, u, GOLD, 23, 11)
    for e in (-1, 1):
        limb(w, [p(0, 190, e * 58), p(8, 226, e * 112), p(16, 306, e * 146)], 16, JADE, 27)
        ball_of(w, p(18, 326, e * 150), 20, u, GOLD, 15, 10)
        w.ring(h + W.unit(f + s * e * 0.38 + u * 0.1) * 49, W.unit(f + s * e * 0.38), 9, 10, 9, 7, RUBY, fill=0.95)
        w.part = "streamer"
        q = p(18, 326, e * 150)
        w.rod([q + s * e * (20 + 15 * k) + u * (30 * math.sin(k * 0.9) + 5 * k) + f * 22 * math.cos(k * 0.9) for k in range(18)], 17, 9, 28, RUBY if e > 0 else JADE, normal=f, fill=0.94)
        w.part = "him"
    w.ring(h + W.unit(f - u * 0.36) * 47, W.unit(f - u * 0.36), 13, 10, 9, 8, RUBY, fill=0.95)
    w.part = "hat"
    turned(w, h + u * 32, u, [(0, 40), (108, 6)], lambda t, q: RUBY if int(t * 4) % 2 else GOLD, course=26, pane=22, thick=10)
    ball_of(w, h + u * 150, 15, u, JADE, 13, 9)


def fork(w):
    """They could not wait."""
    f0 = GAP + 0.02
    o = _x * math.cos(f0) + _y * math.sin(f0)
    t = -_x * math.sin(f0) + _y * math.cos(f0)
    w.part = "fork"
    z = lambda r: -40 + 0.10 * (r - 560) + 90 * max(0.0, (r - 900) / 250) ** 2
    for k in range(4):
        y = -96 + 64 * k
        w.rod([o * r + t * y + AXIS * (z(r) - 26 * math.sin((r - 590) / 260 * math.pi)) for r in (590, 650, 720, 790, 850)], 27, 24, 42, GOLD, normal=AXIS, taper=lambda x: 0.45 + 0.6 * x, fill=0.95)
    for i in range(4):
        for k in range(-2, 3):
            if abs(k) * 50 < 134 - 26 * max(0, i - 1):
                w.plate(o * (878 + 46 * i) + t * k * 50 + AXIS * z(878 + 46 * i), AXIS, o, (47, 24, 43), GOLD)
    w.rod([o * r + AXIS * z(r) for r in (1050, 1090, 1125)], 60, 26, 38, GOLD, normal=AXIS, fill=0.95)


def kit(w):
    """Everything that he brought."""
    d = at(0.05, 3.3)
    p, f, u, s = loose(d * (FLOOR + 6), d, AXIS)
    w1 = Big(w, p(0, 0), 1.35)
    w.part = "stool"
    w1.ring(p(0, 112), u, 58, 44, 17, 14, RUBY, face="axis", fill=0.95)
    w1.ring(p(0, 112), u, 20, 34, 17, 6, RUBY, face="axis", fill=0.95)
    for k in range(3):
        g = f * math.cos(2.1 * k) + s * math.sin(2.1 * k)
        w1.rod([p(0, 104) + g * 40, p(0, 4) + g * 74], 15, 15, 34, JADE, normal=g, fill=0.95)
    d = at(0.0, 4.3)
    p, f, u, s = loose(d * (FLOOR + 6), d, AXIS)
    w1 = Big(w, p(0, 0), 1.3)
    w.part = "flask"
    turned(w1, p(0, 0), u, [(0, 46), (140, 46), (164, 30), (196, 30)], lambda t, q: JADE if t < 0.62 else GOLD, course=27, pane=26, thick=11)
    turned(w1, p(60, 0, 100), u, [(0, 26), (46, 36)], lambda t, q: GOLD, course=23, pane=21, thick=10)
    w1.ring(p(60, 24, 144), f, 17, 12, 10, 9, GOLD, fill=0.95)
    d = at(0.08, 5.35)
    p, f, u, s = loose(d * (FLOOR + 6), d, AXIS)
    w1 = Big(w, p(0, 0), 1.35)
    w.part = "clock"
    c = p(0, 96)
    m = W.unit(s + f * 0.3)
    v = np.cross(m, u)
    w1.ring(c, m, 74, 52, 14, 20, RUBY, fill=0.95)
    for k in range(12):
        g = math.tau * k / 12
        w1.plate(c + m * 22 + (u * math.cos(g) + v * math.sin(g)) * 54, m, u * math.cos(g) + v * math.sin(g), (9, 9, 17), GOLD)
    w1.rod([c + m * 24, c + m * 24 + u * 40], 9, 8, 38, GOLD, normal=m, fill=0.95)
    w1.rod([c + m * 24, c + m * 24 + (v * 0.7 - u * 0.4) * 34], 11, 8, 26, GOLD, normal=m, fill=0.95)
    for e in (-1, 1):
        ball_of(w1, c + u * 82 + v * e * 50, 27, u, JADE, 18, 10)
        w1.rod([c - u * 66 + v * e * 40, c - u * 96 + v * e * 58], 13, 13, 28, RUBY, normal=m, fill=0.95)


def mouse(w, f0, k, i):
    """Here first."""
    o = _x * math.cos(f0) + _y * math.sin(f0)
    c = o * (OUT - 18) + AXIS * (LO + 60 * (k + 0.5) - 24)
    p, f, u, s = loose(c, AXIS, -o)
    w = Big(w, c, 1.75)
    w.part = "mouse"
    ball_of(w, p(0, 0), 40, f, GOLD, 21, 11, tall=1.2)
    w.rod([p(40, -4), p(76, -10)], 25, 23, 36, GOLD, normal=u, taper=lambda t: 1 - 0.55 * t, fill=0.95)
    ball_of(w, p(82, -11), 9, f, RUBY, 9, 7)
    for e in (-1, 1):
        w.ring(p(2, 42, e * 33), W.unit(f + s * e * 0.3), 21, 9, 10, 11, RUBY, fill=0.95)
        ball_of(w, p(34, 16, e * 21), 8, f, JADE, 8, 7)
        w.rod([p(20, -34, e * 22), p(48, -44, e * 22)], 13, 11, 26, GOLD, normal=u, fill=0.95)
    if i % 2 == 0:                                              # with his supper
        ball_of(w, p(66, -44), 17, u, RUBY, 13, 9)


def bunting(w):
    w.part = "bunting"
    n = 30
    for lap, z in ((0, 330), (1, -300)):
        pts = []
        for j in range(n + 1):
            f = GAP + HALF + 0.12 + (math.tau - 2 * HALF - 0.24) * j / n
            pts.append((_x * math.cos(f) + _y * math.sin(f)) * 846 + AXIS * (z - 44 * abs(math.sin(math.pi * j / 5))))
        w.rod(pts, 9, 9, 44, GOLD, normal=AXIS, fill=0.93)
        for j in range(1, n):
            if j % 5 == 0:
                continue
            q, o = pts[j], W.unit(pts[j] - AXIS * float(pts[j] @ AXIS))
            w.rod([q - AXIS * 8, q - AXIS * 84], 62, 10, 25, W.TEAMS[(j + lap) % 3], normal=o, taper=lambda t: 1 - 0.8 * t, fill=0.94)


def cut(d, more=0.0):
    return False


def build(w):
    him(w)
    kit(w)
    for i, (f, k) in enumerate(HOLES):
        mouse(w, f, k, i)
    fork(w)
    bunting(w)
    icing(w)
    cake(w)
    plate(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, [AXIS, at(0.05, 3.3), at(0.0, 4.3), at(0.08, 5.35)])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        if off(math.atan2(math.sin(2.4 * i), math.cos(2.4 * i))) < HALF + 0.1:
            continue
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "him", "hat", "clock", "flask", "stool", "mouse", "bunting")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


OPEN = _x * math.cos(GAP) + _y * math.sin(GAP)
SHOTS = {
    "whole": eye(OPEN * 700 + AXIS * 420 + np.cross(AXIS, OPEN) * 330, AXIS * 330 - OPEN * 200, AXIS, 104),
    "him": eye(OPEN * 520 + AXIS * 660, AXIS * 720, AXIS, 90),
    "fork": eye(at(0.0, GAP + 0.42) * 640 + AXIS * 210, OPEN * 800 + AXIS * -30, AXIS, 98),
    "mouse": eye(at(0.0, 2.75) * 560 + AXIS * -160, at(0.0, 2.55) * 890 + AXIS * -250, AXIS, 84),
    "clock": eye(at(0.38, 5.05) * 780, at(0.08, 5.35) * 570, at(0.08, 5.35), 86),
    "flask": eye(at(0.30, 3.8) * 850, at(0.03, 4.3) * 560, at(0.0, 4.3), 90),
    "top": eye(OPEN * -640 + AXIS * 860, AXIS * 640 + OPEN * 200, AXIS, 100),
}
PARTS = {"nucleus": "Weddingcake", "cytoplasm": ("Partytrick", "even"), "sky": "Grooves"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "LeafInsect", "element": "Charge", "count": 4},
    {"species": "StickInsect", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
