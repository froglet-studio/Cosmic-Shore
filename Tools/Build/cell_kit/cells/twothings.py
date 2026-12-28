"""You are being asked to run across, and there is a gate, and it only opens if it is pushed.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twothings"
SEED = 2709
NAME = "It Can Only Say Two Things and It Said All of This"
DESCRIPTION = "There is a road with a gap in it. Right round the gap, not touching, there is a collar. Put a little charge on the collar and the gap closes up and they all run across, and take it off and it opens and nobody can. That is on, and that is off. There are thousands of millions of them on a thing the size of a stamp, and the wall is so thin that now and then one of the runners is simply on the other side without having gone through. It does this thousands of millions of times a second, mostly while it waits for you."
SUBJECT = "A transistor, a gate that opens and closes a channel between source and drain on a silicon chip."
ORIGIN = {
    "maker": "light, shone through a stencil",
    "today": "waiting for you",
    "needs": "a push",
}
GATE, ROAD, RUNNER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
DECKS = (-250.0, 0.0, 250.0)


def road(w):
    """Three roads, one over another, that come up to the gap on this side and go on from it on that side."""
    for s in (-1, 1):
        for y in DECKS:
            for i in range(14):
                x = s * (430 + 45.0 * i + (0 if abs(y) > 100 else 40))
                for j in range(-3, 4):
                    p = np.array([x, y, 45.0 * j])
                    if fits(p, 440, 1120):
                        w.part = "road"
                        w.plate(p, UP, [1, 0, 0], (40, 13, 40), W.BLUE if j == 0 and i % 2 else ROAD)
                for j in (-1, 1):
                    p = np.array([x, y + 16, 158.0 * j])
                    if fits(p, 440, 1120):
                        w.part = "kerb"
                        w.plate(p, UP, [1, 0, 0], (11, 24, 41), W.BLUE)
        for i in range(9):                                                   # the wall the roads come out of
            for j in range(-6, 7):
                p = np.array([s * 1015.0, -352 + 88.0 * i, 62.0 * j])
                if fits(p, far=1135) and min(abs(p[1] - y) for y in DECKS) > 30:
                    w.part = "bank"
                    w.plate(p, [-s, 0, 0], UP, (56, 14, 80), ROAD if (i + j) % 2 else W.BLUE)


def runners(w):
    """A crowd on this side, all leaning, and two or three who are across."""
    spots = []
    for k, y in enumerate(DECKS):
        for i in range(40):
            a, b = (0.7549 * (i + 13 * k)) % 1, (0.5698 * (i + 7 * k)) % 1
            spots.append((-470 - 480 * a ** 1.5 - (40 if y == 0 else 0), y, -122 + 244 * b, 1))
        for i in range(5 - k):
            spots.append((540 + 105.0 * i + 30 * k, y, -100 + 200 * ((0.618 * (i + 3 * k)) % 1), 2))
    for x, y, z, fast in spots:
        p = np.array([x, y + 10, z])
        if not fits(p, 470, 1120):
            continue
        lean = W.unit([0.42 * fast, 1, 0])
        d = np.array([1.0, 0, 0])
        w.part = "runner"
        w.plate(p + lean * 44, d, lean, (24, 18, 32), RUNNER)
        w.plate(p + lean * 74, d, lean, (17, 17, 17), RUNNER)
        for s in (-1, 1):
            w.plate(p + UP * 14 + np.array([11.0 * s * fast - 2, 0, 6.0 * s]), [0, 0, 1], W.unit([0.6 * s, 1, 0]), (8, 8, 26), RUNNER)
        if fast == 2:
            for m in range(4):
                w.part = "streak"
                w.plate(p + UP * (30 + 14 * (m % 3)) - d * (42 + 30 * m), UP, d, (6, 6, 24), RUNNER)
    for m in range(5):                                                       # one of them is in the wall
        w.part = "through"
        w.plate(np.array([-250.0 + 125 * m, 468 + 6 * m, -20.0]), [1, 0, 0], UP, (24, 15, 46), RUNNER)


def collar(w):
    """The gate goes right round the gap and does not touch it. Inside it is a skin of glass, five of anything thick."""
    for m in range(-4, 5):
        x = 52.0 * m
        for half, name, dom, thick, step in ((505, "glass", W.BLUE, 8, 50.0), (560, "gate", GATE, 15, 56.0), (640, "gate", GATE, 11, 64.0)):
            n = int(2 * half / step)
            for e in range(4):
                f = math.tau * e / 4
                o = np.array([0, math.sin(f), math.cos(f)])
                t = np.array([0, math.cos(f), -math.sin(f)])
                for i in range(n):
                    p = np.array([x, 0, 0]) + o * half + t * (-half + step * (i + 0.5) + (half - 0.5 * step * n))
                    if name == "glass" and (m + i + e) % 3 == 0:
                        continue
                    if fits(p, 440, 1130):
                        w.part = name
                        w.plate(p, o, [1, 0, 0], (step - 6, thick, 46), W.BLUE if half == 640 and m in (-4, 4) else dom)
    for s in (-1, 1):                                                        # its two faces, in courses
        for q in range(3):
            r = 537 + 40 * q
            for e in range(4):
                f = math.tau * e / 4
                o = np.array([0, math.sin(f), math.cos(f)])
                t = np.array([0, math.cos(f), -math.sin(f)])
                n = int(2 * r / 62)
                for i in range(n):
                    w.part = "face"
                    w.plate(np.array([s * 246.0, 0, 0]) + o * r + t * (2 * r * ((i + 0.5) / n) - r), [s, 0, 0], t, (32, 11, 54), GATE if (i + q) % 4 else W.BLUE)


def wires(w):
    """Over it, the wires: some along, some across, and posts between them. There are fifteen floors of these."""
    for k in range(4):
        y = 720 + 84.0 * k
        along = k % 2 == 0
        for i in range(-4, 5):
            a = 176.0 * i + (0 if along else 30)
            for j in range(-17, 18):
                b = 58.0 * j
                p = np.array([b, y, a]) if along else np.array([a, y, b])
                if fits(p, far=1125) and not (i * 7 + k * 3) % 5 == 4:
                    w.part = "wire"
                    w.plate(p, UP, [1, 0, 0] if along else [0, 0, 1], (34, 24, 53), RUNNER if (i + k) % 3 == 0 else GATE if (i + k) % 3 == 1 else W.BLUE)
        for i in range(-3, 4):
            for j in range(-3, 4):
                p = np.array([176.0 * i + 30, y + 42, 176.0 * j])
                if (i + 2 * j + k) % 4 == 0 and k < 3 and fits(p, far=1125):
                    w.part = "post"
                    w.plate(p, [1, 0, 0], UP, (24, 24, 54), W.BLUE)
    for s in (-1, 1):
        for i in range(3):
            for e in range(4):
                f = math.tau * e / 4
                q = np.array([math.cos(f), 0, math.sin(f)])
                for k in range(8):
                    p = np.array([s * 830.0, 300 + 52.0 * k, 0]) + q * 34 + np.array([0, 0, 110.0 * (i - 1)])
                    if fits(p, far=1125):
                        w.part = "post"
                        w.plate(p, q, UP, (40, 10, 46), W.BLUE if k % 4 else RUNNER)


def ground(w):
    for i in range(-10, 11):
        for j in range(-10, 11):
            p = np.array([88.0 * i + 44 * (j % 2), -760 - 26 * ((i * 3 + j * 5) % 3 == 0), 78.0 * j])
            if fits(p, far=1130):
                w.part = "ground"
                w.plate(p, UP, [0, 0, 1], (80, 14, 70), ROAD if (i + 2 * j) % 5 else W.BLUE)


def build(w):
    runners(w)
    collar(w)
    road(w)
    wires(w)
    ground(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "runner", "streak", "through", "kerb", "glass", "gate", "face", "road", "post", "wire", "bank", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-830, 330, -640], [-120, -20, 40], 108),
    "crowd": eye([-780, 330, -480], [-300, -20, 60], 108),
    "across": eye([870, 160, -420], [260, -40, 0], 106),
    "under": eye([-640, -560, -640], [60, 120, 0], 108),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "Filings", "cytoplasm": ("Spark", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Eel", "Charge", 4), ("Ant", "Mass", 5), ("Hare", "Time", 3), ("Moth", "Space", 3))]
HIVES = []
