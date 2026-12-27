"""One hailstone, cut open, falling: rings of clear ice and cloudy ice, one for each time the storm threw it back up.

Clear ice froze slowly low down, where it is wet. Cloudy ice froze at once, high up, and shut the air in. You can count the trips.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "bigasagolfball"
SEED = 1621
NAME = "Up Again Four Times"
DESCRIPTION = "It nearly got away. It was falling, it was small, it was going to be rain. Then the storm caught it and threw it up again, eleven kilometres, to where it is always winter. It came back down with another coat on. It has been up four times. Each time it went it got heavier, and just now, somewhere over a car park, the storm finally could not hold it. Come in where it has split. Count the coats, a clear one and a white one and a clear one, and look out for the car."
ORIGIN = {
    "maker": "a drop of water and a thunderstorm that would not let go of it",
    "today": "it is on its way down, for good this time, and it has cracked",
    "needs": "a ball made of coats, that keeps a record of every trip it made",
}
CLEAR, CLOUD, WIND = W.TEAMS
DOOR = W.unit([0.34, 0.20, 0.92])                                            # the way the split faces
UP = W.unit([0.10, 1.0, 0.0])
S = W.unit(np.cross(UP, DOOR))


def bump(d):
    """How far out the stone goes in a direction: it is knobbly, and more so on the side that fell first."""
    return 1 + 0.055 * math.sin(5 * d[0] + 2) * math.sin(4 * d[1] + 1) + 0.05 * math.sin(7 * d[2] + 3 * d[0])


def gone(d, r):
    """A wedge has come out of it. It is wider the further out you are, so that each coat shows its edge."""
    return float(d @ DOOR) > 0.80 - 0.62 * (r - 470) / 480


def coats(w):
    for k, (r, dom, thick, size) in enumerate(((500, CLOUD, 16, 74), (610, CLEAR, 9, 88), (725, CLOUD, 20, 84), (835, CLEAR, 9, 98), (945, W.BLUE, 16, 96))):
        n = int(4 * math.pi * r * r / (size + 9) ** 2)
        for j, d in enumerate(W.fibonacci(n)):
            if gone(d, r):
                continue
            R = r * (1 + (bump(d) - 1) * (k + 1) / 5)
            if k in (1, 3) and (j % 5 == 0):                                 # clear ice has windows in it
                continue
            u = W.unit(np.cross(UP, d) + 1e-6)
            w.part = "clear" if dom == CLEAR else "cloud" if dom == CLOUD else "skin"
            w.plate(d * R, d, u, (size * 0.94, thick, size * 0.94), dom)
        # the cut edge of the coat: a bright lip that says where it stops
        c = 0.80 - 0.62 * (r - 470) / 480
        s = math.sqrt(1 - c * c)
        m = int(math.tau * r * s / 56)
        for j in range(m):
            f = math.tau * j / m
            o = S * math.cos(f) + np.cross(DOOR, S) * math.sin(f)
            d = DOOR * c + o * s
            R = r * (1 + (bump(d) - 1) * (k + 1) / 5)
            w.part = "lip"
            w.plate(d * (R - 30), W.unit(DOOR * s - o * c), W.unit(np.cross(DOOR, o)), (62, 26, 52), dom)


def trapped(w):
    """Air shut in the cloudy coats, drawn out in lines that point away from the middle."""
    for k, r in enumerate((557, 782)):
        for j, d in enumerate(W.fibonacci(190 if k else 110)):
            if gone(d, r + 40):
                continue
            w.part = "air"
            w.plate(d * r, W.tangent_pair(d)[0], d, (13, 13, 62), W.BLUE if j % 3 else CLOUD)


def trip(w):
    """The wind that did it: one track that goes up round the stone and down again, four times, outside it."""
    P = []
    for i in range(520):
        t = i / 519
        a = math.tau * 4 * t
        lat = 1.18 * math.sin(a)
        lon = math.tau * 1.0 * t + 0.55 * math.cos(a)
        d = np.array([math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)])
        P.append(d * (1062 + 16 * math.sin(3 * a)))
    P = W.resample(np.array(P), 66)
    for i in range(len(P) - 1):
        p = (P[i] + P[i + 1]) / 2
        g = W.unit(P[i + 1] - P[i])
        d = W.unit(p)
        o = np.cross(d, g)
        for q in (-1, 0, 1):
            x = p + o * q * 50
            if np.linalg.norm(x) < 1135 and float(d @ DOOR) < 0.90:
                w.part = "wind"
                w.plate(x, d, W.unit(g + o * q * 0.10), (40 if q else 46, 24, 56), WIND if q else W.BLUE)


def build(w):
    trip(w)
    coats(w)
    trapped(w)
    rng = np.random.default_rng(SEED)
    for k in range(18):                                                      # splinters off the crack, still beside it
        d = W.unit(DOOR + rng.normal(size=3) * 0.42)
        n = W.unit(rng.normal(size=3))
        w.part = "chip"
        w.plate(d * rng.uniform(560, 900), n, W.tangent_pair(n)[0], (26 + 30 * rng.random(), 18, 44 + 40 * rng.random()), (CLEAR, CLOUD, W.BLUE)[k % 3])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 1010), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wind", "lip", "clear", "cloud", "skin", "air", "chip")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(DOOR * 1150, DOOR * 0, 110),
    "edge": eye(DOOR * 800 + S * 520 + UP * 120, -S * 300 + DOOR * 300, 104),
    "between": eye(S * 560 + DOOR * 360, S * 300 - DOOR * 700 + UP * 120, 100),
    "side": eye(S * 1130 + DOOR * 420 + UP * 120, DOOR * 160, 112),
}
PARTS = {"nucleus": "Agate", "membrane": "Weatherworks", "cytoplasm": ("Thunderstorm", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Edelweiss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Time", 4), ("Skua", "Space", 4), ("Kestrel", "Charge", 2), ("Walrus", "Mass", 1))]
HIVES = []
