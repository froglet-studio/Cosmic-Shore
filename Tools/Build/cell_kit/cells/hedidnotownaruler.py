"""A house in a street where there is not one straight line, with bones for window frames and a dragon lying along the roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hedidnotownaruler"
SEED = 4330
NAME = "He Did Not Own a Ruler"
DESCRIPTION = "The man who built it said that nothing in the sea has a corner, so neither would this. The balconies look like masks, or skulls, depending on what you had for supper. The pillars downstairs are knees. All the front is stuck over with broken plates, and he stood in the road and told them where every single piece went, and up a bit, and left a bit. Then he put a dragon on the roof to finish it, asleep, with its scales on, and a stick through it in case. The people next door have an ordinary house and keep their curtains shut. Fly along the dragon's back between the twisty chimneys, down the front past the masks, and up the well in the middle where the tiles go from pale to dark"
ORIGIN = {
    "maker": "a man who had been looking at the sea",
    "today": "broken plates, and a great many arguments with the plasterer",
    "needs": "a neighbour who keeps the curtains shut",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


FRONT, BACK, TOPS, WIDE = 92.0, -150.0, 372.0, 146.0


def rise(d):
    return R + 6


def wavy(x, y):
    return FRONT + 9 * math.sin(0.031 * x + 0.8) * math.cos(0.024 * y) + 6 * math.sin(0.05 * y + 0.02 * x)


def eaves(x):
    return TOPS + 22 * math.sin(0.021 * x + 0.5) + 10 * math.sin(0.05 * x)


def hole(x, y):
    """where the wall is not, because it is a window"""
    if y < 118:
        return ((x / 128) ** 4 + ((y - 62) / 55) ** 4) < 1
    for i in range(5):
        for h in range(4):
            if ((x - (i - 2) * 55) / 17) ** 2 + ((y - 160 - 52 * h) / 19) ** 2 < 1:
                return True
    return False


def front(w):
    nx, ny = 26, 32
    for i in range(nx):
        for j in range(ny):
            x = -WIDE + 2 * WIDE * (i + 0.5) / nx
            y = 8 + (TOPS + 24) / ny * (j + 0.5)
            if y > eaves(x) or hole(x, y):
                continue
            d, f, s = axes(x, 0)
            gx, gy = (wavy(x + 2, y) - wavy(x - 2, y)) / 4, (wavy(x, y + 2) - wavy(x, y - 2)) / 4
            v = math.sin(0.045 * x + 0.6 * math.sin(0.03 * y)) + math.sin(0.037 * y + 1.0) + 0.7 * math.sin(2.4 * i + 1.9 * j)
            w.part = "tile"
            w.plate(at(x, wavy(x, y), y), W.unit(s - f * gx - d * gy), W.unit(f + s * gx), ((TOPS + 24) / ny * 0.92, 8, 2 * WIDE / nx * 0.92 * (1 + y / R)), A if v > 0.45 else C if v < -1.25 else W.BLUE)


def bones(w):
    # the big window downstairs, held up by knees
    for i in range(6):
        x = -100 + 40 * i
        d, f, s = axes(x, 0)
        w.part = "bone"
        for h, (y, r) in enumerate(((14, 13), (32, 8), (50, 7), (64, 12), (78, 7), (96, 9), (111, 14))):
            hoop(w, at(x + 5 * math.sin(0.09 * y + i), FRONT + 19, y), d, f, r, 6, 16, 5, (C,), off=0.5 * (h % 2))
    for i in range(5):                                            # glass
        for h in range(3):
            d, f, s = axes(-80 + 40 * i, 0)
            w.part = "pane"
            w.plate(at(-80 + 40 * i, FRONT - 6, 26 + 34 * h), s, f, (31, 5, 33), B if (i + h) % 2 else W.BLUE)
    for i in range(5):
        for h in range(4):
            x, y = (i - 2) * 55, 160 + 52 * h
            d, f, s = axes(x, 0)
            w.part = "pane"
            w.plate(at(x, FRONT - 8, y), s, f, (32, 5, 29), B)


def masks(w):
    # the balconies, which look back
    for i in range(5):
        for h in range(4):
            if (i + h) % 2 and h < 3:
                continue
            x, y = (i - 2) * 55, 142 + 52 * h
            d, f, s = axes(x, 0)
            c = at(x, FRONT + 8, y)
            w.part = "mask"
            for j in range(7):
                q = -1.35 + 2.7 * j / 6
                o = s * math.cos(q) + f * math.sin(q)
                w.plate(c + o * 21 + d * 2, W.unit(o - d * 0.35), W.unit(f * math.cos(q) - s * math.sin(q)), (11, 5, 9), C)
                if j in (0, 3, 6):
                    w.plate(c + o * 20 + d * 14, W.unit(o), W.unit(f * math.cos(q) - s * math.sin(q)), (13, 5, 7), C)
                w.plate(c + o * 18 + d * 24, W.unit(o + d * 0.4), W.unit(f * math.cos(q) - s * math.sin(q)), (6, 6, 9), C)
            w.plate(c + s * 9 - d * 5, d, f, (22, 5, 34), C)


def rest(w):
    # round the sides, and the back, and the flat bit on the top
    for g in (-1, 1):
        for i in range(5):
            for j in range(6):
                z = BACK + (FRONT - 16 - BACK) * (i + 0.5) / 5
                y = 8 + (TOPS - 10) * (j + 0.5) / 6
                d, f, s = axes(g * WIDE, z)
                w.part = "side"
                w.plate(at(g * WIDE, z, y), f * g, s, ((TOPS - 10) / 6 * 0.95, 8, (FRONT - 16 - BACK) / 5 * 0.95 * (1 + y / R)), W.BLUE)
    for i in range(6):
        for j in range(7):
            x, y = -WIDE + WIDE / 3 * (i + 0.5), 8 + (TOPS - 10) * (j + 0.5) / 7
            d, f, s = axes(x, BACK)
            w.part = "side"
            w.plate(at(x, BACK, y), -s, f, ((TOPS - 10) / 7 * 0.95, 8, WIDE / 3 * 0.95 * (1 + y / R)), W.BLUE if j % 3 else A)
    for i in range(8):
        for j in range(6):
            x, z = -WIDE + WIDE / 4 * (i + 0.5), BACK + (FRONT - BACK) * (j + 0.5) / 6
            if abs(x) < 50 and -110 < z < -10:
                continue
            d, f, s = axes(x, z)
            w.part = "leads"
            w.plate(at(x, z, TOPS - 6), d, f, ((FRONT - BACK) / 6 * 1.7, 7, WIDE / 4 * 1.7), W.BLUE)


def well(w):
    # the hole down the middle, pale at the bottom and dark at the top so that it looks the same all the way
    for j in range(17):
        y = 16 + 21.2 * j
        for k in range(16):
            q = math.tau * (k + 0.5 * (j % 2)) / 16
            x, z = 46 * math.cos(q), -60 + 46 * math.sin(q)
            d, f, s = axes(0, -60)
            o = f * math.cos(q) + s * math.sin(q)
            w.part = "well"
            if j % 4 == 2 and k % 4 == 0:
                w.part = "pane"
                w.plate(at(x, z, y), -o, d, (15, 4, 18), C)
                continue
            w.plate(at(x, z, y), -o, d, (17.0 * (1 + y / R * 0.4), 6, 20), W.BLUE if j < 5 or (j < 9 and (j + k) % 3) else A if j < 9 or (j < 13 and (j + k) % 3) else B)


def dragon(w):
    n = 27
    for i in range(n):
        x = -WIDE + 2 * WIDE * (i + 0.5) / n
        d, f, s = axes(x, 0)
        r = 47 * (1 - 0.35 * max(0, (-x - 60) / 86)) + 3 * math.sin(0.09 * x)
        y0 = eaves(x) + 1
        for j in range(9):
            q = 0.05 + (math.pi - 0.1) * j / 8
            o = s * math.cos(q) + d * math.sin(q)
            w.part = "scale"
            hue = (C, A, B)[min(2, int((i + 0.8 * math.sin(2 * j)) / 9))]
            w.plate(at(x, FRONT - 42 + r * math.cos(q), y0 + r * 1.05 * math.sin(q)), W.unit(o + f * 0.22), W.unit(d * math.cos(q) - s * math.sin(q)), (2 * WIDE / n * 1.15 * 1.35 * 0.8, 6, math.pi * r / 9 * 0.97 * 1.25), hue)
        if i % 2 == 0:                                            # the lumps along its back
            w.part = "spine"
            hoop(w, at(x, FRONT - 42, y0 + r * 1.05 + 14), f, d, 10, 6, 27, 6, (C if i % 4 else A,))
    d, f, s = axes(WIDE - 26, 0)                                  # the stick
    c = at(WIDE - 26, FRONT - 44, eaves(WIDE - 26) + 30)
    for h in range(7):
        w.part = "turret"
        hoop(w, c + d * (18 + 21 * h), d, f, 19 - 1.7 * h, 8, 20, 6, (C, W.BLUE) if h % 2 else (W.BLUE, C), 0.08, 0.5 * (h % 2))
    hoop(w, c + d * 168, d, f, 15, 8, 14, 6, (A,), -0.6)
    hoop(w, c + d * 182, d, f, 15, 8, 14, 6, (A,), 0.6)
    stick(w, c + d * 190, c + d * 228, 6, 6, C)


def chimneys(w):
    for i, (x, z) in enumerate(((-112, -118), (-88, -122), (-108, -92), (100, -120), (118, -98), (92, -96), (-112, -30), (-92, -12), (106, -34), (4, -132), (28, -134), (-20, -134))):
        d, f, s = axes(x, z)
        w.part = "chimney"
        for h in range(5):
            q = 0.5 * h + i
            hoop(w, at(x + 4 * math.cos(q), z + 4 * math.sin(q), TOPS + 14 + 19 * h), W.unit(d + f * 0.2 * math.cos(q) + s * 0.2 * math.sin(q)), f, 9 - 0.6 * h, 6, 18, 5, ((A, W.BLUE), (C, W.BLUE), (B, C))[i % 3], off=0.35 * h)
        w.part = "cowl"
        hoop(w, at(x, z, TOPS + 112), d, f, 9, 6, 19, 5, (C, A)[i % 2:i % 2 + 1], 0.8)


def nextdoor(w):
    # ordinary people, with their curtains shut
    for g in (-1, 1):
        for k in range(3):
            x0 = g * (WIDE + 62 + 112 * k)
            high = (4, 3, 4)[k]
            for h in range(high):
                y = 38 + 72 * h
                d, f, s = axes(x0, 0)
                w.part = "plain"
                m = 104 * (1 + y / R) * 0.96
                w.plate(at(x0, FRONT - 8, y), s, f, (69, 8, m), (B, W.BLUE, B)[k])
                w.plate(at(x0, BACK, y), -s, f, (69, 8, m), W.BLUE)
                w.plate(at(x0 + 52, -30, y), f, s, (69, 7, 210), W.BLUE)
                w.plate(at(x0 - 52, -30, y), f, s, (69, 7, 210), W.BLUE)
                for i in (-1, 0, 1):
                    w.part = "curtain"
                    w.plate(at(x0 + 32 * i, FRONT, y + 4), s, f, (40, 5, 19), W.BLUE if k % 2 == 0 else C)
            d, f, s = axes(x0, 0)
            w.part = "plain"
            for i in (-1, 1):
                w.plate(at(x0, -30 + 58 * i, 24 + 72 * high), W.unit(d + s * i * 0.55), f, (138, 8, 106 * 1.6 * 0.94), C)


def street(w):
    d, f, s = axes(30, 205)                                       # up a bit, and left a bit
    person(w, at(30, 205, 9), d, -s, B, C, (2.4, 0.9), 0.82)
    w.part = "plate"
    for i in range(46):                                           # a heap of broken plates
        a = 2.399963 * i
        r = 6.2 * math.sqrt(i)
        d, f, s = axes(-60 + r * math.cos(a), 190 + r * math.sin(a))
        w.plate(at(-60 + r * math.cos(a), 190 + r * math.sin(a), 12 + 24 * (1 - r / 43)), W.unit(d + f * math.sin(3 * i) * 0.7 + s * math.cos(5 * i) * 0.7), f, (10, 4, 11), (A, C, B)[i % 3])
    for i, (x, y) in enumerate(((-96, 124), (-58, 238), (84, 290))):  # who are on ladders
        w.part = "ladder"
        for g in (-1, 1):
            p, q = at(x + 11 * g, 168, 8), at(x + 11 * g, FRONT + 24, y)
            for h in range(4):
                stick(w, p + (q - p) * h / 4, p + (q - p) * (h + 1) / 4, 5, 5, C)
        d, f, s = axes(x, 0)
        for h in range(int(y / 17)):
            t = (h + 0.6) / (y / 17)
            w.plate(at(x, 168 + (FRONT + 24 - 168) * t, 8 + (y - 8) * t), s, f, (4, 4, 17), W.BLUE)
        person(w, at(x, FRONT + 45, y - 34), d, -s, A, B, (2.2, 2.7), 0.5)
    for i in range(20):                                           # who have come to say what they think
        x = -330 + 34 * i + 9 * math.sin(4 * i)
        if abs(x - 30) < 30 or abs(x + 60) < 50:
            continue
        z = 236 + 26 * math.sin(2.7 * i)
        d, f, s = axes(x, z)
        person(w, at(x, z, 9), W.unit(d + s * 0.08), W.unit(-s + f * 0.3 * math.sin(i)), (C, A, B, W.BLUE)[i % 4], (B, C)[i % 2], (2.4, 0.5) if i % 4 == 0 else (0.4, 0.9), 0.6)
    for i in range(9):
        x = -520 + 130 * i
        d, f, s = axes(x, 312)
        c = at(x, 312, 8)
        w.part = "tree"
        stick(w, c, c + d * 74, 11, 11, C)
        for h in range(3):
            hoop(w, c + d * (84 + 24 * h), d, f, (32, 37, 22)[h], 8, 25, 7, (A, B) if h % 2 else (A,), (-0.4, 0.2, 0.9)[h], 0.5 * h)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.05 and abs(z) < 385 and abs(x) < 700

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        if k % 5 == 0:
            w.part = "tree"
            c = d * (R + 8)
            stick(w, c, c + d * 40, 10, 10, C)
            hoop(w, c + d * 58, d, f, 28, 8, 34, 8, (A,), 0.5)
        else:
            home(w, d, f, (W.BLUE, B, W.BLUE)[k % 3], (C, C, B)[k % 3], 0.86, 1 + k % 3, C if k % 3 == 1 else A)
    spread(w, 120, clear, put)


def pavement(w):
    def paint(d, i, h):
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.05 and 112 < z < 290:
            return ("land", W.BLUE, False, 0)
        return ("land", B if (i // 2 + h // 2) % 3 == 0 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dragon(w)
    masks(w)
    bones(w)
    front(w)
    well(w)
    chimneys(w)
    rest(w)
    nextdoor(w)
    street(w)
    city(w)
    pavement(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dragon(w)
    masks(w)
    bones(w)
    front(w)
    well(w)
    chimneys(w)
    rest(w)
    nextdoor(w)
    street(w)
    city(w)
    pavement(w)
    core(w)
    air.fill(w, "pot", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="button")
    land.first(w, "hat", "head", "arm", "man", "plate", "mask", "bone", "turret", "spine", "pane", "ladder", "scale", "cowl", "chimney", "tile", "well", "leads", "side", "curtain", "plain", "window", "house", "roof", "tree", "land", "core", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(F * 420 + S * 960 + UP * 900, UP * 640 + S * 60, 104, UP),
    "front": look(at(-30, 372, 300), at(10, 90, 250), 104, UP),
    "back": look(at(-190, 10, 500), at(60, 50, 400), 104, UP),
    "well": look(at(0, -60, 40), at(0, -60, 400), 104, S),
    "masks": look(at(-120, 170, 300), at(60, 90, 210), 104, UP),
    "far": look(-F * 900 + S * 620 + UP * 520, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Coral", "membrane": "Gables", "cytoplasm": ("Sweethearts", "clumps"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Mouse", "Mass", 3), ("Goose", "Mass", 3), ("Dachshund", "Space", 4), ("Poodle", "Charge", 4))]
HIVES = []
