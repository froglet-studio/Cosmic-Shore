"""The inside of a paper donkey, at a party, one swing from the end."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "onemoreswing"
SEED = 613
NAME = "One More Swing"
DESCRIPTION = "The inside of a paper donkey, at a party, one swing from the end. Everything in here has been looking forward to this. It was poured in through the back in the dark a week ago, and it has heard the string go up and the counting and the shouting, and somebody small being turned round three times. There is a stick through the wall. There is daylight. The next one is the grandmother, and she is not going to miss."
ORIGIN = {
    "maker": "pasted together from last week's news and more colours than were needed",
    "today": "a wall in a cell is meant to last; this one was made with great care in order to be broken",
    "needs": "a wall that gives way where it is hit enough times, and lets the whole cell out at once",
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


HOLE = at(0.18, 0.35)
_hu = W.unit(AXIS - HOLE * float(AXIS @ HOLE))
_hs = np.cross(_hu, HOLE)


def sweet(w, c, g, r, tone, tie):
    """Twisted up in paper at both ends."""
    w.part = "sweet"
    ball_of(w, c, r, g, tone, r * 0.42, max(9, r * 0.14), tall=1.25)
    w.part = "wrapper"
    s = W.unit(np.cross(g, AXIS if abs(float(g @ AXIS)) < 0.9 else _x))
    u = np.cross(g, s)
    for e in (-1, 1):
        q = c + g * e * r * 1.32
        w.ring(q, g, r * 0.26, r * 0.22, r * 0.12, 7, tie, fill=0.95)
        for k in range(8):
            f = math.tau * k / 8
            o = s * math.cos(f) + u * math.sin(f)
            w.rod([q + g * e * r * 0.1 + o * r * 0.2, q + g * e * r * (0.72 + 0.12 * (k % 2)) + o * r * 0.72], r * 0.46, 9, r * 0.42, tone if k % 2 else tie, normal=o, taper=lambda t: 0.7 + 0.5 * t, fill=0.95)


def lolly(w, c, up, n, r, i):
    """A coil of two colours, on a stick."""
    a = np.cross(up, n)
    w.part = "lolly"
    N = 46
    for k in range(N):
        t = math.sqrt((k + 1.2) / N)
        f = 3.1 * math.tau * t
        o = a * math.cos(f) + up * math.sin(f)
        g = W.unit(np.cross(n, o) * 3.1 * math.tau * t + o)
        long = r * t * 3.1 * math.tau * 0.5 / math.sqrt(N * (k + 1.2)) * 0.98 + 4
        w.plate(c + o * r * t, n, g, (r * 0.27, 26, max(16, long)), ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[i % 3][(k // 3) % 2])
    w.part = "stick"
    w.rod([c - up * (r + 14), c - up * (r + 250)], 19, 19, 48, W.BLUE if i % 2 else GOLD, normal=n, fill=0.95)


def whistle(w, c, g, u, tone):
    """There will be eleven of these going, for the rest of the day."""
    s = np.cross(g, u)
    w.part = "whistle"
    for z in (-1, 0, 1):
        w.ring(c + s * z * 34, s, 58, 32, 13, 13, tone, fill=0.95)
    for z in (-1, 1):
        for r in (40, 14):
            w.ring(c + s * z * 50, s, r, 25, 11, max(6, int(r / 4)), GOLD, face="axis", fill=0.95)
    for y in (24, 58):
        for z in (-1, 0, 1):
            w.rod([c + g * 52 + u * y + s * z * 33, c + g * 196 + u * y + s * z * 33], 31, 13, 46, tone, normal=u, fill=0.95)
    ball_of(w, c, 19, u, RUBY if tone != RUBY else JADE, 15, 9)
    w.ring(c - g * 74 + u * 20, s, 18, 11, 11, 9, GOLD, fill=0.95)


def ringlet(w, c, n, u):
    """With a real jewel, it says."""
    w.part = "ring"
    w.ring(c, n, 70, 30, 17, 20, GOLD, fill=0.95)
    q = c + u * 88
    turned(w, q - u * 10, u, [(0, 22), (30, 46), (56, 46), (78, 24)], lambda t, g: JADE, course=26, pane=27, thick=12)


def confetti(w):
    w.part = "confetti"
    for i, d in enumerate(W.fibonacci(230)):
        d = np.asarray(d, float)
        r = 600 + 430 * ((i * 61) % 97) / 97
        if angle(d, HOLE) > 0.15:
            w.plate(d * r, W.unit(np.array([math.sin(1.7 * i), math.cos(2.9 * i), math.sin(0.7 * i + 2)])), W.unit(np.cross(d, np.array([math.cos(i), math.sin(2 * i), 0.3]))), (24, 8, 24), (RUBY, JADE, GOLD)[i % 3])


def stick(w):
    """It came in, and it got as far as this."""
    w.part = "bat"
    g = W.unit(-HOLE * 0.86 + _hs * 0.42 - _hu * 0.28)
    tip = HOLE * 1130 + g * 540
    pts = W.resample(np.array([HOLE * 1130 - g * 6, tip], float), 45)
    for k in range(len(pts) - 1):
        t = k / (len(pts) - 1)
        w.ring((pts[k] + pts[k + 1]) / 2, g, 40 + 16 * t, 41, 14, 12, RUBY if k % 2 else GOLD, fill=0.95)
    for r in (40, 14):
        w.ring(tip, g, r, 28, 14, max(6, int(r / 4)), RUBY, face="axis", fill=0.95)
    for k in range(9):                                         # and stars, naturally
        o = W.unit(np.cross(g, _hu) * math.cos(0.7 * k) + np.cross(g, np.cross(g, _hu)) * math.sin(0.7 * k) + g * 0.5)
        w.rod([tip + g * 24 + o * 90, tip + g * 24 + o * 172], 26, 13, 42, GOLD if k % 2 else JADE, normal=g, taper=lambda t: 1 - 0.7 * t, fill=0.95)


THINGS = []
for _k in range(60):
    _d = at(1.05 - 2.0 * ((_k * 13) % 29) / 29, 2.39996 * _k + 1.7)
    _p = _d * (690 + 62 * (_k % 4))
    if len(THINGS) < 17 and angle(_d, HOLE) > 0.66 and all(np.linalg.norm(_p - q) > 365 for q in THINGS):
        THINGS.append(_p)
HEAP = choose(20, 0.30, lambda d: True, 1300)


def crack(d):
    """How near the edge of the hole this is: jagged, and wider than the stick."""
    z = float(d @ HOLE)
    if z < 0.4:
        return 9.0
    x, y = float(d @ _hs) / z, float(d @ _hu) / z
    f = math.atan2(y, x)
    return math.hypot(x, y) / (0.30 + 0.11 * abs(((f * 9 / math.tau) % 1) * 2 - 1) + 0.05 * math.sin(3 * f))


def cut(d, more=0.0):
    return crack(d) < 1.0 + more * 3


def build(w):
    stick(w)
    for i, p in enumerate(THINGS):
        away = W.unit(p - HOLE * 900)
        side = W.unit(np.cross(away, W.unit(p) + away * 0.3))
        up = np.cross(side, away)
        k = i % 5
        if k in (0, 3):
            sweet(w, p, W.unit(side + away * math.sin(2.0 * i) + up * math.cos(i)), 86, (JADE, RUBY, GOLD)[i % 3], (GOLD, JADE, RUBY)[i % 3])
        elif k == 1:
            lolly(w, p, W.unit(up + side * math.sin(1.4 * i)), W.unit(np.cross(W.unit(up + side * math.sin(1.4 * i)), W.unit(p))), 128, i)
        elif k == 2:
            whistle(w, p, W.unit(side + up * 0.4), W.unit(up - side * 0.4), (JADE, RUBY)[i % 2])
        else:
            ringlet(w, p, side, up)
    for i, d in enumerate(HEAP):                               # and most of it still at the bottom
        g = line(d, 1.9 * i)
        if i % 4 == 3:
            w.part = "marble"
            ball_of(w, d * (FLOOR + 50), 48, g, (RUBY, JADE)[i % 2], 26, 11)
        else:
            sweet(w, d * (FLOOR + 50), g, 48, (RUBY, JADE, GOLD)[i % 3], (JADE, GOLD, RUBY)[i % 3])
    confetti(w)
    rows = 33                                                  # tissue, cut into fringe, and every row hung over the last
    for r in range(rows):
        la = 1.50 - 3.0 * (r + 0.5) / rows
        n = max(5, int(round(math.tau * math.cos(la) * WALL / 78)))
        tone = {2: RUBY, 7: GOLD, 12: JADE}.get(r % 15, W.BLUE)
        w.part = "fringe" if tone == W.BLUE else "stripe"
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (r % 2)) / n)
            if cut(d):
                continue
            north = W.unit(AXIS - d * float(AXIS @ d))
            curl = 0.42 + 0.20 * math.sin(2.4 * b + r) + (0.5 if crack(d) < 1.35 else 0)
            down = W.unit(-north - d * curl)
            w.plate(d * (WALL - 12), W.unit(np.cross(np.cross(AXIS, d), down)), down, (math.tau * math.cos(la) * WALL / n * 0.86, 9, 3.0 / rows * WALL * 1.16), tone)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.24, HEAP)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.2)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "wrapper", "lolly", "bat", "ring")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(-0.20, 1.55) * 930, at(0.12, 0.35) * 700, AXIS, 104),
    "stick": eye(at(0.30, 1.12) * 780, HOLE * 860, AXIS, 92),
    "things": eye(at(0.10, 3.75) * 900, at(0.02, 2.65) * 720, AXIS, 100),
    "heap": eye(at(-0.10, 4.6) * 860, at(-0.35, 5.3) * 520, AXIS, 92),
    "wall": eye(at(0.30, 2.0) * 760, at(0.10, 2.75) * 1100, AXIS, 92),
    "out": eye(at(-0.12, 0.05) * 560, HOLE * 1100, AXIS, 92),
}
PARTS = {"membrane": "PaperChains", "nucleus": "Scaffold", "cytoplasm": ("Confetti", "clumps"), "sky": "Coal"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hornet", "element": "Mass", "count": 4},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Ant", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
