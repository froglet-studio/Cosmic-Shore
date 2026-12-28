"""Wait for it.
"""
import math

import numpy as np

import land
import world as W

KEY = "cuckooclocks"
SEED = 1801
NAME = "It Goes Off Every Hour"
DESCRIPTION = "Six cuckoo clocks as big as churches stand in a ring round the works that drive them all, each with carved leaves on its gables and stags or hares looking out from the roof. Three of the birds are out of their doors at the end of long folding arms, shouting. Fly between the chains and the hanging pine cones, time the swing of a pendulum, then go round the great wheels in the middle."
ORIGIN = {
    "maker": "a village that is snowed in from November to March",
    "today": "clocks here are all wheels and no house (Clockwork, Hourglasses)",
    "needs": "a small bird with a strong sense of duty",
}
H = W.frame([0.26, 0.92, 0.28], [0.94, -0.20, -0.27])
A = H[:, 1]
G0 = 456.0
N = 6
FAR = 830.0


def ring(e, r, y=0.0):
    return (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * r + A * y


class Clock:
    """x to the right as you face it, y up, z out toward you."""

    def __init__(self, k):
        self.k = k
        e = math.tau * k / N
        self.o = ring(e, FAR, 40)
        self.z = -ring(e, 1)
        self.y = A
        self.x = np.cross(self.y, self.z)

    def __call__(self, x, y, z=0.0):
        return self.o + self.x * x + self.y * y + self.z * z

    def d(self, x, y, z=0.0):
        return self.x * x + self.y * y + self.z * z


def leaf(w, c, p, v, n, long, hue, vein):
    """A carved leaf: a rib with blades down both sides."""
    s = np.cross(n, v)
    w.plate(p + v * long * 0.5 + n * 5, n, v, (7, 9, long), vein)
    for z in (-1, 1):
        for i in range(4):
            f = 0.10 + 0.22 * i
            wide = long * 0.46 * math.sin(math.pi * (f * 0.95 + 0.14))
            u = W.unit(s * z + v * 0.75)
            w.plate(p + v * long * f + u * (wide * 0.5 + 9), n, u, (long * 0.155, 8, wide), hue)


def house(w, c):
    k = c.k
    wood, trim, light = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    WIDE, TALL, DEEP = 128, 250, 62
    w.part = "wall"
    for z in (1, -1):                                            # boards, front and back, with a hole for the dial and the door
        for j in range(9):
            y = -112 + 28 * j
            for i in range(7):
                x = (i - 3) * 35
                r = math.hypot(x, y + 20)
                if z == 1 and (r < 82 or (abs(x) < 38 and y > 80)):
                    continue
                w.plate(c(x, y, DEEP * z), c.d(0, 0, 1), c.d(1, 0), (26, 8, 33), wood if (i + j) % 4 else W.BLUE)
    for z in (-1, 1):
        for j in range(9):
            for i in range(3):
                w.plate(c(WIDE * z, -112 + 28 * j, (i - 1) * 38), c.d(1, 0, 0), c.d(0, 0, 1), (26, 8, 36), wood if (i + j) % 3 else W.BLUE)
    for r in range(4):                                           # the gable
        half = 104 - 30 * r
        n = max(1, round(2 * half / 34))
        for z in (1, -1):
            for i in range(n):
                x = (i + 0.5) / n * 2 * half - half
                if z == 1 and abs(x) < 38 and r < 2:
                    continue
                w.plate(c(x, 140 + 28 * r, DEEP * z), c.d(0, 0, 1), c.d(1, 0), (26, 8, 2 * half / n * 0.93), wood)
    w.part = "roof"
    for z in (-1, 1):
        v = W.unit(c.d(z * 0.77, -0.68))
        n = W.unit(c.d(z * 0.68, 0.77))
        for i in range(6):
            for q in range(5):
                p = c(0, 268, (q - 2) * 40) + v * (20 + 38 * i) + n * (4 if i % 2 else 0)
                w.plate(p, W.unit(n - v * 0.12), v, (37, 8, 38), light if (i + q) % 2 else W.BLUE)
    # the dial
    w.part = "dial"
    P = lambda r, q, z=0: c(r * math.sin(q), -20 + r * math.cos(q), DEEP + 6 + z)
    for r, n, hue in ((76, 24, trim), (30, 10, trim)):
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            w.plate(P(r, q), c.d(0, 0, 1), c.d(math.cos(q), -math.sin(q)), (11, 12, math.tau * r / n * 0.94), hue)
    for i in range(12):
        q = math.tau * i / 12
        w.plate(P(55, q, 2), c.d(0, 0, 1), c.d(math.sin(q), math.cos(q)), (8 if i % 3 else 13, 9, 24), W.TEAMS[2] if trim != W.TEAMS[2] else W.TEAMS[0])
    for i in range(16):
        q = math.tau * i / 16
        w.plate(P(52, q, -10), c.d(0, 0, 1), c.d(math.cos(q), -math.sin(q)), (38, 4, 18), W.BLUE)
    hour = k * 2 + 1                                             # x runs to the left of whoever is looking, so the hands are turned back
    for q, long, wide in ((-math.tau * hour / 12, 44, 12), (-0.04, 68, 8)):
        w.part = "hand"
        w.plate(P(long * 0.5, q, 9 if long < 50 else 34), c.d(0, 0, 1), c.d(math.sin(q), math.cos(q)), (wide, 6, long), light)
        w.plate(P(long * 0.72, q, 17 if long < 50 else 42), c.d(0, 0, 1), c.d(math.sin(q + 0.785), math.cos(q + 0.785)), (wide * 1.7, 7, wide * 1.7), light)
    # carving
    w.part = "leaf"
    F = c.d(0, 0, 1)
    for z in (-1, 1):
        for i in range(3):
            q = c(z * (26 + 62 * i), 262 - 55 * i, DEEP + 58)
            leaf(w, c, q, W.unit(c.d(z * 0.77, -0.68)), F, 74, trim, W.BLUE)
        leaf(w, c, c(z * 104, -118, DEEP + 16), W.unit(c.d(z * 0.75, -1)), F, 84, trim, W.BLUE)
        leaf(w, c, c(z * 40, -128, DEEP + 16), W.unit(c.d(z * 0.10, -1)), F, 70, trim, W.BLUE)
    # the beast on the ridge
    w.part = "beast"
    start = len(w.c)
    b = lambda x, y, z=0: c(x, 270 + y, DEEP + 46 + z)
    if k % 2 == 0:                                               # a stag's head
        w.plate(b(0, 32), c.d(0, 0.3, 1), c.d(0, 1, -0.2), (30, 26, 54), wood)
        w.plate(b(0, 76, 14), c.d(0, 1, 0), c.d(0, -0.35, 1), (25, 24, 52), wood)
        for z in (-1, 1):
            w.plate(b(27 * z, 88, -4), c.d(0, 0, 1), W.unit(c.d(z, 0.35)), (10, 7, 26), wood)
            run = [(10, 94), (31, 118), (45, 150), (39, 182)]
            for (x0, y0), (x1, y1) in zip(run, run[1:]):
                w.plate(b(z * (x0 + x1) / 2, (y0 + y1) / 2), F, c.d(z * (x1 - x0), y1 - y0), (8, 8, math.hypot(x1 - x0, y1 - y0) * 0.95), light)
            for (x, y, u) in ((41, 128, 0.9), (54, 156, 0.8), (17, 116, -0.3)):
                w.plate(b(z * (x + 14 * u), y + 16), F, W.unit(c.d(z * u, 1)), (7, 7, 34), light)
    else:                                                        # a hare, sitting up
        w.plate(b(0, 26), F, c.d(0, 1), (40, 32, 50), wood)
        w.plate(b(0, 66, 6), F, c.d(0, 1), (28, 28, 27), wood)
        for z in (-1, 1):
            w.plate(b(10 * z, 108), F, W.unit(c.d(z * 0.18, 1)), (12, 8, 56), wood)
            w.plate(b(10 * z, 108, 6), F, W.unit(c.d(z * 0.18, 1)), (5, 4, 44), light)
            w.plate(b(15 * z, 8, 20), c.d(0, 1), c.d(0, 0, 1), (13, 14, 36), wood)
    land.grow(w, start, b(0, 0), 1.35)
    # the bird, and its door
    w.part = "bird"
    out = k % 2 == 0
    for z in (-1, 1):
        if out:
            w.plate(c(z * 54, 118, DEEP + 32), c.d(1, 0), c.d(0, 1), (52, 6, 66), light)
        else:
            w.plate(c(z * 17, 118, DEEP + 4), F, c.d(0, 1), (31, 7, 66), light)
            w.plate(c(z * 5, 116, DEEP + 12), F, c.d(0, 1), (5, 6, 14), trim)
    w.plate(c(0, 160, DEEP + 8), F, c.d(1, 0), (12, 14, 84), trim)
    if out:
        far = DEEP + 158
        n = 5
        for i in range(n):                                       # lazy tongs
            z0, z1 = DEEP + (far - DEEP - 10) * i / n, DEEP + (far - DEEP - 10) * (i + 1) / n
            for s in (-1, 1):
                v = c.d(0, 0, z1 - z0) + c.d(34 * s, 0)
                w.plate(c(0, 96 + 4 * s, (z0 + z1) / 2), c.d(0, 1), v, (6, 6, np.linalg.norm(v)), W.BLUE)
        w.plate(c(0, 104, far), c.d(0, 1), F, (42, 7, 46), trim)
        B = lambda x, y, z=0: c(x, 110 + y, far + z)
        w.plate(B(0, 28, 0), W.unit(c.d(0, 1, -0.5)), W.unit(c.d(0, 0.5, 1)), (34, 32, 54), wood)
        w.plate(B(0, 71, 38), c.d(0, 1), F, (26, 25, 27), wood)
        for s in (-1, 1):
            w.plate(B(0, 71 + 5.5 * s, 66), c.d(0, 1), W.unit(c.d(0, 0.30 * s, 1)), (11, 6, 28), W.TEAMS[2] if wood != W.TEAMS[2] else W.TEAMS[1])
            w.plate(B(15 * s, 76, 42), c.d(1, 0), F, (7, 4, 7), light)
            v = W.unit(c.d(s, 0.65, -0.25))
            for i in range(3):
                w.plate(B(0, 36, 6 - 15 * i) + v * (50 + 2 * i), W.unit(np.cross(F, v)), v, (13, 5, 60 - 9 * i), light)
            w.plate(B(7 * s, 8, 4), c.d(1, 0), c.d(0, 1), (4, 4, 18), W.BLUE)
        for s in (-1, 0, 1):
            w.plate(B(13 * s, 6, -56), W.unit(c.d(0, 1, -0.3)), W.unit(c.d(0.3 * s, -0.35, -1)), (11, 5, 50), light)
    # the pendulum and the two weights
    w.part = "swing"
    t = 0.30 * math.sin(1.7 * k + 0.6)
    v = c.d(math.sin(t), -math.cos(t))
    p = c(0, -118, 6)
    for i in range(5):
        w.plate(p + v * (24 + 46 * i), F, v, (8, 6, 43), W.BLUE)
    q = p + v * 268
    for r, n in ((38, 14), (15, 6)):
        for i in range(n):
            e = math.tau * i / n
            o = c.d(math.cos(e), math.sin(e))
            w.plate(q + o * r, F, np.cross(F, o), (22, 12, math.tau * r / n * 0.92), light if r > 20 else trim)
    for z in (-1, 1):
        low = 170 + 110 * ((k * 2 + (z > 0)) % 3)
        x = 66 * z
        w.part = "chain"
        n = low // 15
        for i in range(n):
            for s in (-1, 1):
                e = c.d(1, 0) if i % 2 else F
                w.plate(c(x, -122 - low * (i + 0.5) / n, -6) + e * 4.5 * s, np.cross(e, A), A, (4, 4, low / n * 0.98), W.BLUE)
        w.part = "cone"
        for j in range(6):
            r = 25 * math.sin(math.pi * (j + 0.9) / 7.2) + 3
            m = 7 if r > 14 else 4
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                o = c.d(math.cos(e), 0, math.sin(e))
                w.plate(c(x, -122 - low - 12 - 19 * j, -6) + o * r, W.unit(o + A * 0.45), W.unit(A * -1 + o * 0.5), (math.tau * r / m * 0.9, 7, 24), wood if j % 2 else light)


def wheel(w, c, n, r, teeth, wide, hue, trim, turn, spokes=6):
    a, b = W.tangent_pair(n)
    O = lambda e: a * math.cos(e) + b * math.sin(e)
    for i in range(teeth):
        e = turn + math.tau * i / teeth
        w.plate(c + O(e) * r, n, np.cross(n, O(e)), (wide * 0.9, 13, math.tau * r / teeth * 0.95), hue)
        w.plate(c + O(e) * (r + wide * 0.45 + 9), n, O(e), (math.tau * r / teeth * 0.46, 13, 17), hue)
    for i in range(spokes):
        e = turn + math.tau * i / spokes
        long = r - wide * 0.45 - 34
        w.plate(c + O(e) * (34 + long / 2), n, O(e), (14, 9, long * 0.96), trim)
    for i in range(8):
        e = turn + math.tau * i / 8
        w.plate(c + O(e) * 24, n, np.cross(n, O(e)), (18, 20, 18), trim)


def works(w):
    """Behind every dial, the same train of wheels, hung round the middle."""
    w.part = "wheel"
    for k in range(N):
        e = math.tau * (k + 0.5) / N
        for z in (-1, 1):
            n = W.unit(ring(e, 1) + A * 0.62 * z)
            wheel(w, n * 560, n, 122, 30, 26, W.TEAMS[(k + (z > 0)) % 3], W.TEAMS[(k + 1 + (z > 0)) % 3], 0.1 * k)
    for z in (-1, 1):
        wheel(w, A * z * 600, A * z, 226, 48, 34, W.TEAMS[1 if z > 0 else 2], W.TEAMS[0], 0.0, 9)
        w.part = "wheel"
        for i in range(10):                                      # the bell above, the bellows below
            e = math.tau * i / 10
            o = ring(e, 1)
            for j, (r, y) in enumerate(((20, 168), (46, 150), (60, 118), (68, 84), (84, 56))):
                r2, y2 = ((46, 150), (60, 118), (68, 84), (84, 56), (92, 48))[j]
                v = o * (r2 - r) - A * z * (y - y2)
                w.plate(A * z * (612 + (y + y2) / 2) + o * (r + r2) / 2, W.unit(np.cross(np.cross(A, o), v)), v, (math.tau * (r + r2) / 2 / 10 * 0.9, 6, np.linalg.norm(v) * 0.94), W.TEAMS[2 if z > 0 else 1])


def floor(w):
    """The case they all share: planks round the core, pegged."""
    m = 44
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 62))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            w.part = "plank"
            w.plate(d * (G0 - 18), d, np.cross(A, o), (29, 7, math.tau * r / n * 0.95), W.TEAMS[0] if j % 11 == 5 else W.BLUE)
            if (i + 3 * j) % 5 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def links(w):
    """A shaft from the works to the back of every dial, and the rail the clocks hang from."""
    w.part = "rail"
    n = 72
    for y, hue in ((-250, W.TEAMS[1]), (330, W.TEAMS[2])):
        r = FAR + 92
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            w.plate(ring(e, r, y), ring(e, 1), np.cross(A, ring(e, 1)), (22, 12, math.tau * r / n * 0.95), hue)
    for k in range(N):
        e = math.tau * k / N
        for x in (-0.115, 0.115):
            for j in range(10):
                w.plate(ring(e + x, FAR + 92, -222 + 58 * j), ring(e, 1), A, (14, 10, 55), W.BLUE)


def build(w):
    for k in range(N):
        house(w, Clock(k))
    links(w)
    works(w)
    floor(w)
    land.first(w, "hand", "bird", "beast", "dial", "leaf", "swing", "cone", "chain", "wall", "roof", "wheel", "rail", "plank")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def by(k, x, y, z, tx, ty, tz, fov=84):
    c = Clock(k)
    return look(c(x, y, z), c(tx, ty, tz), fov, A)


SHOTS = {
    "whole": look(ring(0.52, 1010, 560), ring(0.5, 0, -40), 88, A),
    "clock": by(1, 120, 60, 400, 0, 70, 30, 92),
    "bird": by(2, -95, 215, 335, 5, 165, 150, 90),
    "swing": by(0, -190, -330, 230, 0, -250, 0, 90),
    "wheels": look(ring(0.10, 640, 420), ring(0.75, 480, 330), 92, A),
    "between": look(ring(4.75, 900, 60), ring(4.19, 760, 60), 88, A),
}
PARTS = {"nucleus": "Cone", "membrane": "Shelaiditherself", "cytoplasm": ("Vespers", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Beetle", "Mass", 5), ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4))]
HIVES = []
