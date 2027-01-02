"""A post office for messages in bottles, where somebody has to read them all.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyallsaypleasehelp"
SEED = 4611
NAME = "Most of Them Say Please Help"
DESCRIPTION = "They come in on the tide, about four thousand a day, and down a chute, and a lady takes out the corks. There are nine heaps. Please help is the biggest. Then there is wish you were here, and hello, and one heap for the children, which gets done first. The answers go out on the evening tide. One man has written every week for thirty years, and they have told him that there is a boat on Tuesdays, and he says he knows. Fly up the chute with the bottles, and in at the neck of one."
ORIGIN = {
    "maker": "whoever threw the first one in",
    "today": "one large bottle, and what is in it",
    "needs": "more ladies",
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
    return table(d, 380, 1.2) + smooth(0.8, 0.5, d @ UP) * 9 * math.sin(9 * (d @ X)) * math.cos(8 * (d @ Z))


MID = 196                                                         # how high the middle of the big one is


def hull(x):
    """how fat it is, from the bottom of it to the neck"""
    if x < -330:
        return 176 - 40 * smooth(-330, -372, x)
    return 176 - 116 * smooth(205, 318, x) + (12 if x > 412 else 0)


def bottle(w):
    n = 21
    for i in range(n):
        x = -372 + 40 * i
        r = hull(x)
        m = int(math.tau * r / 46)
        dr = (hull(x + 5) - hull(x - 5)) / 10
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            o = UP * math.cos(q) + S * math.sin(q)
            label = -190 < x < 130 and 0.75 < q < 2.35
            w.part = "label" if label else "glass"
            if not label and (i * 5 + j * 3) % 7 in (0, 3) and x < 330:
                continue                                          # you can see in
            if label:
                line = i % 2 == 0 and int(q * 9) % 3 == 0
                hue = W.BLUE if line else C
            else:
                hue = A if (i + j) % 3 else W.BLUE
            w.plate(G(x, MID, 0) + o * r, W.unit(o - F * dr), W.unit(F + o * dr), (math.tau * r / m * 0.95, 9, 38), hue)
    w.part = "glass"                                              # and the bottom of it goes in, as they do
    for h, r in ((0, 112), (1, 74), (2, 36)):
        m = int(math.tau * r / 40)
        for j in range(m):
            q = math.tau * j / m
            o = UP * math.cos(q) + S * math.sin(q)
            w.plate(G(-374 + 15 * h, MID, 0) + o * r, F, np.cross(F, o), (36, 9, math.tau * r / m * 0.93), W.BLUE if j % 2 else A)
    w.part = "cork"                                               # this is the door
    for h in range(3):
        hoop(w, G(462, 40, 190) + W.unit(F + S * 0.4) * 30 * h, W.unit(F + S * 0.4), UP, 52, 9, 29, 14, (C, C, B))


FL = 96


def office(w):
    w.part = "floor"
    for i in range(15):
        for j in range(5):
            w.plate(G(-320 + 40 * i, FL - 8, -96 + 48 * j), UP, F, (46, 11, 38), B if (i + j) % 2 else W.BLUE)
    n = 0
    for k in range(9):                                            # there are nine heaps
        x = -270 + 58 * k
        e = 1 if k % 2 else -1
        big = 1.35 if k == 4 else 0.8 + 0.06 * (k % 3)
        c = G(x, FL, 78 * e)
        hue = (C, A, B, C, C, B, A, C, B)[k]
        w.part = "scroll"
        for h in range(5):
            r = (38 - 8 * h) * big
            m = max(1, int(math.tau * r / 17))
            for j in range(m):
                q = math.tau * (j + 0.4 * h) / m + k
                o = F * math.cos(q) + S * math.sin(q)
                w.plate(c + o * r + UP * (9 + 15 * h) * big, W.unit(UP + o * 0.4), W.unit(np.cross(UP, o) + UP * 0.25 * math.sin(3 * j)), (10, 10, 25), hue if j % 3 else W.BLUE)
        w.part = "lady"                                           # they do the children first
        person(w, G(x + 26, FL, 22 * e), UP, S * e, (A, B, C)[k % 3], (C, W.BLUE, B)[k % 3], (1.3, 1.5), 0.86)
        person(w, G(x - 14, FL, -72 * e), UP, W.unit(F * (-1) ** k + S * e * 0.3), (B, C, A)[k % 3], W.BLUE, (1.5, 1.2) if k % 3 else (0.5, 2.4), 0.8)
    w.part = "lamp"
    for i in range(5):
        c = G(-250 + 104 * i, 296, 0)
        for h in range(2):
            w.plate(c + UP * (18 + 26 * h), F, UP, (5, 5, 24), W.BLUE)
        hoop(w, c, UP, F, 17, 7, 14, 6, (C,), tilt=-0.5)
    w.part = "hole"                                               # one for every beach
    for a in range(-4, 5):
        for b in range(-1, 5):
            y, z = 30 * b + 116, 31 * a
            if math.hypot(y - 90, z) > 142 or y > 250:
                continue
            c = G(-322, y + 10, z)
            w.plate(c, F, S, (5, 22, 29), C)
            w.plate(c + UP * 14 - S * 14, F, UP, (5, 22, 26), C)
            if (a * 3 + b) % 3:
                w.plate(c + UP * 12 + F * 8, UP, F, (10, 10, 22), W.BLUE if (a + b) % 2 else A)


def small(w, c, f, u, k, hue, full=True):
    """an ordinary one"""
    u = W.unit(u - f * (u @ f))
    for x, r in ((-26, 15), (-4, 16), (18, 13)):
        hoop(w, c + f * x * k, f, u, r * k, 7, 21 * k, 5, (hue, W.BLUE, hue), tilt=0 if x < 18 else -0.35)
    w.plate(c + f * 41 * k, u, f, (11 * k, 11 * k, 24 * k), hue)
    w.plate(c + f * 58 * k, u, f, (9 * k, 9 * k, 10 * k), C)
    if full:
        w.plate(c - f * 6 * k, u, W.unit(f + u * 0.2), (11 * k, 11 * k, 36 * k), W.BLUE)


def chute(w):
    """they come in on the tide"""
    P = [G(424 + 24 * i, 172 - 15 * i - 0.35 * i * i, 0) for i in range(12)]
    w.part = "chute"
    for i in range(11):
        a, b = P[i], P[i + 1]
        v = W.unit(b - a)
        u = W.unit(np.cross(v, S))
        u = u if u @ UP > 0 else -u
        for j in range(5):
            q = (j - 2) * 0.62
            o = -u * math.cos(q) + S * math.sin(q)
            w.plate((a + b) / 2 + o * 62, o, v, (36, 9, np.linalg.norm(b - a) * 0.95), (C, B, C, B, C)[j] if i % 3 else W.BLUE)
    w.part = "bottle"
    for i in range(5):
        a = P[1 + 2 * i] if i < 5 else P[-1]
        v = W.unit(P[2 + 2 * i] - P[1 + 2 * i])
        small(w, a + UP * -22, -v, UP, 0.95, A)
    w.part = "lady"
    person(w, G(436, 6, -120), UP, W.unit(S - F * 0.2), C, A, (1.7, 2.4), 1.05)


def sea(w):
    isle = at_(2.7, 30)[1]                                        # he has written every week
    def clear(d, x, z):
        return d @ UP > 0.7 or d @ isle > 0.93 or d @ at_(1.0)[1] > 0.96

    def put(k, d, x, z):
        f = turned(d, UP * math.cos(2.4 * k) + F * math.sin(2.4 * k) + S * 0.4)
        c = d * (rise(d) + 16)
        if k % 11 == 0:
            w.part = "boat"
            s = np.cross(d, f)
            for h in range(6):
                x = -70 + 28 * h
                half = 26 * (1 - (abs(x) / 100) ** 2.4)
                w.plate(c + f * x, d, f, (half * 1.5, 8, 27), W.BLUE)
                for e in (-1, 1):
                    w.plate(c + f * x + s * e * half + d * 15, W.unit(s * e - d * 0.45), f, (27, 8, 27), C)
            w.part = "lady"
            person(w, c + d * 5, d, f, B, A, (1.5, 2.2), 0.8)
            return
        w.part = "bottle"
        small(w, c + d * 7, W.unit(f + d * (0.35 if k % 2 else 0.8)), d, 1.15, (A, B, A, C)[k % 4])
    spread(w, 150, clear, put)
    f = turned(isle, UP)
    s = np.cross(isle, f)
    c = isle * (rise(isle) - 4)
    w.part = "isle"
    for h in range(3):
        hoop(w, c + isle * 17 * h, isle, f, 88 - 27 * h, 13 - 3 * h, 34, 14, (C, C, W.BLUE), tilt=1.1)
    w.plate(c + isle * 44, isle, f, (54, 14, 54), C)
    w.part = "palm"
    for h in range(5):
        w.plate(c + isle * (64 + 33 * h) + f * (-24 + 3 * h * h), s, W.unit(isle + f * 0.2 * h), (12, 12, 32), B)
    for j in range(7):
        a = math.tau * j / 7
        o = f * math.cos(a) + s * math.sin(a)
        for h in range(3):
            w.plate(c + isle * (222 - 13 * h * h) + f * 30 + o * (20 + 27 * h), W.unit(isle + o * 0.5 * h), W.unit(o - isle * 0.45 * h), (20 - 4 * h, 6, 28), A)
    w.part = "writer"
    person(w, c + isle * 51 + f * 26, isle, f, W.BLUE, C, (1.3, 1.6), 0.95)

    def paint(d, i, h):
        if d @ UP > 0.79:
            return ("shore", (C, W.BLUE, C, B)[(i + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("sea", (B, A, W.BLUE, B, C)[(i + h // 2) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int((lat + 2) * 6) + int(q * 3)) % 3 else (W.BLUE if int(q * 7) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    office(w)
    chute(w)
    bottle(w)
    sea(w)
    core(w)
    air.fill(w, "letter", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "lady", "writer", "scroll", "hole", "lamp", "bottle", "cork", "label", "glass", "chute", "floor", "palm", "boat", "isle", "shore", "sea", "core", "core")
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
    "whole": look(F * 760 + S * 760 + UP * 900, UP * 620, 104, UP),
    "neck": look(G(560, 170, 40), G(330, 190, 0), 104, UP),
    "inside": look(G(270, 210, 0), G(-200, 170, 0), 108, UP),
    "back": look(G(-250, 230, -20), G(200, 180, 10), 108, UP),
    "isle": look(at_(2.25, -110, 190)[0], at_(2.7, 30, 100)[0], 104, at_(2.5)[1]),
    "far": look(-F * 700 + S * 860 + UP * 820, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Firstclasspost", "cytoplasm": ("Bubbles", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Space", 4), ("Axolotl", "Mass", 2), ("Hymenocera", "Charge", 4), ("Aurelia", "Time", 4), ("Balistoides", "Time", 4))]
HIVES = []
