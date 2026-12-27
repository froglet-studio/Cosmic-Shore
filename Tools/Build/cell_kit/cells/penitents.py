"""High snow that the sun has cut into blades: thousands of them, taller than houses, every one of them bowing to the noon sun.

Where air is thin and dry, snow does not melt, it goes straight to vapour. A hollow gathers light and deepens, and what is between two hollows
is left standing as a blade. So the blades stand in rows square to the light, and all lean at the same place in the sky.
"""
import math

import numpy as np

import land
import world as W

KEY = "penitents"
SEED = 853
NAME = "Penitentes"
DESCRIPTION = "Snow that the sun has carved into blades, row behind row, all bowing toward the same light. Race down the aisles, slip through the windows in the tallest, and fly up to the ice halo round the sun."
ORIGIN = {
    "maker": "a crowd with one thought: every member leans toward the same light",
    "today": "a plant here faces wherever it was born facing (ECOSYSTEM 41.3)",
    "needs": "a light that everything can feel",
}
SUN = W.unit(np.array([0.34, 0.82, -0.46]))
U, V = W.tangent_pair(SUN)
G0 = 454.0
SWELL, FINE = land.noise(3, 2.2), land.noise(8, 9.0)


def place(t, e):
    """t from the sun's own point, e round it. Gives up, toward the sun, and along the row."""
    o = U * math.cos(e) + V * math.sin(e)
    d = SUN * math.cos(t) + o * math.sin(t)
    to = SUN * math.sin(t) - o * math.cos(t)
    return d, to, np.cross(d, to)


def blade(w, t, e, tall, long, k):
    """One blade: columns side by side, highest near the middle, each bending further toward the sun as it goes up."""
    d, to, g = place(t, e)
    cols = max(3, round(long / 21))
    peak = 0.5 + 0.22 * math.sin(5 * k)
    lean = 0.42 * min(1.0, 2.2 * math.sin(t))
    window = tall > 235
    for i in range(cols):
        q = (i + 0.5) / cols
        h = tall * max(0.16, 1 - (abs(q - peak) / max(peak, 1 - peak)) ** 1.25) * (1 - 0.13 * ((i * 7 + k) % 3))
        n = max(1, round(h / 58))
        x = (q - 0.5) * long
        for j in range(n):
            if window and j == 1 and abs(q - peak) < 0.24:
                continue
            f0, f1 = j / n, (j + 1) / n
            p0, p1 = (d * (G0 + h * f - x * x / (2 * G0)) + g * x + to * lean * h * f * f for f in (f0, f1))
            u = p1 - p0
            wide = long / cols * (0.93 - 0.42 * ((f0 + f1) / 2) ** 2 * (1 if n > 1 else 0))
            w.part = "tip" if j == n - 1 and n > 1 else "blade"
            tip = W.TEAMS[(k // 5) % 3]
            w.plate((p0 + p1) / 2, np.cross(g, u), u, (wide, 13 - 6 * (f0 + f1) / 2, np.linalg.norm(u) * 0.95), tip if j == n - 1 and n > 1 else W.TEAMS[1] if j == 0 and n > 2 and i % 2 else W.BLUE)


def snow(w):
    t, row, k = 0.16, 0, 0
    while t < math.pi - 0.12:
        s = math.sin(t)
        around = math.tau * G0 * s
        n = max(2, round(around / 106))
        for i in range(n):
            e = math.tau * (i + 0.5 * (row % 2)) / n + 0.05 * math.sin(3 * row + i)
            d, to, g = place(t, e)
            k += 1
            # two open valleys run from the sun's side to the dark side, and wind
            path = min(abs(math.sin((e - 0.9 * math.sin(2.2 * t)) / 2)), abs(math.sin((e - math.pi - 0.7 * math.sin(1.7 * t + 1)) / 2))) * 2 * s * G0
            if path < 70:
                continue
            h = float(SWELL(d)) * 150 + float(FINE(d)) * 60 + 205
            if k % 17 == 0:
                h = 370 + 16 * (k % 5)
            blade(w, t, e, float(np.clip(h * (0.55 + 0.45 * min(1, (path - 70) / 120)), 60, 460)), around / n * 0.83, k)
            if k % 9 == 0:
                c = W.unit(d * G0 - to * 44)
                w.sow(c * (G0 + 4), c, (W.BED, W.CLIMB, W.LEDGE)[(k // 9) % 3])
        w.part = "hollow"                                        # the bright scoop between this row and the next
        m = max(3, round(math.tau * G0 * math.sin(t + 0.09) / 62))
        for i in range(m):
            e = math.tau * (i + 0.5 * (row % 2)) / m
            d, to, g = place(t + 0.079, e)
            for x in (-1, 1):
                w.plate(d * (G0 - 6) + to * 15 * x, W.unit(d - to * 0.26 * x), g, (27, 6, math.tau * G0 * math.sin(t + 0.09) / m * 0.92), W.TEAMS[2] if row % 6 == 3 and x > 0 else W.BLUE)
            if i % 13 == 6:
                w.sow(d * (G0 + 2), d, W.WATER)
        t += 0.158
        row += 1


def sky(w):
    """The sun, the ice halo round it with a false sun on either hand, and the arc that touches it on top."""
    c = SUN * 1010
    w.part = "sun"
    for r, m, team in ((24, 8, 1), (52, 12, 0), (82, 18, 1)):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = U * math.cos(e) + V * math.sin(e)
            w.plate(c + o * r, SUN, o, (math.tau * r / m * 0.8, 8, 25), W.TEAMS[team])
    for i in range(16):
        e = math.tau * i / 16
        o = U * math.cos(e) + V * math.sin(e)
        L = 74 if i % 2 else 44
        w.plate(c + o * (104 + L / 2), SUN, o, (13, 7, L), W.TEAMS[1])
    w.part = "halo"

    def arc(t, wide, team, lo=0.0, hi=math.tau, r=1010.0):
        n = round((hi - lo) * r * math.sin(t) / 46)
        for i in range(n):
            e = lo + (hi - lo) * (i + 0.5) / n
            d, _to, g = place(t, e)
            w.plate(d * r, d, g, (wide, 7, (hi - lo) * r * math.sin(t) / n * 0.9), team)
    arc(0.42, 15, W.TEAMS[0])
    arc(0.445, 11, W.TEAMS[2])
    arc(0.47, 9, W.BLUE)
    arc(0.82, 11, W.TEAMS[1])
    arc(0.85, 9, W.BLUE)
    for g in (0.0, math.pi):                                     # the false suns, each with its tail pointing away
        for j in range(7):
            d, to, side = place(0.51 + 0.040 * j, g)
            w.part = "dog"
            w.plate(d * 1010, d, side, (34, 8, 74 - 9 * j), W.TEAMS[0] if j == 0 else W.TEAMS[1] if j < 3 else W.BLUE)
    w.part = "halo"
    for s in (-1, 1):                                            # the upper arc, a gull's wings
        pts = []
        for q in np.linspace(0.03, 1, 40):
            d, _to, _g = place(0.505 + 0.20 * q * q, math.pi / 2 + s * 0.85 * q)
            pts.append(d * 1010)
        w.rod(np.array(pts), 12, 7, 42, W.TEAMS[2], normal=lambda p: p)
    w.sow(SUN * 1040, SUN, W.BASKET)


def build(w):
    sky(w)
    snow(w)
    land.first(w, "sun", "dog", "tip", "blade")


def by(t, e, r, t2, e2, r2, fov=90):
    d = place(t, e)[0]
    return {"pos": (d * r).tolist(), "target": (place(t2, e2)[0] * r2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "valley": by(1.75, 0.9 * math.sin(2.2 * 1.75), 590, 0.95, 0.9 * math.sin(2.2 * 0.95), 640, 96),
    "aisle": by(1.38, 2.0, 640, 1.30, 2.8, 640, 92),
    "sun": by(1.35, 1.2, 760, 0.2, 1.2, 960, 92),
    "over": by(1.9, 4.6, 860, 1.4, 3.9, 520, 88),
}
PARTS = {"nucleus": "Druse", "membrane": "Penguinslide", "cytoplasm": ("Snowflake", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Silkmoth", "Space", 4), ("Firefly", "Charge", 5), ("Crane", "Time", 3))]
HIVES = []
