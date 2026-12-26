"""The inside of a car wash, with the car in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "windowsup"
SEED = 523
NAME = "Windows Up"
DESCRIPTION = "The inside of a car wash, with the car in it. There is a sign at the way in with three things on it that you have to do. They did two. The big brushes are coming round now, the ones that you can lean a hand on the glass and feel, and in the back somebody small has just said, in a very calm voice, that theirs is still down."
ORIGIN = {
    "maker": "built beside a ring road and loved, for no reason they can explain, by everyone under eight",
    "today": "a plant bends when it is flown through; these are plants that turn round and come to you",
    "needs": "soft things: a thicket that gives way to a pilot and closes again behind them",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.07]))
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


IN, OUT = at(-0.05, 0.0), at(-0.05, math.pi)
CAR = at(0.10, math.pi / 2)


def brush(w, d, i):
    """A brush as tall as the room. The bristles are in stripes that wind up it."""
    w.part = "brush core"
    for r in np.arange(FLOOR + 40, 1080, 96):
        w.ring(d * r, d, 52, 60, 14, 9, GOLD, fill=0.94)
    w.part = "bristle"
    n = 25
    for k in range(n):
        r = FLOOR + 34 + (1070 - FLOOR - 34) * (k + 0.5) / n
        for j in range(11):
            f = math.tau * j / 11 + 0.23 * k + i
            o = line(d, f)
            tip = W.unit(o + np.cross(d, o) * 0.55)
            w.rod([d * r + o * 74, d * r + o * 74 + tip * (74 + 12 * ((k + j) % 3))], 22, 9, 40, (JADE, RUBY)[((j * 2 + i) // 4) % 2], normal=d, taper=lambda t: 1 - 0.3 * t, fill=0.94)


def curtain(w, lo, i):
    """Strips of wet cloth on a rail, dragged over everything. They part."""
    w.part = "rail"
    w.rod([at(x, lo) * 1078 for x in np.linspace(-0.75, 0.95, 32)], 30, 26, 58, GOLD, normal=lambda q: q, fill=0.94)
    w.part = "cloth"
    side = W.unit(np.cross(AXIS, at(0, lo)))
    for k, la in enumerate(np.linspace(-0.68, 0.88, 13)):
        d = at(la, lo)
        long = 420 + 50 * math.sin(2.3 * k + i)
        pts = [d * (1050 - long * t) + side * (54 * math.sin(3.6 * t + 0.8 * k + i) * t) for t in np.linspace(0, 1, 11)]
        w.rod(pts, 66, 10, 44, RUBY if k % 2 else JADE, normal=side, fill=0.93)


def car(w, d):
    """The car. The aerial is up as well."""
    go = W.unit(np.cross(AXIS, d))
    s = np.cross(d, go)
    p = lambda x, y, z=0.0: d * (FLOOR + 14 + y) + go * x + s * z
    line_ = [(-236, 48), (-240, 108), (-158, 126), (-112, 208), (52, 212), (112, 134), (222, 112), (240, 48)]
    half = 98
    w.part = "car"
    for (x0, y0), (x1, y1) in zip(line_, line_[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        glass = (x0, x1) in ((-158, -112), (52, 112))
        n = max(1, int(round(L / 46)))
        a = W.unit(go * (x1 - x0) + d * (y1 - y0))
        for k in range(n):
            t = (k + 0.5) / n
            for z in range(4):
                if glass and z in (1, 2):
                    continue
                w.plate(p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (z - 1.5) * 47), W.unit(np.cross(s, a)), a, (43, 14, L / n * 0.93), JADE)
    for e in (-1, 1):
        for x in range(-4, 5):
            if abs(abs(x * 52) - 146) > 30:
                for y in (62, 100):
                    w.plate(p(x * 51, y, e * half), s, go, (34, 13, 47), JADE)
        w.part = "door"
        for x in (-104, -30, 46):
            w.rod([p(x, 124, e * half), p(x + (20 if x < -60 else -6 if x < 0 else -10), 204, e * (half - 4))], 17, 13, 38, GOLD, normal=s, fill=0.94)
        w.part = "tyre"
        for x in (-146, 146):
            w.ring(p(x, 34, e * (half + 4)), s, 45, 36, 21, 13, RUBY, fill=0.95)
            w.ring(p(x, 34, e * (half + 6)), s, 17, 26, 13, 7, GOLD, fill=0.95)
        w.part = "lamp"
        w.ring(p(240, 88, e * 62), go, 20, 16, 13, 9, GOLD, fill=0.95)
        w.rod([p(-250, 84, e * 82), p(-250, 84, e * 40)], 24, 13, 40, RUBY, normal=go, fill=0.95)
        w.part = "car"
    w.part = "aerial"
    w.rod([p(-168, 134, 74), p(-196, 236, 80), p(-250, 316, 80)], 10, 10, 34, GOLD, normal=s, fill=0.93)
    ball_of(w, p(-258, 330, 80), 17, d, RUBY, 15, 8)
    w.part = "head"                                            # the one in the back
    h = p(-62, 160, 58)
    ball_of(w, h, 31, d, GOLD, 19, 9)
    for e in (-1, 1):
        w.ring(h + W.unit(s + go * 0.4 * e) * 32, W.unit(s + go * 0.4 * e), 8, 9, 8, 6, RUBY, fill=0.95)
    w.ring(h + s * 31 - d * 14, s, 7, 9, 8, 6, RUBY, fill=0.95)


def arch(w, lo, i):
    """A hoop of pipe with holes in it, for the soap."""
    w.part = "pipe"
    d0 = at(0.05, lo)
    pts = [at(x, lo) * 1000 for x in np.linspace(-1.0, 1.1, 44)]
    w.rod(pts, 30, 30, 48, GOLD, normal=lambda q: q, fill=0.94)
    w.part = "spray"
    side = W.unit(np.cross(AXIS, d0))
    for k, la in enumerate(np.linspace(-0.85, 0.95, 15)):
        d = at(la, lo)
        e = 1 if k % 2 else -1
        w.rod([d * 968, d * 800 + side * e * 74], 11, 11, 42, W.BLUE, normal=side, fill=0.86)
        w.ring(d * 978, d, 20, 20, 13, 7, RUBY, fill=0.95)


def suds(w, d, i):
    """Foam."""
    w.part = "foam"
    for k in range(7):
        q = W.unit(d + line(d, 2.4 * k + i) * (0.05 + 0.035 * k))
        r = 24 + 11 * ((k * 3 + i) % 4)
        ball_of(w, q * (FLOOR + r * 0.8), r, q, W.BLUE if k % 3 else JADE, 23, 8, skip=lambda o, q=q: float(o @ q) < -0.2)


def bucket(w, d):
    """For the bits that the machine misses, which is all of them."""
    a = line(d, 0.5)
    s = np.cross(d, a)
    w.part = "bucket"
    turned(w, d * (FLOOR + 6), d, [(0, 62), (150, 88)], lambda t, g: GOLD if t < 0.72 else RUBY, course=36, pane=42)
    w.ring(d * (FLOOR + 160), d, 90, 17, 18, 16, RUBY, fill=0.95)
    w.rod([d * (FLOOR + 156) + a * 92 * math.cos(x) + (d * 0.55 + s * 0.83) * 106 * math.sin(x) for x in np.linspace(0.05, math.pi - 0.05, 12)], 13, 13, 28, JADE, normal=s, fill=0.93)
    c = d * (FLOOR + 40) + a * 190
    w.part = "sponge"
    box(w, W.unit(c) * (FLOOR + 48), W.unit(a - d * 0.4), s, W.unit(d + a * 0.4), (150, 100, 70), GOLD)


def light(w, m):
    """Red. It means stop. It has gone green."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    c = m * (WALL - 60)
    w.part = "signal"
    for k, tone in enumerate((RUBY, GOLD, JADE)):
        q = c + up * (112 - 112 * k)
        w.ring(q, m, 46, 40, 24, 13, tone, fill=0.95)
        for r in ((30, 12) if k == 2 else ()):
            w.ring(q + m * 10, m, r, 17, 13, max(6, int(r / 3)), tone, face="axis", fill=0.95)
    for e in (-1, 1):
        w.rod([c + s * e * 76 - up * 180, c + s * e * 76 + up * 180], 24, 40, 50, GOLD, normal=m, fill=0.95)
        w.rod([c + up * e * 190 - s * 70, c + up * e * 190 + s * 70], 24, 40, 46, GOLD, normal=m, fill=0.95)


BRUSHES = [at(0.62, 0.95), at(-0.42, 0.72), at(0.62, 2.25), at(-0.45, 2.42), at(0.0, 3.95), at(0.72, 4.6), at(-0.72, 4.75)]
SIGN = at(0.42, 0.42)
BUCKET = at(-0.15, 5.4)
SUDS = choose(7, 0.42, lambda d: rest(d, 0.30, BRUSHES) and rest(d, 0.70, [CAR]) and rest(d, 0.60, [BUCKET]), 1300)


def door(d, m, more=0.0):
    up = W.unit(AXIS - m * float(AXIS @ m))
    z = float(d @ m)
    if z < 0.5:
        return False
    return abs(float(d @ np.cross(up, m))) / z < 0.36 + more and -0.32 - more < float(d @ up) / z < 0.36 + more


def cut(d, more=0.0):
    return door(d, IN, more) or door(d, OUT, more)


def build(w):
    car(w, CAR)
    for i, d in enumerate(BRUSHES):
        brush(w, d, i)
    for i, lo in enumerate((3.45, 5.05)):
        curtain(w, lo, i)
    arch(w, 5.75, 0)
    arch(w, 1.57, 1)
    for i, d in enumerate(SUDS):
        suds(w, d, i)
    bucket(w, BUCKET)
    light(w, SIGN)
    w.part = "frame"
    for m, tone in ((IN, RUBY), (OUT, JADE)):
        up = W.unit(AXIS - m * float(AXIS @ m))
        s = np.cross(up, m)
        ed = [(-0.41, -0.35), (-0.41, 0.41), (0.41, 0.41), (0.41, -0.35)]
        for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
            w.rod([W.unit(m + s * (x0 + (x1 - x0) * t) + up * (y0 + (y1 - y0) * t)) * (WALL - 24) for t in np.linspace(0.02, 0.98, 14)], 62, 50, 60, tone, normal=m, fill=0.95)
        for k in range(-3, 4):                                 # half a blind, rolled up
            w.rod([W.unit(m + s * k * 0.105 + up * y) * (WALL - 10) for y in (0.36, 0.21)], 98, 16, 80, GOLD if k % 2 else tone, normal=m, fill=0.93)
    w.part = "track"                                           # the rails that pull you through
    for e in (-1, 1):
        w.rod([at(-0.10 + e * 0.17, x) * (FLOOR + 14) for x in np.linspace(0, math.tau, 61)[:-1]], 22, 20, 44, GOLD, normal=lambda q: q, closed=True, fill=0.92)
    w.part = "tile"
    rows = 27
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 132)))
        for b in range(n):
            d = at(la, math.tau * b / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.24, BRUSHES) and rest(d, 0.66, [CAR]) and rest(d, 0.5, [BUCKET]) and rest(d, 0.2, SUDS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16) and rest(x, 0.24, BRUSHES) and rest(x, 0.3, [SIGN])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "aerial", "head", "lamp", "spray")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_go = W.unit(np.cross(AXIS, CAR))
_cs = np.cross(CAR, _go)
SHOTS = {
    "whole": eye(CAR * 820 - _go * 560 + _cs * 60, CAR * 560 + _go * 60, CAR, 100),
    "car": eye(CAR * 720 + _go * 330 + _cs * 400, CAR * 550, CAR, 86),
    "brush": eye(at(0.10, 2.35) * 900, BRUSHES[2] * 700, AXIS, 92),
    "inside": eye(BRUSHES[4] * 640 + W.unit(np.cross(AXIS, BRUSHES[4])) * 330 - AXIS * 120, BRUSHES[4] * 860, AXIS, 92),
    "cloth": eye(at(0.0, 3.05) * 760, at(0.12, 3.6) * 900, AXIS, 94),
    "out": eye(at(0.05, 2.62) * 700, OUT * 1100, AXIS, 96),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Drop", "clumps"), "sky": "River"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "BarnOwl", "element": "Mass", "count": 4},
    {"species": "Spore", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
