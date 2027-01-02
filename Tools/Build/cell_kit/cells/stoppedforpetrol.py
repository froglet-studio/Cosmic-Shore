"""A long road round a big dry country, with a gigantic pineapple beside it, and then a gigantic prawn.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stoppedforpetrol"
SEED = 4178
NAME = "We Only Stopped for Petrol"
DESCRIPTION = "It is six hundred kilometres to the next town, so you need a reason to pull over in this one. That is why they built the pineapple. It is as high as five floors and you can go up the inside and look out at the top. So the next town built a prawn, and the one after that built a sheep with a shop in it, and a guitar, and a banana that you can walk through. There are a hundred and fifty of them now and there is an argument going on about who has got the biggest potato. We have been in the car since Tuesday. Go along the road behind the caravans, and stop at every single one."
ORIGIN = {
    "maker": "a road, and nothing whatever beside it",
    "today": "a town that wanted somebody to stop",
    "needs": "a bigger potato",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.23], [0.92, -0.03, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
N = 6


def ring(w, c, u, a, r, n, wide, thick, cols, tilt=0.0, off=0.0):
    """a hoop of plates round u. Most things are made of these"""
    b = np.cross(u, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(c + o * r, W.unit(o + u * tilt), W.unit(np.cross(u, o)), (wide, thick, math.tau * r / n * 0.94), cols[j % len(cols)])


def base(i, y):
    b = LEAD + math.tau * i / N
    d = at(b, y)
    f = turned(d, at(b, 0.0) - d)                                 # it looks at the road
    return d, f, np.cross(d, f)


def pineapple(w, d, f, s):
    c = d * R
    for h in range(7):
        t = (h + 0.5) / 7
        r = 74 * math.sqrt(max(0.05, 1 - (2 * t - 0.92) ** 2 * 0.86))
        w.part = "pineapple"
        ring(w, c + d * (18 + 34 * h), d, f, r, 10, 31, 15, (C, W.BLUE) if h % 2 else (C, C), 1.3 * (t - 0.45), 0.5 * (h % 2))
    for h in range(3):
        for j in range(7):
            g = math.tau * (j + 0.5 * h) / 7
            o = f * math.cos(g) + s * math.sin(g)
            v = W.unit(o * (1.15 - 0.45 * h) + d)
            w.part = "crown"
            w.plate(c + d * (258 + 24 * h) + o * (30 - 7 * h) + v * 20, W.unit(np.cross(v, np.cross(d, o))), v, (21, 6, 58), A)


def prawn(w, d, f, s):
    c = d * (R + 150)
    for i in range(11):                                           # curled over, about to jump in the pan
        g = -0.9 + 0.36 * i
        o = s * math.cos(g) + d * math.sin(g)
        t = np.cross(f, o)
        r = 36 - 2.1 * i
        w.part = "prawn"
        for j in range(5):
            a = math.pi * (j - 2) / 4.4
            q = o * math.cos(a) + f * math.sin(a)
            w.plate(c + o * 96 + q * r, q, t, (r * 0.66, 9, 32), C if i % 2 else A)
        if 1 < i < 9:
            for m in (-1, 1):
                w.part = "leg"
                w.plate(c + o * (70 - 1 * i) + f * m * 17, f, W.unit(-o + f * m * 0.3), (7, 7, 38), W.BLUE)
    g = -0.9 + 0.36 * 11.3
    o = s * math.cos(g) + d * math.sin(g)
    t = np.cross(f, o)
    for m in (-1, 0, 1):
        w.part = "tail"
        w.plate(c + o * 96 + t * 22 + f * m * 20, W.unit(o + f * m * 0.3), W.unit(t + f * m * 0.6), (21, 7, 48), C)
    o = s * math.cos(-0.9) + d * math.sin(-0.9)
    t = -np.cross(f, o)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(c + o * 118 + t * 30 + f * m * 33, f, t, (22, 20, 22), W.BLUE)
        w.part = "feeler"
        p = c + o * 104 + t * 34 + f * m * 14
        for i in range(5):
            v = W.unit(t * (1 - 0.45 * i) + o * 0.55 * i + d * 0.42 * i + f * m * 0.25)
            w.plate(p + v * 20, W.unit(np.cross(v, f)), v, (6, 6, 40), A)
            p = p + v * 42


def sheep(w, d, f, s):
    c = d * (R + 128)
    for h in range(5):
        x = (h - 2) * 40
        r = 74 - 7 * abs(h - 2)
        w.part = "wool"
        ring(w, c + s * x, s, d, r, 10, 37, 20 + 8 * (h % 2), (W.BLUE, W.BLUE, B), 0, 0.5 * (h % 2))
    for a in (-1, 1):
        for m in (-1, 1):
            for h in range(2):
                w.part = "leg"
                w.plate(d * (R + 18 + 36 * h) + s * a * 60 + f * m * 32, f, d, (21, 21, 34), B)
    for i in range(3):
        w.part = "face"
        w.plate(c + s * (116 + 21 * i) + d * (44 - 11 * i), s, d, (50 - 8 * i, 19, 52 - 8 * i), B)
    for m in (-1, 1):
        w.plate(c + s * 108 + d * 62 + f * m * 42, d, W.unit(f * m - d * 0.4), (17, 8, 38), B)
        w.part = "eye"
        w.plate(c + s * 136 + d * 50 + f * m * 26, f, s, (13, 7, 13), A)
    w.part = "door"                                               # the shop is in there
    w.plate(c + f * 92 - d * 22, f, d, (42, 8, 62), C)


def guitar(w, d, f, s):
    c = d * R
    for z, r in ((62, 68), (152, 50)):
        n = 12 if r > 60 else 10
        for j in range(n):
            g = math.tau * (j + 0.5) / n
            o = d * math.cos(g) + s * math.sin(g)
            if (z < 100) == (o @ d > 0.85):
                continue
            w.part = "guitar"
            w.plate(c + d * z + o * r, o, f, (math.tau * r / n * 0.94, 9, 46), B)
        for m in (-1, 1):
            for j in range(3):
                x = (j - 1) * r * 0.62
                w.part = "front"
                w.plate(c + d * z + s * x + f * m * 24, f, d, (r * 0.58, 7, 2 * math.sqrt(r * r - x * x) * 0.84), C)
    w.part = "hole"
    w.plate(c + d * 142 + f * 31, f, W.unit(d + s), (36, 6, 36), W.BLUE)
    for h in range(6):
        w.part = "neck"
        w.plate(c + d * (220 + 31 * h) + f * 20, f, d, (25, 13, 29), W.BLUE if h % 2 else B)
    w.plate(c + d * 416 + f * 17, W.unit(f + d * 0.2), d, (40, 13, 46), A)
    for j in range(3):
        for h in range(8):
            w.part = "string"
            w.plate(c + d * (72 + 41 * h) + f * 36 + s * (j - 1) * 8, f, d, (3, 3, 39), W.BLUE)


def banana(w, d, f, s):
    c = d * (R + 330)
    for i in range(10):                                           # you can walk through this one
        g = -math.pi / 2 + (i - 4.5) * 0.205
        o = s * math.cos(g) + d * math.sin(g)
        t = np.cross(f, o)
        r = 46 * math.sqrt(max(0.12, 1 - ((i - 4.5) / 5.1) ** 2))
        w.part = "banana"
        for j in range(6):
            a = math.tau * j / 6
            q = o * math.cos(a) + f * math.sin(a)
            w.plate(c + o * 262 + q * r, q, t, (r * 0.98, 9, 53), C if j else W.BLUE)
    for m in (-1, 1):
        g = -math.pi / 2 + m * 1.12
        o = s * math.cos(g) + d * math.sin(g)
        w.part = "stalk"
        w.plate(c + o * 262, o, np.cross(f, o), (18, 18, 38), B)


def potato(w, d, f, s):
    c = d * (R + 88)
    for h in range(6):
        x = (h - 2.5) * 38
        r = 82 * math.sqrt(max(0.1, 1 - ((h - 2.6) / 3.3) ** 2)) * (1 + 0.06 * (-1) ** h)
        w.part = "potato"
        ring(w, c + s * x, W.unit(s + d * 0.16), d, r, 10, 37, 13, (B, B, W.BLUE), 0, 0.5 * (h % 2))
    for i in range(3):                                            # the biggest. This is a matter of opinion
        w.part = "ribbon"
        w.plate(c + d * (108 + 13 * i) + s * 6, d, W.unit(f + s * (i - 1)), (13, 9, 64), A)


def things(w):
    makers = (pineapple, prawn, sheep, guitar, banana, potato)
    for i in range(N):
        m = 1 if i % 2 else -1
        d, f, s = base(i, m * 0.50)
        makers[i](w, d, f, s)
        for k in range(4):                                        # and a sign, in case you have missed it
            e = at(LEAD + math.tau * i / N - 0.27, m * 0.33)
            g = turned(e, at(LEAD + math.tau * i / N - 0.6) - e)
            q = np.cross(e, g)
            w.part = "sign"
            if k < 2:
                w.plate(e * (R + 26) + q * (k * 2 - 1) * 26, g, e, (8, 8, 52), W.BLUE)
            else:
                w.plate(e * (R + 66 + 33 * (k - 2)), g, q, (30, 8, 84), A if k == 2 else C)


def cars(w):
    for i in range(13):
        p, u, f, s = seat(LEAD + 0.22 + math.tau * i / 13, -0.045)
        col = (C, A, B)[i % 3]
        w.part = "car"
        w.plate(p + u * 17, u, f, (38, 18, 76), col)
        w.plate(p + u * 35 - f * 6, u, f, (34, 16, 42), W.BLUE)
        for a in (-1, 1):
            for m in (-1, 1):
                w.part = "wheel"
                w.plate(p + u * 9 + f * a * 24 + s * m * 22, s, f, (17, 6, 17), W.BLUE)
        w.part = "luggage"
        w.plate(p + u * 48 - f * 6, u, f, (28, 9, 34), (A, B, C)[i % 3])
        if i % 2 == 0:                                            # and the caravan
            q = p - f * 84
            w.part = "caravan"
            for m in (-1, 1):
                w.plate(q + u * 34 + s * m * 23, s, f, (44, 7, 70), W.BLUE)
                w.plate(q + u * 40 + s * m * 28, s, f, (15, 4, 40), A)
            w.plate(q + u * 60, u, f, (52, 8, 74), col)
            w.plate(q + u * 34 - f * 36, f, s, (44, 7, 40), W.BLUE)
            w.plate(q + u * 34 + f * 36, f, s, (44, 7, 40), W.BLUE)


def looking(w):
    k = 0
    for i in range(N):
        m = 1 if i % 2 else -1
        for j in range(7):
            b = LEAD + math.tau * i / N + (j - 3) * 0.085
            if j == 3:
                continue
            e = at(b, m * (0.235 + 0.03 * (j % 2)))
            g = turned(e, UP * m)
            k += 1
            person(w, e * (R + 3), e, g, (A, C, B)[k % 3], (C, A, W.BLUE)[k % 3], ((0.6, 2.6), (0.6, 0.6), (2.4, 2.4))[k % 3], 0.62)


def country(w):
    HERE.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        if abs(q) < 0.32 or any(e @ v > math.cos(0.24) for v in HERE):
            continue
        if any(e @ at(LEAD + math.tau * i / N, (1 if i % 2 else -1) * 0.5) > math.cos(0.52) for i in range(N)):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP)
        s = np.cross(e, f)
        c = e * (R + 1)
        for j in range(8):                                        # spinifex, mostly
            g = math.tau * j / 8 + n
            o = f * math.cos(g) + s * math.sin(g)
            v = W.unit(o + e * (1.3 if j % 2 else 0.7))
            w.part = "bush"
            w.plate(c + o * 33 + v * 24, W.unit(np.cross(v, np.cross(e, o))), v, (15, 6, 50), A if n % 2 else B)

    def paint(e, i, h):
        q = lat(e)
        if abs(q) < 0.115:
            return ("road", W.BLUE, False, 0)
        return ("dirt", (C, W.BLUE, B, W.BLUE)[(i // 2 + h) % 4], abs(q) > 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cars(w)
    things(w)
    looking(w)
    country(w)
    core(w)
    air.fill(w, "bottle", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "eye", "string", "feeler", "luggage", "wheel", "car", "caravan", "ribbon", "crown", "tail", "leg", "face", "door", "hole", "front", "neck", "guitar", "stalk", "prawn", "pineapple", "wool", "banana", "potato", "sign", "bush", "road", "dirt", "core")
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
    "whole": look(at(LEAD + 0.55, 0.30, 1130), at(LEAD + 0.52, 0.0, 520), 104, at(LEAD)),
    "road": look(at(LEAD - 0.62, 0.05, 610), at(LEAD + 0.1, -0.02, 590), 104, at(LEAD - 0.3)),
    "prawn": look(at(LEAD + 0.62, 0.02, 640), at(LEAD + 1.05, 0.50, 610), 104, at(LEAD + 1.0)),
    "guitar": look(at(LEAD + 2.55, -0.10, 640), at(LEAD + 3.14, 0.42, 650), 104, at(LEAD + 3.0)),
    "sheep": look(at(LEAD + 1.72, 0.06, 640), at(LEAD + 2.09, -0.48, 600), 104, at(LEAD + 2.0)),
    "far": look(at(LEAD + 3.7, 0.42, 1130), at(LEAD + 3.65, 0.0, 520), 104, at(LEAD + 3.2)),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Middleoftheroad", "cytoplasm": ("Tropics", "even"), "sky": "Saguaro"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Space", 4), ("Harvestman", "Charge", 4), ("Dryocopus", "Time", 4), ("Gallus", "Mass", 4), ("Earwig", "Space", 4))]
HIVES = []
