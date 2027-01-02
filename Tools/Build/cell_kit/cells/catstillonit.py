"""The trick with the tablecloth, half way through.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "catstillonit"
SEED = 3151
NAME = "He Did Not Know the Cat Was on It"
DESCRIPTION = "The table was laid for twelve, with the good glasses and the candles lit. Uncle said that he could take the cloth out from under all of it, and that it was only a matter of being quick. And he has. Look at that, not a drop spilled, not a spoon out of line. The cloth has come off the table and gone right round the room behind him in one long wave, and everybody has started to clap. Fly along inside the wave, over the squares. The cat was asleep on it. She has just woken up and she is going past the piano."
ORIGIN = {
    "maker": "an uncle, after the pudding",
    "today": "a sheet that is let go of at one end first",
    "needs": "things that would sooner stay where they are",
}
G0 = 456.0
H = W.frame([0.42, 0.42, 0.80], [-0.28, 0.87, -0.40])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

LONG = 5.0


def cloth(q, b):
    """q along the pull, b across it from -1 to 1; the first turn still lies on the table."""
    t = max(0.0, (q - 0.75) / (LONG - 0.75))
    r = G0 + 20 + 560 * t ** 1.15
    r += 46 * min(1, 3.0 * t) * (1 - 0.35 * t) * math.sin(5.6 * (q - 0.75) + 0.9 * b) + 20 * t * math.sin(5 * b + 3 * q)
    lat = b * (0.80 - 0.56 * t) + 0.16 * math.sin(1.9 * q) * min(1, 2 * t)
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)) * r


def sheet(w):
    n, m = 104, 13
    for i in range(n):
        q, q2 = LONG * i / n - 0.55, LONG * (i + 1) / n - 0.55
        for j in range(m):
            b, b2 = 2 * j / m - 1, 2 * (j + 1) / m - 1
            p00, p10, p01, p11 = cloth(q, b), cloth(q2, b), cloth(q, b2), cloth(q2, b2)
            v = (p10 + p11 - p00 - p01) / 2
            s = (p01 + p11 - p00 - p10) / 2
            edge = j in (0, m - 1)
            hue = B if edge else (A if (i // 3 + j) % 2 else W.BLUE)
            w.part = "hem" if edge else "cloth"
            w.plate((p00 + p10 + p01 + p11) / 4, np.cross(v, s), v, (np.linalg.norm(s) * 0.97, 7, np.linalg.norm(v) * 0.97), hue)
            if edge and i % 2 == 0:                               # fringe
                w.part = "fringe"
                e = W.unit(s) * (1 if j else -1)
                c = (p01 + p11) / 2 if j else (p00 + p10) / 2
                w.plate(c + e * 17, np.cross(v, s), e, (8, 6, 27), C)


def uncle(w):
    """At the end of it, going backwards."""
    q = LONG - 0.55
    c = cloth(q, 0.0)
    v = W.unit(cloth(q, 0) - cloth(q - 0.05, 0))
    u = W.unit(-c)
    u = W.unit(Y * 0.9 + u * 0.3)
    f = W.unit(-v - u * (-v @ u))
    s = np.cross(u, f)
    K = 2.3
    o = c - f * 74 * K / 2 - u * 70 * K
    P = lambda x, y, h: o + (s * x + f * y + u * h) * K
    w.part = "uncle"
    for x in (-1, 1):
        w.plate(P(11 * x, 16 * (x > 0), 14), s, u + f * 0.5 * x, (15 * K, 15 * K, 46 * K), W.BLUE)
        w.plate(P(13 * x, 8 + 22 * (x > 0), -10), u, f, (15 * K, 9 * K, 26 * K), C)
        w.plate(P(22 * x, 22, 66), s, f + u * 0.12, (11 * K, 11 * K, 42 * K), B)
        w.plate(P(17 * x, 46, 69), f, u, (11 * K, 10 * K, 11 * K), W.BLUE)
        w.plate(P(9 * x, -15, 34), f, u - f * 0.5, (14 * K, 5 * K, 34 * K), B)
    w.plate(P(0, -2, 58), f, u, (36 * K, 20 * K, 42 * K), B)
    w.plate(P(0, 9, 58), f, u, (13 * K, 4 * K, 34 * K), W.BLUE)
    w.plate(P(0, 0, 93), f, u, (22 * K, 21 * K, 23 * K), W.BLUE)
    for x in (-1, 1):
        w.plate(P(8 * x, 13, 90), f, s + u * 0.45 * x, (5 * K, 4 * K, 19 * K), C)
    w.plate(P(0, 0, 107), u, f, (40 * K, 4 * K, 40 * K), C)
    w.plate(P(0, 0, 122), f, u, (25 * K, 25 * K, 26 * K), C)


def cat(w):
    q = 3.05
    c = cloth(q, 0.05)
    v = W.unit(cloth(q + 0.04, 0.05) - cloth(q - 0.04, 0.05))
    s = W.unit(cloth(q, 0.15) - cloth(q, -0.05))
    u = W.unit(np.cross(v, s))
    u = u if u @ c < 0 else -u                                    # on the inside of the wave
    f = -v
    s = np.cross(u, f)
    K = 2.1
    P = lambda x, y, h: c + (s * x + f * y + u * h) * K
    w.part = "cat"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(P(17 * x, 24 * y, 13), s, u - s * x * 0.45 - f * y * 0.35, (8 * K, 8 * K, 32 * K), C)
            w.plate(P(24 * x, 29 * y, 3), u, f, (11 * K, 5 * K, 13 * K), W.BLUE)
    for y in range(5):                                            # an arched back, all on end
        h = 34 + 13 * math.sin(math.pi * (y + 0.5) / 5)
        for j in range(5):
            a = math.pi * (j + 0.5) / 5
            o = s * math.cos(a) + u * math.sin(a)
            w.plate(P(0, (y - 2) * 13, h) + o * 11 * K, o, f, (9 * K, 6 * K, 13 * K), W.BLUE if y % 2 else C)
        w.plate(P(0, (y - 2) * 13, h + 16), s, u, (4 * K, 6 * K, 13 * K), C)
    for g in range(7):
        w.plate(P(3 * math.sin(g), -34 - 3 * g, 46 + 12 * g), f, u, ((9 + 6 * math.sin(g * 0.5)) * K, 9 * K, 13 * K), W.BLUE if g % 2 else C)
    w.plate(P(0, 40, 50), f, u, (24 * K, 18 * K, 21 * K), C)
    for x in (-1, 1):
        w.plate(P(8 * x, 40, 65), f, u + s * 0.3 * x, (9 * K, 5 * K, 14 * K), C)
        w.plate(P(6 * x, 50, 53), f, u, (8 * K, 3 * K, 9 * K), A)
        w.plate(P(6 * x, 51.5, 53), f, u, (3 * K, 3 * K, 8 * K), W.BLUE)
    w.plate(P(0, 50, 43), f, u, (6 * K, 4 * K, 6 * K), B)


def hoop(w, c, u, r, h, n, hue, thick=6, lean=0.0):
    s, f = W.tangent_pair(u)
    for j in range(n):
        q = math.tau * (j + 0.5) / n
        o = s * math.cos(q) + f * math.sin(q)
        w.plate(c + o * r, o - u * lean, u + o * lean, (math.tau * r / n * 0.95, thick, h), hue if hue != "two" else (B if j % 2 else W.BLUE))


def places(w):
    """Twelve places, and what stands in the middle. Nothing has moved."""
    spots = [d for d in W.fibonacci(40)]
    w.part = "place"
    done = 0
    for i, d in enumerate(spots):
        d = np.asarray(d, float)
        q = math.atan2(d[2], d[0]) % math.tau
        if abs(d[1]) < 0.80 and (q < 0.55 or q > math.tau - 0.75):  # still under the cloth
            continue
        if abs(d[1]) > 0.93:
            continue
        s, f = W.tangent_pair(d)
        c = d * (G0 + 5)
        done += 1
        if done % 3:
            hoop(w, c + d * 4, d, 44, 25, 14, W.BLUE, 6, 2.2)
            hoop(w, c + d * 2, d, 23, 20, 9, B, 5, 4.0)
            for x, tall in ((-1, 62), (1, 66)):
                w.plate(c + s * 68 * x + d * 4, d, f, (6, 5, tall), C)
                w.plate(c + s * 68 * x + f * 40 + d * 4, d, f, (14, 5, 20), C)
            g = c + s * 58 + f * 74                               # a glass, a line on it for the wine
            w.plate(g + d * 3, d, f, (27, 4, 27), A)
            w.plate(g + d * 20, f, d, (5, 5, 30), A)
            hoop(w, g + d * 46, d, 14, 27, 6, A if done % 2 else C, 4, -0.15)
        elif done % 2:
            for g in range(5):                                    # a teapot
                hoop(w, c + d * (8 + 17 * g), d, (36, 46, 49, 43, 27)[g], 16, 10, B if g != 2 else W.BLUE, 7)
            w.plate(c + d * 97, d, f, (18, 14, 18), C)
            for g in range(3):
                w.plate(c + s * (58 + 13 * g) + d * (40 + 17 * g), f, s + d * 1.3, (17 - 2 * g, 15 - 2 * g, 25), C)
                a = -0.9 + 0.9 * g
                w.plate(c - s * (56 + 22 * math.cos(a)) + d * (46 + 26 * math.sin(a)), f, d * math.cos(a) + s * math.sin(a), (9, 9, 28), C)
        else:
            for g in range(3):                                    # a jelly
                hoop(w, c + d * (14 + 25 * g), d, 48 - 10 * g, 25, 11, C if g % 2 == 0 else B, 9, -0.25)
            w.plate(c + d * 80, d, f, (22, 15, 22), A)
    w.part = "candle"
    for z in (-1, 1):
        d = Y * z
        for g in range(5):
            hoop(w, d * (G0 + 18 + 32 * g), d, (52, 24, 15, 15, 22)[g], 30, 8, C if g % 2 == 0 else B, 7)
        for k in range(5):
            q = math.tau * k / 5
            o = X * math.cos(q) + Z * math.sin(q)
            for g in range(5):
                a = math.pi * (0.1 + 0.2 * g)
                p = d * (G0 + 165 - 46 * math.sin(a)) + o * (24 + 60 * (1 - math.cos(a)))
                w.plate(p, np.cross(o, d), o * math.sin(a) - d * math.cos(a), (10, 10, 40), C)
            t = o * 144
            hoop(w, d * (G0 + 172) + t, d, 19, 9, 6, B, 6)
            for g in range(3):
                w.plate(d * (G0 + 190 + 30 * g) + t, o, d, (18, 18, 28), W.BLUE)
            for g in range(3):
                w.plate(d * (G0 + 268 + 15 * g) + t, o, d + o * 0.1 * g, (15 - 5 * g, 12 - 4 * g, 16), A)


def cast(w):
    """The family, with their hands up."""
    w.part = "people"
    for k in range(9):
        q = 1.0 + 0.62 * k
        d = W.unit((X * math.cos(q) + Z * math.sin(q)) * 0.72 + Y * (0.70 if k % 2 else -0.70))
        aim = X * math.cos(q + 0.5) + Z * math.sin(q + 0.5)
        person(w, d * (G0 + 4), d, aim, (A, B, C)[k % 3], (C, A, B)[k % 3], ((1.5, 1.5), (2.8, 2.8), (2.4, 0.4))[k % 3], 1.15)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """The table without its cloth: long boards, and the rings where cups have stood."""
    ball(w, 36, 12, lambda lat, q: ((C if int(q / (math.tau / 40)) % 10 == 0 else W.BLUE), 0))


def build(w):
    cat(w)
    uncle(w)
    cast(w)
    places(w)
    sheet(w)
    core(w)
    land.first(w, "cat", "uncle", "people", "candle", "place", "hem", "fringe", "cloth", "core")
    beds(w, G0 - 4)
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




def inside(q, b, back, q2, b2, back2, fov):
    f = lambda q, b, k: cloth(q, b) * (1 - k / np.linalg.norm(cloth(q, b)))
    return look(f(q, b, back), f(q2, b2, back2), fov, Y)


_e = cloth(LONG - 0.55, 0)
SHOTS = {
    "whole": look(Y * 900 + W.unit(cloth(2.4, 0)) * 560, Y * 60 + W.unit(cloth(3.6, 0)) * 200, 108, Y),
    "wave": inside(1.9, 0.0, 120, 2.9, 0.1, 60, 106),
    "cat": inside(2.45, -0.1, 170, 3.05, 0.05, 80, 88),
    "uncle": inside(3.95, 0.5, 170, 4.5, 0.0, -30, 98),
    "candles": look(Y * 850 + X * 330 + Z * 180, Y * 590, 88, Y),
    "table": look(W.unit(cloth(1.9, 0)) * 650 + Y * 420, W.unit(cloth(1.1, 0)) * 470 + Y * 240, 100, Y),
}
PARTS = {"nucleus": "Feast", "membrane": "Thereismoreofhim", "cytoplasm": ("Supper", "streams"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Charge", 4), ("Paradisaea", "Space", 4), ("Firefish", "Mass", 4), ("SandDollar", "Time", 4), ("Cacatua", "Charge", 4))]
HIVES = []
