"""It is very cold in here and nothing gets in, except by these holes, and they stand in rows.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlybytheholes"
SEED = 2708
NAME = "It Will Let You In but Only One Thread at a Time"
DESCRIPTION = "When it is cold enough the metal stops minding about electricity and will not have a magnet in the house. It pushes it out at the walls. But if you lean on it hard enough it gives way a little, and the magnet comes through in threads, all exactly as thick as each other, with a small whirlpool going round every one. They cannot bear to be close. So they stand as far from each other as they can get, and that is in rows, like an orchard, six round every one. If one of them ever slips the whole thing gets warm."
SUBJECT = "A type two superconductor with magnetic flux going through it in vortices in a lattice, and a magnet floating over it."
ORIGIN = {
    "maker": "a magnet, leaning",
    "today": "holding, in rows",
    "needs": "it to stay very cold",
}
METAL, WHIRL, THREAD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
LOW, HIGH = -640.0, -500.0
APART = 236.0
SLIPPED = (2, -2)


def holes():
    """Where the threads come through: six round every one, except that somebody has slipped."""
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = APART * (i + 0.5 * j), APART * 0.866 * j
            if math.hypot(x, z) < 790:
                if (i, j) == SLIPPED:
                    x, z = x + 74, z - 58
                yield x, z, (i, j) == SLIPPED


def slab(w):
    """The metal, cut like a cake: a top, a bottom, and the edge of it."""
    spots = [(x, z) for x, z, _ in holes()]
    step = 47.0
    for i in range(-20, 21):
        for j in range(-23, 24):
            x, z = step * (i + 0.5 * (j % 2)), step * 0.866 * j
            r = math.hypot(x, z)
            if r > 905:
                continue
            near = min(math.hypot(x - a, z - b) for a, b in spots)
            if near < 62:
                continue
            for y, up in ((HIGH, UP), (LOW, -UP)):
                p = np.array([x, y, z])
                if fits(p, far=1140):
                    w.part = "slab"
                    w.plate(p, up, [0, 0, 1], (41, 11, 36), W.BLUE if near < 84 else METAL)
    for i in range(108):
        f = math.tau * i / 108
        o = np.array([math.cos(f), 0, math.sin(f)])
        for k in range(3):
            w.part = "rim"
            w.plate(o * 930 + UP * (LOW + 24 + 46 * k), o, UP, (46, 12, 40), W.BLUE if k == 1 else METAL)


def whirls(w):
    """Round every one, a small whirlpool that never slows down."""
    for x, z, loose in holes():
        for a in range(3):
            for i in range(10):
                f = 0.42 * i + math.tau * a / 3
                r = 52 - 1.3 * i
                y = HIGH + 14 - 13.5 * i
                o = np.array([math.cos(f), 0, math.sin(f)])
                t = W.unit(np.array([-o[2], -0.5, o[0]]))
                w.part = "whirl"
                w.plate(np.array([x, y, z]) + o * r, o, t, (17, 10, 24), WHIRL)
        for i in range(20):                                                  # and what it does to the top of the metal
            f = math.tau * i / 20
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "eddy"
            w.plate(np.array([x, HIGH + 17, z]) + o * (75 if not loose else 90), UP, W.unit(np.array([-o[2], 0, o[0]]) + 0.35 * o), (9, 11, 19), WHIRL)


def threads(w):
    """All exactly as thick as each other. Up in the open they lean away from one another, and they go round the cold thing in the middle."""
    for x, z, loose in holes():
        r0 = math.hypot(x, z)
        o = np.array([x, 0, z]) / r0 if r0 > 1 else np.array([0.35, 0, -0.94])
        pts = []
        for i in range(47):
            y = LOW - 130 + 36.0 * i
            t = max(0.0, (y - HIGH) / 1000)
            wide = math.sqrt(max(0.0, 520.0 ** 2 - min(y, 300) ** 2)) if y < 300 else 425.0 + 0.10 * (y - 300)
            r = r0 * (1 + 0.16 * t)
            r = math.hypot(r, wide * min(1, max(0, (y - HIGH) / 130)) * math.exp(-(r0 / 640) ** 2)) if y > HIGH else r0
            if y < LOW:
                r = r0 * (1 + 0.0009 * (LOW - y))
            wob = 13 * math.sin(0.35 * i) if loose else 0
            pts.append(o * r + UP * y + np.array([wob, 0, wob]))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            m = (a + b) / 2
            if fits(m, 455, 1135):
                d = W.unit(b - a)
                w.part = "thread"
                w.plate(m, W.unit(np.cross(d, [-o[2], 0, o[0]])), d, (15, 15, np.linalg.norm(b - a) - 5), W.BLUE if i % 6 == 5 else THREAD)


def magnet(w):
    """The magnet that is leaning, wound with wire."""
    for m in range(6):
        r, y = 330 + 62.0 * m, 1010 - 0.000 * m
        y = math.sqrt(1120.0 ** 2 - r * r) - 22
        n = int(math.tau * r / 58)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            d = W.unit(o * r + UP * y)
            for k in range(2):
                w.part = "coil"
                w.plate(o * r + UP * y - d * 26 * k, -d, np.cross(d, [-o[2], 0, o[0]]) * (-1), (50, 14, 46), WHIRL if k else W.BLUE if (i + m) % 5 == 0 else METAL if m % 3 == 2 else WHIRL)


def pushed(w):
    """And the ones that could not get in, and had to go round the outside."""
    for i in range(26):
        f = math.tau * i / 26 + 0.1
        if abs((f % math.tau) - 1.5 * math.pi) < 0.30:
            continue
        o = np.array([math.cos(f), 0, math.sin(f)])
        for k in range(24):
            y = -470 + 46.0 * k
            r = 985 - 0.00012 * (y - 60) ** 2 * (1 if y > 60 else -0.35)
            p = o * r + UP * y
            if fits(p, far=1130):
                w.part = "turned away"
                w.plate(p, o, UP, (11, 11, 34), THREAD if (k + i) % 4 else W.BLUE)


def build(w):
    threads(w)
    whirls(w)
    slab(w)
    magnet(w)
    pushed(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thread", "whirl", "eddy", "slab", "rim", "coil", "turned away")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 60, -1100], [0, -190, 0], 106),
    "rows": eye([-330, -130, -620], [160, -560, 240], 106),
    "above": eye([260, 760, -640], [-60, -380, 60], 108),
    "one": eye([-430, -330, -420], [160, -520, 160], 104),
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Icefishing", "cytoplasm": ("Snowflake", "layers"), "sky": "Rime"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Eel", "Charge", 4), ("Moth", "Space", 3), ("Krill", "Time", 5), ("Tardigrade", "Mass", 3))]
HIVES = []
