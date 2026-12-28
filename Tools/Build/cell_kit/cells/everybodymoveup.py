"""He is only trying to be helpful.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everybodymoveup"
SEED = 2815
NAME = "Would Everybody Mind Moving Up One"
DESCRIPTION = "It is quite the largest hotel, and it goes on for ever, and it is full. There is somebody in every room. And here is a lady with a suitcase, and it is raining. Anywhere else they would be very sorry. He rings a bell. Would everybody mind moving up one? So the man in number one goes into number two, and she goes into three, and they all shuffle along in their slippers with their toothbrushes, and there is nobody at the end who has got to sleep in the corridor, because there isn't an end. And number one is empty. Then a coach came, and it had for ever people on it. He thought about it for a minute. He asked everybody to go to the room that was twice theirs, and that did it, that left all the odd ones. The guests do not come back a second time. It is very clean, but you don't get much sleep."
SUBJECT = "Hilbert's hotel, infinite hotel paradox, countable infinity, every guest moves up one room, David Hilbert, infinite set, corridor of doors"
ORIGIN = {
    "maker": "a professor who was only trying to explain something",
    "today": "number one is empty, and everybody is in the corridor in their slippers",
    "needs": "another bell",
}
DOOR, CARPET, GUEST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)
WALL = 540.0
SHRINK = 0.80                                   # every room is a bit smaller than the last, so that there is room for all of them


def rooms():
    """Where each door comes, going away from you, and how big it is there."""
    out, z, k = [], -940.0, 1.0
    while k > 0.13:
        out.append((z + 170 * k, k))
        z += 340 * k
        k *= SHRINK
    return out


def tight(k):
    """How far apart the walls are, there. They come in, but the core has to be let past."""
    return max(505.0, WALL * (0.60 + 0.40 * k) + 40)


def door(w, c, n, z, k, dom, number, open_=0.0):
    """A door on a wall. n points into the corridor and z along it."""
    at = lambda a, y, d=0.0: c + z * a * k + UP * y * k + n * d * k
    for e in (-1, 1):
        for m in range(8):
            w.part = "frame"
            w.plate(at(108 * e, 26 + 47 * m, 8), n, UP, (27 * k, 27 * k, 43 * k), W.BLUE)
    for i in range(-2, 3):
        w.part = "frame"
        w.plate(at(48 * i, 398, 8), n, z, (30 * k, 27 * k, 45 * k), W.BLUE)
    hinge = at(-88, 0, 6)
    a = z * math.cos(open_) + n * math.sin(open_)
    o = np.cross(a, UP)
    for i in range(4):
        for m in range(8):
            w.part = "door"
            w.plate(hinge + (a * (22 + 44 * i) + UP * (26 + 46 * m)) * k, o, UP, (40 * k, 13 * k, 42 * k), W.BLUE if i in (1, 2) and m in (1, 2, 5, 6) else dom)
    for q in W.fibonacci(8):
        w.part = "door"
        w.plate(hinge + (a * 160 + UP * 186 + n * 26) * k + q * 14 * k, q, W.tangent_pair(q)[0], (13 * k, 8 * k, 13 * k), GUEST)
    for i in range(number):                                                  # the number, in studs
        w.part = "door"
        w.plate(at(30 * (i - (number - 1) / 2), 446, 12), n, UP, (21 * k, 21 * k, 21 * k), GUEST)


def corridor(w):
    for i, (z, k) in enumerate(rooms()):
        for e in (-1, 1):
            x = tight(k) * e
            n = np.array([-e, 0, 0.0])
            y = -420 * max(k, 0.55)
            number = 2 * i + (1 if e < 0 else 2)
            q = max(k, 0.42)
            if not fits(np.array([x, y, z]), 500, 1150):
                continue
            door(w, np.array([x, y, z]), n, np.array([0, 0, 1.0]), k, DOOR, min(number, 7), 1.15 if number in (1, 2, 4, 5, 8) else 0.0)
            for a in (-1, 1):                                                # wallpaper
                for m in range(10):
                    p = np.array([x + 14 * e, y + (24 + 52 * m) * k, z + 150 * k * a])
                    if fits(p, 470, 1160):
                        w.part = "paper"
                        w.plate(p, n, UP, (34 * k, 9, 48 * k), W.BLUE if m % 2 else DOOR)
        n = 9                                                                # carpet
        for a in range(-1, 2):
            for b in range(n):
                p = np.array([(b - (n - 1) / 2) * 2 * tight(k) / n * 0.94, -440 * max(k, 0.55) - 14 - 70 * (1 - max(k, 0.55)), z + 112 * k * a])
                p[1] = min(p[1], -470.0) if abs(p[2]) < 480 and abs(p[0]) < 480 else p[1]
                if fits(p, 470, 1160):
                    w.part = "carpet"
                    w.plate(p, UP, [0, 0, 1], (2 * tight(k) / n * 0.86, 5.4, 104 * k), W.BLUE if b in (1, n - 2) else CARPET)
        if i % 2 == 0:                                                       # a lamp on the ceiling
            c = np.array([0, 560.0 * max(0.9, k), z])
            for r, y in ((26, 0), (52, -22), (78, -44)):
                for g in range(int(r / 5)):
                    t = math.tau * g / int(r / 5)
                    o = np.array([math.cos(t), 0, math.sin(t)])
                    p = c + (o * r + UP * y) * max(k, 0.5)
                    if fits(p, 460, 1160):
                        w.part = "lamp"
                        w.plate(p, o + UP * 0.5, np.cross(UP, o), (26 * max(k, 0.5), 10, 30 * max(k, 0.5)), GUEST if r != 52 else W.BLUE)


def guests(w):
    """Everybody, going along one."""
    away = np.array([0, 0, 1.0])
    for i, (z, k) in enumerate(rooms()[:7]):
        for e in (-1, 1):
            q = max(k, 0.3)
            c = np.array([e * (tight(k) - 150 * k), -420 * max(k, 0.55), z + 150 * k])
            if not fits(c + UP * 100 * k, 505, 1120):
                continue
            man(w, c, UP, away + np.array([-0.25 * e, 0, 0]), GUEST, 1.32 * k, ((0.9, 0.7), (0.3, -0.6)), stride=0.8, part="guest")
            s = np.array([1.0, 0, 0])
            for m in range(3):                                               # a nightcap, and a toothbrush
                w.part = "guest"
                w.plate(c + (UP * (286 + 21 * m - 8 * m * m) - away * (18 + 20 * m)) * k, away, UP, ((44 - 13 * m) * k, (40 - 12 * m) * k, 23 * k), CARPET if m != 1 else W.BLUE)
    c = np.array([150.0, -455.0, -880.0])                                    # the lady, and her case, and it is raining
    man(w, c, UP, np.array([-0.55, 0, 0.8]), CARPET, 1.45, ((0.6, 1.0), (0.1, -0.8)), part="lady")
    for m in range(4):
        for j in range(3 + 4 * m):
            g = math.tau * j / (3 + 4 * m)
            p = c + UP * (400 - 13 * m * m) + np.array([math.cos(g), 0, math.sin(g)]) * 42 * m
            if fits(p, 455, 1160):
                w.part = "lady"
                w.plate(p, [0.3 * m * math.cos(g), 1, 0.3 * m * math.sin(g)], [math.cos(g), 0, math.sin(g)], (40, 10, 40), CARPET if (j * 6 // (3 + 4 * m)) % 2 else W.BLUE)
    for i in range(-1, 2):
        for m in range(2):
            w.part = "lady"
            w.plate(c + np.array([105 + 0 * i, 30 + 44 * m, 44.0 * i]), [1, 0, 0], UP, (42, 46, 42), CARPET if m else W.BLUE)
    c = np.array([-190.0, -455.0, -850.0])                                   # and him, with his bell
    man(w, c, UP, np.array([0.7, 0, -0.6]), DOOR, 1.5, ((0.5, 1.2), (0.5, -0.3)), part="clerk")
    f = W.unit(np.array([0.7, 0, -0.6]))
    b = c + (f * 33 + UP * 226 - np.cross(UP, f) * 44) * 1.5
    for m in range(3):
        for j in range(9):
            g = math.tau * j / 9
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = b + UP * (30 - 24 * m) + o * (15 + 13 * m)
            w.part = "clerk"
            w.plate(p, o, UP, (13 + 8 * m, 10, 22), GUEST)


def build(w):
    guests(w)
    corridor(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lady", "clerk", "guest", "door", "frame", "lamp", "carpet", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, -20, 0], 112),
    "bell": eye([20, -120, -1150], [-60, -260, -500], 92),
    "side": eye([-1000, 460, -420], [0, -60, 0], 108),
    "end": eye([-200, -200, 1120], [0, -60, 0], 108),
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Oneofyoumustgetout", "cytoplasm": ("Key", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
