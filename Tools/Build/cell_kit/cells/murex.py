"""A Venus comb: a shell with the core inside its last whorl and a long straight snout armed with combs of spines.

The shell grew a third of a turn at a time. It rested at the end of each third and built a thick rib of spines there, so
every third is its own colour. The snout carries the same three combs down its whole length.
"""
import math

import numpy as np

import bodies as B
import detail as D
import world as W

KEY = "murex"
SEED = 72
NAME = "Venus Comb"
DESCRIPTION = "A shell that grew long combs of spines to keep hunters off. Run the aisle between two combs, turn in at the mouth, and circle the core inside the last whorl."
PARTS = {"nucleus": "Nautilus", "membrane": "Scales", "cytoplasm": ("Barb", "streams"),
         "sky": "Marbling"}
ORIGIN = {
    "maker": "a fallen sea snail: the shell stands, and its spines are still sharp",
    "today": "a hull is laid in rings (the first Nautilus cell) and never rests between them",
    "needs": "a creature whose shell grows in stages, with a rib of danger spines at the end of each",
}
AXIS = W.unit(np.array([0.42, 0.80, 0.43]))
_X, _Y = W.tangent_pair(AXIS)
APEX, DEEP, SHRINK, SLOPE = 1085.0, 1480.0, 0.60, 0.50
BASE = np.array([(-1130, 30), (-960, 40), (-800, 55), (-700, 84), (-625, 165), (-560, 330), (-470, 505), (-340, 650), (-190, 735), (-60, 800), (1100, 1200)], float)


def out(a):
    return _X * math.cos(a) + _Y * math.sin(a)


def level(q):
    return APEX - DEEP * SHRINK ** q


def whorl(a, z):
    """(which whorl, how far up it, 0 at the lower seam)."""
    q = math.log((APEX - z) / DEEP) / math.log(SHRINK) - (a % math.tau) / math.tau
    return math.floor(q), q - math.floor(q)


def radius(a, z):
    if z > APEX - 12:
        return 6.0
    _j, v = whorl(a, z)
    turn = SLOPE * (APEX - z) * (0.93 + 0.20 * math.sin(math.pi * v) ** 0.8)
    return min(turn, float(np.interp(z, BASE[:, 0], BASE[:, 1])))


def skin(a, z, up=0.0):
    return AXIS * z + out(a) * (radius(a, z) + up)


def mouth(a, z):
    """The way in: a tall drawn-out oval on one side."""
    x = (a - 0.42 + math.pi) % math.tau - math.pi
    return (x / 0.60) ** 2 + ((z + 215) / 330) ** 2


def shell(w):
    z = -1120.0
    row = 0
    while z < APEX - 20:
        mean = radius(1.0, z)
        dz = 40 if z < 200 else max(17, 40 * (APEX - z) / 880)
        slope = abs(radius(1.0, z + 12) - radius(1.0, z - 12)) / 24 if z < -100 else 0.5
        dz /= math.sqrt(1 + min(9, slope * slope))
        n = max(5, int(round(math.tau * mean / (46 if z < 200 else max(20, 46 * (APEX - z) / 880)))))
        for k in range(n):
            a = (k + 0.5 * (row % 2)) * math.tau / n
            if mouth(a, z) < 1 or (z < -600 and abs((a - 0.42 + math.pi) % math.tau - math.pi) < 0.55):
                continue
            x, y = skin(a + math.pi / n, z) - skin(a - math.pi / n, z), skin(a, z + dz / 2) - skin(a, z - dz / 2)
            j, v = whorl(a, z)
            third = int(3 * ((a / math.tau) % 1))
            cord = (v * 7) % 1 < 0.20 if z > -120 else (z / 92) % 1 < 0.24
            w.part = "shell" if z > -640 else "snout"
            w.plate(skin(a, z), np.cross(x, y), y, (np.linalg.norm(x) * 0.87, 6, min(70, np.linalg.norm(y)) * 0.86), W.BLUE if cord else W.TEAMS[(third + j) % 3])
        z += dz
        row += 1
    w.part = "lip"                                               # the mouth flares, and is scalloped
    for k in range(44):
        t = k * math.tau / 44
        a, z = 0.42 + 0.63 * math.cos(t), -215 + 345 * math.sin(t)
        a1, z1 = 0.42 + 0.63 * math.cos(t + 0.1), -215 + 345 * math.sin(t + 0.1)
        p, go = skin(a, z, 12), W.unit(skin(a1, z1, 12) - skin(a, z, 12))
        o = W.unit(out(a))
        away = W.unit(np.cross(go, o))
        w.plate(p + o * 24, away, o - away * 0.7, (39, 7, 58), W.BLUE if k % 4 == 0 else W.TEAMS[(k // 4) % 3])


def combs(w):
    for c in range(3):
        a = c * math.tau / 3 + 0.42 + math.pi / 3
        side = np.cross(AXIS, out(a))
        w.part = "rib"
        zs = np.linspace(-1100, 900, 90)
        w.rod([skin(a, z, 13) for z in zs], 30, 17, 33, lambda k, n, c=c: W.BLUE if k % 4 == 3 else W.TEAMS[c], normal=out(a))
        w.part = "spine"
        z, k = -1085.0, 0
        while z < 760:
            r = radius(a, z) + 16
            room = math.sqrt(max(0, 1158 ** 2 - (z + 40) ** 2)) - r
            long = min(room, 420 if z < -560 else 330) * (1.0 if k % 2 == 0 else 0.62)
            if long > 45:
                p = AXIS * z + out(a) * r
                hook = side * (0.34 if k % 2 == 0 else -0.30)    # long ones curl one way, short ones the other: a double comb
                P = B.bezier([p, p + out(a) * long * 0.55, p + out(a) * long * 0.97 + hook * long * 0.55 + AXIS * 26], 16)
                w.rod(P, 17, 15, 30, lambda i, n, c=c, k=k: W.BLUE if i % 5 == 0 else W.TEAMS[(c + (1 if k % 2 else 0)) % 3],
                      kind=lambda i, n: W.DANGER if i >= n - 3 else W.PLAIN, normal=AXIS, taper=lambda t: 1.15 - 0.72 * t)
                if k % 6 == 3:
                    w.sow(p + side * 34, W.unit(out(a) + side), W.LEDGE)
            z += 41 if z < -560 else 58
            k += 1


def dollars(w):
    """Sand dollars on the core: a disc, five petals and a hole at the middle, half of them tilted out of the sand."""
    rng = np.random.default_rng(SEED)
    for i, d in enumerate(D.scatter(rng, 44, 0.37)):
        x, y = W.tangent_pair(d)
        tilt = 0.55 if i % 4 == 0 else 0.0
        n = W.unit(d + x * tilt)
        y2 = W.unit(np.cross(n, x))
        x2 = np.cross(y2, n)
        big = (62, 44, 76)[i % 3]
        c = d * (452 + (26 if tilt else 0))
        w.part = "dollar"
        rim = 14 if big > 50 else 10
        w.ring(c, n, big, big * 0.30, 6, rim, lambda k, m, i=i: W.TEAMS[i % 3], face="axis")
        w.ring(c, n, big * 0.66, big * 0.26, 6, 10, lambda k, m, i=i: W.TEAMS[(i + 1) % 3] if k % 2 else W.BLUE, face="axis")
        for k in range(5):
            v = x2 * math.cos(k * math.tau / 5 + i) + y2 * math.sin(k * math.tau / 5 + i)
            w.plate(c + n * 8 + v * big * 0.36, n, v, (big * 0.17, 6, big * 0.44), W.BLUE)
        w.sow(c + x * big * 1.2, d, (W.BED, W.CLIMB)[i % 2])
    room = D.Room(w)
    w.part = "sand"                                              # and the sand combed round them
    for k, line in enumerate(D.streams(D.wander(SEED, 1.5), 0.115, seed=SEED)):
        for j, d in enumerate(line[::2]):
            p = W.unit(d) * 437
            if room.free(p, 17, 0) and j + 1 < len(line[::2]):
                w.plate(p, d, line[::2][j + 1] - d, (7, 6, 20), W.TEAMS[(k // 5) % 3] if k % 5 else W.BLUE)


def drilled(w):
    """What it ate: clam shells, each with one neat round hole, big enough to thread."""
    w.part = "clam"
    for i in range(9):
        a = (i % 3) * math.tau / 3 + 0.42 + (0.32 if i % 2 else -0.28)
        z = (-820, -470, 420)[i // 3] + 60 * math.sin(i * 2.3)
        c = AXIS * z + out(a) * (radius(a, z) + 235 if z > -600 else 420)
        if np.linalg.norm(c) > 1010:
            c *= 1010 / np.linalg.norm(c)
        n = W.unit(out(a + 1.1) + AXIS * 0.6 * math.sin(i))
        x, y = W.tangent_pair(n)
        for r in range(4, 9):
            m = 5 + r
            for k in range(m):
                t = (k + 0.5) / m * math.tau
                R = r * 14.5
                v = x * math.cos(t) + y * math.sin(t) * 0.84
                p = c + v * R + n * (40 - 0.0042 * R * R)
                w.plate(p, n + v * 0.011 * R, v, (math.tau * R / m * 0.80, 5, 13), W.BLUE if r % 3 == 0 else W.TEAMS[(i + r // 3) % 3])
        w.sow(c + n * 60, n, (W.WATER, W.BASKET)[i % 2])


def build(w):
    shell(w)
    combs(w)
    dollars(w)
    drilled(w)
    B.plots(w, W.BASKET, 6, air=(900, 1080))
    B.plots(w, W.WATER, 4, air=(900, 1080))


SHOTS = {
    "whole": {"pos": (out(0.42) * 1950 + out(2.0) * 700 + AXIS * 250).tolist(), "target": (-AXIS * 40).tolist(), "fov": 60},
    "aisle": {"pos": (out(0.42) * 420 - AXIS * 1010).tolist(), "target": (out(0.42) * 520 - AXIS * 150).tolist(), "fov": 88},
    "mouth": {"pos": (out(0.42) * 1060 - AXIS * 330).tolist(), "target": (out(0.7) * 480 - AXIS * 160).tolist(), "fov": 74},
    "inside": {"pos": (out(1.7) * 555 - AXIS * 130).tolist(), "target": (out(2.6) * 590 - AXIS * 60).tolist(), "fov": 95},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Reed", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BrainCoral", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BeardLichen", "element": "Space", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ammon", "Mass"), ("Ammon", "Time"), ("Copepod", "Charge"), ("Brittlestar", "Mass"), ("Clawfish", "Time"), ("Salp", "Space"))]
HIVES = []
