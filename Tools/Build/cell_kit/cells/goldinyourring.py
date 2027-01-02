"""What is left of a star that blew up: the core for the small hard cinder in the middle, round it broken shells of everything the star had made, thrown out one inside another, each shell torn into long knotted fingers all pointing away, two jets that burst out through the side, and far out a thin smooth skin where it is still ploughing into the dark.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goldinyourring"
SEED = 2620
NAME = "It Was Brighter Than All the Others"
DESCRIPTION = "It ran out of things to burn on a Tuesday. By the evening the middle had fallen in, all of it, in less time than it takes to say so, and bounced. For a fortnight it was brighter than all the others put together, and people came out in the daytime to look. This is what it was wearing. It comes off in the order that it was put on, oxygen, silicon, iron, the iron that is in your blood, and it is still going, and it does not slow down. Somewhere out in front it will bump into a cloud, and the cloud will start to think about being a sun."
ORIGIN = {
    "maker": "a star twenty times too heavy for its own good",
    "today": "three hundred and forty years after the bang, and it has not slowed down",
    "needs": "everything to fall in at once, and nowhere for it to go but out again",
}
SKIN, NET, FINGER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
JET = W.unit([0.80, 0.46, 0.38])
DOOR = W.unit([-0.12, 0.10, -1.0])


def lump(d):
    """It did not go off evenly. How far out each side of it has got."""
    return 1.02 + 0.09 * math.sin(3.1 * d[0] + 1.2) + 0.09 * math.sin(4.3 * d[1] - 2.0 * d[2]) + 0.05 * math.sin(7 * d[2] + 3 * d[0])


def net(w):
    """The inner shell: a torn net of ridges, and where three ridges meet a finger is thrown out, with a cap on it."""
    n = 128
    P = [W.unit(q + 0.085 * np.array([math.sin(i * 2.1), math.sin(i * 3.7 + 1), math.sin(i * 5.3 + 2)])) for i, q in enumerate(W.fibonacci(n))]
    A = np.array(P)
    done = set()
    for i, d in enumerate(P):
        if abs(d @ JET) > 0.90 or d @ DOOR > 0.955:
            continue
        near = np.argsort(-(A @ d))[1:4]
        for j in near:
            if (min(i, j), max(i, j)) in done or abs(P[j] @ JET) > 0.90 or P[j] @ DOOR > 0.955:
                continue
            done.add((min(i, j), max(i, j)))
            pts = []
            for t in np.linspace(0, 1, 7):
                q = W.unit(d * (1 - t) + P[j] * t)
                pts.append(q * (570 * lump(q) - 30 * math.sin(math.pi * t)))
            w.part = "net"
            w.rod(pts, 40, 14, 44, NET if (i + j) % 6 else W.BLUE, normal=W.unit(d + P[j]))
        long = 165 + 150 * ((i * 0.7549) % 1)
        r0 = 570 * lump(d)
        a, b = W.tangent_pair(d)
        lean = (a * math.sin(i * 1.3) + b * math.cos(i * 1.9)) * 34
        pts = [d * (r0 + long * t) + lean * t * t + a * 9 * math.sin(t * 6 + i) for t in np.linspace(0.04, 1, 8)]
        if np.linalg.norm(pts[-1]) > 985:
            pts = [p for p in pts if np.linalg.norm(p) < 985]
        if len(pts) < 3:
            continue
        w.part = "fingers"
        w.rod(pts, 26, 21, 40, FINGER if i % 5 else W.BLUE)
        top = pts[-1]
        for k in range(6):                                                   # the cap, curling back on itself
            f = math.tau * k / 6
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "caps"
            w.plate(top + o * 29 + d * 12, W.unit(d + o * 0.7), o, (33, 12, 38), FINGER)
            w.plate(top + o * 53 - d * 12, W.unit(o + d * 0.1), d, (38, 11, 26), FINGER)


def jets(w):
    a, b = W.tangent_pair(JET)
    for e in (-1, 1):
        for s in range(9):
            f = math.tau * s / 9
            pts = []
            for t in np.linspace(0, 1, 20):
                g = f + t * 2.6 * e
                r = 60 + 175 * t ** 1.5
                pts.append(JET * e * (478 + 560 * t) + (a * math.cos(g) + b * math.sin(g)) * r)
            pts = [p for p in pts if 462 < np.linalg.norm(p) < 1120]
            w.part = "jets"
            w.rod(pts, 32, 13, 44, SKIN if s % 3 else W.BLUE)
        for i in range(24):
            f = i * W.GOLDEN
            t = 0.30 + 0.68 * ((i * 0.7549) % 1)
            p = JET * e * (478 + 560 * t) + (a * math.cos(f) + b * math.sin(f)) * 110 * t
            if np.linalg.norm(p) < 1110:
                w.part = "jets"
                w.plate(p, a, JET, (22, 15, 48), FINGER if i % 3 else W.BLUE)


def skin(w):
    """The thin front of it, far out, in long torn sheets that are brightest where they are seen edge on."""
    for i, d in enumerate(W.fibonacci(1500)):
        patch = math.sin(2.3 * d[0] + 1.7 * d[1] + 0.6) + math.sin(3.1 * d[1] - 2.2 * d[2] + 1.1) + 0.7 * math.sin(4.4 * d[2] + 1.9 * d[0])
        if patch < 0.42 or abs(d @ JET) > 0.87 or d @ DOOR > 0.86:
            continue
        r = 1052 * (0.985 + 0.35 * (lump(d) - 1)) + 13 * math.sin(patch * 9)
        r = min(r, 1118)
        a, b = W.tangent_pair(d)
        g = W.unit(a * math.sin(2 * d[1] + d[0]) + b * math.cos(2 * d[2]) + 1e-6)
        w.part = "skin"
        w.plate(d * r, d, g, (31, 8, 84), SKIN if patch > 0.62 else W.BLUE)


def build(w):
    net(w)
    jets(w)
    skin(w)
    for i, d in enumerate(W.fibonacci(90)):                                  # the cinder's own small wind
        if d @ DOOR < 0.9:
            w.part = "wind"
            w.plate(d * (468 + 22 * ((i * 0.7549) % 1)), W.tangent_pair(d)[0], d, (13, 10, 40), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1120), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "caps", "fingers", "net", "jets", "skin", "wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(DOOR * 1160 + np.array([-60, 40, 0]), [30, 10, 0], 104),
    "between": eye(DOOR * 800 + np.array([430, 100, 0]), [640, 130, 420], 100),
    "jet": eye(JET * 700 + np.array([-150, 520, -560]), JET * 720, 98),
    "back": eye([-960, 480, 420], [0, 0, 0], 102),
}
PARTS = {"nucleus": "Isthistheone", "membrane": "Observatory", "cytoplasm": ("Tether", "disc"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Starling", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
