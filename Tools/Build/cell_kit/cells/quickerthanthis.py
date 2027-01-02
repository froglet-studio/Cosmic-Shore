"""A falling stone, four seconds after it stopped falling.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "quickerthanthis"
SEED = 3203
NAME = "It Took Less Time Than Reading This"
DESCRIPTION = "Something the size of a football ground has just stopped very suddenly. The ground did what water does when you drop a pebble in it. It went down in the middle and up all round, and then the middle came up again, and it is still up, because by then the ground had remembered that it was ground. The layers have been peeled back at the edge like the lid of a tin, so the oldest is on the top. What was in the hole is on its way out, in a great cone that is wider every moment, with a gap on the side that the stone came in from. Fly up inside it, between the sheets. The one who said that it would miss is standing just over there."
ORIGIN = {
    "maker": "one stone from a very long way off, coming in low",
    "today": "flat beds turned right over at the rim",
    "needs": "ground that runs like water and then thinks better of it",
}
G0 = 456.0
LAND = 610.0                      # how high the plain stands
H = W.frame([0.10, 0.20, 0.97], [-0.10, 0.97, -0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

UP = W.unit(Y + X * 0.16 + Z * 0.22)
E, N = W.tangent_pair(UP)
FROM = 2.2                        # the side the stone came in on


def at(a, q, r):
    """a from the middle of the hole, q round it."""
    return ((E * math.cos(q) + N * math.sin(q)) * math.sin(a) + UP * math.cos(a)) * r


PROFILE = ((0.00, 640), (0.07, 622), (0.14, 560), (0.21, 497), (0.29, 478), (0.38, 480), (0.47, 502), (0.56, 545), (0.64, 602), (0.71, 662), (0.77, 700),
           (0.83, 690), (0.91, 655), (1.01, 630), (1.13, 616), (1.27, 611))


def floor_(a):
    return float(np.interp(a, [p[0] for p in PROFILE], [p[1] for p in PROFILE]))


def course(w, a, a2, n, hue, thick=13, lift=0.0, wob=0.0, turn=0.0):
    r, r2 = floor_(a), floor_(a2)
    for j in range(n):
        q = math.tau * (j + 0.5) / n + turn
        d = wob * math.sin(5 * q) + 0.6 * wob * math.sin(11 * q + 1)
        p, p2 = at(a, q, r + d), at(a2, q, r2 + d)
        x = at((a + a2) / 2, q + 0.01, 1) - at((a + a2) / 2, q, 1)
        u = np.cross(p2 - p, x)
        c = (p + p2) / 2
        u = W.unit(u if u @ c > 0 else -u)
        w.plate(c + u * lift, u, p2 - p, (math.tau * math.sin((a + a2) / 2) * (r + r2) / 2 / n * 0.96, thick, np.linalg.norm(p2 - p) * 0.96), hue(j, n))


def bowl(w):
    w.part = "bowl"
    shelves = np.linspace(0.05, 0.77, 17)
    bands = (B, W.BLUE, B, W.BLUE, W.BLUE, C, W.BLUE, W.BLUE, B, W.BLUE, A, A, W.BLUE, C, C, W.BLUE)
    for i in range(16):
        a, a2 = shelves[i], shelves[i + 1]
        n = max(7, round(math.tau * math.sin((a + a2) / 2) * floor_(a) / 52))
        course(w, a, a2, n, lambda j, n, i=i: bands[i], 14, 0, 6)
    w.part = "peak"                                               # the middle, which came up again and stayed
    for g in range(6):
        n = max(4, 13 - 2 * g)
        for j in range(n):
            q = math.tau * (j + 0.5 * (g % 2)) / n
            o = E * math.cos(q) + N * math.sin(q)
            r = 62 - 9.5 * g + 6 * math.sin(3 * q + g)
            w.plate(UP * (640 + 27 * g) + o * r, o + UP * 0.5, UP - o * 0.5, (math.tau * r / n * 0.95, 15, 30), (B, C, W.BLUE)[g % 3])


def flaps(w):
    """The beds laid back over themselves, upside down, one petal at a time."""
    w.part = "flap"
    m = 23
    for k in range(m):
        q = math.tau * k / m + 0.05 * math.sin(3 * k)
        if abs((q - FROM + math.pi) % math.tau - math.pi) < 0.33:
            continue
        for g, hue in enumerate((C, A, B)):
            tall = 96 - 17 * g + 22 * math.sin(2.7 * k + g)
            p = at(0.775 + 0.014 * g, q, floor_(0.77) + 6 + 13 * g)
            o = W.unit(at(0.79, q, 1) - at(0.76, q, 1))
            u = W.unit(p)
            x = np.cross(u, o)
            for s in range(4):                                    # curling outward as it goes
                th = 0.25 + (0.55 + 0.07 * g) * s
                v = u * math.cos(th) + o * math.sin(th)
                w.plate(p + v * tall * 0.17, np.cross(x, v), v, (math.tau * math.sin(0.78) * 700 / m * (0.90 - 0.13 * s), 9, tall * 0.33), hue)
                p = p + v * tall * 0.34


def cone(w):
    """What was in the hole, going up: sheets of it, thin at the top, with a gap where the stone came in."""
    for g in range(3):
        n = (34, 38, 30)[g]
        for j in range(n):
            q = math.tau * (j + 0.5 * (g % 2)) / n
            gap = abs((q - FROM + math.pi) % math.tau - math.pi)
            if gap < 0.62 - 0.1 * g:
                continue
            lean = 0.62 + 0.16 * g + 0.05 * math.sin(4 * q)
            o0 = E * math.cos(q) + N * math.sin(q)
            p = UP * (560 - 40 * g) + o0 * (205 + 112 * g)
            v = W.unit(UP * math.cos(lean) + o0 * math.sin(lean))
            x = np.cross(UP, o0)
            tall = 1 + 0.22 * math.sin(3 * j + g) * math.sin(1.7 * j)
            for s in range(10):
                size = 44 * tall * (1.0 - 0.055 * s)
                p2 = p + v * size
                r = np.linalg.norm(p2)
                if r > 1085:
                    break
                w.part = "sheet"
                wide = math.tau * np.linalg.norm(p - UP * (p @ UP)) / n * (0.86 - 0.055 * s)
                if s > 5 and (j + s) % 2:
                    w.part = "lump"
                    w.plate(p + v * size * 0.5, np.cross(x, v) + x * math.sin(j), v + x * math.cos(2 * j), (17, 15, 23), (B, C, A)[g])
                else:
                    w.plate((p + p2) / 2, np.cross(x, v), v, (wide, 10, size * 0.95), W.BLUE if (j + s) % 5 == 0 else (B, C, A)[g])
                p = p2
                v = W.unit(v - UP * 0.028)


def rays(w):
    """Long splashes of it across the plain, and each stone that fell at the end of one."""
    m = 15
    for k in range(m):
        q = math.tau * k / m + 0.08 * math.sin(4 * k)
        if abs((q - FROM + math.pi) % math.tau - math.pi) < 0.42:
            continue
        far = 1.7 + 0.75 * ((k * 0.618) % 1)
        a = 0.98
        i = 0
        w.part = "ray"
        while a < far:
            wide = 52 * (1 - 0.6 * (a - 0.98) / (far - 0.98))
            p = at(a, q + 0.02 * math.sin(6 * a), LAND + (24 if a > 1.2 else 40))
            v = at(a + 0.01, q, 1) - at(a, q, 1)
            w.plate(p, p, v, (wide, 9, 50), (C, B, A)[k % 3])
            a += 0.088
            i += 1
        w.part = "lump"
        c = at(far + 0.03, q, LAND + 26)
        for e in W.fibonacci(12):
            e = np.asarray(e, float)
            w.plate(c + e * 24, e, W.tangent_pair(e)[0], (22, 10, 22), (C, B, A)[k % 3])


def plain(w):
    w.part = "plain"
    for i in range(20):
        a = 0.80 + 0.108 * i
        if a > 2.92:
            break
        r = max(LAND, floor_(a)) if a < 1.27 else LAND
        n = max(6, round(math.tau * math.sin(a + 0.054) * LAND / 76))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            if a > 1.25 and (i * 7 + j * 5) % 9 == 0:
                e = at(a, q, 1)
                w.sow(e * (LAND + 4), e, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
                continue
            p, p2 = at(a, q, max(LAND, floor_(a))), at(a + 0.108, q, max(LAND, floor_(a + 0.108)))
            x = at(a, q + 0.01, 1) - at(a, q, 1)
            u = np.cross(p2 - p, x)
            u = u if u @ p > 0 else -u
            w.plate((p + p2) / 2, u, p2 - p, (math.tau * math.sin(a + 0.054) * LAND / n * 0.95, 12, np.linalg.norm(p2 - p) * 0.95), W.BLUE if (i * 3 + j) % 11 else A)


def cast(w):
    w.part = "people"
    for k in range(8):
        q = FROM + (k - 3.5) * 0.13
        a = 1.30 + 0.07 * (k % 3)
        d = at(a, q, 1)
        f = UP - d * (UP @ d)
        person(w, d * (LAND + 8), d, f if k != 4 else -f, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.7, 2.7), (2.2, 0.3), (0.3, 0.3))[k % 3], 1.25)
    d = at(1.42, FROM + 0.55, 1)                                  # the telescope that it was seen in
    s, f = W.tangent_pair(d)
    v = W.unit(at(0.9, FROM, 1080) - d * LAND)
    w.part = "scope"
    for j in range(3):
        q = math.tau * j / 3
        o = s * math.cos(q) + f * math.sin(q)
        w.plate(d * (LAND + 34) + o * 20, np.cross(o, d), d - o * 0.6, (7, 7, 66), W.BLUE)
    for g in range(5):
        for j in range(7):
            q = math.tau * j / 7
            x, y = W.tangent_pair(v)
            o = x * math.cos(q) + y * math.sin(q)
            w.plate(d * (LAND + 78) + v * (g - 2) * 25 + o * (13 + 1.5 * g), o, v, (13 + g, 6, 23), C if g % 2 == 0 else B)
    w.part = "trail"                                              # the way it came
    for g in range(16):
        p = at(0.12 + 0.040 * g, FROM, 690 + 26 * g)
        v = W.unit(at(0.16 + 0.04 * g, FROM, 716 + 26 * g) - p)
        x = np.cross(v, UP)
        for z in (-1, 1):
            w.plate(p + W.unit(x) * z * (9 + 2.6 * g), np.cross(x, v), v, (11 + 1.5 * g, 7, 40), A if (g + (z > 0)) % 3 else W.BLUE)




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
    ball(w, 32, 10, lambda lat, q: (W.BLUE, 0))


def build(w):
    cast(w)
    flaps(w)
    cone(w)
    bowl(w)
    rays(w)
    plain(w)
    core(w)
    land.first(w, "people", "scope", "peak", "flap", "sheet", "lump", "trail", "bowl", "ray", "plain", "core")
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
    "whole": look(at(1.0, FROM - 0.5, 1130), UP * 620, 108, UP),
    "in": look(at(0.62, FROM, 960), UP * 600 - at(1.57, FROM, 90), 104, UP),
    "bowl": look(at(0.42, FROM + 1.9, 590), at(0.16, FROM + 4.2, 640), 108, UP),
    "sheets": look(at(0.50, FROM + 2.4, 820), at(0.62, FROM + 3.5, 900), 106, UP),
    "rim": look(at(1.16, FROM + 1.2, 760), at(0.72, FROM + 1.7, 730), 102, UP),
    "witness": look(at(1.62, FROM + 0.12, 730), at(0.92, FROM, 760), 96, at(1.5, FROM, 1)),
}
PARTS = {"nucleus": "Balloons", "membrane": "Nextplease", "cytoplasm": ("Fairground", "clumps"), "sky": "Apointtomake"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.8},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Pachycephalosaurus", "Space", 2), ("Rupicola", "Charge", 4), ("Tyrannosaurus", "Mass", 2), ("Protoceratops", "Space", 2))]
HIVES = []
