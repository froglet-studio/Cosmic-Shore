"""Wind going round a ball: smoke streams in a wind tunnel parting at the front, holding on round the sides, letting go, and rolling up behind into two rows of whirls that take turns.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "standaside"
SEED = 2633
NAME = "You Are in the Way"
DESCRIPTION = "The wind did not want to meet anybody. It was in nice straight lines and it was going home. It comes up to you and it divides, quite politely, and holds on to your sides for as long as it can. Then it lets go. First on the left, and then on the right, and then on the left, and each time it lets go it leaves a whirl behind, and that is what telephone wires are singing about."
ORIGIN = {
    "maker": "a fan at the other end of the building, and a rake that makes smoke",
    "today": "Wednesday, wind speed two",
    "needs": "wind that is quite calm, and something round and not in a hurry",
}
SMOKE, ODD, EVEN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
ROUND = 452.0


def streams(w):
    """The smoke, in straight lines until it meets somebody: over, under and round, and holding on for as long as it can."""
    for j, h in enumerate((62, 175, 300, 440, 590, 745)):
        n = (6, 11, 15, 18, 21, 23)[j]
        psi = 0.5 * h * h * (1 - (ROUND / 1090) ** 3)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([0, math.cos(f), math.sin(f)])
            if o[2] < -0.86 and j > 3:
                continue                                                     # the side the visitors look in from
            pts = []
            for x in np.arange(-1080, 560 if j > 3 else 260, 44):
                lo, hi = 1.0, 1400.0
                for _ in range(40):                                          # how far out this stream has to be, just here
                    m = (lo + hi) / 2
                    r = math.hypot(x, m)
                    v = 0.5 * m * m * (1 - (ROUND / r) ** 3) if r > ROUND else -1
                    lo, hi = (m, hi) if v < psi else (lo, m)
                pts.append(np.array([x, 0, 0]) + o * (lo + 9))
            for t in range(len(pts) - 1):
                a, b = pts[t], pts[t + 1]
                c = (a + b) / 2
                if not 455 < np.linalg.norm(c) < 1130:
                    continue
                w.part = "smoke"
                near = np.linalg.norm(c) < 620
                w.plate(c, W.unit(np.cross(b - a, np.cross(o, b - a))), b - a, (34 if near else 24, 11, np.linalg.norm(b - a) * 0.93), SMOKE if (i + j) % 4 else W.BLUE)


def whirl(w, x, z, size, hand, dom, tall):
    """One that has let go: a sheet of wind rolled up like a carpet, standing on its end."""
    turns = 2.4
    n = 44
    for i in range(n):
        t = (i + 0.5) / n
        f = hand * math.tau * turns * t + (0 if hand > 0 else math.pi)
        r = size * (0.16 + 0.84 * t)
        p = np.array([x + r * math.cos(f), 0, z + r * math.sin(f)])
        o = np.array([math.cos(f), 0, math.sin(f)])
        along = np.cross(UP, o) * hand + o * 0.16
        step = math.tau * turns * r / n
        rows = 5
        for k in range(rows):
            y = tall * 2 * ((k + 0.5) / rows - 0.5) + 26 * math.sin(f + k)
            q = p + UP * y
            if 462 < np.linalg.norm(q) < 1140:
                w.part = "whirls"
                w.plate(q, np.cross(along, UP), UP, (step * 0.93, 13, tall * 2 / rows * 0.40), dom if (i + k) % 9 else W.BLUE)


def rake(w):
    """The rake the smoke comes out of: a rack of pipes upwind, each with a small mouth."""
    for z in np.arange(-450, 451, 150):
        w.part = "rake"
        w.rod([np.array([-1010.0 + 0.0004 * z * z * 0.5, y, z]) for y in np.arange(-430, 431, 86)], 26, 26, 62, ODD, normal=[1, 0, 0])
    for y in (-440, 440):
        w.part = "rake"
        w.rod([np.array([-1000.0, y, z]) for z in np.arange(-450, 451, 90)], 40, 30, 62, EVEN if y > 0 else ODD, normal=UP)


def wires(w):
    """And two telephone wires, which are at it as well."""
    for m, y in enumerate((-640, -735)):
        w.part = "wires"
        w.rod([np.array([330.0 + 190 * m, y + 90 * (z / 760) ** 2, z]) for z in np.arange(-700, 701, 70)], 24, 24, 60, W.BLUE, normal=UP)
        for i, z in enumerate((-430, -365, -300, 60, 340, 405)):
            if (i + m) % 2:
                continue
            c = np.array([330.0 + 190 * m, y + 90 * (z / 760) ** 2 + 44, z])     # some birds, not listening
            w.part = "birds"
            w.plate(c, [1, 0.3, 0], [0, 1, 0.3], (36, 40, 52), EVEN)
            w.plate(c + np.array([-14, 42, 6]), [1, 0, 0], UP, (26, 28, 26), EVEN)
            w.plate(c + np.array([34, -26, -4]), [0.6, 1, 0], [1, -0.7, 0], (18, 9, 46), EVEN)


def build(w):
    streams(w)
    for x, z, size, hand, dom, tall in ((590, 300, 225, 1, EVEN, 330), (740, -270, 235, -1, ODD, 340), (985, 170, 170, 1, EVEN, 230)):
        whirl(w, x, z, size, hand, dom, tall)
    rake(w)
    wires(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "birds", "wires", "whirls", "rake", "smoke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([420, 860, -640], [170, -40, 20], 108),
    "behind": eye([1040, 480, -60], [330, 0, 20], 108),
    "front": eye([-900, 300, -560], [60, 0, 0], 104),
    "side": eye([-240, 300, -1100], [60, 0, 0], 106),
}
PARTS = {"nucleus": "Washingline", "membrane": "Windmill", "cytoplasm": ("Blowyday", "streams"), "sky": "Tube"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 6), ("Tern", "Time", 3), ("Moth", "Charge", 3), ("Hare", "Mass", 3))]
HIVES = []
