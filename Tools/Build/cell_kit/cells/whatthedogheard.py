"""Inside a nose: a roof of hairy nerve ends hanging down in the slime, each with one sort of lock, and small scented things of different shapes drifting up to try themselves in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whatthedogheard"
SEED = 2649
NAME = "It Is Not a Smell, It Is a Shape"
DESCRIPTION = "The soup has gone past the end of it, and some of the soup came in. It is only bits. They are all shapes. They float up to the roof, where it is wet, and there are ten million small wires hanging down, and each one has a lock on it, and there are about four hundred sorts of lock. One of the bits goes into three of them and not into the others. That is onions. It goes straight upstairs, it does not stop at the desk, and you are six, and it is raining, and somebody is in the kitchen."
ORIGIN = {
    "maker": "a nose, that belongs to somebody who is not thinking about it",
    "today": "coming in from the garden at about ten to one",
    "needs": "onions, a little slime, and four hundred sorts of lock",
}
WIRES, HAIRS, SCENT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def roof(w):
    """The roof: a plate of bone full of holes, and under it the nerve ends side by side, each with its tuft of wet hairs hanging down."""
    for i in range(46):
        f, u = i * W.GOLDEN, (i + 0.5) / 46
        r = 800 * math.sqrt(u)
        o = np.array([math.cos(f), 0, math.sin(f)])
        y = 640 - 0.00050 * r * r
        c = o * r + UP * y
        n = W.unit(UP + o * r * 0.0009)
        for q in W.fibonacci(13):                                            # the body of it
            w.part = "nerve ends"
            w.plate(c + (q * 44) * [1, 1.35, 1], q, W.tangent_pair(q)[0], (38, 13, 40), WIRES if q[1] < 0.75 else W.BLUE)
        for k in range(4):                                                   # the wire that goes straight upstairs
            p = c + n * (76 + 54 * k) - o * r * 0.05 * k
            if np.linalg.norm(p) < 1120:
                w.part = "wires"
                w.plate(p, o, n, (15, 15, 50), WIRES)
        m = 7
        for j in range(m):                                                   # the hairs
            g = math.tau * j / m + i
            v = np.array([math.cos(g), 0, math.sin(g)])
            pts = [c - n * (52 + 44 * t) + v * (14 + 21 * t + 9 * math.sin(t * 2 + i)) for t in range(5)]
            pts = [p if np.linalg.norm(p) > 462 else W.unit(p) * 462 for p in pts]
            w.part = "hairs"
            w.rod(pts, 12, 12, 46, HAIRS, normal=v)
    for i in range(170):                                                     # the bone, over the top
        f, u = i * W.GOLDEN, (i + 0.5) / 170
        r = 830 * math.sqrt(u)
        o = np.array([math.cos(f), 0, math.sin(f)])
        p = o * r + UP * (800 - 0.00050 * r * r)
        if np.linalg.norm(p) < 1120 and i % 5:
            w.part = "bone"
            w.plate(p, UP + o * 0.3, o, (72, 17, 72), W.BLUE)


def scents(w):
    """The bits, which are all shapes: rings, chains, forks, and a round one that goes into three locks and not the others."""
    for i in range(34):
        f = i * W.GOLDEN
        r = 500 + 470 * ((i * 0.7549) % 1)
        y = -720 + 1050 * ((i * 0.5698) % 1)
        c = np.array([r * math.cos(f), y, r * math.sin(f)])
        if not 560 < np.linalg.norm(c) < 1050 or c[2] < -760:
            continue
        a, b = W.tangent_pair(W.fibonacci(34)[(i * 11) % 34])
        kind = i % 4
        if kind == 0:
            spots = [(math.cos(k * math.pi / 3) * 50, math.sin(k * math.pi / 3) * 50) for k in range(6)] + [(100, 0), (145, 26)]
        elif kind == 1:
            spots = [(-110 + 44 * k, 22 * (-1) ** k) for k in range(6)]
        elif kind == 2:
            spots = [(0, 0), (48, 26), (-48, 26), (0, -54), (92, 4), (-92, 4)]
        else:
            spots = [(math.cos(k * math.tau / 5) * 42, math.sin(k * math.tau / 5) * 42) for k in range(5)] + [(-92, 0), (0, 96)]
        for k, (x, z) in enumerate(spots):
            ball(w, c + a * x + b * z, 24, SCENT if k < 6 else W.BLUE, "scents", 7, 13)


def door(w):
    """The way it came in: the hole at the front, with stiff hairs round it, and three shelves to make it swirl."""
    for m in range(3):
        for i in range(26):
            a = math.pi * (0.12 + 0.76 * i / 25)
            for k in range(3):
                r = 690 + 120 * m + 26 * math.sin(i * 0.8)
                y = -350 - 170 * m + 36 * math.sin(a * 3 + m) - 30 * k * k * 0.5
                p = np.array([(r + 46 * k) * math.cos(a), y, (r + 46 * k) * math.sin(a)])
                if np.linalg.norm(p) < 1120:
                    w.part = "shelves"
                    w.plate(p, UP + np.array([math.cos(a), 0, math.sin(a)]) * 0.4 * k, [math.cos(a), 0, math.sin(a)], (78, 17, 44), WIRES if (i + k) % 6 else W.BLUE)
    c = np.array([0.0, -830, -420])
    n = W.unit([0, -0.72, -0.45])
    a, b = W.tangent_pair(n)
    for i in range(30):
        f = math.tau * i / 30
        o = a * math.cos(f) + b * math.sin(f)
        for k in range(3):
            w.part = "nostril"
            w.plate(c + o * (226 + 34 * k) + n * (20 - 26 * k), o + n * (1 - k), np.cross(n, o), (44, 19, 50), WIRES if k else W.BLUE)
        if i % 2:
            w.part = "stiff hairs"
            w.rod([c + o * (200 - 62 * t) + n * (6 + 16 * t) for t in (0, 1, 2)], 13, 12, 44, HAIRS, normal=n)


def build(w):
    scents(w)
    roof(w)
    door(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "scents", "hairs", "nerve ends", "wires", "stiff hairs", "nostril", "shelves", "bone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-240, 60, -1130], [0, 60, 0], 110),
    "under the roof": eye([-560, 60, -560], [240, 420, 200], 106),
    "door": eye([420, -960, -440], [-60, -200, 0], 106),
    "bits": eye([880, -60, -480], [0, 60, 60], 104),
}
PARTS = {"nucleus": "Chinashop", "membrane": "Wrongwayround", "cytoplasm": ("Spore", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Chaetoceros", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Moth", "Charge", 4), ("Koi", "Space", 3), ("Gecko", "Time", 3))]
HIVES = []
