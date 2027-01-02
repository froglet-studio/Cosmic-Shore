"""A whole wooden ship being pulled down a beach by a thousand people, who have never seen it wet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyisonarope"
SEED = 4618
NAME = "It Has Not Been Wet Yet"
DESCRIPTION = "It took nine years and they built it at the top because that is where the trees were. Nobody thought about it until Thursday. So there are logs under it, and grease, and everybody in the town has got hold of a rope, and the school has as well, and there is a man on the front with a drum. It goes about a foot. Then they all sit down. The sea has come up a bit to have a look. Fly down the side of it between the ropes, to the water."
ORIGIN = {
    "maker": "nine years, and nobody thought",
    "today": "one ship, and all of the grease",
    "needs": "the sea to come up a bit",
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
    return table(d, 400, 1.15) + 5 * math.sin(12 * (d @ X)) * math.cos(9 * (d @ Z)) * smooth(0.75, 0.55, d @ UP)


KEEL = 44


def beam(x, h):
    """half as wide as it is, at x along it, h from 0 at the bottom to 1"""
    u = x / 345
    end = 1 - max(0.0, u) ** 2.6 - 0.62 * max(0.0, -u) ** 4
    return max(4.0, 112 * end * (0.16 + 0.84 * h ** 0.55))


def sheer(x):
    return 168 + 62 * (x / 345) ** 2


def ship(w):
    N, H = 19, 6
    for e in (-1, 1):
        for i in range(N):
            x = -334 + 668 * (i + 0.5) / N
            for h in range(H):
                q = (h + 0.5) / H
                y = KEEL + sheer(x) * q
                b = beam(x, q)
                sl = (beam(x + 8, q) - beam(x - 8, q)) / 16
                up = (beam(x, min(1, q + 0.08)) - beam(x, max(0.0, q - 0.08))) / (sheer(x) * 0.16)
                if h == 4 and i % 3 == 1 and 2 < i < 16:
                    w.part = "gun"                                # they have not got any yet
                    w.plate(G(x, y, e * (b + 9)), S, F, (24, 7, 24), W.BLUE)
                w.part = "hull"
                n = W.unit(S * e - F * sl - UP * up)
                a = W.unit(F + S * e * sl)
                a = W.unit(a - n * (a @ n))
                w.plate(G(x, y, e * b), n, a, (sheer(x) / H * 1.02 * math.hypot(1, up), 11, 668 / N * 0.97 * math.hypot(1, sl)), (C, C, C, W.BLUE, C, B)[h] if (i + h) % 6 else B)
    w.part = "keel"
    for i in range(17):
        w.plate(G(-330 + 41 * i, KEEL - 7, 0), UP, F, (15, 12, 39), B)
    w.part = "deck"
    for i in range(15):
        x = -300 + 41 * i
        b = beam(x, 0.86)
        for j in (-1, 0, 1):
            if j == 0 and i in (4, 5, 9, 10):
                continue                                          # you can go down there
            w.plate(G(x, KEEL + sheer(x) * 0.84, j * b * 0.64), UP, F, (b * 0.6, 8, 39), W.BLUE if (i + j) % 3 else A)
    w.part = "stem"                                               # the front of it
    for h in range(8):
        w.plate(G(345 + 8 * h - 6, KEEL + 30 * h, 0), F, W.unit(UP + F * 0.27), (17, 19, 31), B)
    for h in range(5):
        w.plate(G(404 + 29 * h, KEEL + 214 + 17 * h, 0), UP, W.unit(F + UP * 0.6), (14, 14, 32), C)
    w.part = "lady"                                               # she has never seen it either
    person(w, G(418, KEEL + 128, 0), W.unit(UP + F * 0.5), W.unit(F - UP * 0.5), A, C, (0.6, 0.6), 0.95)
    w.part = "mast"
    for x, high in ((-190, 6), (10, 8), (190, 6)):
        for h in range(high):
            w.plate(G(x, KEEL + 172 + 42 * h, 0), F, UP, (19 - h, 19 - h, 40), C if h % 3 else W.BLUE)
        y = KEEL + 150 + 42 * (high - 1)
        for j in range(5):
            w.plate(G(x + 13, y, (j - 2) * 41), UP, S, (10, 10, 39), B)
        hoop(w, G(x, KEEL + 180 + 42 * high, 0), UP, F, 15, 7, 13, 6, (A,), tilt=-0.3)
    w.part = "stern"
    for h in range(4):
        for j in range(3):
            w.plate(G(-345 - 5 * h, KEEL + 76 + 42 * h, (j - 1) * 44), F, S, (39, 11, 42), C if (h + j) % 2 else (A if h > 1 else B))


def slip(w):
    w.part = "roller"                                             # so there are logs under it
    for i in range(16):
        x = -300 + 48 * i
        hz = 108 if i % 3 else 126
        d = W.unit(G(x, 0, 0))
        for j in range(5):
            z = (j - 2) * hz / 2.4
            for q in range(3):
                a = math.tau * q / 3 + i
                o = F * math.cos(a) + UP * math.sin(a)
                if x < 440:
                    w.plate(G(x, 14, z) + o * 7, o, S, (17, 7, hz / 2.4 * 0.95), C if j in (0, 4) else B)
    w.part = "prop"
    for i in range(6):
        for e in (-1, 1):
            x = -250 + 96 * i
            stick(w, G(x, 6, e * 196), G(x, KEEL + 120, e * (beam(x, 0.7) + 12)), 12, 12, W.BLUE)


def ropes(w):
    """and the school has as well"""
    n = 0
    for k in range(9):
        a = (k - 4) * 0.19
        start = G(330 - 7 * abs(k - 4), KEEL + 96, (k - 4) * 9)
        last = None
        for i in range(12):
            t = 0.72 + 0.078 * i
            z = (k - 4) * (24 + 5.5 * i)
            p, d, f, s = at_(t, z, 0)
            c = d * (rise(d) + 3)
            hand = c + d * 58
            w.part = "rope"
            if last is None:
                for j in range(4):
                    stick(w, start + (hand - start) * j / 4, start + (hand - start) * (j + 1) / 4, 8, 8, W.BLUE)
            else:
                stick(w, last, hand, 8, 8, W.BLUE if i % 3 else C)
            last = hand
            n += 1
            w.part = "hauler"
            school = k in (0, 8)
            person(w, c + s * 15 * (1 if i % 2 else -1), W.unit(d + f * 0.42), -f if i % 4 else f, (B, C, A)[(n * 5 + k) % 3] if not school else A, (C, A, B)[n % 3], (1.5, 1.5), 0.58 if school else 0.9)
    w.part = "drum"                                               # a man on the front
    c = G(268, KEEL + sheer(268) * 0.87, 0)
    person(w, c, UP, F, B, C, (2.4, 1.4), 1.0)
    hoop(w, c + F * 38 + UP * 28, UP, F, 20, 8, 15, 32, (C, W.BLUE), tilt=0)
    w.part = "pusher"
    for i in range(9):
        z = -160 + 40 * i
        person(w, G(-388 - 9 * (i % 2), 5, z), W.unit(UP + F * 0.35), F, (C, A, B)[i % 3], (W.BLUE, C, A)[i % 3], (1.6, 1.6), 0.95)
    for i in range(8):                                            # and grease
        e = 1 if i % 2 else -1
        x = -260 + 74 * i
        person(w, G(x, 5, 236 * e), W.unit(UP - S * e * 0.2), -S * e, (A, C, B)[i % 3], (B, W.BLUE, C)[i % 3], (1.2, 1.6), 0.9)
        w.part = "bucket"
        hoop(w, G(x + 34, 16, 224 * e), UP, F, 12, 7, 23, 6, (A, C), tilt=-0.2)
        w.part = "pusher"


def shore(w):
    w.part = "wave"                                               # it has come up to have a look
    for r in range(4):
        for i in range(13):
            z = -390 + 65 * i
            t = 1.78 + 0.15 * r + 0.035 * math.sin(0.02 * z + r)
            p, d, f, s = at_(t, z, 0)
            c = d * (rise(d) + 15)
            w.plate(c, W.unit(d - f * (0.7 - 0.1 * r)), s, (34 - 4 * r, 8, 58), A if r else W.BLUE)
            if r == 0:
                w.plate(c + d * 19 - f * 9, W.unit(d + f * 0.5), s, (17, 6, 52), W.BLUE)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.55 or 0 < t < 1.75 and abs(z) < 420

    def put(k, d, x, z):
        t = math.atan2(d @ F, d @ UP)
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        s = np.cross(d, f)
        if 1.7 < t < 2.9 and abs(d @ S) < 0.8:
            w.part = "fish"                                       # they have come to see as well
            v = W.unit(f * math.cos(k) + s * math.sin(k))
            w.plate(c + d * 17 + v * 14, W.unit(np.cross(d, v)), v, (22, 13, 26), C)
            w.plate(c + d * 17 - v * 12, W.unit(np.cross(d, v)), v, (24, 13, 24), W.BLUE)
            w.plate(c + d * 17 - v * 34, W.unit(np.cross(d, v)), d, (17, 6, 32), C)
            return
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 1.0, 1 + k % 2, C if k // 3 % 3 != 1 else A)
        elif k % 3 == 1:                                          # that is where the trees were
            w.part = "stump"
            hoop(w, c + d * 11, d, f, 15, 7, 22, 8, (C,), tilt=-0.2)
            w.plate(c + d * 20, d, f, (18, 6, 18), W.BLUE)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h in range(3):
                hoop(w, c + d * (36 + 25 * h), d, f, (26, 18, 8)[h], (7, 6, 4)[h], 27, 7, (B, B, W.BLUE), tilt=0.75)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if t > 1.78 and abs(d @ S) < 0.9 or t < -2.95:
            return ("sea", (A, A, B, W.BLUE)[(i + h // 2) % 4], (i + h) % 2 == 0, 0)
        if t > -0.95 and abs(d @ S) < 0.86:
            return ("sand", (C, W.BLUE, C, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("land", (B, A, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int(q * 5 + lat * 3) % 2 else (B if lat < 0 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ropes(w)
    ship(w)
    slip(w)
    shore(w)
    core(w)
    air.fill(w, "sledge", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "lady", "drum", "bucket", "rope", "hauler", "pusher", "gun", "mast", "stem", "stern", "roller", "prop", "keel", "deck", "hull", "wave", "fish", "window", "door", "house", "roof", "tree", "stump", "sand", "sea", "land", "core", "core")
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
    "whole": look(F * 1010 + S * 460 + UP * 760, UP * 460 + F * 120, 104, UP),
    "side": look(G(-330, 130, 270), G(120, 130, 150), 106, UP),
    "front": look(at_(1.25, 60, 210)[0], G(300, 170, 0), 104, at_(0.9)[1]),
    "deck": look(G(-280, 330, 30), G(200, 220, 0), 104, UP),
    "sea": look(at_(2.1, -170, 260)[0], at_(1.3, 0, 60)[0], 104, at_(1.7)[1]),
    "far": look(-F * 900 - S * 420 + UP * 900, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisallintheneck", "cytoplasm": ("Seafront", "even"), "sky": "Tissue"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Time", 2), ("Gurnard", "Space", 4), ("Pagurus", "Mass", 4), ("Fregata", "Charge", 4), ("Megaptera", "Mass", 2))]
HIVES = []
