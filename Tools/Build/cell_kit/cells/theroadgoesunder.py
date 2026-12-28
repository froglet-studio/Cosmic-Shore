"""A bridge that sinks to the bottom so that a ship can go over the top of it, with the cars waiting on both sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theroadgoesunder"
SEED = 4295
NAME = "Wait Until It Comes Up Again"
DESCRIPTION = "Other bridges go up. This one lets go with a sigh and sinks, road and railings and all, until it is lying on the bottom with the fish looking at it. Then the ship goes over the top with a little wave. After that it comes up again, streaming, with weed on the white line, and there is usually something flapping in the middle that has to be picked up before the bus can go. Fly down the road into the water, along the sunk bridge under the keel of the ship, and up the other side past the queue"
ORIGIN = {
    "maker": "an engineer who was told that it could not go up",
    "today": "a road, some taps, and a deep breath",
    "needs": "a ship with a tall mast",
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


LAND = 158.0
WATER = 140.0
HALF = 218.0


def rise(d):
    x = abs(math.asin(max(-1.0, min(1.0, d @ F)))) * (R + 40)
    return R + 6 + (LAND - 6) * smooth(HALF - 14, HALF + 14, x + 8 * math.sin(5 * math.atan2(d @ S, d @ UP)) * (abs(d @ S) > 0.35 or d @ UP < 0))


def road(w):
    # it has gone down, with everything on it
    for j in range(-13, 14):
        x = 34 * j
        low = abs(x) < HALF - 30
        h = 24 if low else LAND + 12
        for z in (-31, 31):
            d, f, s = axes(x, z)
            w.part = "road"
            w.plate(at(x, z, h), d, f, (58, 11, 33), B)
        if j % 2 == 0:
            d, f, s = axes(x, 0)
            w.part = "line"
            w.plate(at(x, 0, h + 9), d, f, (7, 6, 24), W.BLUE)
        if low:
            for g in (-1, 1):
                d, f, s = axes(x, 68 * g)
                w.part = "rail"
                w.plate(at(x, 68 * g, h + 34), s, f, (7, 7, 33), C)
                w.plate(at(x, 68 * g, h + 14), s, d, (7, 7, 32), C)
    for m in (-1, 1):                                             # the two towers that let go of it
        for z in (-92, 92):
            d, f, s = axes(m * 196, z)
            for h in range(8):
                w.part = "tower"
                hoop(w, at(m * 196, z, 28 + 36 * h), d, f, 17, 6, 34, 10, (C,) if h % 2 else (W.BLUE,))
            w.part = "lamp"
            w.plate(at(m * 196, z, 320), d, f, (30, 24, 30), C)
        d, f, s = axes(m * 196, 0)
        w.part = "tower"
        for z in (-55, 0, 55):
            w.plate(at(m * 196, z, 292), f, s, (24, 14, 53), C)
        d, f, s = axes(m * 250, 0)                                # wait
        w.part = "gate"
        for i in range(5):
            w.plate(at(m * 250, 30 * i - 60, LAND + 50), f, s, (12, 8, 29), C if i % 2 else W.BLUE)
        for z in (-78, 78):
            stick(w, at(m * 250, z, LAND + 2), at(m * 250, z, LAND + 62), 11, 11, C)


def car(w, x, z, m, k, hue, kind):
    d, f, s = axes(x, z)
    f = f * m
    s = np.cross(d, f)
    c = at(x, z, LAND + 20)
    w.part = "wheel"
    long = 62 if kind else 31
    for g in (-1, 1):
        for q in (-1, 1):
            w.plate(c + (f * long * 0.62 * q + s * g * 19 + d * 9) * k, s, f, (17 * k, 7 * k, 17 * k), W.BLUE)
    w.part = "car"
    if kind:                                                      # the bus can't go yet
        for g in (-1, 1):
            w.plate(c + (s * g * 21 + d * 30) * k, s, f, (26 * k, 7 * k, 124 * k), hue)
            for i in range(4):
                w.plate(c + (s * g * 21 + d * 56 + f * (30 * i - 45)) * k, s, f, (22 * k, 5 * k, 20 * k), A)
        for q in (-1, 1):
            w.plate(c + (f * q * 63 + d * 42) * k, f, s, (50 * k, 7 * k, 40 * k), hue)
        w.plate(c + d * 72 * k, d, f, (48 * k, 7 * k, 126 * k), hue)
    else:
        w.plate(c + d * 20 * k, d, f, (38 * k, 18 * k, 68 * k), hue)
        w.plate(c + (d * 37 - f * 5) * k, d, f, (33 * k, 15 * k, 36 * k), A if hue != A else W.BLUE)
        w.plate(c + (d * 47 - f * 5) * k, d, f, (35 * k, 5 * k, 34 * k), hue)


def queue(w):
    for m in (-1, 1):
        x = 330
        for i in range(6):
            bus = (i == 1 and m > 0) or (i == 3 and m < 0)
            x += 58 if bus else 0
            if x > 760:
                break
            car(w, m * x, -29, -m, 1.0, (C, W.BLUE, C, A)[(i + (m > 0)) % 4], bus)
            x += 92 + (50 if bus else 0)
        for i in range(6):
            z = 100 + 34 * i if i < 3 else -(100 + 34 * (i - 3))
            d, f, s = axes(m * 262, z)
            person(w, at(m * 262, z, LAND + 4), d, -f * m, (A, W.BLUE, C)[i % 3], (C, B)[i % 2], (0.5, 2.4) if i % 2 else (1.9, 0.6), 0.9)


def ship(w):
    # it goes over the top
    x0 = 10
    for j in range(13):
        z = 40 * (j - 6)
        q = max(0.0, 1 - (abs(j - 6) / 6.9) ** 2.8)
        for m in (-1, 1):
            for h in range(3):
                y = WATER - 24 + 33 * h
                b = (32 + 12 * h) * q + 4
                d, f, s = axes(x0 + m * b, z)
                w.part = "hull"
                w.plate(at(x0 + m * b, z, y), W.unit(f * m - d * 0.35), W.unit(s - f * m * 0.055 * (j - 6) * (abs(j - 6) > 2)), (32, 10, 38), C if h == 0 else W.BLUE if h == 1 else B)
        d, f, s = axes(x0, z)
        w.part = "deck"
        w.plate(at(x0, z, WATER + 58), d, s, (max(14, 96 * q - 10), 8, 37), C)
        if 3 < j < 10:
            for h in range(2):
                for m in (-1, 1):
                    w.part = "cabin"
                    w.plate(at(x0 + m * (30 - 6 * h), z, WATER + 80 + 36 * h), f * m, s, (33, 8, 38), W.BLUE if j % 2 else A)
                w.part = "deck"
                w.plate(at(x0, z, WATER + 100 + 36 * h), d, s, (64 - 12 * h, 6, 38), W.BLUE)
    for z in (-28, 44):
        d, f, s = axes(x0, z)
        w.part = "funnel"
        for h in range(3):
            hoop(w, at(x0, z, WATER + 156 + 30 * h), d, s, 17, 7, 29, 8, (C,) if h != 1 else (B,))
        for g in range(4):
            w.part = "smoke"
            w.plate(at(x0 + 9 * math.sin(2 * g), z - 30 - 34 * g, WATER + 262 + 18 * g), W.unit(d + f * math.sin(g)), s, (24 + 9 * g, 15, 28 + 7 * g), W.BLUE)
    w.part = "funnel"
    stick(w, at(x0, 172, WATER + 62), at(x0, 172, WATER + 250), 8, 8, C)
    for g in (-1, 1):
        for i in range(7):
            z = 262 - 62 * i
            d, f, s = axes(x0 + g * (30 + 17 * i), z)
            w.part = "wave"
            w.plate(at(x0 + g * (34 + 17 * i) + g * 18, z, WATER + 12), W.unit(d + f * g * 0.4), W.unit(s - f * g * 0.27), (19, 12, 58), W.BLUE)
    for i in range(5):
        d, f, s = axes(x0 + 36 * (-1) ** i, -200 + 70 * i)
        person(w, at(x0 + 30 * (-1) ** i, -210 + 84 * i, WATER + 63), d, f * (-1) ** i, (A, C)[i % 2], B, (2.6, 0.5), 0.75)


def deep(w):
    # the fish have come to look at the white line
    n = 0
    for i in range(130):
        t = math.tau * i / 130
        x = (HALF - 46) * math.sin(5.3 * i)
        h = 44 + 74 * ((i * 0.618) % 1.0)
        z = (R + 40) * (t if t < math.pi else t - math.tau)
        if abs(z) < 300 and abs(x - 10) < 70 and h > 74:
            continue
        d = W.unit((UP * math.cos(t) + S * math.sin(t)) * math.cos(x / (R + 40)) + F * math.sin(x / (R + 40)))
        c = d * (R + h)
        f = turned(d, (S * math.cos(t) - UP * math.sin(t)) + F * 0.5 * math.sin(i))
        s = np.cross(d, f)
        n += 1
        k = 1.5 if n % 7 == 0 else 0.9
        hue = (C, A, B)[(n // 3) % 3]
        w.part = "fish"
        w.plate(c, s, f, (22 * k, 11 * k, 34 * k), hue)
        w.plate(c + f * 24 * k, s, W.unit(f + d), (15 * k, 9 * k, 15 * k), hue)
        for g in (-1, 1):
            w.plate(c - f * 27 * k + d * 8 * g * k, s, W.unit(-f + d * g * 0.9), (9 * k, 5 * k, 20 * k), hue)
        if i % 3 == 0:
            e = W.unit(d + F * 0.12 * math.sin(9 * i))
            if abs(z) < 90:
                continue
            w.part = "weed"
            p = e * (rise(e) + 3)
            for h2 in range(4):
                v = W.unit(e + s * 0.5 * math.sin(1.7 * h2 + i))
                if float(np.linalg.norm(p)) > R + 118:
                    break
                w.plate(p + v * 15, s, v, (13, 5, 28), A)
                p = p + v * 29
    for i in range(54):                                           # the top of the water, what you can see of it
        t = math.tau * i / 54
        z = (R + 40) * (t if t < math.pi else t - math.tau)
        for j in range(5):
            x = 82 * (j - 2) + 16 * math.sin(2 * i + j)
            if (i + 2 * j) % 3 == 0 or (abs(z) < 330 and abs(x - 10) < 150):
                continue
            d = W.unit((UP * math.cos(t) + S * math.sin(t)) * math.cos(x / (R + 40)) + F * math.sin(x / (R + 40)))
            w.part = "top"
            w.plate(d * (R + WATER), d, turned(d, F), (24, 6, 62), A)


def banks(w):
    made = []
    k = 0
    for i in range(330):
        z = 1 - 2 * (i + 0.5) / 330
        a = 2.399963 * i
        d = W.unit(F * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if abs(d @ F) < 0.52 or (abs(d @ S) < 0.24 and d @ UP > -0.1) or any(d @ e > 0.955 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -F * math.copysign(1, d @ F))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 3 == 0:
            w.part = "tree"
            stick(w, c, c + d * 52, 13, 13, C)
            for h in range(3):
                hoop(w, c + d * (58 + 28 * h), d, f, 40 - 10 * h, 7, 32, 9, (A,), 0.5)
        else:
            hue = (W.BLUE, C)[k % 2]
            w.part = "house"
            for g in (-1, 1):
                w.plate(c + f * g * 31 + d * 30, f, s, (58, 9, 86), hue)
                w.plate(c + s * g * 41 + d * 30, s, f, (58, 9, 52), hue)
            w.part = "roof"
            for g in (-1, 1):
                w.plate(c + f * g * 20 + d * 74, W.unit(d + f * g * 0.8), s, (52, 9, 96), B)


def country(w):
    def paint(d, i, h):
        y = rise(d) - R
        if y < 60:
            return ("bed", W.BLUE if (i + h) % 4 else A, False, 0)
        if y < LAND - 8 or abs(d @ F) < 0.47:
            return ("quay", C, False, 0)
        return ("grass", B if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    road(w)
    queue(w)
    deep(w)
    banks(w)
    country(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "lamp", "line", "gate", "rail", "wheel", "car", "fish", "funnel", "hull", "cabin", "tower", "road", "smoke", "wave", "deck", "weed", "top", "tree", "roof", "house", "bed", "quay", "grass", "core")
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
    "whole": look(F * 760 + S * 620 + UP * 1080, UP * 520, 104, UP),
    "down": look(at(-330, 60, 330), at(60, 0, 80), 104, UP),
    "sunk": look(at(-170, 30, 74), at(120, -10, 70), 104, UP),
    "ship": look(at(-250, 330, 330), at(0, 40, 190), 104, UP),
    "queue": look(at(700, 150, 330), at(330, 0, 170), 104, at(500, 0, 0)),
    "far": look(-F * 960 + S * 420 + UP * 700, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Krakenattack", "cytoplasm": ("Reef", "layers"), "sky": "Longbridge"}
FLORA = [
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Haliclystus", "Space", 4), ("Catfish", "Time", 4), ("Macrochelys", "Charge", 4), ("Egret", "Mass", 4), ("Heron", "Mass", 4))]
HIVES = []
