"""A soft play centre, with a party in it, at the end."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "shoesoff"
SEED = 601
NAME = "Shoes Off"
DESCRIPTION = "A soft play centre, at the end of somebody's party. There are tubes and nets and rollers and a slide that goes round twice, and at the bottom are nine thousand balls and one sock. All the others have had their cake and been taken home. There is one more in here somewhere. He was told five minutes, a quarter of an hour ago, and he can see everybody's shoes from where he is, and is not coming out."
ORIGIN = {
    "maker": "bolted together out of padded poles by a man who had no children and then had three",
    "today": "a cave in a cell was made by water or by hunger; this one was made for going round and round in",
    "needs": "soft walls, that push a pilot gently back into the middle when they have got it wrong",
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


DOOR = at(-0.02, 5.55)


def tube(w, pts, r, tones, holes=(), step=74):
    """Rings of padding, big enough to fly down, with a window here and there."""
    pts = W.resample(np.array(pts, float), step)
    w.part = "tube"
    for k in range(len(pts) - 1):
        g = W.unit(pts[k + 1] - pts[k])
        if k in holes:
            continue
        w.ring((pts[k] + pts[k + 1]) / 2, g, r, step * 0.82, 20, int(r / 5.4), tones[(k // 2) % len(tones)], fill=0.94)
    w.part = "collar"
    for q, g in ((pts[0], pts[1] - pts[0]), (pts[-1], pts[-1] - pts[-2])):
        w.ring(q, W.unit(g), r + 22, 32, 34, int(r / 5), GOLD, fill=0.95)


def slide(w):
    """Twice round. The queue for it is over there."""
    w.part = "slide"
    c, turns = at(0.0, 2.1) * 700, 2.0
    n = 44
    for k in range(n):
        t = (k + 0.5) / n
        f = math.tau * turns * t + 0.6
        o = _x * math.cos(f) + _y * math.sin(f)
        g = np.cross(AXIS, o) * math.tau * turns * 168 - AXIS * 900
        long = np.linalg.norm(g) / n
        g = W.unit(g)
        q = c + o * 168 + AXIS * (470 - 900 * t)
        up = np.cross(g, o)
        up = up if float(up @ AXIS) > 0 else -up
        for z in (-1, 0, 1):
            w.plate(q + o * z * 60 + up * abs(z) * 24, W.unit(up - o * z * 0.75), g, (58, 14, long * 0.94), RUBY)
        if k % 2 == 0:
            w.rod([q + o * 92 + up * 58 - g * long, q + o * 92 + up * 58 + g * long * 0.8], 26, 26, long * 0.95, GOLD, normal=o, fill=0.95)
    w.part = "pole"
    w.rod([c - AXIS * 480, c + AXIS * 520], 46, 46, 60, JADE, normal=_x, fill=0.95)


def roller(w, lo, y, i):
    """Two of these, turning, and a person goes between them flat."""
    d = at(0, lo)
    s = W.unit(np.cross(AXIS, d))
    w.part = "roller"
    for e in (-1, 1):
        c = d * 770 + AXIS * (y + e * 96)
        for k in range(5):
            w.ring(c + s * (k - 2) * 66, s, 62, 60, 18, 12, (RUBY, GOLD)[k % 2] if e > 0 else (GOLD, RUBY)[k % 2], fill=0.94)
        w.rod([c - s * 200, c - s * 172], 26, 26, 28, JADE, normal=d, fill=0.95)
        w.rod([c + s * 172, c + s * 200], 26, 26, 28, JADE, normal=d, fill=0.95)
    for e in (-1, 1):
        w.rod([d * 770 + s * e * 214 + AXIS * (y - 190), d * 770 + s * e * 214 + AXIS * (y + 190)], 38, 38, 52, JADE, normal=d, fill=0.95)


def net(w, lo0, lo1, r0, r1, y0, y1):
    """For climbing, or for lying in and shouting."""
    w.part = "net"
    N = 9
    p = lambda u, v: at(0, lo0 + (lo1 - lo0) * u) * (r0 + (r1 - r0) * v) + AXIS * (y0 + (y1 - y0) * v - 70 * math.sin(math.pi * u))
    for k in range(N + 1):
        for j in range(N):
            a, b = p(j / N, k / N), p((j + 1) / N, k / N)
            w.rod([a, b], 13, 13, 200, GOLD, normal=AXIS, fill=0.88)
            a, b = p(k / N, j / N), p(k / N, (j + 1) / N)
            w.rod([a, b], 13, 13, 200, JADE, normal=AXIS, fill=0.88)


def bag(w, d, i):
    """Hung in a doorway, to be run at."""
    w.part = "bag"
    c = d * 800
    turned(w, c - AXIS * 150, AXIS, [(0, 40), (24, 62), (270, 62), (300, 34)], lambda t, g: (RUBY, GOLD, JADE)[int(t * 4.99 + i) % 3], course=54, pane=38, thick=13)
    w.rod([c + AXIS * 154, c + AXIS * 330], 13, 13, 40, GOLD, normal=d, fill=0.92)


def boy(w, c, d, f):
    """Not coming out."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: c + f * x + d * y + s * z
    w.part = "boy"
    turned(w, p(0, 0), d, [(0, 50), (84, 44), (96, 24)], lambda t, g: RUBY if int(t * 6) % 2 else JADE, course=17, pane=28, thick=11)
    h = p(8, 146)
    ball_of(w, h, 50, d, GOLD, 25, 11)
    for k in range(9):                                         # hair, that nobody has done anything about
        o = W.unit(d * 0.8 + line(d, 0.7 * k) * (0.35 + 0.1 * (k % 3)))
        w.rod([h + o * 50, h + o * 82], 22, 12, 32, RUBY, normal=f, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    for e in (-1, 1):
        o = W.unit(f + s * e * 0.38 + d * 0.1)
        w.ring(h + o * 54, o, 7, 10, 10, 6, JADE, fill=0.95)
        limb(w, [p(0, 74, e * 46), p(44, 30, e * 76), p(84, 26, e * 44)], 14, GOLD, 25)
        limb(w, [p(20, 6, e * 30), p(96, 32, e * 40), p(120, -44, e * 40)], 18, JADE, 28)
    ball_of(w, p(130, -72, 40), 24, f, GOLD, 18, 9)
    ball_of(w, p(130, -72, -40), 24, f, RUBY, 18, 9)              # one sock on


def shoes(w):
    """In a row, where they can be seen."""
    w.part = "shoe"
    m = at(-0.52, 5.2)
    a = line(m, 1.4)
    f = np.cross(m, a)
    for k in range(4):
        for e in (-1, 1):
            c = m * (FLOOR + 32) + a * ((k - 1.5) * 134 + e * 29)
            tone = (JADE, RUBY, GOLD, JADE)[k]
            w.rod([c - f * 50, c + f * 14, c + f * 62], 46, 40, 40, tone, normal=m, fill=0.95)
            w.ring(c - f * 28 + m * 34, m, 20, 25, 11, 8, tone, fill=0.95)


SLIDE = at(-0.42, 2.1)
POOL = choose(46, 0.225, lambda d: True, 2100)


def cut(d, more=0.0):
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    z = float(d @ DOOR)
    return z > 0.5 and abs(float(d @ np.cross(up, DOOR))) / z < 0.27 + more and -0.36 - more < float(d @ up) / z < 0.44 + more


def build(w):
    slide(w)
    a = [at(0.66, 3.3) * 850, at(0.52, 3.75) * 900, at(0.18, 4.05) * 880, at(-0.12, 4.3) * 850, at(-0.32, 4.75) * 840, at(-0.30, 5.15) * 860]
    tube(w, a, 108, (JADE, RUBY), holes=(5, 6))
    b = [at(0.80, 1.75) * 900, at(0.92, 1.0) * 880, at(0.80, 0.35) * 880, at(0.52, -0.05) * 880, at(0.25, -0.2) * 870]
    tube(w, b, 108, (JADE, GOLD), holes=(4, 9))
    roller(w, 0.85, -40, 0)
    roller(w, 3.15, -230, 1)
    net(w, 4.35, 5.35, 600, 1000, 330, 560)
    for i, d in enumerate((at(0.0, 0.42), at(-0.12, 1.32), at(0.05, 2.72), at(0.05, 5.05))):
        bag(w, d, i)
    boy(w, at(0.98, 3.0) * 850, W.unit(at(0.98, 3.0) * 0.5 + AXIS * 0.5), W.unit(np.cross(AXIS, at(0.98, 3.0)) * 0.6 - at(0.98, 3.0) + AXIS * 0.6))
    shoes(w)
    for i, d in enumerate(POOL):                               # the pool of balls, all over the floor
        if rest(d, 0.40, [at(-0.52, 5.2)]) and rest(d, 0.16, [SLIDE]):
            w.part = "ball"
            ball_of(w, d * (FLOOR + 40 + 15 * (i % 4)), 38, d, (RUBY, JADE, GOLD, W.BLUE)[(i * 3) % 4], 27, 10)
    w.part = "frame"
    up = W.unit(AXIS - DOOR * float(AXIS @ DOOR))
    s = np.cross(up, DOOR)
    ed = [(-0.31, -0.36), (-0.31, 0.48), (0.31, 0.48), (0.31, -0.36)]
    for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
        w.rod([W.unit(DOOR + s * (x0 + (x1 - x0) * t) + up * (y0 + (y1 - y0) * t)) * (WALL - 24) for t in np.linspace(0.03, 0.97, 13)], 60, 52, 60, RUBY, normal=DOOR, fill=0.95)
    w.part = "pad"                                             # buttoned padding, with the frame of it showing between
    for k in range(12):
        lo = math.tau * k / 12
        if not any(cut(at(x, lo), 0.1) for x in np.linspace(-0.4, 0.5, 9)):
            w.rod([at(x, lo) * 1084 for x in np.linspace(-1.25, 1.25, 38)], 40, 40, 64, JADE if k % 2 else RUBY, normal=lambda q: q, fill=0.92)
    rows = 25
    for r in range(rows):
        la = -math.pi / 2 + math.pi * (r + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 142)))
        for b_ in range(n):
            d = at(la, math.tau * (b_ + 0.5 * (r % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 22), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.90, 22, math.tau * math.cos(la) * WALL / n * 0.91), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.15, POOL) and rest(d, 0.40, [at(-0.52, 5.2)])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "boy", "net", "shoe")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(at(0.45, 1.30) * 780, at(0.10, 2.55) * 720, AXIS, 106),
    "slide": eye(at(0.32, 1.42) * 960, at(0.02, 2.1) * 720, AXIS, 92),
    "tube": eye(at(0.70, 3.15) * 815, at(0.52, 3.75) * 900, AXIS, 96),
    "boy": eye(at(0.98, 3.0) * 850 + W.unit(np.cross(AXIS, at(0.98, 3.0)) * 0.6 - at(0.98, 3.0) + AXIS * 0.6) * 330 + np.cross(AXIS, at(0.98, 3.0)) * 120, at(0.98, 3.0) * 850 + AXIS * 60, AXIS, 84),
    "net": eye(at(0.12, 4.3) * 640, at(0.45, 4.95) * 900, AXIS, 98),
    "shoes": eye(at(-0.12, 5.6) * 800, at(-0.52, 5.2) * 480, AXIS, 88),
}
PARTS = {"nucleus": "Puppetshow", "cytoplasm": ("Bathtime", "clumps"), "sky": "River"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hopper", "element": "Mass", "count": 4},
    {"species": "Grasshopper", "element": "Time", "count": 4},
    {"species": "Kangaroo", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
