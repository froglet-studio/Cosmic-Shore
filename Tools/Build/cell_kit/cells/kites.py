"""A kite day: every line leans the same way round the world, and every line carries something different.

One wind blows round one axis. From each reel on the ground a line climbs and bends downwind, and up it go diamonds with bowed tails, box
kites, a ribbed dragon with a head, and wide soft wings. Kites face the wind, so a pilot who turns into it sees all of them at once.
"""
import math

import numpy as np

import land
import world as W

KEY = "kites"
SEED = 331
NAME = "Kite Day"
DESCRIPTION = "One wind blows round this world and every kite leans on it. Follow a line up from its reel through the box kites, ride the back of the dragon, and weave the tails."
ORIGIN = {
    "maker": "spiders that let out a line and are lifted by it, each spinning a sail to be lifted further",
    "today": "spiders spin between things that stand still, and no wind moves mass (ECOSYSTEM 41.3.3)",
    "needs": "a current in the cytoplasm that pushes flat things, and a thread that can hold one",
}
AXIS = W.unit(np.array([0.34, 0.80, -0.49]))
_U = W.unit(np.cross(AXIS, [0.2, 0.1, 1.0]))
_V = np.cross(AXIS, _U)
#        latitude, longitude, what the line carries
LINES = [(0.62, 0.0, "diamonds"), (0.05, 0.55, "dragon"), (-0.58, 0.1, "boxes"), (0.55, 1.60, "wings"), (-0.10, 2.35, "diamonds"), (-0.66, 1.75, "dragon"),
         (0.66, 3.15, "boxes"), (0.0, 4.0, "wings"), (-0.60, 3.40, "diamonds"), (0.50, 4.75, "dragon"), (-0.55, 5.05, "wings"), (0.02, 5.45, "boxes")]


def spot(lat, lon):
    return AXIS * math.sin(lat) + (_U * math.cos(lon) + _V * math.sin(lon)) * math.cos(lat)


def line_at(i, t):
    """Where line i is, t of the way up: it leaves the reel steeply and lies over as the wind takes it."""
    lat, lon, _kind = LINES[i]
    return spot(lat * (1 - 0.06 * t), lon + 0.86 * t ** 1.35) * (452 + 508 * math.sin(t * math.pi / 2) ** 1.05)


def facing(i, t):
    """The kite's own frame there: across, up the kite, and out of its face, into the wind and a little down."""
    p = line_at(i, t)
    up = W.unit(p)
    wind = W.unit(np.cross(AXIS, up))
    n = W.unit(-wind * 0.86 - up * 0.50)
    x = W.unit(np.cross(up, n))
    return p, x, np.cross(n, x), n


def tail(w, start, i, long, team, bows=True):
    """A ribbon blown downwind, with bows on it."""
    wind = W.unit(np.cross(AXIS, W.unit(start)))
    side = np.cross(wind, W.unit(start))
    pts = []
    for s in np.linspace(0, 1, 15):
        q = start + wind * long * s - W.unit(start) * long * 0.18 * s + side * 20 * s * math.sin(9 * s + i)
        r = np.linalg.norm(q)
        pts.append(q * (min(max(r, 470), 1150) / r))
    w.part = "tail"
    w.rod(pts, 7, 4, 26, team, normal=lambda c: W.unit(c))
    if bows:
        for k in range(2, 15, 2):
            c, along = pts[k], W.unit(pts[k] - pts[k - 1])
            up = W.unit(c)
            for s in (-1, 1):
                w.plate(c + s * np.cross(along, up) * 17, up, W.unit(np.cross(along, up) + 0.5 * s * along), (15, 4, 22), W.BLUE)


def diamond(w, i, t, size, a, b):
    p, x, y, n = facing(i, t)
    c = p + n * -10
    w.part = "sail"
    top, low = size * 0.72, -size * 1.28

    wide, belly, hoops = size * 0.92, size * 0.22, 5
    for sx in (-1, 1):
        for tip in (top, low):
            edge = np.hypot(wide, tip)
            for k in range(hoops):                               # strips laid parallel to the edge, so every edge is one clean line
                g = (k + 0.55) / hoops
                m = max(1, round(edge * g / 46))
                along = W.unit(x * sx * wide - y * tip)
                for q in range(m):
                    f = (q + 0.5) / m
                    u, v = sx * wide * g * f, tip * g * (1 - f)
                    tilt = W.unit(n + x * (2 * belly * u / wide ** 2))
                    w.plate(c + x * u + y * v - n * belly * (u / wide) ** 2, tilt, along - n * (along @ x) * 2 * belly * u / wide ** 2,
                            (wide * abs(tip) / edge / hoops * 0.92, 5, edge * g / m * 0.93), a if (sx > 0) == (tip > 0) else b)
    w.part = "spar"
    w.rod([c - n * 22 + y * low, c - n * 22 + y * top], 8, 8, 60, W.BLUE)
    w.rod([c - n * (33 + size * 0.22) + x * -size * 0.9, c - n * 33, c - n * (33 + size * 0.22) + x * size * 0.9], 8, 8, 60, W.BLUE)
    tail(w, c + y * low, i, 300, a)


def box(w, i, t, size, a, b):
    """Two hoops of cloth on four long spars, square on the wind, open right through."""
    p, x, y, n = facing(i, t)
    c = p + y * size * 0.45
    w.part = "box"
    e1, e2 = W.unit(x + n), W.unit(x - n)
    for s, team in ((-1, a), (1, a)):
        for face, along in ((e1, e2), (-e1, e2), (e2, e1), (-e2, e1)):
            for row in (-1, 1):                                  # the cloth, with a white hem at the open ends
                for k in (-1, 0, 1):
                    w.plate(c + y * (s * size * 0.72 + row * size * 0.125) + face * size * 0.5 + along * k * size * 0.31, face, y, (size * 0.29, 5, size * 0.235), W.BLUE if row == s else team)
    w.part = "spar"
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            q = c + (e1 * s1 + e2 * s2) * (size * 0.5 - 13)
            w.rod([q - y * size * 1.02, q + y * size * 1.02], 8, 8, 58, W.BLUE)


def wing(w, i, t, size, a, b):
    """A soft wing: one arched sheet of long cells, each cell its own stripe, with lines down to the string."""
    p, x, y, n = facing(i, t)
    w.part = "wing"
    c = p + W.unit(p) * size * 0.10
    cells = 15
    for k in range(cells):
        g = (k - (cells - 1) / 2) / cells * 2.5
        out = x * math.sin(g) + y * math.cos(g)
        side = x * math.cos(g) - y * math.sin(g)
        long = size * 0.95 * math.cos(g * 0.62)
        q = c + out * size * 0.95
        team = (a, b, a)[k % 3] if k not in (0, cells - 1) else W.BLUE
        for lift in (0, 1):
            for m in range(3):
                w.plate(q + n * (m - 1) * long * 0.36 + out * (lift * 20 * (1 - 0.3 * m)), out, n, (size * 0.95 * 2.5 / cells * 0.90, 5, long * 0.33), team)
        if k % 2 == 0:
            w.rod([q - out * 8, p], 3, 3, 70, W.BLUE)
    for s in (-1, 1):
        tail(w, c + x * s * size * 0.8, i + s, 210, a, False)


def dragon(w, i, a, b):
    """Rings of cloth one behind another up the whole line, whiskered with long side feathers, and a head at the top."""
    w.part = "rib"
    count = 22
    for k in range(count):
        t = 0.24 + 0.66 * k / (count - 1)
        p, x, y, n = facing(i, t)
        ahead = W.unit(line_at(i, t + 0.01) - line_at(i, t - 0.01))
        x = W.unit(np.cross(ahead, W.unit(p)))
        y = np.cross(x, ahead)
        sway = x * 34 * math.sin(k * 0.55)
        r = 33 + 20 * math.sin(math.pi * (k + 3) / (count + 5))
        team = a if k % 4 else b
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = x * math.cos(g) + y * math.sin(g)
            w.plate(p + sway + o * r, o, ahead, (r * 0.76, 5, 27), team if j not in (1, 2) else W.BLUE)
        for s in (-1, 1) if k % 2 else ():
            w.rod([p + sway + x * s * (r + 12), p + sway + x * s * (r + 66) - ahead * 26 + y * 10], 5, 4, 34, W.BLUE)
            w.plate(p + sway + x * s * (r + 76) - ahead * 30 + y * 12, y, x, (17, 4, 20), team)
    p, x, y, n = facing(i, 0.965)
    ahead = W.unit(line_at(i, 0.97) - line_at(i, 0.95))
    x = W.unit(np.cross(ahead, W.unit(p)))
    y = np.cross(x, ahead)
    w.part = "head"
    c = p + ahead * 20
    for k in range(5):                                           # jaws and brow, narrowing to the snout
        v = k * 21
        h = 52 - 6.5 * k
        for s, tilt in ((1, 0.16), (-1, -0.42)):
            for u in (-1, 0, 1):
                w.plate(c + ahead * v + y * s * (30 - 3 * k + tilt * s * v * 0.8) + x * u * h * 0.66, y, ahead, (h * 0.60, 7, 19), a)
    for s in (-1, 1):
        w.plate(c + ahead * 22 + x * s * 34 + y * 47, W.unit(ahead + x * s * 0.6), y, (24, 9, 24), W.BLUE)
        w.rod([c + x * s * 26 + y * 36, c + x * s * 58 + y * 74 - ahead * 48, c + x * s * 50 + y * 104 - ahead * 104], 9, 8, 36, W.BLUE)
        w.rod([c + ahead * 96 + x * s * 18, c + ahead * 128 + x * s * 74 + y * 10, c + ahead * 80 + x * s * 128 - y * 12], 5, 4, 30, a)
    w.sow(c + y * 60, y, W.BASKET)


def strings(w):
    for i, (_lat, _lon, kind) in enumerate(LINES):
        w.part = "string"
        a, b = W.TEAMS[i % 3], W.BLUE                            # a kite is one colour and white, and so is all that flies with it
        last = {"dragon": 0.24, "wings": 0.93, "boxes": 0.95, "diamonds": 0.95}[kind]
        w.rod([line_at(i, t) for t in np.linspace(0.02, last, 26)], 4, 4, 42, W.BLUE)
        if kind == "diamonds":
            for t, size in ((0.26, 74), (0.42, 92), (0.58, 112), (0.75, 134), (0.94, 158)):
                diamond(w, i, t, size, a, b)
        elif kind == "boxes":
            for t, size in ((0.28, 88), (0.46, 108), (0.66, 130), (0.90, 156)):
                box(w, i, t, size, a, b)
        elif kind == "wings":
            for t, size in ((0.36, 104), (0.62, 138), (0.92, 180)):
                wing(w, i, t, size, a, b)
        else:
            dragon(w, i, a, b)


def ground(w):
    """The field: grass laid over by the wind in long swathes, pale but for a few, and a reel at the foot of every line."""
    w.part = "swathe"
    bands = 25
    for j in range(bands):
        lat = -1.36 + 2.72 * j / (bands - 1)
        n = max(5, round(math.tau * math.cos(lat) * 446 / 47))
        for k in range(n):
            lon = math.tau * (k + 0.5 * (j % 2)) / n
            d = spot(lat + 0.035 * math.sin(3 * lon + 0.5 * j), lon)
            if any(np.dot(d, spot(a, b)) > math.cos(0.085) for a, b, _k in LINES):
                continue
            wind = W.unit(np.cross(AXIS, d))
            lift = 6 * math.sin(4 * lon + 0.8 * j)
            w.plate(d * (447 + lift), W.unit(d - 0.30 * wind), wind, (20, 5, 42), W.TEAMS[(j // 4) % 3] if j % 4 == 2 else W.BLUE)
            if (k * 5 + j * 3) % 31 == 0:
                w.sow(d * 455, d, W.BED if k % 2 else W.LEDGE)
    w.part = "reel"
    for i, (lat, lon, _kind) in enumerate(LINES):
        d = spot(lat, lon)
        wind = W.unit(np.cross(AXIS, d))
        x = np.cross(wind, d)
        for s in (-1, 1):
            for k in range(8):
                g = math.tau * k / 8
                o = d * math.cos(g) + wind * math.sin(g)
                w.plate(d * 474 + x * s * 19 + o * 17, x, d * -math.sin(g) + wind * math.cos(g), (9, 6, 13), W.TEAMS[i % 3])
        w.sow(d * 452 + x * 52, d, W.WATER)
        w.sow(d * 452 - x * 52, d, W.CLIMB)


def build(w):
    strings(w)
    ground(w)


def on(i, t, back, side, up, ahead=0.12, fov=84):
    p, q = line_at(i, t), line_at(i, min(t + ahead, 1.0))
    d = W.unit(p)
    wind = W.unit(np.cross(AXIS, d))
    x = np.cross(wind, d)
    return {"pos": (p - wind * back + x * side + d * up).tolist(), "target": q.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "diamonds": on(0, 0.70, 330, 60, -70),
    "dragon": on(1, 0.40, 90, 150, 60, 0.3),
    "head": on(4 + 1, 1.0, -170, 150, 40, -0.06),
    "boxes": on(6, 0.50, 260, -90, -60, 0.2),
    "wings": on(3, 0.70, 330, 90, -90, 0.15),
}
PARTS = {"nucleus": "Windcups", "membrane": "Lethimoutabit", "cytoplasm": ("Dart", "streams"), "sky": "Leaningonit"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.8},
    {"species": "Cattail", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 6), ("Tern", "Time", 5), ("Dragonfly", "Space", 4), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
