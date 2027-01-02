"""A hill having its winter coat taken off, by a lot of people who have found the buttons.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theycomeofflikeajumper"
SEED = 4625
NAME = "It Has Got Another One Underneath"
DESCRIPTION = "It is on from November and it does up at the front. You want to start at the top. There are eleven buttons and they are all snow, and the last one is always stiff, and then everybody takes a sleeve and leans. It comes away in one piece if you are lucky. Underneath it is all green, and rather creased, and there is a cow that was put away in October. They fold it. It takes them until June. Fly in under the coat where it has come off the shoulder, and down the front between the buttons."
ORIGIN = {
    "maker": "whoever did it up in November",
    "today": "one coat, eleven buttons",
    "needs": "somewhere to put it until October",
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


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def rise(d):
    return table(d, 420, 1.1)


WIDE, HIGH = 306, 432


def hill(q, v, out=0.0):
    """a place on it, v from the top to the bottom, q round from the front, and which way is out"""
    r = WIDE * v * (1 + 0.06 * math.sin(3 * q + 1))
    y = HIGH * (0.5 + 0.5 * math.cos(math.pi * min(1.0, v) ** 1.1))
    o = F * math.cos(q) + S * math.sin(q)
    n = W.unit(UP * (0.45 + 0.9 * abs(v - 0.55)) + o * math.sin(math.pi * min(1, max(0.06, v))) * 1.1)
    return G(0, y, 0) + o * r + n * out, n, o


def open_(v, e):
    """how far it has come undone, on each side"""
    return 0.16 + (0.62 if e < 0 else 0.4) * smooth(1.0, 0.1, v) + 0.12


def coat(w):
    N = 12
    for i in range(N):
        v = 0.07 + 0.91 * (i + 0.5) / N
        r = WIDE * v
        m = max(6, int(math.tau * r / 44))
        for j in range(m):
            q = -math.pi + math.tau * (j + 0.5) / m
            e = 1 if q > 0 else -1
            a = abs(q)
            if a < open_(v, e):
                continue
            loose = smooth(1.5, 0.3, a) * smooth(1.05, 0.2, v)    # it has come off the shoulder
            out = 24 + (150 if e < 0 else 74) * loose
            p, n, o = hill(q, v, out)
            p = p - UP * 34 * loose
            t = np.cross(UP, o)
            n = W.unit(n + t * e * 0.5 * loose)
            edge = a < open_(v, e) + 44 / max(r, 30)
            w.part = "edge" if edge else "coat"
            w.plate(p, n, W.unit(np.cross(n, UP) + n * 1e-3) if False else W.unit(t - n * (t @ n)), (HIGH / N * 1.22, 13, math.tau * r / m * (0.95 + 0.2 * loose)), C if edge else (W.BLUE if (i + 2 * j) % 5 else A))


def grass(w):
    N = 11
    for i in range(N):
        v = 0.05 + 0.97 * (i + 0.5) / N
        r = WIDE * v
        m = max(5, int(math.tau * r / 50))
        for j in range(m):
            q = -math.pi + math.tau * (j + 0.5 * (i % 2)) / m
            if abs(q) > 1.5:
                continue                                          # you will have to wait for the rest
            p, n, o = hill(q, v, 0)
            t = np.cross(UP, o)
            w.part = "grass"
            w.plate(p, W.unit(n + UP * 0.2 * math.sin(5 * i + j)), W.unit(t - n * (t @ n)), (HIGH / N * 1.2, 12, math.tau * r / m * 0.94), (A, A, B, A, C)[(2 * i + 3 * j) % 5])
    w.part = "tree"
    for i in range(17):
        v = 0.34 + 0.6 * ((i * 0.618) % 1)
        q = 0.5 * math.sin(2.4 * i) * (0.5 + 0.6 * v) if i % 2 else -0.62 * math.sin(1.7 * i) * (1.1 - v * 0.4)
        if abs(q) > open_(v, 1 if q > 0 else -1) - 0.05:
            continue
        p, n, o = hill(q, v, 7)
        w.plate(p + UP * 12, o, UP, (8, 8, 22), C)
        for h in range(2):
            hoop(w, p + UP * (30 + 18 * h), UP, o, 18 - 8 * h, 6 - h, 20, 6, (B, B, W.BLUE), tilt=0.7)


def buttons(w):
    for i in range(11):                                           # the last one is always stiff
        v = 0.12 + 0.082 * i
        done = i > 7
        q = 0 if done else open_(v, 1) + 0.03
        p, n, o = hill(q, v, 40 if done else 92 * smooth(1.05, 0.2, v) + 30)
        w.part = "button"
        g = W.unit(UP - n * (UP @ n))
        hoop(w, p, n, g, 17, 9, 13, 10, (C, C, W.BLUE))
        for e in (-1, 1):
            w.plate(p + np.cross(n, g) * 5 * e, n, g, (6, 7, 6), B)
        if done:
            w.part = "edge"
            for e in (-1, 1):
                w.plate(p - n * 13 + np.cross(n, g) * 27 * e, n, g, (22, 9, 36), W.BLUE)
        elif i % 2 == 0:
            w.part = "undoer"                                     # and they have found them
            person(w, hill(q - 0.22, v + 0.06, 6)[0], W.unit(UP + n * 0.3), np.cross(UP, o), (A, B, C)[i % 3], C, (2.0, 1.7), 0.72)


def sleeves(w):
    """then everybody takes one of these and leans"""
    n = 0
    for e in (-1, 1):
        a = hill(1.25 * e, 0.42, 60 if e < 0 else 40)[0]
        end = G(120, 70, e * 432)
        P = []
        for i in range(12):
            t = i / 11
            P.append(a + (end - a) * t - UP * 74 * math.sin(math.pi * t) + F * 24 * math.sin(3 * t))
        for i in range(11):
            v = W.unit(P[i + 1] - P[i])
            u = W.unit(UP - v * (UP @ v))
            w.part = "coat" if i < 10 else "edge"
            hoop(w, (P[i] + P[i + 1]) / 2, v, u, 47 - 1.5 * i, 9, np.linalg.norm(P[i + 1] - P[i]) * 1.02, 10, (C,) if i == 10 else (W.BLUE, W.BLUE, A), off=0.5 * (i % 2))
        w.part = "puller"
        for i in range(12):
            q = P[5 + i // 2]
            side = 1 if i % 2 else -1
            x = q @ F + side * 66
            z = q @ S
            c = W.unit(G(x, 0, z))
            c = c * (rise(c) + 4)
            n += 1
            person(w, c, W.unit(UP + S * e * 0.4), -S * e, (C, A, B)[n % 3], (B, C, W.BLUE)[n % 3], (2.0, 2.0), 0.92)
    w.part = "cow"                                                # that was put away in October
    p, nn, o = hill(-0.05, 0.62, 9)
    f, s = S, -F
    for h in range(3):
        hoop(w, p + UP * 46 + f * (23 * h - 23), f, UP, 20, 8, 23, 9, (W.BLUE, C, W.BLUE))
    for x in (-23, 23):
        for g in (-1, 1):
            w.plate(p + f * x + F * 10 * g + UP * 14, f, UP, (9, 9, 27), W.BLUE)
    w.plate(p + f * 50 + UP * 60, f, W.unit(f - UP * 0.6), (18, 17, 31), C)
    for g in (-1, 1):
        w.plate(p + f * 38 + F * 15 * g + UP * 76, f, W.unit(F * g + UP), (5, 5, 16), W.BLUE)


def folded(w):
    w.part = "fold"                                               # these are off the small ones
    for k, (x, z) in enumerate(((330, -210), (350, 196), (-120, -400), (-150, 396))):
        c = G(x, 0, z)
        for h in range(5):
            for i in (-1, 1):
                for j in (-1, 1):
                    w.plate(c + UP * (12 + 17 * h) + F * 27 * i + S * 34 * j, W.unit(UP + S * 0.03 * h), S, (51, 13, 65), W.BLUE if (h + k) % 3 else A)
            w.plate(c + UP * (12 + 17 * h) + F * 58, F, S, (13, 9, 126), C if h % 2 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 4 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 4 % 3], (W.BLUE, B, C)[k // 4 % 3], 1.05, 1 + k % 3 % 2, C if k // 4 % 3 != 1 else A)
            return
        c = d * rise(d)
        if k % 4 == 2:                                            # and these have still got theirs on
            w.part = "small"
            for h in range(4):
                r = 58 * (1 - h / 4.4) ** 0.8
                hoop(w, c + d * (13 + 22 * h), d, f, r, max(5, int(math.tau * r / 38)), 26, 11, (W.BLUE, W.BLUE, A) if k % 8 == 2 else (A, B, A), tilt=0.7)
            w.part = "button"
            for h in range(3):
                hoop(w, c + d * (20 + 22 * h) + f * (62 - 13 * h), W.unit(f + d * 0.5), d, 7, 6, 7, 6, (C,))
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE), tilt=0.75)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        if d @ F > 0.12 and d @ UP > 0.3:
            return ("land", (A, B, A, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("land", (W.BLUE, A, W.BLUE, C, B)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 2) * 5) % 2 else C) if abs(math.atan2(math.sin(q), math.cos(q))) < 0.7 else (W.BLUE if int((lat + 2) * 4) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    buttons(w)
    coat(w)
    sleeves(w)
    grass(w)
    folded(w)
    core(w)
    air.fill(w, "scissors", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "undoer", "cow", "button", "puller", "edge", "tree", "coat", "fold", "small", "grass", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 960 + S * 300 + UP * 820, UP * 640, 104, UP),
    "shoulder": look(G(330, 330, -230), G(60, 290, -60), 106, UP),
    "under": look(hill(-0.75, 0.55, 62)[0], hill(-1.5, 0.3, 40)[0], 108, UP),
    "sleeve": look(G(330, 170, -330), G(40, 200, -200), 104, UP),
    "buttons": look(G(380, 330, 150), G(110, 250, 10), 104, UP),
    "far": look(-F * 640 - S * 760 + UP * 840, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Onlyforaminute", "cytoplasm": ("Snowflake", "clumps"), "sky": "Frost"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Casuarius", "Space", 2), ("Lampris", "Time", 4), ("Skunk", "Mass", 2), ("Butterfly", "Time", 3), ("LaceBug", "Charge", 4))]
HIVES = []
