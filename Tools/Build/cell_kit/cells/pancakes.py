"""The first one never counts.
"""
import math

import numpy as np

import land
import world as W

KEY = "pancakes"
SEED = 2273
NAME = "The First One Never Counts"
DESCRIPTION = "Twelve cooks stand round the core with twelve frying pans, and every pancake is tossed out of one pan and over to the next, turning as it goes, so that they pass all the way round and come back. You can follow a pancake through every stage of its flight, pale side, brown side, pale side. One of them went too high. It is on the ceiling, and it is starting to peel off. Fly under the arches, and look out below."
ORIGIN = {
    "maker": "twelve cooks, a jug of batter, and too much confidence",
    "today": "things are thrown here in earnest, and nobody has tried to catch one in a pan",
    "needs": "a hot core and a good wrist",
}
G0 = 456.0
H = W.frame([0.52, 0.80, 0.30], [0.80, -0.58, 0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS                                                # pans, cooks, batter
PAN = 118.0
CAKE = 98.0


def ring():
    """The twelve corners of an icosahedron, in an order that only ever steps to a neighbour."""
    g = (1 + math.sqrt(5)) / 2
    v = [W.unit(H @ np.array(q, float)) for p in (-1, 1) for r in (-g, g) for q in ((0, p, r), (p, r, 0), (r, 0, p))]
    near = [[j for j in range(12) if j != i and v[i] @ v[j] > 0.4] for i in range(12)]

    def walk(path):
        if len(path) == 12:
            return path if path[0] in near[path[-1]] else None
        for j in near[path[-1]]:
            if j not in path:
                got = walk(path + [j])
                if got:
                    return got
        return None
    return [v[i] for i in walk([0])]


PANS = ring()


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def disc(w, c, n, r, thick, hue, edge):
    """A round thing in strips, done on one side and not on the other."""
    s, f = W.tangent_pair(n)
    m = 7
    for i in range(m):
        x = (i - (m - 1) / 2) * 2 * r / m
        long = 2 * math.sqrt(r * r - x * x)
        if hue is edge:
            w.plate(c + s * x, n, f, (2 * r / m * 0.95, thick, long), hue)
            continue
        for z, h in ((1, hue), (-1, edge)):
            w.plate(c + s * x + n * z * thick * 0.5, n, f, (2 * r / m * 0.95, thick * 0.9, long), h)


def arc(k, t):
    """(place, which way it is facing) of the pancake that left pan k, t of the way over"""
    a, b = PANS[k], PANS[(k + 1) % 12]
    d = W.unit(a * math.sin((1 - t) * 1.107) + b * math.sin(t * 1.107))
    axle = W.unit(np.cross(a, b))
    h = 520 + 4 * t * (1 - t) * 440
    return d * h, turn(d, axle, math.pi * 3 * t), d


def flight(w):
    w.part = "cake"
    for k in range(12):
        for i in range(7):
            t = 0.13 + 0.74 * i / 6
            c, n, d = arc(k, t)
            disc(w, c, n, CAKE, 11, C, W.BLUE)


def pans(w):
    for k in range(12):
        u = PANS[k]
        to = PANS[(k + 1) % 12]
        f = W.unit(to - u * (to @ u))
        out = W.unit(turn(f, u, 2.2))
        s = np.cross(u, out)
        c = u * 494
        w.part = "pan"
        disc(w, c, u, PAN, 9, A, A)
        m = 18
        for i in range(m):
            t = math.tau * (i + 0.5) / m
            g = s * math.cos(t) + out * math.sin(t)
            w.plate(c + g * (PAN + 9) + u * 14, W.unit(g - u * 0.45), np.cross(u, g), (34, 8, math.tau * PAN / m * 1.0), A)
        for i in range(4):
            w.plate(c + out * (PAN + 34 + 40 * i) + u * (22 + 7 * i), u, W.unit(out + u * 0.17), (24, 14, 38), W.BLUE if i < 1 else A)
        w.part = "flame"                                         # one good burner under each
        for i in range(20):
            t = math.tau * (i + 0.5) / 20
            g = s * math.cos(t) + out * math.sin(t)
            h = 26 if i % 2 else 18
            w.plate(u * (458 + h / 2) + g * 80, g, W.unit(u + g * 0.3), (12, 6, h), C if i % 2 else B)
        w.part = "cook"
        d = W.unit(c + out * (PAN + 190) - u * 20)
        person(w, d * (G0 - 2), d, u * 800 - d * 456, B, W.BLUE, (1.35, 1.35), 1.6)
        p = d * (G0 - 2 + 101 * 1.6)                             # a proper hat
        for j in range(3):
            for i in range(6):
                t = math.tau * (i + 0.5 * (j % 2)) / 6
                e1, e2 = W.tangent_pair(d)
                g = e1 * math.cos(t) + e2 * math.sin(t)
                w.plate(p + d * (10 + 19 * j) + g * (20 + 5 * j), g, d, (24 + 4 * j, 6, 18), W.BLUE if j < 2 else B)
        w.part = "side"                                          # lemon and sugar and the jug
        q = W.unit(c - out * 210 + s * 40)
        e1, e2 = W.tangent_pair(q)
        for j in range(5):
            r = 30 - 3.5 * abs(j - 1.6)
            for i in range(8):
                t = math.tau * (i + 0.5 * (j % 2)) / 8
                g = e1 * math.cos(t) + e2 * math.sin(t)
                w.plate(q * (G0 + 10 + 22 * j) + g * r, g, q, (math.tau * r / 8 * 0.93, 7, 20), B if j != 2 else W.BLUE)


def ceiling(w):
    """It has been up there since the second one."""
    w.part = "stuck"
    u = W.unit(PANS[2] + PANS[3] + PANS[8] * 0.2)
    s, f = W.tangent_pair(u)
    r = 168
    for q, (m, a, b) in enumerate(((1, 0, 0), (6, 0.18, 0.44), (12, 0.46, 0.70), (18, 0.72, 0.98))):
        for i in range(m):
            t = math.tau * (i + 0.5) / m
            g = s * math.cos(t) + f * math.sin(t)
            mid = (a + b) / 2 * r
            x = mid * math.cos(t)
            peel = 150 * max(0, (x - 20) / r) ** 2               # one side has let go
            slope = 300 * max(0, (x - 20) / r) / r
            c = u * (1086 - peel) + g * mid
            w.plate(c, W.unit(-u - s * slope), W.unit(np.cross(u, g) - u * slope * (np.cross(u, g) @ s)), ((b - a) * r * 0.94 if q else 56, 12, math.tau * mid / m * 0.92 if q else 56), C if q % 2 else W.BLUE)
    for i in range(5):                                           # drips
        w.plate(u * (1040 - 66 * i) + s * 150 + f * (18 * (i % 2)), f, u, (13 - i, 13 - i, 34 - 3 * i), C)
    d = W.unit(u * 456 + s * 130)                                # and somebody underneath, with a broom
    person(w, d * (G0 - 2), d, u * 700 - d * 456, A, C, (2.9, 2.9), 1.9)
    top = d * (G0 + 180) + s * 40
    for i in range(6):
        w.plate(top + u * 50 * (i + 0.5), s, u, (11, 11, 47), W.BLUE)
    for x in (-2, -1, 0, 1, 2):
        w.plate(top + u * 332 + f * x * 14, s, W.unit(u + f * x * 0.13), (13, 20, 56), A)


def hob(w):
    w.part = "hob"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 62))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            a = math.acos(min(1, max(float(d @ v) for v in PANS)))
            w.plate(d * (G0 - 12), d, t, (math.pi * G0 / m * 0.93, 8, math.tau * r / n * 0.93), B if 0.27 < a < 0.44 else W.BLUE)
            if a > 0.36 and (3 * i + 5 * j) % 5 == 0:
                w.sow(d * (G0 - 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    ceiling(w)
    pans(w)
    flight(w)
    hob(w)
    land.first(w, "stuck", "pan", "cook", "cake", "flame", "side", "hob")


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



def over(k, t, side, h):
    a, b = PANS[k], PANS[(k + 1) % 12]
    c, n, d = arc(k, t)
    return d * h + W.unit(np.cross(a, b)) * side


UP = W.unit(PANS[2] + PANS[3] + PANS[8] * 0.2)
SHOTS = {
    "whole": look(Y * 900 + X * 640, Y * 0.0, 94, Z),
    "arch": look(over(0, 0.5, 520, 900), over(0, 0.5, 0, 720), 90, arc(0, 0.5)[2]),
    "along": look(over(4, -0.05, 70, 800), over(4, 0.75, 0, 800), 92, arc(4, 0.3)[2]),
    "cook": look(over(7, 0.20, 330, 700), PANS[7] * 560, 84, PANS[7]),
    "ceiling": look(UP * 660 + W.tangent_pair(UP)[1] * 420 + W.tangent_pair(UP)[0] * 200, UP * 900 + W.tangent_pair(UP)[0] * 60, 86, UP),
    "under": look(over(9, 0.5, 200, 620), over(9, 0.8, 0, 860), 96, arc(9, 0.5)[2]),
}
PARTS = {"nucleus": "Basalt", "membrane": "Makeawish", "cytoplasm": ("Spoon", "streams"), "sky": "Tiles"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 6), ("Beetle", "Mass", 3), ("Silkmoth", "Time", 4))]
HIVES = []
