"""A ferry that pulls itself across the river on a chain, back and over, back and over, all day long.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pullthechain"
SEED = 3936
NAME = "It Has Only Ever Been to the Other Side"
DESCRIPTION = "It is a piece of road with a railing. You drive on to it and it goes. It has got one chain, and the chain is on the bottom of the river, and it comes up at the front and goes round a wheel and goes down again at the back, and that is all there is to it. It cannot get lost. He has been across four hundred thousand times, and that is five times round the world, and he has never seen the bend. He would quite like to. There are two ducks who go every morning and come back at four. There is a bell on that side. If you ring it he comes, and if it is dark he comes in his pyjamas. They want to build a bridge. They have wanted to build a bridge since his grandfather. The chain is longer every year, and he takes out a link and gives it to somebody getting married."
ORIGIN = {
    "maker": "a chain that somebody left in a river",
    "today": "a piece of road with a railing",
    "needs": "a day off",
}
G0 = 456.0
H = W.frame([0.16, 0.96, 0.22], [0.95, -0.21, 0.20])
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


WET, DRY = 600.0, 622.0
BANK = 0.56


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def across(t):
    """Up from the middle, and along to the other side. The river goes the other way."""
    return X * math.cos(t) + Z * math.sin(t), Z * math.cos(t) - X * math.sin(t)


def link(w, c, along, side, K, hue):
    o = np.cross(along, side)
    w.part = "chain"
    for z in (-1, 1):
        w.plate(c + side * z * 11 * K, o, along, (8 * K, 8 * K, 34 * K), hue)
        w.plate(c + along * z * 19 * K, o, side, (8 * K, 8 * K, 15 * K), hue)


def chain(w):
    """On the bottom of the river, up at the front, round a wheel and down again at the back."""
    pts = []
    for i in range(400):
        t = -0.66 + 1.32 * i / 399
        u, f = across(t)
        a = abs(t)
        r = 486 + (WET + 30 - 486) * (1 - smooth(0.235, 0.43, a)) + (DRY - 480) * smooth(0.50, 0.60, a)
        pts.append(u * r + np.cross(u, f) * 104)
    k, last = 0, pts[0]
    for p in pts[1:]:
        if np.linalg.norm(p - last) < 45:
            continue
        v = W.unit(p - last)
        u = W.unit(p)
        g = W.unit(np.cross(v, u))
        c = (p + last) / 2
        if abs(math.atan2(c @ Z, c @ X)) > 0.20:
            link(w, c, v, g if k % 2 else W.unit(np.cross(g, v)), 1.35, C)
        k += 1
        last = p


def ferry(w):
    u, f = across(0.0)
    s = np.cross(u, f)
    c = u * (WET + 6)
    P = lambda x, y, z: c + f * x + u * y + s * z
    for i in range(5):
        x = -104 + 52 * i
        w.part = "deck"
        w.plate(P(x, 16, 0), u, f, (150, 9, 50), W.BLUE)
        for z in (-1, 1):
            w.part = "hull"
            w.plate(P(x, 0, z * 82), W.unit(s * z - u * 0.3), f, (38, 10, 50), B)
            w.part = "rail"
            w.plate(P(x, 46, z * 80), s, f, (7, 7, 51), C)
            w.plate(P(x + 22, 32, z * 80), s, u, (7, 7, 27), C)
    for z in (-1, 1):
        w.part = "ramp"                                           # you drive on to it and it goes
        w.plate(P(z * 164, 26, 0), W.unit(u - f * z * 0.28), f, (120, 8, 70), A)
        w.part = "gantry"
        for y in (-1, 1):
            w.plate(P(z * 118, 74, y * 72), f, u, (13, 13, 112), B)
        w.plate(P(z * 118, 134, 0), f, s, (15, 13, 160), B)
    for j in range(14):                                           # the wheel it goes round
        a = math.tau * j / 14
        e = f * math.cos(a) + u * math.sin(a)
        w.part = "drum"
        w.plate(P(0, 62, 104) + e * 46, e, s, (19, 10, 26), C if j % 2 else W.BLUE)
        if j % 2:
            w.plate(P(0, 62, 104) + e * 24, s, e, (8, 9, 30), W.BLUE)
    w.part = "cabin"
    for h in range(3):
        for z in (-1, 1):
            w.plate(P(0, 40 + 33 * h, -52 + z * 22), s, f, (31, 7, 56), A if h != 1 else W.BLUE)
            w.plate(P(z * 28, 40 + 33 * h, -52), f, s, (31, 7, 36), A)
    w.plate(P(0, 130, -52), u, f, (70, 8, 82), C)
    w.part = "people"
    person(w, P(-62, 21, 46), u, f, C, B, (2.7, 0.4), 0.9)
    for x, hue in ((52, A), (-6, B)):                             # two cars and a cow
        w.part = "car"
        for z in (-1, 1):
            w.plate(P(x, 36, 14 + z * 19), s, f, (24, 6, 50), hue)
        w.plate(P(x, 51, 14), u, f, (40, 6, 50), W.BLUE)
        w.plate(P(x, 65, 14), u, f, (32, 6, 26), hue)


def ducks(w):
    """Every morning, and back at four."""
    for i in range(12):
        t = -0.30 + 0.05 * (i % 6) * 2
        d = W.unit(across(t)[0] + Y * (0.42 + 0.11 * (i // 6)) * (1 if i % 2 else -1))
        f = W.unit(Z - d * (Z @ d))
        s = np.cross(d, f)
        c = d * (WET + 12)
        w.part = "duck"
        for z in (-1, 1):
            w.plate(c + s * z * 9, W.unit(s * z + d * 0.3), f, (24, 8, 44), A)
        w.plate(c + f * 25 + d * 23, f, d, (13, 13, 27), A)
        w.plate(c + f * 36 + d * 34, d, f, (10, 6, 16), C)
        w.plate(c - f * 30 + d * 10, W.unit(d + f * 0.6), f, (15, 5, 20), A)
    for i in range(26):                                           # and under them, everybody else
        a = 2.39996 * i
        d = W.unit(across(0.30 * math.sin(3.7 * i))[0] * math.cos(a) * 1.0 + Y * math.sin(a))
        d = W.unit(X * math.cos(a) + Y * math.sin(a) + Z * 0.34 * math.sin(3.7 * i))
        g = W.unit(np.cross(Z, d))
        s = np.cross(d, g)
        c = d * (512 + 18 * (i % 3))
        w.part = "fish"
        for z in (-1, 1):
            w.plate(c + s * z * 6, W.unit(s * z + g * 0.2), g, (23, 5, 36), (B, A, C)[i % 3])
            w.plate(c - g * 32 + d * z * 9, s, W.unit(-g + d * z * 0.8), (12, 4, 24), (B, A, C)[i % 3])


def water(w):
    """Only the tops of the waves, so that you can see the bottom."""
    rows = 9
    for h in range(rows):
        lat = -0.42 + 0.84 * h / (rows - 1)
        n = 44
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = X * math.cos(a) + Y * math.sin(a)
            d = W.unit(e * math.cos(lat) + Z * math.sin(lat))
            if d @ X > 0.90 and abs(d @ Y) < 0.24 and abs(d @ Z) < 0.36:
                continue
            t = np.cross(Z, e)
            w.part = "wave"
            w.plate(d * (WET + 5 * math.sin(5 * a + 2 * h)), W.unit(d + t * 0.25 * math.sin(5 * a + 2 * h)), t, (24, 7, 58), A if (i + h) % 3 else W.BLUE)


def shores(w):
    n = 66
    for z in (-1, 1):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            e = X * math.cos(a) + Y * math.sin(a)
            t = np.cross(Z, e)
            for h in range(4):
                lat = z * (BANK - 0.075 + 0.025 * h)
                d = W.unit(e * math.cos(lat) + Z * math.sin(lat))
                if h == 3 and abs(e @ Y) < 0.09 and e @ X > 0:
                    continue
                w.part = "shore"
                w.plate(d * (490 + 37 * h), W.unit(-Z * z + d * 0.45), t, (38, 13, math.tau * 545 * math.cos(lat) / n * 0.97), (B, W.BLUE, B, C)[h])
        for i in range(6):                                        # somebody always wants to be on the other side
            t = z * (0.72 + 0.115 * i)
            u, g = across(t)
            s = np.cross(u, g)
            c = u * (DRY + 6)
            w.part = "road"
            w.plate(c, u, g, (84, 10, 70), W.BLUE)
            if i in (1, 2, 4):
                w.part = "car"
                for y in (-1, 1):
                    w.plate(c + s * (y * 19) + u * 21, s, g, (24, 6, 52), (A, C, B)[i % 3])
                w.plate(c + u * 36, u, g, (40, 6, 52), W.BLUE)
                w.plate(c + u * 51, u, g, (32, 6, 27), (A, C, B)[i % 3])
        u, g = across(z * 0.68)                                   # ring it, and he comes
        s = np.cross(u, g)
        c = u * (DRY + 6) + s * 84
        w.part = "bell"
        for y in (-22, 22):
            w.plate(c + s * y + u * 52, g, u, (9, 9, 104), C)
        w.plate(c + u * 106, g, s, (11, 11, 62), C)
        for j in range(6):
            o = s * math.cos(math.tau * j / 6) + g * math.sin(math.tau * j / 6)
            w.plate(c + u * 76 + o * 13, W.unit(o + u * 0.35), u, (15, 5, 34), A)
        w.part = "people"
        person(w, c + s * 54, u, -s, (B, A)[z > 0], W.BLUE, (1.6, 0.5), 0.9)


def far_side(w):
    for i in range(44):
        v = W.fibonacci(44)[i]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if abs(d @ Z) < 0.62 or (abs(d @ Y) < 0.22 and d @ X > -0.1):
            continue
        x, y = W.tangent_pair(d)
        if i % 3 == 0:
            cottage(w, d * (rise(d) + 5), d, x * math.cos(i) + y * math.sin(i), 1.05, (C, B, A)[i // 3 % 3], (B, C, B)[i // 3 % 3])
        else:
            round_tree(w, d * (rise(d) + 5), d, 0.8 + 0.4 * ((i * 0.618) % 1), (A, B)[i % 2])
    for z in (-1, 1):                                             # some pegs, for a bridge
        for i in range(4):
            u, g = across(z * (0.60 + 0.07 * i))
            c = W.unit(u * math.cos(2.4) + Y * math.sin(2.4) + Z * z * 0.0) if False else W.unit(-X * math.cos(0.62) + Z * z * math.sin(0.62) + Y * (0.13 * i - 0.2))
            w.part = "peg"
            w.plate(c * (DRY + 34), Z, c, (9, 9, 64), C)


def rise(d):
    return DRY + 9 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Y)) * smooth(0.6, 0.75, abs(d @ Z))


def land_(w):
    ground(w, rise, 32, lambda d, i, h: ("grass", (A, W.BLUE, B)[(i // 3 + h // 2) % 3], (i + 2 * h) % 7 == 0, 0) if abs(d @ Z) > 0.575 else None)
    ground(w, lambda d: 468 + 6 * math.sin(7 * (d @ Y)) * math.sin(6 * (d @ X)), 26, lambda d, i, h: ("bed", W.BLUE if (i + h) % 3 else B, (i + 2 * h) % 6 == 0, 0) if abs(d @ Z) < 0.46 else None)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ferry(w)
    chain(w)
    ducks(w)
    shores(w)
    far_side(w)
    water(w)
    land_(w)
    core(w)
    air.fill(w, "car", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "people", "chain", "drum", "rail", "ramp", "gantry", "car", "cabin", "deck", "hull", "bell", "duck", "fish", "peg", "road", "house", "roof", "trunk", "leaf", "wave", "shore", "bed", "grass", "core")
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
    "whole": look(X * 1020 + Y * 420, X * 330, 104, Y),
    "ferry": look(X * 780 + Y * 260 - Z * 170, X * 640, 100, X),
    "under": look(W.unit(X + Z * 0.05 + Y * 0.42) * 540, X * 560, 110, X),
    "queue": look(across(1.15)[0] * 760 + Y * 60, across(0.3)[0] * 620, 104, across(0.8)[0]),
    "river": look(W.unit(X * 0.6 + Y * 0.8) * 680, W.unit(X * 1.0 + Y * 0.1) * 600, 106, W.unit(X + Y)),
    "far": look(-X * 900 + Y * 420 + Z * 160, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Buoys", "cytoplasm": ("Fare", "streams"), "sky": "Whosnext"}
FLORA = [
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Time", 4), ("Apalone", "Mass", 4), ("Phoenicopterus", "Space", 4), ("TreeFrog", "Charge", 4), ("Paddlefish", "Mass", 4))]
HIVES = []
