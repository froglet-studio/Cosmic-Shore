"""Something is being printed, and what it is printing is a heart.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "oneheartplease"
SEED = 2717
NAME = "One Heart, Please, and Can It Be Ready by Friday"
DESCRIPTION = "There is a nozzle, and it goes to and fro, and it leaves behind it a thread of jelly with live cells in it, and on top of that another. First there is only a ring on a plate, and then a cup, and then there are two rooms with a wall between them and holes for the pipes. It sags a little, so it is being printed in a bath of something softer that holds it up. Nobody has told the cells anything. About the fourth day, one of them twitches, and the one next to it does it too, and then they are all doing it."
SUBJECT = "A human heart being 3D printed, cells and gel from a nozzle on to a scaffold."
ORIGIN = {
    "maker": "a nozzle, going to and fro",
    "today": "nearly at the top",
    "needs": "somebody to have asked for it by Friday",
}
BATH, STEEL, FLESH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def shape(t, f):
    """How far out the wall of the heart is, t from the point (0) to the top (1), f round it."""
    r = 640 * math.sin(min(1.0, 0.10 + 1.02 * t) * math.pi * 0.56) ** 0.80
    r *= 1 + 0.13 * math.cos(f - 0.5) + 0.07 * math.cos(2 * f)
    groove = math.exp(-((math.sin(0.5 * (f + 2.35 - 0.7 * t))) / 0.10) ** 2)
    return r * (1 - 0.13 * groove)


def place(t, f, off=0.0):
    r = shape(t, f) + off
    y = -930 + 1390 * t
    return np.array([r * math.cos(f) - 150 * (1 - t), y, r * math.sin(f) * 0.86 + 40])


def heart(w):
    """Printed in threads, one round on top of another, from the point up. You can see in over the last round."""
    rows = 40
    for a in range(rows):
        t = 0.06 + 0.84 * a / rows
        for skin, off in ((0, 0), (1, -88)):
            n = max(8, int(math.tau * (shape(t, 0) + off) / 46))
            for i in range(n):
                f = math.tau * (i + 0.5 * (a % 2)) / n
                if a == rows - 1 and f > 3.9:
                    continue                                                 # not finished
                front = (-1.80 < ((f + math.pi) % math.tau) - math.pi < -1.30)
                if front and 0.42 < t < 0.72:
                    continue                                                 # a window, for looking in at
                p, q = place(t, f, off), place(t, f + 0.02, off)
                along = W.unit(q - p)
                up = W.unit(place(t + 0.01, f, off) - place(t - 0.01, f, off))
                if fits(p, 455, 1135):
                    w.part = "wall" if skin == 0 else "inside"
                    w.plate(p, W.unit(np.cross(along, up)), along, (22, 17, 41), FLESH if skin == 0 and a % 5 else W.BLUE if skin == 0 else STEEL if a % 3 == 0 else W.BLUE)
    for s in (0, 1):                                                         # pipes over the outside of it, let in as it went up
        for i in range(44):
            t = 0.88 - 0.0165 * i
            f = -2.35 + 0.7 * t + s * (2.2 + 0.4 * math.sin(6 * t))
            p, q = place(t, f, 30), place(t - 0.0155, -2.35 + 0.7 * (t - 0.0155) + s * (2.2 + 0.4 * math.sin(6 * (t - 0.0155))), 30)
            if fits(p, far=1140):
                w.part = "pipe"
                w.plate(p, W.unit(p - [-100, p[1], 40]), W.unit(q - p), (24, 18, np.linalg.norm(q - p) * 0.92), STEEL)
                if i % 5 == 2:
                    for k in range(5):
                        g = f + (0.05 + 0.055 * k) * (1 if i % 2 else -1)
                        b = place(t - 0.012 * k, g, 26)
                        w.plate(b, W.unit(b - [-100, b[1], 40]), W.unit(place(t - 0.012 * (k + 1), g + (0.055 if i % 2 else -0.055), 26) - b), (13 - k, 11, 34), STEEL)


def great(w):
    """The big pipes out of the top, as far as they have got."""
    for (x, z), r, tall, dom in (((110, 300), 118, 7, FLESH), ((-210, 330), 100, 5, STEEL), ((390, 160), 84, 4, STEEL)):
        for i in range(tall):
            c = np.array([x + 9.0 * i, 440 + 42 * i, z])
            n = int(math.tau * r / 40)
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                if i == tall - 1 and j % 5 > 2:
                    continue
                o = np.array([math.cos(f), 0, math.sin(f)])
                p = c + o * r
                if fits(p, 455, 1130):
                    w.part = "great pipe"
                    w.plate(p, o, np.cross(UP, o), (37, 18, math.tau * r / n - 4), dom if i < tall - 1 else W.BLUE)


def nozzle(w):
    """The nozzle, the thread coming out of it, and the bridge that carries it to and fro."""
    tip = place(0.90, 4.15) + UP * 24
    for i in range(5):
        r = 9 + 11 * i
        w.part = "nozzle"
        w.ring(tip + UP * (24 + 34 * i), UP, r + 6, 31, 9, 8, W.BLUE if i == 0 else STEEL, fill=0.9)
    for i in range(4):
        w.part = "nozzle"
        w.ring(tip + UP * (200 + 40 * i), UP, 64, 36, 11, 12, BATH if i < 4 else STEEL, fill=0.9)
        if i < 4:
            w.plate(tip + UP * (200 + 40 * i), [1, 0, 0], UP, (52, 52, 36), FLESH)
    y = tip[1] + 330
    for i in range(-16, 17):
        for e in (-1, 1):
            p = np.array([54.0 * i, y, tip[2] + 74 * e])
            if fits(p, far=1140):
                w.part = "bridge"
                w.plate(p, UP, [1, 0, 0], (24, 24, 50), STEEL)
        if i % 2 == 0:
            p = np.array([54.0 * i, y, tip[2]])
            if fits(p, far=1140):
                w.part = "bridge"
                w.plate(p, UP, W.unit([0.5, 0, 1 if i % 4 else -1]), (15, 15, 116), W.BLUE)
    for i in range(16):
        p = tip + UP * 372 + np.array([-60 + 40.0 * (i % 4), 34 * (i // 4) - 20, 0])
        if fits(p, far=1140):
            w.part = "carriage"
            w.plate(p, [0, 0, 1], UP, (36, 60, 30), BATH if i % 3 else W.BLUE)


def bath(w):
    """The bath of something softer that it hangs in, up to where it has got to."""
    for a in range(7):
        y = -760 + 92.0 * a
        r = 1030 * math.sqrt(max(0.05, 1 - (y / 1130) ** 2))
        n = int(math.tau * r / 118)
        for i in range(n):
            f = math.tau * (i + 0.5 * (a % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = o * r + UP * y
            if -2.05 < f - math.tau < -1.09 and a > 2 or not fits(p, far=1140):
                continue
            w.part = "bath"
            w.plate(p, -o, UP, (96, 9, 80), BATH if a < 6 else W.BLUE)
    for i in range(150):                                                     # its skin, all in small soft lumps
        f = i * W.GOLDEN
        r = 1010 * math.sqrt(0.42 + 0.58 * ((i * 0.7549) % 1))
        p = np.array([r * math.cos(f), -190 + 10 * math.sin(5 * f), r * math.sin(f)])
        if p[2] > -760 and fits(p, 800, 1120):
            w.part = "top"
            w.plate(p, UP, [math.cos(3 * f), 0, math.sin(3 * f)], (54, 13, 70), BATH)


def cells(w):
    """About the fourth day, one of them twitches."""
    for i in range(46):
        d = W.fibonacci(46)[i]
        c = d * (500 + 36 * math.sin(3 * i))
        if c[1] > 330 or c[1] < -480:
            continue
        one = i == 20
        for q in W.fibonacci(10 if not one else 24):
            w.part = "cell"
            w.plate(c + q * (22 if not one else 34), q, W.tangent_pair(q)[0], (19, 9, 19), W.BLUE if q[1] > 0.7 else FLESH)


def build(w):
    nozzle(w)
    heart(w)
    great(w)
    cells(w)
    bath(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nozzle", "carriage", "bridge", "pipe", "great pipe", "wall", "inside", "cell", "top", "bath")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 130, -1080], [0, -110, 0], 108),
    "nozzle": eye([330, 520, -900], [-300, 260, -400], 98),
    "inside": eye([40, 60, -760], [-60, -330, 330], 104),
    "above": eye([240, 1040, -260], [-40, -100, 40], 106),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Bodyworks", "cytoplasm": ("Supper", "layers"), "sky": "Bookpiles"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hummingbird", "Time", 4), ("Mouse", "Mass", 4), ("Lantern", "Charge", 3), ("Moth", "Space", 3))]
HIVES = []
