"""A grand piano hanging in the air on a rope, outside a tall thin house with a very small front door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wouldnotgoupthestairs"
SEED = 4209
NAME = "It Would Not Go Up the Stairs"
DESCRIPTION = "A grand piano hanging in the air on a rope, outside a tall thin house with a very small front door. All of the houses lean forward a little, and every one of them has a hook at the top, for just this. Four people are holding the rope. One is leaning out of the fifth floor window with both arms open. The one who sold it to them is sitting on the stool, down on the pavement, not looking."
ORIGIN = {
    "maker": "a tall thin house, and whoever built it",
    "today": "a rope, four friends and a hook",
    "needs": "somebody who can play it",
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


def rise(d):
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
    return R - 24 if z < 62 else R - 2 if z < 290 else R - 6 + 12 * math.sin(6 * d @ F) * math.cos(5 * d @ UP)


def house(w, t, m, wide, floors, n, main=False):
    # they all lean forward a little, so that nothing bangs on the windows
    c = run(t, m * 176, -4)
    d = W.unit(c)
    a = W.unit(F * math.cos(t) - UP * math.sin(t))
    o = np.cross(a, d)
    o = o if o @ (S * m) < 0 else -o                              # out over the street
    u = W.unit(d + o * 0.07)
    h = 56
    col, trim = (C, B, W.BLUE, B, C, W.BLUE, A)[n % 7], (W.BLUE, A, C, W.BLUE, A, B, W.BLUE)[n % 7]
    if main:
        col, trim = B, W.BLUE

    def at(x, y, z=0.0):
        return c + a * x + u * y + o * z
    for i in range(floors):
        w.part = "wall"
        w.plate(at(0, h * (i + 0.5)), o, u, (wide, 11, h * 0.96), col)
        if i % 2 == 0:
            for q in (-1, 1):
                w.plate(at(q * (wide / 2 - 5), h * (i + 1), -46), a, u, (76, 10, h * 1.92), col if (n + i) % 4 else W.BLUE)
        w.part = "window"
        many = 1 if i == 0 else 2 if wide < 74 or main and i == floors - 1 else 3
        for j in range(many):
            x = (j - (many - 1) / 2) * wide / many * 0.95
            if main and i == floors - 1:
                x *= 1.22                                         # this one has been taken out altogether
                w.plate(at(x, h * (i + 0.5), 10), W.unit(o + a * (1.6 if j else -1.6)), u, (17, 7, 46), A)
                continue
            if i == 0:
                w.plate(at(-wide * 0.22, 26, 9), o, u, (19, 8, 44), A)      # a very small front door
                w.plate(at(wide * 0.17, 32, 9), o, u, (wide * 0.38, 8, 30), trim)
                for q in range(2):
                    w.plate(at(-wide * 0.22, 5 - 4 * q, 20 + 14 * q), u, a, (13, 9, 32), W.BLUE)
            else:
                w.plate(at(x, h * (i + 0.5), 9), o, u, (wide / many * 0.62, 8, 38), trim)
    y = h * floors
    w.part = "gable"
    for i in range(3):
        k = (0.80, 0.52, 0.27) if n % 3 else (0.92, 0.66, 0.36)
        w.plate(at(0, y + 13 + 27 * i), o, u, (wide * k[i], 11, 25), trim if (n + i) % 2 else col)
    w.part = "roof"
    for q in (-1, 1):
        w.plate(at(q * wide * 0.27, y + 36, -48), W.unit(u + a * q * 1.2), o, (wide * 0.78, 8, 80), A if n % 2 else C)
    w.part = "hook"
    w.plate(at(0, y + 62, 24), u, o, (11, 12, 74), W.BLUE)
    w.plate(at(0, y + 50, 56), a, u, (9, 7, 17), C)
    return at


MAIN = []


def street(w):
    MAIN.clear()
    MAIN.append(house(w, 0.0, -1, 104, 6, 1, True))
    for m in (-1, 1):
        t, n = 0.0, 0
        t = 0.150 if m < 0 else -math.pi
        end = math.tau - 0.150 if m < 0 else math.pi
        while True:
            wide = (72, 86, 66, 78, 92, 70)[(n * 5 + (m > 0)) % 6]
            step = wide / (R * 0.94) * 1.04
            if t + step > end:
                break
            if not any(abs((t + step / 2 - b + math.pi) % math.tau - math.pi) < 0.10 for b in BRIDGES):
                house(w, t + step / 2, m, wide, (4, 5, 3, 4, 5, 4)[(n * 7 + (m > 0) * 2) % 6], n + (m > 0) * 3)
            t += step
            n += 1


BRIDGES = (0.93, 2.35, 3.75, 5.2)


def piano(w):
    # to me. To you. Stop, stop
    at = MAIN[0]
    c = at(0, 262, 122)
    a, u, o = W.unit(at(1, 0) - at(0, 0)), W.unit(at(0, 1) - at(0, 0)), W.unit(at(0, 0, 1) - at(0, 0))
    g = W.unit(a + u * 0.20)                                      # and it is not quite level
    k = W.unit(u - g * (u @ g))
    w.part = "piano"
    out = [(-86, -56), (86, -56), (92, 4), (60, 34), (24, 56), (-14, 92), (-52, 100), (-88, 70)]
    for i, (p, q) in enumerate(zip(out, out[1:] + out[:1])):
        p, q = c + g * p[0] + o * p[1], c + g * q[0] + o * q[1]
        v = q - p
        for j in range(2 if np.linalg.norm(v) > 90 else 1):
            m = 2 if np.linalg.norm(v) > 90 else 1
            w.plate(p + v * (j + 0.5) / m, W.unit(np.cross(k, v)), W.unit(v), (34, 10, np.linalg.norm(v) / m * 0.98), C)
    for i in range(5):
        for j in range(4):
            x, y = -68 + 34 * i, -38 + 34 * j
            if j == 3 and i > 1 or j == 2 and i > 3:
                continue
            w.plate(c + g * x + o * y - k * 12, k, g, (32, 8, 32), C)
            w.plate(c + g * (x - 6) + o * (y + 14) + k * (62 + 0.62 * (y + 38)), W.unit(k - o * 0.62), g, (37, 7, 32), C if (i + j) % 2 else W.BLUE)    # the lid
    for i in range(15):                                           # white ones
        w.plate(c + g * (-79 + 11.2 * i) - o * 72 + k * 2, k, o, (10, 7, 30), W.BLUE)
        if i % 7 not in (2, 6):
            w.plate(c + g * (-73 + 11.2 * i) - o * 66 + k * 9, k, o, (6, 7, 18), B)
    for x, y in ((-70, -40), (70, -40), (-40, 72)):
        for i in range(2):
            stick(w, c + g * x + o * y - k * (18 + 34 * i), c + g * x + o * y - k * (50 + 34 * i), 13 - 3 * i, 13 - 3 * i, B)
    w.part = "rope"
    top = at(0, 6 * 56 + 46, 60)
    for x, y in ((-80, -50), (80, -50), (-50, 92), (56, 34)):
        p = c + g * x + o * y
        for j in range(3):
            stick(w, p + (top - p) * (j / 3), p + (top - p) * ((j + 0.96) / 3), 7, 7, A)
    foot = run(0.36, -90, 58)
    for j in range(9):
        p, q = top + (foot - top) * (j / 9), top + (foot - top) * ((j + 0.95) / 9)
        stick(w, p, q, 7, 7, A)
    # everybody who said that they would help
    for i in range(4):
        e = run(0.385 + 0.072 * i, -92 + 5 * i, 0)
        d = W.unit(e)
        f = turned(d, UP - F * 0.3)
        person(w, e - d * 1, W.unit(d - f * 0.45), f, (A, C, A, C)[i], (B, W.BLUE, C, B)[i], (1.4, 1.7), 0.80)
        w.part = "rope"
        stick(w, e + d * 48 + f * 26, e + d * (42 - 4 * i) - f * 26, 7, 7, A)
    person(w, at(0, 5 * 56 + 5, -2), u, o, C, A, (1.6, 1.6), 0.62)
    e = run(-0.05, -78, 0)                                        # the one who sold it to them
    d = W.unit(e)
    person(w, e - d * 2, d, turned(d, -F + S * 0.4), B, C, (0.7, 0.7), 0.74)
    w.part = "piano"
    f = turned(d, F)
    w.plate(e + f * 44 + d * 30, d, f, (38, 11, 38), C)
    for x, y in ((-13, -13), (13, 13), (13, -13), (-13, 13)):
        w.plate(e + f * (44 + x) + np.cross(d, f) * y + d * 12, f, d, (7, 7, 24), B)


def water(w):
    for q, t in enumerate(BRIDGES):                               # up, and over
        w.part = "bridge"
        for i in range(9):
            b = (i - 4) / 4
            p = run(t, 86 * b, 46 * (1 - b * b) + 6)
            d = W.unit(p)
            v = W.unit(run(t, 86 * b + 4, 46 * (1 - (b + 0.05) ** 2) + 6) - p)
            w.plate(p, np.cross(W.unit(F * math.cos(t) - UP * math.sin(t)), v), v, (74, 10, 22), B if i % 2 else W.BLUE)
            for m in (-1, 1):
                e = W.unit(F * math.cos(t) - UP * math.sin(t))
                w.plate(p + e * m * 36 + d * 20, e, v, (28, 7, 21), C)
    for q, t in enumerate((0.55, 1.55, 2.8, 4.4, 5.75, -0.28)):         # somebody lives in all of these
        c = run(t, 22 * (-1) ** q, -14)
        d, f = W.unit(c), W.unit(F * math.cos(t) - UP * math.sin(t))
        s = np.cross(d, f)
        w.part = "boat"
        for i in range(5):
            r = (15, 25, 27, 25, 13)[i]
            for m in (-1, 1):
                w.plate(c + f * (i - 2) * 34 + s * m * r + d * 12, W.unit(s * m - d * 0.3), W.unit(f - s * m * 0.25 * (i - 2) * abs(i - 2) / 2), (26, 8, 33), (C, B)[q % 2])
            if 0 < i < 4:
                w.plate(c + f * (i - 2) * 34 + d * 32, d, f, (2 * r - 12, 9, 32), A if q % 2 else W.BLUE)
        w.plate(c - f * 26 + d * 50, f, d, (9, 9, 30), W.BLUE)
    for i in range(34):                                           # and trees all the way along
        t, m = math.tau * (i // 2 + 0.5 * (i % 2) + 0.21) / 17, 1 if i % 2 else -1
        if m < 0 and (abs(math.sin(t)) < 0.66 and math.cos(t) > 0) or any(abs((t - b + math.pi) % math.tau - math.pi) < 0.12 for b in BRIDGES):
            continue
        c = run(t, m * 98, -4)
        d = W.unit(c)
        w.part = "trunk"
        w.plate(c + d * 36, F if abs(d @ F) < 0.9 else UP, d, (11, 11, 72), B)
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (78 + 28 * h), d, F if abs(d @ F) < 0.9 else UP, (22, 29, 18)[h], 6, 31, 9, (A, A, W.BLUE), (-0.4, 0.1, 0.8)[h], 0.5 * (h % 2))


def passers(w):
    for i in range(16):                                           # nobody stops, but they do all look up
        t, m = (0.20, -0.32, 0.8, 1.25, 1.8, 2.1, 2.6, 3.2, 3.5, 4.1, 4.6, 5.0, 5.45, 5.7, -0.5, 0.1)[i], (1, 1, -1, 1)[i % 4]
        c = run(t, m * 122, 0)
        d = W.unit(c)
        f = W.unit(F * math.cos(t) - UP * math.sin(t)) * (1 if i % 2 else -1)
        if i % 3 == 0:                                            # on a bicycle, with the shopping
            w.part = "bicycle"
            s = np.cross(d, f)
            for x in (-23, 23):
                hoop(w, c + f * x + d * 14, s, d, 13, 7, 6, 6, (C,))
            stick(w, c - f * 21 + d * 16, c + f * 18 + d * 34, 6, 6, C)
            person(w, c + d * 14 - f * 6, d, f, (A, B)[i % 2], (B, C)[i % 2], (1.2, 1.2), 0.62)
        else:
            person(w, c, d, f, (A, C, B)[i % 3], (C, B, W.BLUE)[i % 3], (0.4, 2.2), 0.62)


def country(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 62:
            return ("water", W.BLUE if (i + h) % 4 else A, False, 0)
        if z < 290:
            return ("quay", W.BLUE if (i + 2 * h) % 3 else C, False, 0)
        return ("garden", A if (i // 2 + h) % 3 else B, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    piano(w)
    water(w)
    passers(w)
    country(w)
    core(w)
    air.fill(w, "chair", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="note")
    land.first(w, "man", "piano", "rope", "hook", "bicycle", "window", "gable", "bridge", "boat", "roof", "wall", "trunk", "tree", "water", "quay", "garden", "core")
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
    "whole": look(F * 560 + S * 420 + UP * 800, UP * 560 - S * 60, 104, UP),
    "piano": look(run(0.42, 10, 200), UP * 700 - S * 110, 104, UP),
    "under": look(run(0.12, -60, 36), UP * 760 - S * 130, 104, UP),
    "street": look(run(-0.55, 0, 90), run(-0.05, -40, 200), 104, UP),
    "low": look(run(1.6, 10, 60), run(2.3, 0, 70), 104, W.unit(run(1.6))),
    "far": look(-F * 700 + S * 780 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Pianos", "membrane": "Mindthepiano", "cytoplasm": ("Birdsong", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cacatua", "Space", 4), ("Parasaurolophus", "Time", 2), ("Hornet", "Mass", 4), ("Earwig", "Charge", 4), ("Centrocercus", "Time", 4))]
HIVES = []
