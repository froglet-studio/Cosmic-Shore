"""Do not look down. Do not look up either, somebody is standing on your head.
"""
import math

import numpy as np

import land
import world as W

KEY = "castells"
SEED = 2081
NAME = "The Smallest One Goes Last"
DESCRIPTION = "Six towers stand in the square and they are made of people. Everybody holds up the ones above, and round the bottom the rest of the town leans in with their arms out, in case. The smallest climbs all the way to the top and puts one hand up, and then it counts. One tower has begun to wobble, and one is already coming down into all those arms. Fly up a tower by its four faces."
ORIGIN = {
    "maker": "a whole town, on a Sunday, barefoot",
    "today": "what is tall here grew that way",
    "needs": "something tall that is only held up by everybody agreeing",
}
G0 = 456.0
H = W.frame([0.30, 0.86, 0.42], [0.92, -0.36, 0.05])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.06, 0.05), (0.05, 1, 0.06), (0.06, 0.05, 1), (-1, 0.05, 0.06), (0.06, -1, 0.05), (0.05, 0.06, -1))]
STEP = 124.0                                                      # from one pair of shoulders to the next
#        how many stand on each floor
TOWERS = ((4, 4, 4, 2, 1), (3, 3, 3, 2, 1), (4, 4, 3, 2, 1), (4, 4, 4), (3, 3, 2, 1), (2, 2, 2, 2, 1))


def person(w, base, u, f, tall, shirt, sash, arms, legs=0.10, part="tower", cap=None):
    """arms: (forward, outward) angles from hanging down, for both of them."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.part = part
    w.plate(P(0, 0, 67), f, u, (25 * q, 13 * q, 24 * q), shirt)
    w.plate(P(0, 0, 49), f, u, ((36 if part == "tower" else 22) * q, 14 * q, 11 * q), sash)
    w.plate(P(0, 1.5, 90), f, u, (14 * q, 14 * q, 16 * q), W.BLUE)
    if cap is not None:
        w.plate(P(0, 0, 101), u, f, (16 * q, 6 * q, 16 * q), cap)
    for z in (-1, 1):
        v = W.unit(-u * math.cos(legs) + s * z * math.sin(legs))
        w.plate(P(z * (13.5 if part == "tower" else 6), 0, 42) + v * 21 * q, f, v, (10 * q, 10 * q, 40 * q), W.BLUE)
        a, b = arms if not isinstance(arms[0], tuple) else arms[0 if z > 0 else 1]
        v = W.unit(-u * math.cos(a) + f * math.sin(a) * math.cos(b) + s * z * math.sin(b) * max(0.4, math.sin(a)))
        w.plate(P(z * 17, 0, 75) + v * 19 * q, W.unit(np.cross(v, s) if abs(v @ s) < 0.9 else u), v, (8 * q, 8 * q, 36 * q), shirt)


def towers(w):
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        O = lambda e: a * math.cos(e) + b * math.sin(e)
        floors = TOWERS[k]
        wobble = lambda h: (O(1.0 + k) * (26 * math.sin(h * 1.4) + 9 * h) if k == 2 else O(1) * 0)
        for h, n in enumerate(floors):
            r = {4: 66, 3: 57, 2: 36, 1: 0}[n]
            r = r - 3 * h if n > 2 else r
            twist = 0.35 * k + (0.0 if n > 2 else 0.6)
            for i in range(n):
                o = O(math.tau * i / n + twist)
                c = d * (G0 + STEP * h) + o * r + wobble(h)
                top = n == 1
                if top:
                    person(w, c, d, o, 112, C, B, ((3.05, 0.0), (0.5, 0.3)), 0.30, "top", A)     # and one hand up
                else:
                    person(w, c, d, -o, 146, A, B, (1.45, 0.60 if n > 2 else 0.1), 0.0)
        if k == 3:                                               # coming down, all of it, quite slowly
            for i in range(7):
                e = 2.4 * i
                o = O(e)
                c = d * (G0 + 390 + 75 * (i % 4)) + o * (130 + 22 * i)
                up = W.unit(d * math.cos(0.5 + 0.33 * i) + O(e + 1.0) * math.sin(0.5 + 0.33 * i))
                f = W.unit(np.cross(up, o))
                person(w, c, up, f, 138, A, B, (2.3, 0.8), 0.45, "falling")
        for ring, (r, n) in enumerate(((142, 10), (226, 17))):
            for i in range(n):                                   # the rest of the town, leaning in
                o = O(math.tau * (i + 0.5 * (ring % 2)) / n + 0.2)
                p = d * G0 + o * r
                g = W.unit(p)
                lean = W.unit(g - o * 0.30)
                f = W.unit(-o - lean * (-o @ lean))
                person(w, g * G0, lean, f, 128, A if i % 3 else C, B, (2.05, 0.12), 0.12, "crowd")


def banners(w):
    """Hung from nothing in particular, in between."""
    n = 0
    for x in range(6):
        for y in range(x + 1, 6):
            if SPOTS[x] @ SPOTS[y] < -0.5:
                continue
            m = W.unit(SPOTS[x] + SPOTS[y])
            v = W.unit(SPOTS[y] - SPOTS[x])
            v = W.unit(v - m * (v @ m))
            s = np.cross(m, v)
            A = W.TEAMS[n % 3]
            w.part = "banner"
            for z in (-1, 1):
                for j in range(6):
                    w.plate(m * (G0 + 20 + 40 * j) + s * z * 62, s, m, (9, 9, 38), W.BLUE)
            for j in range(4):
                for i in range(5):
                    w.plate(m * (G0 + 234 - 29 * j + 4 * math.sin(1.4 * i)) + s * (i - 2) * 23 + v * 6 * math.sin(1.3 * i + j), W.unit(v + s * 0.25 * math.cos(1.3 * i + j)), s, (27, 5, 21.5), A if i % 2 == 0 else (W.TEAMS[(n + 1) % 3] if j % 2 else W.BLUE))
            w.part = "band"                                      # three who play until it is over
            for i in (-1, 0, 1):
                g = W.unit(m * G0 + s * i * 40 + v * 55)
                f = W.unit(v - g * (v @ g))
                person(w, g * G0, g, f, 88, W.TEAMS[(n + 1) % 3], A, (1.35, 0.0), 0.15, "band", A)
                c = g * (G0 + 70) + f * 42
                w.plate(c, np.cross(g, f), W.unit(f - g * 0.45), (6, 6, 52), W.TEAMS[2])
                w.plate(c + W.unit(f - g * 0.45) * 31, W.unit(f - g * 0.45), g, (17, 12, 17), W.TEAMS[2])
            n += 1


def square(w):
    """Stone, laid in fans, as squares are."""
    w.part = "stone"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 46))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            q = math.acos(max(-1, min(1, max(float(d @ s) for s in SPOTS))))
            hue = W.TEAMS[int(q * 9) // 2 % 3] if q > 0.62 and int(q * 9) % 2 else W.BLUE
            w.plate(d * (G0 - 8), d, g, (math.pi * G0 / m * 0.92, 8, math.tau * r / n * 0.92), hue)
            if q > 0.55 and (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 2), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    towers(w)
    banners(w)
    square(w)
    land.first(w, "top", "falling", "tower", "band", "crowd", "banner", "stone")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def tower(k, away, turn, h, th=250, fov=88):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(turn) + b * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "tower": tower(0, 390, 0.6, 330, 290),
    "wobble": tower(2, 390, 2.3, 260, 290),
    "fallen": tower(3, 420, 1.2, 330, 330),
    "crowd": tower(1, 330, 1.8, 330, 90),
    "top": tower(1, 230, 0.4, 600, 520),
}
PARTS = {"nucleus": "Armillary", "membrane": "Lampions", "cytoplasm": ("Petal", "streams"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5), ("Silkmoth", "Space", 4))]
HIVES = []
