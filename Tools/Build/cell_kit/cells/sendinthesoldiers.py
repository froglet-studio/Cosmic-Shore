"""The inside of a boiled egg, and the soldiers."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "sendinthesoldiers"
SEED = 727
NAME = "Send in the Soldiers"
DESCRIPTION = "The inside of a boiled egg. The top has just come off in one go, which is all in the wrist. It has been done exactly right, so that the yolk runs, and it is running. Round the rim stand the soldiers, who are toast, and very smart, and have been told that this is an honour. The first one has gone in. The second one has looked over the edge, and has a question about the first one."
ORIGIN = {
    "maker": "laid on a Tuesday by a hen who was thinking about something else",
    "today": "the core of a cell is a ball you fly round; this one is soft in the middle, and somebody is dipping toast in it",
    "needs": "a core that runs, and a wall thin enough to crack",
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


LO, HI = -760.0, 200.0


def glass(z):
    """An egg, big end down, with its hat off."""
    return 960 * math.sqrt(max(0.03, 1 - ((z + 60) / (985.0 if z < -60 else 1130.0)) ** 2))


def edge(f):
    """How high the shell still stands. A spoon did this."""
    j = f / math.tau * 23
    return 295 + 46 * (abs((j % 1) - 0.5) * 4 - 1) * (0.6 + 0.4 * math.sin(3 * f))


def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


CRACKS = [(0.9, -260), (2.35, -520), (4.2, -330), (5.45, -120)]


def shell(w):
    zs = np.linspace(-1000, 380, 26)
    for k in range(25):
        z = (zs[k] + zs[k + 1]) / 2
        r = glass(z)
        slope = (glass(z + 6) - glass(z - 6)) / 12
        n = max(8, int(round(math.tau * r / 92)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            if z > edge(f):
                continue
            if any(z > bottom and abs((f - g - 0.09 * (abs(((z / 130.0) % 2) - 1) * 2 - 1) + math.pi) % math.tau - math.pi) < 0.075 for g, bottom in CRACKS):
                continue                                        # a crack, running down from the edge
            o, t = round_(f)
            stripe = int(f / math.tau * 24) % 2
            cup = z < -330
            w.part = "cup" if cup else "rim" if z > edge(f) - 66 else "shell"
            if cup and not stripe:
                continue                                        # an open cup, striped
            w.plate(o * (r + (26 if cup else 0)) + AXIS * z, W.unit(o - AXIS * slope), t, (56 * math.hypot(1, min(1.5, abs(slope))) * 0.93, 14, math.tau * r / n * 0.93), RUBY if cup else JADE if z > edge(f) - 66 else W.BLUE)


def lid(w):
    """In one go."""
    o, t = round_(3.9)
    c = o * 330 + AXIS * 800
    u = W.unit(AXIS * 0.75 - o * 0.65)
    w.part = "lid"
    turned(w, c, u, [(150, 12), (138, 90), (100, 165), (44, 222), (0, 246)], lambda x, q: JADE if x > 0.85 else W.BLUE, course=46, pane=54, thick=12)
    w.part = "yolk"
    w.ring(c + u * 40, u, 118, 46, 13, 15, GOLD, face="axis", fill=0.94)
    w.ring(c + u * 40, u, 64, 46, 13, 9, GOLD, face="axis", fill=0.94)


def runs(w):
    """Exactly right."""
    w.part = "yolk"
    for la in np.arange(0.18, 1.5, 0.14):
        n = max(3, int(round(math.tau * math.cos(la) * 462 / 70)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (round(la / 0.14) % 2)) / n
            if la < 0.62 + 0.42 * math.sin(3 * f) + 0.2 * math.sin(7 * f + 1):
                continue
            d = at(la, f)
            w.plate(d * 466, d, W.unit(np.cross(AXIS, d)), (60, 34, math.tau * math.cos(la) * 462 / n * 0.93), GOLD)
    for g, bottom in ((1.5, -330), (3.3, -80), (4.9, -420), (0.2, -160)):     # over the edge and down the outside
        o, t = round_(g)
        pts = [o * (glass(z) - 34) + AXIS * z + t * 22 * math.sin(z / 90.0) for z in np.linspace(250, bottom, 9)]
        w.rod(pts, 72, 30, 46, GOLD, normal=o, fill=0.94)
        ball_of(w, pts[-1] - o * 18 - AXIS * 30, 40, AXIS, GOLD, 23, 11)


def white(w):
    """What the spoon has left of it."""
    w.part = "white"
    for k in range(11):
        z = -640 + 78 * k
        r = min(glass(z) - 175, 745)
        n = max(6, int(round(math.tau * r / 92)))
        if math.hypot(r, z) < 500:
            continue
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            if math.sin(2 * f + 0.55 * k) + 0.4 * math.sin(5 * f) < 0.62:
                continue
            o, t = round_(f)
            slope = (glass(z + 6) - glass(z - 6)) / 12
            w.plate(o * r + AXIS * z, W.unit(o - AXIS * slope), t, (72, 13, math.tau * r / n * 0.93), JADE)


def spoon(w):
    o, t = round_(2.35)
    tip = o * 545 + AXIS * 330
    back = W.unit(o * 0.42 + AXIS * 0.9)
    n = W.unit(o * -0.9 + AXIS * 0.42)
    w.part = "spoon"
    for x in range(-3, 4):
        for y in range(7):
            m = math.hypot(x / 3.4, (y - 3) / 3.6)
            if m < 1:
                w.plate(tip + back * (46 * y - 40) + t * 46 * x + n * 78 * (m * m - 1), W.unit(n - t * x * 0.22 - back * (y - 3) * 0.2), back, (44, 14, 44), JADE)
    a_ = tip + back * 285
    w.rod([a_, a_ + back * 150 + o * 6, a_ + back * 290 + o * 20], 44, 26, 46, JADE, normal=n, fill=0.95)
    w.part = "yolk"
    ball_of(w, tip + back * 96 - n * 8, 62, back, GOLD, 32, 12)
    for g in (-1, 0.2, 1):                                      # and it runs off again
        w.rod([tip + back * 20 + t * 52 * g, tip - back * 40 + t * 56 * g - AXIS * 40, tip - back * 40 + t * 56 * g - AXIS * (90 + 40 * g * g)], 24, 13, 32, GOLD, normal=o, taper=lambda x: 1 - 0.4 * x, fill=0.94)


def soldier(w, c, up, fwd, k, worried=False, dipped=False):
    """Toast."""
    p, f, u, s = loose(c, up, fwd)
    w = Big(w, c, k)
    if not dipped:
        w.part = "legs"
        for e in (-1, 1):
            w.rod([p(0, 6, e * 28), p(0, 62, e * 28)], 30, 26, 30, JADE, normal=f, fill=0.95)
            w.plate(p(14, -4, e * 28), u, f, (34, 14, 58), JADE)
    w.part = "coat"
    for y in range(6):
        for x in range(-1, 3):
            if dipped and y < 3:
                continue
            w.plate(p(0, 84 + 34 * y, (x - 0.5) * 37), f, u, (35, 38, 32), RUBY if y < 3 else GOLD)
    w.part = "face"
    for e in (-1, 1):
        w.ring(p(28, 218, e * 25), f, 14, 13, 11, 8, JADE, fill=0.95)
        w.ring(p(29, 218, e * 25), f, 4, 13, 9, 4, RUBY, fill=0.95)
    if worried:
        w.ring(p(28, 184), f, 10, 12, 10, 6, RUBY, fill=0.95)
    else:
        w.rod([p(28, 188, -22), p(28, 180, 0), p(28, 188, 22)], 9, 12, 20, RUBY, normal=f, fill=0.95)
    w.part = "bearskin"
    ball_of(w, p(-2, 322), 60, u, RUBY, 27, 13, tall=1.15)
    w.part = "arms"
    if dipped:
        for e in (-1, 1):                                       # help
            limb(w, [p(0, 190, e * 78), p(10, 250, e * 118), p(10, 320, e * 112)], 15, GOLD, 26)
    else:
        limb(w, [p(0, 170, 82), p(16, 116, 98), p(56, 120, 84)], 15, RUBY, 26)
        limb(w, [p(0, 170, -82), p(6, 120, -96), p(2, 70, -90)], 15, RUBY, 26)
        w.rod([p(60, 40, 86), p(60, 330, 86)], 11, 11, 34, JADE, normal=f, fill=0.95)


POSTS = [0.35, 0.95, 1.6, 4.45, 5.05, 5.7]


def soldiers(w):
    for i, g in enumerate(POSTS):
        o, t = round_(g)
        soldier(w, o * (glass(300) - 40) + AXIS * 366, AXIS, -o, 1.0, worried=i in (2, 3))
    d = at(0.66, 0.55)                                          # the first one
    soldier(w, d * 330, W.unit(d * 0.8 + AXIS * 0.35), at(0.0, 1.9), 1.12, worried=True, dipped=True)


def ladder(w):
    """Down is not the difficulty."""
    o, t = round_(5.05)
    a_, b_ = o * (glass(290) - 40) + AXIS * 335 - t * 150, at(0.32, 5.0) * 470 - t * 60
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([a_ + t * 40 * e, b_ + t * 40 * e], 15, 15, 40, RUBY, normal=o, fill=0.95)
    for k in range(9):
        q = a_ + (b_ - a_) * (k + 0.5) / 9
        w.rod([q - t * 28, q + t * 28], 12, 12, 26, RUBY, normal=o, fill=0.95)


def salt(w):
    """A pinch."""
    w.part = "salt"
    for k in range(44):
        o, t = round_(2.39996 * k)
        z = 380 + 560 * ((k * 0.61803) % 1)
        r = 120 + 420 * ((k * 0.377) % 1)
        c = o * r + AXIS * z
        if np.linalg.norm(c) < 520:
            c = W.unit(c) * (540 + 6 * k)
        g = W.unit(W.fibonacci(44)[(k * 7) % 44])
        w.plate(c, g, W.tangent_pair(g)[0], (22, 22, 22), JADE)


def cut(d, more=0.0):
    return False


def build(w):
    soldiers(w)
    spoon(w)
    ladder(w)
    lid(w)
    runs(w)
    white(w)
    salt(w)
    shell(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if float(d @ AXIS) < 0.1]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "face", "bearskin", "coat", "arms", "legs", "ladder", "spoon", "yolk", "lid")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, 3.15) * 820 + AXIS * 620, at(0.0, 0.35) * 380 + AXIS * 380, AXIS, 104),
    "parade": eye(at(0.0, 3.6) * 640 + AXIS * 560, at(0.0, 5.25) * 800 + AXIS * 500, AXIS, 96),
    "dipped": eye(at(0.0, 1.35) * 640 + AXIS * 590, at(0.66, 0.55) * 560, AXIS, 92),
    "spoon": eye(at(0.0, 1.55) * 700 + AXIS * 330, at(0.0, 2.35) * 600 + AXIS * 430, AXIS, 96),
    "crack": eye(at(0.0, 1.75) * 700 + AXIS * -60, at(0.0, 2.3) * 960 + AXIS * -30, AXIS, 98),
    "cup": eye(at(0.0, 4.4) * 480 + AXIS * -330, at(0.0, 5.0) * 760 + AXIS * -480, AXIS, 100),
    "above": eye(at(0.0, 4.6) * 330 + AXIS * 1060, at(0.0, 1.0) * 200 + AXIS * 380, -_x, 100),
}
PARTS = {"nucleus": "Sheaves", "cytoplasm": ("Breakfast", "even"), "sky": "Settingthepace"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Siskin", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Hornet", "element": "Space", "count": 4},
    {"species": "StickInsect", "element": "Mass", "count": 2},
]
HIVES = []
