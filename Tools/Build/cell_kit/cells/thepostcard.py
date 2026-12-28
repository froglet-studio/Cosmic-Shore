"""It is the picture on a postcard, and round the back somebody has written on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thepostcard"
SEED = 4654
NAME = "Wish You Were Here, Where Is the Tin Opener"
DESCRIPTION = "On the front it is very sunny and there is one donkey. If you go round the edge it is all white, and there are letters as high as houses. A man lives in the loop of the g. The stamp has a queen on it and she is not allowed to turn round. A postmark came down on Wednesday and it broke four windows. They have not put enough on the address. The people on the beach would like to know what it says about them. Fly over the sands, round the edge of the card, and down between the lines of the writing."
ORIGIN = {
    "maker": "somebody on their holidays",
    "today": "one postcard, and you can go round the back",
    "needs": "a tin opener",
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
    return R + 9


CW, CH0, CH1 = 700, 486, 990                                      # half across, and the bottom and the top of it


def K(x, y, off=0.0):
    """x across the card, y up it, off towards the people in front"""
    return UP * y + S * x + F * off


def inside(x, y):
    return math.hypot(x, y) < 1080 and math.hypot(x, y) > 474


def picture(x, y):
    """on the front it is very sunny"""
    if y < 590 + 9 * math.sin(x / 37):
        return C if int(x / 60 + 40) % 5 else W.BLUE
    if y < 716:
        return A if (int(y / 23) + int(x / 90 + 30)) % 4 else W.BLUE
    if math.hypot(x - 330, y - 868) < 62:
        return C
    if y < 716 + 74 * math.exp(-((x + 300) / 120) ** 2) + 42 * math.exp(-((x + 80) / 90) ** 2):
        return B
    if math.hypot((x + 60) / 2.3, y - 900) < 34 or math.hypot((x + 130) / 1.9, y - 876) < 27:
        return W.BLUE
    return None


def card(w):
    L = 31
    for i in range(int(2 * CW / L)):
        for j in range(int((CH1 - 20) / L)):
            x, y = -CW + L * (i + 0.5), 20 + L * (j + 0.5)
            if not inside(x, y):
                continue
            hue = picture(x, y)
            w.part = "front"
            if hue is not None:
                w.plate(K(x, y, 9), F, UP, (L * 0.96, 8, L * 0.96), hue)
            elif (i + j) % 2 == 0:
                w.plate(K(x, y, 9), F, UP, (L * 0.96, 8, L * 0.96), B if y > 860 and (i // 2 + j) % 3 == 0 else W.BLUE)
            if i % 2 == 0 and j % 2 == 0:
                w.part = "back"
                w.plate(K(x + L / 2, y + L / 2, -9), F, UP, (L * 1.93, 7, L * 1.93), W.BLUE)
    w.part = "edge"
    for i in range(46):
        x = -CW + 2 * CW * (i + 0.5) / 46
        for y in (CH1 + 2,):
            if math.hypot(x, y) < 1100:
                w.plate(K(x, y, 0), UP, S, (30, 9, 2 * CW / 46 * 0.94), W.BLUE if i % 2 else B)


FONT = {"W": ((0, 1, .25, 0), (.25, 0, .5, .7), (.5, .7, .75, 0), (.75, 0, 1, 1)), "I": ((.5, 0, .5, 1),), "S": ((1, 1, 0, 1), (0, 1, 0, .5), (0, .5, 1, .5), (1, .5, 1, 0), (1, 0, 0, 0)),
        "H": ((0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)), "Y": ((0, 1, .5, .5), (1, 1, .5, .5), (.5, .5, .5, 0)), "O": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)),
        "U": ((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 1, 1)), "E": ((0, 0, 0, 1), (0, 1, 1, 1), (0, .5, .8, .5), (0, 0, 1, 0)), "R": ((0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .5), (1, .5, 0, .5), (.3, .5, 1, 0))}


def KB(x, y, off=0.0):
    """the same, for somebody who has gone round the back"""
    return K(-x, y, off)


def letters(w):
    """as high as houses. From behind, so it goes the other way"""
    for text, x0, y0 in (("WISH", 480, 856), ("YOU", 480, 736), ("WERE", 520, 616)):
        for m, ch in enumerate(text):
            for a, b, c, e in FONT[ch]:
                p, q = KB(x0 - 104 * m - 74 * a, y0 + 92 * b, -30), KB(x0 - 104 * m - 74 * c, y0 + 92 * e, -30)
                n = max(1, round(float(np.linalg.norm(q - p)) / 30))
                for k in range(n):
                    w.part = "ink"
                    w.plate(p + (q - p) * (k + 0.5) / n, F, q - p, (15, 24, float(np.linalg.norm(q - p)) / n * 0.86), B if (m + k) % 4 else A)
    w.part = "line"                                               # they have not put enough on it
    for i in range(12):
        w.plate(KB(20, 520 + 38 * i, -17), F, UP, (7, 8, 35), C)
    for j in range(3):
        for i in range(7):
            w.plate(KB(-90 - 46 * i, 760 - 62 * j, -17), F, S, (7, 8, 43), C if j else W.BLUE)
    w.part = "tenant"                                             # there is somebody living in the o
    for x0, y0 in ((480 - 104 - 37, 742), (480 - 208 - 37, 742)):
        person(w, KB(x0, y0 + 6, -40), UP, -F, C, A, (0.6, 2.7), 0.62)
    w.part = "stamp"                                              # and she is not allowed to turn round
    cx, cy = -350, 880
    for i in range(5):
        for j in range(6):
            x, y = cx + 27 * (i - 2), cy + 27 * (j - 2.5)
            edge = i in (0, 4) or j in (0, 5)
            w.plate(KB(x, y, -20), F, UP, (25, 8, 25), W.BLUE if edge and (i + j) % 2 else B)
    for y, r in ((848, 26), (886, 19), (912, 15)):
        w.plate(KB(cx, y, -31), F, UP, (2 * r, 9, 34 if r != 19 else 36), C)
    for i in range(3):
        w.plate(KB(cx + 14 * (i - 1), 934, -31), F, UP, (9, 9, 17), C)
    w.part = "mark"                                               # it broke four windows
    for r in (62, 86):
        m = int(math.tau * r / 26)
        for i in range(m):
            a = math.tau * i / m
            o = UP * math.cos(a) + S * math.sin(a)
            w.plate(KB(-250, 850, -44) + o * r, F, np.cross(F, o), (9, 10, 24), A)
    for j in range(3):
        for i in range(8):
            w.plate(KB(-170 + 27 * i, 826 + 25 * j + 7 * math.sin(1.1 * i), -44), F, W.unit(-S + UP * 0.28 * math.cos(1.1 * i)), (8, 9, 25), A)


def beach(w):
    """and there is one donkey"""
    for i in range(23):
        t = 0.2 + 0.62 * ((i * 0.618) % 1)
        z = 440 * math.sin(2.4 * i)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 5)
        w.part = "tripper"
        person(w, c, d, W.unit(f * math.cos(i) + s * math.sin(i)), (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (0.6, 2.7) if i % 3 else (1.4, 1.4), 0.9)
        if i % 3 == 0:
            q = c + s * 46
            w.part = "shade"
            for h in range(2):
                w.plate(q + d * (18 + 40 * h), f, d, (6, 6, 39), W.BLUE)
            for h in range(6):
                a = math.tau * h / 6
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(q + d * 86 + o * 24, W.unit(d + o * 0.5), o, (25, 6, 37), B if h % 2 else C)
    p, d, f, s = at_(0.4, 40, 0)
    c = d * (rise(d) + 4)
    w.part = "donkey"
    for h in range(3):
        w.plate(c + d * 47 + s * (24 * h - 24), d, s, (31, 27, 23), B if h != 1 else W.BLUE)
    for x in (-28, 26):
        for e in (-1, 1):
            w.plate(c + s * x + f * 11 * e + d * 17, f, d, (9, 9, 31), W.BLUE)
    w.plate(c + d * 66 + s * 41, f, W.unit(d + s * 0.6), (16, 17, 32), B)
    w.plate(c + d * 80 + s * 61, d, W.unit(s - d * 0.4), (17, 16, 32), B)
    for e in (-1, 1):
        w.plate(c + d * 102 + s * 48 + f * 8 * e, s, W.unit(d + f * 0.3 * e), (7, 7, 28), C)
    hoop(w, c + d * 92 + s * 50, d, s, 15, 6, 15, 5, (C,), tilt=9)


def rest(w):
    def clear(d, x, z):
        return abs(d @ F) < 0.12 or d @ F > 0 and d @ UP > 0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * rise(d)
        if d @ F > 0:
            if d @ F > 0.8 or d @ UP < 0.1:                       # wish you were in this
                w.part = "wave"
                for i in range(3):
                    w.plate(c + s * (34 * i - 34) + d * 15, W.unit(d - f * 0.7), s, (25, 8, 33), W.BLUE if i == 1 else A)
            return
        if k % 3 == 0:                                            # somebody has put crosses
            w.part = "kiss"
            for e in (-1, 1):
                for h in (-1, 1):
                    w.plate(c + d * 47 + W.unit(d + s * e) * 27 * h, f, W.unit(d + s * e), (14, 14, 34), C if k % 2 else B)
            w.plate(c + d * 47, f, d, (15, 15, 15), C if k % 2 else B)
        else:
            w.part = "tenant"
            person(w, c + d * 4, d, f, (A, C, B)[k % 3], (B, A, C)[k % 3], (0.7, 2.6), 0.85)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ F > 0:
            if d @ F > 0.72 or d @ UP < 0.2:
                return ("sea", A if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
            return ("sand", C if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("paper", W.BLUE if h % 2 else B, (i + h) % 3 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C if int((lat + 2) * 5) % 2 else A, 0) if math.cos(q) > 0 else (W.BLUE if int((lat + 2) * 8) % 3 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    letters(w)
    beach(w)
    card(w)
    rest(w)
    core(w)
    air.fill(w, "letter", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "tenant", "tripper", "donkey", "shade", "mark", "stamp", "ink", "line", "kiss", "wave", "edge", "front", "back", "sea", "sand", "paper", "core", "core")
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
    "whole": look(F * 900 + UP * 720 + S * 260, UP * 660, 104, UP),
    "front": look(F * 470 + UP * 560 - S * 60, UP * 740 + S * 40, 106, UP),
    "back": look(-F * 620 + UP * 760, UP * 740, 106, UP),
    "word": look(-F * 250 + UP * 820 - S * 560, UP * 740 - S * 230, 106, UP),
    "stamp": look(-F * 260 + UP * 800 + S * 120, UP * 860 + S * 340, 104, UP),
    "edge": look(S * 820 + UP * 640 + F * 60, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Firstclasspost", "cytoplasm": ("Seafront", "even"), "sky": "Colony"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gurnard", "Charge", 4), ("Zanclus", "Mass", 4), ("Cowfish", "Time", 4), ("Remora", "Space", 4), ("Shark", "Charge", 2))]
HIVES = []
