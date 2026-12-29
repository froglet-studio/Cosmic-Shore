"""The sea goes in at one end. Dinner comes out at the other.
"""
import math

import numpy as np

import land
import world as W

KEY = "saltworks"
SEED = 1847
NAME = "Pass It Down, Would You"
DESCRIPTION = "The whole of this world has been laid out in shallow pans with a low wall round each, and the sea is let in at one end and moved along until only the salt is left. Windmills with cloth sails lift the water, raked salt stands in white cones along the walls, and in the last and saltiest pans the crystals have been left alone and have grown as big as houses. Fly down the rows between the cones, then in among the hollow stepped crystals."
ORIGIN = {
    "maker": "the sun, the wind, and a family with wooden rakes",
    "today": "crystals here are gems or metal (Geode, Hopper Crystals), and water here moves (Rice Terraces)",
    "needs": "a flat place, a dry summer, and patience",
}
H = W.frame([0.44, 0.76, 0.48], [0.87, -0.49, -0.02])
A = H[:, 1]
G0 = 456.0
BANDS = ((-1.18, 5), (-0.86, 8), (-0.54, 11), (-0.18, 12), (0.18, 12), (0.54, 11), (0.86, 8), (1.18, 5))
DEEP = (0.30, 0.31, 0.32, 0.34, 0.34, 0.32, 0.31, 0.30)


def P(lat, e, h=0.0):
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    d = o * math.cos(lat) + A * math.sin(lat)
    return d * (G0 + h), d, A * math.cos(lat) - o * math.sin(lat), H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)


def pans():
    """(index, middle latitude, middle longitude, half height, half width, stage: 0 sea, 1 brine, 2 strong, 3 raked, 4 left alone)"""
    n = 0
    for b, (lat, m) in enumerate(BANDS):
        for i in range(m):
            stage = (0, 1, 1, 2, 3, 3, 4, 4)[b] if (i * 5 + b) % 7 else (1, 2, 2, 3, 2, 4, 3, 3)[b]
            yield n, lat, math.tau * (i + 0.5 * (b % 2)) / m, DEEP[b] / 2, math.pi / m, stage
            n += 1


def water(w):
    for n, lat, e, hl, he, stage in pans():
        long = 2 * he * G0 * math.cos(lat)
        a, b = max(2, round((2 * hl * G0 - 26) / 30)), max(2, round((long - 26) / 40))
        fl, fe = hl * (1 - 13 / (hl * G0)), he * (1 - 26 / long)
        for i in range(a):
            for j in range(b):
                q, t = lat - fl + 2 * fl * (i + 0.5) / a, e - fe + 2 * fe * (j + 0.5) / b
                p, u, k, g = P(q, t, -21)
                w.part = "pan"
                edge = i in (0, a - 1) or j in (0, b - 1)
                hue = {0: W.TEAMS[0], 1: W.TEAMS[0] if edge else W.BLUE, 2: W.TEAMS[1] if not edge else W.BLUE, 3: W.BLUE, 4: W.TEAMS[1] if edge else W.BLUE}[stage]
                w.plate(p, u, g, (2 * fl * G0 / a * 0.93, 5, 2 * fe * G0 * math.cos(q) / b * 0.93), hue)
        # the wall round it
        w.part = "wall"
        r = max(3, round(long / 44))
        for i in range(r):
            t = e - he + 2 * he * (i + 0.5) / r
            p, u, k, g = P(lat + hl, t, -9)
            w.plate(p, u, g, (15, 20, 2 * he * G0 * math.cos(lat + hl) / r * 0.93), W.TEAMS[2])
            if (i + n) % 2 == 0:
                w.sow(p + u * 11, u, (W.BED, W.CLIMB, W.LEDGE)[(i + n) // 2 % 3])
        for i in range(3):
            p, u, k, g = P(lat - hl * 0.88 + 2 * hl * 0.88 * (i + 0.5) / 3, e + he, -9)
            if stage < 3 and i == 1:                             # a sluice in this one
                w.part = "sluice"
                for z in (-1, 1):
                    w.plate(p + k * 15 * z + u * 14, g, u, (7, 9, 46), W.TEAMS[1])
                w.plate(p + u * 40, g, k, (7, 9, 44), W.TEAMS[1])
                w.plate(p + u * 16, g, k, (24, 5, 22), W.BLUE)
                w.part = "wall"
                continue
            w.plate(p, u, k, (15, 20, 2 * hl * 0.88 * G0 / 3 * 0.93), W.TEAMS[2])


def mound(w, c, u, r, hue):
    """Raked salt: a cone, whose sides are as steep as salt will stand."""
    a, b = W.tangent_pair(u)
    for j, (f, m) in enumerate(((0.80, 8), (0.47, 6), (0.17, 3))):
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            v = W.unit(u * 0.95 - o)
            w.plate(c + o * r * f + u * r * 0.95 * (1 - f), W.unit(o * 0.95 + u), v, (math.tau * r * (f - 0.09) / m * 0.92, 6, r * 0.40), hue)


def heaps(w):
    for n, lat, e, hl, he, stage in pans():
        if stage != 3:
            continue
        long = 2 * he * G0 * math.cos(lat)
        m = max(2, round(long / 62))
        w.part = "mound"
        for z in (-1, 1):
            for i in range(m):
                p, u, k, g = P(lat + z * hl * 0.52, e - he + 2 * he * (i + 0.5) / m, -17)
                big = 23 + 3.5 * ((i + n) % 3)
                mound(w, p, u, big, W.TEAMS[(n + i) % 3] if (i + n) % 4 == 0 else W.BLUE)


def crystal(w, c, u, f, half, hue, trim):
    """A hopper: the edges of the cube grew and the faces could not keep up, so every face goes down in steps."""
    x = f
    y = np.cross(u, f)
    axes = (x, y, u)
    for i in range(3):
        for s in (-1, 1):
            n = axes[i] * s
            if n @ u < -0.5:
                continue
            a, b = axes[(i + 1) % 3], axes[(i + 2) % 3]
            for j in range(3):
                r = half * (1 - 0.27 * j)
                deep = half - 6 - 15 * j
                wide = half * 0.20
                for q in range(4):
                    o = (a, b, -a, -b)[q]
                    if j == 0 and (i + 1 + q % 2) % 3 < i:           # the outer edge belongs to two faces: one of them lays it
                        continue
                    t = np.cross(n, o)
                    long = 2 * (r - wide)
                    w.plate(c + n * deep + o * (r - wide / 2 - 3), n, t, (wide * 0.92, 11, long * 0.96), hue if j != 1 else trim if s > 0 else W.BLUE)
            w.plate(c + n * (half - 50), n, a, (half * 0.34, 8, half * 0.34), trim)


def crystals(w):
    rng = np.random.default_rng(SEED)
    k_ = 0
    for n, lat, e, hl, he, stage in pans():
        if stage != 4:
            continue
        long = 2 * he * G0 * math.cos(lat)
        m = 1 if long < 130 else 2
        for i in range(m):
            k_ += 1
            half = min(0.40 * long / m, 58) if (k_ + i) % 3 else min(0.40 * long / m, 40)
            p, u, k, g = P(lat, e + he * (i - (m - 1) / 2) * 1.0, -16)
            t = rng.uniform(0, 1.5)
            f = g * math.cos(t) + k * math.sin(t)
            tip = W.unit(u + k * rng.uniform(-0.28, 0.28) + g * rng.uniform(-0.28, 0.28))
            f = W.unit(f - tip * (f @ tip))
            hue = W.TEAMS[k_ % 3]
            w.part = "crystal"
            crystal(w, p + u * half * 0.80, tip, f, half, hue, W.TEAMS[(k_ + 1) % 3])
            if k_ % 2:                                           # a smaller one that started on its shoulder
                tip2 = W.unit(tip + f * 0.8)
                f2 = W.unit(g - tip2 * (g @ tip2))
                crystal(w, p + u * half * 2.0 + f * half * 0.7, tip2, f2, half * 0.52, W.TEAMS[(k_ + 1) % 3], hue)


def mill(w, k, lat, e, hue, trim):
    """A tower of boards and six cloth sails, jib shaped, on a wheel of ropes."""
    p, u, n_, g = P(lat, e, -14)
    f = n_ * math.cos(0.7 * k) + g * math.sin(0.7 * k)
    s = np.cross(u, f)
    w.part = "mill"
    for j in range(6):
        r = 47 - 4.3 * j
        m = 8
        for i in range(m):
            q = math.tau * (i + 0.5 * (j % 2)) / m
            o = f * math.cos(q) + s * math.sin(q)
            w.plate(p + u * (16 + 30 * j) + o * r, W.unit(o + u * 0.14), np.cross(u, o), (28, 7, math.tau * r / m * 0.92), W.BLUE if j % 2 else hue)
    for j in range(3):
        r = 27 - 9 * j
        for i in range(6):
            q = math.tau * (i + 0.5 * (j % 2)) / 6
            o = f * math.cos(q) + s * math.sin(q)
            w.plate(p + u * (194 + 11 * j) + o * r * 0.8, W.unit(o * 0.6 + u), np.cross(u, o), (15, 6, math.tau * r * 0.8 / 6 * 0.92 + 4), trim)
    c = p + u * 178 + f * 60
    w.plate(c - f * 14, s, f, (11, 11, 44), W.BLUE)
    w.part = "sail"
    turn = 0.5 * k
    for i in range(8):
        q = math.tau * i / 8 + turn
        o = u * math.cos(q) + s * math.sin(q)
        t = np.cross(f, o)
        w.plate(c + o * 66, f, o, (5, 5, 116), W.BLUE)
        for j in range(4):                                       # the cloth, widest at the rim
            y = 34 + 25 * j
            wide = 9 + 10.5 * j
            w.plate(c + o * y + t * (5 + wide / 2) + f * (4 + 1.4 * j), W.unit(f + t * 0.35), o, (wide, 3.5, 23), hue if (i + j) % 2 else trim)
        q2 = q + math.tau / 16
        o2 = u * math.cos(q2) + s * math.sin(q2)
        w.plate(c + o2 * 113 - f * 3, f, np.cross(f, o2), (3.5, 3.5, 88), W.BLUE)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def people(w):
    n = 0
    for k, lat, e, hl, he, stage in pans():
        if stage != 3:
            continue
        n += 1
        p, u, up, g = P(lat, e + he * 0.4 * (-1) ** n, -17)
        f = g if n % 2 else -g
        hue, trim = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        w.part = "raker"
        person(w, p, u, f, 86, hue, trim, 0.45, (1.0, 0.75))
        w.plate(p + u * 86, u, f, (32, 4, 32), W.TEAMS[2])
        v = W.unit(f * 0.9 - u * 0.62)
        q = p + u * 51 + f * 8 + np.cross(u, f) * 14
        w.plate(q + v * 30, W.unit(np.cross(v, np.cross(u, f))), v, (4, 4, 92), W.BLUE)
        w.plate(q + v * 78, f, np.cross(u, f), (13, 5, 44), trim)


def carts(w):
    """A train of flat wagons along the widest wall, going to the great heap."""
    lat = 0.0
    for i in range(16):
        e = 0.6 + 0.115 * i
        p, u, k, g = P(lat, e, 0)
        hue = W.TEAMS[i % 3]
        w.part = "cart"
        for x in (-1, 1):
            for z in (-1, 1):
                w.plate(p + g * 13 * x + k * 13 * z + u * 7, k, g, (12, 5, 12), W.BLUE)
        if i == 15:                                              # the engine
            w.plate(p + u * 25, u, g, (24, 22, 46), W.TEAMS[2])
            w.plate(p + u * 50 - g * 12, u, g, (26, 24, 20), W.TEAMS[1])
            w.plate(p + u * 48 + g * 15, g, u, (10, 10, 22), W.TEAMS[1])
            continue
        w.plate(p + u * 18, u, g, (30, 7, 45), hue)
        for z in (-1, 1):
            w.plate(p + u * 28 + k * 15 * z, W.unit(k - u * 0.3 * z), g, (17, 4, 43), hue)
        w.plate(p + u * 33, u, g, (20, 13, 34), W.BLUE)


def stack(w):
    """The great heap at each end, with a belt going up it."""
    for z in (-1, 1):
        u = A * z
        a, b = H[:, 0], H[:, 2]
        w.part = "stack"
        rows = 9
        R, T = 168, 210
        for j in range(rows):
            f = 1 - (j + 0.5) / rows
            r = R * f
            m = max(4, round(math.tau * r / 32))
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                v = W.unit(u * T - o * R)
                w.plate(u * (G0 - 14 + T * (1 - f)) + o * r, W.unit(o * T + u * R), v, (math.tau * r / m * 0.92, 8, math.hypot(R, T) / rows * 0.93), W.TEAMS[1] if j == 8 else W.TEAMS[0] if (i * 3 // m + (z > 0)) % 3 == 0 and j < 3 else W.BLUE)
        w.part = "belt"
        o = a * math.cos(1.1) + b * math.sin(1.1)
        s = np.cross(u, o)
        p0, p1 = u * (G0 - 20) + o * 312, u * (G0 + T + 46) + o * 24
        v = p1 - p0
        L = np.linalg.norm(v)
        n = round(L / 40)
        nn = W.unit(np.cross(s, v))
        nn = nn if nn @ u > 0 else -nn
        for i in range(n):
            c = p0 + v * (i + 0.5) / n
            w.plate(c, nn, v, (24, 5, L / n * 0.94), W.BLUE)
            for y in (-1, 1):
                w.plate(c + s * 16 * y, nn, v, (6, 13, L / n * 0.96), W.TEAMS[2])
            if i % 2:
                w.plate(c + nn * 10, nn, s, (15, 11, 15), W.TEAMS[1])
        for i in range(1, 4):
            c = p0 + v * i / 4 - nn * 10
            for y in (-1, 1):
                g = c - u * (c @ u - (G0 - 24)) * 0.62 + s * 12 * y
                w.plate((c + s * 12 * y + g) / 2, o, c + s * 12 * y - g, (7, 7, np.linalg.norm(c + s * 12 * y - g) * 0.95), W.TEAMS[2])


def build(w):
    for k, (lat, e) in enumerate(((-0.70, 0.35), (-0.70, 2.45), (-0.70, 4.50), (0.36, 1.35), (0.36, 3.45), (0.36, 5.55), (-0.36, 5.0), (1.02, 0.4), (1.02, 3.3))):
        mill(w, k, lat, e, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3])
    people(w)
    crystals(w)
    stack(w)
    heaps(w)
    carts(w)
    water(w)
    land.first(w, "sail", "mill", "raker", "crystal", "cart", "belt", "sluice", "mound", "stack", "wall", "pan")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def spot(lat, e, h, lat2, e2, h2, fov=84):
    return look(P(lat, e, h)[0], P(lat2, e2, h2)[0], fov, P(lat, e)[1])


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "rows": spot(0.24, 0.95, 95, 0.38, 1.45, 60),
    "mill": spot(-0.98, 2.05, 190, -0.72, 2.45, 130),
    "crystals": spot(0.60, 2.35, 190, 0.98, 2.85, 40),
    "train": spot(-0.20, 1.30, 120, 0.02, 1.95, 30),
    "stack": spot(0.86, 5.3, 330, 1.50, 5.3, 60),
}
PARTS = {"nucleus": "Druse", "membrane": "Flamingos", "cytoplasm": ("Salt", "streams"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPen", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 6), ("Crane", "Time", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4))]
HIVES = []
