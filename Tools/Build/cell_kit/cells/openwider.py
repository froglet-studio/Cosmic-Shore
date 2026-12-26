"""The inside of a mouth, held open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "openwider"
SEED = 409
NAME = "A Little Wider"
DESCRIPTION = "The inside of a mouth, held open and trying not to swallow. Two rows of teeth go all the way round, one of them gold, with a wire across the front ones. There is a brush in here, a little mirror on a stick, and a boiled sweet that nobody has mentioned. Mind the thing that dangles."
ORIGIN = {
    "maker": "grown, lost, and grown again a size larger, all but the gold one",
    "today": "a cell takes in what comes near it; this one was told to keep still",
    "needs": "a cell that closes, slowly, if a pilot stays in it too long",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


M = at(0.0, 0.0)                                                # the way out, between the lips
BACK = -M
SIDE = np.cross(AXIS, M)
ARCH = 0.56                                                     # how far above and below the middle the gums run


def tooth(w, lon, e, kind, team, i):
    """One tooth, standing out of the gum at lon. e = 1 is the upper row, -1 the lower."""
    d = at(e * ARCH, lon)
    go = W.unit(-e * AXIS * 0.92 - d * 0.20)                   # towards the other row
    root = d * (WALL - 80)
    across = W.unit(np.cross(go, d))
    out = W.unit(np.cross(across, go))
    wide, deep, H = {"front": (62, 34, 190), "eye": (50, 46, 232), "back": (76, 72, 158)}[kind]
    w.part = "tooth" if team == JADE else "gold tooth"
    rows = 4
    for a in range(rows):
        t = (a + 0.5) / rows
        s = 0.80 + 0.24 * math.sin(math.pi * min(1, t * 1.1)) if kind != "eye" else 1.02 - 0.62 * t * t
        A, B = wide * s, deep * (s if kind != "front" else 1.0 - 0.62 * t)
        m = 10
        for k in range(m):
            f = math.tau * (k + 0.5) / m
            c = root + go * H * t + across * A * math.cos(f) + out * B * math.sin(f)
            n = W.unit(across * math.cos(f) / A + out * math.sin(f) / B)
            L = math.tau * math.sqrt((A * math.sin(f)) ** 2 + (B * math.cos(f)) ** 2) / m
            w.plate(c, n, go, (L * 0.92, 12, H / rows * 0.93), team)
    if kind == "back":                                         # four points to chew with
        for x in (-1, 1):
            for y in (-1, 1):
                w.add(root + go * (H + 14) + across * x * wide * 0.42 + out * y * deep * 0.42, W.frame(go, across), (44, 44, 34), team)
    elif kind == "front":
        w.rod([root + go * (H + 8) - across * wide * 0.8, root + go * (H + 8) + across * wide * 0.8], 20, 20, 46, team, normal=out, fill=0.95)
    else:
        w.add(root + go * (H + 14), W.frame(go, across), (22, 22, 34), team)
    return root + go * H * 0.45 - out * (deep + 22) * (1 if float(out @ d) > 0 else -1)


def tongue(w):
    """It lies along the floor of the mouth, and it is hollow."""
    p = lambda a, r: (BACK * math.cos(a) - AXIS * math.sin(a)) * r
    rows = 22
    w.part = "tongue"
    for k in range(rows):
        t = (k + 0.5) / rows
        a = 0.45 + 2.05 * t
        c = p(a, 640 + 60 * math.sin(math.pi * t))
        up = W.unit(c)
        go = W.unit(p(a + 0.02, 640) - p(a - 0.02, 640))
        half = 215 * math.sqrt(max(0.05, 1 - max(0, (t - 0.55) / 0.47) ** 2)) * (0.86 + 0.14 * min(1, t * 4))
        L = 2.05 * 680 / rows
        n = max(3, int(round(2 * half / 60)))
        for x in range(n):
            z = (x + 0.5) / n * 2 - 1
            for e in (-1, 1):
                dip = -26 * math.exp(-(z / 0.2) ** 2) if e > 0 else 0
                w.plate(c + SIDE * z * half + up * (e * 66 * math.sqrt(max(0.05, 1 - z * z)) + dip), W.unit(up * e * 1.4 + SIDE * z), go, (2 * half / n * 0.92, 13, L * 0.92), RUBY)
        if k % 2 == 0:
            w.part = "taste"
            for x in (-0.55, 0.55):
                w.add(c + SIDE * x * half + up * 78, W.frame(up), (22, 22, 20), GOLD)
            w.part = "tongue"


def dangler(w):
    """The thing that dangles."""
    top = W.unit(BACK + AXIS * 0.60) * (WALL - 30)
    w.part = "dangler"
    q = -AXIS
    turned(w, top, q, [(0, 112), (70, 62), (190, 44), (260, 74), (330, 78), (390, 40), (408, 8)], lambda t, f: GOLD, course=44, pane=42)


def brush(w, c, go, up):
    """A toothbrush, put down in the middle of the job."""
    side = np.cross(up, go)
    w.part = "handle"
    w.rod([c + go * x + up * (22 * math.sin((x + 300) / 120)) for x in np.linspace(-330, 120, 16)], 62, 26, 40, GOLD, normal=up, taper=lambda t: 1 - 0.35 * t, fill=0.95)
    w.rod([c + go * 128 + up * 4, c + go * 330 + up * 4], 84, 24, 40, GOLD, normal=up, fill=0.95)
    w.part = "bristle"
    for x in range(8):
        for z in (-1, 0, 1):
            w.add(c + go * (146 + 24 * x) + side * z * 28 + up * 58, W.frame(up, go), (16, 20, 74 + 14 * ((x + z) % 2)), RUBY if z else JADE)


def mirror(w, c, go, up):
    """A little round mirror on a long stick."""
    w.part = "mirror"
    tilt = W.unit(up + go * 0.7)
    w.ring(c, tilt, 104, 24, 20, 22, JADE, fill=0.95)
    for r, n in ((68, 12), (28, 6)):
        w.ring(c, tilt, r, 9, 37, n, W.BLUE, fill=0.93)
    w.rod([c - go * 108, c - go * 180 + up * 60, c - go * 520 + up * 130], 22, 22, 44, JADE, normal=up, fill=0.95)
    w.rod([c - go * 330 + up * 91, c - go * 500 + up * 126], 40, 40, 30, JADE, normal=up, fill=0.7)


def paste(w):
    """A stripe of toothpaste, squeezed out in one go right round the mouth. Three colours, side by side, and room to fly beside it."""
    lon = np.linspace(-2.3, 1.9, 170)
    way = lambda x: at(0.20 * math.sin(2.6 * x + 0.5), x)
    w.part = "paste"
    for j, team in enumerate((JADE, GOLD, RUBY)):
        pts = []
        for x in lon:
            d = way(x)
            go = W.unit(way(x + 0.01) - way(x - 0.01))
            s = np.cross(d, go)
            f = 3.1 * x + j * math.tau / 3
            pts.append(d * (850 + 50 * math.cos(5 * x)) + s * 25 * math.cos(f) + d * 25 * math.sin(f))
        w.rod(pts, 34, 34, 50, team, normal=lambda p: W.unit(p), fill=0.95)


def froth(w, c, i):
    """Two or three bubbles stuck together, each with a hole you can go in by."""
    w.part = "froth"
    u = line(W.unit(c), i * 1.9)
    for k, (off, R) in enumerate(((0, 66), (92, 44), (-70, 30))[: 2 + i % 2]):
        q = c + u * off + W.unit(c) * (18 * k)
        for o in W.fibonacci(int(26 * (R / 66) ** 2) + 6):
            if k or angle(o, W.unit(c)) > 0.62:
                w.plate(q + o * R, o, W.unit(np.cross(o, u) + 1e-6), (R * 0.36, 8, R * 0.36), RUBY)


def digger(w, d, face, i):
    """Whoever lives here, off to work with a lamp on its hat and a pick over its shoulder."""
    side = np.cross(d, face)
    R = 58
    c = d * (FLOOR + 84)
    look = [W.unit(face + side * e * 0.40 + d * 0.10) for e in (-1, 1)]
    w.part = "digger"
    for o in W.fibonacci(58):
        if float(o @ d) < 0.45 and all(angle(o, e) > 0.40 for e in look):
            w.plate(c + o * R, o, W.unit(np.cross(o, d) + 1e-6), (22, 10, 22), RUBY)
    for e in look:
        w.ring(c + e * (R + 2), e, 15, 12, 9, 8, JADE, fill=0.94)
    w.part = "hat"
    w.ring(c + d * R * 0.52, d, R + 12, 14, 26, 15, GOLD, fill=0.95)
    for t, n in ((0.95, 11), (0.45, 6)):
        for k in range(n):
            f = math.tau * k / n
            o = d * math.cos(t) + (side * math.cos(f) + face * math.sin(f)) * math.sin(t)
            w.plate(c + d * 8 + o * (R + 4), o, W.unit(d - o * float(d @ o)), (30, 11, 28), GOLD)
    w.ring(c + d * R * 0.86 + face * (R * 0.72), face, 13, 13, 11, 8, JADE, fill=0.94)
    w.part = "pick"
    h = c + side * (R + 26) - d * 26
    w.rod([h - face * 40, h + face * 14 + d * 124], 13, 13, 34, GOLD, normal=side, fill=0.95)
    t = h + face * 14 + d * 128
    w.rod([t - face * 62 - d * 26, t + d * 8, t + face * 66 - d * 34], 20, 15, 24, JADE, normal=side, fill=0.95)
    for e in (-1, 1):
        w.add(c - d * (R + 10) + side * e * 26 + face * 12, W.frame(face, d), (28, 18, 44), RUBY)


def sweet(w, d):
    """A boiled sweet. Nobody has mentioned it."""
    c = d * 820
    w.part = "sweet"
    a = line(d, 0.6)
    u, v = W.tangent_pair(a)
    for k in range(6):
        for s in range(4):
            la = (k + 0.5) / 6 * math.pi
            for x in range(2):
                f = math.tau * (s + x * 0.5) / 4 + 0.9 * la
                o = a * math.cos(la) + (u * math.cos(f) + v * math.sin(f)) * math.sin(la)
                w.plate(c + o * 92, o, W.unit(-a * math.sin(la) + (u * math.cos(f) + v * math.sin(f)) * math.cos(la)), (max(14, 134 * math.sin(la) * 0.5), 13, 44), (RUBY, GOLD)[x])


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def flat(d, m):
    z = float(d @ m)
    return (float(d @ np.cross(AXIS, m)) / z, float(d @ AXIS) / z) if z > 0.3 else (9.0, 9.0)


def lips(d, more=0.0):
    x, y = flat(d, M)
    return (x / (0.62 + more)) ** 2 + (y / (0.27 + more)) ** 2 < 1


def throat(d, more=0.0):
    x, y = flat(d, BACK)
    return (x / (0.34 + more)) ** 2 + ((y + 0.02) / (0.30 + more)) ** 2 < 1


STEP = 0.232
FLOOR_CLEAR = lambda d: float(d @ SIDE) ** 2 > 0.20 or float(d @ AXIS) > 0.2

DIGGERS = choose(8, 0.58, lambda d: float(d @ SIDE) ** 2 > 0.16 or float(d @ AXIS) > 0.2, 900)
FROTH = choose(13, 0.52, lambda d: abs(float(d @ AXIS)) < 0.93 and not (float(d @ AXIS) < -0.1 and float(d @ SIDE) ** 2 < 0.2), 1500)


def build(w):
    tongue(w)
    dangler(w)
    paste(w)
    for i, d in enumerate(DIGGERS):
        digger(w, d, line(d, (0.79, 3.0, 2.6, 3.9, 5.2, 0.4, 1.7, 4.4)[i]), i)
    for i, d in enumerate(FROTH):
        froth(w, d * (600 + 60 * (i % 4)), i)
    brush(w, W.unit(SIDE * 0.9 + AXIS * 0.25 + M * 0.35) * 760, W.unit(M * 0.9 - SIDE * 0.42), W.unit(AXIS + SIDE * 0.25 * -1))
    mirror(w, W.unit(-SIDE * 0.95 + AXIS * 0.1 + BACK * 0.1) * 740, W.unit(BACK * 0.9 + SIDE * 0.1), AXIS)
    sweet(w, W.unit(-SIDE * 0.7 + AXIS * 0.62 + M * 0.5))
    wire = []
    for e in (1, -1):
        for k in range(-9, 10):
            kind = "front" if abs(k) < 3 else "eye" if abs(k) == 3 else "back"
            gold = (e, k) in ((1, 5), (-1, -7))
            q = tooth(w, k * STEP * (1.0 if abs(k) < 4 else 1.04), e, kind, GOLD if gold else JADE, k)
            if e == 1 and abs(k) < 5:
                wire.append(q)
    w.part = "wire"
    w.rod(wire, 14, 14, 44, GOLD, normal=lambda p: AXIS, fill=0.95)
    for q in wire:
        w.add(q, W.frame(AXIS, W.unit(q)), (30, 16, 30), RUBY)
    w.part = "gum"
    for e in (1, -1):
        for j, (dl, r) in enumerate(((0.0, WALL - 66), (0.085, WALL - 44))):
            w.rod([at(e * (ARCH + 0.03 + dl), x) * r for x in np.linspace(-2.46, 2.46, 90)], 78, 46, 58, RUBY, normal=lambda p: p, fill=0.95)
    w.part = "lip"
    for g, team in ((0.03, RUBY), (0.10, GOLD)):
        w.rod([W.unit(M + SIDE * (0.62 + g) * math.cos(a) + AXIS * (0.27 + g) * math.sin(a)) * (WALL - 18) for a in np.linspace(0, math.tau, 41)[:-1]], 62, 46, 74, team, normal=lambda p: p, closed=True, fill=0.95)
    w.part = "throat"
    for k, r in enumerate((0.36, 0.45)):
        w.rod([W.unit(BACK + SIDE * r * math.cos(a) + AXIS * (r * 0.9 * math.sin(a) - 0.02)) * (WALL - 24 + 14 * k) for a in np.linspace(0, math.tau, 33)[:-1]], 58, 40, 72, (RUBY, GOLD)[k], normal=lambda p: p, closed=True, fill=0.95)
    w.part = "cheek"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 136)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not lips(d, 0.05) and not throat(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if FLOOR_CLEAR(d) and rest(d, 0.24, DIGGERS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not lips(x, 0.12) and not throat(x, 0.12) and 0.16 < abs(math.asin(float(np.clip(x @ AXIS, -1, 1)))) < 0.40 or abs(float(x @ AXIS)) > 0.8][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "handle", "bristle", "mirror", "hat", "pick")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


def look(p, q, fov=84):
    return eye(p, q, AXIS, fov)


SHOTS = {
    "whole": look(BACK * 230 + SIDE * 690 + AXIS * 110, M * 900 - SIDE * 160 + AXIS * 20, 92),
    "teeth": look(M * 560 - SIDE * 300 + AXIS * 60, SIDE * 700 + M * 700 + AXIS * 200),
    "back": look(SIDE * 640 - AXIS * 250 + M * 330, -AXIS * 660 + BACK * 200 + M * 60, 90),
    "brush": look(M * 420 + SIDE * 380 + AXIS * 500, SIDE * 800 + M * 120 + AXIS * 180),
    "digger": front(DIGGERS[1], 3.0, 560, 300, 530, 0),
    "dangler": look(BACK * 330 + SIDE * 420 + AXIS * 330, BACK * 900 + AXIS * 330),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Drop", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crab", "element": "Mass", "count": 4},
    {"species": "Shark", "element": "Time", "count": 4},
    {"species": "Minnow", "element": "Charge", "count": 4},
    {"species": "Mantid", "element": "Space", "count": 2},
    {"species": "Midge", "element": "Mass", "count": 2},
]
HIVES = []
