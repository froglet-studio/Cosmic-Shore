"""A traffic jam wave: a ring of cars going round a circular road, all going forward, and a clot of brake lights going slowly backwards through them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodyknowswhy"
SEED = 2672
NAME = "There Is Nothing at the Front of It"
DESCRIPTION = "Everybody is going forwards. There has not been an accident. There is not a cow. A long time ago, about ten to eight, somebody looked at a sign and touched the brake, and the one behind touched it a bit more, and the one behind that stopped. Those people are at work by now. They have had their coffee. But the stop is still here, and it is going backwards, at about the speed of a bicycle, and it goes through everybody, and each of them gets to the front of it and looks for what it was, and it was nothing."
ORIGIN = {
    "maker": "somebody who looked at a sign, at about ten to eight",
    "today": "twenty past, and it has got nothing to do with them now",
    "needs": "everybody to want to get on",
}
CARS, STOPPED, ROAD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
TILT = W.unit([0.10, 0.93, -0.36])
X, Z = W.tangent_pair(TILT)
CLOT = -1.15                                                                 # where the stop has got to


def on(r, f, h=0.0):
    return (X * math.cos(f) + Z * math.sin(f)) * r + TILT * h


def road(w):
    """The road, which goes round, so that whoever is in front of you is also behind."""
    for lane, r in enumerate((600, 745, 890)):
        n = int(math.tau * r / 92)
        for i in range(n):
            f = math.tau * i / n
            along = -X * math.sin(f) + Z * math.cos(f)
            w.part = "road"
            w.plate(on(r, f, -56), TILT, along, (112, 13, 86), W.BLUE)
        if lane < 2:
            for i in range(0, 44):
                f = math.tau * i / 44
                w.part = "lines"
                w.plate(on(r + 72, f, -44), TILT, -X * math.sin(f) + Z * math.cos(f), (11, 11, 40), W.BLUE)
    for r in (520, 972):
        n = int(math.tau * r / 66)
        for i in range(n):
            f = math.tau * i / n
            w.part = "rail"
            w.plate(on(r, f, -6), X * math.cos(f) + Z * math.sin(f), -X * math.sin(f) + Z * math.cos(f), (24, 13, 60), ROAD if i % 3 else W.BLUE)


def cars(w):
    """Everybody. They are far apart where it is going well, and nose to tail where it is not, and their back lights are on."""
    for lane, (r, n) in enumerate(((600, 21), (745, 26), (890, 31))):
        us = (np.arange(n) + 0.33 * lane) / n
        for i, u in enumerate(us):                                           # squeeze them together at the clot
            g = math.tau * u - math.pi
            f = CLOT + math.pi * math.copysign((abs(g) / math.pi) ** 1.75, g) + 0.02 * lane
            stop = abs(g) < 1.55
            o = X * math.cos(f) + Z * math.sin(f)
            along = -X * math.sin(f) + Z * math.cos(f)
            c = on(r, f, 0)
            kind = (i * 5 + lane * 3) % 7
            long = 92 if kind != 3 else 150
            if stop and abs(f - CLOT) * r < 40 * 0:
                continue
            dom = STOPPED if stop else CARS
            w.part = "cars"
            w.plate(c + TILT * 4, TILT, along, (66, 46 if stop else 31, long), dom)
            if kind == 3:                                                    # a lorry
                w.plate(c + TILT * 84 - along * 20, TILT, along, (66, 104, long * 0.70), dom if stop else W.BLUE)
                w.plate(c + TILT * 58 + along * 56, TILT, along, (60, 54, 34), W.BLUE)
            else:
                w.plate(c + TILT * 46 - along * 4, TILT, along, (52, 34, 50), W.BLUE if kind % 2 else dom)
            for s in (-1, 1):
                w.part = "lights"
                back = c - along * (long / 2 + 9) + o * 17 * s - TILT * 8
                w.plate(back, along, o, (15 if stop else 9, 9, 15 if stop else 9), STOPPED if stop else W.BLUE)
                for e in (-1, 1):
                    w.part = "wheels"
                    w.plate(c + along * long * 0.30 * e + o * 31 * s - TILT * 26, o, along, (21, 9, 21), ROAD)


def wave(w):
    """The stop itself, going backwards through them at the speed of a bicycle: arrows, over the top, pointing the wrong way."""
    for k in range(9):
        f = CLOT - 0.15 - 0.19 * k
        along = X * math.sin(f) - Z * math.cos(f)
        o = X * math.cos(f) + Z * math.sin(f)
        s = 1 - 0.075 * k
        for e in (-1, 1):
            w.part = "arrows"
            w.plate(on(745, f, 190) + o * 46 * e * s - along * 42 * s, TILT, along - o * 0.95 * e, (34 * s, 18, 138 * s), STOPPED)
    for k in range(5):                                                       # and in front of it, where there is nothing
        f = CLOT + 0.70 + 0.30 * k
        w.part = "sign"
        o = X * math.cos(f) + Z * math.sin(f)
        if k == 2:
            for j in range(5):
                w.plate(on(1030, f, 10 + 52 * j), o, TILT, (15, 15, 48), W.BLUE)
            for i in range(10):
                g = math.tau * i / 10
                side = -X * math.sin(f) + Z * math.cos(f)
                q = side * math.cos(g) + TILT * math.sin(g)
                w.plate(on(1030, f, 340) + q * 74, q, np.cross(o, q), (19, 24, 46), ROAD)


def build(w):
    wave(w)
    cars(w)
    road(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lights", "cars", "arrows", "sign", "wheels", "rail", "lines", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([260, 430, -1040], [40, -60, 0], 112),
    "in it": eye([420, 260, -1060], [160, -60, -420], 100),
    "nothing": eye([1060, 420, 200], [420, 0, 160], 104),
    "above": eye([60, 1130, 60], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Trafficjam", "cytoplasm": ("Bolt", "layers"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 4), ("Hare", "Time", 4), ("Raccoon", "Space", 3), ("Firefly", "Charge", 3))]
HIVES = []
