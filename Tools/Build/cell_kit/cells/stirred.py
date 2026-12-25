"""One speck of the light you see when an oar goes into the sea at night.

It is a single cell in a suit of armour. The plates are cut to fit and do not overlap, and there are two grooves between them, one round the waist and one
down the front, and a whip lies in each: the first beats round and round in its groove like a wave in a ditch and spins it, the second pushes. It has three
horns so as to sink slowly. When something jostles it, it flashes, once, for a tenth of a second, and nobody is quite sure who it is telling.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stirred"
SEED = 1061
NAME = "Someone Stirred the Sea"
DESCRIPTION = "The thing that lights up when you put your hand in the sea at night, and it is one cell in a suit of armour, with the core inside. There is a groove round its waist with a whip rippling in it, and it makes a fine racetrack. Something has just gone by in the dark, and you can see where, because everyone it touched is lit."
ORIGIN = {
    "maker": "a drifter that dressed for being eaten and then learned to shout",
    "today": "a creature that is touched does nothing until it is broken",
    "needs": "a lifeform that lights up when it is brushed against, and lights its neighbours",
}
WHIP, ARMOUR, LIGHT = W.TEAMS
UP = np.array([0.0, 0.0, 1.0])
LIP = 92.0                                                                # the groove is this far either side of the middle


def girth(z):
    """The suit: a cone drawn up into a horn above, a deep bowl below."""
    if z >= 0:
        t = min(z / 1130, 1)
        return 640 * (1 - t) ** 1.0 * (0.42 + 0.58 * math.exp(-(t / 0.42) ** 2.4)) + 30
    t = min(-z / 560, 1)
    return 650 * math.sqrt(max(1 - 0.62 * t ** 2.6, 0.02))


def plates(rng, half, n):
    """Where the middles of the plates are, on one half."""
    out = [np.array([0, 0, 1.0])] if half < 0 else []
    for row, (lat, k) in enumerate(((0.34, 6), (0.86, 5)) if half > 0 else ((0.30, 6), (0.86, 4))):
        for i in range(k):
            q = math.tau * (i + 0.5 * row) / k + 0.12 * rng.normal()
            out.append(np.array([math.cos(q) * math.cos(lat), math.sin(q) * math.cos(lat), math.sin(lat)]))
    return [np.array([p[0], p[1], p[2] * half]) for p in out]


def small(w, c, ax, r, lit):
    """One of the others, whole, and lit or not."""
    ax = W.unit(ax)
    x, y = W.tangent_pair(ax)
    dom = LIGHT if lit else ARMOUR
    for h, f, tilt in ((0.95, 0.30, 0.25), (0.42, 0.78, 0.7), (-0.42, 0.84, -0.5), (-0.82, 0.42, -1.2)):
        n = max(int(9 * f), 4)
        for i in range(n):
            q = math.tau * (i + (0.5 if h > 0 else 0)) / n
            o = x * math.cos(q) + y * math.sin(q)
            nrm = W.unit(o + ax * tilt)
            w.plate(c + ax * h * r + o * f * r, nrm, W.unit(ax - nrm * (nrm @ ax)), (math.tau * f * r / n * 0.88, r * 0.14, r * 0.48), dom)
    for i in range(10):
        q = math.tau * i / 10
        o = x * math.cos(q) + y * math.sin(q)
        w.plate(c + o * r * 0.96, ax, np.cross(ax, o), (r * 0.20, r * 0.12, r * 0.52), W.BLUE)
    w.rod(np.array([c + ax * r * 1.15, c + ax * r * 2.05]), r * 0.24, r * 0.24, r * 0.32, dom, fill=0.95, taper=lambda s: 1.2 - 0.7 * s)
    for e in (-1, 1):
        w.rod(np.array([c - ax * r * 0.95 + x * e * r * 0.42, c - ax * r * 1.35 + x * e * r * 0.75, c - ax * r * 1.8 + x * e * r * 0.80]), r * 0.22, r * 0.22, r * 0.32, dom, fill=0.95, taper=lambda s: 1.2 - 0.7 * s)


def build(w):
    rng = w.rng
    for half in (1, -1):
        cells = plates(rng, half, 0)
        z, m = LIP + 34, 0
        while z < (1110 if half > 0 else 545):
            r = girth(half * z)
            slope = (girth(half * z + 3) - girth(half * z - 3)) / 6
            step = 43 / math.sqrt(1 + slope * slope)
            n = max(int(math.tau * r / 44), 5)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                o = np.array([math.cos(q), math.sin(q), 0.0])
                p = o * r + UP * half * z
                front = abs((q + math.pi / 2 + math.pi) % math.tau - math.pi)
                if half < 0 and front * r < 235 - 0.10 * z and z < 480:   # the second groove, down the front, open
                    continue
                if half < 0 and any(math.hypot(p[0] - e * 330, p[1] - 40) < 96 for e in (-1, 1)) and z > 380:
                    continue
                nrm = W.unit(o - UP * slope)
                d = W.unit(p * np.array([1, 1, 0.8 if half > 0 else 1.15]))
                near = sorted((-(d @ W.unit(c)), j) for j, c in enumerate(cells))
                seam = near[1][0] - near[0][0] < 0.026 and z < 700
                pore = not seam and (i * 2 + m * 5) % 11 == 0 and z < 640
                if pore:                                                  # a pore, with a light behind it
                    w.part = "light"
                    w.plate(p - nrm * 34, nrm, np.cross(nrm, UP + 0.01), (28, 28, 28), LIGHT)
                    continue
                w.part = "seam" if seam else "armour"
                w.plate(p + nrm * (13 if seam else 0), nrm, W.unit(UP + o * slope), (39, 28 if seam else 10, 38), W.BLUE if seam else ARMOUR)
            z += step
            m += 1
        w.part = "bowl"
    for m, r in enumerate((60, 118, 176, 234, 292, 350)):                 # the bottom of the bowl
        n = int(math.tau * r / 56)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            p = np.array([math.cos(q) * r, math.sin(q) * r, -556 - 34 * (1 - (r / 350) ** 2)])
            if any(math.hypot(p[0] - e * 330, p[1] - 40) < 92 for e in (-1, 1)) or (p[1] < -170 and abs(p[0]) < 170):
                continue
            w.part = "bowl"
            w.plate(p, UP, np.array([-math.sin(q), math.cos(q), 0]), (50, 17, 50), W.BLUE if m == 2 else ARMOUR)
    for e in (-1, 1):                                                     # the two horns it sinks on
        w.part = "horn"
        S = np.linspace(0, 1, 13)
        H = [np.array([e * (330 + 190 * s - 60 * s * s), 40 + 40 * s, -500 - 520 * s]) for s in S]
        for m in range(12):
            c, ax = (H[m] + H[m + 1]) / 2, W.unit(H[m + 1] - H[m])
            x, y = W.tangent_pair(ax)
            r = 100 * (1 - 0.62 * m / 12)
            n = max(int(math.tau * r / 46), 6)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + o * r, o, ax, (math.tau * r / n * 0.9, 15, 42), W.BLUE if m % 5 == 4 else ARMOUR)
        w.part = "spine"
        for k in range(5):
            w.rod(np.array([H[3 + 2 * k], H[3 + 2 * k] + np.array([e * 150, 0, 34])]) if k < 5 and 3 + 2 * k < 13 else np.array([H[12], H[12] + np.array([e * 60, 0, -60])]), 17, 17, 40, W.BLUE, fill=0.95, taper=lambda s: 1.2 - 0.8 * s)
    w.part = "lip"                                                        # the two lips of the groove, standing out like brims, on ribs
    for half in (1, -1):
        for i in range(80):
            q = math.tau * i / 80
            o = np.array([math.cos(q), math.sin(q), 0.0])
            for j in range(2):
                r = 690 + 62 * j
                w.plate(o * r + UP * half * (LIP + 15 + 12 * j), W.unit(UP - o * 0.18 * half), np.cross(UP, o), (57, 17, math.tau * r / 80 * 0.94), W.BLUE if i % 5 == 0 or j else WHIP)
    w.part = "floor"                                                      # and its floor
    for m in range(3):
        for i in range(58):
            q = math.tau * (i + 0.5 * (m % 2)) / 58
            front = abs((q + math.pi / 2 + math.pi) % math.tau - math.pi)
            if front < 0.30 or (i + m) % 5 == 0:
                continue
            o = np.array([math.cos(q), math.sin(q), 0.0])
            w.plate(o * 545 + UP * (m - 1) * 56, o, np.cross(UP, o), (50, 14, 54), ARMOUR)
    w.part = "whip"                                                       # the whip in the waist, a ribbon with a wave going round it
    P, n = [], 300
    for i in range(n + 1):
        q = -math.pi / 2 + 0.16 + (math.tau - 0.32) * i / n
        P.append(np.array([math.cos(q), math.sin(q), 0]) * (606 + 24 * math.cos(26 * q)) + UP * 52 * math.sin(26 * q))
    w.rod(np.array(P), 64, 18, 36, lambda i, n: W.BLUE if i % 12 == 0 else WHIP, normal=UP, fill=0.95)
    T = [np.array([90 * math.sin(5.2 * s + 0.4) * (0.3 + s), -560 - 560 * s ** 1.0 + 40 * s, -60 - 260 * s + 130 * math.sin(4.4 * s) * s]) for s in np.linspace(0, 1, 40)]
    T = [p * min(1, 1120 / np.linalg.norm(p)) for p in T]
    w.part = "tail"                                                       # and the one that pushes, out of the front
    w.rod(np.array([p for p in T if np.linalg.norm(p) < 1118]), 44, 44, 50, WHIP, fill=0.95, taper=lambda s: 1.25 - 0.8 * s)
    # what went by, and who saw it: a curl of light round the outside
    def wake(s):
        q = -2.2 + 5.0 * s
        a = 0.95 * math.sin(math.pi * (s - 0.12) * 1.15)
        return W.unit(np.array([math.cos(q) * math.cos(a), math.sin(q) * math.cos(a), math.sin(a)]))
    w.part = "wake"
    for i in range(140):
        s = (i + 0.5) / 140
        d = wake(s)
        t = W.unit(wake(min(s + 0.01, 1)) - wake(max(s - 0.01, 0)))
        b = np.cross(d, t)
        for e in (-1, 1):
            wide = 118 + 20 * math.sin(11 * s)
            r = 985 + 34 * math.sin(17 * s + e)
            size = 34 * (0.45 + 0.75 * s)
            w.plate(d * r + b * e * wide, W.unit(b * e + d * math.sin(7 * s)), t, (size * 1.5, size * 0.42, 46 * (0.5 + 0.6 * s)), LIGHT)
            w.plate(d * (r - 34 - 30 * s) + b * e * (wide + 52 + 40 * s), W.unit(b * e + d * math.sin(7 * s + 1)), t, (size * 0.8, size * 0.34, 40 * (0.5 + 0.6 * s)), LIGHT)
            if i % 2 == 0:                                                # sparks thrown off either side
                w.plate(d * (r + 40 * rng.normal()) + b * e * (wide + 34 + 90 * rng.random()), W.unit(rng.normal(size=3)), t, (18, 12, 24), LIGHT)
    k = 0
    path = [wake(s) for s in np.linspace(0, 1, 120)]
    for i, d in enumerate(W.fibonacci(52)):                               # the others, all alike: lit where it passed, dark where it did not
        c = d * 1005
        near = max(float(d @ p) for p in path)
        horns = min(np.linalg.norm(c - np.array([e * 460, 70, -900])) for e in (-1, 1))
        if near > math.cos(0.20) or horns < 260 or d[2] > 0.90 or abs(c[2]) < 150 or (d[1] < -0.80 and abs(d[0]) < 0.45):
            continue
        w.part = "other"
        small(w, c, W.unit(rng.normal(size=3) + UP * 0.9 - d * 0.5), 42 + 14 * rng.random(), near > math.cos(0.46))
    for t in range(400):
        d = W.fibonacci(160)[(t * 67) % 160]
        z = d[2] * 640
        if abs(z) < 170 or z < -430 or (z < 0 and d[1] < -0.45):
            continue
        q = math.atan2(d[1], d[0])
        o = np.array([math.cos(q), math.sin(q), 0.0])
        slope = (girth(z + 3) - girth(z - 3)) / 6
        nrm = W.unit(o - UP * slope)
        w.sow(o * girth(z) + UP * z + nrm * 14, nrm, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "whip", "tail", "seam", "lip", "horn")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((330, -1090, 160), (0, 0, 20), 108),
    "waist": eye((760, -420, 20), (560, 330, 0), 100),
    "above": eye((-620, 560, 720), (60, -60, 40), 106),
    "wake": eye((-820, -480, -420), (120, -60, 60), 106),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Veins", "cytoplasm": ("Spore", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Charge"), ("Wisp", "Time"), ("Glasscud", "Mass"), ("Isopod", "Space"), ("Plume", "Charge"))]
HIVES = []
