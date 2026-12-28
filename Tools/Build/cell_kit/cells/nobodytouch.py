"""A diving bell that has come down on something."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "nobodytouch"
SEED = 823
NAME = "Nobody Touch Anything"
DESCRIPTION = "The inside of a diving bell, on the bottom of the sea. They were let down to look for a chest of silver, and they have found a mine. It is an old one, and it may have stopped working. The bell came down over the top of it as neatly as a lid. Two of them are sitting very still with their knees together. The octopus lives here, and wants to know what the spikes are for."
ORIGIN = {
    "maker": "cast for the harbour board, and tested in a pond",
    "today": "spikes on a core are usually crystals; these are the other kind",
    "needs": "a core with horns, a wall with windows, and one long arm coming in",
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


LO, HI = -460.0, 460.0
OCTO = 0.55                                                     # the window that it is looking in at
HORNS = [d for d in W.fibonacci(26) if d @ AXIS > -0.75]

def round_(f):
    return _x * math.cos(f) + _y * math.sin(f), -_x * math.sin(f) + _y * math.cos(f)


def around(f, g):
    return (f - g + math.pi) % math.tau - math.pi


def bell(z):
    """Straight sides, a round shoulder."""
    if z < 250:
        return 985.0 + 0.10 * (250 - z) * (1 if z > -400 else 1)
    return 985.0 * math.sqrt(max(0.0, 1 - ((z - 250) / 640.0) ** 2))


def glass(z):
    return min(985.0, bell(z))


WINDOWS = [(OCTO + math.tau * k / 6, 120.0, 235.0 if k == 0 else 170.0) for k in range(6)]


def window(f, z):
    return any((around(f, g) * 985) ** 2 + (z - h) ** 2 < r * r for g, h, r in WINDOWS)


def hull(w):
    path = [(-540 + 66 * k) for k in range(12)] + [250 + 640 * math.sin(a_) for a_ in np.linspace(0.10, 1.30, 12)]
    path = [z for z in path if z < 870]
    for k in range(len(path) - 1):
        z0, z1 = path[k], path[k + 1]
        r0, r1 = bell(z0), bell(z1)
        r, z = (r0 + r1) / 2, (z0 + z1) / 2
        if math.hypot(r, z) > 1160:
            continue
        n = max(12, int(round(math.tau * r / 104)))
        tall = math.hypot(r1 - r0, z1 - z0)
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            if window(f, z):
                continue
            o, t = round_(f)
            up = W.unit(o * (r1 - r0) + AXIS * (z1 - z0))
            band = k in (1, 11)
            w.part = "band" if band else "hull"
            w.plate(o * r + AXIS * z, W.unit(np.cross(t, up)), t, (tall * 0.93, 24 if band else 15, math.tau * r / n * 0.93), GOLD if band else W.BLUE)
    w.part = "porthole"
    for g, h, r in WINDOWS:
        o, t = round_(g)
        n = int(math.tau * r / 62)
        for j in range(n):
            q = math.tau * j / n
            f = g + r * math.cos(q) / 985
            oo, tt = round_(f)
            w.plate(oo * 968 + AXIS * (h + r * math.sin(q)), oo, W.unit(-tt * math.sin(q) + AXIS * math.cos(q)), (46, 34, math.tau * r / n * 0.92), GOLD)


def mine(w):
    """It may have stopped working."""
    for d in HORNS:
        w.part = "horn"
        w.ring(d * 456, d, 66, 24, 24, 11, GOLD, fill=0.95)
        w.rod([d * 446, d * 540, d * 606], 44, 44, 44, JADE, normal=W.tangent_pair(d)[0], fill=0.95, taper=lambda x: 1 - 0.35 * x)
        ball_of(w, d * 622, 27, d, JADE, 17, 10)
    w.part = "seam"
    for j in range(30):
        f = math.tau * j / 30
        o, t = round_(f)
        if all(angle(o, d) > 0.24 for d in HORNS):
            w.plate(o * 458, o, t, (52, 26, 88), RUBY)
    w.part = "chain"                                            # down to whatever it is tied to
    for k in range(6):
        c = AXIS * (-500 - 88 * k)
        if k < 7:
            w.ring(c, _x if k % 2 else _y, 38, 24, 20, 10, JADE, fill=0.95)


def octopus(w):
    """It lives here."""
    o, t = round_(OCTO)
    c = o * 960 + AXIS * 130
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "octopus"
    ball_of(w, p(-10, 30), 150, u, RUBY, 44, 15, tall=1.05)
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.62 + u * 0.18)
        q = p(-10, 30) + n * 172
        w.ring(q, n, 44, 22, 20, 14, JADE, fill=0.95)
        w.plate(q + n * 4, n, s, (17, 16, 58), GOLD)            # the pupil lies down
    w.part = "arm"
    horn = max(HORNS, key=lambda d: float(d @ W.unit(-_y * 0.0 + o + AXIS * 0.55)))
    tip = horn * 672
    arms = [
        [p(30, -70, 30), p(120, -60, 60), p(210, 60, 70), tip + u * 60 + o * 70, tip + o * 26],          # this one
        [p(20, -90, -60), p(120, -170, -130), p(140, -330, -190), p(70, -460, -260), p(120, -540, -330)],
        [p(10, -60, 130), p(70, -110, 300), p(60, -40, 440), p(90, 60, 520), p(130, 40, 590)],
        [p(10, -50, -130), p(60, 20, -290), p(70, 150, -400), p(110, 210, -470), p(150, 160, -520)],
        [p(10, 150, 60), p(50, 300, 120), p(110, 420, 60), p(170, 440, -30), p(190, 390, -70)],
        [p(20, -100, 20), p(90, -240, 40), p(100, -400, 80), p(160, -520, 150), p(230, -545, 240)],
    ]
    for pts in arms:
        q = np.array(pts, float)
        x = np.linspace(0, len(q) - 1, 26)
        smooth = np.array([np.interp(x, range(len(q)), q[:, i]) for i in range(3)]).T
        for _ in range(4):
            smooth[1:-1] = (smooth[:-2] + 2 * smooth[1:-1] + smooth[2:]) / 4
        for g in range(4):
            r = 30
            off = (u if g % 2 else s) * (1 if g < 2 else -1)
            w.rod([smooth[i] + off * r * (1 - 0.75 * i / 25) for i in range(26)], 40, 15, 42, RUBY if g != 3 else JADE, normal=off, taper=lambda x: 1 - 0.72 * x, fill=0.94)


def diver(w, g, k):
    """Very still."""
    o, t = round_(g)
    c = o * 830 + AXIS * -330
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "bench"
    for z in range(-2, 3):
        w.plate(p(0, -14, z * 66), u, f, (62, 17, 132), JADE)
    w = Big(w, c, 1.55)
    w.part = "diver"
    coat = GOLD if k else JADE
    turned(w, p(0, 0), u, [(0, 48), (70, 56), (112, 40)], lambda x, q: coat, course=28, pane=29, thick=12)
    w.ring(p(0, 120), u, 46, 20, 16, 14, RUBY if k else GOLD, fill=0.95)
    h = p(0, 172)
    ball_of(w, h, 52, u, GOLD if not k else JADE, 25, 13, skip=lambda x: float(x @ f) > 0.80)      # the helmet
    w.ring(h + f * 50, f, 36, 17, 14, 12, RUBY, fill=0.95)
    for e in (-1, 1):
        w.ring(h + f * 60 + s * e * 15 + u * 5, f, 9, 13, 9, 6, JADE if not k else GOLD, fill=0.95)
        limb(w, [p(12, 0, e * 22), p(76, 4, e * 17), p(80, -84, e * 17)], 18, coat, 27)
        w.plate(p(94, -98, e * 18), u, f, (32, 22, 66), RUBY)
        limb(w, [p(0, 92, e * 54), p(30, 40, e * 66), p(70, 24, e * 26)], 13, coat, 24)
    w.part = "hose"
    q = [p(-48, 172), p(-80, 240, 20), p(-62, 330, 50), p(-90, 430, 20)]
    w.rod(q, 17, 17, 28, RUBY, normal=s, fill=0.9)


def silver(w):
    """There it is. Nobody has mentioned it."""
    o, t = round_(OCTO + 3.9)
    c = o * 800 + AXIS * -545
    p, f, u, s = loose(c, AXIS, -o)
    w.part = "chest"
    for z in range(-3, 4):
        for y in range(3):
            w.plate(p(82, 22 + 46 * y, z * 44), f, u, (41, 17, 43), GOLD if abs(z) in (3, 1) else JADE)
        for x in range(4):
            a_ = 0.5 + 0.36 * x
            w.plate(p(-60 - 74 * math.sin(a_) * 0.4, 130 + 50 * x + 30, z * 44), W.unit(f - u * 0.3), u, (41, 17, 47), GOLD if abs(z) in (3, 1) else RUBY)
    w.part = "coin"
    for k in range(26):
        g = k * 2.4
        r = 15 * math.sqrt(k)
        w.plate(p(r * math.cos(g) * 0.8, 150 + 30 * math.exp(-k / 9), r * math.sin(g) * 1.6), W.unit(u + W.fibonacci(26)[k] * 0.4), f, (30, 9, 30), W.BLUE if k % 3 else GOLD)


def cut(d, more=0.0):
    return False


def build(w):
    octopus(w)
    diver(w, OCTO + 2.15, 0)
    diver(w, OCTO - 1.95, 1)
    silver(w)
    mine(w)
    hull(w)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            if any(angle(d, h) < 0.10 for h in HORNS):
                continue
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if True]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for i in range(36):                                        # the wall is not a ball here, so they hang on the wall itself
        z = LO + (HI - LO) * (i + 0.5) / 36
        o = _x * math.cos(2.4 * i) + _y * math.sin(2.4 * i)
        w.sow(o * (glass(z) - 14) + AXIS * z, -o, W.WATER)
    Q.first(w, "diver", "octopus", "arm", "horn", "coin", "chest", "hose", "chain", "bench", "porthole", "band")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.0, OCTO + 1.25) * 900 + AXIS * 230, at(0.0, OCTO - 1.1) * 330 + AXIS * 30, AXIS, 108),
    "octopus": eye(at(0.0, OCTO - 0.75) * 720 + AXIS * 210, at(0.0, OCTO) * 850 + AXIS * 140, AXIS, 100),
    "nearly": eye(at(0.0, OCTO + 0.62) * 860 + AXIS * 430, at(0.0, OCTO) * 640 + AXIS * 270, AXIS, 88),
    "still": eye(at(0.0, OCTO + 1.45) * 740 + AXIS * -90, at(0.0, OCTO + 2.15) * 820 + AXIS * -190, AXIS, 92),
    "other": eye(at(0.0, OCTO - 1.25) * 740 + AXIS * -90, at(0.0, OCTO - 1.95) * 820 + AXIS * -190, AXIS, 92),
    "silver": eye(at(0.0, OCTO + 3.3) * 740 + AXIS * -260, at(0.0, OCTO + 3.9) * 800 + AXIS * -420, AXIS, 92),
    "above": eye(at(1.05, OCTO + 2.6) * 800, at(0.1, OCTO) * 300, AXIS, 104),
}
PARTS = {"nucleus": "Divingbell", "cytoplasm": ("Downscope", "globes"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Lemur", "element": "Time", "count": 3},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Panda", "element": "Space", "count": 4},
    {"species": "Ram", "element": "Mass", "count": 3},
]
HIVES = []
