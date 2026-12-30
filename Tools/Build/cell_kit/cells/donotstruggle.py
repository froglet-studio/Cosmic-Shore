"""It is quite safe as long as nobody moves, and everybody has moved.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "donotstruggle"
SEED = 2957
NAME = "That Is Just His Hat"
DESCRIPTION = "It looks like sand and there was a notice, but the notice has gone in. All over the core there are places where the ground goes slowly round, and in the middle of each one is something that somebody was very fond of. There is a grand piano, going down by the bow. There is a knight, who is up to the neck and still holding out the lance. There is a bus stop, and a person is still waiting at it. Six people have made a chain and are pulling somebody out by the wrists, and they have stopped for a rest. One of the places has nothing in it but a hat. Fly low round the rims and look down into the middles."
ORIGIN = {
    "maker": "water, coming up from under sand",
    "today": "the ground here is as solid all the way down as it is at the top",
    "needs": "ground that goes round and down very slowly and does not give things back",
}
G0 = 456.0
H = W.frame([0.20, 0.55, 0.81], [-0.42, 0.83, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

RIM = 150.0
POOLS = [(0.20, 0.10, "piano"), (1.25, -0.42, "knight"), (2.05, 0.30, "stop"), (3.05, -0.12, "chain"), (4.05, 0.40, "hat"), (4.75, -0.40, "umbrella"), (5.55, 0.22, "car"), (1.05, 0.92, "ladder"), (3.35, -1.02, "bike"), (4.40, 1.20, "clock")]


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def pool(a, e):
    d = on(a, e)
    s, f = W.tangent_pair(d)
    return d, s, f


def whirl(w, a, e, k):
    """Rings of sand going down in a whorl, light and dark bands wound in."""
    d, s, f = pool(a, e)
    w.part = "whirl"
    for i in range(7):
        r = 26 + 25 * i
        h = 104 - 78 * math.exp(-((r - 30) / 74) ** 2) - (26 if i == 6 else 0)
        n = max(6, round(math.tau * r / 38))
        slope = (0.95, 0.80, 0.80, 0.55, 0.30, 0.05, -0.8)[i]
        for j in range(n):
            b = math.tau * j / n + 0.42 * i
            o = s * math.cos(b) + f * math.sin(b)
            g = np.cross(d, o)
            band = int((math.tau * j / n * 3 / math.tau + 0.02) % 1 * 3)
            w.plate(d * (G0 + h) + o * r, W.unit(d - o * slope), W.unit(g - o * 0.35 - d * 0.35 * slope), (28 * math.sqrt(1 + slope * slope) * 0.86, 8, math.tau * r / n * 0.93), ((B, A, C)[k % 3], W.BLUE, W.BLUE)[band] if i < 6 else (B, A, C)[k % 3])


def thing(w, a, e, what):
    d, s, f = pool(a, e)
    b = d * (G0 + 44)
    w.part = "thing"
    if what == "piano":
        u = W.unit(d + f * 0.42)
        g = W.unit(f - u * (f @ u))
        r = np.cross(u, g)
        c = b + u * 52
        for i in range(4):
            x = (62, 58, 44, 27)[i]
            w.plate(c + g * (i * 36 - 40), u, r, (34, 9, x * 2 * 0.95), C)
            for z in (-1, 1):
                w.plate(c + g * (i * 36 - 40) + r * z * x - u * 19, W.unit(r * z + g * 0.25 * (i > 1)), g, (30, 8, 34), C)
        w.plate(c + g * 30 + r * -44 + u * 48, W.unit(r + u * 0.55), g, (104, 7, 128), C)            # the lid, up
        for i in range(12):
            w.plate(c - g * 68 + r * (i - 5.5) * 10 - u * 8, u, g, (8.4, 6, 27), A if i % 3 != 1 else B)
    elif what == "knight":
        c = b + d * 34
        for i in range(7):
            q = math.tau * i / 7
            o = s * math.cos(q) + f * math.sin(q)
            for z in range(2):
                w.plate(c + o * (29 - 4 * z) + d * (30 * z), W.unit(o + d * 0.2 * z), d, (26 - 4 * z, 7, 28), A if not (i in (1, 2) and z) else B)
        w.plate(c + d * 50, d, s, (34, 7, 34), A)
        for i in range(4):
            w.plate(c + d * (62 + 14 * i) - f * (8 + 9 * i), W.unit(d - f * 0.4), f, (15, 9, 30), C)
        g = W.unit(s * 0.9 + d * 0.62 + f * 0.2)
        for i in range(4):
            w.plate(c + s * 52 + g * (i * 62), W.tangent_pair(g)[0], g, (11 - 2 * i, 11 - 2 * i, 58), C if i % 2 else W.BLUE)
        w.plate(c + s * 52 + d * 8, d, s, (26, 26, 26), A)
        w.plate(c + s * 52 + g * 205 - d * 24, f, g, (38, 6, 52), B)
    elif what == "stop":
        for i in range(3):
            w.plate(b + d * (30 + 52 * i) + s * 8 * i, f, W.unit(d + s * 0.16), (9, 9, 50), W.BLUE)
        w.plate(b + d * 188 + s * 28, f, s, (52, 8, 62), C)
        w.plate(b + d * 188 + s * 28 + f * 8, f, s, (17, 6, 42), A)
        w.part = "people"
        person(w, b + s * 62 - d * 34, d, W.unit(f), A, C, (0.3, 0.3), 1.15)
    elif what == "chain":
        w.part = "people"
        for i in range(6):
            p = W.unit(d * G0 + s * (112 + 47 * i))
            back = W.unit(-s - p * (-s @ p))
            person(w, p * (G0 + (92 if i < 2 else 34 if i > 2 else 60)), W.unit(p - back * 0.42), back, (C, A, B)[i % 3], (A, C, W.BLUE)[i % 3], (1.55, 1.55), 1.0)
        person(w, b - d * 30, W.unit(d + s * 0.35), s, C, B, (2.0, 2.0), 1.15)
    elif what == "hat":
        for j in range(10):
            q = math.tau * j / 10
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(b + d * 20 + o * 43, W.unit(d - o * 0.15), np.cross(d, o), (25, 6, 26), C)
            if j < 8:
                q = math.tau * j / 8
                o = s * math.cos(q) + f * math.sin(q)
                w.plate(b + d * 32 + o * 27, o, d, (20, 6, 22), A)
                w.plate(b + d * 56 + o * 26, W.unit(o + d * 0.2), d, (20, 6, 25), C)
        w.plate(b + d * 71, d, s, (38, 6, 38), C)
    elif what == "umbrella":
        w.plate(b + d * 74, f, W.unit(d + s * 0.15), (7, 7, 118), W.BLUE)
        t = b + d * 128 + s * 9
        for i in range(3):
            q = (0.32, 0.80, 1.25)[i]
            n = 8
            for j in range(n):
                y = math.tau * j / n
                o = s * math.cos(y) + f * math.sin(y)
                m = W.unit(d * math.cos(q) + o * math.sin(q))
                x = 78 * math.sin(q)
                w.plate(t + (d * math.cos(q) + o * math.sin(q)) * 78 - d * 48, m, np.cross(d, o), (36, 6, math.tau * x / n * 0.90), C if j % 2 else A)
        w.part = "people"
        person(w, b - d * 62 + s * 26, d, f, B, B, (2.9, 0.3), 1.0)
    elif what == "car":
        u = W.unit(d + s * 0.75)
        g = W.unit(s - u * (s @ u))
        c = b + d * 30
        for z in (-1, 1):
            w.plate(c + f * z * 38 + u * 8, f, g, (32, 8, 158), A)
            w.plate(c + f * z * 34 + u * 38 - g * 6, W.unit(f * z + u * 0.25), g, (28, 7, 76), W.BLUE)
            for x in (-1, 1):
                for j in range(6):
                    y = math.tau * j / 6
                    o = g * math.cos(y) + u * math.sin(y)
                    w.plate(c + f * z * 47 + g * x * 48 - u * 10 + o * 16, o, np.cross(f, o), (12, 7, 17), B)
        w.plate(c + u * 54 - g * 6, u, g, (66, 8, 70), A)
        for x in (-1, 1):
            w.plate(c + u * 25 + g * x * 60, u, g, (72, 8, 42), A)
            w.plate(c + g * x * 82 + u * 8, g, f, (30, 8, 74), C)
    elif what == "ladder":
        for z in (-1, 1):
            for i in range(3):
                w.plate(b + s * z * 27 + d * (24 + 60 * i), s, d, (10, 10, 57), C)
        for i in range(6):
            w.plate(b + d * (12 + 29 * i), d, s, (8, 8, 46), W.BLUE)
        w.part = "people"
        person(w, b + d * 158, d, f, A, C, (2.8, 1.2), 1.0)
    elif what == "bike":
        u = W.unit(d + f * 0.25)
        for x, h in ((-46, 6), (46, 42)):
            for j in range(10):
                y = math.tau * j / 10
                o = s * math.cos(y) + u * math.sin(y)
                w.plate(b + s * x + u * h + o * 34, o, np.cross(f, o), (8, 6, 20), C)
        for p, q in (((-46, 6), (-6, 58)), ((-6, 58), (38, 82)), ((46, 42), (36, 96)), ((-6, 58), (4, 18)), ((4, 18), (38, 80))):
            p, q = b + s * p[0] + u * p[1], b + s * q[0] + u * q[1]
            w.plate((p + q) / 2, f, q - p, (7, 7, np.linalg.norm(q - p) * 0.9), A)
        w.plate(b + s * 36 + u * 102, u, f, (9, 7, 54), B)
        w.plate(b + s * -8 + u * 72, u, s, (17, 7, 30), B)
    else:                                                       # a long case clock, which has stopped
        u = W.unit(d + s * 0.30 - f * 0.12)
        g = W.unit(f - u * (f @ u))
        r = np.cross(u, g)
        for i in range(3):
            for z in (-1, 1):
                w.plate(b + u * (28 + 46 * i) + r * z * 26, r, u, (30, 7, 44), C)
                w.plate(b + u * (28 + 46 * i) + g * z * 17, g, u, (44, 7, 44), C)
        t = b + u * 178
        for j in range(12):
            y = math.tau * j / 12
            o = r * math.cos(y) + u * math.sin(y)
            w.plate(t + o * 37, o, np.cross(g, o), (30, 7, 19), C)
        w.plate(t + g * 8, g, u, (56, 6, 56), W.BLUE)
        for y, x in ((0.6, 24), (2.6, 17)):
            o = r * math.cos(y) + u * math.sin(y)
            w.plate(t + g * 15 + o * x * 0.5, g, o, (6, 5, x), B)


def sand(w):
    """Long ripples, and they bend round the places."""
    w.part = "sand"
    mids = [on(a, e) for a, e, _ in POOLS]
    m = 26
    for i in range(m):
        e = math.pi * (i + 0.5) / m - math.pi / 2
        n = max(5, round(math.tau * G0 * math.cos(e) / 84))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = on(a, e + 0.05 * math.sin(3 * a))
            if max(d @ q for q in mids) > math.cos(0.415):
                continue
            t = W.unit(np.cross(Y, d))
            w.plate(d * (G0 + 20), W.unit(d + np.cross(d, t) * 0.42), t, (math.pi * G0 / m * 0.86, 9, math.tau * G0 * math.cos(e) / n * 0.93), W.BLUE if i % 6 else B)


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


def core(w):
    ball(w, 30, 11, lambda lat, q: (W.BLUE, 0))


def build(w):
    for k, (a, e, what) in enumerate(POOLS):
        thing(w, a, e, what)
        whirl(w, a, e, k)
    sand(w)
    core(w)
    land.first(w, "people", "thing", "whirl", "sand", "core")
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


def over(k, back, h, side=0.0, to=70):
    a, e, _ = POOLS[k]
    d, s, f = pool(a, e)
    return look(d * (G0 + h * 0.75 + 110) - f * back * 0.62 + s * side, d * (G0 + to * 0.5), 88, d)


SHOTS = {
    "whole": look(on(0.35, 0.05) * 1110, X * 0, 84, Y),
    "piano": over(0, 250, 215, 60, 70),
    "knight": over(1, 260, 190, -40, 90),
    "chain": over(3, 300, 220, 150, 40),
    "hat": over(4, 215, 240, 0, 40),
    "stop": over(2, 270, 190, -90, 100),
}
PARTS = {"nucleus": "Masks", "membrane": "Hands", "cytoplasm": ("Vespers", "streams"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 4), ("Beetle", "Mass", 4), ("Swallow", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
