"""It has had one wind, and all the time in the world.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stoneboats"
SEED = 2879
NAME = "The Wind Made Some Boats"
DESCRIPTION = "This was the bottom of a lake, and it dried, and after that there was only the wind, which has blown from the same side for a million years. It took the soft places first and went round the hard ones, and what it left is a fleet. There are eight of them, blunt at the front and long and low behind, all with their heads into the wind, all in stripes. They look as if they are going somewhere. Sand streams back along their sides. Up on one of them somebody has put a mast and a small orange sail and is sitting there looking pleased. Fly down the lanes between the hulls, upwind."
ORIGIN = {
    "maker": "one wind, carrying sand",
    "today": "the wind here turns about too much to finish anything",
    "needs": "the hard mud of an old lake, and a million years with no rain",
}
G0 = 456.0
H = W.frame([-0.34, 0.36, 0.87], [0.52, 0.84, -0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
# round, up, how long as an angle, how wide, how tall
FLEET = ((0.30, 0.36, 0.66, 98, 300), (1.25, -0.28, 0.80, 112, 380), (2.45, 0.40, 0.62, 92, 280), (2.55, -0.52, 0.56, 84, 250), (3.60, 0.02, 0.84, 118, 420), (4.75, 0.52, 0.60, 88, 270),
         (4.85, -0.46, 0.72, 102, 340), (5.90, -0.10, 0.74, 106, 360))
FLAG = 1
ROCK = (B, W.BLUE, C, B, A, W.BLUE, C)


def place(a, e):
    d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
    return d, W.unit(np.cross(Y, d))                               # the wind goes along the second


def shape(q):
    """How wide it is and how tall at q along it, 0 at the blunt end and 1 at the tail."""
    wide = min(1.0, (q / 0.20) ** 0.55) * (1 - max(0.0, (q - 0.30) / 0.70) ** 1.5 * 0.94)
    tall = min(1.0, 0.62 + q * 2.2) * (1 - max(0.0, (q - 0.26) / 0.74) ** 1.15 * 0.86)
    return max(0.05, wide), max(0.08, tall)


def boats(w):
    w.part = "boat"
    for k, (a0, e, long, wide, tall) in enumerate(FLEET):
        n = max(8, round(long * 480 * math.cos(e) / 40))
        beds = max(4, round(tall / 42))
        for b in range(beds):
            y = (b + 0.5) / beds
            for i in range(n):
                q = (i + 0.5) / n
                sw, st = shape(q)
                if y > st:
                    continue
                # under-cut at the foot, a shoulder, then drawn in to a keel along the top
                r = wide * sw * (0.70 + 0.55 * math.sin(math.pi * min(1, (y / st) * 0.80 + 0.12))) * (1 - 0.55 * (y / st) ** 3) * (1.07 if b % 2 else 0.95)
                d, v = place(a0 + (q - 0.45) * long / math.cos(e), e)
                s = np.cross(d, v)
                l = long * (G0 + y * tall) / n
                rock = ROCK[(b + (k % 2)) % 7]
                sw2 = shape(min(1, q + 0.03))[0] - shape(max(0, q - 0.03))[0]
                for z in (-1, 1):
                    side = W.unit(s * z - v * wide * sw2 / (0.06 * long * 500))
                    w.plate(d * (G0 + y * tall) + s * z * r, side, W.unit(v + s * z * wide * sw2 / (0.06 * long * 500)), (tall / beds * 0.90, 13, l * 1.0), rock)
                if y + 1.0 / beds > st:                               # the top of it
                    w.plate(d * (G0 + (y + 0.5 / beds) * tall + 6), W.unit(d - v * 0.25), v, (max(12, r * 1.6), 11, l * 0.95), rock)
        for b in range(beds):                                       # the face it turns to the wind
            y = (b + 0.5) / beds
            if y > 0.64:
                break
            d, v = place(a0 - 0.45 * long / math.cos(e), e)
            for z in (-1, 0, 1):
                s = np.cross(d, v)
                w.plate(d * (G0 + y * tall) + s * z * wide * 0.36 - v * (7 - 9 * z * z), W.unit(-v + s * z * 0.6 - d * 0.2), d, (wide * 0.38, 12, tall / beds * 0.90), ROCK[(b + (k % 2)) % 7])


def sand(w):
    """Going by, and closing up again behind."""
    w.part = "sand"
    for i in range(27):
        lat = -1.18 + 2.36 * i / 26
        n = round(math.tau * 480 * math.cos(lat) / 54)
        for j in range(n):
            if (j * 7 + i * 3) % 5 > 2:
                continue
            a = math.tau * (j + 0.37 * i) / n
            bend = 0.0
            for (a0, e, long, wide, tall) in FLEET:
                q = ((a - a0 + math.pi) % math.tau - math.pi) / (long / math.cos(e)) + 0.45
                if -0.25 < q < 1.5 and abs(lat - e) < 0.42:
                    bend += (1 if lat > e else -1) * 0.17 * math.exp(-((lat - e) / 0.20) ** 2) * math.exp(-((q - 0.4) / 0.6) ** 2)
            d, v = place(a, lat + bend)
            h = 14 + 30 * abs(math.sin(1.7 * i + 0.9 * j))
            w.plate(d * (G0 + h), d, v, (8, 6, 50), C if (i + j) % 3 == 0 else W.BLUE)
    w.part = "ripple"
    for k, (a0, e, long, wide, tall) in enumerate(FLEET):               # little dunes in the lee
        for i in range(4):
            d, v = place(a0 + (0.62 + 0.10 * i) * long / math.cos(e), e)
            s = np.cross(d, v)
            for z in (-1, 0, 1):
                w.plate(d * (G0 + 9) + s * z * 27 - v * z * z * 13, W.unit(d + v * 0.4), W.unit(s - v * z * 0.8), (15, 9, 27), C if i % 2 else A)


def sailor(w):
    a0, e, long, wide, tall = FLEET[FLAG]
    d, v = place(a0 - 0.10 * long, e)
    s = np.cross(d, v)
    top = G0 + tall * shape(0.35)[1] + 16
    w.part = "mast"
    for i in range(4):
        w.plate(d * (top + 24 + 46 * i), s, d, (11, 11, 45), W.BLUE)
    w.part = "sail"
    for i in range(5):
        m = 5 - i
        for j in range(m):
            q = (j + 0.5) * 27
            w.plate(d * (top + 40 + 31 * i) + v * (12 + q) + s * 22 * math.sin(math.pi * q / 150), W.unit(s - v * 0.3 * math.cos(math.pi * q / 150)), d, (25, 7, 28), C)
    w.part = "people"
    d2, v2 = place(a0 - 0.26 * long, e)
    person(w, d2 * (G0 + tall * shape(0.19)[1] + 16), d2, -v2, A, C, (0.3, 2.6), 1.05)
    w.part = "tiller"
    w.plate(d2 * (top + 74) + v2 * 74, d2, v2, (8, 8, 60), B)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    sailor(w)
    boats(w)
    sand(w)
    core(w)
    land.first(w, "people", "sail", "mast", "tiller", "boat", "ripple", "sand", "core")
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


def lane(a, e, h, ahead, fov=98):
    d, v = place(a, e)
    d1, _ = place(a - ahead, e)
    return look(d * (G0 + h), d1 * (G0 + h * 0.75), fov, d)


SHOTS = {
    "whole": look(place(1.0, 0.35)[0] * 1100, X * 0, 92, Y),
    "lane": lane(4.35, -0.20, 150, 0.8),
    "sail": look(place(1.10, 0.22)[0] * 1000, place(1.12, -0.28)[0] * 860, 96, place(1.1, 0.0)[0]),
    "head": look(place(2.62, 0.10)[0] * 720, place(3.35, 0.02)[0] * 640, 98, place(3.0, 0.0)[0]),
    "low": lane(1.0, 0.10, 90, 0.9, 102),
    "above": look(place(3.62, 0.86)[0] * 960, place(3.66, 0.05)[0] * 600, 84, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Cilia", "cytoplasm": ("Grain", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Hoodia", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "QuiverTree", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "BarrelCactus", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Ram", "Mass", 3), ("Swallow", "Space", 4), ("Firefly", "Charge", 3))]
HIVES = []
