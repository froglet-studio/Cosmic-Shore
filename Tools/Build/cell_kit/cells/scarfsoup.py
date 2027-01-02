"""Thousands of skaters going round eleven towns on the frozen canals, before it is light.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "scarfsoup"
SEED = 4175
NAME = "It Has Not Been Cold Enough Since"
DESCRIPTION = "It is two hundred kilometres and it has to be all in one day, and it only happens when the ice is as thick as a hand is long, right the way round. That was a long time ago now. They have had their skates by the door ever since. You start at half past five in the dark with a lamp on your head. There are carpets under the bridges where the ice is bad, and you have to get out and run, on your skates. There is pea soup. Skate in behind somebody big, go under every bridge, and get your card stamped."
ORIGIN = {
    "maker": "eleven towns, and a canal through all of them",
    "today": "ice as thick as a hand is long",
    "needs": "a colder winter",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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
N = 9


def skater(w, p, u, f, k, K=1.0):
    s = np.cross(u, f)
    e = 1 if k % 2 else -1
    col = C
    v = W.unit(f * 0.86 + u * 0.55 + s * e * 0.12)
    w.part = "skater"
    w.plate(p + (u * 14 + s * e * 5 + f * 4) * K, s, W.unit(u + f * 0.35), (13 * K, 14 * K, 26 * K), W.BLUE)
    w.plate(p + (u * 34 + s * e * 5 + f * 0) * K, s, W.unit(u - f * 0.6), (14 * K, 15 * K, 26 * K), W.BLUE)
    w.plate(p + (u * 27 - s * e * 17 - f * 30) * K, s, W.unit(-f * 0.85 - u * 0.45 - s * e * 0.4), (13 * K, 14 * K, 50 * K), W.BLUE)
    w.plate(p + (u * 60 + f * 14) * K, W.unit(np.cross(s, v)), v, (28 * K, 20 * K, 44 * K), col)
    w.plate(p + (u * 78 + f * 43) * K, f, u, (17 * K, 18 * K, 17 * K), W.BLUE)
    w.part = "hat"
    w.plate(p + (u * 91 + f * 42) * K, u, f, (20 * K, 10 * K, 20 * K), A)
    w.part = "lamp"
    w.plate(p + (u * 86 + f * 56) * K, f, u, (8 * K, 6 * K, 8 * K), A)
    w.part = "skate"
    w.plate(p + (u * 1 + s * e * 5 + f * 6) * K, s, f, (5 * K, 4 * K, 40 * K), A)
    w.part = "skater"
    if k % 3:                                                     # hands behind you. It saves your back
        w.plate(p + (u * 66 - f * 4) * K, u, s, (9 * K, 9 * K, 38 * K), col)
    else:
        for m in (-1, 1):
            w.plate(p + (u * 58 + s * m * 23 + f * 16 * m * e) * K, u, W.unit(f * m * e + s * m * 0.5 - u * 0.3), (9 * K, 9 * K, 34 * K), col)


def race(w):
    k = 0
    for i in range(26):
        for j in range(3):
            if (i * 5 + j * 3) % 7 < 2:
                continue
            b = LEAD - math.tau * i / 26 - 0.05 * j
            y = (j - 1) * 0.095 + 0.022 * math.sin(4 * i)
            p, u, f, s = seat(b, y)
            skater(w, p + u * 5, u, f, k, 1.12)
            k += 1


def bridges(w):
    for i in range(N):
        b = LEAD + math.tau * (i + 0.42) / N
        d = at(b)
        f = turned(d, at(b + 0.1) - at(b))
        for j in range(9):
            y = (j - 4) * 41
            z = 142 - 0.00155 * y * y * 1.15
            w.part = "bridge"
            k = W.unit(UP - d * 0.0036 * y)
            w.plate(d * (R + z) + UP * y, W.unit(d + UP * 0.0036 * y), k, (72, 13, 40), W.BLUE if j % 2 else C)
            for m in (-1, 1):
                w.part = "rail"
                w.plate(d * (R + z + 23) + UP * y + f * m * 33, f, k, (24, 6, 39), W.BLUE)
            if j % 2 == i % 2 and abs(y) < 130:
                w.part = "people"
                q = d * (R + z + 7) + UP * y
                col = (A, C, B)[(i + j) % 3]
                w.plate(q + d * 25 + f * 14, f, d, (24, 17, 36), col)
                w.plate(q + d * 51 + f * 14, f, d, (14, 14, 14), W.BLUE)
        for m in (-1, 1):
            for h in range(2):
                w.part = "pier"
                w.plate(at(b, m * 0.335) * (R + 24 + 42 * h), turned(at(b, m * 0.335), UP), d, (40, 20, 40), W.BLUE)
        for j in range(3):                                        # and you run along here, on your skates
            w.part = "carpet"
            p, u, g, s = seat(b + (j - 1) * 0.09, 0.0)
            w.plate(p + u * 7, u, g, (90, 5, 38), C if j % 2 == 0 else A)


def towns(w):
    HERE.clear()
    for i in range(N):
        for m in (-1, 1):
            b0 = LEAD + math.tau * (i + 0.42) / N
            for j in range(6):
                b = b0 + (j - 2.5) * 0.104 + (0.052 if j > 2 else -0.052)
                e = at(b, m * 0.45)
                HERE.append(e)
                f = turned(e, -UP * m)
                s = np.cross(e, f)
                c = e * (R + 1)
                n = i * 6 + j + (m > 0)
                H = 2 + n % 3
                col = (B, W.BLUE, B, A)[n % 4]
                for h in range(H):
                    w.part = "house"
                    w.plate(c + e * (22 + 42 * h) + f * 24, f, s, (40, 8, 43), col)
                    for q in (-1, 1):
                        w.plate(c + e * (22 + 42 * h) + s * q * 20, s, f, (40, 7, 40), col)
                    w.part = "window"
                    w.plate(c + e * (24 + 42 * h) + f * 29, f, s, (21, 5, 26), W.BLUE if col is A else A)
                for h in range(3):
                    w.part = "gable"
                    w.plate(c + e * (42 * H + 8 + 15 * h) + f * 24, f, s, (13, 8, 42 - 13 * h), W.BLUE if col is not W.BLUE else C)
            for j in range(9):                                    # they have been here since four. There is soup
                b = b0 + (j - 4) * 0.075
                p, u, f, s = seat(b, m * 0.315)
                v = -UP * m
                if j == 4:
                    w.part = "soup"
                    w.plate(p + u * 21, v, f, (36, 32, 60), W.BLUE)
                    w.plate(p + u * 47, u, f, (24, 17, 24), C)
                    for q in range(3):
                        w.plate(p + u * (86 + 7 * (q == 1)) + f * (q - 1) * 25, W.unit(u + f * (q - 1) * 0.5), v, (25, 5, 60), C if q % 2 else W.BLUE)
                    continue
                col = (A, W.BLUE, A, B)[(i + j) % 4]
                w.part = "people"
                w.plate(p + u * 30, v, u, (26, 18, 44), col)
                w.plate(p + u * 61, v, u, (15, 15, 15), W.BLUE if col is not W.BLUE else C)


def fields(w):
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.68 or any(e @ v > math.cos(0.27) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 3 == 0:
            for h in range(4):
                r = 37 - 6 * h
                for j in range(6):
                    g = math.tau * (j + 0.5 * h) / 6
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "mill"
                    w.plate(c + e * (22 + 40 * h) + o * r, W.unit(o + e * 0.13), e, (r * 1.07, 8, 39), C if h % 2 else W.BLUE)
            t = c + e * 172 + f * 38
            for j in range(4):
                g = math.tau * j / 4 + 0.4 + n
                o = e * math.cos(g) + s * math.sin(g)
                for i in range(3):
                    w.part = "sail"
                    w.plate(t + o * (24 + 35 * i), W.unit(f + np.cross(f, o) * 0.3), o, (25, 5, 33), C)
        else:
            for j in range(3):                                    # nothing on them till April
                q = W.unit(e * R + s * (j - 1) * 46)
                for h in range(3):
                    w.part = "poplar"
                    w.plate(q * (R + 22 + 42 * h), f, q, (24 - 5 * h, 24 - 5 * h, 40), (A, B)[n % 2] if h else W.BLUE)

    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.26:
            return ("ice", W.BLUE, False, 0)
        return ("snow", (W.BLUE, B, W.BLUE, W.BLUE)[(i // 2 + h) % 4], q > 0.62 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    race(w)
    bridges(w)
    towns(w)
    fields(w)
    core(w)
    air.fill(w, "hat", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "skate", "lamp", "hat", "skater", "soup", "rail", "people", "carpet", "bridge", "pier", "window", "gable", "house", "sail", "mill", "poplar", "ice", "snow", "core")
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
    "whole": look(at(LEAD - 0.4, 0.75, 1130), at(LEAD, 0.0, 520), 104, at(LEAD)),
    "behind": look(at(LEAD - 1.02, 0.0, 620), at(LEAD - 0.4, 0.0, 520), 104, at(LEAD - 0.7)),
    "front": look(at(LEAD + 0.18, 0.03, 560), at(LEAD - 0.4, 0.0, 510), 104, at(LEAD - 0.1)),
    "bridge": look(at(LEAD - 0.12, -0.02, 535), at(LEAD + 0.36, 0.0, 530), 104, at(LEAD + 0.1)),
    "town": look(at(LEAD + 0.72, 0.18, 700), at(LEAD + 0.30, 0.36, 540), 104, at(LEAD + 0.5)),
    "far": look(at(LEAD + 2.0, -0.66, 1150), at(LEAD + 1.8, 0.0, 500), 104, at(LEAD + 1.9)),
}
PARTS = {"nucleus": "Railway", "membrane": "Icebergtall", "cytoplasm": ("Rink", "streams"), "sky": "Windmills"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "FrostFlower", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Charge", 2), ("Saiga", "Time", 4), ("MuskOx", "Space", 2), ("Owl", "Space", 2), ("Megaloceros", "Mass", 2))]
HIVES = []
