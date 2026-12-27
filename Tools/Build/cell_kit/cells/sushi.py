"""It has been round twice already. Leave it.
"""
import math

import numpy as np

import land
import world as W

KEY = "sushi"
SEED = 1907
NAME = "That One Has Been Round Twice"
DESCRIPTION = "A conveyor belt winds round the whole world without an end, and lunch goes by on it one small plate at a time. Rolls, rice and salmon, prawns with their tails up, cones, and one pudding nobody has claimed. The customers sit along it on tall stools. Get on the belt and go round with the plates, or go through the middle of a roll as big as a house."
ORIGIN = {
    "maker": "a cook with short arms and a great many customers",
    "today": "food in this sea is chased, or waits to be found",
    "needs": "a road that carries things past whoever is hungry",
}
G0 = 456.0
M = 260


def seam(t):
    """The line on a tennis ball, going in and out as it goes round."""
    a, b = 0.74, 0.26
    d = W.unit(np.array([a * math.cos(t) + b * math.cos(3 * t), 2 * math.sqrt(a * b) * math.sin(2 * t), a * math.sin(t) - b * math.sin(3 * t)]))
    return d * (705 + 62 * math.sin(4 * t + 0.6))


LINE = W.resample(np.array([seam(math.tau * i / 900) for i in range(901)]), 33)
L = len(LINE) - 1


def on(i, side=0.0, h=0.0):
    """(point, up, along, across) at step i of the belt."""
    a, b, c = LINE[int(i - 1) % L], LINE[int(i) % L], LINE[int(i + 1) % L]
    f = W.unit(c - a)
    u = W.unit(b)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    p = b + (c - b) * (i % 1.0)
    return p + s * side + u * h, u, f, s


def belt(w):
    for i in range(L):
        p, u, f, s = on(i + 0.5)
        w.part = "belt"
        w.plate(p, u, f, (92, 6, 30.5), W.BLUE)
        w.part = "rail"
        for z in (-1, 1):
            w.plate(p + s * 53 * z + u * 5, s, f, (15, 9, 31.5), W.TEAMS[1])
        if i % 9 == 4:
            w.part = "rail"
            for z in (-1, 1):
                w.plate(p - u * 22 + s * 34 * z, f, W.unit(u - s * 0.4 * z), (9, 9, 34), W.BLUE)
            w.plate(p - u * 41, u, s, (12, 8, 52), W.TEAMS[1])
            w.sow(p - u * 48, -u, (W.LEDGE, W.CLIMB)[(i // 9) % 2])


def disc(w, c, u, f, r, hue, n=10, thick=5):
    s = np.cross(u, f)
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + o * r * 0.74 + u * 3, W.unit(u - o * 0.28), np.cross(u, o), (r * 0.52, thick, math.tau * r * 0.80 / n * 0.96), hue)
    w.plate(c, u, f, (r * 0.62, thick, r * 0.62), hue)


def roll(w, c, v, r, long, wrap, hearts, hollow=False):
    """Seaweed outside, rice inside it, and something good in the middle. v goes through it."""
    x, _ = W.tangent_pair(v)
    y = np.cross(v, x)
    n = 14
    w.part = "seaweed"
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * r, o, v, (math.tau * r / n * 0.95, r * 0.09, long), wrap)
    w.part = "rice"
    for ring, m in ((0.80, 13), (0.58, 9)):
        for i in range(m):
            a = math.tau * (i + 0.5) / m + ring
            o = x * math.cos(a) + y * math.sin(a)
            g = W.unit(np.cross(v, o) + o * 0.4 * math.sin(4 * i))
            w.plate(c + o * r * ring, v, g, (r * 0.17, long * (0.96 if i % 2 else 1.06), r * 0.30), W.BLUE)
    if hollow:
        return
    w.part = "filling"
    for i, hue in enumerate(hearts):
        a = math.tau * i / len(hearts)
        o = (x * math.cos(a) + y * math.sin(a)) * (r * 0.23 if len(hearts) > 1 else 0)
        w.plate(c + o, v, W.unit(x + y * i), (r * 0.36, long * 1.12, r * 0.36), hue)


def rice(w, c, u, f, q):
    s = np.cross(u, f)
    w.part = "rice"
    for i in range(3):
        for j in range(2):
            w.plate(c + f * (i - 1) * 17 * q + s * (j - 0.5) * 17 * q + u * 8 * q, u, W.unit(f + s * 0.4 * math.sin(5 * i + 3 * j)), (15 * q, 15 * q, 16 * q), W.BLUE)


def slab(w, c, u, f, q, hue, stripe):
    """A slice of fish laid over, hanging down at both ends."""
    s = np.cross(u, f)
    w.part = "fish"
    for i in range(5):
        x = i - 2
        drop = 1.7 * x * x
        v = W.unit(f - u * 0.21 * x)
        w.plate(c + f * x * 14 * q + u * (22 - drop) * q, np.cross(v, s), v, (35 * q, 8 * q, 13.4 * q), hue if i % 2 == 0 else stripe)


def lunch(w, kind, c, u, f, q, k):
    s = np.cross(u, f)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    if kind == 0:                                                # salmon
        rice(w, c, u, f, q)
        slab(w, c, u, f, q, W.TEAMS[2], W.BLUE)
    elif kind == 1:                                              # three little rolls, one of them over
        for i in range(3):
            a = math.tau * i / 3
            p = c + (f * math.cos(a) + s * math.sin(a)) * 23 * q
            v = u if i else W.unit(f * 0.9 + u * 0.35)
            roll(w, p + u * (15 if i else 19) * q, v, 18 * q, 27 * q, W.TEAMS[1], (B if B != W.TEAMS[1] else W.TEAMS[0],))
    elif kind == 2:                                              # a prawn
        rice(w, c, u, f, q)
        w.part = "fish"
        for i in range(5):
            x = i - 2
            v = W.unit(f + u * 0.12 * x)
            w.plate(c + f * x * 13 * q + u * (21 + 0.8 * x * x) * q, np.cross(v, s), v, (28 * q - 3 * i * q, 10 * q, 12 * q), W.TEAMS[2] if i % 2 == 0 else W.TEAMS[0])
        for z in (-1, 1):
            v = W.unit(f + u * 0.9 + s * 0.6 * z)
            w.plate(c + f * 41 * q + u * 36 * q + s * 8 * q * z, np.cross(v, s), v, (13 * q, 5 * q, 25 * q), W.TEAMS[2])
    elif kind == 3:                                              # a boat of seaweed full of roe
        w.part = "seaweed"
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            o = f * math.cos(a) * 28 + s * math.sin(a) * 18
            t = -f * math.sin(a) * 28 + s * math.cos(a) * 18
            w.plate(c + (o + u * 17) * q, np.cross(W.unit(t), u), t, (30 * q, 4 * q, np.linalg.norm(t) * math.tau / 10 * 0.94 * q), W.TEAMS[1])
        w.part = "filling"
        for i in range(12):
            a = 2.4 * i
            r = 4.6 * math.sqrt(i + 0.5)
            p = c + (f * math.cos(a) * r * 1.4 + s * math.sin(a) * r * 0.85 + u * (35 + 3 * (i % 3))) * q
            w.plate(p, u, W.unit(f + s * math.sin(i)), (9 * q, 9 * q, 9 * q), W.TEAMS[2])
        w.part = "rice"
        w.plate(c + u * 14 * q, u, f, (24 * q, 18 * q, 40 * q), W.BLUE)
    elif kind == 4:                                              # a cone
        v = W.unit(u * 0.72 + f * 0.70)
        x, _ = W.tangent_pair(v)
        y = np.cross(v, x)
        w.part = "seaweed"
        for j in range(3):
            r = 7 + 9 * j
            for i in range(8):
                a = math.tau * (i + 0.5) / 8
                o = x * math.cos(a) + y * math.sin(a)
                w.plate(c - f * 26 * q + v * (15 + 22 * j) * q + o * r * q, W.unit(o - v * 0.40), v, (math.tau * r / 8 * 0.94 * q, 4 * q, 22 * q), W.TEAMS[1])
        w.part = "filling"
        for i in range(7):
            a = math.tau * i / 7
            o = (x * math.cos(a) + y * math.sin(a)) * 13
            w.plate(c - f * 26 * q + (v * (72 + 4 * (i % 3)) + o) * q, x, W.unit(v + o * 0.03), (8 * q, 8 * q, 32 * q), (A, C, W.BLUE)[i % 3])
    elif kind == 5:                                              # the pudding
        w.part = "filling"
        for j in range(3):
            r = 27 - 4 * j
            for i in range(9):
                a = math.tau * (i + 0.5) / 9
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + (o * r + u * (9 + 14 * j)) * q, W.unit(o + u * 0.28), np.cross(u, o), (13.4 * q, 6 * q, math.tau * r / 9 * 0.95 * q), W.TEAMS[0])
        w.plate(c + u * 46 * q, u, f, (36 * q, 7 * q, 36 * q), W.TEAMS[2])
        w.plate(c + u * 56 * q, u, W.unit(f + s), (12 * q, 12 * q, 12 * q), W.TEAMS[1])
    else:                                                        # two triangles of rice with a seaweed handle
        for z in (-1, 1):
            m = c + s * 17 * z * q
            w.part = "rice"
            for i, wide in enumerate((56, 42, 27, 12)):
                w.plate(m + u * (9 + 14 * i) * q, s, f, (13.4 * q, 22 * q, wide * q), W.BLUE)
            w.part = "seaweed"
            w.plate(m + u * 11 * q, s, u, (17 * q, 25 * q, 24 * q), W.TEAMS[1])


def plates(w):
    n = L // 4
    for k in range(n):
        p, u, f, s = on(4 * k + 1.5, 0, 7)
        w.part = "plate"
        disc(w, p, u, f, 47, W.TEAMS[(k * 2) % 3])
        if k % 11 == 6:
            continue                                             # somebody was quick
        q = 1.1
        lunch(w, (0, 1, 2, 3, 0, 4, 1, 6, 2)[k % 9] if k != n // 2 else 5, p + u * 5, u, W.unit(f + s * 0.5 * math.sin(3 * k)), q, k)


def customers(w):
    for k in range(L // 9):
        z = 1 if k % 2 else -1
        i = 9 * k + 2.5
        p, u, f, s = on(i, 128 * z, -62)
        inn = -s * z
        hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "stool"
        disc(w, p, u, f, 24, trim, 6, 7)
        w.plate(p - u * 38, f, u, (9, 9, 66), W.BLUE)
        w.plate(p - u * 75, u, f, (40, 6, 40), W.BLUE)
        w.part = "customer"
        g = W.unit(inn + f * 0.3 * math.sin(2 * k))
        x = np.cross(u, g)
        w.plate(p + u * 32 + g * 2, g, u, (38, 20, 46), hue)
        w.plate(p + u * 71 + g * 7, g, u, (23, 23, 25), W.BLUE)
        w.plate(p + u * 86 + g * 4, u, g, (27, 7, 28), trim)
        for e in (-1, 1):
            w.plate(p + u * 9 + g * 22 + x * 10 * e, u, g, (14, 14, 34), trim)
            w.plate(p - u * 18 + g * 35 + x * 10 * e, g, u, (12, 12, 40), trim)
        w.plate(p + u * 38 + g * 27 + x * 20, u, W.unit(g + u * 0.35), (10, 10, 44), hue)
        for e in (-1, 1):                                        # and the chopsticks, ready
            v = W.unit(g + u * 0.18 + x * 0.09 * e)
            w.plate(p + u * 47 + g * 66 + x * (20 + 5 * e), u, v, (4, 4, 46), W.TEAMS[2])
        if k % 3 == 0:                                           # the ones already eaten
            w.part = "plate"
            for h in range(2 + k % 4):
                b = on(i + 2.2, 82 * z, 12 + 9 * h)
                w.plate(b[0], u, f, (32, 6, 32), W.TEAMS[(h + k) % 3])


def giants(w):
    """What everybody is thinking about: the same thing, larger, and being picked up."""
    spots = [W.unit(v) for v in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]
    for k, d in enumerate(spots):
        a, b = W.tangent_pair(d)
        f = W.unit(a * math.cos(1.3 * k) + b * math.sin(1.3 * k))
        c = d * (760 + 45 * (k % 2))
        s = np.cross(d, f)
        if k % 2 == 0:
            v = W.unit(f + d * 0.25)
            roll(w, c, v, 118, 110, W.TEAMS[1], (), True)        # a way through
            x, _ = W.tangent_pair(v)
            y = np.cross(v, x)
            w.part = "filling"
            for i in range(9):
                t = math.tau * (i + 0.5) / 9
                o = x * math.cos(t) + y * math.sin(t)
                w.plate(c + o * 50, o, v, (33, 9, 124), W.TEAMS[2] if i % 3 else W.TEAMS[0])
            up = W.unit(np.cross(s, v))
            grip = 126
        else:
            lunch(w, 0 if k == 1 else 2, c - d * 40, d, f, 3.6, k)
            up, grip = d, 68
        side = W.unit(np.cross(up, W.unit(f - up * (f @ up)))) if k % 2 == 0 else s
        w.part = "chopstick"
        for e in (-1, 1):
            tip = c + side * e * grip - up * 12 + (d * 6)
            back = c + up * 40 + side * e * 40 + W.unit(up * 0.75 + f * 0.8) * 420
            for h in range(9):
                p = tip + (back - tip) * (h + 0.5) / 9
                if np.linalg.norm(p) > 1140:
                    break
                g = 11 + 1.3 * h
                w.plate(p, side, back - tip, (g, g, np.linalg.norm(back - tip) / 9 * 0.95), W.TEAMS[0] if h > 6 or h == 5 else W.TEAMS[(k + 2) % 3])


def lanterns(w):
    for i, d in enumerate(W.fibonacci(34)):
        c = d * (985 + 60 * (i % 3))
        if min(np.linalg.norm(LINE - c, axis=1)) < 150 or abs(d[0] * d[1] * d[2]) > 0.13:
            continue
        a, b = W.tangent_pair(d)
        w.part = "lantern"
        for j in range(5):
            h = (j - 2) * 17
            r = 34 * math.sqrt(1 - (h / 52) ** 2)
            for q in range(8):
                t = math.tau * (q + 0.5) / 8
                o = a * math.cos(t) + b * math.sin(t)
                w.plate(c + d * h + o * r, W.unit(o + d * h * 0.02), np.cross(d, o), (13, 4, math.tau * r / 8 * 0.95), W.TEAMS[2] if j != 2 else W.TEAMS[i % 2])
        for z in (-1, 1):
            w.plate(c + d * 45 * z, d, a, (26, 7, 26), W.TEAMS[1])
        w.plate(c - d * 74, a, d, (4, 4, 44), W.BLUE)


def ground(w):
    """The wrapping paper: a sea of overlapping fans."""
    H = W.frame([0.2, 0.9, 0.3], [0.9, -0.2, 0.1])
    m = 13
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 168))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = H[:, 1] * math.sin(lat) + o * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            k = np.cross(d, g) * 1.0
            k = H[:, 1] * math.cos(lat) - o * math.sin(lat)
            foot = d * (G0 - 8) - k * 46
            hue = W.TEAMS[(i + j) % 3]
            for ring, rr in enumerate((96, 72, 48)):
                w.part = "fan"
                q = 7 - ring
                for x in range(q):
                    a = math.pi * ((x + 0.5) / q) * 0.80 + 0.10 * math.pi
                    v = g * math.cos(a) + k * math.sin(a)
                    p = W.unit(foot + v * rr) * (G0 - 10 - 3 * ring)
                    u = W.unit(p)
                    t = W.unit(np.cross(u, v))
                    w.plate(p, u, t, (17, 6, math.pi * 0.80 * rr / q * 0.95), hue if ring == 1 else W.BLUE)
            w.plate(W.unit(foot + k * 14) * (G0 - 18), d, g, (44, 6, 44), hue)
            if (i + j) % 2:
                w.sow(W.unit(foot + k * 14) * (G0 - 14), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) // 2 % 3])


def build(w):
    plates(w)
    giants(w)
    belt(w)
    customers(w)
    lanterns(w)
    ground(w)
    land.first(w, "fish", "filling", "seaweed", "rice", "chopstick", "customer", "plate", "rail", "belt", "stool", "lantern", "fan")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def ride(i, side, h, ahead, to=0.0, th=20, fov=86):
    return look(on(i, side, h)[0], on(i + ahead, to, th)[0], fov, on(i)[1])


def giant(k, back, across, h, fov=84):
    d = W.unit(((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))[k])
    a, b = W.tangent_pair(d)
    f = W.unit(a * math.cos(1.3 * k) + b * math.sin(1.3 * k))
    return look(d * (760 + h) - f * back + np.cross(d, f) * across, d * 770, fov, d)


SHOTS = {
    "whole": {"azimuth": 118, "elevation": 30, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "belt": ride(20, -20, 120, 7),
    "customers": ride(74, 40, 105, 6, 20, 10),
    "roll": giant(0, 330, 40, 60),
    "giant": giant(1, 210, 230, 110),
    "lunch": ride(140, -90, 130, 4, 0, 10, 80),
}
PARTS = {"nucleus": "Segments", "membrane": "Veins", "cytoplasm": ("Spoon", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crane", "Space", 3), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
