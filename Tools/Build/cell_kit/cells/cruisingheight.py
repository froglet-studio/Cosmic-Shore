"""A jet engine cut open: the great twisted fan in front, ring after ring of smaller blades squeezing the air, the fire round the core, and the shaft and cone behind.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "cruisingheight"
SEED = 2213
NAME = "That Noise Is Quite Normal"
DESCRIPTION = "Suck, squeeze, bang, blow. That is what they are taught, and that is honestly all there is to it. The core is the bang. In front there is a fan as tall as a house, with blades that lean over like people listening, and it takes in a roomful of sky every second. Then rings of blades, and between them more blades that stand still and tell the air to pull itself together. It gets smaller, and hotter, and then somebody lights it. Fly in with the wind and take the outside way, past all of that, most of the air does. It comes out at the back the colour of nothing and pushes a whole village through the dark with its shoes off. Somebody in row eleven has just looked up. That noise is quite normal. That one, I am not sure about."
ORIGIN = {
    "maker": "a young man in the air force, who was told that it was a nice idea",
    "today": "seven miles up, and the trolley is coming round",
    "needs": "wheels inside a pipe, each smaller than the one in front, and a fire in the middle",
}
CASE, FAN, FIRE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([-0.80, 0.10, 0.60])                                              # the way that it flies
Y = W.unit(UP - A * float(UP @ A))
X = np.cross(Y, A)


def rd(f):
    return X * math.cos(f) + Y * math.sin(f)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


CUT = lambda f: 0.25 < (f % math.tau) < 1.5                                  # the quarter of the case taken off, towards the pilot


def blades(w, a, n, r0, r1, twist, wide, part, colour, step=62, pale=0):
    """A wheel of blades: each a stack of plates that twists as it goes out, broad, thin, and swept back at the tip."""
    m = max(1, int((r1 - r0) / step))
    for k in range(n):
        f0 = math.tau * k / n
        for i in range(m):
            t = (i + 0.5) / m
            r = r0 + (r1 - r0) * t
            f = f0 + 0.16 * t * t * (1 if twist > 0 else -1)
            d = rd(f)
            u = np.cross(A, d)
            ang = twist * (0.35 + 0.65 * t)
            along = A * math.cos(ang) + u * math.sin(ang)                    # across the blade
            w1 = wide * (1.0 + 0.35 * math.sin(math.pi * t))
            c = d * r + A * (a - 46 * t * t)
            nn = max(1, int(round(w1 / 62)))
            for j in range(nn):
                p = c + along * (j - (nn - 1) / 2) * w1 / nn
                if ok(p):
                    w.part = part
                    w.plate(p, np.cross(along, d), d, (w1 / nn * 0.93, 14, (r1 - r0) / m * 0.93), W.BLUE if pale and (i == m - 1) else colour)


def hoop(w, a, r, wide, part, colour, cut=False, pale=0, lean=0.0):
    m = int(math.tau * r / 82)
    for j in range(m):
        f = math.tau * j / m
        if cut and CUT(f):
            continue
        d = rd(f)
        p = d * r + A * a
        if ok(p):
            w.part = part
            w.plate(p, d + A * lean, A - d * lean, (math.tau * r / m * 0.93, 11, wide), W.BLUE if pale and j % pale == 0 else colour)


def build(w):
    blades(w, 640, 18, 170, 830, 0.95, 190, "fan", FAN, pale=1)              # the great fan
    for i in range(6):                                                       # the nose, with a painted curl on it
        e = i / 6 * 1.45
        r = 176 * math.cos(e)
        m = max(5, int(math.tau * r / 58))
        for j in range(m):
            d = rd(math.tau * j / m)
            p = d * r + A * (690 + 230 * math.sin(e))
            if ok(p):
                w.part = "nose"
                w.plate(p, d * math.cos(e) + A * math.sin(e), A * math.cos(e) - d * math.sin(e), (math.tau * r / m * 0.92, 15, 50), W.BLUE if (j - i) % m == 0 else FAN)
    for k, (a, n, r0, r1) in enumerate(((400, 26, 400, 640), (250, 30, 440, 620), (110, 34, 480, 610), (-20, 36, 500, 600))):
        blades(w, a, n, max(r0, math.sqrt(max(0, 465 ** 2 - a * a)) + 8), r1, 0.8 if k % 2 else -0.8, 60, "wheel", FAN if k % 2 == 0 else CASE, 66)
    rng = np.random.default_rng(SEED)
    for k in range(18):                                                      # the fire: a ring of cans, each with a tongue
        f = math.tau * k / 18
        d = rd(f)
        for i in range(5):
            for e in (-1, 1):
                p = d * (560 + 16 * e - 5 * i) + np.cross(A, d) * e * (30 - 4 * i) - A * (130 + 58 * i) + d * 14 * math.sin(i + k)
                if ok(p):
                    w.part = "fire"
                    w.plate(p, np.cross(A, d) * e + d * 0.4, A + d * 0.12 * math.sin(k * 3 + i), (46 - 7 * i, 24, 54), FIRE)
    for a, n in ((-450, 30), (-580, 26)):
        blades(w, a, n, 330, 600, -0.7 if a == -450 else 0.7, 60, "turbine", FIRE if a == -450 else CASE, 66)
    for i in range(7):                                                       # the cone behind, and the long glow
        r = 300 - 42 * i
        m = max(5, int(math.tau * r / 70))
        for j in range(m):
            d = rd(math.tau * j / m)
            p = d * r - A * (640 + 64 * i)
            if ok(p):
                w.part = "cone"
                w.plate(p, d - A * 0.6, A + d * 0.6, (math.tau * r / m * 0.92, 14, 70), W.BLUE if i % 3 == 2 else FIRE)
    for k in range(150):
        f, r = rng.uniform(0, math.tau), rng.uniform(380, 780)
        a = -rng.uniform(680, 1050)
        p = rd(f) * r * (1 - (abs(a) - 680) / 1600) + A * a
        if ok(p, 640):
            w.part = "blast"
            w.plate(p, rd(f), A + rd(f) * 0.1, (18, 14, 90), FIRE if k % 3 else W.BLUE)
    for i in range(-10, 12):                                                 # the case, outside and in, with a quarter off it
        a = i * 76.0
        r = 905 - 0.00022 * (a - 330) ** 2 if a < 330 else 905 - 0.0009 * (a - 330) ** 2
        if a > -560:
            hoop(w, a, r, 71, "case", W.BLUE if i in (11, 10) else CASE, True, 11, 0.0)
        if -600 < a < 420:
            hoop(w, a, 672 + 0.00004 * a * a, 71, "inner", CASE, True, 7)
    for k in range(8):                                                       # the struts that hold one inside the other
        f = math.tau * k / 8 + 0.1
        if CUT(f):
            continue
        for i in range(3):
            for e in (-1, 1):
                p = rd(f) * (720 + 60 * i) - A * (330 + 34 * e)
                if ok(p):
                    w.part = "strut"
                    w.plate(p, np.cross(A, rd(f)), rd(f), (62, 18, 55), CASE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fan", "nose", "fire", "wheel", "turbine", "cone", "blast", "strut", "case", "inner")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(rd(0.85) * 1060 + A * 330, A * 60, 114),
    "fan": eye(A * 1130 + rd(0.9) * 160, A * 300, 108),
    "along": eye(rd(0.9) * 790 + A * 480, rd(0.9) * 500 - A * 420, 104),
    "back": eye(-A * 1090 + rd(0.6) * 260, A * 40, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Plumage", "cytoplasm": ("Splinter", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Starling", "Time", 4), ("Penguin", "Mass", 2), ("Firefly", "Charge", 4))]
HIVES = []
