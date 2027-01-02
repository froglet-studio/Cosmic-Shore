"""The rings of sound round an ambulance that is going, squashed in front and stretched behind.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ithascomedown"
SEED = 3261
NAME = "Now It Has Gone Past"
DESCRIPTION = "Nee, it says, and every nee goes out in a ring, the same in all directions, and by the time that it says nor it is somewhere else. So the rings are all squeezed up in front and spread out behind, and that is why it is high when it is coming, and then it goes past, and drops, like somebody letting go of a rope. The driver does not know about this. For the driver it is one note all day long. Everybody on the pavement knows, and every child does it, with a toy one, and with their own mouth. A man in Holland once put fifteen trumpets on a train to make sure. Fly in from behind, where the rings are wide apart, and feel them come closer and closer together until you are at the front."
ORIGIN = {
    "maker": "one siren that will not keep still",
    "today": "eleven rings, each round the place where it was shouted",
    "needs": "something that goes nearly as fast as its own noise",
}
G0 = 456.0
H = W.frame([0.34, 0.86, 0.38], [0.88, -0.30, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)

N = 11
VAN = 0.0                         # where it is now
R = 560.0


def shout(k):
    """Where it was when it made ring k, as an angle back along its road, and how far that ring has got, as an angle."""
    back = 0.205 * k
    return back, 0.075 + 0.262 * k


def rings(w):
    """Each one a tall standing hoop on the world, on a circle round the place that it came from."""
    for k in range(N):
        back, wide = shout(k)
        if wide > 2.95:
            continue
        o, t = frame(VAN - back)
        c = o
        x, y = -t, Y
        r = 548 + 36 * k
        m = max(14, round(math.tau * r * math.sin(wide) / 47))
        hue = (C, A, B)[k % 3]
        for i in range(m):
            q = math.tau * i / m
            e = x * math.cos(q) + y * math.sin(q)
            f = y * math.cos(q) - x * math.sin(q)
            d = c * math.cos(wide) + e * math.sin(wide)
            n = e * math.cos(wide) - c * math.sin(wide)
            for g in range(3):
                rr = r - 34 + 34 * g + 8
                w.part = "ring" if g == 1 else "rim"
                w.plate(d * rr, n, f, (31, 13, math.tau * rr * math.sin(wide) / m * 0.96), hue if g else W.BLUE)


def van(w):
    o, t = frame(VAN)
    c = o * (G0 + 8)
    f, u, s = t, o, Y
    K = 0.92
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.part = "van"
    for z in (-1, 1):
        for g in range(3):
            w.plate(P(z * 34, -58 + 38 * g, 48), s * z, f, (62 * K, 7 * K, 37 * K), W.BLUE)
            w.plate(P(z * 39, -58 + 38 * g, 42), s * z, f, (12 * K, 5 * K, 37 * K), C)
        for y in (-46, 52):
            for i in range(8):
                q = math.tau * i / 8
                e = f * math.cos(q) + u * math.sin(q)
                w.plate(P(z * 36, y, 15) + e * 13 * K, e, s, (11 * K, 6 * K, 13 * K), B)
        w.plate(P(z * 34, 52, 40), s * z, f, (34 * K, 7 * K, 34 * K), W.BLUE)
        w.plate(P(z * 35, 48, 66), s * z, f, (22 * K, 6 * K, 26 * K), A)
    w.plate(P(0, -20, 82), u, f, (72 * K, 7 * K, 112 * K), W.BLUE)
    w.plate(P(0, -78, 48), f, u, (66 * K, 7 * K, 62 * K), B)
    w.plate(P(0, 57, 66), f + u * 0.5, s, (24 * K, 6 * K, 62 * K), A)
    w.plate(P(0, 74, 38), f, s, (32 * K, 7 * K, 64 * K), W.BLUE)
    for z in (-1, 1):                                             # the lamps, going round
        for i in range(8):
            q = math.tau * i / 8
            e = f * math.cos(q) + s * math.sin(q)
            w.plate(P(z * 20, 14, 98) + e * 9 * K, e, u, (8 * K, 5 * K, 19 * K), A if z > 0 else C)


def street(w):
    """A road right round, with a pavement on each side, and everybody on it with their fingers in their ears."""
    w.part = "road"
    n = 64
    for i in range(n):
        o, t = frame(math.tau * (i + 0.5) / n)
        for z in (-1, 1):
            w.plate(o * (G0 + 3) + Y * z * 27, o, t, (50, 7, math.tau * G0 / n * 0.97), W.BLUE)
            w.plate(o * (G0 + 9) + Y * z * 78, o, t, (40, 12, math.tau * G0 / n * 0.97), B if i % 2 else W.BLUE)
    w.part = "people"
    for k in range(15):
        q = 0.34 + 0.385 * k
        o, t = frame(q)
        z = 1 if k % 2 else -1
        d = W.unit(o * G0 + Y * z * 78)
        child = k % 5 == 2
        person(w, d * (G0 + 14), d, -Y * z, (A, C, B)[k % 3], (C, B, A)[k % 3], (2.6, 2.6) if k % 3 else (0.3, 1.5), 0.6 if child else 0.95)
    for i in range(26):                                           # and the houses, with one window up
        q = math.tau * i / 26
        o, t = frame(q)
        for z in (-1, 1):
            d = W.unit(o * G0 + Y * z * 172)
            e = W.unit(-Y * z + d * (d @ Y) * z)
            s = np.cross(d, e)
            tall = 70 + 26 * ((i * 0.618 + 0.3 * z) % 1)
            c = d * (G0 - 2)
            w.part = "house"
            w.plate(c + d * tall / 2 + e * 34, e, d, (74, 8, tall), (B, W.BLUE, W.BLUE)[(i + z) % 3])
            w.plate(c + d * tall / 2 - e * 34, e, d, (74, 8, tall), W.BLUE)
            for y in (-1, 1):
                w.plate(c + d * (tall + 19) + e * 21 * y, d + e * y * 0.85, s, (56, 8, 78), (C, B, C)[(i + z) % 3] if i % 2 else W.BLUE)
            w.part = "window"
            for x in (-1, 1):
                w.plate(c + d * tall * 0.62 + e * 40 + s * x * 18, e, d, (15, 5, 23), A if (i + x) % 4 else C)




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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    van(w)
    street(w)
    rings(w)
    core(w)
    land.first(w, "people", "van", "window", "house", "ring", "rim", "road", "core")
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




SHOTS = {
    "whole": look(eye(0.9, 480, 960), eye(-0.7, 300, 0), 108, Y),
    "front": look(eye(0.62, 800, 150), eye(0.0, 520, 0), 98, frame(0.4)[0]),
    "side": look(eye(-0.35, 880, 430), eye(-0.30, 520, 0), 100, frame(-0.2)[0]),
    "behind": look(eye(-2.3, 800, 90), eye(-1.4, 640, 0), 106, frame(-2.0)[0]),
    "street": look(eye(1.25, 520, 0), eye(0.45, 520, 0), 100, frame(1.0)[0]),
    "far": look(eye(2.7, 760, -760), eye(2.7, 100, -60), 106, Y),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Beads", "cytoplasm": ("Ring", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Mass", 4), ("Archaeopteryx", "Space", 4), ("Sagittarius", "Charge", 4), ("Yi", "Time", 4), ("Drongo", "Mass", 4))]
HIVES = []
