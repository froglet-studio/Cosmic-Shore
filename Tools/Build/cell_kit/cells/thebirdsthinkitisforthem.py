"""A palace with onion domes, in the middle of a flat place, with every wall covered in corn on the cob.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thebirdsthinkitisforthem"
SEED = 4389
NAME = "The Birds Think It Is for Them"
DESCRIPTION = "It is not painted. Every bit of colour that you can see is a cob of corn, sawn in half and nailed on, and there are two hundred and seventy five thousand of them. There is a picture of a horse and a picture of a cow and a picture of a man with a plough. In the autumn they pull it all off and do some different ones. Nobody has explained to the birds that it is art."
ORIGIN = {
    "maker": "a town with a lot of corn and nobody coming to look at it",
    "today": "two hundred and seventy five thousand cobs",
    "needs": "a new lot of pictures every year",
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


HORSE = ("................",
         "..........##....",
         ".........####...",
         "........###o##..",
         ".#.....####.##..",
         "#.########......",
         "#.########......",
         ".#########......",
         "..##....##......",
         "..#.#..#.#......",
         "..#.#..#.#......")
COW = ("................",
       "............o..o",
       ".............##.",
       ".############o##",
       "#.##oo#####o##..",
       "#.##oo##oo##....",
       "#.######oo##....",
       "..##########....",
       "..##.oo..##.....",
       "..##.....##.....",
       "..##.....##.....")
MAN = (".....o..........",
       "...ooooo........",
       "....###.........",
       "....###.........",
       "..#######.......",
       ".##.###.##......",
       "....###..#ooo...",
       "...####.....oo..",
       "...#.##......oo.",
       "..##..#.....ooo.",
       "..#...##...oooo.")
WIDE, DEEP, TALL = 196.0, 84.0, 134.0


def rise(d):
    return table(d, 330, 0.98)


def picture(w, rows, c, n, size, back, front, spare):
    """all of it is corn"""
    right = np.cross(UP, -n)
    m = len(rows[0])
    w.part = "cob"
    for h, row in enumerate(rows):
        for i, x in enumerate(row):
            hue = front if x == "#" else spare if x == "o" else back
            p = c + right * size * (i - (m - 1) / 2) + UP * size * ((len(rows) - 1) / 2 - h)
            v = UP if (i + h) % 2 else right                      # they put them on both ways
            w.plate(p, n, v, (size * 0.86, 6, size * 0.92), hue)


def onion(w, c, r, a, b):
    # and these are sweetcorn
    rows = ((0.62, 0.10, -0.75), (0.93, 0.38, -0.35), (1.0, 0.74, 0.10), (0.84, 1.10, 0.55), (0.54, 1.44, 0.72), (0.26, 1.78, 0.55))
    w.part = "dome"
    for h, (k, y, t) in enumerate(rows):
        hoop(w, c + UP * r * y, UP, F, r * k, max(7, int(15 * k)), r * 0.40, 8, (a, a, b) if h % 2 else (a, b, a), off=0.5 * (h % 2), tilt=t)
    w.part = "spike"
    stick(w, c + UP * r * 1.98, c + UP * r * 2.75, 6, 6, W.BLUE)


def palace(w):
    for g in (-1, 1):
        n = S * g
        for k, art in enumerate((HORSE, MAN, COW) if g > 0 else (COW, HORSE, MAN)):
            right = np.cross(UP, -n)
            back, front, spare = ((A, C, W.BLUE), (B, C, W.BLUE), (A, B, C))[k]
            picture(w, art, G(0, 80, DEEP * g) + right * 126 * (k - 1), n, 7.4, back, front, spare)
        w.part = "column"
        for k in range(4):                                        # four of them that did not get sawn in half
            for h in range(4):
                hoop(w, G(126 * (k - 1.5), 16 + 31 * h, (DEEP + 5) * g), UP, F, 11 - (h == 3) * 3, 7, 30, 5, (C, C, W.BLUE) if h % 2 else (C,), off=0.5 * (h % 2))
        w.part = "door"
        for k in range(3):
            w.plate(G(126 * (k - 1), 18, DEEP * g), n, UP, (74, 7, 30), W.BLUE)
        w.part = "end"
        for h in range(4):
            for m in range(3):
                w.plate(G(WIDE * g, 18 + 33 * h, 54 * (m - 1)), F, S, (31, 8, 52), (B, C, A)[(h + m) % 3])
    w.part = "top"
    for k in range(5):
        w.plate(G(78 * (k - 2), TALL + 6, 0), UP, S, (75, 8, 2 * DEEP - 14), B)
    for g in (-1, 1):
        w.part = "edge"
        for k in range(11):
            w.plate(G(36 * (k - 5), TALL + 15, (DEEP + 1) * g), S, UP, (24, 7, 23), C if k % 2 else B)
    w.part = "neck"
    for x, r, tall in ((0, 50, 62), (-142, 31, 34), (142, 31, 34)):
        for h in range(2):
            hoop(w, G(x, TALL + 12 + tall * (0.25 + 0.5 * h), 0), UP, F, r * 0.72, 9, tall / 2 * 0.95, 7, (B, W.BLUE))
        onion(w, G(x, TALL + 12 + tall, 0), r, C, W.BLUE if x else A)
        w.part = "neck"
    for gx in (-1, 1):
        for gz in (-1, 1):
            w.part = "minaret"
            for h in range(7):
                hoop(w, G(226 * gx, 16 + 31 * h, 112 * gz), UP, F, 17 - 0.9 * h, 8, 30, 6, (B, B, W.BLUE) if h % 2 else (A, A, W.BLUE), off=0.5 * (h % 2))
            w.plate(G(226 * gx, 226, 112 * gz), UP, F, (46, 7, 46), C)
            onion(w, G(226 * gx, 230, 112 * gz), 17, C, W.BLUE)
            w.part = "flag"
            w.plate(G(226 * gx, 296, 112 * gz + 19), F, S, (17, 4, 27), A)


def birds(w):
    n = 0
    for k in range(34):
        n += 1
        if k < 14:                                                # sitting down to it
            p = G(36 * (k % 11 - 5) + 7, TALL + 37 + 0.1 * k, (DEEP + 1) * (1 if k % 2 else -1))
            f = W.unit(F * math.cos(2.1 * k) + S * math.sin(2.1 * k))
            w.part = "bird"
            w.plate(p, UP, f, (10, 11, 21), W.BLUE if k % 3 else B)
            w.plate(p + f * 10 + UP * 9, UP, f, (7, 7, 9), W.BLUE)
            continue
        q = math.tau * (k - 14) / 20
        r = 250 + 46 * math.sin(3.1 * k)
        p = G(r * math.cos(q), 214 + 74 * math.sin(2.3 * k), 0.8 * r * math.sin(q))
        f = W.unit(F * -math.sin(q) + S * math.cos(q) - UP * 0.15)
        s = np.cross(UP, f)
        w.part = "bird"
        w.plate(p, UP, f, (9, 9, 30), W.BLUE)
        for g in (-1, 1):
            v = W.unit(s * g + UP * (0.7 if k % 2 else -0.2))
            w.plate(p + v * 22, W.unit(np.cross(v, f)), v, (15, 3.5, 34), W.BLUE if k % 4 else B)
        w.part = "seed"                                           # got one
        w.plate(p + f * 23, f, UP, (7, 7, 12), C)


def men(w):
    for k, (x, y) in enumerate(((-92, 62), (32, 84), (152, 44))):  # this year's are not quite finished
        w.part = "ladder"
        for g in (-1, 1):
            stick(w, G(x + 11 * g, 2, 158), G(x + 11 * g, y + 34, 158 - (y + 34) * 0.36), 4, 4, W.BLUE)
        for m in range(int(y / 15)):
            w.plate(G(x, 12 + 15 * m, 158 - (12 + 15 * m) * 0.36), S, F, (3.5, 3.5, 19), W.BLUE)
        person(w, G(x, y - 14, 172 - (y - 14) * 0.36), UP, -S, (A, C, B)[k], C, (2.2, 1.4), 0.62)
    c = G(-40, 0, 232)
    w.part = "cart"
    w.plate(c + UP * 22, UP, F, (56, 6, 150), B)
    for g in (-1, 1):
        w.plate(c + UP * 36 + S * 30 * g, S, F, (24, 5, 150), B)
        w.plate(c + UP * 36 + F * 77 * g, F, S, (24, 5, 54), B)
        for m in (-1, 1):
            hoop(w, c + UP * 13 + S * 37 * g + F * 46 * m, S, UP, 11, 7, 9, 4, (W.BLUE,))
    w.part = "seed"
    for i in range(8):
        for j in range(3):
            w.plate(c + UP * (46 + 9 * (j == 1) + 3 * math.sin(i)) + F * 17 * (i - 3.5) + S * 17 * (j - 1), UP, W.unit(S + F * math.sin(3 * i + j)), (12, 12, 15), C)
    w.part = "tractor"
    w.plate(c + F * 122 + UP * 30, UP, F, (26, 24, 48), A)
    w.plate(c + F * 102 + UP * 56, UP, F, (30, 26, 21), A)
    for g in (-1, 1):
        hoop(w, c + F * 102 + UP * 21 + S * 25 * g, S, UP, 18, 9, 10, 5, (B,))
        hoop(w, c + F * 142 + UP * 13 + S * 19 * g, S, UP, 10, 7, 8, 4, (B,))
    for k in range(12):                                           # and they have come a long way to see it
        x = -250 + 43 * k + 8 * math.sin(3 * k)
        person(w, G(x, 3, 292 + 14 * math.sin(2 * k)), UP, -S, (A, B, C, W.BLUE)[k % 4], (C, W.BLUE)[k % 2], ((0.4, 2.4), (0.5, 0.5), (2.2, 2.2))[k % 3], 0.72)


def corn(w):
    def clear(d, x, z):
        return d @ UP > 0.54 or abs(d @ F) < 0.07

    def put(k, d, x, z):
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        w.part = "stalk"
        stick(w, c, c + d * 92, 7, 7, A)
        w.part = "leaf"
        for m in range(4):
            v = W.unit((f if m % 2 else s) * (1 if m < 2 else -1) + d * 0.9)
            w.plate(c + d * (22 + 15 * m) + v * 27, W.unit(np.cross(v, np.cross(d, v))), v, (11, 4, 45), A)
        w.part = "ear"
        hoop(w, c + d * 70 + s * 14, W.unit(d + s * 0.3), f, 6.5, 6, 32, 4, (C,))
        w.part = "tassel"
        for g in (-1, 1):
            v = W.unit(d + f * 0.45 * g)
            w.plate(c + d * 94 + v * 14, s, v, (4, 4, 25), C)
    spread(w, 260, clear, put)
    for g in (-1, 1):                                             # there is nothing else for forty miles
        for k in range(3):
            d = W.unit(UP * math.cos(1.45 + 0.5 * k) + S * g * math.sin(1.45 + 0.5 * k))
            home(w, d, turned(d, F), W.BLUE, B, 0.9, 1, C)


def plain(w):
    def paint(d, i, h):
        if d @ UP > 0.54:
            return ("land", B if (i + h) % 4 else W.BLUE, False, 0)
        if abs(d @ F) < 0.07:
            return ("land", W.BLUE, False, 0)                     # this is the road out
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", A if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    palace(w)
    birds(w)
    men(w)
    corn(w)
    plain(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    palace(w)
    birds(w)
    men(w)
    corn(w)
    plain(w)
    core(w)
    air.fill(w, "candle", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "hat", "head", "arm", "man", "seed", "bird", "ladder", "cob", "spike", "dome", "flag", "column", "edge", "minaret", "neck", "door", "end", "top", "tractor", "cart", "stalk", "ear", "tassel", "leaf", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 560 + S * 960 + UP * 960, UP * 560, 104, UP),
    "front": look(G(60, 120, 330), G(0, 130, 84), 104, UP),
    "horse": look(G(-150, 92, 176), G(-90, 84, 84), 104, UP),
    "domes": look(G(-262, 300, 150), G(20, 190, 0), 104, UP),
    "corn": look(W.unit(UP * 0.02 + F * 0.9 + S * 0.16) * (R + 124), W.unit(UP * 0.42 + F * 0.8 + S * 0.05) * (R + 84), 104, F),
    "far": look(-F * 860 - S * 700 + UP * 620, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Threewishes", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Equus", "Time", 2), ("StagBeetle", "Mass", 4), ("Spirobranchus", "Charge", 4), ("Wasp", "Space", 4), ("Helix", "Space", 4))]
HIVES = []
