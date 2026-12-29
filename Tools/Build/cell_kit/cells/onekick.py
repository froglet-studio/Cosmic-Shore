"""An earthstar on tiptoe in the leaf litter, and the first drop of rain has just hit it.

It came up as a ball. Then the thick outer skin split into rays, folded back and pushed, until the whole thing stood off the ground on its points, with a
paper bag of spores on top. The bag has one small hole. Anything that lands on the bag is a bellows: a drop of rain will do.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onekick"
SEED = 887
NAME = "One Drop of Rain"
DESCRIPTION = "An earthstar stands on the tips of its rays with the core in its paper bag of spores, and the first raindrop has just landed. Run the arcade underneath between the legs, slip in through a tear in the bag, and go up the hole at the top with ten million spores."
ORIGIN = {
    "maker": "a fungus that lets the rain do the work, with a skin that opens when it is wet and lifts the rest up into the wind",
    "today": "the fungi here glow and stand; nothing they carry leaves them",
    "needs": "a plant that answers a knock: strike it and it throws out a cloud that settles and starts others",
}
UP = W.unit(np.array([-0.10, 0.14, 0.985]))
EX, EY = W.tangent_pair(UP)
RAYS = 9
BAG = 462.0


def go(p):
    return np.asarray(p, float)


def at(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


HIT = 5.35                                                               # the side the drop lands on


def bag(w):
    """The paper bag: rows of soft tiles, torn open in four long windows, pushed in where the drop has struck, with a ruffed beak on top."""
    rows = 23
    for i in range(rows):
        lat = math.radians(-44 + 121 * (i + 0.5) / rows)
        m = int(math.tau * BAG * math.cos(lat) / 45)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            wave = math.cos(4 * a + 0.9 * math.sin(3 * lat) + 0.5)
            if wave > 0.72 - 0.45 * math.cos(lat * 1.6) and -0.55 < lat < 0.95:
                continue
            d = at(a, math.cos(lat), math.sin(lat))
            to = d @ at(HIT, math.cos(0.72), math.sin(0.72))
            r = BAG + 10 * math.sin(9 * a) * math.cos(lat) + (26 if 0.86 < to < 0.945 else 0)
            w.part = "bag"
            edge = wave > 0.72 - 0.45 * math.cos(lat * 1.6) - 0.17 and -0.6 < lat < 1.0
            w.plate(go(d * r), go(d + 0.12 * W.unit(np.cross(d, UP)) * math.sin(9 * a)), go(-at(a, math.sin(lat), -math.cos(lat))),
                    (math.tau * BAG * math.cos(lat) / m * 0.92, 11, BAG * math.radians(121) / rows * 0.92), W.BLUE if edge else W.TEAMS[2])
    m = 30                                                               # the beak: pleats that draw in to a hole a ship can use
    for i in range(6):
        s = (i + 0.5) / 6
        r, h = 112 - 48 * s + 26 * s ** 4, 452 + 128 * s
        for j in range(m):
            a = math.tau * j / m
            w.part = "beak"
            w.plate(go(at(a, r + (5 if j % 2 else -5), h)), go(at(a, 1, 0.42)), go(at(a, -0.42, 1)), (math.tau * r / m * 0.86, 9, 22), W.TEAMS[1] if j % 2 else W.TEAMS[2])


def limb(a, s):
    """The line down the middle of a ray: out from under the bag, up a little, over, and down on to its point."""
    r = 250 + 690 * s ** 0.92 - 40 * s ** 4
    h = -455 + 150 * math.sin(math.pi * min(1, s * 1.05) * 0.62) - 505 * s ** 2.7
    return at(a, r, h)


def rays(w, rng):
    """Nine rays of thick skin, cracked across where they bent, dark underneath."""
    n = 25
    for k in range(RAYS):
        a = math.tau * k / RAYS + 0.05 * math.sin(k * 5)
        side = at(a + math.pi / 2, 1, 0)
        for i in range(n):
            s = (i + 0.5) / n
            c = limb(a, s)
            t = W.unit(limb(a, s + 0.01) - limb(a, s - 0.01))
            up = W.unit(np.cross(t, side))
            up = up if up @ UP > 0 or s > 0.8 and up @ at(a, 1, 0) > 0 else -up
            step = np.linalg.norm(limb(a, s + 0.5 / n) - limb(a, s - 0.5 / n))
            wide = min(math.tau * np.linalg.norm(c - UP * (c @ UP)) / RAYS * 0.47, 262 * (1 - s) ** 0.72 + 6)
            m = max(1, int(round(2 * wide / 44)))
            crack = i % 5 == 4 and 0.12 < s < 0.9
            for j in range(m):
                v = (2 * (j + 0.5) / m - 1)
                p = c + side * wide * v
                curl = up + side * v * 0.42
                lift = -34 * v * v * (1 - s)
                if not crack or abs(v) > 0.72:
                    w.part = "ray"
                    w.plate(go(p + up * (16 + lift)), go(curl), go(t), (2 * wide / m * 0.92, rng.uniform(15, 24), step * 0.9), W.TEAMS[1])
                if i % 2 == 0 and s < 0.94:
                    w.part = "underside"
                    w.plate(go(p + up * (-16 + lift)), go(-curl), go(t), (2 * wide / m * 0.8, 9, step * 1.82), W.BLUE)
    m = 40                                                               # the collar the bag sits in
    for i in range(3):
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w.part = "collar"
            w.plate(go(at(a, 372 - 58 * i, -352 - 34 * i)), go(at(a, 0.6, 0.8)), go(at(a, 0.8, -0.6)), (math.tau * (372 - 58 * i) / m * 0.9, 16, 58), W.TEAMS[1])


def smoke(w, rng):
    """The puff: strands that leave the hole together, swell, and roll over outward into a cap that is already coming apart."""
    for k in range(20):
        pts = []
        lean = (0.62, 1.0, 1.32)[k % 3] + 0.1 * math.sin(k * 2.3)
        for s in np.linspace(0, 1, 90):
            a = math.tau * k / 20 + 2.6 * s + 0.22 * math.sin(11 * s + k * 2.1)
            if s < 0.45:
                q = s / 0.45
                r, h = 34 + 20 * (k % 3) * q + 40 * q ** 1.6, 596 + 270 * q
            else:
                q = (s - 0.45) / 0.55
                th = 4.9 * q
                ro = 116 * (1 - 0.42 * q) * lean
                r, h = 74 + 20 * (k % 3) + ro - ro * math.cos(th) + 70 * q, 866 + ro * math.sin(th)
            p = at(a, r, h)
            L = np.linalg.norm(p)
            pts.append(go(p * min(1, 1152 / L)))
        w.part = "smoke"
        w.rod(pts, 19, 17, 21, W.TEAMS[0] if k % 5 else W.BLUE, taper=lambda s: 0.5 + 0.95 * math.sin(math.pi * min(1, s * 0.85 + 0.03)))
    for k in range(330):                                                 # loose spores drifting down round it
        q = rng.uniform(0, 1)
        p = at(rng.uniform(0, math.tau), 260 + 620 * q ** 0.7, 960 - 620 * q + rng.normal(0, 70))
        L = np.linalg.norm(p)
        p = p * min(1, 1140 / L)
        n = W.unit(rng.normal(size=3))
        w.part = "spore"
        size = rng.uniform(11, 22)
        w.plate(go(p), go(n), go(np.cross(n, UP + 0.01)), (size, size * 0.8, size), W.TEAMS[0])


def rain(w):
    """The drop that did it, flattening on the bag, and two more on their way."""
    d = at(HIT, math.cos(0.72), math.sin(0.72))
    x, y = W.tangent_pair(d)
    for i in range(4):
        ro, hi, n = ((34, 34, 7), (66, 27, 13), (98, 15, 18), (124, 40, 22))[i]
        for j in range(n):
            e = math.tau * (j + 0.5 * (i % 2)) / n
            o = x * math.cos(e) + y * math.sin(e)
            w.part = "drop"
            w.plate(go(d * (BAG + 8 + hi) + o * ro), go(d + o * (0.25 * i if i < 3 else -1.0)), go(o + d * (0.0 if i < 3 else 1.0)), (math.tau * ro / n * 0.88, 9, 29), W.TEAMS[0])
    for j in range(11):                                                  # the crown it throws up, one thread and one bead to a point
        e = math.tau * j / 11
        o = x * math.cos(e) + y * math.sin(e)
        w.part = "drop"
        for q in range(4):
            w.plate(go(d * (BAG + 62 + 27 * q) + o * (132 + 9 * q)), go(o), go(d + o * 0.33), (15 - 3 * q, 8, 24), W.TEAMS[0])
        c = d * (BAG + 184) + o * 176
        for n in W.fibonacci(9):
            w.plate(go(c + n * 14), go(n), go(np.cross(n, UP + 0.01)), (11, 6, 11), W.TEAMS[0])
    for a, r, h, size in ((HIT + 1.5, 800, 620, 40), (HIT - 1.7, 850, 520, 36), (HIT + 2.5, 780, 640, 44), (HIT + 3.6, 900, 360, 38)):
        c = at(a, r, h)
        for i in range(10):
            s = (i + 0.5) / 10
            ro = size * math.sin(math.pi * s ** 1.45) * 1.0
            m = max(4, int(math.tau * ro / 24))
            for j in range(m):
                e = math.tau * (j + 0.5 * (i % 2)) / m
                o = at(e, 1, 0)
                w.part = "drop"
                w.plate(go(c + o * ro + UP * size * (2.5 * (1 - s) - 1.1)), go(o + UP * 0.9 * math.cos(math.pi * s ** 1.45)), go(np.cross(UP, o)), (size * 0.25, 7, math.tau * ro / m * 0.88), W.TEAMS[0])


def litter(w, rng):
    """Last year's leaves, each a folded blade with its midrib, lying anyhow in the hollow under the star."""
    laid = []
    for _ in range(900):
        if len(laid) >= 74:
            break
        a, r = rng.uniform(0, math.tau), 800 * math.sqrt(rng.uniform(0, 1))
        p = at(a, r, -math.sqrt(max(0, 1085 ** 2 - r * r)) + rng.uniform(0, 34))
        size = rng.uniform(78, 128)
        if any(np.linalg.norm(p - o) < 0.72 * (size + b) for o, b in laid):
            continue
        laid.append((p, size))
        n = W.unit(-p + rng.normal(0, 190, 3))
        x, y = W.tangent_pair(n)
        e = rng.uniform(0, math.tau)
        f, g = x * math.cos(e) + y * math.sin(e), y * math.cos(e) - x * math.sin(e)
        team = W.BLUE if len(laid) % 3 else W.TEAMS[2]
        rib = [p + f * size * (2 * s - 1) + n * (16 * math.sin(math.pi * s)) for s in np.linspace(-0.12, 1, 12)]
        w.part = "leaf"
        w.rod([go(q) for q in rib], 9, 9, 34, W.TEAMS[2], normal=lambda q, n=n: n)
        for i in range(7):
            s = (i + 0.5) / 7
            wide = size * 0.52 * math.sin(math.pi * s ** 0.8) * (1.0 if i % 2 else 0.8)
            for sg in (1, -1):
                c = p + f * size * (2 * s - 1) + g * sg * (wide * 0.5 + 6) + n * (16 * math.sin(math.pi * s) + wide * 0.16)
                w.part = "leaf"
                w.plate(go(c), go(n - g * sg * 0.34), go(g * sg + f * 0.55 + n * 0.34), (size * 0.25, 7, wide), team)
        if len(laid) % 4 == 0:
            w.sow(go(p + n * 40), go(n), (W.BED, W.WATER)[len(laid) // 4 % 2])


def more(w):
    """It was the first drop. Here are the others."""
    e = setting.Empty(w, at(4.9, 1110, 150), 420)
    w.part = "rain"
    for k, p in enumerate(e.places(60, 84, 215)):
        R = min(44, 0.35 * float(e.clear(p)[0]))
        setting.drop(w, p, -UP + 0.12 * W.unit(p), R * (0.7 + 0.3 * ((k * 0.618) % 1)), W.TEAMS[0])


def build(w):
    rng = np.random.default_rng(SEED)
    bag(w)
    rays(w, rng)
    smoke(w, rng)
    rain(w)
    litter(w, rng)
    for k in range(RAYS):
        a = math.tau * k / RAYS
        w.sow(go(limb(a, 0.42) + UP * 40), go(UP), W.LEDGE)
        w.sow(go(limb(a + math.pi / RAYS, 0.2) - UP * 60), go(-UP), W.CLIMB)
    more(w)
    land.first(w, "drop", "beak", "bag", "smoke", "collar", "ray", "leaf")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(at(4.9, 1110, 150), at(4.9, 0, 0), 116),
    "arcade": eye(at(0.35, 560, -640), at(1.2, 560, -600), 104),
    "beak": eye(at(4.2, 520, 640), at(0, 0, 690), 100),
    "drop": eye(at(HIT + 0.25, 860, 660), at(HIT, 330, 330), 84),
    "litter": eye(at(2.6, 900, -520), at(5.6, 260, -520), 104),
}
PARTS = {"nucleus": "Caps", "membrane": "Toadstools", "cytoplasm": ("Buzzerbeater", "clumps"), "sky": "Croakers"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Earthstar", "element": "Space", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Time"), ("VelvetWorm", "Charge"), ("Weevil", "Mass"), ("Hedgehog", "Space"))]
HIVES = []
