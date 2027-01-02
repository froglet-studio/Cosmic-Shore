"""A whole house standing on its roof in a field, with the front door up in the air and people walking round inside on the ceilings.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thebathisonlytheceiling"
SEED = 4467
NAME = "Please Do Not Sit on the Lamp"
DESCRIPTION = "It is a perfectly good house. They built it the wrong way up on purpose, chimney first. You go in at the attic window and up the stairs, which are underneath themselves, and you walk about on the ceiling with the lamp sticking up in the middle of it like a flower. Over your head there is a carpet, and a table with the tea laid, and a cat asleep. The car is hanging in the garage by its wheels. People go quite green in the kitchen. The man who sells the tickets has been in there for eleven years, and at home he bumps into things."
ORIGIN = {
    "maker": "a builder who would not be told",
    "today": "one good house and a crane",
    "needs": "a chimney that does not mind",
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


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 460, 1.0)


LX = 170.0                                                        # half the length of the house
LZ = 118.0                                                        # and half of its width
Y1, Y2, Y3 = 128.0, 250.0, 372.0                                  # attic floor, bedroom floor, front room floor


def shell(w):
    w.part = "tile"                                               # it stands on these
    for g in (-1, 1):
        for m in range(4):
            for i in range(6):
                a = (m + 0.5) / 4
                if m == 2 and i in (1, 4) and g == 1:
                    continue
                w.plate(G(LX * 2 / 6 * (i - 2.5), 8 + (Y1 - 8) * a, (6 + (LZ + 10) * a) * g), W.unit(S * g * (Y1 - 8) - UP * (LZ + 10)), F, (41, 10, LX * 2 / 6 * 0.95), C if (i + m) % 4 else B)
    w.part = "wall"
    for h, y in enumerate((Y1, Y2)):
        for g in (-1, 1):
            for i in range(6):
                x = LX * 2 / 6 * (i - 2.5)
                if (i in (1, 4)) or (h == 1 and i == 2 and g == 1):
                    w.part = "sash"
                    if i in (1, 4):
                        for e in (-1, 1):
                            w.plate(G(x, y + 60 + 34 * e, LZ * g), S, F, (7, 9, 50), W.BLUE)
                            w.plate(G(x + 25 * e, y + 60, LZ * g), S, UP, (7, 9, 74), W.BLUE)
                        w.part = "wall"
                        w.plate(G(x, y + 14, LZ * g), S, F, (20, 11, 53), A)
                        w.plate(G(x, y + 108, LZ * g), S, F, (20, 11, 53), A)
                    else:
                        w.part = "door"                           # it is a very long way up
                        w.plate(G(x, y + 72, (LZ + 3) * g), S, UP, (40, 8, 94), B)
                        w.plate(G(x + 12, y + 76, (LZ + 10) * g), S, UP, (7, 6, 7), C)
                    w.part = "wall"
                    continue
                for e in range(2):
                    w.plate(G(x, y + 32 + 59 * e, LZ * g), S, UP, (53, 11, 56), A)
        for j in range(4):                                        # one end has got a wall
            z = LZ * 2 / 4 * (j - 1.5)
            for e in range(2):
                w.plate(G(-LX, y + 32 + 59 * e, z), F, UP, (56, 11, 56), A)
        for g in (-1, 1):
            w.plate(G(LX, y + 60, (LZ - 6) * g), F, UP, (13, 13, 116), W.BLUE)
    w.part = "gable"
    for j in range(5):
        z = LZ * 2 / 5 * (j - 2)
        y0 = 12 + abs(z) * (Y1 - 8) / (LZ + 10)
        w.plate(G(-LX + 4, (y0 + Y1) / 2 + 4, z), F, UP, (44, 9, max(20, Y1 - y0 - 12)), A)
    w.part = "floor"
    for y, hue in ((Y1, W.BLUE), (Y2, W.BLUE), (Y3, W.BLUE)):
        for i in range(6):
            for j in range(4):
                if y != Y3 and i == 0 and j < 2:
                    continue                                      # the stairs come through here
                w.plate(G(LX * 2 / 6 * (i - 2.5), y, LZ * 2 / 4 * (j - 1.5) * 0.94), UP, F, (52, 8, 53), hue if (i + j) % 2 or y == Y3 else B)


def garden(w):
    """the ground came too"""
    w.part = "lawn"
    for i in range(8):
        for j in range(6):
            x, z = 62 * (i - 3.5), 62 * (j - 2.5)
            w.plate(G(x, Y3 + 18, z), UP, F, (59, 14, 59), C if j == 5 and i in (3,) else (B if (i + j) % 3 else W.BLUE))
    w.part = "fence"
    for i in range(17):
        x = 28 * (i - 8)
        for g in (-1, 1):
            if g == 1 and abs(x + 26) < 26:
                continue
            w.plate(G(x, Y3 - 10, 180 * g), S, UP, (13, 5, 38), W.BLUE)
    for i in range(13):
        w.plate(G(-242, Y3 - 10, 28 * (i - 6)), F, UP, (13, 5, 38), W.BLUE)
    w.part = "bush"
    for x, z in ((205, 150), (205, -140), (-205, 150), (110, 158), (-120, 158)):
        for m in range(3):
            hoop(w, G(x, Y3 - 4 - 18 * m, z), UP, F, (19, 24, 14)[m], 7, 18, 8, (C if m == 2 else B,), tilt=(0.2, -0.1, -0.7)[m])
    w.part = "stack"                                              # chimney first
    for m in range(3):
        w.plate(G(104, 16 + 34 * m, 66), F, UP, (34, 34, 32), B)
    w.part = "pipe"
    for m in range(3):
        w.plate(G(-30, Y3 + 38, -120 + 60 * m), UP, S, (12, 12, 56), C)


def hung(w):
    """everything that you would expect to find on the floor"""
    D = -UP

    def legs(c, wide, long, high, hue, top):
        w.plate(c + D * high, D, F, (wide, 7, long), top)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + D * high / 2 + F * long * 0.4 * a + S * wide * 0.4 * b, F, D, (6, 6, high - 8), hue)
    w.part = "table"
    t = G(66, Y3 - 6, 0)
    legs(t, 62, 88, 38, C, C)
    for m in range(5):                                            # the tea is laid
        w.part = "cup"
        p = t + D * 46 + F * 17 * (m - 2) + S * 15 * (-1) ** m
        w.plate(p, D, F, (11, 8, 11), W.BLUE)
    w.part = "chair"
    for g in (-1, 1):
        for a in (-1, 1):
            c = t + S * 52 * g + F * 24 * a
            legs(c, 24, 24, 24, B, B)
            w.plate(c + D * 42 + S * 11 * g, S, D, (22, 5, 34), B)
    w.part = "sofa"
    c = G(-74, Y3 - 6, 60)
    w.plate(c + D * 16, D, F, (40, 22, 94), C)
    w.plate(c + D * 38 + S * 19, S, D, (92, 12, 42), C)
    for g in (-1, 1):
        w.plate(c + D * 26 + F * 52 * g, F, D, (42, 11, 38), C)
    w.part = "cat"
    w.plate(c + D * 34 - S * 6, D, F, (18, 13, 28), W.BLUE)
    w.plate(c + D * 38 + F * 18 - S * 6, F, D, (13, 13, 13), W.BLUE)
    w.part = "stove"
    c = G(-112, Y3 - 6, -80)
    w.plate(c + D * 24, F, D, (50, 44, 46), B)
    for m in range(2):
        hoop(w, c + D * 58 + S * 22 * (m - 0.5), D, F, 9, 6, 15, 4, (C,))
    # and on the floor above, which is below
    w.part = "bath"
    c = G(-96, Y2 - 6, 56)
    for m, (r, y) in enumerate(((17, 12), (23, 27), (27, 42))):
        for i in range(10):
            a = 2 * math.pi * i / 10
            v = F * math.cos(a) * 1.7 + S * math.sin(a)
            tt = W.unit(-F * math.sin(a) * 1.7 + S * math.cos(a))
            w.plate(c + v * r + D * y, W.unit(np.cross(tt, D)), tt, (15, 5, r * 0.62 * float(np.linalg.norm(-F * math.sin(a) * 1.7 + S * math.cos(a))) * 0.96), W.BLUE if m < 2 else C)
    w.plate(c + D * 58 + F * 52, F, D, (9, 9, 26), B)
    w.part = "bed"
    for x, z in ((50, -58), (50, 58), (128, 0)):
        c = G(x, Y2 - 6, z)
        w.plate(c + D * 16, D, F, (52, 14, 78), C)
        w.plate(c + D * 27 - F * 10, D, F, (54, 8, 54), B)
        w.plate(c + D * 28 + F * 27, D, S, (18, 9, 40), W.BLUE)
        w.plate(c + D * 28 + F * 42, F, D, (54, 7, 48), C)
    w.part = "stairs"
    for y in (Y2, Y3):
        for m in range(9):
            w.plate(G(-146, y - 10 - 12.5 * m, -98 + 13 * m), UP, F, (13, 7, 42), C)
    w.part = "lamp"
    for y, x in ((Y1, 50), (Y1, -60), (Y2, 66), (Y2, -40)):
        c = G(x, y + 6, 0)
        for m in range(2):
            w.plate(c + UP * (12 + 22 * m), F, UP, (4, 4, 20), W.BLUE)
        hoop(w, c + UP * 52, UP, F, 17, 7, 18, 5, (C,), tilt=-0.6)
        w.plate(c + UP * 56, UP, F, (11, 11, 11), W.BLUE)


def garage(w):
    c = G(0, 0, -292)
    w.part = "shed"
    for h in range(3):
        for i in range(3):
            w.plate(c + F * 54 * (i - 1) + UP * (34 + 58 * h) - S * 62, S, UP, (51, 9, 55), A)
        for g in (-1, 1):
            for j in range(2):
                w.plate(c + F * 82 * g + UP * (34 + 58 * h) + S * 58 * (j - 0.5), F, UP, (55, 9, 55), A)
    for i in range(3):
        for j in range(2):
            w.plate(c + F * 54 * (i - 1) + UP * 184 + S * 58 * (j - 0.5), UP, F, (55, 9, 51), W.BLUE)
    w.part = "car"
    p = c + UP * 128
    w.plate(p + UP * 22, UP, F, (46, 19, 118), C)
    w.plate(p + UP * 2, UP, F, (40, 17, 62), B)
    for a in (-1, 1):
        for b in (-1, 1):
            hoop(w, p + UP * 37 + F * 38 * a + S * 21 * b, S, UP, 11, 7, 8, 5, (W.BLUE,))


def visitors(w):
    n = 0
    for y, spots in ((Y1, ((-20, 40), (96, -30), (100, 50), (-100, -20), (10, -60))), (Y2, ((20, 30), (110, 40), (-70, -40), (110, -50), (-10, -50)))):
        for x, z in spots:
            n += 1
            person(w, G(x, y + 5, z), UP, W.unit(F * math.cos(2 * n) + S * math.sin(2 * n)), (A, C, B)[n % 3], (C, B, W.BLUE)[n % 3], ((0.4, 2.7), (2.6, 2.6), (0.4, 0.4))[n % 3], 0.72)
    w.part = "booth"
    c = G(330, 0, 130)
    for v, t in ((-F, S), (S, F), (-S, F)):
        w.plate(c + v * 32 + UP * 22, v, UP, (62, 7, 42), B)
    for m in range(4):
        hoop(w, c + UP * (104 + 11 * m), UP, F, 46 - 12 * m, 8, 16, 6, (C if m % 2 else W.BLUE,), tilt=0.9)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + F * 30 * a + S * 30 * b + UP * 72, F, UP, (6, 6, 52), W.BLUE)
    person(w, c + UP * 4, UP, F, C, W.BLUE, (0.6, 2.2), 0.72)
    for m in range(13):
        a = 0.40 + 0.11 * m
        p = G(398 * math.cos(a), 2, 398 * math.sin(a))
        person(w, p, UP, W.unit(F * math.sin(a) - S * math.cos(a)), (A, B, W.BLUE, C)[m % 4], (C, B, W.BLUE)[m % 3], ((0.4, 0.4), (0.4, 2.5))[m % 2], 0.8)
    w.part = "ramp"                                               # in at the attic
    for m in range(10):
        w.plate(G(182 + 17 * m, Y1 - 10 - 11.5 * m, -20), UP, S, (19, 8, 76), C)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        if k % 3 == 2:
            w.part = "tree"
            c = d * rise(d)
            f = turned(d, F)
            w.plate(c + d * 24, f, d, (12, 12, 48), W.BLUE)
            for m in range(4):
                hoop(w, c + d * (56 + 17 * m), d, f, (23, 30, 27, 14)[m], 7, 18, 9, (B,), tilt=(-0.3, 0, 0.3, 0.7)[m])
            return
        home(w, d, turned(d, UP), (A, W.BLUE)[k % 2], C, 1.2, 1 + k % 2, B)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("field", B if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (A if d @ F > -0.2 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if lat > -0.3 else (C, 0))


def build(w):
    hung(w)
    visitors(w)
    garden(w)
    shell(w)
    garage(w)
    country(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hung(w)
    visitors(w)
    garden(w)
    shell(w)
    garage(w)
    country(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bed")
    land.first(w, "cup", "cat", "lamp", "bath", "stove", "stairs", "hat", "arm", "man", "chair", "table", "sofa", "bed", "door", "sash", "pipe", "stack", "booth", "ramp", "car", "fence", "bush", "floor", "gable", "wall", "tile", "lawn", "shed", "tree", "window", "house", "roof", "field", "land", "core", "core")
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
    "whole": look(F * 640 + S * 760 + UP * 1010, UP * 620, 104, UP),
    "in": look(G(330, 330, 14), G(-60, 300, 0), 104, UP),
    "bed": look(G(160, 178, 40), G(-120, 190, 20), 108, UP),
    "sofa": look(G(150, 296, 74), G(-90, 335, 20), 108, UP),
    "garage": look(G(40, 100, -160), G(0, 130, -300), 104, UP),
    "far": look(-F * 760 + S * 800 + UP * 800, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Airyinhere", "cytoplasm": ("Pockets", "even"), "sky": "Soot"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Space", 4), ("Colinus", "Charge", 4), ("Micromys", "Time", 4), ("Meleagris", "Mass", 4), ("Myrmecobius", "Time", 4))]
HIVES = []
