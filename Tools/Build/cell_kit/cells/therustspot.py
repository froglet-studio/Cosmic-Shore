"""It is a spot of rust on a gate, and it is a battery, and nobody is using it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "therustspot"
SEED = 2737
NAME = "It Would Rather Be Earth Again"
DESCRIPTION = "It took a great fire to make it stop being earth, and it has been trying to get back ever since. All it wants is a drop of water. In the middle of the drop it gives itself away, a bit at a time, and there is a pit, and round the edge of the drop, where there is more air, somebody is taking what it gives. So there is a current, going round and round in a wet spot on a gate, and nobody is using it. It swells up and lifts the paint and lets in the next drop. All the reds in the desert are that. Mars is that."
SUBJECT = "Rust, a drop of water on iron corroding it like a small battery, with a pit in the middle and a ring of rust."
ORIGIN = {
    "maker": "one drop of rain",
    "today": "since about Tuesday",
    "needs": "paint, and it had some, once",
}
WATER, IRON, RUST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
DECK = -470.0


def gate(w):
    """The top bar of the gate, with a pit in it, and the paint coming up."""
    for m in range(16):
        r = 30 + 62.0 * m
        n = max(5, int(math.tau * r / 66))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            pit = max(0.0, 1 - (r / 420) ** 2)
            y = DECK - 330 * pit - 0.00016 * r * r
            p = np.array([r * math.cos(f), y, r * math.sin(f)])
            if fits(p, 440, 1130):
                slope = 330 * 2 * r / 420 ** 2 if r < 420 else 0
                w.part = "iron"
                w.plate(p, W.unit([-slope * math.cos(f), 1, -slope * math.sin(f)]), W.unit([math.cos(f), slope, math.sin(f)]), (math.tau * r / n - 5, 8.5, 58 * math.hypot(1, slope * 0.8)), IRON if (i * 3 + m) % 5 else W.BLUE)
    for i in range(-4, 5):                                                   # the rest of the gate, going down
        for z in (-1,):
            for k in range(8):
                p = np.array([150.0 * i, -650 - 62.0 * k, 470.0])
                if fits(p, far=1130):
                    w.part = "bar"
                    w.plate(p, [0, 0, -1], UP, (42, 42, 56), W.BLUE if k % 4 else IRON)


def drop(w):
    """The drop, sitting on it. There is a way in at the front."""
    for i, q in enumerate(W.fibonacci(520)):
        if q[1] < -0.10 or (q[2] < -0.70 and q[1] < 0.62):
            continue
        p = np.array([q[0] * 990, DECK + 90 + q[1] * 850, q[2] * 990])
        if fits(p, 500, 1140):
            n = W.unit([q[0] / 990, q[1] / 850, q[2] / 990])
            w.part = "drop"
            w.plate(p, n, W.tangent_pair(n)[0], (74, 9, 74) if i % 3 else (44, 14, 44), WATER if i % 3 == 0 else W.BLUE)


def crust(w):
    """The rust, in a ring where the two of them meet, swelling, and lifting up in leaves."""
    for m in range(5):
        r = 560 + 74 * m
        n = int(math.tau * r / 70)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            h = 34 + 60 * max(0, math.sin(5 * f + 1.3 * m)) + 26 * math.sin(11 * f)
            if math.sin(f) < -0.86 and m > 1:
                h *= 0.4
            o = np.array([math.cos(f), 0, math.sin(f)])
            tip = 0.75 * math.sin(3.7 * i + m)
            for k in range(3 if h > 60 else 2 if h > 30 else 1):
                p = o * r + UP * (DECK - 0.00016 * r * r + 26 + 30 * k + 0.25 * h)
                if fits(p, 470, 1130):
                    w.part = "rust"
                    w.plate(p, W.unit(UP + o * tip * (0.3 + 0.25 * k)), o, (62 - 9 * k, 10.4, 66 - 9 * k), RUST if (i + k) % 6 else W.BLUE)


def current(w):
    """The current, going round and round: up out of the pit, over, and down again at the edge, and nobody is using it."""
    for k in range(12):
        f = math.tau * k / 12 + 0.26
        o = np.array([math.cos(f), 0, math.sin(f)])
        if o[2] < -0.90:
            continue
        for i in range(30):
            t = i / 29
            g = math.pi * t
            r = 90 + 480 * t + 180 * math.sin(g)
            y = DECK - 90 + 60 * t + (560 + 90 * (k % 2)) * math.sin(g)
            g2 = math.pi * (t + 0.01)
            r2 = 90 + 480 * (t + 0.01) + 180 * math.sin(g2)
            y2 = DECK - 90 + 60 * (t + 0.01) + (560 + 90 * (k % 2)) * math.sin(g2)
            p, q = o * r + UP * y, o * r2 + UP * y2
            if fits(p, 455, 1100):
                w.part = "current"
                w.plate(p, np.cross(UP, o), W.unit(q - p), (17, 17, 38), IRON if i % 3 else WATER)


def air(w):
    """Air, in twos, getting in round the edge."""
    for i in range(30):
        f = i * W.GOLDEN
        r = 760 + 130 * ((i * 0.7549) % 1)
        y = DECK + 170 + 330 * ((i * 0.5698) % 1)
        c = np.array([r * math.cos(f), y, r * math.sin(f)])
        if not fits(c, 560, 1060):
            continue
        t = W.tangent_pair(W.unit(c))[i % 2]
        for e in (-1, 1):
            for q in W.fibonacci(14):
                w.part = "air"
                w.plate(c + t * 25 * e + q * 27, q, W.tangent_pair(q)[0], (20, 10, 20), WATER)


def mars(w):
    """Mars is that."""
    c = np.array([-470.0, 760.0, -560.0])
    for i, q in enumerate(W.fibonacci(170)):
        w.part = "mars"
        p = c + q * 122
        if fits(p, far=1150):
            w.plate(p, q, W.tangent_pair(q)[0], (30, 13, 30), W.BLUE if q[1] > 0.84 or (abs(q[1] + 0.1 * math.sin(5 * q[0])) < 0.07) else RUST)


def build(w):
    mars(w)
    air(w)
    current(w)
    crust(w)
    gate(w)
    drop(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mars", "air", "current", "rust", "iron", "bar", "drop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 200, -1120], [0, -60, 0], 112),
    "pit": eye([-160, 330, -560], [0, -640, 40], 108),
    "crust": eye([520, -160, -900], [330, -430, -100], 104),
    "over": eye([-200, 860, -640], [0, -200, 60], 104),
}
PARTS = {"nucleus": "Inthewet", "membrane": "Itisforyou", "cytoplasm": ("Bubbles", "layers"), "sky": "Vigil"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
