"""It stole a little speed from everybody that it met.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stoleabit"
SEED = 2698
NAME = "It Took a Little From Everybody and Never Came Back"
DESCRIPTION = "It was thrown as hard as anybody could throw, and that was not enough. But for once in a hundred and seventy six years the four big planets stood in a row, so it fell towards the first one, and missed, and came out faster, and the planet was slowed down by a foot in a million million years. It did it again at the next, and the next. The road bends once at each. It is the furthest thing that anybody has ever made, and there is a gold record on its side with whales on it, and somebody laughing, and how to find us."
SUBJECT = "The Voyager space probe passing the giant planets, stealing speed by gravity assist, with the golden record."
ORIGIN = {
    "maker": "four big planets that stood in a row for once",
    "today": "further than anything that anybody ever made",
    "needs": "to miss, four times, by exactly enough",
}
PLANET, ROAD, SHIP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.12, 0.84, -0.53])
A = W.unit(np.cross(AXIS, [0.0, 0.0, 1.0]))
B = np.cross(A, AXIS)
#        how far out it is, where on the way round, how big, how tipped over
MET = ((560, -0.95, 104, 0.05), (690, 0.55, 88, 0.45), (850, 1.95, 66, 1.45), (980, 3.05, 62, 0.5))


def on(r, f, y=0.0):
    return (A * math.cos(f) + B * math.sin(f)) * r + AXIS * y


def road_points():
    """The way it went: out from the core, bent once at each of them, and off."""
    keys = [(468, -2.35, 0)]
    for r, f, s, _ in MET:
        keys += [(r + s + 74, f - 0.16, 34), (r + s + 82, f + 0.20, 40)]
    keys += [(1090, 3.95, 130), (1100, 4.35, 300)]
    out = []
    for (r0, f0, y0), (r1, f1, y1) in zip(keys[:-1], keys[1:]):
        for t in np.linspace(0, 1, 40, endpoint=False):
            u = t * t * (3 - 2 * t)
            out.append(on(r0 + (r1 - r0) * u, f0 + (f1 - f0) * t, y0 + (y1 - y0) * u))
    return [x for x in out if fits(x, 462, 1140)]


def planets(w):
    for k, (r, f, s, tip) in enumerate(MET):
        c = on(r, f)
        t = W.unit(AXIS * math.cos(tip) + A * math.sin(tip))
        p, q = W.tangent_pair(t)
        for j in range(9):
            lat = -1.25 + 2.5 * j / 8
            rad = s * math.cos(lat)
            n = max(5, int(math.tau * rad / 36))
            for i in range(n):
                g = math.tau * i / n + 0.3 * j
                d = (p * math.cos(g) + q * math.sin(g)) * math.cos(lat) + t * math.sin(lat)
                if fits(c + d * s, 440, 1140):
                    w.part = "planet"
                    w.plate(c + d * s, d, np.cross(t, d), (s * 0.29, 14, math.tau * rad / n * 0.86), W.BLUE if (j + k) % 3 == 0 else PLANET)
        rings = {1: (1.42, 1.62, 1.82, 2.10, 2.28), 2: (1.7,)}.get(k, ())
        for m in rings:
            n = int(math.tau * m * s / 30)
            for i in range(n):
                g = math.tau * i / n
                o = p * math.cos(g) + q * math.sin(g)
                if fits(c + o * m * s, 440, 1140):
                    w.part = "rings"
                    w.plate(c + o * m * s, t, np.cross(t, o), (14, 8, 25), PLANET)
        for m in range(3 if k == 0 else 2):                                  # some of their moons
            g = 1.9 * m + k
            o = p * math.cos(g) + q * math.sin(g)
            if fits(c + o * s * 1.55 + t * s * 0.9, 450, 1130):
                ball(w, c + o * s * 1.55 + t * s * 0.9, 13, PLANET, "moon", 6, 11)
        n = int(math.tau * r / 42)                                           # and the road each of them goes round
        for i in range(n):
            g = math.tau * i / n
            if abs((g - f + math.pi) % math.tau - math.pi) > (s + 40) / r and i % 3:
                w.part = "their own road"
                w.plate(on(r, g), AXIS, on(1, g + math.pi / 2), (10, 9, 30), PLANET)


def road(w):
    """Its own road, that gets quicker each time: the marks on it are further apart."""
    pts = road_points()
    line = W.resample(np.array(pts), 10.0)
    x, gap = 3, 3
    while x < len(line) - 4:
        far = x / len(line)
        gap = 3 + int(4.5 * far)
        d = W.unit(line[x + 2] - line[x - 2])
        p = W.unit(np.cross(d, AXIS))
        q = np.cross(p, d)
        for i in range(8):
            g = math.tau * i / 8
            o = p * math.cos(g) + q * math.sin(g)
            c = line[x] + o * 27
            if fits(c, 455, 1150):
                w.part = "road"
                w.plate(c, o, d, (17, 12, 6.6 * gap), ROAD if i % 4 else W.BLUE)
        x += gap
    for k, (r, f, s, _) in enumerate(MET):                                   # the bent place at each: lines falling in towards it
        for m in range(5):
            for i in range(26):
                g = math.tau * i / 26
                rr = s * (1.5 if k != 1 else 2.55) + 24 + 26 * m
                c = on(r, f, -70 - 26 * m) + (A * math.cos(g) + B * math.sin(g)) * rr
                if fits(c, 455, 1140) and (i + m) % 2:
                    w.part = "dip"
                    w.plate(c, AXIS, -A * math.sin(g) + B * math.cos(g), (8, 8, math.tau * rr / 26 * 0.8), ROAD)


def ship(w):
    """It, with its one big ear turned back towards home, and the gold record on its side."""
    c = W.unit(on(1100, 4.55, 440)) * 985
    back = W.unit(-c)
    p = W.unit(np.cross(AXIS, back))
    q = np.cross(back, p)
    for m in range(7):                                                       # the ear
        r = 20 + 27 * m
        n = max(6, int(math.tau * r / 32))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = p * math.cos(g) + q * math.sin(g)
            w.part = "ear"
            w.plate(c + o * r + back * (r * r / 420), W.unit(back - o * r / 210), np.cross(back, o), (25, 13, math.tau * r / n * 0.86), SHIP if m != 6 else W.BLUE)
    for i in range(3):
        g = math.tau * i / 3
        o = p * math.cos(g) + q * math.sin(g)
        w.part = "ear"
        w.rod([c + o * 150 + back * 56, c + back * 200], 11, 11, 40, SHIP)
    body = c - back * 58
    for i in range(10):                                                      # its body, ten boxes in a ring
        g = math.tau * i / 10
        o = p * math.cos(g) + q * math.sin(g)
        w.part = "body"
        w.plate(body + o * 74, o, back, (43, 25, 50), SHIP if i % 3 else W.BLUE)
    for s, long in ((-1, 9), (1, 7)):                                        # two long thin arms
        pts = [body + p * s * (96 + 40 * i) - q * 5 * i for i in range(long + 1)]
        for e in (-1, 1):
            w.part = "arm"
            w.rod([x + q * 13 * e for x in pts if fits(x, far=1150)], 11, 11, 36, SHIP)
        for a, b in zip(pts[:-1], pts[1:]):
            if fits(b, far=1150):
                w.part = "arm"
                w.plate((a + b) / 2, back, q + p * 0.8, (8, 8, 30), SHIP)
    rec = body - q * 176 + back * 20                                         # the record, a good deal bigger than it is
    n0 = W.unit(back - q * 0.35)
    a, b = W.tangent_pair(n0)
    for m in range(5):
        r = 24 + 17 * m
        n = max(8, int(math.tau * r / 21))
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            if fits(rec + o * r, far=1160):
                w.part = "record"
                w.plate(rec + o * r, n0, np.cross(n0, o), (11, 13, math.tau * r / n * 0.82), SHIP if m != 1 else W.BLUE)


def far_stars(w):
    """Nobody else out here at all."""
    for i, d in enumerate(W.fibonacci(90)):
        if abs(float(d @ AXIS)) > 0.55:
            t = 9 + 5 * (i % 4)
            w.part = "far star"
            for v in W.tangent_pair(d):
                w.plate(d * (1050 + 30 * (i % 3)), d, v, (6, 8, t * 3.4), ROAD)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    ship(w)
    planets(w)
    road(w)
    far_stars(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "record", "ear", "body", "arm", "planet", "road", "rings", "moon", "dip", "their own road", "far star")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 700, -910], [0, 0, 0], 112),
    "ship": eye(W.unit(on(1100, 4.55, 440)) * 985 + W.unit(-on(1100, 4.55, 440)) * 330 + AXIS * 240, W.unit(on(1100, 4.55, 440)) * 985, 96),
    "low": eye([-1020, 330, -300], [0, 0, 0], 108),
    "first": eye(on(960, -1.3, 380), on(560, -0.95), 92, AXIS),
}
PARTS = {"nucleus": "Goodspot", "membrane": "Planets", "cytoplasm": ("Swarm", "layers"), "sky": "Starchart"}
FLORA = [
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Whale", "Space", 2), ("Comet", "Time", 4), ("Lion", "Mass", 2), ("Lantern", "Charge", 3))]
HIVES = []
