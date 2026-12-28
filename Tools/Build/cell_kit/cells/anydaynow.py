"""The inside of a dragon's egg, very near the end."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line

KEY = "anydaynow"
SEED = 449
NAME = "Any Day Now"
DESCRIPTION = "The inside of a dragon's egg, very near the end. It has grown until there is nowhere left to grow, once round the core and a bit over, and it has started on the shell. You came in by the crack it made this morning. It is asleep again now. One eye is not quite shut."
ORIGIN = {
    "maker": "laid somewhere hot, a very long time ago, and kept warm by nobody since",
    "today": "a creature here is born whole and its own size; this one had to fold itself up",
    "needs": "a giant that a cell can hatch, once, and that leaves the shell behind it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.12, 0.97, 0.21]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


TURN = 7.35                                                     # how far round it goes, tail to nose, in radians


def spine(t):
    """The line of its back bone: from the tail, low down, to the back of the head."""
    lon = 0.4 + TURN * t
    la = -0.72 + 1.36 * t + 0.10 * math.sin(5 * t)
    return at(la, lon) * (560 + 100 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 + 75 * t * t)


def girth(t):
    return 14 + 112 * math.sin(math.pi * min(1.0, (t / 0.62)) / 2) ** 1.5 if t < 0.62 else 126 - 42 * math.sin(math.pi * min(1, (t - 0.62) / 0.26) / 2) ** 1.4


def axes(t):
    go = W.unit(spine(min(1, t + 0.004)) - spine(max(0, t - 0.004)))
    c = spine(t)
    out = W.unit(c - go * float(c @ go))
    return c, go, out, np.cross(go, out)


def dragon(w):
    ts = np.linspace(0, 1, 2400)
    P = np.array([spine(t) for t in ts])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(L[-1] / 47)
    for k in range(n):                                         # hide above, plates below
        t = float(np.interp((k + 0.5) / n * L[-1], L, ts))
        c, go, out, s = axes(t)
        R = girth(t)
        m = max(5, int(round(math.tau * R / 50)))
        for b in range(m):
            f = math.tau * (b + 0.5 * (k % 2)) / m
            o = out * math.cos(f) + s * math.sin(f)
            belly = math.cos(f) < -0.45
            if not belly and R > 90 and (k * 5 + b * 3) % 23 == 0:
                continue
            w.part = "belly" if belly else "hide"
            w.plate(c + o * R, W.unit(o - go * (0.0 if belly else 0.16)), go, (math.tau * R / m * 0.92, 13, 45), RUBY if belly else JADE)
        if k % 2 == 0 and 0.05 < t < 0.97:                     # the row of spines
            w.part = "spine"
            h = 26 + 0.44 * R
            w.rod([c + out * (R + 8), c + out * (R + 8 + h) - go * h * 0.7], 0.32 * h + 9, 13, 30, GOLD, normal=s, taper=lambda x: 1 - 0.75 * x, fill=0.96)
    w.part = "tail"
    c, go, out, s = axes(0.0)
    for e in (-1, 1):
        w.rod([c - go * 8, c - go * 60 + s * e * 46, c - go * 128 + s * e * 6], 30, 12, 34, GOLD, normal=out, fill=0.95)


def leg(w, t, e, fore):
    """A leg folded up out of the way, with its claws round nothing."""
    c, go, out, s = axes(t)
    R = girth(t)
    a = c + s * e * R * 0.86 - out * R * 0.30
    k = a + s * e * 58 + go * (70 if fore else -40) - out * 30
    f = k + go * (-20 if fore else 128) - out * 36 + s * e * 22
    w.part = "leg"
    w.rod([a, k], 64, 58, 40, JADE, normal=s, taper=lambda x: 1 - 0.25 * x, fill=0.95)
    w.rod([k, f], 46, 42, 38, JADE, normal=s, taper=lambda x: 1 - 0.25 * x, fill=0.95)
    w.part = "claw"
    for j in (-1, 0, 1):
        q = f + s * j * 24
        w.rod([q, q + go * 34 - out * 4, q + go * 56 - out * 24], 17, 15, 24, GOLD, normal=s, taper=lambda x: 1 - 0.6 * x, fill=0.95)


def wing(w, t, e):
    """A wing, still crumpled. It has never been opened."""
    c, go, out, s = axes(t)
    R = girth(t)
    root = c + s * e * R * 0.62 + out * R * 0.80
    lift = W.unit(out + s * e * 0.62)
    elbow = root + lift * 215 + go * 110
    tips = [elbow - go * (190 + 120 * j) + lift * (70 - 74 * j) + s * e * (70 + 34 * j) for j in range(4)]
    w.part = "wing bone"
    w.rod([root, elbow], 34, 30, 42, JADE, normal=s, fill=0.95)
    for q in tips:
        w.rod([elbow, (elbow + q) / 2 + lift * 26, q], 19, 17, 42, JADE, normal=s, taper=lambda x: 1 - 0.4 * x, fill=0.95)
    w.part = "wing"
    fan = tips + [root - go * 150]
    for p, q in zip(fan, fan[1:]):
        for x in np.linspace(0.26, 0.94, 8):
            y, z = elbow + (p - elbow) * x + lift * 26 * 4 * x * (1 - x), elbow + (q - elbow) * x + lift * 26 * 4 * x * (1 - x)
            m = max(1, int(round(np.linalg.norm(z - y) / 52)))
            for j in range(m):
                v = y + (z - y) * (j + 0.5) / m
                w.plate(v, W.unit(np.cross(z - y, v - elbow)), W.unit(z - y), (np.linalg.norm(p - elbow) * 0.082, 8, np.linalg.norm(z - y) / m * 0.74), RUBY)


def grow(w, start, foot, S):
    """Everything laid since `start`, made S times larger about its foot."""
    for k in range(start, len(w.c)):
        w.c[k] = foot + (w.c[k] - foot) * S
        w.s[k] = np.asarray(w.s[k], float) * S


def head(w):
    """It has its chin on its own back. One eye is not quite shut."""
    c0, go, out, s = axes(1.0)
    go = W.unit(go - out * 0.10)
    out = W.unit(out - go * float(out @ go))
    s = np.cross(go, out)
    c = c0 + go * 70
    start = len(w.c)
    p = lambda x, y, z=0.0: c + go * x + out * y + s * z
    w.part = "head"
    shape = [(-70, 66, 66), (-20, 84, 96), (50, 80, 100), (120, 58, 78), (190, 46, 60), (262, 44, 58), (300, 30, 40)]
    xs = np.arange(-60, 300, 42)
    look = [p(36, 46, 82 * e) for e in (-1, 1)]
    for a, x in enumerate(xs):
        h, b = (float(np.interp(x, [q[0] for q in shape], [q[j] for q in shape])) for j in (1, 2))
        m = max(6, int(round(math.pi * (h + b) / 46)))
        for k in range(m):
            f = math.tau * (k + 0.5 * (a % 2)) / m
            q = p(x, h * math.cos(f), b * math.sin(f))
            if min(np.linalg.norm(q - e) for e in look) < 42 or abs(math.cos(f) + 0.30) < 0.17 and x > 60:
                continue
            w.plate(q, W.unit(out * math.cos(f) / h + s * math.sin(f) / b), go, (math.pi * (h + b) / m * 0.92, 13, 39), RUBY if math.cos(f) < -0.3 else JADE)
    w.part = "eye"
    for e, q in zip((-1, 1), look):
        n = W.unit(s * e + out * 0.45 + go * 0.12)
        u = W.unit(go - n * float(go @ n))
        v = np.cross(n, u)
        if e > 0:                                              # shut
            w.rod([q + n * 12 + u * 38 * math.cos(x) - v * 15 * math.sin(x) for x in np.linspace(0, math.pi, 8)], 16, 13, 18, RUBY, normal=n, fill=0.95)
        else:                                                  # not quite shut
            w.ring(q + n * 9, n, 33, 18, 14, 12, GOLD, fill=0.95)
            w.rod([q + n * 12 - v * 22, q + n * 12 + v * 22], 13, 12, 22, RUBY, normal=n, fill=0.95)
    w.part = "horn"
    for e in (-1, 1):
        w.rod([p(-30, 76, 52 * e), p(-96, 126, 74 * e), p(-176, 146, 84 * e), p(-246, 126, 78 * e)], 36, 33, 40, GOLD, normal=s, taper=lambda x: 1 - 0.75 * x, fill=0.95)
        for k in range(3):
            w.rod([p(-34, 20 - 40 * k, 92 * e), p(-90 + 8 * k, 26 - 52 * k, 138 * e)], 22, 12, 32, RUBY, normal=go, taper=lambda x: 1 - 0.6 * x, fill=0.95)
        w.ring(p(286, 34, 24 * e), W.unit(go + out * 0.7), 14, 13, 11, 8, RUBY, fill=0.94)
        for k in range(4):                                     # teeth that do not fit inside
            w.add(p(108 + 46 * k, -14, (70 - 7 * k) * e), W.frame(out, s), (13, 13, 32), GOLD)
    w.part = "egg tooth"
    w.rod([p(300, 30), p(326, 66)], 24, 20, 24, GOLD, normal=s, taper=lambda x: 1 - 0.6 * x)
    w.part = "smoke"                                           # it breathes out in rings
    for k in range(4):
        w.ring(p(366 + 56 * k, 34 - 13 * k * k), W.unit(go - out * 0.20 * k), 30 + 15 * k, 13, 11, 10 + 3 * k, RUBY, fill=0.90)
    grow(w, start, c0, 1.42)


def cracks():
    """Three jagged cracks that meet where it has been pecking."""
    out = []
    hub = at(0.52, 5.0)
    for f, n, seed in ((0.4, 17, 1), (2.5, 13, 2), (4.6, 15, 3)):
        p, run = hub, [hub]
        for k in range(n):
            g = f + 0.62 * (-1) ** k + 0.25 * math.sin(k * 1.7 + seed)
            p = W.unit(p + 0.088 * line(p, g))
            run.append(p)
        out.append(run)
    return hub, out


HUB, CRACKS = cracks()
_c = [(W.unit(a * (1 - x) + b * x), k + x) for run in CRACKS for k, (a, b) in enumerate(zip(run, run[1:])) for x in (0, 0.33, 0.67)]
_cp = np.array([p for p, _ in _c])
_cw = np.array([max(0.022, 0.105 - 0.0062 * k) for _, k in _c])


def cut(d, more=0.0):
    return bool((np.arccos(np.clip(_cp @ d, -1, 1)) < _cw + more).any()) or angle(d, HUB) < 0.19 + more


def build(w):
    dragon(w)
    head(w)
    for t, fore in ((0.44, False), (0.70, True)):
        for e in (-1, 1):
            leg(w, t, e, fore)
    for e in (-1, 1):
        wing(w, 0.60, e)
    w.part = "edge"                                            # the broken edge of the shell, and it is thick
    seen = []
    for d in W.fibonacci(5200):
        gap = float((np.arccos(np.clip(_cp @ d, -1, 1)) - _cw).min())
        gap = min(gap, angle(d, HUB) - 0.19)
        if 0.012 < gap < 0.05 and all(angle(d, x) > 0.042 for x in seen):
            seen.append(d)
            near = _cp[int((np.arccos(np.clip(_cp @ d, -1, 1))).argmin())]
            w.plate(d * (WALL - 10), d, W.unit(np.cross(d, near - d) + 1e-6), (30, 44, 42), GOLD)
    w.part = "chip"
    for i, d in enumerate(x for x in W.fibonacci(420) if angle(x, HUB) < 0.62):
        r = 860 + 57 * (i % 4)
        w.plate(d * r, W.unit(d + 0.7 * line(d, 2.1 * i)), line(d, i), (52, 13, 44), RUBY)
    w.part = "spot"
    for i, d in enumerate(choose(24, 0.40, lambda d: not cut(d, 0.17), 1700)):
        R = 44 + 22 * (i % 3)
        w.ring(d * (WALL - 13), d, R, 26, 13, max(8, int(R / 5)), RUBY, face="axis", fill=0.94)
    w.part = "shell"
    rows = 24
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 146)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if cut(d, 0.10):
                continue
            w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.95, 14, math.tau * math.cos(la) * WALL / n * 0.97), W.BLUE)
    for d in W.fibonacci(3000):                                # smaller pieces near the cracks
        if cut(d, 0.10) and not cut(d, 0.052):
            w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (60, 14, 60), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, W.unit(spine(t))) for t in np.linspace(0, 1, 60)) > 0.26]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "eye", "egg tooth", "horn")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_h, _go, _out, _s = axes(1.0)
SHOTS = {
    "whole": eye(_h + _go * 760 - _s * 330 + _out * 90, _h - _out * 60 + _go * 60, _out, 92),
    "head": eye(_h + _go * 420 - _s * 400 + _out * 110, _h + _go * 170, _out, 88),
    "back": eye(spine(0.52) * 1.42 + axes(0.52)[1] * 330, spine(0.62), W.unit(spine(0.55)), 92),
    "crack": front(HUB, 2.0, 560, 420, 960, 0),
    "wing": eye(spine(0.60) * 1.10 + axes(0.60)[3] * 420, spine(0.58) * 1.10, W.unit(spine(0.6)), 88),
    "tail": eye(spine(0.06) * 1.45 - axes(0.06)[1] * 260, spine(0.12), W.unit(spine(0.1)), 88),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Fryup", "clumps"), "sky": "Stalagmites"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Siskin", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Lacewing", "element": "Space", "count": 4},
    {"species": "Kestrel", "element": "Mass", "count": 3},
]
HIVES = []
