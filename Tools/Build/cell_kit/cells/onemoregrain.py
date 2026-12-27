"""One more grain, and nothing happens. One more grain, and nothing happens.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onemoregrain"
SEED = 2747
NAME = "It Was Not That One's Fault"
DESCRIPTION = "Let sand run out of your hand and it makes a heap. The heap gets steeper, and then it is as steep as it is ever going to be, and it stays like that. After that nobody can say. The next grain may just sit there. It may move two others. It may bring down one whole side. They tried it for years with a balance and a very slow drip. There are a lot of little slides, and not many big ones, and there is no such thing as the usual size. Hills do it, and forests on fire, and the price of wheat. It is no good asking which grain it was."
SUBJECT = "A sandpile at its critical slope, avalanches of every size, self-organised criticality."
ORIGIN = {
    "maker": "somebody with a balance and a good deal of patience",
    "today": "it is exactly as steep as it can be",
    "needs": "one more",
}
SAND, BRASS, SLIDE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TOP = -455.0


def slid(f, r):
    """How far inside the slide this place is: a scar that opens out as it goes down."""
    d = (f + math.pi / 2 + 0.12 + 0.10 * math.sin(r / 90) + math.pi) % math.tau - math.pi
    return abs(d) - (0.20 + 0.36 * min(1, r / 620)) if r > 120 else 1.0


def heap(w):
    rng = np.random.default_rng(3)
    for m in range(17):
        r = 26 + 41.0 * m
        n = max(5, int(math.tau * r / 42))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            in_ = slid(f, r) < 0
            y = TOP - 0.60 * r - (34 if in_ else 0)
            o = np.array([math.cos(f), 0, math.sin(f)])
            edge = abs(slid(f, r)) < 0.05
            up = W.unit(o * 0.55 + UP + 0.16 * rng.normal(size=3))
            w.part = "scar" if in_ else "sand"
            w.plate(o * r + UP * y, up, W.unit(o - 0.6 * UP), (math.tau * r / n - 5, 17 if edge else 12, 43), W.BLUE if edge or (not in_ and rng.random() < 0.10) else SLIDE if in_ else SAND)


def slide(w):
    """The ones that are going. They get further apart as they go, and some are off the edge."""
    rng = np.random.default_rng(9)
    for i in range(330):
        r = 150 + 780 * (i / 330) ** 0.8
        f = -math.pi / 2 - 0.12 + rng.uniform(-1, 1) * (0.14 + 0.38 * min(1, r / 620))
        y = TOP - 0.60 * r + 34 + rng.uniform(0, 95) * (0.3 + r / 700) - max(0, r - 690) * 0.4
        p = np.array([math.cos(f) * r, y, math.sin(f) * r])
        if fits(p, 470, 1140):
            a = W.unit(rng.normal(size=3))
            b = W.tangent_pair(a)[0]
            c = np.cross(a, b)
            s = rng.uniform(17, 30)
            w.part = "going"
            for q, t in ((a, b), (-a, c), (b, a)):
                w.plate(p + q * s * 0.5, q, t, (s, 9, s), SLIDE)


def pan(w):
    """What it is standing on, and the three chains."""
    for r, y in ((742, -838), (780, -812), (806, -772)):
        n = int(math.tau * r / 62)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            tilt = {742: 0.1, 780: 0.8, 806: 2.4}[r]
            w.part = "pan"
            w.plate(o * r + UP * y, W.unit(UP - o * tilt), W.unit(o + UP * tilt), (math.tau * r / n - 4, 15, 40), BRASS if i % 6 else W.BLUE)
    for k in range(3):
        f = math.tau * k / 3 + math.pi / 2
        a = np.array([math.cos(f) * 806, -745, math.sin(f) * 806])
        b = np.array([math.cos(f) * 150, 985, math.sin(f) * 150])
        for i in range(31):
            t = (i + 0.5) / 31
            p = a + (b - a) * t + np.array([math.cos(f), 0, math.sin(f)]) * 330 * math.sin(math.pi * t) ** 0.9
            q = a + (b - a) * (t + 0.02) + np.array([math.cos(f), 0, math.sin(f)]) * 330 * math.sin(math.pi * min(1, t + 0.02)) ** 0.9
            u = W.unit(q - p)
            s = W.unit(np.cross(u, UP + 0.01))
            n_ = np.cross(u, s) if i % 2 else s
            across = np.cross(u, n_)
            if not fits(p, 470, 1165):
                continue
            w.part = "chain"
            for e in (-1, 1):
                w.plate(p + across * 17 * e, n_, u, (10, 12, 58), BRASS)
                w.plate(p + u * 28 * e, n_, across, (10, 12, 26), W.BLUE)


def funnel(w):
    """Where it comes from, and the thread of it coming down: there is always one more."""
    for m in range(9):
        y = 560 + 47.0 * m
        r = 24 + (0 if m < 2 else 7.2 * (m - 1) ** 1.75)
        n = max(6, int(math.tau * r / 40))
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "funnel"
            w.plate(o * r + UP * y, W.unit(o - UP * (0 if m < 2 else 0.75)), UP, (math.tau * r / n - 4, 13, 52), BRASS if m not in (2, 8) else W.BLUE)
    for i in range(18):
        w.part = "drip"
        y = 466 + 5.2 * i
        if i % 6 == 0:
            for q in W.fibonacci(8):
                w.plate(np.array([0, y, 0]) + q * 9, q, W.tangent_pair(q)[0], (12, 7, 12), SLIDE)


def build(w):
    funnel(w)
    pan(w)
    slide(w)
    heap(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "going", "funnel", "chain", "pan", "drip", "sand", "scar")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 330, -1140], [0, -120, 0], 112),
    "slide": eye([-420, -260, -1090], [0, -720, -380], 96),
    "funnel": eye([560, 420, -900], [0, 700, 0], 96),
    "side": eye([1080, -80, -200], [0, -500, 0], 108),
}
PARTS = {"nucleus": "Hourglass", "membrane": "Hourglasses", "cytoplasm": ("Snowflake", "layers"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
