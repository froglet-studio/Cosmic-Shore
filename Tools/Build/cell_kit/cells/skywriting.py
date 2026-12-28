"""He had paid for the plane by the letter.
"""
import math

import numpy as np

import land
import world as W

KEY = "skywriting"
SEED = 2141
NAME = "With a C"
DESCRIPTION = "Somebody has hired an aeroplane and asked a question in smoke, in letters as tall as a church, right round the sky. Everybody on the core has come out to look up at it and point. The one it was meant for has hired another aeroplane. Follow the writing round, through the loops of the letters, and catch up with the answer before the wind does."
ORIGIN = {
    "maker": "a very small aeroplane and somebody very sure of the spelling",
    "today": "everything that flies here leaves a trail, and nobody has read one",
    "needs": "a pilot who can write backwards, because the paper is on the far side",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.96, -0.20, -0.05])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
#  strokes on a sheet four wide and six high, each a chain of corners
LETTERS = {
    "A": (((0, 0), (0.7, 2.2), (2, 6), (3.3, 2.2), (4, 0)), ((1.1, 2.2), (2.9, 2.2))),
    "C": (((4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1)),),
    "E": (((4, 6), (0, 6), (0, 0), (4, 0)), ((0.7, 3), (3, 3))),
    "H": (((0, 6), (0, 0)), ((4, 6), (4, 0)), ((0.7, 3), (3.3, 3))),
    "I": (((2, 6), (2, 0)),),
    "K": (((0, 6), (0, 0)), ((4, 6), (0.7, 3), (4, 0))),
    "M": (((0, 0), (0, 6), (2, 2.4), (4, 6), (4, 0)),),
    "N": (((0, 0), (0, 6), (4, 0), (4, 6)),),
    "R": (((0, 0), (0, 6), (3, 6), (4, 5.2), (4, 3.8), (3, 3), (0.7, 3)), ((2.2, 2.4), (4, 0))),
    "T": (((0, 6), (4, 6)), ((2, 5.3), (2, 0))),
    "W": (((0, 6), (1, 0), (2, 3.8), (3, 0), (4, 6)),),
    "Y": (((0, 6), (2, 3), (4, 6)), ((2, 2.3), (2, 0))),
}


def page(e, h, R):
    """(place, inward, right, up) on the inside of the sky, for somebody on the core looking out."""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * R + Y * h, -g, np.cross(Y, g), Y


def write(w, text, e0, R, wide, tall, gap, base, fat, hue, part, fade=0.0):
    """Smoke along every stroke. The first letters are the oldest, and have begun to drift."""
    sgn = 1 if np.cross(Y, X) @ Z > 0 else -1
    pitch = (4 * wide + gap) / R
    for c, ch in enumerate(text):
        if ch == " ":
            continue
        old = fade * (1 - c / len(text))
        for chain in LETTERS[ch]:
            pts = [page(e0 + sgn * (c * pitch + x * wide / R), base + y * tall, R)[0] for x, y in chain]
            path = W.resample(pts, fat * 1.45)
            for i, (p, q) in enumerate(zip(path[:-1], path[1:])):
                v = W.unit(q - p)
                a, b = W.tangent_pair(v)
                r = fat * (1.0 + 0.16 * math.sin(2.3 * i + c) + 0.5 * old)
                m = (p + q) / 2 + Y * old * 26 * math.sin(1.1 * i + 2 * c) + W.unit(p) * old * 16 * math.cos(1.7 * i)
                w.part = part
                for j in range(6):
                    t = math.tau * (j + 0.5 * (i % 2)) / 6
                    o = a * math.cos(t) + b * math.sin(t)
                    w.plate(m + o * r, W.unit(o + v * 0.25 * (1 if i % 2 else -1)), v, (r * 1.02, 7, np.linalg.norm(q - p) * 0.92), hue)
    return e0 + sgn * len(text) * pitch


def plane(w, c, f, u, hue, trim, K=1.0):
    """Two wings and a scarf."""
    f = W.unit(f)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    P = lambda i, j, h: c + (s * i + f * j + u * h) * K
    w.part = "plane"
    for j, r in ((62, 24), (32, 27), (0, 26), (-32, 21), (-62, 15), (-90, 10)):
        for q in range(6):
            t = math.tau * (q + 0.5) / 6
            o = s * math.cos(t) + u * math.sin(t)
            if j == 0 and math.sin(t) > 0.9:
                continue                                         # where you sit
            w.plate(P(0, j, 0) + o * r * K, o, f, (r * 1.02 * K, 6, 29 * K), hue if j != 62 else trim)
    for h, back in ((-22, 0), (46, 12)):
        for z in (-1, 1):
            for i in range(3):
                w.plate(P(z * (42 + 40 * i), 28 + back, h), u, s, (52 * K, 7, 38 * K), trim if i == 2 else hue)
    for z in (-1, 1):
        for i in (62, 112):
            for j in (18, 48):
                w.plate(P(z * i, j, 12), f, u, (6, 6, 58 * K), W.BLUE)
        w.plate(P(z * 32, -88, 4), u, s, (32 * K, 6, 40 * K), trim)
        w.plate(P(z * 25, 36, -52), s, f, (24 * K, 8 * K, 24 * K), W.BLUE)
    w.plate(P(0, -94, 30), s, u, (32 * K, 6, 42 * K), trim)
    for z in (-1, 1):
        w.plate(P(z * 27, 82, z * 12), W.unit(f + u * 0.4 * z), W.unit(s + u * 0.44), (11 * K, 6, 48 * K), W.BLUE)
    w.plate(P(0, 80, 0), f, u, (14 * K, 14 * K, 14 * K), trim)
    w.part = "pilot"
    w.plate(P(0, -4, 34), f, u, (17 * K, 16 * K, 20 * K), W.BLUE)
    for i in range(5):
        w.plate(P(3 * math.sin(1.5 * i), -22 - 20 * i, 33 + 4 * math.sin(1.2 * i)), W.unit(u + s * 0.5 * math.cos(i)), f, (10 * K, 5, 19 * K), trim)


def person(w, c, u, f, hue, point=None, K=1.0, knee=False):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    low = 20 if knee else 0
    w.part = "people"
    if knee:
        w.plate(P(-8, 10, 14), f, u, (13 * K, 13 * K, 28 * K), W.BLUE)
        w.plate(P(8, -14, 6), u, f, (13 * K, 12 * K, 36 * K), W.BLUE)
    else:
        w.plate(P(0, 0, 20), f, u, (22 * K, 14 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55 - low), f, u, (29 * K, 17 * K, 30 * K), hue)
    w.plate(P(0, 2, 83 - low), W.unit(f + u * 0.4), u, (18 * K, 18 * K, 19 * K), W.BLUE)
    for z in (-1, 1):
        if point is not None and z > 0:
            v = W.unit(point - P(18, 0, 64 - low))
        else:
            v = W.unit(-u + s * z * 0.55)
        w.plate(P(z * 18, 0, 64 - low) + v * 20 * K, W.tangent_pair(v)[0], v, (9 * K, 9 * K, 37 * K), hue)


QUESTION = "MARRY ME KATHERINE"
START = 0.35
R1, R2 = 985.0, 930.0


def writing(w):
    sgn = 1 if np.cross(Y, X) @ Z > 0 else -1
    end = write(w, QUESTION, START, R1, 52.0, 50.0, 108.0, 20.0, 24.0, W.TEAMS[0], "question", 0.9)
    p, u, s, up = page(end + sgn * 0.02, 190, R1 - 60)
    plane(w, p, W.unit(s + up * 0.25), u, W.TEAMS[2], W.TEAMS[1], 1.35)
    # the answer goes under the name, and it is not finished
    e = START + sgn * 11 * (4 * 52 + 108) / R1
    end = write(w, "WITH A C", e, R2, 47.0, 40.0, 92.0, -350.0, 21.0, W.TEAMS[1], "answer", 0.3)
    p, u, s, up = page(end + sgn * 0.05, -250, R2 - 70)
    plane(w, p, W.unit(s - up * 0.2), u, W.TEAMS[2], W.TEAMS[0], 1.35)
    return e


def ground(w, e):
    """A park. Nobody is looking where they are going."""
    n = 0
    here = W.unit(page(e + (1 if np.cross(Y, X) @ Z > 0 else -1) * 1.1, 0, 1)[0] + Y * 0.10)
    a, b = W.tangent_pair(here)
    person(w, here * (G0 - 4) + a * 45, here, -a, W.TEAMS[2], None, 1.6, True)
    person(w, here * (G0 - 4) - a * 45, here, a, W.TEAMS[1], page(e, -250, R2)[0], 1.6)
    for i, d in enumerate(W.fibonacci(130)):
        if d @ here > 0.965 or abs(d @ Y) > 0.94:
            continue
        flat = W.unit(d - Y * (d @ Y))
        n += 1
        person(w, d * (G0 - 6), d, flat, W.TEAMS[(n * 5 + n // 4) % 3], flat * R1 + Y * 160, 0.82 + 0.1 * (n % 4))
    w.part = "tree"
    for z in (-1, 1):                                            # one at each end of the park, round and well kept
        d = Y * z
        for h in range(6):
            w.plate(d * (G0 + 8 + 27 * h), X, d, (30, 30, 25), W.TEAMS[2])
        for i, g in enumerate(W.fibonacci(64)):
            q = W.tangent_pair(g)[0]
            w.plate(d * (G0 + 250) + g * 104, g, q, (40, 8, 40), W.TEAMS[0] if i % 3 else W.BLUE)
    w.part = "grass"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 48))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            path = abs(math.sin(3 * q + 5 * lat)) < 0.12
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), W.TEAMS[2] if path else W.BLUE)
            if (3 * i + 5 * j) % 14 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    e = writing(w)
    ground(w, e)
    land.first(w, "plane", "pilot", "question", "answer", "people", "tree", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SG = 1 if np.cross(Y, X) @ Z > 0 else -1


def read(letter, h=0.0, near=520.0, fov=104, row=0, aim=0.0):
    e = START + SG * (letter + 0.5) * 316 / R1
    return look(page(e + aim, h + 20, near)[0], page(e, h, R1)[0], fov)


SHOTS = {
    "whole": look(Y * 420 + page(START + math.pi, 0, 860)[0], page(START, 60, 700)[0], 104),
    "marry": read(2.0, 150),
    "me": read(6.5, 150),
    "name": read(13.0, 0),
    "answer": read(14.5, -170, 500, 100),
    "plane": look(page(START + SG * 18.8 * 316 / R1, 330, 740)[0], page(START + SG * 17.4 * 316 / R1, 170, 960)[0], 80),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Swirl", "cytoplasm": ("Decrees", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Hummingbird", "Charge", 4), ("Hare", "Mass", 3), ("Silkmoth", "Time", 4))]
HIVES = []
