"""A room on a space station, where everything has been let go of."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, hull, line, turned

KEY = "whichwayisup"
SEED = 521
NAME = "Which Way Is Up"
DESCRIPTION = "A room on a space station, where everything has been let go of. Lunch is by the window and the water is going round in one piece. Somebody is asleep on what somebody else is using as the floor. The cat was brought up as an experiment. It has stopped trying to land on its feet, because there is nothing to land on, and it is the only one here who minds."
ORIGIN = {
    "maker": "sent up in pieces and bolted together by people who could each see their own house from there",
    "today": "nothing in the HyperSea has an up; this is the one place that people went on purpose to find that out",
    "needs": "a creature that has a right way up, loses it, and gets used to it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.09]))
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



def astronaut(w, c, u, f, S, i):
    """Whichever way up suits."""
    s = np.cross(u, f)
    p = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * S
    w.part = "suit"
    turned(w, p(0, -64), u, [(0, 40 * S), (30 * S, 50 * S), (104 * S, 56 * S), (124 * S, 32 * S)], lambda t, g: JADE if t < 0.36 or t > 0.5 else RUBY, course=28 * S, pane=32 * S)
    a = 0.8 * math.sin(1.7 * i)
    for e in (-1, 1):
        limb(w, [p(4, 40, 58 * e), p(54, 30 + 40 * a * e, 104 * e), p(110, 62 + 64 * a * e, 92 * e)], 19 * S, JADE, 32 * S)
        limb(w, [p(6, -72, 28 * e), p(62 + 18 * e * a, -112, 40 * e), p(40 - 60 * e * a, -184, 50 * e)], 24 * S, JADE, 34 * S)
        w.part = "glove"
        w.ring(p(124, 66 + 68 * a * e, 91 * e), f, 17 * S, 24 * S, 13, 7, GOLD, fill=0.95)
        w.ring(p(40 - 60 * e * a, -198, 50 * e), u, 26 * S, 20 * S, 15, 9, RUBY, fill=0.95)
        w.part = "suit"
    h = p(4, 112)
    w.part = "helmet"
    ball_of(w, h, 56 * S, u, JADE, 27 * S, 11, skip=lambda o: angle(o, W.unit(f + u * 0.05)) < 0.88)
    w.part = "visor"
    ball_of(w, h, 51 * S, u, GOLD, 25 * S, 9, skip=lambda o: angle(o, W.unit(f + u * 0.05)) > 0.74)
    w.part = "pack"
    box(w, p(-78, 16), u, s, f, (118 * S, 96 * S, 44 * S), RUBY)


def cat(w, c, u, f, S):
    """All four feet out, waiting for a floor."""
    s = np.cross(u, f)
    p = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * S
    w.part = "cat"
    hull(w, c, f, u, [(-112 * S, 26 * S, 26 * S, 0), (-60 * S, 48 * S, 46 * S, 6 * S), (20 * S, 46 * S, 44 * S, 4 * S), (76 * S, 30 * S, 30 * S, 10 * S)], GOLD, pane=30 * S, thick=11)
    for x, g in ((56, 1), (-76, -1)):
        for e in (-1, 1):
            limb(w, [p(x, -22, 30 * e), p(x + 34 * g, -64, 66 * e), p(x + 62 * g, -114, 84 * e)], 15 * S, GOLD, 30 * S)
    h = p(116, 44)
    ball_of(w, h, 48 * S, u, GOLD, 25 * S, 11)
    for e in (-1, 1):
        w.rod([h + (u * 40 + s * 26 * e) * S, h + (u * 92 + s * 40 * e) * S], 36 * S, 13, 26 * S, GOLD, normal=f, taper=lambda t: 1 - 0.7 * t, fill=0.95)
    w.part = "tail"
    w.rod([p(-114, 8), p(-170, 50), p(-176, 122), p(-222, 168), p(-268, 150)], 26 * S, 24 * S, 28 * S, RUBY, normal=s, fill=0.94)
    w.part = "cat face"
    for e in (-1, 1):
        w.ring(h + (f * 44 + u * 10 + s * 20 * e) * S, W.unit(f + s * e * 0.4), 12 * S, 13, 12, 8, JADE, fill=0.95)
        for k in (-1, 1):
            w.rod([h + (f * 48 - u * 14 + s * 16 * e) * S, h + (f * 52 + u * (-14 + 14 * k) + s * 76 * e) * S], 7, 7, 30, W.BLUE, normal=u, fill=0.92)
    w.ring(h + (f * 50 - u * 12) * S, f, 7 * S, 13, 9, 6, RUBY, fill=0.95)


def blob(w, c, r, i):
    """Water, all in one piece and wobbling."""
    a = W.unit(np.array([math.sin(i), math.cos(2.3 * i), math.sin(1.7 * i + 1)]))
    w.part = "water"
    ball_of(w, c, r, a, JADE, 34, 9, tall=1.0 + 0.25 * math.sin(2.1 * i), skip=lambda o: angle(o, W.unit(line(a, 1.0) + a * 0.3)) < 0.55)


def lunch(w, c, a, i):
    """One of five things that ought to be on a plate."""
    b, d = W.tangent_pair(a)
    k = i % 5
    if k == 0:                                                 # a sandwich, coming apart
        w.part = "sandwich"
        for j, (tone, y) in enumerate(((GOLD, -44), (RUBY, -14), (JADE, 16), (GOLD, 54))):
            for x in (-1, 0, 1):
                for z in (-1, 0, 1):
                    if x + z < 2:
                        w.plate(c + a * y + (b * x + d * z) * 42 + b * 6 * j, W.unit(a + b * 0.1 * j), b, (39, 15, 39), tone)
    elif k == 1:                                               # an apple with one bite out
        w.part = "apple"
        ball_of(w, c, 60, a, RUBY, 27, 11, skip=lambda o: angle(o, W.unit(b + a * 0.4)) < 0.62)
        w.rod([c + a * 60, c + a * 96 + d * 12], 11, 11, 20, JADE, normal=b)
        w.rod([c + a * 80 + d * 14, c + a * 96 + d * 62], 28, 9, 25, JADE, normal=b, fill=0.95)
    elif k == 2:                                               # a pouch with a straw
        w.part = "pouch"
        box(w, c, a, b, d, (128, 88, 34), RUBY)
        w.rod([c + a * 70, c + a * 128, c + a * 150 + b * 46], 14, 14, 28, GOLD, normal=d, fill=0.94)
    elif k == 3:                                               # a spanner
        w.part = "spanner"
        w.rod([c - a * 110, c + a * 70], 30, 16, 40, GOLD, normal=d, fill=0.95)
        w.rod([c + a * 122 + (a * -math.cos(x) + b * math.sin(x)) * 46 for x in np.linspace(-2.2, 2.2, 10)], 28, 18, 25, GOLD, normal=d, fill=0.95)
    else:                                                      # a biro
        w.part = "pen"
        w.rod([c - a * 100, c + a * 74], 24, 24, 35, JADE, normal=d, fill=0.95)
        w.rod([c + a * 78, c + a * 118], 19, 19, 20, RUBY, normal=d, taper=lambda t: 1 - 0.6 * t, fill=0.95)


def sleeper(w, m):
    """Zipped in, on the wall, with both arms out in front the way arms go up here."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    c = m * (WALL - 86)
    w.part = "bag"
    hull(w, c, up, -m, [(-200, 30, 44, 0), (-120, 50, 78, 0), (60, 56, 92, 0), (118, 44, 78, 0)], RUBY, pane=44, thick=13)
    w.part = "strap"
    for y in (-110, 40):
        w.rod([c + up * y - s * 128 + m * 50, c + up * y - s * 84 - m * 48, c + up * y - m * 70, c + up * y + s * 84 - m * 48, c + up * y + s * 128 + m * 50], 24, 11, 36, GOLD, normal=lambda q: q - c, fill=0.94)
    h = c + up * 176
    w.part = "sleeper"
    ball_of(w, h, 46, up, GOLD, 26, 11)
    for e in (-1, 1):
        limb(w, [c + up * 100 + s * 58 * e - m * 46, c + up * 124 + s * 70 * e - m * 130, c + up * 150 + s * 46 * e - m * 178], 17, JADE, 32)
        w.rod([h - m * 46 + s * (18 * e - 11), h - m * 48 - up * 5 + s * 18 * e, h - m * 46 + s * (18 * e + 11)], 9, 9, 12, RUBY, normal=m, fill=0.95)


def hatch(w, m, i):
    w.part = "hatch"
    for r, y, tone in ((214, WALL - 20, GOLD), (250, WALL - 34, W.BLUE)):
        w.ring(m * y, m, r, 44, 34, int(r / 9), tone, fill=0.95)
    w.part = "door"                                            # swung in, on its hinge
    a = line(m, 1.3 * i)
    c = m * (WALL - 170) + a * 262
    n = W.unit(a + m * 0.25)
    for r in (150, 104, 58):
        w.ring(c, n, r, 42, 18, int(r / 7), (JADE, RUBY, GOLD)[(r - 58) // 46], face="axis", fill=0.95)
    for k in range(3):
        o = line(n, math.tau * k / 3)
        w.rod([c - n * 24 + o * 20, c - n * 24 + o * 120], 17, 17, 34, GOLD, normal=n, fill=0.94)


def rail(w, m, i):
    """Something to hold on to."""
    a = line(m, 0.9 * i)
    w.part = "handrail"
    c = m * (WALL - 58)
    w.rod([c + m * 40 - a * 96, c - a * 96, c + a * 96, c + m * 40 + a * 96], 18, 18, 38, GOLD, normal=np.cross(m, a), fill=0.94)


def desk(w, m, i):
    """Screens. One of them has been showing the same warning for a year."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    w.part = "screen"
    for x in (-1, 0, 1):
        c = m * (WALL - 46 - 26 * abs(x)) + s * x * 176
        n = W.unit(-m - s * x * 0.35)
        t = W.unit(np.cross(up, n))
        for e in (-1, 1):
            w.rod([c + t * e * 78 - up * 62, c + t * e * 78 + up * 62], 17, 17, 41, JADE, normal=n, fill=0.95)
            w.rod([c + up * e * 62 - t * 66, c + up * e * 62 + t * 66], 17, 17, 44, JADE, normal=n, fill=0.95)
        for k in range(3):
            w.rod([c - t * 50 + up * (32 - 32 * k), c + t * (50 - 30 * ((k + x + i) % 3)) + up * (32 - 32 * k)], 14, 9, 30, RUBY if x == 0 else GOLD, normal=n, fill=0.9)


WINDOW = at(-0.35, 1.0)
HATCHES = [at(0.55, 2.9), at(-0.45, 4.7), at(0.70, 5.9)]
DESKS = [at(-0.30, 3.2), at(0.45, 1.6)]
BUNK = at(0.12, 5.3)
CAT = at(0.10, 0.75)
CREW = [at(0.42, 3.9), at(-0.72, 2.3), at(0.95, 1.2), at(-0.62, 5.9), at(-0.20, 3.1), at(0.35, 2.3)]
FLOAT = choose(18, 0.36, lambda d: rest(d, 0.44, CREW, [CAT]), 1100)
RAILS = choose(14, 0.40, lambda d: rest(d, 0.40, HATCHES, DESKS, [BUNK]) and angle(d, WINDOW) > 0.72, 1300)


def cut(d, more=0.0):
    return angle(d, WINDOW) < 0.50 + more or any(angle(d, m) < 0.175 + more for m in HATCHES)


def build(w):
    cat(w, CAT * 800, W.unit(-CAT * 0.2 + line(CAT, 1.0)), W.unit(np.cross(line(CAT, 1.0) - CAT * 0.2, CAT)), 1.5)
    for i, d in enumerate(CREW):
        u = W.unit(line(d, 2.2 * i) + d * 0.6 * math.cos(1.9 * i))
        f = W.unit(CAT * 800 - d * 780)
        astronaut(w, d * 790, u, W.unit(f - u * float(f @ u)), 1.62, i)
    for i, d in enumerate(FLOAT):
        c = d * (660 + 95 * (i % 4))
        if i % 4 == 0:
            blob(w, c, 78 + 12 * (i % 3), i)
        else:
            start = len(w.c)
            lunch(w, c, W.unit(line(d, 2.1 * i) + d * math.sin(i)), i)
            for k in range(start, len(w.c)):                   # everything up here is worth looking at
                w.c[k], w.s[k] = c + (w.c[k] - c) * 1.45, np.asarray(w.s[k], float) * 1.45
    for i, m in enumerate(HATCHES):
        hatch(w, m, i)
    for i, m in enumerate(DESKS):
        desk(w, m, i)
    sleeper(w, BUNK)
    for i, m in enumerate(RAILS):
        rail(w, m, i)
    w.part = "window"                                          # six panes round a seventh, and the whole world outside
    for a, tone in ((0.20, GOLD), (0.53, JADE)):
        pts = []
        for k in range(6):
            p, q = (W.unit(WINDOW + line(WINDOW, math.tau * (k + j) / 6) * math.tan(a)) for j in (0, 1))
            pts += [W.unit(p + (q - p) * t) * (WALL - 14) for t in np.linspace(0, 1, 9 if a > 0.3 else 5)[:-1]]
        w.rod(pts, 50, 42, 62, tone, normal=lambda q: q, closed=True, fill=0.95)
    for k in range(6):
        o = line(WINDOW, math.tau * k / 6)
        w.rod([W.unit(WINDOW + o * math.tan(a)) * (WALL - 14) for a in np.linspace(0.245, 0.485, 6)], 42, 40, 56, GOLD, normal=WINDOW, fill=0.95)
    w.part = "rack"                                            # lockers, on what might be the ceiling
    rows = 18
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 190)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 4 - 34 * ((a * 5 + b * 3) % 4 == 0)), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 24, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.10, FLOAT)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16) and rest(x, 0.26, HATCHES, DESKS, [BUNK])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "cat face", "handrail", "strap", "visor")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_cu = W.unit(-CAT * 0.2 + line(CAT, 1.0))
_cf = W.unit(np.cross(line(CAT, 1.0) - CAT * 0.2, CAT))
SHOTS = {
    "whole": eye(-WINDOW * 648 + AXIS * 574, WINDOW * 900 + AXIS * 260, AXIS, 100),
    "cat": eye(CAT * 800 + _cf * 470 + W.unit(np.cross(_cu, _cf)) * 230 + _cu * 60, CAT * 800, _cu, 84),
    "window": eye(WINDOW * 540 - AXIS * 330, WINDOW * 1100 - AXIS * 20, AXIS, 92),
    "crew": eye(CREW[0] * 760 + W.unit(CAT - CREW[0] * float(CAT @ CREW[0])) * 420 + AXIS * 200, CREW[0] * 790, CREW[0], 88),
    "asleep": eye(BUNK * 640 + AXIS * 330, BUNK * 1040, AXIS, 84),
    "hatch": eye(HATCHES[1] * 520 + AXIS * 330, HATCHES[1] * 1080, AXIS, 92),
}
PARTS = {"nucleus": "Signposts", "cytoplasm": ("Spaceflight", "even"), "sky": "Lowpass"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "LanternCap", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Morel", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Firefly", "Space"), ("Silkmoth", "Time"), ("Weaver", "Charge"), ("Isopod", "Space"))]
HIVES = []
