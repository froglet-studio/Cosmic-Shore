"""A larvacean: an animal the size of a grain of rice, at home in the house it has blown round itself out of its own slime.

The house is a pump and two nets. The tail beats, water comes in by two barred windows, goes through a pair of pleated wings so fine that nothing gets
by, and leaves by the back door. When the nets clog it climbs out, lets the house go, and blows up another. It does that all day long.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "sixhouses"
SEED = 1231
NAME = "Six Houses a Day"
DESCRIPTION = "Somebody the size of a grain of rice, at home. The core is most of them. The rest is tail, and round it is the house, which they made this morning by sweating and then blowing it up like a balloon. It has two windows with bars, and a pair of nets like wings. When the nets are full they will not clean them. They will leave by the back and make another. Come in with the water at a window, down between the two sheets of a wing, and out past the tail, and mind the last two houses."
ORIGIN = {
    "maker": "an animal that builds its shelter from its own skin and leaves it when it clogs",
    "today": "a dead colony's prisms stay and are eaten (FAUNA DEATH), and most of what is made here is one day somebody's supper",
    "needs": "builders: a creature that lays down a shell of its team's prisms round itself, leaves it, and starts again",
}
WING, OLD, BODY = W.TEAMS
UP = np.array([0, 1.0, 0])
X = np.array([1.0, 0, 0])                                                    # to one side
Z = np.array([0, 0, 1.0])                                                    # the way it faces
FRONT = W.unit([0.36, 0.86, 0.80])


def wing_at(m, a, v, layer):
    """A point of a net: m the side, a (0 to 1) out from the mouth and round the back, v (-1 to 1) down and up, two layers."""
    turn = math.radians(20 + 118 * a)
    lift = 0.10 + (0.24 + 0.52 * math.sin(math.pi * min(1, 0.10 + 0.80 * a)) ** 0.9) * v
    d = (Z * math.cos(turn) + X * m * math.sin(turn)) * math.cos(lift) + UP * math.sin(lift)
    r = 505 + 480 * a ** 0.72 + 17 * math.cos(v * 7 * math.pi) * min(1, 3 * a)
    r += (1 if layer else -1) * (24 + 50 * math.sin(math.pi * min(1, 1.05 * a)) * (1 - 0.75 * v * v))
    return d * r


def wings(w):
    """Two nets, each of two pleated sheets with room to fly between: ribs from the mouth outward, threads across them."""
    nv, na = 17, 29
    vs, As = np.linspace(-1, 1, nv), np.linspace(0.0, 1.0, na)
    for m in (-1, 1):
        for layer in (0, 1):
            for j, v in enumerate(vs):
                end = na - 1 - (0 if j % 2 else 1)                           # a scalloped hem
                for i in range(end):
                    a, b = wing_at(m, As[i], v, layer), wing_at(m, As[i + 1], v, layer)
                    s = wing_at(m, As[i], min(1, v + 0.02), layer) - wing_at(m, As[i], max(-1, v - 0.02), layer)
                    if i < 5 and j % 2:                                      # they run together toward the mouth
                        continue
                    g = W.unit(b - a)
                    w.part = "rib"
                    w.plate((a + b) / 2, W.unit(np.cross(g, s)), g, (26 if j % 4 else 34, 9 if j % 4 else 15, np.linalg.norm(b - a) * 0.93), W.BLUE if j % 4 == 0 else WING)
            for i in range(4, na - 1, 2):
                for j in range(nv - 1):
                    a, b = wing_at(m, As[i], vs[j], layer), wing_at(m, As[i], vs[j + 1], layer)
                    if np.linalg.norm(b - a) < 52:
                        continue
                    g = W.unit(b - a)
                    n = W.unit(np.cross(g, wing_at(m, As[i] + 0.01, vs[j], layer) - wing_at(m, As[i] - 0.01, vs[j], layer)))
                    w.part = "thread"
                    w.plate((a + b) / 2, n, g, (16, 10, np.linalg.norm(b - a) - 36), WING)


def tail_line(t):
    """Down from under the chin, back, and up behind: one long beat of it."""
    a = math.radians(-62 - 176 * t)
    r = 545 + 330 * t ** 1.2 + 46 * math.sin(2.2 * math.pi * t)
    return (Z * math.cos(a) + UP * math.sin(a)) * r + X * 150 * math.sin(1.7 * math.pi * t)


def tail(w):
    """A stiff rod down the middle, ten slabs of muscle to a side in chevrons, and a fin of fine rays all round."""
    L = W.resample(np.array([tail_line(t) for t in np.linspace(0, 1, 90)]), 40)
    n = len(L) - 1
    for i in range(n):
        t = i / n
        g = W.unit(L[i + 1] - L[i])
        c = (L[i] + L[i + 1]) / 2
        s = W.unit(np.cross(g, c) + 0.45 * math.sin(3 * t) * c / np.linalg.norm(c) * 1000)
        o = np.cross(s, g)
        wide = 178 * min(1, 0.35 + 2.4 * t) * max(0.10, 1 - max(0, (t - 0.72) / 0.28) ** 2) ** 0.5
        w.part = "rod"
        for j in range(6):
            f = math.tau * j / 6
            q = o * math.cos(f) + s * math.sin(f)
            w.plate(c + q * 25 * (1 - 0.4 * t), q, g, (25 * (1 - 0.4 * t), 9, 36), W.BLUE if i % 4 == 0 else BODY)
        for m in (-1, 1):
            z = W.unit(s * m - g * 0.62)
            if i % 4 != 3:
                w.part = "muscle"
                w.plate(c + s * m * 38 + z * wide * 0.27, o, z, (31, 20, wide * 0.50), BODY)
            w.part = "fin"
            w.plate(c + s * m * 38 + z * wide * 0.86, o, z, (17, 7, wide * 0.58), W.BLUE if i % 4 == 3 else BODY)


def animal(w):
    """What shows of the rest: a round mouth, two breathing holes, a crest of the gland that makes the next house."""
    for k, (r, q) in enumerate(((88, 462), (112, 492), (142, 520), (178, 543))):
        w.part = "mouth"
        w.ring(Z * q + UP * (46 + 9 * k), W.unit(Z + UP * 0.10), r, 26, 14, int(math.tau * r / 40), W.BLUE if k % 2 else BODY, face="out")
    for m in (-1, 1):
        d = W.unit(X * m * 0.55 - UP * 0.72 + Z * 0.42)
        w.part = "gill"
        w.ring(d * 470, d, 74, 27, 20, 12, BODY, face="axis")
        w.ring(d * 492, d, 47, 17, 14, 9, W.BLUE, face="axis")
    for i, a in enumerate(np.linspace(0.42, 1.95, 13)):                      # over the top of the head
        for j in range(-3, 4):
            b = 0.17 * j
            d = (Z * math.cos(a) + UP * math.sin(a)) * math.cos(b) + X * math.sin(b)
            tall = 26 + 26 * math.sin(math.pi * i / 12) * math.cos(b * 2)
            w.part = "crest"
            w.plate(d * (448 + tall / 2), d, W.unit(np.cross(d, X)), (46, tall, 36), BODY if (i + j) % 5 else W.BLUE)


def window(w, d, R, spread):
    """A barred window in the wall of the house: a pale frame, crossed bars, and the big stuff stuck on the outside."""
    d = W.unit(d)
    x, y = W.tangent_pair(d)

    def at(u, v, r=R):
        return W.unit(d + x * u + y * v) * r

    n = 34
    w.part = "frame"
    for rr, wide, dom in ((spread, 38, W.BLUE), (spread * 1.13, 15, OLD)):
        L = [at(rr * math.cos(math.tau * k / n), rr * math.sin(math.tau * k / n)) for k in range(n + 1)]
        w.rod(np.array(L), wide, 34, 44, dom, normal=W.unit)
    w.part = "bar"
    for way, r in ((0, R - 16), (1, R + 16)):
        for k in range(-3, 4):
            u = spread * k / 3.6
            h = math.sqrt(max(0, 0.90 * spread * spread - u * u))
            L = [at(u, v, r) if way == 0 else at(v, u, r) for v in np.linspace(-h, h, 14)]
            w.rod(np.array(L), 17, 13, 46, OLD, normal=W.unit)
    for k in range(7):
        f, q = 2.39996 * k, spread * 0.78 * math.sqrt((k + 0.5) / 7)
        p = at(q * math.cos(f), q * math.sin(f), R + 62)
        w.part = "stuck"
        u = W.unit(x * math.cos(3 * k) + y * math.sin(3 * k))
        if k % 2:
            w.ring(p, d, 30, 15, 13, 8, WING, face="out")
        else:
            w.rod([p - u * 62, p, p + u * 62], 20, 16, 38, WING, normal=d, taper=lambda t: 1.15 - 0.8 * abs(2 * t - 1))


def old_house(w, c, size, seed):
    """One it has finished with: gone soft, folded in on one side, with its own two nets still hanging in it."""
    c = np.asarray(c, float)
    rng = np.random.default_rng(seed)
    dent = W.unit(rng.normal(size=3))
    ax = W.unit(rng.normal(size=3))
    x, y = W.tangent_pair(ax)
    for k in range(9):                                                       # staves from end to end, every one sagging its own way
        f = math.tau * k / 9
        L = []
        for t in np.linspace(0.25, math.pi - 0.25, 18):
            o = ax * math.cos(t) + (x * math.cos(f + 0.3 * math.sin(2 * t)) + y * math.sin(f + 0.3 * math.sin(2 * t))) * math.sin(t)
            q = 1 - 0.52 * max(0, o @ dent) ** 1.5 + 0.06 * math.sin(5 * t + 2 * k)
            L.append(c + o * size * q)
        w.part = "old house"
        w.rod(np.array(L), 36, 17, 42, OLD, normal=lambda p: W.unit(p - c))
    for s in (-0.5, 0.0, 0.5):
        h = math.sqrt(1 - s * s)
        L = [c + (ax * s + (x * math.cos(f) + y * math.sin(f)) * h) * size * 0.90 * (1 - 0.52 * max(0, W.unit(ax * s + (x * math.cos(f) + y * math.sin(f)) * h) @ dent) ** 1.5) for f in np.linspace(0, math.tau, 40)]
        w.part = "old hoop"
        w.rod(np.array(L), 14, 10, 36, W.BLUE, normal=lambda p: W.unit(p - c))


def walls(w):
    """The house itself, as clear as water: only its seams show, from the back door round to the front."""
    d = W.unit(-Z * 0.75 + UP * 0.72)
    x, y = W.tangent_pair(d)
    win = [W.unit(X * m * 0.95 + UP * 0.62 - Z * 0.10) for m in (-1, 1)]
    for k in range(12):
        f = math.tau * (k + 0.5) / 12
        run = []
        for t in np.linspace(0.30, 2.86, 66):
            o = d * math.cos(t) + (x * math.cos(f + 0.12 * math.sin(3 * t)) + y * math.sin(f + 0.12 * math.sin(3 * t))) * math.sin(t)
            if max(o @ q for q in win) > math.cos(0.36):
                run.append(None)
            else:
                run.append(o * (1118 + 14 * math.sin(4 * t + k)))
        part = []
        for p in run + [None]:
            if p is not None:
                part.append(p)
                continue
            if len(part) > 3:
                w.part = "seam"
                w.rod(np.array(part), 15, 11, 50, OLD if k % 3 == 0 else W.BLUE, normal=W.unit, fill=0.80)
            part = []


def door(w):
    """The back way out, where the water leaves and so will they."""
    d = W.unit(-Z * 0.75 + UP * 0.72)
    for k, (r, q) in enumerate(((118, 985), (142, 1028), (174, 1066), (212, 1098))):
        w.part = "door"
        w.ring(d * q, d, r, 30, 13, int(math.tau * r / 50), W.BLUE if k == 3 else OLD, face="out")


def build(w):
    animal(w)
    tail(w)
    wings(w)
    for m in (-1, 1):
        window(w, X * m * 0.95 + UP * 0.62 - Z * 0.10, 1075, 0.27)
    door(w)
    walls(w)
    old_house(w, W.unit(-UP * 0.80 + X * 0.72 + Z * 0.55) * 900, 190, 4)
    old_house(w, W.unit(-UP * 0.75 - X * 0.95 + Z * 0.05) * 960, 150, 9)
    old_house(w, W.unit(-UP * 0.9 - X * 0.30 + Z * 0.95) * 1000, 118, 12)
    e = setting.Empty(w, FRONT, 330)                                         # what is always falling, in the sea
    for k, p in enumerate(e.places(38, 78, 185)):
        n = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k + 1)]))
        g, y = W.tangent_pair(n)
        w.part = "snow"
        for i in range(3 + k % 3):
            f = 2.4 * i + k
            w.plate(p + (g * math.cos(f) + y * math.sin(f)) * 20 * math.sqrt(i) + n * 9 * (i % 2), W.unit(n + 0.5 * g * math.sin(f)), W.unit(g * math.sin(f) + y), (25, 9, 31), WING)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crest", "mouth", "rod", "muscle", "fin", "rib", "frame", "bar", "thread", "old house")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1090, -FRONT * 60, 112, -Z),
    "tail": eye(-Z * 860 - UP * 420 + X * 640, -UP * 330 - Z * 200, 104),
    "net": eye(sum(wing_at(1, 0.80, -0.12, k) for k in (0, 1)) / 2, sum(wing_at(1, 0.52, 0.10, k) for k in (0, 1)) / 2, 108, wing_at(1, 0.80, -0.12, 0)),
    "face": eye(Z * 1080 - UP * 160 + X * 330, UP * 40, 104),
}
PARTS = {"nucleus": "Donotdisturb", "membrane": "Hecametostay", "cytoplasm": ("Drop", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Polliwog", "Space"), ("Krill", "Time"), ("Mola", "Charge"), ("Dumbo", "Mass"))]
HIVES = []
