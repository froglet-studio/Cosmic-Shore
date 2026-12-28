"""It has come eight minutes in a straight line to do one small piece of work.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "knockedloose"
SEED = 2710
NAME = "It Came All That Way to Knock Somebody Out of a Chair"
DESCRIPTION = "It is dark blue glass and under it there are two rooms with a slope between them. In every seat there is somebody small sitting still. Then a piece of light comes in, eight minutes from the sun, and it hits one of them, and he is out of his chair and running, and there is an empty chair. He goes down the slope and the empty chair goes up it. They cannot get back together through the wall, so he has to go all the way round by the wire, and somewhere along the wire there is a kettle."
SUBJECT = "A solar cell, sunlight knocking an electron loose across a junction in silicon to make a current."
ORIGIN = {
    "maker": "the sun, eight minutes ago",
    "today": "until about six o'clock",
    "needs": "somebody to put the kettle on",
}
GLASS, ROOM, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def slope(x):
    """The floor. High room, slope, low room."""
    return -470 - 150 * math.tanh((x + 20) / 190.0)


def tilt(x):
    return W.unit([-(slope(x + 6) - slope(x - 6)) / 12, 1, 0])


def rooms(w):
    for i in range(-17, 18):
        for j in range(-15, 16):
            x, z = 58.0 * i, 58.0 * j
            p = np.array([x, slope(x), z])
            if fits(p, 452, 1125) and abs(z) < 800:
                n = tilt(x)
                w.part = "floor"
                w.plate(p, n, [0, 0, 1], (51, 10, 51), W.BLUE if abs(x + 20) < 90 and i % 2 else ROOM)


def chair(w, c, up, way, dom, sat):
    """One chair, and the person in it if there is one."""
    s = np.cross(up, way)
    w.part = "chair"
    w.plate(c + up * 34, up, way, (40, 8, 38), dom)
    w.plate(c + up * 62 - way * 21, way, up, (40, 8, 46), dom)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + up * 14 + s * 16 * a + way * 15 * b, way, up, (7, 7, 26), dom)
    if sat:
        body(w, c + up * 42, up, way, 0)


def body(w, c, up, way, fast):
    s = np.cross(up, way)
    lean = W.unit(up + 0.55 * fast * way)
    w.part = "somebody"
    w.plate(c + lean * 24, way, lean, (30, 20, 38), LIGHT)
    w.plate(c + lean * 58, way, lean, (20, 20, 21), LIGHT)
    for a in (-1, 1):
        if fast:
            w.plate(c - up * 16 + way * 17 * a + s * 8 * a, s, W.unit(up * 0.9 - way * 0.8 * a), (10, 10, 36), LIGHT)
            w.plate(c + lean * 30 - way * 20 * a + s * 20 * a, s, W.unit(way * a + up * 0.3), (8, 8, 30), LIGHT)
        else:
            w.plate(c + way * 24 + s * 8 * a + up * 2, up, way, (10, 10, 26), LIGHT)


EMPTY = {(-7, 2), (-5, -3), (-9, -4), (6, 1), (8, -2), (5, 4)}


def seats(w):
    way = np.array([1.0, 0, 0])
    for i in range(-10, 11):
        for j in range(-6, 7):
            x, z = 96.0 * i + 24 * (j % 2), 104.0 * j
            if abs(x + 20) < 210:
                continue                                                     # nobody sits on the slope
            p = np.array([x, slope(x) + 9, z])
            if fits(p, 500, 1090):
                chair(w, p, UP, way if x < 0 else -way, W.BLUE if (i, j) in EMPTY else ROOM, (i, j) not in EMPTY)
    for k, (x, z) in enumerate(((-150, 190), (-30, -300), (40, 110), (150, -170), (250, 330), (330, -420))):
        n = tilt(x)
        body(w, np.array([x, slope(x) + 9, z]) + n * 46, n, W.unit(np.cross([0, 0, 1], n) * -1), 1)
    for x, z in ((-90, 60), (60, -110)):                                     # and two empty chairs, going up the slope the other way
        n = tilt(x)
        chair(w, np.array([x, slope(x) + 60, z]) , W.unit(n + np.array([-0.3, 0, 0.2])), W.unit(np.cross([0, 0, 1], n)), W.BLUE, 0)


def glass(w):
    """The roof is in small points, so that light which bounces off one goes in at the next."""
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = 150.0 * i, 150.0 * j
            y = 640 - 0.00022 * (x * x + z * z)
            p = np.array([x, y, z])
            if not fits(p + UP * 60, far=1120) or (i, j) in ((-3, -2), (-2, 1), (0, -3), (2, 0)):
                continue
            for e in range(4):
                f = math.tau * e / 4
                o = np.array([math.cos(f), 0, math.sin(f)])
                n = W.unit(o + UP * 0.8)
                t = np.cross(UP, o)
                v = np.cross(n, t)
                for k in range(3):
                    q = p + o * (58 - 21 * k) + UP * (14 + 27 * k)
                    w.part = "glass"
                    w.plate(q, n, t, (29, 8, 116 - 42 * k), GLASS if k < 2 else W.BLUE)
    for i in range(-3, 4):                                                   # the silver fingers that everybody is making for
        for k in range(-16, 17):
            p = np.array([300.0 * i + 75, 612 - 0.00022 * ((300.0 * i + 75) ** 2 + (56.0 * k) ** 2), 56.0 * k])
            if fits(p, far=1110):
                w.part = "finger"
                w.plate(p, UP, [0, 0, 1], (26, 16, 51), W.BLUE)


def light(w):
    """Straight in, four of them, and one that has just arrived."""
    d = W.unit([0.42, -1.0, 0.16])
    a, b = W.tangent_pair(d)
    for x, z in ((-672, -416), (-480, 208), (-190, -480), (480, 104)):
        hit = np.array([x, slope(x) + 105, z])
        for k in range(46):
            p = hit - d * (30 + 33.0 * k)
            if fits(p, 440, 1140):
                g = 0.55 * k
                w.part = "light"
                w.plate(p + a * 24 * math.cos(g) + b * 24 * math.sin(g), a, W.unit(d + 0.42 * (-a * math.sin(g) + b * math.cos(g))), (13, 13, 33), LIGHT)
        for q in W.fibonacci(26):
            if q[1] > -0.4 and fits(hit + q * 70):
                w.part = "knock"
                w.plate(hit + q * 70, a, q, (9, 9, 42), LIGHT)


def kettle(w):
    """All the way round by the wire, and somewhere along it there is a kettle."""
    c = np.array([600.0, 40.0, -560.0])
    for m in range(8):
        r = (150, 166, 172, 170, 158, 134, 98, 52)[m]
        n = int(math.tau * r / 46)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "kettle"
            w.plate(c + o * r + UP * (38 * m - 120), W.unit(o + UP * max(0, m - 3) * 0.35), np.cross(UP, o), (35, 15, 40), LIGHT if m == 1 else W.BLUE if m == 6 else GLASS)
    s = W.unit([-0.95, 0, -0.30])
    for i in range(6):
        w.part = "spout"
        w.plate(c + s * (186 + 22 * i) + UP * (-30 + 27 * i), np.cross(UP, s), W.unit(s + UP), (44 - 4 * i, 44 - 4 * i, 31), LIGHT)
    for i in range(15):
        f = math.pi * (0.10 + 0.80 * i / 14)
        w.part = "handle"
        w.plate(c + s * 142 * math.cos(f) + UP * (112 + 158 * math.sin(f)), np.cross(UP, s), -s * math.sin(f) + UP * math.cos(f), (28, 20, 30), LIGHT)
    for i in range(30):                                                      # nearly
        p = c + s * (312 + 4.0 * i) + UP * (118 + 13.0 * i) + np.array([26 * math.sin(0.5 * i), 0, 26 * math.cos(0.5 * i)])
        if fits(p, 455):
            w.part = "steam"
            w.plate(p, W.fibonacci(30)[i], W.tangent_pair(W.fibonacci(30)[i])[0], (13 + 0.8 * i, 9, 13 + 0.8 * i), W.BLUE)
    for i in range(116):
        f = -0.67 + 0.0545 * i * 0.99
        r = 1040.0 - 330 * math.exp(-(i / 9.0) ** 2) - 330 * math.exp(-((115 - i) / 9.0) ** 2)
        y = -60 - 40 * math.cos(3 * f) + 26 * math.sin(9 * f)
        p = np.array([r * math.cos(f), y, r * math.sin(f)])
        if fits(p, far=1125) and np.linalg.norm(p - c) > 180 and not 4.45 < f % math.tau < 4.95:
            w.part = "wire"
            w.plate(p, UP, [-math.sin(f), 0, math.cos(f)], (17, 17, 49), LIGHT if i % 4 == 0 else GLASS)


def build(w):
    kettle(w)
    seats(w)
    light(w)
    glass(w)
    rooms(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "somebody", "chair", "light", "knock", "kettle", "spout", "handle", "steam", "wire", "finger", "glass", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-170, 130, -1090], [40, -160, 0], 108),
    "seats": eye([-430, -40, -760], [-380, -400, 60], 100),
    "kettle": eye([60, 160, -960], [600, 60, -500], 104),
    "above": eye([-640, 250, -600], [120, -470, 120], 108),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Hourglasses", "cytoplasm": ("Lastpiece", "streams"), "sky": "Controlroom"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Lantern", "Charge", 4), ("Kitten", "Mass", 3), ("Moth", "Space", 3))]
HIVES = []
