"""A sleeping-car train being pushed, three coaches at a time, into the open front of a ship.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itgetsonaboat"
SEED = 4437
NAME = "You Can Stay in Bed for This Part"
DESCRIPTION = "There is some sea in the way, and nobody wanted to change. So the train gets on a boat. The ship puts her front up like a knight having a drink, and the rails on the shore meet the rails in the ship, and they push it on three coaches at a time, side by side. It is ten to four in the morning. Nearly everybody is asleep. Somebody in the second coach has just woken up and looked out of the window, and there is a wall, and it has a fish on it."
ORIGIN = {
    "maker": "a railway that did not see why it should stop",
    "today": "a ship with a front door, and some rails",
    "needs": "somebody who wakes up at the wrong moment",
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


DECK = 44.0
WIDE = 158.0
BOW, AFT = -10.0, 400.0


def rise(d):
    if d @ F > -0.06 and d @ UP > -0.2 or d @ F > 0.45:
        return R + 2 + 5 * math.sin(14 * (d @ S) + 6 * (d @ UP))  # the sea
    return table(d, 440, 1.0)


def coach(w, x, z, y, k, awake=False):
    w.part = "coach"
    hue = B if k % 3 else C
    for g in (-1, 1):
        for m in range(4):
            w.plate(G(x + 28 * (m - 1.5), y + 28, z + 27 * g), S, F, (28, 6, 26), hue if m % 3 else W.BLUE)
            if m < 3:
                w.plate(G(x + 28 * (m - 1), y + 53, z + 27 * g), S, UP, (6, 6, 22), hue)
        w.plate(G(x, y + 68, z + 27 * g), S, F, (8, 7, 112), W.BLUE)
        for m in range(2):
            w.plate(G(x + 56 * (m - 0.5), y + 81, z + 15 * g), W.unit(UP + S * 0.3 * g), F, (28, 6, 54), hue)
    for e in (-1, 1):
        w.plate(G(x + 57 * e, y + 41, z), F, UP, (45, 5, 46), hue)
    w.part = "bunk"
    for m in range(3):                                            # nearly everybody is asleep
        c = G(x + 34 * (m - 1), y + 34, z)
        if awake and m == 1:
            person(w, G(x, y + 14, z - 4), UP, -S, W.BLUE, C, (1.5, 1.9), 0.5)
            continue
        w.plate(c, UP, F, (30, 7, 28), W.BLUE)
        w.plate(c + UP * 7 + F * 8, UP, F, (12, 9, 10), C)
    w.part = "wheel"
    for g in (-1, 1):
        for e in (-38, -20, 20, 38):
            hoop(w, G(x + e, y + 8, z + 22 * g), S, UP, 8, 7, 6, 4, (A,))


def train(w):
    """three at a time, side by side"""
    k = 0
    for j, z in enumerate((-96, 0, 96)):
        for m in range((3, 2, 2)[j]):
            x = (332, 210, 268)[j] - 122 * m if j != 1 else 60 - 122 * m
            k += 1
            coach(w, x, z, DECK + 9, k, awake=(j == 2 and m == 1))
    w.part = "engine"
    x = -196
    for h in range(3):
        hoop(w, G(x - 6 - 27 * h, DECK + 46, 0), F, UP, 23, 11, 26, 6, (C,) if h % 2 == 0 else (W.BLUE, C))
    hoop(w, G(x - 60, DECK + 80, 0), UP, F, 9, 7, 26, 5, (B,), tilt=-0.2)
    for g in (-1, 1):
        w.plate(G(x + 20, DECK + 44, 25 * g), S, F, (54, 6, 34), C)
        for e in range(3):
            hoop(w, G(x - 58 + 34 * e, DECK + 16, 24 * g), S, UP, 14, 9, 7, 5, (A, A, W.BLUE))
    w.plate(G(x + 20, DECK + 76, 0), UP, F, (62, 7, 42), C)
    w.part = "smoke"
    for h in range(9):
        w.plate(G(x - 66 - 17 * h, DECK + 104 + 17 * h, 9 * math.sin(1.7 * h)), W.unit(UP + S * math.sin(h)), W.unit(F + UP * 0.4), (18 + 3 * h, 7, 24 + 3 * h), W.BLUE)
    person(w, G(-150, DECK - 8, 60), UP, F, B, C, (2.8, 0.6), 0.86)
    w.part = "lantern"
    hoop(w, G(-146, DECK + 92, 76), UP, F, 8, 6, 15, 4, (C,))
    person(w, G(-60, DECK - 8, -64), UP, W.unit(F + S * 0.4), A, C, (0.5, 2.0), 0.86)


def ship(w):
    w.part = "fish"                                               # there is a wall and it has a fish on it
    for g in (-1, 1):
        for k in range(3):
            c = G(80 + 120 * k, DECK + 62, (WIDE - 11) * g)
            for m in range(4):
                w.plate(c + F * 15 * (m - 1.5), S, UP, (14, 6, (14, 28, 30, 18)[m]), C)
            for m in (-1, 1):
                w.plate(c - F * 37 + UP * 8 * m, S, W.unit(-F + UP * m), (9, 6, 20), C)
    w.part = "side"
    n = 11
    for k in range(n):
        x = BOW + (AFT - BOW) * (k + 0.5) / n
        z = WIDE * (1 - 0.30 * max(0, (x - 300) / 100) ** 2)
        for h in range(5):
            for g in (-1, 1):
                w.plate(G(x, 2 + 40 * h, z * g), W.unit(S * g + F * 0.16 * max(0, (x - 300) / 50)), F, (39, 9, (AFT - BOW) / n * 0.97), (A, C, W.BLUE, W.BLUE, C)[h] if h != 3 or k % 2 else B)
    for h in range(5):
        for m in range(6):
            w.plate(G(AFT, 2 + 40 * h, 37 * (m - 2.5)), F, S, (39, 9, 36), (A, C, W.BLUE, W.BLUE, C)[h])
    w.part = "deck"
    for k in range(9):
        for m in range(6):
            w.plate(G(BOW + 24 + 43 * k, DECK - 6, 49 * (m - 2.5)), UP, F, (47, 7, 41), B if (k + m) % 2 else W.BLUE)
            if k > 0:
                w.plate(G(BOW + 24 + 43 * k, 186, 49 * (m - 2.5)), UP, F, (47, 7, 41), C if (k + m) % 3 else W.BLUE)
    w.part = "house_"
    for h in range(3):
        a0, a1, zz = 96 + 16 * h, 340 - 22 * h, 118 - 20 * h
        y = 212 + 42 * h
        m = 6
        for k in range(m):
            x = a0 + (a1 - a0) * (k + 0.5) / m
            for g in (-1, 1):
                w.plate(G(x, y, zz * g), S, F, (39, 7, (a1 - a0) / m * 0.95), W.BLUE if k % 2 else A)
        for k in range(5):
            z = 2 * zz * (k - 2) / 5
            w.plate(G(a0, y, z), F, S, (39, 7, 2 * zz / 5 * 0.95), A if h == 2 else W.BLUE)
            w.plate(G(a1, y, z), F, S, (39, 7, 2 * zz / 5 * 0.95), W.BLUE)
        for k in range(m):
            for j in range(3):
                w.plate(G(a0 + (a1 - a0) * (k + 0.5) / m, y + 22, 2 * zz * (j - 1) / 3), UP, F, (2 * zz / 3 * 0.95, 6, (a1 - a0) / m * 0.95), W.BLUE)
    w.part = "funnel"
    for z in (-34, 34):
        for h in range(3):
            hoop(w, G(250 + 6 * h, 356 + 34 * h, z), W.unit(UP + F * 0.16), F, 24, 10, 33, 8, (C,) if h != 1 else (B,), off=0.5 * (h % 2))
    w.part = "visor"                                              # like a knight having a drink
    q0 = 1.05
    p = G(BOW + 26, 196, 0)
    e1 = W.unit(-F * math.cos(q0) + UP * math.sin(q0))            # what used to point forwards
    e2 = W.unit(UP * math.cos(q0) + F * math.sin(q0))             # what used to point up
    for h in range(4):
        y = -188 + 44 * h
        reach = 96 + 22 * h
        m = 10
        for k in range(m):
            a = -math.pi / 2 + math.pi * (k + 0.5) / m
            v = W.unit(e1 * math.cos(a) / reach + S * math.sin(a) / WIDE)
            c = p + e2 * y + e1 * (26 + reach * math.cos(a)) + S * WIDE * math.sin(a)
            t = W.unit(-e1 * reach * math.sin(a) + S * WIDE * math.cos(a))
            long = math.hypot(reach * math.sin(a), WIDE * math.cos(a)) * math.pi / m
            w.plate(c, v, t, (42, 9, long * 0.98), (A, C, W.BLUE, C)[h])
    for g in (-1, 1):
        stick(w, G(BOW + 24, 196, (WIDE - 24) * g), p + e2 * -70 + e1 * 50 + S * (WIDE - 34) * g, 13, 13, B)


def shore(w):
    w.part = "rail"
    for z in (-96, 0, 96):
        for g in (-1, 1):
            for k in range(9):
                w.plate(G(BOW + 20 + 43 * k, DECK + 1, z + 21 * g), UP, F, (6, 7, 42), A)
            for k in range(8):                                    # they all come from the one line
                a, b = k / 8, (k + 1) / 8
                za, zb = z * (1 - smooth(0.1, 0.95, a)), z * (1 - smooth(0.1, 0.95, b))
                if z and a > 0.8:
                    continue
                stick(w, G(-20 - 350 * a, DECK + 1, za + 21 * g), G(-20 - 350 * b, DECK + 1, zb + 21 * g), 6, 6, A)
    w.part = "quay"
    for i in range(8):
        for k in range(11):
            x, z = -36 - 50 * i, 50 * (k - 5)
            if math.hypot(x, z) < 425:
                w.plate(G(x, DECK - 10, z), UP, F, (47, 9, 47), C if (i + k) % 3 else W.BLUE)
    for k in range(9):
        for h in range(2):
            w.plate(G(-14, 4 + 22 * h, 47 * (k - 4)), F, S, (21, 9, 45), B if (h + k) % 2 else W.BLUE)
    w.part = "crane"
    for g in (-1, 1):
        for h in range(5):
            w.plate(G(-90, DECK + 30 + 52 * h, 218 * g), S, UP, (22, 22, 50), B if h % 2 else C)
        stick(w, G(-90, DECK + 266, 218 * g), G(70, DECK + 330, 208 * g), 13, 11, B)
        hoop(w, G(-90, DECK + 286, 218 * g), UP, F, 12, 7, 20, 6, (C,), tilt=0.2)

    def clear(d, x, z):
        return d @ UP > 0.45

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if rise(d) < R + 9 and d @ F > -0.10:
            s = np.cross(d, f)
            w.part = "boat"                                       # small ones, keeping out of the way
            for i in range(5):
                a = 24 * (i - 2)
                y = 22 - 4 * (i - 2) ** 2
                for e in (-1, 1):
                    w.plate(c + f * a + s * e * y + d * 11, W.unit(s * e - d * 0.35 + f * 0.24 * (i - 2)), f, (24, 5, 23), (C, B)[k % 2])
            stick(w, c, c + d * 84, 6, 5, W.BLUE)
            for h in range(3):
                w.plate(c + d * (24 + 21 * h) + f * (18 - 5 * h), s, d, (34 - 10 * h, 4, 20), (B, C)[k % 2])
            return
        home(w, d, f, (W.BLUE, B)[k % 2], C, 1.1, 1 + k % 3, A)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ F > -0.06 and d @ UP > -0.2 or d @ F > 0.45:
            return ("sea", A if (i + h) % 6 else W.BLUE, (i + h) % 5 == 0, 0)
        return ("land", C if d @ S > 0 else B, (i + h) % 2 == 0 and d @ UP < 0.4, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    train(w)
    ship(w)
    shore(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    train(w)
    ship(w)
    shore(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "lantern", "hat", "arm", "man", "bunk", "wheel", "engine", "coach", "smoke", "fish", "rail", "visor", "funnel", "side", "deck", "house_", "crane", "quay", "boat", "window", "house", "roof", "sea", "land", "core", "core")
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
    "whole": look(-F * 760 + S * 560 + UP * 1010, UP * 600, 104, UP),
    "mouth": look(G(-330, 190, 60), G(120, 110, 0), 104, UP),
    "in": look(G(20, 150, 50), G(330, 100, -20), 104, UP),
    "aft": look(G(384, 158, 60), G(60, 90, -20), 104, UP),
    "visor": look(G(-190, 120, -300), G(20, 230, 0), 104, UP),
    "far": look(F * 960 - S * 560 + UP * 760, UP * 540, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Twentymattresses", "cytoplasm": ("Seafront", "even"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpanishDancer", "Charge", 4), ("SeaDragon", "Time", 4), ("Porpita", "Mass", 4), ("Mola", "Space", 2), ("FeatherStar", "Charge", 4))]
HIVES = []
