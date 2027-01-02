"""A town made of brick ovens in the shape of bottles, with plates inside.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyswashing"
SEED = 3660
NAME = "Everybody's Washing Is Grey"
DESCRIPTION = "They made plates here. There were two thousand ovens, and every oven was a brick bottle as high as four houses, and you could tell how near you were to your own by the shape of the neck. You stack the plates in clay boxes and the boxes in a pile, right up to the top, and brick up the door, and light eight fires, and then do not go to bed for three days. It was so dark at dinner time that they had the lamps on. It was very bad for you, and everybody misses it. If you turn over a plate anywhere in the world it is quite likely to say the name of this town on the bottom. People still do it, in cafes. Go in at the door of a cold one, and up past the plates, and out at the top."
ORIGIN = {
    "maker": "some clay, and some coal, in the same place",
    "today": "a bottle as high as four houses, full of plates",
    "needs": "a fine day, for the washing",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.28], [0.94, -0.18, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


GROUND = 472.0


def shape(g):
    """How wide a bottle is on the way up."""
    if g < 0.52:
        return 1.0 - 0.10 * math.cos(math.pi * g / 0.52) * (g < 0.26) - 0.16 * (g / 0.52) ** 3
    if g < 0.80:
        h = (g - 0.52) / 0.28
        return 0.84 - 0.50 * (3 * h * h - 2 * h ** 3)
    return 0.34 - 0.03 * (g - 0.80) / 0.20 + 0.06 * (g > 0.955)


# way out, how high, how wide, how it stands: 0 hot, 1 cold and open, colour
OVENS = (((0.0, 0.22), 420, 108, 1, C), ((0.95, -0.30), 330, 92, 0, B), ((1.75, 0.36), 380, 98, 0, C), ((2.7, -0.10), 440, 112, 1, B), ((3.6, 0.40), 320, 88, 0, B), ((4.35, -0.26), 400, 104, 0, C), ((5.35, 0.16), 350, 94, 1, B), ((5.6, -0.72), 280, 80, 0, C), ((1.6, 1.05), 300, 84, 0, B), ((2.4, -0.95), 310, 86, 1, C))


def oven(k):
    (q, lat), tall, wide, cold, hue = OVENS[k]
    u = W.unit(at(q, 1, lat))
    x = frame(q)[1]
    a = 0.6 * k
    y = np.cross(u, x)
    f = x * math.cos(a) + y * math.sin(a)
    return u * GROUND, u, f, np.cross(u, f), tall, wide, cold, hue


def bottles(w):
    for k in range(len(OVENS)):
        c, u, f, s, tall, wide, cold, hue = oven(k)
        m = round(tall / 23)
        w.part = "bottle"
        for h in range(m):
            g = (h + 0.5) / m
            r = wide * shape(g)
            slope = (shape(min(1, g + 0.02)) - shape(max(0, g - 0.02))) * wide / (0.04 * tall)
            n = max(7, round(math.tau * r / 38))
            for j in range(n):
                a = math.tau * (j + 0.5 * (h % 2)) / n
                off = abs((a + math.pi) % math.tau - math.pi)
                if g < (0.36 if cold else 0.16) and off < (0.42 if cold else 0.22):
                    continue                                      # the door
                if cold and 0.40 < g < 0.52 and abs((a % 2.09) - 1.05) < 0.22:
                    continue
                e = f * math.cos(a) + s * math.sin(a)
                w.plate(c + e * r + u * tall * g, W.unit(e - u * slope), s * math.cos(a) - f * math.sin(a), (tall / m * math.hypot(1, slope) * 0.92, 11, math.tau * r / n * 0.94), W.BLUE if h % 7 == 3 else hue)
        if cold:
            w.part = "plates"                                     # the boxes in piles, and the last few plates
            for j in range(6):
                a = math.tau * (j + 0.5) / 6
                if abs((a + math.pi) % math.tau - math.pi) < 0.6:
                    continue
                e = f * math.cos(a) + s * math.sin(a)
                for h in range(7 + j % 3):
                    w.plate(c + e * wide * 0.57 + u * (15 + 25 * h), u, e, (37, 21, 37), A if h % 2 else W.BLUE)
            w.plate(c + u * 4, u, f, (wide * 0.9, 8, wide * 0.9), W.BLUE)
        else:
            w.part = "fire"                                       # eight fires, round the foot
            for j in range(8):
                a = math.tau * (j + 0.5) / 8
                e = f * math.cos(a) + s * math.sin(a)
                w.plate(c + e * (wide + 13) + u * 13, e, u, (21, 11, 26), C if hue != C else A)
            w.part = "smoke"
            P = []
            for i in range(25):
                g = i / 24
                r = 14 + 88 * g
                a = 1.3 * k + 7.5 * g
                P.append((c + u * (tall + 16 + 300 * g) + f * (r * math.cos(a) * 0.7 + 130 * g * g) + s * r * math.sin(a) * 0.7, g))
            for (p0, g), (p1, _) in zip(P, P[1:]):
                if np.linalg.norm(p1) > 1120:
                    break
                for z in (0, 1):
                    v = W.unit(np.cross(p1 - p0, u) + 1e-4 * f)
                    w.plate((p0 + p1) / 2 + v * (z - 0.5) * (18 + 40 * g), W.unit(np.cross(v, p1 - p0)), p1 - p0, (16 + 36 * g, 9, np.linalg.norm(p1 - p0) * 0.98), A if z else W.BLUE)


def rows(w):
    """Little houses, back to back, and a line of washing across every yard."""
    U = [(oven(k)[1], (oven(k)[5] + 74) / GROUND) for k in range(len(OVENS))]
    i = 0
    for d in W.fibonacci(150):
        d = np.asarray(d, float)
        i += 1
        if any(math.acos(max(-1, min(1, d @ u))) < a for u, a in U):
            continue
        q = math.atan2(d @ Z, d @ X)
        f = frame(q)[1]
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        c = d * (GROUND - 4)
        if i % 4 == 0:                                            # a yard
            w.part = "line"
            for z in (-1, 1):
                w.plate(c + f * z * 46 + d * 32, f, d, (8, 8, 62), W.BLUE)
            for j in range(4):
                w.plate(c + f * (j - 1.5) * 21 + d * (46 - 3 * (j % 2)), s, d, (17, 5, (32, 22, 34, 20)[j]), A)
            if i % 8 == 0:
                w.sow(c + s * 30 + d * 4, d, (W.BED, W.CLIMB, W.LEDGE)[i // 8 % 3])
            continue
        w.part = "house"
        for z in (-1, 1):
            w.plate(c + s * z * 21 + d * 23, s, f, (44, 8, 66), W.BLUE)
            w.plate(c + f * z * 33 + d * 23, f, s, (44, 8, 36), B if i % 2 else W.BLUE)
            w.plate(c + s * z * 12 + d * 56, W.unit(d + s * z * 0.95), f, (34, 8, 74), B if i % 3 else A)
        w.plate(c + f * 24 + d * 74, f, d, (13, 13, 26), C)


def folk(w):
    w.part = "people"
    for i, (k, x, y, turn, arms) in enumerate(((0, 172, 34, -1, (1.5, 1.5)), (0, 30, 0, 1, (0.3, 2.6)), (3, 176, -36, -1, (0.3, 0.3)), (1, 150, 20, -1, (2.8, 0.3)), (6, 160, 26, -1, (1.5, 1.5)), (5, 164, -24, 1, (0.3, 0.3)))):
        c, u, f, s, tall, wide, cold, hue = oven(k)
        p = c + f * x + s * y
        p = W.unit(p) * (GROUND + (4 if x < 100 else 0))
        v = W.unit(p)
        g = W.unit(f * turn - v * (f @ v) * turn)
        person(w, p, v, g, (A, B, A)[i % 3], (W.BLUE, A, C)[i % 3], arms, 0.8)
        if arms == (1.5, 1.5):                                    # with a pile of plates
            w.part = "plates"
            for h in range(5):
                w.plate(p + g * 38 + v * (62 + 7 * h), v, g, (34, 5, 34), W.BLUE if h % 2 else C)
            w.part = "people"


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if (int(q * 16 / math.pi) // 4 + int((lat + 1.6) * 5)) % 3 else (A, 0))


def build(w):
    folk(w)
    bottles(w)
    rows(w)
    core(w)
    air.fill(w, "cup", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "people", "plates", "line", "bottle", "fire", "house", "smoke", "core")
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
    "whole": look(eye(0.7, 1090, 440), Y * 0, 106, Y),
    "street": look(oven(0)[0] + oven(0)[2] * 470 + oven(0)[1] * 170, oven(0)[0] + oven(0)[1] * 150, 102, oven(0)[1]),
    "door": look(oven(3)[0] + oven(3)[2] * 210 + oven(3)[1] * 70, oven(3)[0] + oven(3)[1] * 90, 104, oven(3)[1]),
    "inside": look(oven(3)[0] + oven(3)[2] * 20 + oven(3)[1] * 40, oven(3)[0] + oven(3)[1] * 420, 112, oven(3)[2]),
    "top": look(oven(5)[0] + oven(5)[1] * 560 - oven(5)[2] * 260, oven(5)[0] + oven(5)[1] * 330, 104, oven(5)[1]),
    "roofs": look(oven(2)[0] + oven(2)[1] * 190 - oven(2)[2] * 330, oven(2)[0] + oven(2)[1] * 210, 106, oven(2)[1]),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Thelastcleanone", "cytoplasm": ("Linen", "layers"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("Raccoon", "Mass", 1), ("Babirusa", "Time", 4), ("Mouse", "Mass", 4), ("Wolf", "Space", 2))]
HIVES = []
