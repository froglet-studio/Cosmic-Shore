"""A pitcher plant with the core in its belly: a jug two thousand units tall, ribbed lip, leaning lid and all.

The wall is laid in level courses between branching veins. High on it are the clear windows that fool a fly into
climbing the wrong way. A pilot comes in over the lip, past the down-pointing hairs, and circles the core in the belly.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W

KEY = "pitcher"
SEED = 61
NAME = "Pitcher"
DESCRIPTION = "The core has fallen into a giant pitcher plant. Drop in over the ribbed lip, dodge the hairs in the throat, circle the belly, and find one of the clear windows to get out."
PARTS = {"nucleus": "Bud", "membrane": "Veins", "cytoplasm": ("Dust", "streams"),
         "sky": "Hearth"}
ORIGIN = {
    "maker": "a pitcher plant that grew up round the core and took it for a meal",
    "today": "threat flora sting or snap at what comes near (Snap Trap, Physarum) and feed on what they kill",
    "needs": "a plant whose body is a room: what stays inside it too long is slowly eaten",
}
AXIS = W.unit(np.array([0.30, 0.90, 0.31]))
_U, _V = W.tangent_pair(AXIS)
LOW, HIGH = -960.0, 742.0
Z = (-985, -900, -760, -560, -300, 0, 260, 480, 640, 742)
RAD = (40, 150, 330, 500, 620, 650, 590, 490, 462, 505)


def bore(z):
    return float(np.interp(z, Z, RAD)) if not hasattr(z, "__len__") else np.interp(z, Z, RAD)


_curve = G.smooth(np.column_stack([Z, RAD, np.zeros(len(Z))]), 400)


def radius(z):
    return float(np.interp(z, _curve[:, 0], _curve[:, 1]))


def wall(a, z, out=0.0):
    """The jug is a little flat in front and leans back as it rises."""
    r = radius(z) + out
    r *= 1 + 0.025 * math.cos(2 * a)
    lean = 46 * math.sin((z + 300) / 700)
    return AXIS * z + _U * (r * math.cos(a) - lean) + _V * r * math.sin(a)


VEINS = 24


def window(a, z):
    """Clear panes high on the back and sides, between the veins."""
    if not 130 < z < 640:
        return False
    k = a / math.tau * VEINS
    row = int((z - 130) // 128)
    x = (k + 0.5 * (row % 2)) % 1.0 - 0.5
    y = ((z - 130) / 128) % 1.0 - 0.5
    front = math.cos(a) > 0.80
    return not front and (x / 0.36) ** 2 + (y / 0.40) ** 2 < 1


DOORS = [(1.9, -120), (3.4, -260), (4.7, -60)]


def door(a, z):
    return any(math.hypot(((a - b + math.pi) % math.tau - math.pi) * radius(z), z - y) < 112 for b, y in DOORS)


def body(w):
    w.part = "vein"
    for k in range(VEINS):                                       # veins stand proud and fork toward the lip
        a = k * math.tau / VEINS
        run = [wall(a + 0.025 * math.sin(z / 90 + k), z, 7) for z in np.linspace(-880 if k % 2 == 0 else -520, 735, 70) if not door(a, z)]
        cuts = [0] + [i for i in range(1, len(run)) if np.linalg.norm(run[i] - run[i - 1]) > 90] + [len(run)]
        for i, j in zip(cuts, cuts[1:]):
            if j - i > 3:
                w.rod(run[i:j], 13, 7, 32, W.BLUE if k % 4 == 0 else W.TEAMS[(k // 2) % 3], normal=lambda p: p - AXIS * float(p @ AXIS))
    w.part = "wall"
    z = -930.0
    j = 0
    while z < 738:
        r = radius(z)
        slope = (radius(z + 10) - radius(z - 10)) / 20
        tall = 40.0 if z < 120 else 32.0
        dz = tall / math.sqrt(1 + slope * slope)
        n = VEINS * max(1, round(math.tau * r / (52 if z < 120 else 40) / VEINS))
        for k in range(n):
            a = (k + 0.5) * math.tau / n
            zz = z + dz / 2
            if door(a, zz) or window(a, zz):
                continue
            x, y = wall(a + math.pi / n, zz) - wall(a - math.pi / n, zz), wall(a, zz + dz / 2) - wall(a, zz - dz / 2)
            f = a / math.tau * VEINS + 0.5                       # it fills in stages: one colour to a stage, meeting in pointed tips between the veins
            dip = abs(f % 1 - 0.5) * 150
            turn = (zz > 150 + dip) + (zz > -330 + dip) + (zz > -700 + dip)
            dom = W.BLUE if j % 11 == 5 and k % 3 == 1 else W.TEAMS[turn % 3]
            w.plate(wall(a, zz), np.cross(x, y), x, (np.linalg.norm(y) * 0.84, 4, np.linalg.norm(x) * 0.84), dom)
        z += dz
        j += 1
    w.part = "frame"
    for b, y in DOORS:                                           # a torn door has a healed rim
        ring = [wall(b + 124 * math.cos(q) / radius(y), y + 124 * math.sin(q), 5) for q in np.linspace(0, math.tau, 40, endpoint=False)]
        w.rod(ring, 12, 9, 26, W.BLUE, closed=True, normal=wall(b, y) - AXIS * y)


def lip(w):
    """The rolled rim: a hundred ribs, each bent over it, ending in a tooth that points down the throat."""
    w.part = "lip"
    n = 96
    for k in range(n):
        a = k * math.tau / n
        o = W.unit(wall(a, 742) - AXIS * float(wall(a, 742) @ AXIS) + _U * 40)
        c = wall(a, 742, 34)
        rise = 26 * math.cos(a) + 12 * math.cos(3 * a)
        pts = []
        for q in np.linspace(-0.35, 1.0, 9):
            b = q * math.pi * 1.12
            pts.append(c + o * (52 * -math.cos(b)) * -1 * -1 + AXIS * (rise + 44 * math.sin(b)))
        w.rod(pts, 24, 6, 27, W.TEAMS[(k // 8) % 3] if k % 8 else W.BLUE, normal=lambda p, c=c, rise=rise: p - c - AXIS * rise, fill=0.88)
        if k % 2 == 0:
            root = wall(a, 700, -8)
            w.plate(root - o * 13 - AXIS * 20, np.cross(AXIS, o), -AXIS - o * 0.45, (6, 5, 44), W.BLUE, W.DANGER)
    w.part = "hair"
    for row in range(3):                                         # below them, rows of soft hairs, not dangerous
        for k in range(56):
            a = (k + 0.5 * (row % 2)) * math.tau / 56
            if window(a, 600 - 62 * row):
                continue
            p = wall(a, 640 - 66 * row, -9)
            o = W.unit(p - AXIS * float(p @ AXIS))
            w.plate(p - o * 9 - AXIS * 13, np.cross(AXIS, o), -AXIS - o * 0.7, (3.5, 3.5, 26), W.TEAMS[(k + row) % 3])


def wings(w):
    """Two fringed wings down the front, a ladder for whatever crawls."""
    w.part = "wing"
    for m in (-1, 1):
        base = [(m * 0.20, z) for z in np.linspace(-800, 660, 44)]
        P = [wall(a, z, 12) for a, z in base]
        out = [W.unit(p - AXIS * float(p @ AXIS) + _V * m * 90) for p in P]
        wide = [96 * math.sin(math.pi * (0.10 + 0.80 * i / 43)) for i in range(44)]
        w.rod([p + o * q for p, o, q in zip(P, out, wide)], 9, 6, 30, W.BLUE, normal=_V)
        for i in range(44):
            w.rod([P[i] + out[i] * wide[i] * q for q in (0.08, 0.5, 0.92)], 22, 3.5, 42, W.TEAMS[(i // 5) % 3], normal=np.cross(out[i], AXIS))
            if i % 2 and wide[i] > 40:
                w.plate(P[i] + out[i] * (wide[i] + 24), _V, out[i] + AXIS * 0.35 * math.sin(i), (4.5, 3.5, 34), W.TEAMS[(i // 5 + 1) % 3])
        for i in range(6, 42, 7):
            w.sow(P[i] + out[i] * (wide[i] + 8), out[i], W.LEDGE)


def lid(w):
    """A heart-shaped leaf on a neck behind the lip, veined, leaning over the mouth without closing it."""
    w.part = "lid"
    root = wall(math.pi, 742, 70)
    for m in (-1, 0, 1):                                         # the neck it stands on
        w.rod([wall(math.pi + m * 0.16 * (1 - q), 560 + 182 * q, 26 + 34 * q) if q < 1 else root + AXIS * 55 for q in np.linspace(0, 1, 9)], 20, 12, 28, W.BLUE if m == 0 else W.TEAMS[m], normal=_V)
    at = lambda v: root + AXIS * (60 + 165 * math.sin(v * 1.9)) + _U * (-40 + 860 * v ** 1.15)
    for i in range(21):
        v = (i + 0.5) / 21
        c, go = at(v), W.unit(at(v + 0.02) - at(v - 0.02))
        half = 420 * math.sin(math.pi * min(1, 0.13 + 0.80 * v)) ** 0.75
        n = int(half / 40)
        up = np.cross(go, _V)
        up = up if up @ AXIS > 0 else -up
        w.plate(c + up * 6, up, go, (16, 8, 44), W.BLUE)
        for m in (-1, 1):
            for k in range(n):
                x = (k + 0.75) * 40
                p = c + _V * m * x - up * (x / 420) ** 2 * 90 - go * x * 0.16
                if np.linalg.norm(p) > 1160:
                    continue
                w.plate(p, up + _V * m * x / 640, _V * m - go * 0.16, (37, 4, 34), W.BLUE if (i + k) % 5 == 2 else W.TEAMS[(k // 3 + (1 if m > 0 else 0)) % 3])
        if i % 3 == 1:
            w.sow(c - up * 12, -up, W.WATER)
            w.sow(c + up * 14, up, W.LEDGE)


def build(w):
    lip(w)
    lid(w)
    body(w)
    wings(w)
    w.part = "stem"                                              # the tendril it hangs by, curling under
    G.loft(w, [wall(0, -925) * 0 + AXIS * (-930 - 60 * t) + _U * (170 * t ** 1.4) for t in np.linspace(0, 1, 16)], np.linspace(44, 20, 16), lambda i, k, m, n: W.TEAMS[i % 3], step=20, pane=20, thick=4)
    w.part = "pool"                                              # the pool it drowns them in, rippling round the core, with two gaps to dive through
    for i in range(11):
        r = 285 + 29 * i
        n = int(math.tau * r / 44)
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            if abs((a % math.pi) - 1.5) < 0.42 or math.sin(5 * a + i * 0.9) > 0.86:
                continue
            o = _U * math.cos(a) + _V * math.sin(a)
            slope = math.cos(i * 1.25 + 3 * a)
            w.plate(AXIS * (-335 + 13 * math.sin(i * 1.25 + 3 * a)) + o * r, AXIS - o * 0.45 * slope, np.cross(AXIS, o), (24, 4, 37), W.BLUE if slope > 0.8 else W.TEAMS[(int(a / math.tau * 9) + i // 4) % 3])
    w.part = "gland"                                             # rings of glands on the inside, each a bud in a collar
    for k in range(84):
        a, z = k * W.GOLDEN, -560 + 7.6 * k
        if door(a, z) or window(a, z):
            continue
        p = wall(a, z, -7)
        o = W.unit(AXIS * float(p @ AXIS) - p)
        w.ring(p + o * 5, o, 15, 7, 5, 6, W.TEAMS[k % 3])
        w.add(p + o * 14, W.frame(o, AXIS), (10, 10, 20), W.BLUE)
    w.part = "drop"                                              # beads of nectar under the lip
    for k in range(24):
        a = (k + 0.5) * math.tau / 24
        w.add(wall(a, 700 - 14 * (k % 3), 34), W.frame(AXIS, wall(a, 700)), (13, 13, 18), W.BLUE)
    for k in range(30):
        a, z = k * W.GOLDEN, -620 + 34 * k
        if door(a, z) or window(a, z):
            continue
        p = wall(a, z, -12)
        o = p - AXIS * float(p @ AXIS)
        w.sow(p, -o, (W.BASKET, W.WATER)[k % 2])
        w.sow(wall(a + 0.3, z, 12), o, W.BED)
    for k, d in enumerate(W.fibonacci(26)):
        w.sow(d * 424, d, W.CLIMB if k % 2 else W.BASKET)
    C = W.TEAMS[2]
    D.paint(w, vein=W.BLUE, lip=C, lid=W.TEAMS[0], pool=W.TEAMS[1], stem=C, gland=C)


SHOTS = {
    "whole": {"pos": (_U * 1900 + _V * 1300 + AXIS * 820).tolist(), "target": (AXIS * 60).tolist(), "fov": 54},
    "mouth": {"pos": (_U * 900 + AXIS * 1130 + _V * 200).tolist(), "target": (AXIS * 560 - _U * 80).tolist(), "fov": 72},
    "belly": {"pos": (_V * 515 + AXIS * 60).tolist(), "target": (-_U * 520 + AXIS * 230).tolist(), "fov": 90},
    "windows": {"pos": (-_U * 1150 + AXIS * 330 + _V * 420).tolist(), "target": (AXIS * 330).tolist(), "fov": 62},
}
FLORA = [
    {"species": "Trumpet", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 1.2},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.1},
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.6},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Beetle", "Time"), ("Wisp", "Charge"), ("Tadpole", "Time"), ("Beetle", "Space"), ("Spore", "Mass"))]
HIVES = []
