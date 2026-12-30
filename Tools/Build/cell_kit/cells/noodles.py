"""It is polite to make a noise.
"""
import math

import numpy as np

import land
import world as W

KEY = "noodles"
SEED = 1783
NAME = "Slurp"
DESCRIPTION = "You are in the soup. Noodles as thick as tree trunks loop round the egg in the middle, five helpings of them, and two chopsticks have come down out of the sky and are pulling a great hank of them up out of the broth. Fly up between the hanging strands, or slip under the fish cakes, the spring onions and the prawns that float round the rim of the bowl."
ORIGIN = {
    "maker": "a cook who has done nothing else for forty years",
    "today": "strands here are roads, roots or nerves, and nobody is about to eat them",
    "needs": "something long, soft and tangled that all pulls one way at once",
}
H = W.frame([0.30, 0.86, 0.40], [0.94, -0.22, -0.26])
G0 = 456.0
A = H[:, 1]
LEVEL = 60.0                                                    # how high the broth stands, up the axis
HANK = H[:, 0]                                                  # which side the chopsticks are on


def ring(e, r, y):
    return (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * r + A * y


def bowl(w):
    R = 1085.0
    P = lambda e, q: ring(e, R * math.sin(q), -R * math.cos(q))
    top = math.acos(-0.13)
    n = 30
    w.part = "rib"
    for k in range(n):
        e = math.tau * k / n
        o = ring(e, 1, 0)
        lo = 0.30 if k % 2 else 0.62
        m = round((top - lo) * R / 62)
        for i in range(m):
            q = lo + (top - lo) * (i + 0.5) / m
            c = P(e, q)
            w.plate(c, W.unit(c), np.cross(W.unit(c), np.cross(A, o)), (13, 8, (top - lo) * R / m * 0.93), W.BLUE)
    for q, wide, part, hue in ((top, 34, "lip", W.TEAMS[0]), (top - 0.06, 16, "lip", W.TEAMS[2]), (top - 0.34, 16, "lip", W.TEAMS[2]), (0.62, 15, "rib", W.BLUE), (0.30, 26, "lip", W.TEAMS[0])):
        m = round(math.tau * R * math.sin(q) / 46)
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            c = P(e, q)
            w.part = part
            w.plate(c, W.unit(c), np.cross(A, ring(e, 1, 0)), (wide, 12, math.tau * R * math.sin(q) / m * 0.94), hue)
    w.part = "key"                                               # the pattern that goes round every bowl like this
    m = 26
    for i in range(m):
        e0, st = math.tau * i / m, math.tau / m
        S = lambda x, y: P(e0 + st * x, top - 0.20 + 0.085 * y)
        for (x0, y0), (x1, y1) in (((0.08, -1), (0.08, 1)), ((0.08, 1), (0.80, 1)), ((0.80, 1), (0.80, -0.55)), ((0.80, -0.55), (0.36, -0.55)), ((0.36, -0.55), (0.36, 0.40)), ((0.08, -1), (1.0, -1))):
            a, b = S(x0, y0), S(x1, y1)
            for z in range(2):
                u, v = a + (b - a) * z / 2, a + (b - a) * (z + 1) / 2
                w.plate((u + v) / 2, W.unit(u + v), v - u, (12, 7, np.linalg.norm(v - u) * 0.90), W.TEAMS[1])


def noodle(w, pts, hue, step=40.0, wide=17.0):
    """Two flat faces and a round back would be nicer, but this is a noodle, not a pipe."""
    run = W.resample(np.asarray(pts, float), step)
    n = len(run) - 1
    for i in range(n):
        v = run[i + 1] - run[i]
        c = (run[i] + run[i + 1]) / 2
        o = W.unit(c)
        nrm = o - W.unit(v) * (o @ W.unit(v))
        w.plate(c, W.unit(nrm), v, (wide, wide * 0.72, np.linalg.norm(v) * 0.97), hue)


def helpings(w):
    """Five, each a hank of strands that keep company, one under another, folded back and forth round the egg."""
    w.part = "noodle"
    rng = np.random.default_rng(SEED)
    for k in range(5):
        tilt = W.unit(np.array([0.13 * math.cos(0.5), 1.0, 0.13 * math.sin(0.5)]))
        n = H @ tilt
        a, b = W.tangent_pair(n)
        for s in range(6):
            pts = []
            off = (s - 2.5) * 25.0 - 95 - 158 * k
            for i in range(301):
                e = math.tau * i / 300
                r = (745, 770, 745, 560, 330)[k] + (150, 130, 135, 190, 120)[k] * math.sin((5, 4, 6, 3, 5)[k] * e + k) + 9 * math.sin(7 * e + 2.4 * s)
                z = 52 * math.sin(3 * e) + 20 * math.sin(7 * e) + off
                p = (a * math.cos(e) + b * math.sin(e)) * r + n * z
                L = np.linalg.norm(p)
                if L < 545:
                    p = p * 545 / L
                pts.append(p)
            noodle(w, pts, W.TEAMS[(0, 1, 2, 0, 1)[k]])


GRIP = HANK * 640 + A * 640
WAY = W.unit(HANK * 0.30 + A * 0.62 + H[:, 2] * 0.72)           # the way the chopsticks point, going back to the hand


def lifted(w):
    """What the chopsticks have got hold of."""
    w.part = "strand"
    s = W.unit(np.cross(WAY, A))
    rng = np.random.default_rng(SEED + 2)
    for i in range(13):
        x = (i - 6) * 19.0
        top = GRIP + WAY * x * 0.9 + s * 3 * (i % 2)
        for z in (-1, 1):
            reach = 74 + 12 * (i % 4)
            foot = top + s * z * reach + WAY * 0.4 * x - A * (640 - LEVEL + 40 + 24 * (i % 3))
            pts = []
            for f in np.linspace(0, 1, 40):
                y = top + (foot - top) * f
                over = s * z * 34 * math.sin(math.pi * min(1, f * 2.6)) * (1 if f < 0.385 else 0)
                sway = s * 13 * math.sin(5.0 * f + 0.6 * i) * f + WAY * 9 * math.sin(4 * f + i) * f
                pts.append(y + over + A * 26 * (1 - min(1, f * 7)) ** 2 + sway)
            noodle(w, pts, W.TEAMS[(i // 5) % 3], 40.0, 15.0)
    w.part = "drip"
    for i in range(16):
        c = GRIP + s * rng.uniform(-150, 150) + WAY * rng.uniform(-120, 120) - A * rng.uniform(150, 540)
        w.plate(c, s, A, (9, 9, 20), W.BLUE)


def chopsticks(w):
    w.part = "stick"
    s = W.unit(np.cross(WAY, A))
    up = np.cross(s, WAY)
    for z in (-1, 1):
        tip = GRIP - WAY * 165 + up * (27 * z + 6)
        v = W.unit(WAY + up * 0.055 * z)
        n = 13
        for i in range(n):
            wide = 21 + 1.7 * i
            c = tip + v * (20 + 41 * i)
            if np.linalg.norm(c) > 1150:
                break
            band = i in (9, 11)
            for q in range(4):
                o = up * math.cos(math.pi / 2 * q) + s * math.sin(math.pi / 2 * q)
                w.plate(c + o * wide * 0.5, o, v, (wide * 0.95, 5, 39.5), W.TEAMS[1] if band else W.TEAMS[2])


def broth(w):
    """The top of it, in rings that spread from where the noodles leave."""
    c0 = ring(0, 640, LEVEL)
    w.part = "broth"
    for k in range(0, 9, 2):
        r = 178 + 76 * k
        n = round(math.tau * r / 50)
        for i in range(n):
            e = math.tau * (i + 0.5 * (k % 2)) / n
            p = c0 + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * r
            d = np.linalg.norm(p)
            if d < 520 or np.linalg.norm(p - A * LEVEL) > 1010 or (i + k) % 5 == 4:
                continue
            w.plate(p, A, -H[:, 0] * math.sin(e) + H[:, 2] * math.cos(e), (13, 5, math.tau * r / n * 0.86), W.BLUE)


def toppings(w):
    # fish cakes: a white wheel with a frilled edge and a curl in it
    for k, (e, r, t) in enumerate(((1.35, 770, 0.25), (2.35, 850, -0.3), (4.55, 780, 0.2))):
        c = ring(e, r, LEVEL + 26)
        n = W.unit(A + ring(e, 1, 0) * t)
        a, b = W.tangent_pair(n)
        start = len(w.c)
        w.part = "cake"
        for j, (rr, m) in enumerate(((92, 20), (67, 14))):
            for i in range(m):
                q = math.tau * i / m
                o = a * math.cos(q) + b * math.sin(q)
                w.plate(c + o * (rr + (6 if j == 0 and i % 2 else 0)), n, np.cross(n, o), (23, 24, math.tau * rr / m * 0.92), W.TEAMS[0])
        w.part = "curl"
        pts = [c + n * 15 + (a * math.cos(q) + b * math.sin(q)) * (5 + 9.6 * q) for q in np.linspace(0.5, 9.2, 80)]
        run = W.resample(np.array(pts), 23.0)
        for i in range(len(run) - 1):
            v = run[i + 1] - run[i]
            w.plate((run[i] + run[i + 1]) / 2, n, v, (12, 13, np.linalg.norm(v) * 0.94), W.TEAMS[1])
        land.grow(w, start, c, 1.4)
    # half an egg, twice
    for k, (e, r) in enumerate(((3.45, 800), (5.35, 860))):
        c = ring(e, r, LEVEL + 4)
        n = W.unit(A * 0.9 - ring(e, 1, 0) * 0.42)
        a, b = W.tangent_pair(n)
        w.part = "egg"
        for j, (rr, y, m, hue, lean) in enumerate(((84, 6, 18, W.BLUE, 0.9), (76, -26, 16, W.BLUE, 0.0), (52, -52, 11, W.BLUE, -0.9), (59, 15, 13, W.BLUE, 9), (37, 19, 9, W.TEAMS[2], 9), (13, 24, 4, W.TEAMS[2], 9))):
            for i in range(m):
                q = math.tau * i / m
                o = a * math.cos(q) * 1.22 + b * math.sin(q)
                w.plate(c + o * rr + n * y, W.unit(W.unit(o) + n * lean), np.cross(n, W.unit(o)), (25, 7, math.tau * rr * 1.1 / m * 0.9), hue)
    # spring onions
    rng = np.random.default_rng(SEED + 4)
    w.part = "onion"
    for i in range(30):
        e, r = rng.uniform(0, math.tau), rng.uniform(560, 960)
        c = ring(e, r, LEVEL + rng.uniform(14, 34))
        if np.linalg.norm(c - ring(0, 640, LEVEL)) < 190:
            continue
        n = W.unit(A + rng.normal(size=3) * 0.45)
        a, b = W.tangent_pair(n)
        for rr, m in ((23, 8), (11, 5)):
            for q in range(m):
                t = math.tau * q / m
                o = a * math.cos(t) + b * math.sin(t)
                w.plate(c + o * rr, o, np.cross(n, o), (14, 5, math.tau * rr / m * 0.9), W.TEAMS[0])
    # sheets of seaweed, standing against the rim
    w.part = "seaweed"
    for k in range(3):
        for x in range(4):
            for y in range(4):
                e = 2.85 + 0.075 * (x - 1.5) + 0.24 * k
                w.plate(ring(e, 935 + 14 * y + 5 * math.sin(2 * x + k), LEVEL + 10 + 52 * y), W.unit(ring(e, 1, 0) - A * 0.25), A, (62, 4, 48), W.TEAMS[0] if (x + y) % 3 else W.BLUE)
    # and prawns
    for k, (e, r) in enumerate(((1.85, 660), (4.0, 690), (4.98, 700), (5.85, 910))):
        c = ring(e, r, LEVEL + 62)
        o = ring(e + 0.7 * k, 1, 0)
        s = np.cross(A, o)
        w.part = "prawn"
        for i in range(9):
            q = -0.55 + 0.52 * i
            v = o * math.cos(q) + A * math.sin(q)
            rr = 56 - 1.2 * i
            fat = 34 - 2.4 * i
            t = np.cross(s, v)
            w.plate(c + v * rr, v, t, (fat, fat * 0.8, 27), W.TEAMS[1] if i % 2 else W.TEAMS[2])
            if 0 < i < 6:
                for z in (-1, 1):
                    w.plate(c + v * (rr - fat * 0.4 - 11) + s * 8 * z, s, v, (4, 4, 20), W.TEAMS[1])
        q = -0.55 + 0.52 * 9
        v = o * math.cos(q) + A * math.sin(q)
        for z in (-1, 0, 1):
            w.plate(c + v * 45 + s * 13 * z, v, W.unit(np.cross(s, v) + s * 0.5 * z), (11, 4, 30), W.TEAMS[1])


def core(w):
    """The other egg."""
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            yolk = q < 0.62
            edge = 0.62 <= q < 0.76
            w.part = "yolk" if yolk else "white"
            w.plate(d * (G0 - (12 if yolk else 5 if edge else 18)), d, np.cross(A, o), (29, 9 if yolk or edge else 6, math.tau * r / n * 0.95), W.TEAMS[2] if yolk else W.BLUE)
            if not edge and (i + 5 * j) % 6 == 0:
                w.sow(d * (G0 - (6 if yolk else 12)), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    chopsticks(w)
    lifted(w)
    toppings(w)
    helpings(w)
    bowl(w)
    broth(w)
    core(w)
    land.first(w, "stick", "curl", "cake", "prawn", "egg", "strand", "seaweed", "onion", "noodle", "key", "lip", "rib", "drip", "broth", "yolk", "white")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

SHOTS = {
    "whole": look(ring(2.2, 700, 860), ring(0, 90, 90), 92, A),
    "lift": look(ring(0.75, 760, 190), GRIP - A * 130, 84, A),
    "up": look(ring(0.22, 700, 200), GRIP + A * 30, 92, H[:, 2]),
    "under": look(ring(3.3, 860, -330), ring(4.1, 620, -220), 88, A),
    "cakes": look(ring(1.80, 620, 360), ring(2.45, 890, 60), 86, A),
    "tangle": look(ring(5.0, 760, -560), ring(5.6, 560, -300), 90, A),
}
PARTS = {"nucleus": "Meander", "membrane": "Iusuallycutitup", "cytoplasm": ("Kitchen", "clumps"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 6, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.95},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 4), ("Firefly", "Charge", 6), ("Dragonfly", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
