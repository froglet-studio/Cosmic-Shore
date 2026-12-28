"""Liquid helium two degrees from nothing: creeping up the inside of its cup and over the lip and dripping off the bottom, spouting when it is warmed, and turning only in whole whirls.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thefountain"
SEED = 2635
NAME = "It Climbs Out of the Cup"
DESCRIPTION = "It boiled and boiled and got colder, and then it stopped, all at once, and lay there, perfectly still. Something had come over it. It had no thickness any more. It went up the inside of the cup, a film of it, and over the top, and down the outside, and hung a drop on the bottom, and the drop fell, and in a while the cup was empty. If you stir it, it will not stir. Or it will, but only by one, or by two."
ORIGIN = {
    "maker": "a very good pump, and a man in Leiden in a woollen waistcoat",
    "today": "two degrees above nothing at all",
    "needs": "to be so cold that it forgets how to be thick",
}
FILM, WHIRL, SPOUT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
LIP, FLOOR = 330.0, -640.0


def side(y):
    """How wide the cup is at a height: a round-bottomed cup, a little open at the top."""
    t = (y - FLOOR) / (LIP - FLOOR)
    return 640 * min(1.0, max(0.0, t * 3.2)) ** 0.42 + 60 * max(0, t) ** 2


def cup(w):
    for j in range(12):
        y = FLOOR + (LIP - FLOOR) * (j + 0.5) / 12
        r = side(y)
        n = max(8, int(math.tau * r / 104))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(a), 0, math.sin(a)])
            if o[2] < -0.45 and j > 2 or (i + j) % 3 == 0:
                continue                                                     # glass, so mostly not seen
            slope = (side(y + 5) - side(y - 5)) / 10
            w.part = "cup"
            w.plate(UP * y + o * (r + 22), o - UP * slope, UP + o * slope, (92, 13, 74), W.BLUE)


def film(w):
    """The film, on its way: up the inside in tongues, over the lip, down the outside and round underneath."""
    for i in range(30):
        a = math.tau * i / 30
        o = np.array([math.cos(a), 0, math.sin(a)])
        t = np.cross(UP, o)
        if o[2] < -0.72:
            continue
        low = -270 + 90 * math.sin(i * 1.7)
        path = [UP * y + o * (side(y) - 14) for y in np.arange(low, LIP + 1, 46)]
        path += [UP * (LIP + 42 * math.sin(f)) + o * (side(LIP) + 28 - 42 * math.cos(f)) for f in np.linspace(0.3, math.pi - 0.3, 5)]
        end = FLOOR + 40 + 150 * ((i * 0.618) % 1) + (330 if i % 3 == 0 else 0)
        path += [UP * y + o * (side(y) + 58) for y in np.arange(LIP - 30, end, -46)]
        w.part = "film"
        for k, (p, q) in enumerate(zip(path, path[1:])):
            w.plate((p + q) / 2, np.cross(q - p, t), q - p, (86 + 28 * math.sin(i * 2.3 + k * 0.4), 13, np.linalg.norm(q - p) * 0.92), FILM if (i + k) % 9 else W.BLUE)
    for m, (y, s) in enumerate(((-760, 74), (-905, 52), (-1020, 38))):       # the drop on the bottom, and the ones before it
        for q in W.fibonacci(26):
            w.part = "drops"
            stretch = 1.35 if m == 0 and q[1] > 0 else 1
            w.plate(UP * y + q * [s, s * stretch, s], q, W.tangent_pair(q)[0], (s * 0.6, 12, s * 0.6), FILM if q[1] < 0.6 else W.BLUE)


def whirls(w):
    """It will only turn by one, or by two: thin whirls, all exactly alike, standing in the liquid in even rows."""
    for i in range(-3, 4):
        for k in range(-3, 4):
            x, z = 176.0 * (i + 0.5 * (k % 2)), 152.0 * k
            r = math.hypot(x, z)
            if not 440 < r < 585:
                continue
            for j in range(26):
                f = j * 0.95
                y = -440 + 24 * j
                q = np.array([x + 34 * math.cos(f), y, z + 34 * math.sin(f)])
                if math.hypot(q[0], q[2]) < side(y) - 30:
                    w.part = "whirls"
                    w.plate(q, [math.cos(f), 0, math.sin(f)], [-math.sin(f), 0.7, math.cos(f)], (19, 12, 36), WHIRL)
    for j, r in enumerate(np.arange(478, 640, 40)):                          # the top of it, quite flat, not a bubble anywhere
        n = int(math.tau * r / 72)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            if math.sin(a) < -0.55:
                continue
            w.part = "top"
            w.plate([r * math.cos(a), 212, r * math.sin(a)], UP, [math.cos(a), 0, math.sin(a)], (66, 11, 35), WHIRL if (i + j) % 6 else W.BLUE)


def spout(w):
    """Somebody has warmed it with a small lamp, and it goes straight up, all by itself, and opens like an umbrella."""
    for i in range(26):
        a = math.tau * i / 26
        o = np.array([math.cos(a), 0, math.sin(a)])
        pts = [UP * (470 + 480 * u) + o * (46 + 14 * u) for u in np.linspace(0, 1, 9)] if i % 2 else []
        reach = 330 + 70 * math.sin(i * 2.7)
        pts += [UP * (950 + 95 * math.sin(math.pi * min(1, 1.15 * u)) - 420 * u ** 2.4) + o * (60 + reach * u) for u in np.linspace(0.06, 1, 12)]
        w.part = "spout"
        w.rod([p for p in pts if np.linalg.norm(p) < 1135], 30, 14, 46, SPOUT, normal=o if i % 2 else UP)
    for i in range(40):
        a, u = i * W.GOLDEN, (i * 0.7549) % 1
        p = np.array([math.cos(a), 0, math.sin(a)]) * (380 + 90 * u) + UP * (500 - 130 * u + 60 * math.sin(i))
        w.part = "spray"
        w.plate(p, W.unit([math.cos(a), 1, math.sin(a)]), [math.cos(a), -1, math.sin(a)], (16, 16, 30), SPOUT)
    for i in range(8):                                                       # the lamp's small cage
        a = math.tau * i / 8
        w.part = "spout"
        w.rod([UP * y + np.array([math.cos(a), 0, math.sin(a)]) * (120 - 70 * (y - 458) / 60 if y > 458 else 120) for y in (446, 470, 500)], 24, 14, 30, WHIRL)


def build(w):
    whirls(w)
    cup(w)
    film(w)
    spout(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "drops", "spout", "whirls", "film", "spray", "top", "cup")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-150, 130, -1155], [0, 40, 0], 108),
    "lip": eye([-820, 640, -500], [0, 260, 0], 100),
    "under": eye([420, -920, -520], [0, -260, 40], 100),
    "above": eye([360, 1040, -420], [0, 330, 0], 104),
}
PARTS = {"nucleus": "Allofthem", "membrane": "Shallibemother", "cytoplasm": ("Brewup", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Coccolith", "element": "Space", "count": 4, "cap": 5, "sites": W.WATER, "scale": 0.7},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 3), ("Koi", "Space", 3), ("Moth", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
