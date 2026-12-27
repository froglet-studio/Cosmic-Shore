"""He never left the library, and he measured the world.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allhehadwasastick"
SEED = 2799
NAME = "All He Had Was a Stick"
DESCRIPTION = "There is a well in the south where on one day of the year, at twelve o'clock, the sun goes all the way down and shines on the bottom. Somebody told him that. He was in the north, in a library, and on the same day at the same time he went out into the yard with a stick, and it had a shadow. It was not much of one. But if the sun is a long way off, then it is the same sun, and it comes in just as straight, so it is not the light that is leaning. It is the stick. And that is only right if the ground is bent. He measured how much. It was one part in fifty. So he sent out a man who was good at walking the same length of step every time, and he walked to the well, and counted. Then he timesed it by fifty. That is how big it is. He was very nearly right."
SUBJECT = "Eratosthenes measuring the size of the Earth with a stick's shadow and a well, Syene and Alexandria at noon on midsummer day, circumference of the Earth."
ORIGIN = {
    "maker": "a librarian, and something that somebody said about a well",
    "today": "twelve o'clock on the longest day",
    "needs": "a man who takes the same length of step every time",
}
LAND, SUN, SHADE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
R = 700.0
LIGHT = np.array([0.0, -1.0, 0.0])              # it all comes in the same way
WELL, YARD = 0.0, -0.62                         # how far round the two of them are


def at(g, z=0.0, r=R):
    """g round from the well, z across."""
    d = W.unit(np.array([math.sin(g), math.cos(g), z / R]))
    return d * r, d


def ground(w):
    """The world, cut through, so that you can see where down is."""
    for i, d in enumerate(W.fibonacci(1900)):
        g = math.atan2(d[0], d[1])
        if d[2] < -0.36:
            continue
        if math.hypot(g - WELL, d[2] / 1.0) < 0.105:
            continue
        sea = d[1] * 0.9 + 0.5 * math.sin(3.2 * d[0] + 1.4 * d[2]) + 0.35 * math.sin(5 * d[2]) < -0.28 or (d[0] < -0.70 and d[1] > -0.2)
        w.part = "ground"
        w.plate(d * (R - 16 * sea), d, W.tangent_pair(d)[0], (54, 4.4, 54), W.BLUE if sea or i % 6 == 0 else LAND)
    for k in range(96):                                                      # the cut edge, and layers in it
        g = math.tau * k / 96
        for m, r in enumerate((665, 622, 579, 536, 493)):
            d = np.array([math.sin(g), math.cos(g), 0]) * math.sqrt(1 - 0.36 ** 2) + np.array([0, 0, -0.36])
            p = W.unit(d) * r
            if abs(g) < 0.10 or abs(g - math.tau) < 0.10:
                continue
            w.part = "cut"
            w.plate(p, [0, 0, -1], np.cross([0, 0, 1.0], d), (38, 6, r * math.tau / 96 * 0.92), (LAND, W.BLUE, W.BLUE, LAND, W.BLUE)[m])


def beam(w, x, z, low, dom, wide=20):
    y = 1120.0
    while y > low + 24:
        p = np.array([x, y - 24, z])
        if fits(p, 455, 1168):
            w.part = "beam"
            w.plate(p, [0, 0, -1], UP, (wide, wide * 0.6, 42), dom)
        y -= 49


def well(w):
    """The well. On one day of the year you can see your face in the bottom."""
    c, d = at(WELL, -170)
    d = UP
    base = np.array([0.0, R, -170.0])
    for m in range(9):
        n = 16
        for k in range(n):
            f = math.tau * (k + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = base + o * 76 + UP * (44 - 27 * m)
            if m > 1 and o[2] < -0.45:
                continue
            if fits(p, 455, 1165):
                w.part = "well"
                w.plate(p, o, UP, (28, 15, 25), W.BLUE if m % 3 else LAND)
    for q in W.fibonacci(1):
        pass
    for m in range(3):
        for k in range(5 + 5 * m):
            f = math.tau * k / (5 + 5 * m)
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "bottom"
            w.plate(base + o * 24 * m * 1.0 - UP * 196, UP, np.cross(UP, o), (22, 12, max(12, math.tau * 24 * m / (5 + 5 * m) - 3)), SUN)
    for e in (-1, 1):                                                        # its windlass
        for m in range(5):
            w.part = "well"
            w.plate(base + np.array([96.0 * e, 34 + 36 * m, 0]), [e, 0, 0], UP, (18, 16, 34), LAND)
    for m in range(-3, 4):
        w.part = "well"
        w.plate(base + np.array([27.0 * m, 206, 0]), UP, [1, 0, 0], (19, 19, 25), W.BLUE)


def yard(w):
    """The yard, and the stick, and the bit of shadow."""
    c, d = at(YARD, -170)
    a = W.unit(np.cross(d, [0, 0, 1.0]))
    a = a if a[0] < 0 else -a
    z = np.array([0, 0, 1.0])
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.part = "yard"
            w.plate(c + d * 18 + a * 50 * i + z * 50 * j, d, a, (47, 14, 47), W.BLUE if (i + j) % 2 else LAND)
    tall = 270
    for m in range(9):
        w.part = "stick"
        w.plate(c + d * (42 + 30 * m), z, d, (34, 34, 28), SHADE)
    long = tall * math.tan(abs(YARD)) * 0.88
    for m in range(6):
        w.part = "shadow"
        w.plate(c + d * 31 + a * (18 + long * (m + 0.5) / 6), d, a, (38, 14, long / 6 - 2), SHADE)
    h = c + a * 150 * 0.4 + z * -118 + d * 20                                # him, with his book under his arm
    man(w, h, d, -a, SHADE, book=True)
    for i, j in ((-3.4, 1.8), (-3.4, 0.2), (3.4, 1.8)):                       # the library
        for m in range(7):
            for k in range(6):
                f = math.tau * k / 6
                o = a * math.cos(f) + z * math.sin(f)
                p = c + a * 58 * i + z * 62 * j + d * (36 + 32 * m) + o * (26 if m in (0, 6) else 19)
                if fits(p, 455, 1165):
                    w.part = "library"
                    w.plate(p, o, d, (21, 10, 30), SHADE if m % 6 else W.BLUE)


def man(w, c, u, f, dom, book=False, step=1):
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + f * x + u * y + s * z
    w.part = "man"
    T.limb(w, [h(0, 66), h(2, 100), h(0, 140)], 26, dom, 19)
    for q in W.fibonacci(18):
        w.plate(h(4, 178) + q * 26, q, W.tangent_pair(q)[0], (19, 10, 19), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        T.limb(w, [h(0, 58, 9 * e), h(20 * e * step + 8, 30, 10 * e), h(34 * e * step, 3, 10 * e)], 11, W.BLUE, 17)
        T.limb(w, [h(0, 130, 27 * e), h(-10 * e * step, 96, 38 * e), h(18, 82, 40 * e)], 9, dom, 17)
    if book:
        w.plate(h(24, 88, 42), s, f, (40, 15, 30), SUN)


def walk(w):
    """The one who was good at walking, and every step of it."""
    for k in range(16):
        g = YARD + 0.10 + (WELL - YARD - 0.24) * k / 15
        for lane in (0,):
            c, d = at(g, -215 + 13 * (1 if k % 2 else -1))
            f = W.unit(np.array([math.cos(g), -math.sin(g), 0]))
            w.part = "step"
            w.plate(c + d * 21, d, f, (15, 14, 17), SHADE)
    c, d = at(YARD * 0.40, -215)
    man(w, c + d * 26, d, W.unit(np.array([math.cos(YARD * 0.4), -math.sin(YARD * 0.4), 0])), SHADE)
    c, d = at(YARD * 0.62, -150)                                             # the camel, who has been counting as well
    f = W.unit(np.array([math.cos(YARD * 0.62), -math.sin(YARD * 0.62), 0]))
    s = np.cross(d, f)
    h = lambda x, y, z=0.0: c + d * 20 + f * x + d * y + s * z
    w.part = "camel"
    T.limb(w, [h(-58, 86), h(0, 92), h(52, 88)], 30, LAND, 20)
    for q in W.fibonacci(16):
        if q @ d > -0.1:
            w.plate(h(-6, 118) + q * 27, q, W.tangent_pair(q)[0], (20, 10, 20), LAND)
    T.limb(w, [h(66, 92), h(96, 84), h(104, 130), h(104, 158)], 13, LAND, 17)
    T.limb(w, [h(108, 164), h(142, 156)], 13, W.BLUE, 16)
    for x in (-46, 44):
        for e in (-1, 1):
            T.limb(w, [h(x, 62, 15 * e), h(x + 7 * e, 32, 16 * e), h(x + 10 * e, 4, 16 * e)], 8, LAND, 17)


def plumb(w):
    """Down, from each of them. They meet, and it is the same angle."""
    for g, dom in ((WELL, SUN), (YARD, SHADE)):
        for k in range(5):
            p, d = at(g, 0, 640 - 42 * k)
            p = p + np.array([0, 0, -300.0])
            if fits(p, 455, 1165):
                w.part = "plumb"
                w.plate(p, [0, 0, -1], d, (17, 13, 38), dom)
    for r in (520, 560):                                                     # the angle, which is the whole thing
        for k in range(9):
            g = YARD + 0.05 + (WELL - YARD - 0.10) * (k + 0.5) / 9
            p, d = at(g, 0, r)
            p = p + np.array([0, 0, -300.0])
            w.part = "angle"
            w.plate(p, [0, 0, -1], np.cross([0, 0, 1.0], d), (19, 16, 27), SHADE if r == 520 else SUN)


def build(w):
    well(w)
    yard(w)
    walk(w)
    plumb(w)
    for i, x in enumerate(np.linspace(-820, 820, 15)):
        for z in (-170.0, 160.0, 470.0):
            if z > 0 and i % 2:
                continue
            r2 = R * R - x * x - z * z * (z > 0)
            low = math.sqrt(r2) + 60 if r2 > 0 else -200
            if z < 0 and abs(x) < 30:
                low = R - 170
            if math.hypot(x, z) < 1080:
                beam(w, x, z, low, SUN, 25 if z < 0 else 16)
    ground(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bottom", "stick", "shadow", "angle", "step", "man", "camel", "well", "yard", "library", "beam", "plumb", "cut", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 260, -1166], [-60, 140, 0], 112),
    "stick": eye([-560, 760, -680], [-420, 660, -160], 92),
    "well": eye([160, 1000, -560], [0, 700, -160], 92),
    "world": eye([-820, 420, -720], [0, 60, 0], 110),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Drizzle", "cytoplasm": ("Scriptorium", "layers"), "sky": "Notgettingup"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
