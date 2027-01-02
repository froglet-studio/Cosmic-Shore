"""Every wire in the city goes through the same pole, and one of them has stopped working.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisoneofthese"
SEED = 4278
NAME = "It Is One of These"
DESCRIPTION = "The electric, the telephones, the trams and somebody's washing line have all been hung from one pole on the corner for eighty years, and nobody has ever taken anything down. The knot is bigger than the houses. There is a man on a ladder with a pair of pliers and a very long list, and the birds have moved in. Fly along a street under all the wires to the corner, up past the ladder, and right in through the middle of the knot"
ORIGIN = {
    "maker": "eighty years of electricians",
    "today": "a pole, and somewhere to put one more",
    "needs": "a new list",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.32], [0.92, 0.16, 0.36])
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


KNOT = UP * (R + 400)
WAYS = 9


def rise(d):
    return R + 2


def way(d):
    # how far from the middle of a street, and which one
    a = math.atan2(d @ S, d @ F)
    k = round(a / (math.tau / WAYS))
    e = a - k * math.tau / WAYS
    return abs(math.sin(e)) * math.sqrt(max(0.0, 1 - (d @ UP) ** 2)) * R, int(k) % WAYS


def sag(w, a, b, n, drop, hue, t=8.0):
    v = b - a
    u = W.unit((a + b) / 2)
    pts = [a + v * i / n - u * drop * math.sin(math.pi * i / n) for i in range(n + 1)]
    for i in range(n):
        e = pts[i + 1] - pts[i]
        w.plate((pts[i] + pts[i + 1]) / 2, W.unit(np.cross(e, np.cross(u, e))), W.unit(e), (t, t, float(np.linalg.norm(e)) * 0.97), hue)


def knot(w):
    # nobody has ever taken anything down
    n = 21
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = 2.399963 * i
        ax = W.unit(UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z))
        u = W.unit(np.cross(ax, F + UP * 0.31))
        v = np.cross(ax, u)
        r = 122 + 21 * math.sin(2.3 * i)
        m = 21
        c = KNOT + (F * math.sin(3.1 * i) + S * math.cos(2.2 * i)) * 13
        w.part = "knot"
        for j in range(m):
            g = math.tau * j / m
            o = u * math.cos(g) + v * math.sin(g)
            q = r * (1 + 0.16 * math.sin(3 * g + i))
            p = c + o * q + ax * 14 * math.sin(2 * g + i)
            w.plate(p, o, W.unit(np.cross(ax, o) + o * 0.42 * math.cos(3 * g + i)), (13, 9, math.tau * q / m * 0.96), (C, B, A)[i % 3])
    w.part = "pole"
    for h in range(9):
        w.plate(UP * (R + 30 + 54 * h), F, UP, (26, 26, 52), W.BLUE if h % 2 else B)
    for h, x in ((228, F), (262, S), (548, W.unit(F + S)), (586, W.unit(F - S))):
        w.part = "arm"
        w.plate(UP * (R + h), UP, x, (15, 14, 176), C)
        for j in (-3, -2, 2, 3):
            w.plate(UP * (R + h + 16) + x * 26 * j, x, UP, (11, 11, 17), A)
    for a in (0.6, 2.7, 4.8):
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "drum"
        hoop(w, UP * (R + 170) + o * 48, UP, o, 25, 7, 66, 9, (A, W.BLUE))
        w.plate(UP * (R + 208) + o * 48, UP, o, (46, 8, 46), A)


def man(w):
    o = W.unit(F * 0.94 - S * 0.35)
    s = np.cross(UP, o)
    a, b = UP * (R + 4) + o * 186, UP * (R + 292) + o * 78
    v = W.unit(b - a)
    w.part = "ladder"
    for m in (-1, 1):
        stick(w, a + s * m * 21, b + s * m * 21, 9, 9, C)
    for j in range(13):
        w.plate(a + (b - a) * (j + 0.6) / 13.4, W.unit(np.cross(v, s)), s, (8, 7, 38), W.BLUE)
    p = a + (b - a) * 0.72 + W.unit(np.cross(v, s)) * (18 if np.cross(v, s) @ o > 0 else -18)
    person(w, p, W.unit(v + UP * 0.4), -o, A, C, (2.5, 1.2), 1.25)
    w.part = "list"                                               # and a very long list
    q = p + UP * 62 + s * 44 + o * 16
    for j in range(6):
        w.plate(q - UP * 25 * j + o * 5 * math.sin(j * 1.4), W.unit(o + UP * 0.3 * math.cos(j * 1.4)), s, (24, 5, 34), W.BLUE)
    for i, x in enumerate((-40, 34)):
        d = W.unit(UP * R + o * 250 + s * x)
        person(w, d * (R + 4), d, turned(d, -o), (B, W.BLUE)[i], (A, C)[i], (0.4, 2.0) if i else (1.1, 0.4), 1.0)


def lines(w):
    for k in range(WAYS):
        a = math.tau * k / WAYS
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        last = [KNOT + o * 112 + t * 17 * (j - 2) - UP * (50 - 8 * abs(j - 2)) for j in range(5)]
        for i, q in enumerate((0.78, 1.28, 1.78, 2.28)):
            d = spot(a, q)
            e = np.cross(d, t)
            w.part = "post"
            for h in range(4):
                w.plate(d * (R + 30 + 54 * h), t, d, (17, 17, 52), W.BLUE if h % 2 else B)
            w.plate(d * (R + 212), d, t, (13, 13, 108), C)
            now = [d * (R + 224) + t * 21 * (j - 2) for j in range(5)]
            w.part = "wire"
            for j in range(5):
                sag(w, last[j], now[j], 6 if i == 0 else 5, 26 + 9 * ((j * 3 + k + i) % 4), (C, B, A)[(j + k) % 3], 9)
            if i:
                j = (i + k) % 5
                p = (last[j] + now[j]) / 2
                u = W.unit(p)
                g = W.unit(now[j] - last[j])
                w.part = "shoe"
                if (i + k) % 2:                                   # somebody's shoes
                    for m in (-1, 1):
                        w.plate(p - u * (52 + 8 * m) + g * m * 8, t, u, (4, 4, 28), W.BLUE)
                        w.plate(p - u * (72 + 8 * m) + g * (m * 8 + 5), u, g, (11, 10, 26), B if j % 2 else C)
                else:                                             # and the birds
                    for m in (-1, 0, 1):
                        w.plate(last[2] + g * (44 + 27 * m) + u * 6, W.unit(u + g * 0.3), g, (12, 17, 17), A)
                        w.plate(last[2] + g * (55 + 27 * m) + u * 16, u, g, (8, 9, 10), W.BLUE)
            last = now


def city(w):
    made = []
    n = 0
    for i in range(620):
        z = 0.90 - 1.86 * (i + 0.5) / 620
        d = spot(2.399963 * i, math.acos(z))
        y, k = way(d)
        q = math.acos(z)
        if y < 74 and q < 2.5 or any(d @ e > 0.9745 for e in made):
            continue
        made.append(d)
        n += 1
        a = math.tau * k / WAYS
        o = F * math.cos(a) + S * math.sin(a)
        f = turned(d, spot(a, q) - d + UP * 0.02)
        s = np.cross(d, f)
        c = d * (R + 2)
        tall = 2 + (n * 7) % 3
        hue = (B, W.BLUE, C, W.BLUE)[n % 4]
        w.part = "sign"
        if n % 3 == 0:
            w.plate(c + f * 52 + d * (22 + 20 * tall) + s * 22, s, d, (30, 7, 62), C)
        w.plate(c + f * 46 + d * 40, W.unit(d + f * 0.5), s, (30, 6, 70), (C, A, B)[n % 3])
        w.part = "window"
        for h in range(1, tall):
            for m in (-1, 1):
                w.plate(c + f * 36 + s * m * 17 + d * (25 + 42 * h), f, d, (17, 6, 23), A if (n + h * m) % 3 or hue == C else C)
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 30 + d * (22 + 42 * h), f, s, (40, 8, 76), hue)
                w.plate(c + s * m * 38 + d * (22 + 42 * h), s, f, (40, 8, 50), hue)
        w.plate(c + d * (3 + 42 * tall), d, f, (66, 8, 82), W.BLUE if n % 2 else B)
        if n % 4 == 1:
            hoop(w, c + d * (24 + 42 * tall), d, f, 16, 6, 30, 7, (C,))
    for k in range(WAYS):                                         # the trams have stopped
        a = math.tau * k / WAYS
        for i, q in enumerate((1.03, 1.55, 2.05)):
            d = spot(a, q)
            o = turned(d, spot(a, q + 0.1) - d)
            s = np.cross(d, o)
            c = d * (R + 4) + s * 22 * (-1) ** (i + k)
            if (i + k) % 3 == 0:
                w.part = "tram"
                w.plate(c + d * 20, d, o, (42, 20, 128), C)
                w.plate(c + d * 66, d, o, (46, 9, 128), C)
                for j in range(5):
                    for m in (-1, 1):
                        w.plate(c + d * 46 + o * (28 * j - 56) + s * m * 18, s, d, (8, 6, 30), C)
                stick(w, c + d * 72, c + d * 122 - o * 26, 5, 5, W.BLUE)
            else:
                w.part = "car"
                hue = (A, B)[(i + k) % 2]
                w.plate(c + d * 15, d, o, (34, 16, 66), hue)
                w.plate(c + d * 30, d, o, (28, 14, 32), W.BLUE)
                person(w, d * (R + 4) - s * 30 * (-1) ** (i + k), d, o, (B, C, A)[k % 3], W.BLUE, (0.5, 0.5), 0.85)


def streets(w):
    def paint(d, i, h):
        y, k = way(d)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.36:
            return ("street", W.BLUE, False, 0)
        if y < 62 and q < 2.6:
            return ("street", W.BLUE, False, 0)
        return ("block", B if (i + h) % 3 else A, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    man(w)
    knot(w)
    lines(w)
    city(w)
    streets(w)
    core(w)
    air.fill(w, "lamp", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="key")
    land.first(w, "list", "hat", "man", "ladder", "arm", "drum", "pole", "knot", "shoe", "wire", "post", "sign", "window", "tram", "car", "house", "street", "block", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 900, UP * 560, 104, UP),
    "street": look(run(0.95, 6, 130), UP * (R + 380), 104, run(0.6, 0, 0)),
    "ladder": look(UP * (R + 210) + F * 330 - S * 190, UP * (R + 300) + F * 60, 104, UP),
    "knot": look(KNOT - F * 60 + UP * 22 + S * 20, KNOT + F * 90 - UP * 10, 104, UP),
    "above": look(KNOT + UP * 270 + F * 150, UP * R + F * 60, 104, F),
    "far": look(-F * 900 + S * 460 + UP * 440, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Shattered", "membrane": "Trams", "cytoplasm": ("Splinter", "even"), "sky": "Pylons"}
FLORA = [
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silverfish", "Mass", 5), ("Dachshund", "Time", 4), ("Aphrodita", "Space", 4), ("Poodle", "Charge", 4), ("Harvestman", "Space", 4))]
HIVES = []
