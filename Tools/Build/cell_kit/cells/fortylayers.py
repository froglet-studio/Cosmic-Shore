"""A croissant just out of the oven, cut open to show its layers: a horn of dough wound in seven steps round the core, its two tips curling in, sheets with butter between them where it has been bitten, flakes coming off, steam, and a butter knife on its way.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fortylayers"
SEED = 2517
NAME = "Do Not Eat It Over the Keyboard"
DESCRIPTION = "Fold it in three, roll it out, put it somewhere cold and go away. Fold it in three, roll it out, go away. Do that three times and there are twenty-seven sheets of butter in there, and not one of them is touching another. Then it is cut in triangles, rolled up from the wide end and bent round, and in the oven the water in the butter turns to steam and lifts every sheet off the one below. Somebody has had a bite. Fly in there and count them. The way in is from the side that faces the core. The knife is coming with more butter, as if that was what it was short of. Mind the flakes. There is one on the carpet, one in your sleeve, and one that you will find on Thursday, under the letter G."
ORIGIN = {
    "maker": "a baker who gets up at three so that you do not have to",
    "today": "ten past eight, still too hot, already started",
    "needs": "cold butter, a long wait, and an oven that means it",
}
CRUST, FLAKE, KNIFE, DISH = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
SPAN = 2.45                                                                  # how far each horn goes round, either way from the fat middle
R0 = 760


def spine(f):
    """The line down the middle of the horn. f is 0 in the fat middle, 1 and -1 at the tips."""
    a = -math.pi / 2 + f * SPAN
    r = R0 - 90 * abs(f) ** 3
    return np.array([r * math.cos(a), r * math.sin(a) + 30, 70 * math.sin(f * 2.2)])


def frame(f):
    g = W.unit(spine(f + 0.01) - spine(f - 0.01))
    o = W.unit(spine(f) - np.array([0, 0, 0]))
    o = W.unit(o - g * (o @ g))
    return g, o, np.cross(g, o)


def fat(f):
    """The girth: seven steps, each a turn of the dough that sits on the one before."""
    x = abs(f)
    whole = 262 * (1 - x ** 1.7) + 46
    step = (x * 4.0 + 0.5) % 1
    return whole * (1.0 - 0.19 * step ** 1.6)


BITE = (0.29, 0.66)


def crust(w):
    fs = np.linspace(-0.99, 0.99, 96)
    for i, f in enumerate(fs):
        if BITE[0] < f < BITE[1]:
            continue
        g, o, s = frame(f)
        r = fat(f)
        far = np.linalg.norm(spine(f + 0.0105) - spine(f - 0.0105))
        m = max(8, int(math.tau * r / 66))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            d = o * math.cos(a) + s * math.sin(a)
            p = spine(f) + d * r
            if math.cos(a) < -0.45 and np.linalg.norm(p) < 640 or not 440 < np.linalg.norm(p) < 1140:
                continue                                                     # the side to the core is left open to fly in by
            step = (abs(f) * 4.0 + 0.5) % 1
            w.part = "crust"
            lip = step > 0.86
            w.plate(p, d + g * math.copysign(0.25, f) * (0 if lip else 1), g, (math.tau * r / m * 0.93, 11, far * 1.15), W.BLUE if lip or (j * 7 + i * 3) % 23 == 0 else CRUST)


def bite(w):
    """The bitten end: sheets of dough one inside the other, standing apart, with butter between."""
    for end, f0, way in ((0, BITE[0], 1), (1, BITE[1], -1)):
        g, o, s = frame(f0)
        g = g * way
        r = fat(f0 - 0.02 * way)
        c = spine(f0)
        turns = 3.2 if end == 0 else 2
        n = 0
        a = 0.3
        while a < turns * math.tau:
            rad = r * 0.90 * (1 - a / (turns * math.tau) * 0.78)
            d = o * math.cos(a) + s * math.sin(a)
            t = -o * math.sin(a) + s * math.cos(a)
            deep = 30 + 26 * a / math.tau + 26 * math.sin(a * 1.5 + end * 2)
            p = c + d * rad
            if np.linalg.norm(p + g * deep) > 430:
                w.part = "layer"
                w.plate(p + g * (deep * 0.5 - 36), d, g, (48, 14, deep + 72), W.BLUE)
                if n % 2:
                    w.part = "butter"
                    w.plate(p - d * 19 + g * (deep * 0.5 - 24), d, g, (44, 9, deep + 40), CRUST)
            a += 52 / rad
            n += 1


def flakes(w):
    """What came off: curled scraps falling from the bite, and a drift of them on the plate below."""
    c = spine((BITE[0] + BITE[1]) / 2)
    for i in range(88):
        u, v = (i * 0.618) % 1, (i * 0.7549) % 1
        p = c + np.array([60 + (u - 0.5) * 520, 20 - 760 * v ** 0.8, ((i * 0.5698) % 1 - 0.5) * 480])
        if not 500 < np.linalg.norm(p) < 1120:
            continue
        a = W.unit([math.sin(i * 1.3), math.cos(i * 2.1), math.sin(i * 0.7 + 1)])
        b, _ = W.tangent_pair(a)
        size = 30 + 22 * ((i * 0.37) % 1)
        w.part = "flake"
        for k in (-1, 0, 1):
            w.plate(p + b * size * 0.86 * k + a * 10 * abs(k), a - b * 0.45 * k, b, (size * 1.3, 19, size * 0.9), FLAKE if i % 3 else CRUST)


def plate(w):
    """A saucer a long way down, with a ring round it and a keyboard's corner, which should not be there."""
    for r in range(3, 11):
        m = max(8, int(math.tau * r * 74 / 78))
        for j in range(m):
            a = math.tau * (j + 0.5 * (r % 2)) / m
            x, z = r * 74 * math.cos(a), r * 74 * math.sin(a)
            y = -1105 + 0.00046 * (x * x + z * z) + (0 if r < 9 else 18 * (r - 8))
            p = np.array([x, y, z])
            if not 480 < np.linalg.norm(p) < 1150:
                continue
            n = W.unit([-x * 0.0009, 1, -z * 0.0009])
            w.part = "plate"
            w.plate(p, n, [math.cos(a), 0, math.sin(a)], (math.tau * r * 74 / m * 0.9, 12, 67), W.BLUE if r in (9, 5) else DISH)


def knife(w):
    """The butter knife: a round-ended blade with a curl of butter on it, and a handle with a waist."""
    a0, d = np.array([-700.0, 620.0, -560.0]), W.unit([0.80, 0.16, 0.42])
    n = W.unit(np.cross(d, W.unit([0.1, 1, -0.6])))
    s = np.cross(d, n)
    for i in range(20):
        t = i / 19
        x = t * 760
        p = a0 + d * x + n * 26 * math.sin(t * 3)
        if not 450 < np.linalg.norm(p) < 1150:
            continue
        wide = 38 + 14 * math.sin(t * 9) if t < 0.45 else 100 * math.sqrt(max(0.05, 1 - max(0, (t - 0.80) / 0.21) ** 2))
        w.part = "handle" if t < 0.45 else "blade"
        k = 1 if t < 0.45 else 2
        for q in range(k):
            w.plate(p + s * (q - (k - 1) / 2) * wide * 0.52, n, d, (wide / k * 0.97, 44 if k == 1 else 20, 38), KNIFE if (i + q) % 6 else W.BLUE)
    tip = a0 + d * 640
    for i in range(26):                                                      # the curl
        a = i * 0.42
        r = 74 - i * 2.1
        p = tip + n * (46 + r * 0.9 + r * math.sin(a)) + d * r * math.cos(a)
        if np.linalg.norm(p) > 450:
            w.part = "curl"
            w.plate(p, n * math.sin(a) + d * math.cos(a), s, (30, 11, 112 - i * 1.6), W.BLUE)


def steam(w):
    for k in range(5):
        f = (-0.62, -0.34, -0.05, 0.13, 0.78)[k]
        c = spine(f)
        g, o, s = frame(f)
        b = c * 1.0 + s * (fat(f) + 40) * (1 if k % 2 else -1)
        pts = []
        for t in np.linspace(0, 1, 17):
            p = b + np.array([46 * math.sin(t * 8 + k), t * 520, 46 * math.cos(t * 6.4 + k * 2)]) * np.array([t + 0.2, 1, t + 0.2])
            if 470 < np.linalg.norm(p) < 1120:
                pts.append(p)
        if len(pts) > 3:
            w.part = "steam"
            w.rod(pts, 21, 11, 46, FLAKE)


def build(w):
    crust(w)
    bite(w)
    knife(w)
    flakes(w)
    plate(w)
    steam(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1010), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "layer", "crust", "butter", "blade", "handle", "curl", "flake", "plate", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([190, 210, -1130], [30, -60, 0], 94),
    "bite": eye([900, -40, -330], [500, -520, 30], 80),
    "knife": eye([330, 760, -780], [-240, 480, -160], 96),
    "below": eye([-560, -700, -620], [60, -160, 0], 104),
}
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Bakehouse", "cytoplasm": ("Slicing", "layers"), "sky": "Pantry"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Time", 5), ("Crab", "Mass", 3), ("Moth", "Space", 4), ("Raccoon", "Charge", 2))]
HIVES = []
