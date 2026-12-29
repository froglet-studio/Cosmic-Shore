"""In the films you have to dodge.

There is a rock. The next one is over there. No, further.
"""
import math

import numpy as np

import land
import world as W

KEY = "asteroids"
SEED = 1709
NAME = "Mostly Gaps"
DESCRIPTION = "A belt of tumbling rocks goes round the world in four broad rings, with a clear lane between each and the next where a great planet that you cannot see keeps sweeping it clean. Fly a whole lap down one of the lanes, then cut across through the rocks. Three of them have been claimed, and one has another rock going round it."
ORIGIN = {
    "maker": "a planet that never quite came together, and a larger one that would not let it",
    "today": "rings here are ice, combed by small moons (Shepherd Moons)",
    "needs": "rocks with room to fly between them, sorted by how long they take to go round",
}
H = W.frame([0.30, 0.86, 0.42], [0.94, -0.18, -0.30])
G0 = 456.0
RINGS = ((560, 650), (715, 805), (865, 945), (1000, 1075))       # what is left between the lanes
LANES = (682, 835, 972)


def rock(w, c, R, spin, team, trim, seed, craters=0):
    """A lump: faces of a ball pushed in and out, and longer one way than another."""
    rng = np.random.default_rng(seed)
    n = 26 if R > 44 else 18 if R > 24 else 12
    D = W.fibonacci(n)
    bump = land.noise(seed, 1.9)
    long = np.array([1.28, 0.92, 0.80])
    holes = W.unit(rng.normal(size=(craters, 3))) if craters else np.zeros((0, 3))
    size = R * math.sqrt(4 * math.pi / n) * 0.90
    for d in D:
        k = 1 + 0.13 * float(np.asarray(bump(d)).ravel()[0])
        hit = len(holes) and np.max(holes @ d) > 0.90
        p = d * long * R * (k - (0.10 if hit else 0))
        nrm = W.unit(d / long)
        a, _ = W.tangent_pair(nrm)
        w.plate(c + spin @ p, spin @ nrm, spin @ a, (size, R * 0.20 + 3, size), trim if hit else team)


def turn(seed):
    q = np.linalg.qr(np.random.default_rng(seed).normal(size=(3, 3)))[0]
    return q * np.sign(np.linalg.det(q))


def on(e, r, h=0.0):
    return (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * r + H[:, 1] * h


def belt(w):
    rng = np.random.default_rng(SEED)
    big = []
    for q, (a, b) in enumerate(RINGS):
        hue = W.TEAMS[q % 3]
        n = (20, 26, 30, 34)[q]
        for i in range(n):
            e = math.tau * (i + 0.7 * rng.uniform(-0.5, 0.5)) / n
            R = (11 + 27 * rng.uniform() ** 2.2) * (0.9 + 0.12 * q)
            r = rng.uniform(a + 0.5 * R, b - 0.5 * R)
            h = rng.normal() * (38 + 12 * q)
            if any(np.linalg.norm(on(e, r, h) - c) < R * 1.4 + S for c, S in big) or any(np.linalg.norm(on(e, r, h) - on(*GREAT[k][:3])) < GREAT[k][3] * 1.7 + 1.5 * R for k in range(len(GREAT))):
                continue
            big.append((on(e, r, h), R * 1.4))
            w.part = "rock"
            rock(w, on(e, r, h), R, turn(SEED + 97 * q + i), hue if i % 2 else W.BLUE, W.BLUE if i % 2 else hue, SEED + 31 * q + i, 1 if R > 24 else 0)
        for i in range(40 + 12 * q):                             # and gravel
            w.part = "gravel"
            e = rng.uniform(0, math.tau)
            c = on(e, rng.uniform(a, b), rng.normal() * 44)
            t = turn(SEED + 1000 * q + i)
            if min(np.linalg.norm(c - p) - S for p, S in big) > 14:
                w.plate(c, t[0], t[1], tuple(rng.uniform(6, 13, 3)), hue if i % 3 == 0 else W.BLUE)


GREAT = [(0.4, 604, 34, 58), (2.1, 760, -28, 66), (3.6, 905, 40, 70), (4.9, 752, 22, 54), (5.7, 1036, -30, 62)]


def great(w):
    """The five that have names."""
    for k, (e, r, h, R) in enumerate(GREAT):
        c = on(e, r, h)
        t = turn(SEED + 7 * k)
        hue, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        w.part = "great"
        rock(w, c, R, t, hue, trim, SEED + 500 + k, 4)
        up = H[:, 1] * (1 if h > 0 else -1)
        if k < 3:
            claim(w, c + up * R * 1.08, up, on(e, 1.0) * 1.0, trim, k)
        if k == 3:                                               # it has company
            a, b = W.tangent_pair(W.unit(up + on(e, 0.4)))
            w.part = "orbit"
            for i in range(30):
                g = math.tau * i / 30
                o = a * math.cos(g) + b * math.sin(g)
                if i > 2:
                    w.plate(c + o * 128, np.cross(a, b), np.cross(np.cross(a, b), o), (4, 4, 17), W.BLUE)
            w.part = "rock"
            rock(w, c + a * 128, 17, turn(3), trim, W.BLUE, SEED + 77, 1)


def claim(w, c, up, out, hue, k):
    """A mast, a dome, a drill and a flag, so that nobody else can have it."""
    s = np.cross(up, W.unit(out))
    o = np.cross(s, up)
    w.part = "claim"
    for h in range(5):
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            z = 13 - 2.1 * h
            w.plate(c + up * (8 + 19 * h) + s * z * x + o * z * y, s, up, (4, 4, 18), W.BLUE)
        w.plate(c + up * (17 + 19 * h) + s * (12 - 2 * h), s, o, (3, 4, 19 - 4 * h), hue)
        w.plate(c + up * (17 + 19 * h) - s * (12 - 2 * h), s, o, (3, 4, 19 - 4 * h), hue)
    w.plate(c + up * 108, s, up, (5, 5, 24), W.BLUE)
    w.plate(c + up * 112 + s * 15, o, s, (15, 3, 24), hue)
    for j, (r, z) in enumerate(((21, 7), (15, 18), (6, 25))):
        n = (8, 6, 3)[j]
        for i in range(n):
            g = math.tau * i / n
            v = s * math.cos(g) + o * math.sin(g)
            w.plate(c - s * 46 + v * r + up * z - up * 5, W.unit(v + up * (0.25 + 0.6 * j)), np.cross(up, v), (12, 4, math.tau * r / n * 0.92), hue if j == 1 else W.BLUE)
    w.part = "tug"                                               # and somebody on the way home with a load
    p = c + up * 95 + o * 120 - s * 60
    v = W.unit(o * 0.8 + s * 0.5)
    r = np.cross(v, up)
    w.plate(p, up, v, (18, 16, 44), hue)
    w.plate(p + v * 28, up, v, (12, 11, 13), W.BLUE)
    for z in (-1, 1):
        w.plate(p + r * 19 * z - v * 10, up, v, (13, 13, 30), W.BLUE)
        w.plate(p + r * 19 * z - v * 34, up, v, (8, 8, 14), hue)
    for i in range(4):
        w.plate(p - v * (52 + 17 * i), up, v, (3, 3, 14), W.BLUE)
    rock(w, p - v * 142, 21, turn(k + 40), W.BLUE, hue, SEED + 900 + k, 0)


def lanes(w):
    """Broken lines down the middle of each clear lane, one mark for each step of the same time."""
    w.part = "lane"
    for q, r in enumerate(LANES):
        n = round(math.tau * r / 52)
        for i in range(n):
            e = math.tau * i / n
            w.plate(on(e, r), H[:, 1], np.cross(H[:, 1], on(e, 1.0)), (6, 4, 24), W.TEAMS[q])


def ground(w):
    """The core is one more rock, with the marks of everything that did not miss."""
    A = H[:, 1]
    rng = np.random.default_rng(SEED + 5)
    C = W.unit(rng.normal(size=(26, 3)))
    size = rng.uniform(0.10, 0.30, 26)
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            far = np.arccos(np.clip(C @ d, -1, 1)) / size
            k = int(np.argmin(far))
            f = far[k]
            rim = 0.78 < f < 1.10
            w.part = "rim" if rim else "floor"
            lean = W.unit(d - (C[k] - d * (C[k] @ d)) * (0.5 if rim else 0))
            w.plate(d * (G0 - (6 if rim else 28 if f < 0.78 else 19)), lean, np.cross(A, o), (28, 8 if rim else 6, math.tau * r / n * 0.94), W.TEAMS[k % 3] if rim else W.BLUE)
            if f > 1.25 and (i + 5 * j) % 6 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    great(w)
    belt(w)
    lanes(w)
    ground(w)
    land.first(w, "claim", "tug", "great", "rock", "orbit", "lane", "gravel", "rim", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (H[:, 1] if up is None else up).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 58, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "lane": look(on(0.9, 682, 50), on(1.6, 690, 0), 86),
    "claim": look(on(1.78, 700, 40), on(2.1, 760, -70), 80),
    "pair": look(on(4.55, 640, 190), on(4.9, 760, 22), 80),
    "above": look(on(3.0, 700, 560), on(3.5, 720, 0), 86),
    "through": look(on(5.2, 900, 60), on(6.1, 800, -10), 90),
}
PARTS = {"nucleus": "Shattered", "membrane": "Dinoswamp", "cytoplasm": ("Salt", "layers"), "sky": "Giantrise"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Blowball", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Dragonfly", "Time", 4))]
HIVES = []
