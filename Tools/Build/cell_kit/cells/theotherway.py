"""The inside of a goal, just after a penalty."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "theotherway"
SEED = 761
NAME = "He Went the Other Way"
DESCRIPTION = "The inside of a goal, one second after a penalty. The keeper had studied this player for eleven years. He knew which way it would go. It is a very good dive, full length, with both hands, and photographs of it will be on the wall at home for as long as he lives, because in the photographs you cannot see the ball. The ball is behind him. A pigeon on the crossbar has not woken up."
ORIGIN = {
    "maker": "two posts and a bar, and a net to prove it to people",
    "today": "the wall of a cell keeps things in; this one was made to show that something has gone in",
    "needs": "a wall of string that gives where the core hits it",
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


FRONT = 1.4
OUT, SIDE = _x * math.cos(FRONT) + _y * math.sin(FRONT), -_x * math.sin(FRONT) + _y * math.cos(FRONT)
GRASS, BAR, POST, LINE = -620.0, 520.0, 800.0, 380.0


def place(x, y, z):
    """Out of the goal, across it, and up."""
    return OUT * x + SIDE * y + AXIS * z


def net_at(a_, b_):
    """A point on the net: a_ goes round from one post to the other, b_ goes up from the grass and over to the bar."""
    f = math.pi / 2 + math.pi * a_
    lat = -0.60 + 1.72 * b_
    d = W.unit(OUT * math.cos(f) * math.cos(lat) + SIDE * math.sin(f) * math.cos(lat) + AXIS * math.sin(lat))
    r = 960 + 150 * math.exp(-(angle(d, W.unit(-OUT + AXIS * 0.12)) / 0.42) ** 2)
    c = d * r
    c = c + OUT * (LINE - 40) * (abs(2 * a_ - 1) ** 6)          # and it is tied to the posts
    return c * min(1.0, 1140 / np.linalg.norm(c))


def net(w):
    w.part = "net"
    for i in range(27):
        a_ = i / 26
        w.rod([net_at(a_, b_) for b_ in np.linspace(0, 1, 22)], 11, 11, 56, JADE if i % 13 else GOLD, normal=AXIS, fill=0.95)
    for k in range(17):
        b_ = k / 16
        w.rod([net_at(a_, b_) for a_ in np.linspace(0, 1, 40)], 11, 11, 56, JADE, normal=AXIS, fill=0.95)


def frame(w):
    """Two posts and a bar."""
    w.part = "post"
    for e in (-1, 1):
        for t in range(4):
            q = (OUT * math.cos(t * math.pi / 2) + SIDE * math.sin(t * math.pi / 2)) * 30
            w.rod([place(LINE, POST * e, GRASS + 10) + q, place(LINE, POST * e, BAR) + q], 56, 13, 62, RUBY, normal=W.unit(q), fill=0.95)
    for t in range(4):
        q = (OUT * math.cos(t * math.pi / 2) + AXIS * math.sin(t * math.pi / 2)) * 30
        w.rod([place(LINE, -POST, BAR) + q, place(LINE, POST, BAR) + q], 56, 13, 62, RUBY, normal=W.unit(q), fill=0.95)


def grass(w):
    w.part = "grass"
    for x in range(-11, 12):
        for y in range(-11, 12):
            c = place(x * 86, y * 86, GRASS)
            r = np.linalg.norm(c)
            if r > 1150 or r < 640:
                continue
            on_line = abs(x * 86 - LINE) < 44
            w.plate(c, AXIS, OUT, (80, 13, 80), GOLD if on_line else JADE if (x // 2) % 2 else W.BLUE)


PHI = (1 + math.sqrt(5)) / 2
FIVES = [W.unit(_x * v[t] + _y * v[(t + 1) % 3] + AXIS * v[(t + 2) % 3])
         for v in [(0, a_, b_ * PHI) for a_ in (-1, 1) for b_ in (-1, 1)] for t in range(3)]


def ball(w):
    """Behind him. The floor of the core is the ball; here are its seams."""
    w.part = "patch"
    for i, a_ in enumerate(FIVES):
        for b_ in FIVES[i + 1:]:
            if angle(a_, b_) < 1.2:
                pts = [W.unit(a_ * (1 - t) + b_ * t) * 455 for t in np.linspace(0.30, 0.70, 5)]
                w.rod(pts, 16, 18, 50, GOLD, normal=W.unit(a_ + b_), fill=0.95)


def keeper(w):
    """Full length, with both hands."""
    c = place(520, -560, 60)
    go = W.unit(-SIDE + AXIS * 0.42 + OUT * 0.12)               # which way he went
    p, f, u, s = loose(c, W.unit(OUT * -0.9 + AXIS * 0.15), go)
    w = Big(w, c, 1.4)
    w.part = "shirt"
    turned(w, p(-150, 0), f, [(0, 46), (70, 56), (140, 60), (164, 26)], lambda x, q: GOLD, course=29, pane=28, thick=12)
    w.part = "keeper"
    ball_of(w, p(62, 14), 42, u, JADE, 23, 12)
    for e in (-1, 1):
        w.ring(p(66, 62, e * 17), W.unit(u + f * 0.2), 13, 12, 11, 8, RUBY, fill=0.95)
        limb(w, [p(-4, 4, e * 56), p(90, 10, e * 84), p(180, 18, e * 52)], 17, GOLD, 28)
        w.part = "glove"
        for k in range(4):
            w.rod([p(196, 18, e * (34 + 16 * k)), p(256, 26, e * (26 + 23 * k))], 14, 18, 30, RUBY, normal=u, fill=0.95)
        w.plate(p(196, 18, e * 56), u, f, (66, 22, 40), RUBY)
        w.part = "keeper"
        limb(w, [p(-150, 0, e * 28), p(-240, 20 + 30 * e, e * 50), p(-330, -20 + 40 * e, e * 44)], 21, JADE, 30)
        w.plate(p(-352, 4 + 40 * e, e * 44), f, u, (34, 18, 76), RUBY)
    w.part = "hair"
    ball_of(w, p(56, 2), 52, u, RUBY, 24, 12, skip=lambda o: float(o @ u) > 0.35)


def person(w, c, up, fwd, k, coat, skin, hair, pose):
    """Flares, a collar and a great deal of hair."""
    p, f, u, s = loose(c, up, fwd)
    w = Big(w, c, k)
    w.part = "flares"
    for e in (-1, 1):
        x = 40 * e if pose != "walk" else 26 * e
        fx = 0 if pose != "walk" else 52 * e
        turned(w, p(fx, 6, x + 16 * e), W.unit(u + s * -e * 0.12 - f * fx / 170), [(0, 48), (60, 30), (150, 27)], lambda t, q: coat, course=30, pane=26, thick=11)
        w.plate(p(fx + 26, 0, x + 18 * e), u, f, (36, 16, 78), skin)
    w.part = "shirt"
    turned(w, p(0, 160), u, [(0, 44), (60, 52), (116, 60), (140, 26)], lambda t, q: coat if pose != "wall" else skin, course=30, pane=28, thick=11)
    w.part = "head"
    ball_of(w, p(6, 340), 40, u, skin, 22, 11)
    for e in (-1, 1):
        w.ring(p(48, 346, e * 16), f, 11, 11, 10, 7, hair, fill=0.95)
    w.rod([p(48, 322, -14), p(51, 316, 0), p(48, 322, 14)], 8, 10, 14, hair, normal=f, fill=0.95)
    w.part = "hair"
    ball_of(w, p(-14, 368), 66, u, hair, 29, 13, skip=lambda o: float(o @ f) > 0.42 and float(o @ u) < 0.55)
    w.part = "arm"
    if pose == "point":                                         # there is only one way to do this
        limb(w, [p(0, 286, 62), p(20, 356, 112), p(30, 440, 160)], 17, coat, 28)
        ball_of(w, p(32, 462, 172), 22, u, skin, 17, 10)
        w.rod([p(34, 480, 182), p(38, 522, 204)], 13, 13, 24, skin, normal=f, fill=0.95)
        limb(w, [p(0, 286, -62), p(14, 226, -112), p(36, 178, -62)], 17, coat, 28)
    elif pose == "walk":                                        # with one hand out
        limb(w, [p(0, 286, 62), p(60, 256, 74), p(150, 270, 60)], 17, coat, 28)
        ball_of(w, p(172, 272, 58), 23, u, skin, 17, 10)
        limb(w, [p(0, 286, -62), p(-24, 214, -84), p(-10, 152, -84)], 17, coat, 28)
    else:                                                       # holding the coats
        for e in (-1, 1):
            limb(w, [p(0, 280, e * 62), p(40, 220, e * 84), p(84, 226, e * 40)], 16, skin, 26)
        w.part = "coats"
        for q, tone in ((-30, RUBY), (34, JADE)):
            for y in range(5):
                for x in (-1, 0, 1):
                    w.plate(p(96 + 6 * abs(x), 212 - 38 * y, q + x * 25), f, u, (23, 18, 36), tone)


def striker(w):
    """He was only trying to keep it low."""
    c = place(960, 210, GRASS + 14)
    person(w, c, AXIS, -OUT, 1.15, RUBY, JADE, GOLD, "point")


def pigeon(w):
    """It has seen a great many of these."""
    c = place(LINE, 330, BAR + 34)
    p, f, u, s = loose(c, AXIS, OUT + SIDE * 0.5)
    w = Big(w, c, 1.35)
    w.part = "pigeon"
    ball_of(w, p(-6, 62), 58, u, JADE, 26, 12)
    ball_of(w, p(40, 124), 34, u, RUBY, 20, 11)
    for e in (-1, 1):
        w.rod([p(66, 128, e * 24), p(72, 122, e * 12)], 8, 10, 16, GOLD, normal=f, fill=0.95)
        for k in range(4):
            w.rod([p(10 - 16 * k, 84 - 6 * k, e * 60), p(-80 - 14 * k, 50 - 7 * k, e * 50)], 26, 11, 34, JADE if k % 2 else GOLD, normal=s, taper=lambda x: 1 - 0.4 * x, fill=0.95)
        w.rod([p(6, 10, e * 18), p(10, -6, e * 20)], 9, 9, 16, GOLD, normal=f, fill=0.95)
    w.rod([p(72, 116), p(94, 106)], 14, 14, 22, GOLD, normal=u, fill=0.95)
    for z in (-1, 0, 1):
        w.rod([p(-56, 46, z * 16), p(-128, 30, z * 30)], 26, 10, 34, JADE, normal=u, fill=0.95)


def crowd(w):
    """Half of them."""
    for row in range(7):
        la = -0.42 + 0.155 * row
        n = 15
        for j in range(n):
            f = FRONT + (j - 7 + 0.5 * (row % 2)) * 0.135
            d = at(la, f)
            c = d * 1085
            i = row * 31 + j * 7
            tone = W.TEAMS[(j // 5 + (i % 11 == 0)) % 3]
            w.part = "crowd"
            w.plate(c - AXIS * 34, d, AXIS, (74, 26, 50), tone)
            w.ring(c + AXIS * 26, AXIS, 24, 40, 14, 6, tone, fill=0.93)
            if i % 3:                                           # and this half has its arms up
                for e in (-1, 1):
                    t = np.cross(AXIS, d)
                    w.rod([c + t * e * 40 - AXIS * 14, c + t * e * 56 + AXIS * 52], 13, 13, 34, tone, normal=d, fill=0.95)


def cut(d, more=0.0):
    return False


def build(w):
    keeper(w)
    striker(w)
    pigeon(w)
    frame(w)
    ball(w)
    net(w)
    crowd(w)
    grass(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            five = any(angle(d, q) < 0.25 for q in FIVES)
            w.plate(d * (FLOOR + (6 if five else -8)), d, W.unit(np.cross(AXIS, d)), (60, 24 if five else 8, math.tau * math.cos(la) * FLOOR / n * 0.93), GOLD if five else W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if float(x @ OUT) < -0.2 and float(x @ AXIS) > 0][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "keeper", "glove", "shirt", "hair", "head", "arm", "pigeon", "post", "net", "patch")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(place(960, -40, 250), place(0, -40, -30), AXIS, 106),
    "keeper": eye(place(960, -330, 200), place(500, -600, 80), AXIS, 96),
    "net": eye(place(-420, 620, 420), place(-900, -160, 60), AXIS, 102),
    "crowd": eye(place(330, 0, 640), place(1080, 60, 60), AXIS, 100),
    "pigeon": eye(place(820, 420, 690), place(LINE, 300, BAR + 90), AXIS, 80),
    "behind": eye(place(-740, -420, -260), place(420, -480, 60), AXIS, 100),
    "striker": eye(place(520, 60, -330), place(960, 210, -330), AXIS, 92),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Snowflake", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Panda", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Lemur", "element": "Mass", "count": 3},
]
HIVES = []
