"""A cell's own road and the porters who walk it, with the core for the load on their backs.

Inside every living cell there are roads: hollow tubes, thirteen strands round, that build themselves out of bricks at one end and fall to pieces at
the other. Things too big to drift are carried along them by a molecule with two feet. It walks, one foot over the other, a hundred steps a second.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "porters"
SEED = 1182
NAME = "Mind Your Backs"
DESCRIPTION = "A delivery, inside a living cell. The core is the parcel. It is wrapped in a bag of oil, and fourteen porters have it by the ropes, each of them two feet and a very long back, walking it along a road that winds from one end of the world to the other. The road is hollow. Fly down the middle of it, out through a gap where somebody has had the bricks, and in between a porter's legs."
ORIGIN = {
    "maker": "a road that builds itself in front and takes itself up behind, and those who walk on it",
    "today": "a creature travels by its own swimming; none walks a road another life has laid (ECOSYSTEM 12)",
    "needs": "porters: small creatures that carry a crystal along a colony's own body from where there are many to where there are few",
}
BAG, ROAD, PORTER = W.TEAMS
R_ROAD, WIDE = 985.0, 124.0
AX = W.unit([0.22, 0.93, -0.30])
X, Y = W.tangent_pair(AX)
TURNS, LAT = 2.15, 1.14


def road_at(t):
    a = math.tau * TURNS * t
    b = LAT * (2 * t - 1)
    return ((X * math.cos(a) + Y * math.sin(a)) * math.cos(b) + AX * math.sin(b)) * (R_ROAD + 14 * math.sin(9 * t))


LINE = W.resample([road_at(t) for t in np.linspace(0, 1, 900)], 46)


def frame(i):
    i = min(max(i, 1), len(LINE) - 2)
    g = W.unit(LINE[i + 1] - LINE[i - 1])
    down = -W.unit(LINE[i])                                                  # toward the core: the side the porters walk on
    down = W.unit(down - g * (down @ g))
    return g, down, np.cross(g, down)


def road(w):
    """Bricks in pairs, thirteen strands of them, each strand a little ahead of the last, so the courses climb round the tube."""
    n = len(LINE)
    end = 13
    for i in range(end, n - 3):
        g, u, s = frame(i)
        for j in range(13):
            f = math.tau * j / 13
            o = u * math.cos(f) + s * math.sin(f)
            c = LINE[i] + g * 46 * (j / 13 * 1.5 - 0.75) + o * WIDE
            gap = math.sin(i * 0.23 + 1.1 * math.cos(f + i * 0.045)) + 0.55 * math.cos(f - 2.2 + i * 0.11)
            if gap > 1.18:                                                   # somebody has had the bricks
                continue
            w.part = "brick" if i % 2 else "pale brick"
            w.plate(c + o * (4 if i % 2 else 0), o, g, (47, 12, 40), ROAD if i % 2 else W.BLUE)
    # the end that is falling to pieces: every strand lets go of its neighbours and curls outward like a ram's horn
    g, u, s = frame(end)
    for j in range(13):
        f = math.tau * j / 13
        o = u * math.cos(f) + s * math.sin(f)
        p, d = LINE[end] + o * WIDE - g * 30, -g
        w.part = "frayed"
        k = 0
        for q in range(13 + (j * 5) % 7):
            d = W.unit(d + o * 0.20 * (1 if q < 9 else 0.4) + (g * 0.16 if q > 7 else 0))
            p = p + d * 42
            if not 440 < np.linalg.norm(p) < 1140:
                break
            nn = W.unit(o - d * (o @ d)) if abs(o @ d) < 0.98 else W.unit(np.cross(d, s))
            w.plate(p, nn, d, (44 - q, 13, 37), ROAD if k % 2 else W.BLUE)
            k += 1


def foot(w, c, ahead, up, size, lifted):
    """One foot: a wedge with a hollow in the sole, blunt behind, two toes in front. A lifted one hangs by its toes."""
    if lifted:
        ahead, up = W.unit(ahead * 0.80 - up * 0.60), W.unit(up * 0.80 + ahead * 0.60)
    s = np.cross(up, ahead)
    w.part = "foot"
    for row, (h, wide, long) in enumerate(((0.18, 1.0, 1.35), (0.50, 0.86, 1.10), (0.80, 0.56, 0.72))):
        n = 9 - 2 * row
        for j in range(n):
            f = math.tau * (j + 0.5 * (row % 2)) / n
            o = ahead * math.cos(f) * long + s * math.sin(f) * wide
            q = np.cross(up, ahead * math.cos(f) / long + s * math.sin(f) / wide)
            w.plate(c + o * size * 0.46 + up * h * size, W.unit(ahead * math.cos(f) / long + s * math.sin(f) / wide + up * 0.5 * row), q,
                    (size * 0.29, size * 0.17, size * 3.0 * (wide + long) / 2 / n * 0.86), PORTER)
    w.plate(c + up * size * 1.0, up, ahead, (size * 0.44, size * 0.10, size * 0.56), W.BLUE)
    for m in (-1, 1):
        w.plate(c + ahead * size * 0.86 + s * m * size * 0.21 + up * size * 0.10, W.unit(up + ahead * 0.35), ahead, (size * 0.20, size * 0.12, size * 0.44), PORTER)
    return c + up * size * 1.05


def porter(w, i, load, phase, size=74.0, grip=70.0):
    """One porter: two feet on the road, two shins to a hip, two ropes twisted into one back, and hands spread on the load."""
    g, u, s = frame(i)
    deck = LINE[i] + u * (WIDE + 14)
    stride = 92 * math.cos(phase)
    high = 88 * max(0.0, math.sin(phase))
    a = foot(w, deck + g * stride + s * 26, g, u, size, False)
    b = foot(w, deck - g * stride * 0.9 - s * 26 + u * high, g, u, size, high > 25)
    hip = deck + u * (size * 2.45) + g * 26
    w.part = "shin"
    for q, m in ((a, 1), (b, -1)):
        knee = (q + hip) / 2 + g * 26 + s * m * 16
        w.rod(np.array([q, knee, hip + s * m * 11]), 26, 24, 25, PORTER, normal=s, fill=0.93)
    top = load(hip)
    gap = np.linalg.norm(top - hip)
    if gap < 40:
        return
    z = W.unit(top - hip)
    x = W.unit(np.cross(z, g))
    y = np.cross(z, x)
    w.part = "rope"
    for m in (0, math.pi):
        P = [hip + (top - hip) * t - g * 42 * math.sin(math.pi * t) + (x * math.cos(m + 0.021 * gap * t) + y * math.sin(m + 0.021 * gap * t)) * 17 for t in np.linspace(0, 1, max(8, int(gap / 16)))]
        w.rod(np.array(P), 20, 17, 24, PORTER if m else W.BLUE, normal=lambda p: p - hip, fill=0.93)
    w.part = "hand"
    for j in range(7):
        f = math.tau * j / 7
        o = x * math.cos(f) + y * math.sin(f)
        P = [top - z * 6 + o * 12, top + z * grip * 0.12 + o * grip * 0.55, top + z * grip * 0.10 + o * grip]
        w.rod(np.array(P), 23, 16, 30, PORTER, normal=z, taper=lambda t: 1.1 - 0.5 * t)


def bag(w):
    """The wrapping: two skins of oil, heads out and heads in, pulled into a dimple wherever somebody has hold of it."""
    for r, n, part, size in ((512, 620, "skin", 43), (448, 420, "lining", 40)):
        w.part = part
        P = W.fibonacci(n)
        for k, d in enumerate(P):
            swell = 13 * math.sin(4 * d @ X * 1.7 + 2) * math.cos(5 * d @ Y)
            if r > 500 and max(d @ W.unit(q) for q in DOORS) > 0.945 or r < 500 and max(d @ W.unit(q) for q in DOORS) > 0.93:
                continue
            x, y = W.tangent_pair(d)
            f = 0.7 * k
            w.plate(d * (r + swell), d, x * math.cos(f) + y * math.sin(f), (size, 13, size), BAG if r > 500 else W.BLUE)
    w.part = "stud"                                                          # and the labels: who it is for and which way up
    for k, d in enumerate(W.fibonacci(54)):
        if max(d @ W.unit(q) for q in DOORS) > 0.93:
            continue
        x, y = W.tangent_pair(d)
        for j in range(3):
            o = x * math.cos(k + 2.1 * j) + y * math.sin(k + 2.1 * j)
            w.plate(d * 562 + o * 15, W.unit(o + d * 0.1), d, (22, 9, 58), BAG)
        w.plate(d * 604, d, x, (46, 9, 46), W.BLUE)


DOORS = [W.unit(X * 0.5 + Y * 0.6 - AX * 0.2), W.unit(-X * 0.7 - Y * 0.4 + AX * 0.5), W.unit(Y * 0.3 - X * 0.6 - AX * 0.9), W.unit(X - Y * 0.7 + AX * 0.4)]
HELP = [int(18 + (len(LINE) - 30) * (k + 0.5) / 14) for k in range(14)]


def parcels(w):
    """Smaller jobs, between the big one's porters: one bag, one pair of feet."""
    for k in range(13):
        i = (HELP[k] + HELP[k + 1]) // 2
        g, u, s = frame(i)
        R = 62 + 10 * (k % 3)
        c = LINE[i] + u * (WIDE + 14 + 235 + R) - g * 40
        w.part = "parcel"
        P = W.fibonacci(38 + 6 * (k % 3))
        for q, d in enumerate(P):
            w.plate(c + d * R, d, W.tangent_pair(d)[0], (24, 9, 27), BAG if q % 5 else W.BLUE)
        porter(w, i, lambda hip, c=c, R=R: c + W.unit(hip - c) * (R + 10), 0.9 + 1.7 * k, size=56, grip=52)


def loose(w):
    """What the road is made of, on its way to be road: bricks in pairs, turning over; and the fine ropes that hold the place up."""
    e = setting.Empty(w, X, 380)
    way = lambda p: np.cross(AX + 0.5 * X, p) + 260 * AX * math.cos(p @ Y / 260)
    w.part = "rigging"
    for L in e.lines(9, way, 620, 90, 330):
        n = len(L)
        for m in (0, math.pi):
            P = []
            for i in range(1, n - 1):
                g = W.unit(L[i + 1] - L[i - 1])
                x = W.tangent_pair(g)[0]
                P.append(L[i] + (x * math.cos(m + 0.5 * i) + np.cross(g, x) * math.sin(m + 0.5 * i)) * 15)
            if len(P) > 4:
                w.rod(np.array(P), 16, 14, 24, BAG if m else W.BLUE, normal=W.unit, fill=0.9)
    e.see()
    w.part = "loose brick"
    for k, p in enumerate(e.places(70, 62, 150)):
        z = W.unit(np.array([math.sin(3 * k), math.cos(2.3 * k), math.sin(1.7 * k + 1)]))
        x, y = W.tangent_pair(z)
        for m in (-1, 1):
            for j in range(4):
                o = x * math.cos(math.tau * j / 4 + 0.4 * m) + y * math.sin(math.tau * j / 4 + 0.4 * m)
                w.plate(p + z * m * 23 + o * 17, o, z, (27, 9, 38), ROAD if m > 0 else W.BLUE)


def build(w):
    for k, i in enumerate(HELP):
        porter(w, i, lambda hip: W.unit(W.unit(hip) * 1.0 + 0.10 * frame(i)[0]) * 545, 0.35 + 1.05 * k)
    parcels(w)
    road(w)
    bag(w)
    loose(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "foot", "shin", "rope", "frayed", "parcel", "brick")
    room.open_starts(w)


def eye(p, q, fov=92, up=AX):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


def by(k, along, inward, side):
    g, u, s = frame(HELP[k])
    return LINE[HELP[k]] + g * along + u * inward + s * side


SHOTS = {
    "whole": eye(by(6, 760, 60, 420), AX * -40, 104),
    "porter": eye(by(7, 330, 300, 250), by(7, 0, 250, 0), 92, frame(HELP[7])[1]),
    "inside": eye(LINE[len(LINE) // 2 + 6], LINE[len(LINE) // 2 - 6], 96),
    "end": eye(LINE[4] * 0.62 - AX * 420, LINE[13], 98),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Tadpole", "Space"), ("Wisp", "Mass"), ("Firefly", "Charge"))]
HIVES = []
