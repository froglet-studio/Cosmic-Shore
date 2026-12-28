"""A sandcastle, from the inside, with the tide on its way."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "twentypast"
SEED = 829
NAME = "The Tide Is at Twenty Past"
DESCRIPTION = "The inside of a sandcastle, at ten past. It took all day. It has a gate and four towers, a flag, shells over the doors, and a guard, who is a crab, and who was not asked. The beach ball came over the wall a while ago and nobody has been for it. Somebody is putting the last touches to a tower with a spade. The sea has got as far as the gate, and gone back, and each time it goes back a little less."
ORIGIN = {
    "maker": "one bucket, one spade, and somebody's father, who would not stop",
    "today": "walls in a cell are eaten a prism at a time; here is the thing that eats them",
    "needs": "a core in stripes, towers to fly down, and water coming in at the door",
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


LO, HI = -460.0, 150.0
GATE = 0.35                                                     # the sea is this way
TOWERS = [GATE + math.pi / 4 + math.pi / 2 * k for k in range(4)]
TILT = W.unit(AXIS * 0.80 + _x * 0.30 + _y * -0.52)             # it has rolled

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def glass(z):
    return 930.0


def ball(d):
    """Six stripes and two buttons."""
    a_ = angle(d, TILT)
    if min(a_, math.pi - a_) < 0.27:
        return GOLD
    p, q = W.tangent_pair(TILT)
    k = int((math.atan2(float(d @ q), float(d @ p)) + math.pi) / math.tau * 12 - 1e-9) % 12
    return (RUBY, None, JADE, None, GOLD, None)[k % 6]


def tower_at(f):
    return round_(f)[0] * 900


def walls(w):
    for k in range(10):
        z = -540 + 66 * (k + 0.5)
        n = 58
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            x = abs(around(f, GATE)) * 960
            if any(np.linalg.norm(round_(f)[0] * 960 - tower_at(g)) < 232 for g in TOWERS):
                continue
            if x < 185 and z < -190 or math.hypot(x, z + 190) < 185:
                continue                                        # the gate
            if k == 9 and (j // 2) % 2:
                continue
            o, t = round_(f)
            w.part = "wall"
            w.plate(o * 960 + AXIS * z, o, t, (62, 26, math.tau * 960 / n * 0.93), W.BLUE)
    w.part = "arch"
    for i in range(19):
        s_ = -1 + i / 9
        if abs(s_) > 0.62:
            f = GATE + math.copysign(212, s_) / 960
            z = -190 - (abs(s_) - 0.62) / 0.38 * 330
            nrm = round_(f)[1]
        else:
            q = s_ / 0.62 * math.pi / 2
            f, z = GATE + 212 * math.sin(q) / 960, -190 + 212 * math.cos(q)
            nrm = W.unit(round_(f)[1] * math.sin(q) + AXIS * math.cos(q))
        w.plate(round_(f)[0] * 935 + AXIS * z, nrm, round_(f)[0], (72, 26, 74), GOLD if i % 2 else JADE)
    w.part = "sand"
    for i in range(8):
        r = 480 + 62 * i
        n = int(round(math.tau * r / 132))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            o, t = round_(f)
            lift = 12 * math.sin(3 * f + i)
            w.plate(o * r + AXIS * (-566 + lift), AXIS, t, (57, 14, math.tau * r / n * 0.93), W.BLUE)


def towers(w):
    """Turned out of the bucket in one."""
    for m, g in enumerate(TOWERS):
        c = tower_at(g)
        w.part = "tower"
        for k in range(12):
            z = -545 + 64 * k
            r = 214 - 5.5 * k
            n = 15
            for j in range(n):
                q = math.tau * (j + 0.5 * (k % 2)) / n
                o = _x * math.cos(q) + _y * math.sin(q)
                t = -_x * math.sin(q) + _y * math.cos(q)
                p = c + o * r + AXIS * z
                if np.linalg.norm(p) > 1160:
                    continue
                if angle(o, -c) < 0.44 and -500 < z < -290:
                    continue                                    # a door
                if k in (6, 7) and (j + (k % 2)) % 5 == 0:
                    continue                                    # windows
                if k == 11 and j % 2:
                    continue
                w.plate(p, o, t, (60, 20, math.tau * r / n * 0.92), GOLD if k in (3, 9) else W.BLUE)
        w.part = "shell"                                        # over the door
        q0 = c - W.unit(c) * 222 + AXIS * -262
        for j in range(7):
            q = -1.1 + 2.2 * j / 6
            go = W.unit(AXIS * math.cos(q) + np.cross(AXIS, W.unit(c)) * math.sin(q))
            w.rod([q0 + go * 12, q0 + go * 92], 26, 15, 42, JADE if j % 2 else RUBY, normal=W.unit(c), fill=0.95)


def flag(w):
    c = tower_at(TOWERS[2]) * 0.90 + AXIS * 150
    w.part = "flag"
    w.rod([c + AXIS * z for z in np.linspace(0, 560, 11)], 17, 17, 52, GOLD, normal=_x, fill=0.95)
    t = round_(TOWERS[2])[1]
    for i in range(7):
        for j in range(4):
            if j * 0.5 > 3.4 - i * 0.5:
                continue
            wave = 24 * math.sin(i * 0.9)
            q = c + AXIS * (520 - 41 * j - 10 * i) + t * (38 + 46 * i) + W.unit(c * 1.0 - AXIS * float(c @ AXIS)) * wave
            w.plate(q, W.unit(round_(TOWERS[2])[0] + t * 0.5 * math.cos(i * 0.9)), t, (38, 11, 43), RUBY if (i // 2 + j // 2) % 2 else JADE)


def crab(w):
    """Who was not asked."""
    o, t = round_(GATE + 0.52)
    c = o * 720 + AXIS * -500
    p, f, u, s = loose(c, AXIS, round_(GATE)[0] * 900 - o * 720)
    w = Big(w, c, 1.75)
    w.part = "crab"
    ball_of(w, p(0, 40), 74, u, RUBY, 27, 13, tall=0.62)
    for e in (-1, 1):
        w.rod([p(48, 72, e * 28), p(58, 118, e * 32)], 14, 14, 22, RUBY, normal=f, fill=0.95)
        ball_of(w, p(60, 134, e * 32), 21, u, JADE, 13, 9)
        w.ring(p(80, 136, e * 32), f, 8, 12, 9, 5, RUBY, fill=0.95)
        for k in range(3):
            a_ = p(-24 + 26 * k, 30, e * 62)
            w.rod([a_, a_ + s * e * 54 + u * 34 - f * (20 - 20 * k), a_ + s * e * 96 - u * 58 - f * (34 - 34 * k)], 17, 15, 30, RUBY, normal=f, fill=0.94)
        up = 60 if e > 0 else 0
        limb(w, [p(50, 36, e * 50), p(106, 48 + up * 0.6, e * 92), p(140, 90 + up, e * 84)], 14, RUBY, 24)
        q = p(150, 116 + up, e * 80)
        for h in (-1, 1):                                       # claws
            w.rod([q + s * h * 12, q + s * h * 38 + u * 34, q + s * h * 30 + u * 74, q + s * h * 6 + u * 98], 34, 26, 27, GOLD if h > 0 else RUBY, normal=f, taper=lambda x: 1 - 0.6 * x, fill=0.95)
    w.rod([p(76, 34, -22), p(82, 28), p(76, 34, 22)], 10, 11, 18, JADE, normal=f, fill=0.95)


def sea(w):
    """Very polite, so far."""
    o, t = round_(GATE)
    w.part = "sea"
    for m in range(3):                                          # three waves, one behind another
        r0 = 700 + 130 * m
        half = 260 - 20 * m if m else 215
        for j in range(-6, 7):
            y = j * half / 6
            edge = 40 * math.cos(j * 0.9 + m) + 0.0009 * y * y * 0
            base = o * (r0 + edge) + t * y
            for i in range(4):                                  # the back, rising, and the lip over it
                a_ = 0.15 + 0.62 * i
                q = base + o * (70 - 66 * math.sin(a_)) + AXIS * (-548 + (62 + 26 * m) * (1 - math.cos(a_)))
                w.plate(q, W.unit(o * math.cos(a_) * -0.4 - o * 0.2 + AXIS * math.sin(a_ + 0.6)), t, (52, 13, half / 6 * 0.92), JADE if i < 3 else W.BLUE)
    w.part = "foam"
    for k in range(34):
        q = o * (640 + 34 * math.cos(k * 0.62)) + t * (-250 + 15 * k) + AXIS * -540
        w.ring(q, AXIS, 13 + 7 * (k % 3), 13, 9, 7, W.BLUE if k % 4 else JADE, fill=0.9)


def builder(w):
    """The last touches. It has been the last touches since three."""
    g = GATE + math.pi + 0.10
    o, t = round_(g)
    c = o * 905 + AXIS * 150
    p, f, u, s = loose(c, AXIS, W.unit(tower_at(TOWERS[1]) * 0.6 - o * 905))
    w = Big(w, c, 2.0)
    w.part = "builder"
    turned(w, p(-6, -30), u, [(0, 70), (60, 74), (110, 34)], lambda x, q: JADE if int(x * 6) % 2 else GOLD, course=22, pane=31, thick=12)
    h = p(6, 142)
    ball_of(w, h, 58, u, GOLD, 25, 12)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.10)
        w.ring(h + n * 70, n, 16, 13, 12, 9, JADE, fill=0.95)
        w.ring(h + n * 72, n, 5, 13, 10, 4, RUBY, fill=0.95)
    w.rod([h + f * 68 - u * 22 - s * 22, h + f * 72 - u * 32, h + f * 68 - u * 22 + s * 22], 11, 11, 20, RUBY, normal=f, fill=0.95)
    turned(w, h + u * 34, u, [(0, 98), (12, 62), (34, 58), (62, 40)], lambda x, q: RUBY, course=24, pane=32, thick=12)      # a sun hat
    limb(w, [p(0, 74, 66), p(56, 60, 96), p(112, 84, 60)], 16, GOLD, 25)
    w.part = "spade"
    a_, b_ = p(104, 112, 62), p(150, -44, 44)
    w.rod([a_, b_], 17, 17, 30, GOLD, normal=f, fill=0.95)
    w.rod([a_ - s * 26, a_ + s * 26], 17, 17, 26, RUBY, normal=f, fill=0.95)
    go = W.unit(b_ - a_)
    for x in range(-1, 2):
        for y in range(3):
            w.plate(b_ + go * (16 + 27 * y) + s * 25 * x, np.cross(go, s), go, (24, 13, 25), RUBY)


def bucket(w):
    """Empty, and proud of it."""
    o, t = round_(GATE - 1.65)
    c = o * 690 + AXIS * -460
    d = W.unit(t * 0.9 - o * 0.35 + AXIS * 0.12)
    w.part = "bucket"
    turned(w, c - d * 110, d, [(0, 20), (4, 78), (220, 108)], lambda x, q: RUBY if x < 0.8 else GOLD, course=38, pane=38, thick=13)
    v = np.cross(d, AXIS)
    v = W.unit(v)
    m = np.cross(d, v)
    w.rod([c + d * 104 + v * 112 * math.cos(q) - m * (112 * math.sin(q)) * 0.75 + d * 70 * math.sin(q) for q in np.linspace(0, math.pi, 13)], 14, 14, 30, JADE, normal=d, fill=0.93)


def cut(d, more=0.0):
    return False


def build(w):
    builder(w)
    crab(w)
    bucket(w)
    flag(w)
    towers(w)
    sea(w)
    walls(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR + (4 if ball(d) else -8)), d, W.unit(np.cross(AXIS, d)), (60, 18 if ball(d) else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), ball(d) or W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "crab", "builder", "spade", "shell", "flag", "bucket", "foam", "arch")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, GATE - 0.02) * 1090 + AXIS * -120, AXIS * 60 + round_(GATE + 0.52)[0] * 120, AXIS, 104),
    "crab": eye(at(0.0, GATE + 0.10) * 560 + AXIS * -230, at(0.0, GATE + 0.52) * 730 + AXIS * -410, AXIS, 94),
    "gate": eye(at(0.0, GATE + 0.75) * 600 + AXIS * -200, at(0.0, GATE) * 940 + AXIS * -330, AXIS, 96),
    "builder": eye(at(0.0, GATE + math.pi - 0.95) * 760 + AXIS * 290, at(0.0, GATE + math.pi + 0.10) * 880 + AXIS * 330, AXIS, 92),
    "inside": eye(at(0.0, GATE + 2.15) * 720 + AXIS * 230, at(0.0, GATE + 5.2) * 330 + AXIS * -50, AXIS, 106),
    "tower": eye(at(0.0, TOWERS[2] - 0.42) * 580 + AXIS * -170, tower_at(TOWERS[2]) + AXIS * -230, AXIS, 96),
    "above": eye(at(1.0, GATE + 4.3) * 1020, AXIS * -60, AXIS, 100),
}
PARTS = {"nucleus": "Satellites", "cytoplasm": ("Playroom", "even"), "sky": "Inthecurl"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crab", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Starfish", "element": "Charge", "count": 3},
    {"species": "Hopper", "element": "Space", "count": 4},
    {"species": "Clawfish", "element": "Mass", "count": 3},
]
HIVES = []
