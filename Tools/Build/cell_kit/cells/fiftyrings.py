"""A ring so cold that the current goes round it both ways, and a great many of them leaning on each other.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fiftyrings"
SEED = 2727
NAME = "It Can Be Everywhere at Once Until You Ask"
DESCRIPTION = "There is a ring of wire so cold that the current goes round it both ways at once. Not one and then the other. Both. Put fifty of those side by side and let them lean on each other, and they are in every arrangement that there could be, all at the same time, and the wrong answers go up where the right ones go down, until there is hardly anything left but the right one. Then you look, and it is only ever one thing. If somebody shuts a door in the street it has to start again."
SUBJECT = "A quantum computer, superconducting qubits in superposition, hung under a golden dilution refrigerator chandelier."
ORIGIN = {
    "maker": "somebody who built a refrigerator like a chandelier",
    "today": "not decided",
    "needs": "everybody to be very quiet",
}
ONEWAY, OTHER, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
# The floors of the chandelier, each colder than the one over it: how high, how wide, how wide the hole.
FLOORS = ((930, 520, 60), (770, 690, 330), (560, 800, 480), (300, 860, 560), (10, 880, 600), (-270, 800, 540))


def chandelier(w):
    for m, (y, r1, r0) in enumerate(FLOORS):
        r = r0 + 34
        while r < r1:
            n = int(math.tau * r / 66)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                o = np.array([math.cos(f), 0, math.sin(f)])
                p = o * r + UP * y
                if fits(p, 460, 1130) and not (o[2] < -0.86 and m in (3, 4)):
                    w.part = "floor"
                    w.plate(p, UP, o, (math.tau * r / n - 5, 8, 60), GOLD if i % 9 else W.BLUE)
            r += 66
        if m == len(FLOORS) - 1:
            break
        y2, q1, q0 = FLOORS[m + 1]
        for i in range(8):                                                   # posts, down to the next
            f = math.tau * (i + 0.5) / 8
            a = np.array([math.cos(f), 0, math.sin(f)])
            top, low = a * (min(r1, q1) - 50) + UP * (y - 12), a * (min(r1, q1) - 50) + UP * (y2 + 12)
            k = int((y - y2) / 48)
            for j in range(k):
                p = top + (low - top) * (j + 0.5) / k
                if fits(p, 460, 1130):
                    w.part = "post"
                    w.plate(p, a, UP, (15, 15, (y - y2) / k - 5), W.BLUE)
        for i in range(12):                                                  # and wires, each with a curl in it so that it can shrink
            f = math.tau * i / 12 + 0.13
            a = np.array([math.cos(f), 0, math.sin(f)])
            t = np.array([-a[2], 0, a[0]])
            pts = []
            for j in range(17):
                u = j / 16
                g = math.tau * 2 * u
                pts.append(a * (min(r1, q1) - 120 + 30 * math.cos(g)) + t * 30 * math.sin(g) + UP * (y - 14 + (y2 - y + 28) * u))
            for p, q in zip(pts, pts[1:]):
                if fits((p + q) / 2, 462, 1130):
                    w.part = "wire"
                    w.plate((p + q) / 2, W.tangent_pair(W.unit(q - p))[0], W.unit(q - p), (9, 9, np.linalg.norm(q - p) * 0.93), OTHER if i % 2 else ONEWAY)


def loops(w):
    """Fifty rings, and in each of them the current is going round both ways."""
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, z = 158.0 * (i + 0.5 * (j % 2)), 137.0 * j
            if math.hypot(x, z) > 640:
                continue
            c = np.array([x, -700 + 0.00020 * (x * x + z * z), z])
            n = W.unit([-0.0004 * x, 1, -0.0004 * z])
            for s, dom in ((1, ONEWAY), (-1, OTHER)):
                for k in range(12):
                    f = math.tau * k / 12
                    o = np.array([math.cos(f), 0, math.sin(f)])
                    t = np.array([-o[2], 0, o[0]])
                    w.part = "ring"
                    w.plate(c + o * 50 + n * 15 * s, n, W.unit(t * s + 0.34 * o), (15, 13, 25), dom)
            w.part = "gap"
            w.plate(c + np.array([50.0, 0, 0]), n, [1, 0, 0], (12, 44, 20), GOLD)
            for g in (0, math.pi / 3, 2 * math.pi / 3):                      # and each is leaning on its neighbours
                o = np.array([math.cos(g), 0, math.sin(g)])
                p = c + o * 79
                if math.hypot(p[0], p[2]) < 640:
                    w.part = "lean"
                    w.plate(p, n, o, (11, 9, 34), W.BLUE)


def waves(w):
    """Every answer at once: where they are together it stands up, and where they are not there is nothing. One of them is standing up."""
    for i in range(-21, 22):
        for j in range(-21, 22):
            x, z = 47.0 * i, 47.0 * j
            q = math.hypot(x, z)
            if q > 900:
                continue
            a = sum(math.cos(0.030 * math.hypot(x - 760 * math.cos(g), z - 760 * math.sin(g))) for g in (0.3, 1.9, 3.1, 4.4, 5.5)) / 5
            y = -900 + 0.00008 * q * q
            p = np.array([x, y + 60 * a * a, z])
            if abs(a) > 0.22 and fits(p, far=1135):
                w.part = "wave"
                w.plate(p, UP, [0, 0, 1], (39, 10 + 34 * a * a, 39), ONEWAY if a > 0 else OTHER)
    c = np.array([330.0, -640.0, -690.0])
    for k in range(9):
        w.part = "answer"
        s = 62 - 5 * k
        w.plate(c + UP * (-90 + 32 * k), [0, 0, -1], UP, (s, s, 28), GOLD if k % 3 else W.BLUE)


def door(w):
    """The door in the street. Somebody has hold of the handle."""
    c = np.array([-740.0, -330.0, -560.0])
    n = W.unit([0.45, 0, -0.9])
    x = np.cross(UP, n)
    for i in range(4):
        for k in range(8):
            edge = i in (0, 3) or k in (0, 4, 7)
            w.part = "door"
            w.plate(c + x * 44 * (i - 1.5) + UP * 46 * (k - 3.5), n, UP, (39, 18 if edge else 9, 41), OTHER if edge else W.BLUE)
    w.part = "handle"
    for q in W.fibonacci(12):
        w.plate(c + x * 52 + n * 36 + q * 14, q, W.tangent_pair(q)[0], (11, 7, 11), GOLD)


def build(w):
    loops(w)
    door(w)
    waves(w)
    chandelier(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "gap", "ring", "lean", "answer", "door", "handle", "floor", "post", "wire", "wave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 120, -1120], [0, 20, 0], 112),
    "rings": eye([260, -420, -760], [-60, -700, -160], 100),
    "chandelier": eye([-560, 260, -760], [60, 420, 0], 106),
    "waves": eye([-330, -560, -700], [160, -880, 0], 104),
}
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Spacestation", "cytoplasm": ("Snowflake", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 4), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
