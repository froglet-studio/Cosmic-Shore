"""The inside of a toaster, one second after it goes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "somebodylikesitburnt"
SEED = 683
NAME = "Somebody Likes It Burnt"
DESCRIPTION = "The inside of a toaster, one second after it goes. Two slices are on their way up, and one of them is not coming down again, because the cat is on the worktop and has been waiting for this. The wires are still red. Down in the tray there is a year of crumbs, a raisin, and a mouse in a thimble who has worked out the timing to the second and has never once been caught."
ORIGIN = {
    "maker": "put together by somebody who could not bear to stand and watch, and then stood and watched",
    "today": "things in a cell grow slowly, and nothing jumps out of one when it is done",
    "needs": "a wall made of hot wire, a spring under the floor, and something to go off",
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


LO, HI = -560.0, 520.0


def glass(z):
    return 880.0


def ring_at(f, r=880.0):
    """The way round: a square with its corners well rubbed off."""
    a, b = math.cos(f), math.sin(f)
    k = (abs(a) ** 3.2 + abs(b) ** 3.2) ** (1 / 3.2)
    return (_x * a + _y * b) * (r / k)


def wires(w):
    """Every one of them is on."""
    for face in range(4):
        f0 = math.pi / 2 * face
        o = _x * math.cos(f0) + _y * math.sin(f0)
        t = -_x * math.sin(f0) + _y * math.cos(f0)
        w.part = "wire"
        n = 11
        pts = []
        for i in range(n):
            x = -500 + 100 * i
            ends = (LO + 60, HI - 60) if i % 2 == 0 else (HI - 60, LO + 60)
            for z in ends:
                pts.append(o * 838 + t * x + AXIS * z)
        for a_, b_ in zip(pts, pts[1:]):
            w.rod([a_, b_], 19, 15, 60, GOLD if face % 2 == 0 else RUBY, normal=o, fill=0.92)
        w.part = "rack"                                         # and what they are wound on
        for z in (-380, -20, 340):
            w.rod([o * 868 + t * x + AXIS * z for x in np.linspace(-560, 560, 12)], 40, 14, 88, W.BLUE, normal=o, fill=0.92)
    w.part = "post"
    for k in range(4):
        f = math.pi / 4 + math.pi / 2 * k
        c = ring_at(f, 850)
        w.rod([c + AXIS * z for z in np.linspace(LO, HI, 11)], 96, 34, 92, W.BLUE, normal=c, fill=0.93)


def case(w):
    """The top, with two slots in it, and a dial."""
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 92, j * 92
            q = _x * x + _y * y
            r = np.linalg.norm(q)
            if r > 40:
                edge = np.linalg.norm(ring_at(math.atan2(y, x), 890))
                if r > edge:
                    continue
            for z in (HI + 30, LO - 60):
                if math.hypot(r, z) > 1120:
                    continue
                if z > 0:
                    slot = abs(abs(y) - 600) < 150 and abs(x) < 560
                    if slot or math.hypot(x, y) < 460:
                        continue
                    rim = abs(abs(y) - 600) < 240 and abs(x) < 660
                    w.part = "rim" if rim else "top"
                    w.plate(q + AXIS * z, AXIS, _x, (86, 18, 86), JADE if rim else W.BLUE)
                elif (i + j) % 2 == 0 or r > 620:
                    w.part = "tray"
                    w.plate(q + AXIS * z, AXIS, _x, (86, 16, 86), W.BLUE)


def slice_(w, c, u, n, k, done, bite=False):
    """White, medium. Or not."""
    s = np.cross(u, n)
    w.part = "toast"
    for i in range(-4, 5):
        for j in range(-4, 6):
            x, y = i * 46, j * 46
            wide = 4.4 if j < 3 else 4.75 if j == 3 else 4.4 if j == 4 else 3.4
            if abs(i) > wide or (j == 5 and i == 0):
                continue
            crust = abs(i) >= int(wide) or j == -4 or j == 5 or (j == 4 and abs(i) >= 3)
            if bite and math.hypot(x - 170, y - 190) < 120:
                continue
            for e in (-1, 1):
                burnt = done and math.hypot(x + 20, y - 10) < 112 + 18 * math.sin(4 * math.atan2(y, x + 1))
                w.plate(c + (s * x + u * y) * k + n * e * 24 * k, n * e, u, (43 * k, 20 if crust else 13, 43 * k), RUBY if burnt else GOLD)


def springs(w):
    """The part that goes off."""
    for e in (-1, 1):
        for x in (-330, 330):
            w.part = "spring"
            pts = []
            for k in range(74):
                g = 0.62 * k
                pts.append(_x * x + _y * e * 600 + AXIS * (LO - 20 + 6.6 * k) + (_x * math.cos(g) + _y * math.sin(g)) * 62)
            w.rod(pts, 15, 13, 38, JADE, normal=AXIS, fill=0.93)
        w.part = "cradle"
        for y in (-44, 44):
            w.rod([_x * x + _y * (e * 600 + y) + AXIS * (LO + 490) for x in np.linspace(-440, 440, 11)], 22, 18, 80, JADE, normal=AXIS, fill=0.93)
        for x in range(-4, 5):
            w.rod([_x * x * 104 + _y * (e * 600 - 44) + AXIS * (LO + 496), _x * x * 104 + _y * (e * 600 + 44) + AXIS * (LO + 496)], 13, 13, 42, JADE, normal=AXIS, fill=0.93)


def mouse(w):
    """Three. Two. One."""
    p, f, u, s = loose(_x * 380 + _y * -110 + AXIS * (LO - 40), AXIS, _y * -1 + _x * 0.4)
    w = Big(w, p(0, 0), 1.6)
    w.part = "mouse"
    turned(w, p(0, 0), u, [(0, 48), (60, 44), (104, 26)], lambda t, q: JADE, course=26, pane=24, thick=11)
    h = p(14, 134)
    ball_of(w, h, 36, u, JADE, 20, 10)
    w.rod([h + f * 30 - u * 4, h + f * 66 - u * 10], 23, 21, 36, JADE, normal=u, taper=lambda t: 1 - 0.55 * t, fill=0.95)
    ball_of(w, h + f * 70 - u * 10, 9, f, RUBY, 9, 7)
    for e in (-1, 1):
        w.ring(h + s * e * 40 + u * 20, W.unit(f + s * e * 0.3), 23, 9, 10, 12, RUBY, fill=0.95)
        ball_of(w, h + f * 27 + s * e * 19 + u * 12, 8, f, GOLD, 8, 7)
        limb(w, [p(8, 84, e * 34), p(48, 74, e * 44), p(78, 98, e * 22)], 10, JADE, 21)
    limb(w, [p(-40, 14), p(-96, 12, 20), p(-140, 14, -20), p(-190, 16, 6)], 7, RUBY, 24)
    w.part = "thimble"
    turned(w, h + u * 24, u, [(0, 42), (50, 34), (62, 14)], lambda t, q: GOLD if int(t * 6) % 2 else RUBY, course=15, pane=16, thick=11)
    w.part = "watch"                                            # to the second
    c = p(88, 112, 0)
    w.ring(c, f, 27, 13, 12, 12, GOLD, fill=0.95)
    w.rod([c - f * 9, c - f * 9 + u * 20], 6, 6, 19, RUBY, normal=f, fill=0.95)


def crumbs(w):
    w.part = "crumb"
    for k in range(70):
        f = 2.39996 * k
        r = 200 + 660 * math.sqrt((k * 0.61803) % 1)
        c = (_x * math.cos(f) + _y * math.sin(f)) * r + AXIS * (LO - 26)
        if np.linalg.norm(c) > 1110:
            continue
        g = W.unit(_x * math.sin(k * 3.1) + _y * math.cos(k * 1.7) + AXIS * math.sin(k * 2.2))
        q = 22 + 22 * ((k * 7) % 5) / 5
        w.plate(c + AXIS * q * 0.5, g, W.tangent_pair(g)[0], (q * 1.3, q, q * 1.5), GOLD)


def cat(w):
    """It is not her breakfast. It is about to be."""
    w.part = "cat"
    c = _x * 520 + _y * -210 + AXIS * 925                       # her face over the edge of the slot
    p, f, u, s = loose(c, AXIS * 0.55 + _x * 0.8, -_x * 0.7 - _y * 0.35 - AXIS * 0.62)
    ball_of(w, p(0, 0), 112, u, RUBY, 33, 13, skip=lambda o: float(o @ f) < -0.45)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.42 + u * 0.18)
        w.ring(c + n * 116, n, 27, 16, 15, 12, GOLD, fill=0.95)
        w.ring(c + n * 118, n, 9, 16, 15, 5, JADE, fill=0.95)
        for y in (-0.10, 0.06):
            w.rod([c + W.unit(f + s * e * 0.45 - u * 0.25) * 114, c + W.unit(f * 0.5 + s * e + u * y) * 205], 9, 9, 40, JADE, normal=u, fill=0.94)
    ball_of(w, c + W.unit(f - u * 0.12) * 118, 17, f, JADE, 14, 9)
    w.part = "paw"                                              # and one paw, already on its way
    limb(w, [_x * 330 + _y * -560 + AXIS * 990, _x * 200 + _y * -590 + AXIS * 900, _x * 110 + _y * -600 + AXIS * 800], 40, RUBY, 36)
    q = _x * 96 + _y * -602 + AXIS * 770
    ball_of(w, q, 50, AXIS, RUBY, 24, 12)
    for k in range(4):
        g = W.unit(-AXIS * 0.8 - _x * 0.75 + _y * (k - 1.5) * 0.42)
        w.rod([q + g * 44, q + g * 92 - AXIS * 10], 15, 12, 26, GOLD, normal=np.cross(g, _y), taper=lambda t: 1 - 0.7 * t, fill=0.95)


def raisin(w):
    p, f, u, s = loose(_x * -430 + _y * 60 + AXIS * (LO + 20), AXIS + _x * 0.3, _y)
    w.part = "raisin"
    ball_of(w, p(0, 0), 62, u, RUBY, 25, 13, tall=0.75)
    for k in range(5):
        g = math.tau * k / 5
        w.rod([p(0, 48), p(38 * math.cos(g), 40, 38 * math.sin(g)), p(66 * math.cos(g), 6, 66 * math.sin(g))], 12, 14, 26, RUBY, normal=u, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    slice_(w, _y * 600 + AXIS * 330 - _x * 60, W.unit(AXIS + _x * 0.16), _y, 1.55, True)
    slice_(w, _y * -600 + AXIS * 560 + _x * 60, W.unit(AXIS - _x * 0.34), W.unit(_y + AXIS * 0.1), 1.45, False, True)
    mouse(w)
    cat(w)
    raisin(w)
    springs(w)
    crumbs(w)
    wires(w)
    case(w)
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
        z = LO + 60 + (HI - LO - 120) * (i + 0.5) / 36
        o = _x * math.cos(0.78 + 1.571 * i) + _y * math.sin(0.78 + 1.571 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "mouse", "thimble", "watch", "cat", "paw", "spring", "wire")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(_x * -780 + _y * 60 + AXIS * 380, _x * 260 + _y * -60 + AXIS * 250, AXIS, 108),
    "toast": eye(_x * -500 + _y * -150 + AXIS * 470, _y * -600 + _x * 40 + AXIS * 540, AXIS, 98),
    "burnt": eye(_x * -520 + _y * 130 + AXIS * 330, _y * 600 + AXIS * 330, AXIS, 98),
    "cat": eye(_x * -60 + _y * 120 + AXIS * 620, _x * 440 + _y * -260 + AXIS * 880, AXIS, 92),
    "mouse": eye(_x * 560 + _y * -520 + AXIS * -330, _x * 390 + _y * -110 + AXIS * -460, AXIS, 88),
    "spring": eye(_x * 560 + _y * 330 + AXIS * -330, _x * -330 + _y * 600 + AXIS * -330, AXIS, 92),
    "wires": eye(_x * 330 + _y * -330 + AXIS * -330, _x * 838 + _y * 60 + AXIS * -60, AXIS, 100),
}
PARTS = {"nucleus": "Bakes", "cytoplasm": ("Crumbs", "clumps"), "sky": "Bothsides"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "VelvetWorm", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Porcupine", "element": "Mass", "count": 2},
]
HIVES = []
