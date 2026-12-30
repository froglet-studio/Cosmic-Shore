"""A gravitational wave detector: two long arms at a right angle, light sent down both and back again and set against itself, mirrors hung on glass threads, and a ripple going through it all.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fourkilometres"
SEED = 2674
NAME = "It Shook by Less Than Nothing and They Heard It"
DESCRIPTION = "It is two corridors, and they are both exactly as long as each other. Light goes down one and light goes down the other, and it comes back, and one lot is put against the other lot and there is nothing there, it is dark, because they are the same. That is all it does. It sits there being the same. Then one Monday it was not. One corridor was longer, by a bit so small that there is nothing to say it is as small as, and then the other one was, and then the first one. It went whoop. Two black holes had bumped, a thousand million years ago, and that was the floor moving."
ORIGIN = {
    "maker": "two black holes, a thousand million years ago, and some people who thought they would listen",
    "today": "a Monday, at nine minutes to ten",
    "needs": "to be the same, and the same, and the same, and then not",
}
TUBE, RIPPLE, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
ONE = W.unit([-0.80, -0.06, -0.60])
TWO = W.unit([0.76, -0.06, -0.64])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def arm(w, way, s):
    """One corridor, with its lid off so that you can see the light go down it, and a mirror at the end hung on four threads."""
    side = W.unit(np.cross(way, UP))
    up = np.cross(side, way)
    for j in range(8):
        x = 512 + 62 * j
        for i in range(9):
            f = math.pi + math.pi * (i - 0.5) / 7
            if i == 8:
                continue
            o = side * math.cos(f) + up * math.sin(f)
            w.part = "corridors"
            w.plate(way * x + o * 126, o, way, (50, 17, 54), TUBE if j % 3 else W.BLUE)
        for e in (-1, 1):
            w.part = "beams"
            w.plate(way * x + side * 24 * e, up, way, (23, 23, 56), LIGHT)
    c = way * 1010
    for i in range(20):                                                      # the mirror
        r = 88 * math.sqrt((i + 0.5) / 20)
        f = i * W.GOLDEN
        w.part = "mirrors"
        w.plate(c + (side * math.cos(f) + up * math.sin(f)) * r, way, up, (36, 30, 36), W.BLUE if i % 5 else LIGHT)
    for e in (-1, 1):
        for g in (-1, 1):
            pts = [c + side * 70 * e + way * 14 * g + up * (92 + 60 * t) for t in np.linspace(0, 5, 11)]
            pts = [p for p in pts if np.linalg.norm(p) < 1130]
            if len(pts) > 1:
                w.part = "threads"
                w.rod(pts, 7, 7, 30, W.BLUE)


def rings(w):
    """The ripple: rings of small weights hanging in nothing, pulled long one way and then long the other, one behind another as it goes by."""
    way = W.unit([0.10, 0.62, 0.78])
    a, b = W.tangent_pair(way)
    for m in range(12):
        h = -620 + 152 * m
        s = 0.24 * math.sin(m * 1.05) * (0.55 + 0.06 * m)
        r = 720 - 0.00020 * h * h
        n = 44
        for i in range(n):
            f = math.tau * i / n
            q = way * h + (a * math.cos(f) * (1 + s) + b * math.sin(f) * (1 - s)) * r
            if not 462 < np.linalg.norm(q) < 1125:
                continue
            if any(q @ d > 380 and np.linalg.norm(q - d * (q @ d)) < 190 for d in (ONE, TWO)):
                continue
            o = W.unit(a * math.cos(f) + b * math.sin(f))
            w.part = "ripple"
            w.plate(q, o, np.cross(way, o), (30, 13, 46 + 90 * abs(s)), RIPPLE if i % 6 else W.BLUE)


def cause(w):
    """What did it, a very long way off: two of them, going round each other as fast as anything has ever gone, and the ripples winding out."""
    c = np.array([250.0, 640, 660])
    n0 = W.unit([-0.25, -0.62, -0.74])
    a, b = W.tangent_pair(n0)
    for s in (-1, 1):
        ball(w, c + a * 92 * s, 60, W.BLUE, "two of them", 20, 15)
        for k in range(26):
            f = 0.30 * k
            r = 104 + 10.5 * k
            q = c + (a * math.cos(f) + b * math.sin(f)) * r * s
            if 455 < np.linalg.norm(q) < 1130:
                w.part = "winding out"
                w.plate(q, n0, -a * math.sin(f) + b * math.cos(f), (34 - 0.7 * k, 15, 34), LIGHT)


def middle(w):
    """The house in the middle, where the two lots of light are put against each other, and a screen that has always been dark."""
    c = np.array([0.0, -40, -505])
    q = W.unit(ONE - TWO)
    for i in range(3):
        for k in range(3):
            w.part = "splitter"
            w.plate(c + UP * 52 * (i - 1) + np.cross(UP, q) * 52 * (k - 1), q, UP, (47, 13, 47), W.BLUE)
    for i in range(17):                                                      # what it drew: the same, the same, and then whoop
        t = i / 16
        y = 84 * math.sin(3.0 + 16 * t ** 2.6) * t ** 2.2 if t < 0.93 else 0
        w.part = "whoop"
        w.plate(np.array([-330 + 660 * t, -520 + y, -640]), [0, 0.3, -1], [1, 0, 0], (32, 30, 38), LIGHT)
    for x in range(-4, 5):
        for y in (-1, 1):
            w.part = "screen"
            w.plate([90.0 * x, -520 + 140 * y, -628], [0, 0.3, -1], [1, 0, 0], (17, 17, 82), TUBE)
    for i in range(-6, 7):                                                   # the desert it is in
        for k in range(-6, 7):
            p = np.array([146.0 * i, -800 + 16 * math.sin(i * 1.3 + k * 0.7), 146.0 * k])
            if np.linalg.norm(p) < 1105:
                w.part = "desert"
                w.plate(p, UP + np.array([math.cos(i * 1.3 + k * 0.7), 0, 0]) * -0.12, [0, 0, 1], (128, 13, 128), W.BLUE if (i + k) % 3 else TUBE)


def build(w):
    middle(w)
    arm(w, ONE, -1)
    arm(w, TWO, 1)
    cause(w)
    rings(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whoop", "splitter", "mirrors", "beams", "two of them", "threads", "winding out", "corridors", "screen", "ripple", "desert")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 520, -1030], [0, -20, -60], 118),
    "arm": eye([-300, 260, -1080], [-560, -40, -420], 98),
    "what did it": eye([-420, 960, -160], [180, 460, 520], 100),
    "desert": eye([420, -330, -1020], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Lightbulb", "membrane": "Itisallintheneck", "cytoplasm": ("Dust", "layers"), "sky": "Mostofithere"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 4), ("Starling", "Space", 4), ("Beetle", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
