"""A wind gauge with the core for its hub: three great cups going round it on arms, the wind drawn as long streaks that pile into the open side of one cup and slide off the backs of the others, and a vane pointing underneath.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "getthewashingin"
SEED = 2389
NAME = "Somebody Get the Washing In"
DESCRIPTION = "There are three cups on a stick on the roof of the harbour office, and they have been going round since 1961. The core is the bit in the middle that counts. It is a very simple idea. The wind can get hold of the inside of a cup and it cannot get hold of the outside, so round it goes, and it never matters which way the wind is coming from. Get into a cup and look out of it, it is like sitting in a spoon. Then follow the wind over the back of the next one, where it slips. The number is in a window downstairs. Four is nice. Six is hats. At eight, the man in the office puts his sandwich down. Look at the vane, it has just swung right round to the west. Nobody run. But somebody get the washing in."
ORIGIN = {
    "maker": "a harbour master who was tired of licking a finger",
    "today": "force seven and going up, wind from the west",
    "needs": "three cups that the wind can only get hold of from one side",
}
CUP, ARM, WIND = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
FROM = W.unit([0.86, 0.0, 0.5])                                              # where the wind is going
SIDE = np.cross(UP, FROM)
R, CR = 800, 232


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def cups():
    """Centre, open way (the cup is pushed along the other way), and arm for each of the three."""
    f0 = math.atan2(FROM[2], FROM[0]) - math.pi / 2
    for k in range(3):
        f = f0 + math.tau * k / 3
        e = np.array([math.cos(f), 0, math.sin(f)])
        g = np.array([-math.sin(f), 0, math.cos(f)])
        yield e * R + UP * 30, -g, e


def cup(w, c, o, e):
    b = np.cross(o, e)
    for i in range(7):
        a = math.pi / 2 * (i + 0.5) / 7                                      # from the lip to the pole
        r = CR * math.cos(a)
        n = max(5, int(math.tau * r / 66))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            d = W.unit((e * math.cos(f) + b * math.sin(f)) * math.cos(a) - o * math.sin(a))
            size = (math.tau * r / n * 0.92, 9, CR * math.pi / 14 * 0.92)
            for rr, col, part in ((CR, CUP, "cup"), (CR - 26, W.BLUE, "lining")):
                p = c + d * rr
                if ok(p):
                    w.part = part
                    w.plate(p, d, np.cross(d, np.cross(o, d)), (size[0] * rr / CR, 7, size[2] * rr / CR), CUP if part == "lining" and i % 3 == 2 else col)
    w.part = "lip"
    w.rod([q for q in (c + o * 12 + (e * math.cos(f) + b * math.sin(f)) * (CR + 4) for f in np.linspace(0, math.tau, 40)) if ok(q)], 28, 22, 40, W.BLUE)


def arms(w):
    for c, o, e in cups():
        for y in (-1, 1):
            w.part = "arm"
            w.rod([e * r + UP * (30 + y * 44 * (1 - (r - 480) / 560)) for r in np.linspace(476, 566, 3)], 40, 34, 60, ARM)
    for y, n, wide in ((190, 30, 66), (-130, 30, 66)):                       # the two collars that hold the core
        for i in range(n):
            f = math.tau * i / n
            e = np.array([math.cos(f), 0, math.sin(f)])
            p = e * 446 + UP * y
            w.part = "collar"
            w.plate(p, e, UP, (math.tau * 446 / n * 0.92, 20, wide), W.BLUE if i % 5 == 0 else ARM)
    for i in range(8):                                                       # the cap
        f = math.tau * i / 8
        e = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "cap"
        w.rod([e * r + UP * math.sqrt(490 ** 2 - r * r) for r in (380, 290, 190, 80)], 46, 20, 90, ARM if i % 2 else W.BLUE)


def mast(w):
    """The pole, the vane under the cups with its tail full of wind, and the ridge of the roof."""
    for i in range(9):
        y = -500 - 70 * i
        for k in range(8):
            f = math.tau * k / 8
            e = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "mast"
            w.plate(UP * y + e * 58, e, UP, (43, 12, 65), W.BLUE if i in (0, 4) else ARM)
    y = -640
    w.part = "vane"
    w.rod([FROM * x + UP * y for x in np.linspace(-760, -90, 11)], 34, 34, 62, CUP)
    w.rod([FROM * x + UP * y for x in np.linspace(90, 480, 7)], 34, 34, 62, CUP)
    for i in range(5):                                                       # the arrow's head, into the wind
        for s in (-1, 1):
            w.plate(FROM * (-770 - 34 * i) + UP * (y + s * (116 - 24 * i) * 0.5), SIDE, FROM, ((116 - 24 * i), 24, 32), W.BLUE if i == 4 else CUP)
    for i in range(8):                                                       # and the tail
        for j in range(-4, 5):
            x = 440 + 56 * i
            tall = 50 + 16 * i
            p = FROM * x + UP * (y + j * tall / 2.4) + SIDE * 16 * math.sin(i * 0.9)
            if ok(p):
                w.part = "tail"
                w.plate(p, SIDE, FROM, (tall / 2.4 * 0.92, 14, 52), W.BLUE if abs(j) == 4 else CUP)
    for s in (-1, 1):                                                        # the slates
        for i in range(6):
            for j in range(-8, 9):
                p = np.array([(j + 0.5 * (i % 2)) * 96.0, -905 - 44 * i, s * (30 + 78 * i)])
                if ok(p, 600, 1172):
                    w.part = "slate"
                    w.plate(p, [0, 0.87, 0.49 * s], [1, 0, 0], (86, 9, 89), ARM if (i + j) % 4 else W.BLUE)


def wind(w):
    """Long streaks: each is carried along, bends round what is in its way, and curls where a cup has caught it."""
    C = [(c, o) for c, o, e in cups()]
    rng = np.random.default_rng(SEED)
    for i in range(-6, 7):
        for j in (-1, 0, 1, 2):
            if (i * 3 + j * 5) % 4 > 1:
                continue
            p = -FROM * 1120 + SIDE * (i * 165 + 60 * (j % 2)) + UP * (j * 150 - 40)
            pts, caught = [], False
            for t in range(130):
                v = FROM.copy()
                m = np.linalg.norm(p)
                if m < 640:
                    v += p / m * ((640 - m) / 110) * 1.1
                for c, o in C:
                    q = p - c
                    L = np.linalg.norm(q)
                    if L < 360:
                        inside = float(o @ -FROM) > 0.5
                        if inside and L < 235:                               # in it goes, and round
                            caught = True
                            v = np.cross(UP if i % 2 else SIDE, q) / 90 - FROM * 0.6
                        elif not inside or L > 235:
                            v += q / L * ((360 - L) / 120) * (0.4 if inside else 1.2)
                v += (UP * math.sin(t / 9 + i) + SIDE * math.cos(t / 11 + j)) * 0.10
                p = p + W.unit(v) * 18
                pts.append(p)
                if caught and len(pts) > 95:
                    break
            keep = []
            for q in pts:
                if ok(q, 520, 1150):
                    keep.append(q)
                elif len(keep) > 3:
                    break
            if len(keep) > 8:
                a = int(rng.integers(0, max(1, len(keep) // 3)))
                w.part = "wind"
                w.rod(keep[a:a + 64], 15, 12, 40, WIND if (i + j) % 3 else W.BLUE)


def washing(w):
    """A line across the roofs with four things on it, all flying the same way."""
    a, b = -SIDE * 720 - UP * 690 + FROM * 330, SIDE * 720 - UP * 690 + FROM * 330
    line = lambda t: a + (b - a) * t - UP * 60 * math.sin(math.pi * t)
    w.part = "line"
    w.rod([line(t) for t in np.linspace(0, 1, 24) if ok(line(t))], 11, 11, 56, W.BLUE)
    for k, t in enumerate((0.12, 0.27, 0.73, 0.88)):
        wide = (150, 110, 110, 150)[k]
        for i in range(5):
            for j in range(3):
                q = line(t) + SIDE * (j - 1) * wide / 3 + FROM * (28 + 44 * i) - UP * (12 + 9 * i + 14 * math.sin(i * 1.3 + k))
                if ok(q):
                    w.part = "washing"
                    w.plate(q, UP + FROM * 0.35 * math.cos(i * 1.3 + k), FROM, (wide / 3 * 0.92, 9, 42), W.BLUE if (i + k) % 3 == 0 else WIND)


def build(w):
    for c, o, e in cups():
        cup(w, c, o, e)
    arms(w)
    mast(w)
    washing(w)
    wind(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lip", "cup", "arm", "vane", "tail", "lining", "collar", "cap", "mast", "washing", "line", "wind", "slate")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_c, _o, _e = next(iter(cups()))
SHOTS = {
    "whole": eye(-FROM * 860 - SIDE * 420 + UP * 560, [0, -60, 0], 112),
    "above": eye(UP * 1120 - FROM * 260, [0, 0, 0], 112),
    "cup": eye(_c + _o * 330 + UP * 60 - _e * 60, _c, 100),
    "vane": eye(SIDE * 960 - UP * 560 - FROM * 200, [0, -420, 0], 110),
}
PARTS = {"nucleus": "Teacups", "membrane": "Teacupstorm", "cytoplasm": ("Pockets", "streams"), "sky": "Leaningonit"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Starling", "Time", 4), ("Moth", "Charge", 3), ("Hedgehog", "Mass", 2))]
HIVES = []
