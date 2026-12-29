"""A diatom arrangement: glass shells laid out by kind and size round the core, the way Victorian mounters set them on a slide.

Discs and boats are plants (Diatom and Navicula, Tools/Build/author_drawn_flora_assets.py). The world lays the kinds that
are colonies: triangles of lace, stars, zigzag ribbons of boxes, and three long filaments of barrels to fly through. The core is the slide itself, set with
rosettes of the smallest shells, ring outside ring, every one the same all the way round.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "diatoms"
SEED = 19
NAME = "Diatoms"
DESCRIPTION = "A jeweller's tray of glass shells. Shoot down a filament of barrels, burst through the hub of a great disc, and skim the ribs of the boats that point to either pole. The small discs sting."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): a disc is eighteen shoots in one plane, a boat is one shoot with its ribs",
    "today": "the Diatom and Navicula species grow the discs and boats at this cell's PlantScale; the colonies are laid by the world",
    "needs": "a plant whose offspring stay joined to it, face to face or corner to corner, which is all a chain or a star is",
}
Y = np.array([0.0, 1.0, 0.0])


def seat(lon, lat):
    """Out from the core, north and east at a place on the sphere."""
    d = np.array([math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)])
    north = np.array([-math.sin(lat) * math.cos(lon), math.cos(lat), -math.sin(lat) * math.sin(lon)])
    return d, north, np.cross(north, d)


def triangle(w, at, n, up, R, dom):
    """A three-cornered shell: a rim with rounded corners and rows of windows that shrink toward the points."""
    side = W.unit(np.cross(up, n))
    corner = [up * math.cos(a) * R + side * math.sin(a) * R for a in (0, math.tau / 3, 2 * math.tau / 3)]
    w.part = "triangle"
    rim = []
    for k in range(3):
        a, b, c = corner[k - 1], corner[k], corner[(k + 1) % 3]
        for t in np.linspace(0, 1, 5):
            p, q = b + (a - b) * 0.16 * (1 - t), b + (c - b) * 0.16 * t
            rim.append(at + p * (1 - t) + q * t)
    w.rod(rim, 9, 13, 24, W.BLUE, normal=n, closed=True)
    rows = 9
    for i in range(1, rows):
        for j in range(i + 1):
            u, v = i / rows, (j / i if i else 0)
            p = (corner[0] * (1 - u) + (corner[1] * (1 - v) + corner[2] * v) * u) * 0.80
            r = np.linalg.norm(p) / R
            s = R * 0.115 * (1.05 - 0.45 * r)
            w.plate(at + p + n * 7 * (1 - r * r), W.unit(n + p / R * 0.12), up if (i + j) % 2 else side, (s, 3, s),
                    W.BLUE if i == 6 and j == 3 else dom)


def star(w, at, n, up, R, dom):
    """Eight cells joined at the foot, each thick at both ends."""
    side = W.unit(np.cross(up, n))
    w.part = "star"
    for k in range(8):
        a = k * math.tau / 8
        o = up * math.cos(a) + side * math.sin(a)
        w.rod([at + o * 26 + n * 1.5 * k, at + o * R + n * 1.5 * k], 13, 7, 21, lambda q, m: W.BLUE if q in (0, m - 1) else dom,
              normal=n, taper=lambda t: 0.62 + 0.75 * abs(2 * t - 1) ** 2.2)


def ribbon(w, path, n, dom, other):
    """Boxes joined corner to corner: each is two long walls and three ribs, and turns the other way from the last."""
    w.part = "ribbon"
    for k in range(n):
        t = (k + 0.5) / n
        p, go = path(t), W.unit(path(t + 0.004) - path(t - 0.004))
        up = W.unit(p - go * np.dot(p, go))
        across = np.cross(go, up)
        long = W.unit(across + go * (0.42 if k % 2 else -0.42))
        short = W.unit(np.cross(up, long))
        c = dom if k % 4 < 2 else other
        for s in (-1, 1):
            w.rod([p + short * s * 13 - long * 47, p + short * s * 13 + long * 47], 5, 13, 32, c, normal=short)
        for q in (-1, 0, 1):
            w.add(p + long * q * 31, W.frame(short, up), (4, 9, 17), W.BLUE)


def filament(w, path, n, R, dom, other):
    """A chain of barrels, end to end: staves with light between them, a double rim at each joint, one stave in five missing."""
    for k in range(n):
        a, b = path(k / n), path((k + 1) / n)
        go = W.unit(b - a)
        u, v = W.tangent_pair(go)
        L = np.linalg.norm(b - a)
        w.part = "rim"
        for z in (0.09, 0.91):
            w.ring(a + (b - a) * z, go, R * 0.95, 11, 6, 18, W.BLUE)
        w.part = "stave"
        for j in range(15):
            if (j + 2 * k) % 5 == 0:
                continue
            t = j * math.tau / 15
            o = u * math.cos(t) + v * math.sin(t)
            for m in range(3):
                z = 0.25 + 0.25 * m
                w.plate(a + (b - a) * z + o * (R * (1.06 if m == 1 else 1.02)), o, go, (R * math.tau / 15 * 0.78, 3, L * 0.215),
                        dom if (k // 2) % 2 == 0 else other)


def rosette(w, room, d, i, reach):
    """One figure of the slide: a wheel, boats that point at it, triangles between their tips, and needles outside, out to `reach`."""
    u, v = W.tangent_pair(d)
    dom, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
    turn = i * 0.7

    def place(r, a, lift=0.0):
        o = u * math.cos(a) + v * math.sin(a)
        q = W.unit(d * math.cos(r / 432) + o * math.sin(r / 432))
        return q, W.unit(o - q * float(o @ q)), q * (432 + lift), room.free(q * 440, 9, 14) and r < reach
    w.part = "slide"
    for r, n, long, wide, c in ((9, 6, 11, 6, W.BLUE), (25, 12, 10, 9, dom), (38, 24, 7, 7, W.BLUE)):
        for k in range(n):
            q, o, p, ok = place(r, turn + k * math.tau / n)
            if ok:
                w.plate(p, q, o, (wide, 3, long), c)
    for k in range(12):                             # the boats: a keel and two sides that meet at both ends
        a = turn + k * math.tau / 12
        q, o, p, ok = place(76, a)
        if ok:
            s = np.cross(q, o)
            w.plate(p, q, o, (3.4, 5, 44), W.BLUE)
            for m in (-1, 1):
                for e in (-1, 1):
                    w.plate(p + o * e * 13 + s * m * 6.4, q, W.unit(o - s * m * e * 0.26), (5.4, 3, 23), other)
        q, o, p, ok = place(113, a + math.tau / 24)  # the triangles
        if ok:
            s = np.cross(q, o)
            for c in range(3):
                g = c * math.tau / 3
                x = o * math.cos(g) + s * math.sin(g)
                w.plate(p + x * 6.4, q, np.cross(q, x), (6, 3, 19), dom)
    for ring, (r, n, long, wide, c) in enumerate(((112, 12, 26, 5, W.BLUE), (146, 36, 23, 7, other), (170, 36, 12, 12, W.BLUE), (196, 48, 26, 5, dom), (222, 48, 10, 13, other), (246, 60, 24, 5, W.BLUE))):
        for k in range(n):
            q, o, p, ok = place(r, turn + (k + 0.5 * (ring % 2)) * math.tau / n)
            if ok:
                w.plate(p, q, o, (wide, 3, long), c)


def rods(w, at, go, up, size, dom, n=7):
    """A colony of rods that slide on each other: a raft that is always half way between a stack and a line."""
    side = np.cross(up, go)
    w.part = "rods"
    for k in range(n):
        x = k - (n - 1) / 2
        w.plate(at + side * x * size * 0.15 + go * size * 0.28 * x * math.cos(size), up, go, (size * 0.12, 4, size * 1.1), W.BLUE if k % 3 == 0 else dom)


def slide(w, rng):
    room = D.Room(w)
    centres = W.fibonacci(24)
    for i, d in enumerate(centres):                 # each figure stops where its neighbour's begins
        near = sorted(math.acos(min(1.0, float(d @ e))) for e in centres)[1]
        rosette(w, room, d, i, near * 432 / 2 + 2)
    room.see()
    n = 0
    for _ in range(1500):
        d = W.unit(rng.normal(size=3))
        size = 26 + 34 * rng.random() ** 1.6
        p = d * rng.uniform(530, 1130)
        if n < 190 and room.free(p, size + 12):
            go = W.unit(rng.normal(size=3))
            rods(w, p, go, W.unit(np.cross(go, rng.normal(size=3))), size, W.TEAMS[n % 3])
            room.see()
            n += 1


def build(w):
    for i in range(6):                              # six great discs, three high and three low
        d, north, east = seat(i * math.tau / 6, 0.40 * (-1) ** i)
        flat = W.unit(np.array([d[0], 0, d[2]]))
        w.sow(d * 800, W.unit(np.cross(flat, Y)), W.WATER)
        w.sow(d * 800 + flat * 96, W.unit(np.cross(flat, Y)), W.BASKET)
        for m in (-1, 1):                           # a triangle over and under each, a star beyond it
            e, n2, e2 = seat(i * math.tau / 6 + m * 0.02, -0.42 * (-1) ** i + 0.0)
            if m > 0:
                triangle(w, e * 812, e, n2 * (-1) ** i, 128, W.TEAMS[(i + 1) % 3])
            s, n3, e3 = seat((i + 0.5) * math.tau / 6, m * 0.74)
            star(w, s * 980, s, n3, 104, W.TEAMS[(i + (m > 0)) % 3])
    for pole in (-1, 1):                            # the boats, two ranks round each pole, all pointing at it
        for k in range(10):
            d, north, east = seat(k * math.tau / 10 + 0.2, pole * 0.86)
            w.sow(d * 760, W.unit(north * pole + d * 0.12), W.CLIMB if k % 2 else W.LEDGE)
        for k in range(3):
            d, north, east = seat(k * math.tau / 3 + 0.5 * pole, pole * 1.30)
            star(w, d * 560, d, north, 70, W.TEAMS[k])
    for i in range(3):
        a0 = i * math.tau / 3 + math.pi / 6

        def tube(t, a0=a0):                         # low over the core, from one pole's side to the other's
            d, _n, _e = seat(a0 + 1.1 * math.sin(t * math.pi - math.pi / 2), -1.02 + 2.04 * t)
            return d * (520 + 34 * math.sin(t * math.tau))

        def lace(t, a0=a0):
            d, _n, _e = seat(a0 + math.pi / 6 + 0.32 * math.sin(t * math.tau), -0.98 + 1.96 * t)
            return d * (1010 + 40 * math.sin(t * math.tau * 1.5))
        filament(w, tube, 13, 62, W.TEAMS[i], W.TEAMS[(i + 1) % 3])
        ribbon(w, lace, 30, W.TEAMS[(i + 2) % 3], W.TEAMS[i])
        for q in (0.12, 0.37, 0.63, 0.88):
            p = tube(q)
            up = W.unit(p)
            w.sow(p + up * 74, up, W.BED)
    slide(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 20, "radius": 1010, "distance": 0.78, "centreOrigin": True, "fov": 48},
    "disc": {"pos": [1150, 520, 330], "target": [740, 300, 0], "fov": 66},
    "tube": {"pos": [0, 0, 0], "target": [0, 0, 0], "fov": 84},
    "pole": {"pos": [260, 1120, 240], "target": [0, 640, 0], "fov": 74},
}
_d, _n, _e = seat(math.pi / 6, 0)
SHOTS["tube"].update(pos=[float(x) for x in seat(math.pi / 6 - 0.25, -0.16)[0] * 660], target=[float(x) for x in seat(math.pi / 6 + 0.35, 0.25)[0] * 520])
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Livingcell", "cytoplasm": ("Plankton", "clumps"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "Diatom", "element": "Time", "count": 6, "cap": 6, "sites": W.WATER, "scale": 7.4},
    {"species": "Diatom", "element": "Charge", "count": 6, "cap": 6, "sites": W.BASKET, "scale": 3.4},
    {"species": "Navicula", "element": "Time", "count": 10, "cap": 10, "sites": W.CLIMB, "scale": 5.6},
    {"species": "Navicula", "element": "Space", "count": 10, "cap": 10, "sites": W.LEDGE, "scale": 3.6},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.6},
    {"species": "Lantern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Copepod", "Mass"), ("Salp", "Time"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Spore", "Space"))]
HIVES = []
