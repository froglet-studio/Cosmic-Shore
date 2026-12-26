"""A brass orrery with the core for the sun: a stack of toothed wheels underneath, bent arms that carry the planets round at the height of the core, a great hoop marked off in days, and Saturn on the floor.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "saturnoff"
SEED = 2399
NAME = "Saturn Has Come Off Again"
DESCRIPTION = "Turn the handle and a year goes by. It takes about as long as it takes to say so. The core is the sun, and everything else is on an arm, and all the arms come up from one pile of wheels underneath, and every wheel has exactly the number of teeth that it needs and not one more. Somebody worked that out by candle light. Jupiter has its four moons on wires. The earth has got a chip out of it near Portugal. Go round with it once, and see your birthday go by on the hoop. Then go down under the wheels, and mind the arm with nothing on it. It is still going round. It is keeping its appointment, thirty years to the lap, with nobody there. It comes off if the table is knocked. Do not tell him. Saturn has come off again."
ORIGIN = {
    "maker": "a clockmaker who was asked for a clock, and got carried away",
    "today": "a Tuesday in the library, just after somebody has knocked the table",
    "needs": "a sun, a pile of wheels that never disagree, and one loose screw",
}
BALL, BRASS, WHEEL = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
TILT = 0.0


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


def globe(w, part, c, r, paint, ax=UP, size=46):
    """A ball in belts, so that stripes lie along it: `paint` says which colour a place has, from its height and the way round."""
    u, v = W.tangent_pair(ax)
    n = max(3, int(math.pi * r / size))
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        m = max(3, int(math.tau * r * math.sin(a) / size))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            d = ax * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a)
            p = c + d * r
            if ok(p):
                w.part = part
                w.plate(p, d, np.cross(d, np.cross(ax, d)), (math.tau * r * math.sin(a) / m * 0.93, 9, math.pi * r / n * 0.93), paint(math.cos(a), f))


PLANETS = (                                                                  # how far, how big, where on the way round, how it is painted
    (575, 52, 0.4, lambda h, f: BALL),
    (690, 84, 2.5, lambda h, f: W.BLUE if math.sin(5 * h + 2 * f) > 0.4 else BALL),
    (815, 104, 4.05, lambda h, f: W.BLUE if h > 0.8 or h < -0.85 else BALL if math.sin(3 * f + 4 * h) + math.sin(2 * f - 3 * h) > 0.5 else WHEEL),
    (905, 66, 5.45, lambda h, f: W.BLUE if h > 0.85 else BALL),
    (985, 142, 1.35, lambda h, f: (BALL, W.BLUE, BALL, BALL, W.BLUE)[int((h + 1) * 2.49)]),
)


def planets(w):
    for k, (r, s, f, paint) in enumerate(PLANETS):
        e, g = ring(f)
        c = e * r + UP * 20
        globe(w, "planet", c, s, paint, W.unit(UP + g * 0.4 * (k == 2)), 30 if s < 70 else 37 if s < 110 else 44)
        arm(w, r, f, 0 if k < 3 else 1, -560 - 52 * k, c[1] - s - 8)
        moons = {2: ((172, 0.7, 28),), 4: ((186, 0.3, 15), (206, 2.0, 18), (222, 3.6, 22), (200, 5.1, 17))}.get(k, ())
        for rr, a, m in moons:
            q = c + (e * math.cos(a) * 0.72 + g * math.sin(a)) * rr + UP * (30 * math.cos(a * 2))
            w.part = "wire"
            d = W.unit(q - c)
            w.rod([c + d * t for t in np.linspace(s + 14, rr - m - 5, 4)], 9, 9, 30, BRASS)
            for t in W.fibonacci(8):
                if ok(q + t * m):
                    w.part = "moon"
                    w.plate(q + t * m, t, W.tangent_pair(t)[0], (m * 1.05, 9, m * 1.05), W.BLUE if t[1] > 0 else BALL)


def arm(w, r, f, two, y, top):
    """Out from its wheel, a bend, and up to a cup."""
    e, g = ring(f)
    way = [UP * y + e * t for t in np.linspace(96, r - 90, max(4, int(r / 90)))]
    way += [UP * (y + 90 * (1 - math.cos(a))) + e * (r - 90 + 90 * math.sin(a)) for a in np.linspace(0.2, math.pi / 2, 5)]
    way += [UP * h + e * r for h in np.linspace(y + 130, top, max(3, int((top - y) / 90)))]
    w.part = "arm"
    w.rod([p for p in way if ok(p, 456)], 26, 26, 66, BRASS)
    for h, z in ((top - 90, 30), (top - 6, 40)):
        for j in range(6):
            a, b = ring(math.tau * j / 6)
            q = UP * h + e * r + a * z * 0.7
            if ok(q):
                w.part = "cup"
                w.plate(q, a, UP, (z * 0.72, 9, 22), W.BLUE)


def wheels(w):
    """The pile of wheels: each with spokes and teeth, a pinion standing beside each to drive it, the handle, and three claw feet."""
    sizes = (150, 205, 255, 300, 345, 245)
    for k, r in enumerate(sizes):
        y = -560 - 52 * k
        n = int(math.tau * r / 34)
        for j in range(n):
            e, g = ring(math.tau * j / n)
            for rr, part, size, col in ((r, "tooth", (17, 20, 26), W.BLUE), (r - 32, "wheel", (math.tau * (r - 32) / n * 0.94, 18, 32), WHEEL)):
                if part == "tooth" or True:
                    w.part = part
                    w.plate(UP * y + e * rr, UP, e, size, col)
        for j in range(5):
            e, g = ring(math.tau * j / 5 + k)
            w.part = "spoke"
            w.rod([UP * y + e * t for t in np.linspace(50, r - 54, 4)], 26, 15, 60, WHEEL)
        e, g = ring(0.9 + 1.9 * k)
        c = UP * y + e * (r + 62)
        for j in range(10):                                                  # the pinion
            a, b = ring(math.tau * j / 10)
            if ok(c + a * 34):
                w.part = "pinion"
                w.plate(c + a * 34, UP, a, (15, 26, 34), BRASS if j % 2 else W.BLUE)
    for i in range(7):
        for j in range(6):
            a, b = ring(math.tau * j / 6)
            w.part = "post"
            w.plate(UP * (-500 - 88 * i) + a * 32, a, UP, (31, 10, 82), BRASS)
    for k in range(3):                                                       # feet
        e, g = ring(math.tau * k / 3 + 0.2)
        w.part = "foot"
        w.rod([UP * -905 + e * 60, UP * -870 + e * 210, UP * -890 + e * 370, UP * -985 + e * 480, UP * -1010 + e * 545], 46, 40, 62, BRASS)
        globe(w, "foot", UP * -1000 + e * 560, 40, lambda h, f: W.BLUE, UP, 34)
    e, g = ring(2.35)                                                        # the handle
    way = [UP * -872 + e * t for t in np.linspace(300, 700, 7)]
    way += [UP * -872 + e * 716 + UP * t for t in np.linspace(40, 150, 3)]
    way += [UP * -712 + e * t for t in np.linspace(730, 850, 3)]
    w.part = "handle"
    w.rod([p for p in way if ok(p)], 30, 30, 58, BRASS)
    globe(w, "handle", UP * -712 + e * 885, 38, lambda h, f: BALL, e, 30)


def hoop(w):
    """The hoop, marked off in days, on four thin legs, with a pointer at today."""
    n = 96
    for j in range(n):
        e, g = ring(math.tau * j / n)
        for r, wide, col in ((1140, 34, BRASS), (1104, 26, W.BLUE)):
            w.part = "hoop"
            w.plate(e * r + UP * -150, UP, e, (math.tau * r / n * 0.93, 12, wide), WHEEL if col is W.BLUE and j % 8 == 0 else col)
        if j % 8 == 4:
            w.part = "month"
            w.plate(e * 1126 + UP * -116, g, UP, (30, 13, 44), BALL if j % 24 == 4 else W.BLUE)


def saturn(w):
    """The empty arm, still going round, and what has come off it, lying under the table with its ring bent."""
    arm(w, 1060, 3.25, 1, -820, -30)
    e, g = ring(3.75)
    c = e * 640 + UP * -765
    ax = W.unit(UP * 0.5 + g * 0.8 + e * 0.3)
    globe(w, "saturn", c, 104, lambda h, f: BALL if abs(h) > 0.25 else W.BLUE, ax, 40)
    u, v = W.tangent_pair(ax)
    for r, n, col in ((150, 24, BALL), (182, 28, W.BLUE), (214, 32, BALL)):
        for j in range(n):
            f = math.tau * j / n
            a = u * math.cos(f) + v * math.sin(f)
            p = c + a * r + ax * 34 * max(0, math.cos(f)) ** 4
            if ok(p):
                w.part = "saturn"
                w.plate(p, ax - a * 0.5 * max(0, math.cos(f)) ** 4, a, (math.tau * r / n * 0.92, 9, 29), col)


def build(w):
    planets(w)
    wheels(w)
    hoop(w)
    saturn(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "planet", "saturn", "moon", "arm", "post", "tooth", "wheel", "cup", "foot", "handle", "pinion", "spoke", "wire", "month", "hoop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_e, _g = ring(3.75)
SHOTS = {
    "whole": eye(ring(3.1)[0] * 1010 + UP * 440, [0, -190, 0], 114),
    "jupiter": eye(ring(0.72)[0] * 1060 + UP * 190, ring(1.6)[0] * 520 - UP * 60, 104),
    "wheels": eye(ring(2.9)[0] * 820 - UP * 560, [0, -640, 0], 104),
    "lost": eye(_e * 1010 - UP * 520 + _g * 130, _e * 420 - UP * 600, 106),
}
PARTS = {"nucleus": "Armillary", "membrane": "Veins", "cytoplasm": ("Ash", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Time", 3), ("Hedgehog", "Mass", 2))]
HIVES = []
