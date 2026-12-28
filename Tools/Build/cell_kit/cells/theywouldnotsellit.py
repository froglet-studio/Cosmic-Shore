"""A small house on a hill of its own in the middle of an enormous hole, with a motorway going round it on both sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theywouldnotsellit"
SEED = 4210
NAME = "They Would Not Sell It"
DESCRIPTION = "A small house on a hill of its own in the middle of an enormous hole, with a motorway going round it on both sides. Everybody else took the money. The diggers dug where they were allowed to, and stopped at the garden fence, and now it takes a ladder to get to the front door. There is washing out, and the cabbages are doing very well."
ORIGIN = {
    "maker": "everybody else, who took the money",
    "today": "two people, and some cabbages",
    "needs": "a longer ladder",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


HILL = 196.0


def rise(d):
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    if d @ UP > 0:
        x, z = d @ F * R, d @ S * R
        q = max(abs(x) / 104, abs(z) / 92)
        if q < 1:
            return R + HILL + 5                                   # exactly up to the fence
        if q < 1.32:
            return R + HILL * (1.32 - q) / 0.32
    edge = 0.70 + 0.04 * math.sin(3 * math.atan2(d @ S, d @ F))
    if road(d) < 0.15:
        return R - 6
    q = min(1.0, max(0.0, (r - edge) / 0.10))
    q = 0.42 * (q > 0.05) + 0.58 * (q > 0.75)                     # in two big steps
    return R - 6 + 104 * q * (1 if r < 2.0 else max(0.0, 1 - (r - 2.0) / 0.6)) + (9 * math.sin(5 * d @ F + 3 * d @ S) if r > edge else 0)


def side(t):
    # both ways round
    q = math.atan2(math.sin(t), math.cos(t))
    return 46 + 132 * math.exp(-(q / 0.36) ** 2)


def road(d):
    t = math.atan2(d @ F, d @ UP)
    z = math.asin(max(-1.0, min(1.0, d @ S)))
    return max(0.0, abs(abs(z) - side(t) / R) - 0.02) if abs(z) > side(t) / R else abs(abs(z) - side(t) / R) * (1 if abs(math.atan2(math.sin(t), math.cos(t))) < 0.5 else 0)


def home(w):
    c = UP * (R + HILL + 8)

    def at(x, z, y):
        return c + F * x + S * z + UP * y
    w.part = "house"
    for m in (-1, 1):
        for i in range(3):
            w.plate(at((i - 1) * 37, m * 44, 34), S * m, UP, (35, 10, 66), C)
            for y in (0, 1):
                w.plate(at((i - 1) * 40, m * (33 - 27 * y), 82 + 23 * y), W.unit(UP + S * m * 0.9), F, (35, 9, 38), B if (i + y) % 2 else W.BLUE)
        for i in range(2):
            w.plate(at(m * 53, (i - 0.5) * 40, 34), F * m, UP, (38, 10, 66), C)
        w.plate(at(m * 53, 0, 82), F * m, S, (24, 9, 52), C)
        w.plate(at(m * 53, 0, 103), F * m, S, (16, 9, 26), C)
    w.part = "pane"
    for x, z, n in ((60, -20, F), (60, 21, F), (-60, 0, -F), (-26, 51, S), (26, 51, S), (-26, -51, -S), (26, -51, -S)):
        w.plate(at(x, z, 38), n, UP, (20, 8, 25), A)
    w.plate(at(60, 0, 26), F, UP, (17, 8, 46), B)
    w.part = "house"
    for i in range(3):
        w.plate(at(-30, 24, 104 + 19 * i), S, UP, (17, 17, 18), B)
    w.part = "smoke"
    for i in range(7):
        w.plate(at(-30 - 10 * i, 24 + 8 * math.sin(i), 168 + 23 * i), W.unit(UP + F * math.sin(2 * i)), S, (17 + 3 * i, 8, 19 + 3 * i), W.BLUE)
    w.part = "fence"
    for i in range(14):
        for m in (-1, 1):
            w.plate(at(-98 + 15.1 * i, m * 87, 14), S, UP, (9, 6, 30), W.BLUE)
            if i < 12:
                w.plate(at(m * 99, -82 + 14.9 * i, 14), F, UP, (9, 6, 30), W.BLUE) if not (m > 0 and i in (5, 6)) else None
    w.part = "cabbage"                                            # doing very well
    for i in range(4):
        for m in (-1, 1):
            for j in range(2):
                p = at(-80 + 27 * i, m * (62 + 14 * j), 6)
                w.plate(p, UP, F, (12, 11, 13), A)
    w.part = "wash"
    p, q = at(84, -72, 72), at(84, 76, 72)
    for e in (p, q):
        w.plate(e - UP * 32, F, UP, (7, 7, 72), B)
    for i in range(7):
        z = p + (q - p) * (i + 0.5) / 7
        w.plate(z - UP * (12 + 3 * (i % 2)), W.unit(F + UP * 0.25 * math.sin(i)), UP, (17, 6, 27 + 5 * (i % 3)), (A, W.BLUE, B, C, W.BLUE, A, B)[i])
        w.plate(z + UP * 4, F, S, (5, 5, 20), W.BLUE)
    person(w, at(76, 16, 0), UP, F, B, A, (0.6, 0.6), 0.60)
    person(w, at(80, -30, 0), UP, F, A, W.BLUE, (2.5, 1.9), 0.60)     # that is a rolling pin
    # to the front door
    foot = UP * (R - 2) + F * 158 + S * 0
    top = at(112, 0, 6)
    v = top - foot
    w.part = "ladder"
    for m in (-1, 1):
        for i in range(4):
            stick(w, foot + v * i / 4 + S * m * 15, foot + v * (i + 0.97) / 4 + S * m * 15, 7, 7, A)
    for i in range(12):
        w.plate(foot + v * (i + 0.5) / 12, W.unit(np.cross(v, S)), S, (6, 6, 27), A)
    person(w, foot + v * 0.42 + F * 13, W.unit(v), -F, C, B, (2.4, 2.4), 0.58)     # the postman
    for i in range(3):                                            # from the council, with a letter
        e = UP * R + F * (212 + 17 * i) + S * (i - 1) * 40
        d = W.unit(e)
        person(w, d * (R - 5), d, turned(d, -F), (W.BLUE, B, W.BLUE)[i], C, ((2.5, 1.3), (0.4, 1.6), (0.3, 0.3))[i], 0.66)


def motorway(w):
    for m in (-1, 1):
        n = 72
        for i in range(n):
            t = math.tau * (i + 0.5) / n
            p, q = run(t - 0.044, m * side(t - 0.044), 9), run(t + 0.044, m * side(t + 0.044), 9)
            d, v = W.unit(p + q), q - p
            s = np.cross(d, W.unit(v))
            w.part = "road"
            w.plate((p + q) / 2, d, W.unit(v), (72, 11, np.linalg.norm(v) * 0.96), W.BLUE)
            if i % 2:
                w.part = "line"
                w.plate((p + q) / 2 + d * 8, d, W.unit(v), (6, 7, 21), A)
            w.part = "rail"
            w.plate((p + q) / 2 + s * m * 40 + d * 13, s, W.unit(v), (13, 6, np.linalg.norm(v) * 0.95), C if i % 4 else B)
        k = 34
        for i in range(k):                                        # nobody knows how to feel about it
            t = math.tau * (i + 0.5 * (m > 0) + 0.25 * math.sin(3 * i)) / k
            f = (run(t + 0.02, m * side(t + 0.02)) - run(t - 0.02, m * side(t - 0.02))) * m
            f = W.unit(f)
            c = run(t, m * (side(t) + 16 * (1 if i % 3 else -1)), 16)
            d = W.unit(c)
            long = 72 if i % 7 == 3 else 34
            col = (B, C, A, C, B)[i % 5]
            w.part = "car"
            w.plate(c + d * 9, d, f, (25, 14, long), col)
            w.plate(c + d * (32 if long > 50 else 23) - f * (6 if long < 50 else 9), d, f, (22, 32 if long > 50 else 13, 19 if long < 50 else 50), W.BLUE if long > 50 else A)
            if long > 50:
                w.plate(c + d * 25 + f * 27, d, f, (23, 20, 16), col)


def digger(w, c, d, f, k, n):
    # they stopped at the fence. They were told to
    s = np.cross(d, f)
    w.part = "digger"
    for m in (-1, 1):
        w.plate(c + (s * m * 27 + d * 11) * k, s, f, (22 * k, 15 * k, 78 * k), B)
        for x in (-34, 34):
            w.plate(c + (s * m * 27 + f * x + d * 11) * k, f, d, (16 * k, 13 * k, 17 * k), W.BLUE)
    w.plate(c + d * 28 * k, d, f, (46 * k, 10 * k, 46 * k), W.BLUE)
    w.plate(c + (d * 44 - f * 16) * k, d, f, (54 * k, 24 * k, 42 * k), C)
    w.plate(c + (d * 58 + f * 13 + s * 14) * k, f, d, (24 * k, 24 * k, 44 * k), A)
    p = [(16, 48), (54, 112), (98, 104), (112, 52)]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        stick(w, c + (f * a[0] + d * a[1] - s * 10) * k, c + (f * b[0] + d * b[1] - s * 10) * k, (17 - 3 * i) * k, (15 - 2 * i) * k, C)
    for i in range(3):
        w.plate(c + (f * (112 - 14 * i) + d * (44 - 6 * i) - s * 10) * k, W.unit(f * (1 - i) - d * 0.7 * i), s, (17 * k, 7 * k, 36 * k), B)


def works(w):
    for n, (a, r, look_at) in enumerate(((0.75, 0.52, 0.0), (2.2, 0.55, 0.2), (3.85, 0.50, -0.2), (5.35, 0.56, 0.1))):
        d = spot(a, r)
        digger(w, d * (R - 4), d, turned(d, UP + np.cross(d, UP) * look_at), 1.12, n)
    for n in range(12):                                           # what they have dug so far
        d = spot(0.95 + 0.52 * n, 0.62)
        if road(d) < 0.12:
            continue
        w.part = "heap"
        for h in range(2):
            hoop(w, d * (R + 4 + 23 * h), d, turned(d, UP), 26 - 14 * h, 6, 27, 11, (C, B), 0.9, 0.5 * (h % 2))
    for n, a in enumerate((1.45, 4.75)):                          # a crane, and another
        d = spot(a, 0.66)
        f = turned(d, UP + 0.5 * np.cross(d, UP))
        s = np.cross(d, f)
        c = d * (rise(d) - 4)
        w.part = "crane"
        for h in range(9):
            for m in (-1, 1):
                w.plate(c + d * (22 + 42 * h) + s * m * 11, s, d, (7, 7, 41), C)
                w.plate(c + d * (22 + 42 * h) + f * m * 11, f, W.unit(d + s * 0.6 * m), (7, 6, 44), C)
        t = c + d * 398
        for i in range(8):
            w.plate(t + f * (-70 + 38 * i), s, f, (13, 9, 36), A if i % 2 else C)
        w.plate(t - f * 84 - d * 8, s, d, (30, 26, 36), B)
        w.plate(t + s * 18 - d * 18, s, d, (24, 20, 28), A)
        for i in range(3):
            stick(w, t + f * 172 - d * (8 + 30 * i), t + f * 172 - d * (36 + 30 * i), 5, 5, W.BLUE)


def outside(w):
    # everybody else moved into these
    for n in range(34):
        z = 1 - 2 * ((n * 0.7549 + 0.2) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if road(d) < 0.17 or z > 0.60 or abs(d @ S) < 0.33:
            continue
        f = W.unit(turned(d, F + UP * 0.01) if abs(d @ F) < 0.95 else S)
        s = np.cross(d, f)
        c = d * (rise(d) - 6)
        many = 4 + n % 4
        w.part = "flats"
        for h in range(many):
            for i in range(4):
                o = (f, s, -f, -s)[i]
                w.plate(c + d * (22 + 43 * h) + o * 31, o, d, (52, 10, 40), (B, W.BLUE, W.BLUE)[(h + n) % 3])
                if (h + i) % 2:
                    w.plate(c + d * (22 + 43 * h) + o * 39, o, np.cross(d, o), (15, 7, 34), A)
        w.plate(c + d * (6 + 43 * many), d, f, (66, 9, 66), C)


def country(w):
    def paint(d, i, h):
        r = math.acos(max(-1.0, min(1.0, d @ UP)))
        x, z = d @ F * R, d @ S * R
        if d @ UP > 0 and max(abs(x) / 104, abs(z) / 92) < 1:
            return ("garden", A, False, 0)
        if d @ UP > 0 and max(abs(x) / 104, abs(z) / 92) < 1.4:
            return None
        if road(d) < 0.09:
            return None
        if r < 0.8:
            return ("clay", C if (i + h) % 3 else B, False, 0)
        return ("grass", W.BLUE if (i // 2 + h) % 3 else B, (i + 2 * h) % 4 == 0, 0)
    for h in range(5):                                            # you can see all the layers
        y = 18 + 40 * h
        g = 1.32 - 0.32 * y / HILL
        for m in (-1, 1):
            for i in range(6):
                w.part = "cliff"
                w.plate(UP * (R + y) + S * m * 92 * g + F * (i - 2.5) * 35 * g, W.unit(S * m + UP * 0.16), F, (39, 12, 34 * g), (B, C, W.BLUE, C, A)[h])
                if i < 5:
                    w.plate(UP * (R + y) + F * m * 104 * g + S * (i - 2) * 37 * g, W.unit(F * m + UP * 0.16), S, (39, 12, 35 * g), (B, C, W.BLUE, C, A)[h])
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    home(w)
    motorway(w)
    works(w)
    outside(w)
    country(w)
    core(w)
    air.fill(w, "parcel", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "man", "pane", "wash", "cabbage", "fence", "ladder", "smoke", "house", "line", "car", "rail", "digger", "crane", "heap", "flats", "road", "cliff", "garden", "clay", "grass", "core")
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
    "whole": look(F * 620 + S * 480 + UP * 840, UP * 560, 104, UP),
    "house": look(UP * 760 + F * 330 + S * 130, UP * 690, 104, UP),
    "hole": look(spot(0.62, 0.62) * 530, UP * 640, 104, UP),
    "road": look(run(-0.75, side(-0.75), 44), run(-0.1, 190, 90), 104, UP),
    "low": look(spot(2.6, 0.55) * 560, UP * 660 - F * 20, 104, UP),
    "far": look(-F * 640 - S * 760 + UP * 500, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Robot", "cytoplasm": ("Crumbs", "even"), "sky": "Skylights"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Mass", 4), ("Diplodocus", "Space", 2), ("Kentrosaurus", "Charge", 2), ("Gallus", "Time", 4), ("Kudu", "Charge", 2))]
HIVES = []
