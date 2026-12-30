"""A leaf that cannot get wet, from close enough to see why.

The skin of a lotus leaf is all pegs, and every peg is furred with wax. Water cannot get down between them, so it stands on the tips, pulls itself into a
ball and rolls off, and dirt would rather go with the water than stay. Here one drop is halfway along a dip in the leaf: behind it the way is clean.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nothingsticks"
SEED = 941
NAME = "Nothing Sticks"
DESCRIPTION = "A lotus leaf from close to, all pegs furred with wax, and water that cannot wet it. One great drop is rolling down a dip that runs right round the core, taking the dirt with it. Follow the clean road up behind it and fly straight through the drop."
ORIGIN = {
    "maker": "a plant that lives in mud and is never seen to be dirty",
    "today": "whatever settles on a lifeform stays until something eats it",
    "needs": "a drop that rolls where the ground leads it, gathers loose prisms as it goes, and lets them fall when it bursts",
}
WATER, LEAF, GRIT = W.TEAMS
FLOOR = 428.0
TIP = 164.0                                                               # how tall a peg stands
A, B = 0.70, 0.30                                                         # the dip is a seam, like a tennis ball's: it closes on itself and never crosses
AT = 0.40                                                                 # how far round it the drop has rolled
BIG = 222.0


def go(p):
    return np.asarray(p, float)


def seam(t):
    a = math.tau * t
    return W.unit(np.array([A * math.cos(a) + B * math.cos(3 * a), A * math.sin(a) - B * math.sin(3 * a), 2 * math.sqrt(A * B) * math.sin(2 * a)]))


ROAD = np.array([seam(t) for t in np.linspace(0, 1, 721)[:-1]])


def off_road(d):
    """How far a direction lies from the dip, as an angle, and how far round the dip the nearest point is."""
    c = ROAD @ W.unit(d)
    i = int(np.argmax(c))
    return math.acos(min(1.0, c[i])), i / len(ROAD)


def swept(d, wide=0.36):
    a, t = off_road(d)
    return a < wide and t < AT


def tall(a):
    """The pegs are short along the dip and stand up out of it on both sides."""
    return TIP * (0.44 + 0.56 * min(1.0, max(0.0, a - 0.06) / 0.22) ** 1.4)


def peg(w, d, k, tall):
    """A blunt tower in three courses and a domed cap, furred with threads of wax."""
    x, y = W.tangent_pair(d)
    w.part = "peg"
    n = 8
    for z0, z1, r0, r1 in ((0.0, 0.30, 48, 37), (0.31, 0.64, 36.5, 33), (0.65, 0.91, 32.5, 19)):
        for i in range(n):
            a = math.tau * i / n + k
            o = x * math.cos(a) + y * math.sin(a)
            lo, hi = d * (FLOOR + tall * z0) + o * r0, d * (FLOOR + tall * z1) + o * r1
            w.plate((lo + hi) / 2, np.cross(hi - lo, np.cross(d, o)), hi - lo, (math.tau * (r0 + r1) / 2 / n * 0.97, 5, np.linalg.norm(hi - lo) * 0.98), LEAF)
    w.plate(d * (FLOOR + tall * 0.955), d, x, (29, 6, 29), LEAF)
    w.part = "wax"
    for i in range(6):
        a = 2.39996 * i + 2.4 * k
        o = x * math.cos(a) + y * math.sin(a)
        z = 0.62 + 0.055 * i
        w.plate(d * (FLOOR + tall * z) + o * (59 - 22 * z), np.cross(d, o), o + d * 0.55, (3.2, 3.2, 26), W.BLUE)


def spun(w, c, up, outline, tile, light, door=None, thick=5.0):
    """A skin of water spun about a line: courses of tiles, a window of light on one shoulder, and whatever doors it is given."""
    x, y = W.tangent_pair(up)
    q = W.resample(np.array([(r, z, 0.0) for r, z in outline]), tile)
    for j in range(len(q) - 1):
        (r0, z0, _), (r1, z1, _) = q[j], q[j + 1]
        r, z, long = (r0 + r1) / 2, (z0 + z1) / 2, math.hypot(r1 - r0, z1 - z0)
        n = max(4, round(math.tau * r / tile))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = x * math.cos(a) + y * math.sin(a)
            p, along = c + o * r + up * z, o * (r1 - r0) + up * (z1 - z0)
            if door and door(p):
                continue
            out = W.unit(np.cross(np.cross(up, o), along) * -1)
            if out @ (p - c) < 0:
                out = -out
            shine = W.unit(p - c) @ light
            w.plate(p, out, along, (math.tau * r / n * 0.90, thick, long * 0.90), W.BLUE if 0.86 < shine < 0.965 else WATER)


def ball(R, squash=1.0):
    """The outline of a drop standing on a dry leaf: a ball, a little flat where it rests."""
    v = np.linspace(0.02, math.pi - 0.02, 60)
    return [(R * math.sin(a) * (1 + 0.05 * (1 - squash)), -R * squash * math.cos(a) * (0.90 if a < math.pi / 2 else 1.0)) for a in v]


def lump(w, p, up, size, k):
    """A crumb of dirt: three slabs set through each other's corners, no two alike."""
    x, y = W.tangent_pair(up)
    for i in range(3):
        a = math.tau * i / 3 + k
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(p + o * size * 0.52 + up * size * 0.16 * math.sin(3 * a + k), W.unit(o + up * (0.6 - 0.5 * i)), np.cross(o, up) + up * 0.3 * math.cos(k + i),
                (size * (0.86 - 0.14 * i), size * 0.42, size * (0.95 + 0.12 * i)), GRIT)


def upside_down(w, c, up, R):
    """A drop is a lens: the leaf it stands on hangs from its roof, small and the wrong way up."""
    w.part = "picture"
    x, y = W.tangent_pair(up)
    for i in range(19):
        r, a = 0.60 * math.sqrt((i + 0.5) / 19), 2.39996 * i
        d = W.unit(up + (x * math.cos(a) + y * math.sin(a)) * r)
        w.plate(c + d * R * 0.80, x * math.cos(a) + y * math.sin(a), d, (R * 0.085, R * 0.085, R * 0.17), LEAF)
        w.plate(c + d * R * 0.68, x * math.cos(a) + y * math.sin(a), d, (R * 0.045, R * 0.045, R * 0.05), LEAF)


LIGHT = W.unit(np.array([0.35, 0.80, 0.48]))
ROLLER = seam(AT) * (FLOOR + TIP * 0.60 + BIG * 0.93)
WAY = W.unit(seam(AT + 0.004) - seam(AT - 0.004))


UP, ACROSS = np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0])
BOUNCE = [W.unit(UP * math.cos(0.36 * i) + ACROSS * math.sin(0.36 * i)) for i in range(-2, 3)]
LEAP = [(-UP, 930, 100), (W.unit(-UP + ACROSS * 0.62), 960, 74), (W.unit(-UP * 0.75 - np.array([0.0, 1.0, 0.0])), 930, 84)]


def standing():
    """Drops that have not gone yet, each clear of the dip and of its neighbours."""
    got = []
    for R in (176, 150, 132, 112, 96, 84, 72, 62, 54):
        best = None
        for d in W.fibonacci(260):
            gap = min([off_road(d)[0] * 700 - R - 105] + [math.acos(np.clip(d @ e, -1, 1)) * 700 - R - q - 40 for e, q in got + [(u, 100) for u in BOUNCE] + [(seam(AT), BIG)] + [(u, 150) for u, _h, _r in LEAP]])
            if gap > 0 and (best is None or gap < best[0]):
                best = (gap, d)
        if best:
            got.append((best[1], R))
    return got


STANDING = standing()


def shower(w):
    """The rest of the shower, all falling the one way, none of it here yet."""
    e = setting.Empty(w, W.unit(_U - WAY * 0.62 + _S * 0.45), 380)
    w.part = "rain"
    for k, p in enumerate(e.places(34, 95, 270)):
        R = min(42, 0.34 * float(e.clear(p)[0]))
        setting.drop(w, p, W.unit(-W.unit(p) * 0.9 + WAY * 0.4), R * (0.7 + 0.3 * ((k * 0.618) % 1)), WATER)


def build(w):
    rng = w.rng
    for k, d in enumerate(W.fibonacci(168)):
        a, _t = off_road(d)
        peg(w, d, k * 1.7, tall(a))
    shower(w)
    w.part = "vein"                                                       # the dip follows a vein
    w.rod(np.array([seam(t) for t in np.linspace(0, 1, 181)]) * (FLOOR - 5), 24, 8, 32, LEAF, normal=W.unit)

    w.part = "drop"
    spun(w, ROLLER, W.unit(ROLLER), ball(BIG, 0.96), 33, LIGHT, lambda p: abs(W.unit(p - ROLLER) @ WAY) > 0.80)
    upside_down(w, ROLLER, W.unit(ROLLER), BIG)
    w.part = "taken"                                                      # what it has picked up rides round on it
    for i, d in enumerate(W.fibonacci(84)):
        if abs(d @ WAY) < 0.76 and d @ W.unit(ROLLER) > -0.72 and i % 3:
            lump(w, ROLLER + d * (BIG + 13), d, 27 + 11 * math.sin(i * 1.9), i)
    for k, (d, R) in enumerate(STANDING):
        c = d * (FLOOR + TIP + R * 0.93)
        side = W.unit(np.cross(d, W.tangent_pair(d)[k % 2]) + d * 0.25)
        w.part = "drop"
        spun(w, c, d, ball(R, 0.96), 30 if R > 100 else 24, LIGHT, (lambda p, c=c, s=side: abs(W.unit(p - c) @ s) > 0.80) if R > 90 else None)
        if R > 90:
            upside_down(w, c, d, R)

    # one drop at five moments of a bounce, over the pole the dip never visits
    w.part = "bounce"
    R = 98.0
    v = np.linspace(0.03, math.pi - 0.03, 60)
    shapes = [
        (0, 330, [(R * math.sin(a), -R * math.cos(a)) for a in v]),
        (1, 20, [(R * 1.62 * math.sin(a) ** 0.72, -R * 0.36 * math.cos(a) + 16 * math.sin(a) ** 4) for a in v]),
        (2, 112, [(R * (0.62 + 0.30 * math.cos(a)) * math.sin(a) ** 0.8, -R * 1.36 * math.cos(a)) for a in v]),
        (3, 290, [(R * 0.86 * math.sin(a), -R * 1.24 * math.cos(a)) for a in v]),
        (4, 410, [(R * math.sin(a), -R * math.cos(a)) for a in v]),
    ]
    for i, high, outline in shapes:
        spun(w, BOUNCE[i] * (FLOOR + TIP + 20 + high), BOUNCE[i], outline, 25, LIGHT)

    # two that touched and leapt: when small drops join, the skin they save throws them off the leaf
    w.part = "leap"
    for d, high, r in LEAP:
        g = W.tangent_pair(d)[0]
        out = [(max(3.0, r * math.sqrt(max(0.0, 1 - min(abs(z - 0.86), abs(z + 0.86)) ** 2)) if abs(abs(z) - 0.86) < 1 else 3.0), r * z) for z in np.linspace(-1.85, 1.85, 70)]
        out = [(max(q, r * 0.55) if abs(z) < 0.5 * r else q, z) for q, z in out]
        spun(w, d * high, g, out, 25, LIGHT)

    w.part = "dirt"
    for k, d in enumerate(W.fibonacci(168)):                               # it lodges among the wax near the tips, and never on the road behind
        a, t = off_road(d)
        if a < 0.40 and t < AT + 0.06:
            continue
        x, y = W.tangent_pair(d)
        for i in range(4 if k % 3 else 3):
            q = 1.9 * k + math.tau * i / 4
            o = x * math.cos(q) + y * math.sin(q)
            z = 0.50 + 0.17 * i
            lump(w, d * (FLOOR + tall(a) * z) + o * (62 - 30 * z), W.unit(d + o), 21 + 15 * rng.random(), k + i)
    n = 0
    for d in W.fibonacci(900)[::7]:
        if n < 24 and min(np.linalg.norm(d - e) for e in W.fibonacci(168)) * FLOOR > 62:
            w.sow(d * (FLOOR + 6), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[n // 2 % 4])
            n += 1
    land.first(w, "wax", "picture", "taken", "drop", "bounce", "leap")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = go(up).round(3).tolist()
    return s


_U = W.unit(ROLLER)
_S = np.cross(_U, WAY)
_D, _R = STANDING[0]
SHOTS = {
    "whole": eye(W.unit(_U - WAY * 0.62 + _S * 0.45) * 1150, _U * 380, 98, _U),
    "road": eye(seam(AT - 0.125) * 700, ROLLER - _U * 70, 88, seam(AT - 0.125)),
    "inside": eye(ROLLER - WAY * 140 - _U * 60, ROLLER + WAY * 80 + _U * 80, 104, _U),
    "bounce": eye(np.array([0, -900, 760]), np.array([0, 60, 740]), 104, (0, 0, 1)),
    "between": eye(_D * 505 + W.tangent_pair(_D)[0] * 330, _D * 660, 98, _D),
}
PARTS = {"nucleus": "Bud", "membrane": "Riceterraces", "cytoplasm": ("Tadpole", "even"), "sky": "Umbrellas"}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WaterStrider", "Time"), ("TreeFrog", "Charge"), ("Dragonfly", "Mass"), ("Backswimmer", "Space"))]
HIVES = []
