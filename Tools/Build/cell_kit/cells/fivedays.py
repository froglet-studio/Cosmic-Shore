"""It breathes in and out every five days, and that is how we know how far away everything is.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fivedays"
SEED = 2690
NAME = "It Breathes Every Five Days, So We Know How Far"
DESCRIPTION = "There is a kind of star that cannot keep still. Its skin lets the heat out and it sinks, and the sinking shuts the heat in, and it swells, and so on for ever, once in five days for this one. Henrietta Leavitt looked at glass plates of them in 1908 and saw that the slow ones are the bright ones. So if you count how long one takes, you know how bright it is, and if you know how bright it is, you know how far off it must be. Here is one breath of it, in ten slices, going round."
SUBJECT = "A Cepheid variable star swelling and shrinking, used by Henrietta Leavitt to measure how far away galaxies are."
ORIGIN = {
    "maker": "a star that cannot keep its heat in or let it out",
    "today": "the third day, and swelling",
    "needs": "somebody patient, with a great many photographs",
}
HOT, COOL, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.20, 0.88, -0.42])
A, B = W.tangent_pair(AXIS)
#        how big the star is at each of the ten moments, and how bright: up quickly, down slowly
BREATH = ((500, 0.30), (560, 0.62), (690, 1.0), (800, 0.92), (850, 0.80), (820, 0.68), (750, 0.56), (670, 0.46), (590, 0.38), (530, 0.32))


def way(lat, lon):
    return (A * math.cos(lon) + B * math.sin(lon)) * math.cos(lat) + AXIS * math.sin(lat)


def slices(w):
    """One breath of the star in ten slices, going round, each as big as the star was at that moment."""
    for k, (r, bright) in enumerate(BREATH):
        lon0 = math.tau * k / 10
        dom = HOT if bright > 0.65 else COOL
        for j in range(-8, 9):
            lat = 0.142 * j
            wide = math.tau / 10 * 0.90
            n = max(1, int(wide * r * math.cos(lat) / 50))
            for i in range(n):
                lon = lon0 + wide * ((i + 0.5) / n - 0.5)
                d = way(lat, lon)
                w.part = "skin"
                w.plate(d * (r + 9 * math.sin(7 * lon + 5 * lat)), d, AXIS - d * float(d @ AXIS), (wide * r * math.cos(lat) / n * 0.82, 11, 0.142 * r * 0.80), W.BLUE if (i * 5 + j * 3 + k) % 13 == 0 else dom)
        for s in (-1, 1):                                                    # its cut sides: the layers in it, one line for each
            for m, rr in enumerate(np.arange(478, r - 24, 46)):
                for j in range(-7, 8):
                    d = way(0.15 * j, lon0 + s * wide / 2)
                    w.part = "cut side"
                    w.plate(d * rr, way(0, lon0 + s * wide / 2 + math.pi / 2), AXIS - d * float(d @ AXIS), (15, 9, 0.15 * rr * 0.72), LIGHT)


def curve(w):
    """Round the outside, how bright it was at every hour of the five days, ruled up as a row of bars."""
    n = 150
    for i in range(n):
        f = math.tau * i / n
        x = (i / n * 10) % 10
        a, b = BREATH[int(x)][1], BREATH[(int(x) + 1) % 10][1]
        h = a + (b - a) * (x - int(x))
        o = way(0, f)
        base = o * 900 - AXIS * 690
        for m in range(max(1, int(h * 9))):
            q = base + AXIS * (30 + 33 * m)
            if fits(q, far=1140):
                w.part = "brightness"
                w.plate(q, o, AXIS, (21, 13, 24), LIGHT if m < int(h * 9) - 1 else W.BLUE)


def glass(w):
    """The photographs: two glass plates, with the stars black on them and a ring in ink round the one that changes."""
    for s, big in ((-1, 0), (1, 1)):
        c = AXIS * s * 830 + (A * 0.5 + B * 0.2) * s * 260
        n = W.unit(c)
        p, q = W.tangent_pair(n)
        for i in range(-6, 7):
            for j in (-5, 5):
                w.part = "glass"
                w.plate(c + p * 56 * i + q * 56 * j, n, p, (17, 13, 49), COOL)
        for j in range(-4, 5):
            for i in (-6, 6):
                w.part = "glass"
                w.plate(c + p * 56 * i + q * 56 * j, n, q, (17, 13, 49), COOL)
        rng = np.random.default_rng(8)
        for _ in range(64):
            x, y = rng.uniform(-300, 300), rng.uniform(-245, 245)
            if math.hypot(x - 90, y + 40) > 92:
                t = 9 + 17 * rng.random() ** 3
                w.part = "star on the glass"
                w.plate(c + p * x + q * y, n, p, (t, 11, t), W.BLUE)
        mid = c + p * 90 - q * 40
        t = 26 + 38 * big
        w.part = "the one that changes"
        w.plate(mid, n, p, (t, 24, t), HOT)
        for i in range(16):
            f = math.tau * i / 16
            o = p * math.cos(f) + q * math.sin(f)
            w.part = "ink"
            w.plate(mid + o * 74, n, np.cross(n, o), (12, 14, 22), LIGHT)


def build(w):
    glass(w)
    slices(w)
    curve(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the one that changes", "ink", "glass", "star on the glass", "skin", "brightness", "cut side")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-560, 520, -860], [0, -40, 0], 112),
    "side": eye([900, 60, -640], [0, -40, 0], 108),
    "glass": eye([-240, 1110, 60], [0, 0, 0], 112),
    "back": eye([420, 660, 840], [0, -40, 0], 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Constellation", "cytoplasm": ("Dust", "rays"), "sky": "Beacon"}
FLORA = [
    {"species": "CenturyPlant", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Dahlia", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Diadem", "Charge", 3), ("Turtle", "Time", 2), ("Firefly", "Mass", 5), ("Nightjar", "Space", 3))]
HIVES = []
