"""It is only as thick as your finger, and it goes all the way round the world.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyasthickasafinger"
SEED = 2925
NAME = "There Is Not One of Them Above That Line"
DESCRIPTION = "It is a road, in Italy, and there is a cliff beside it, and it is all in stripes, pink ones and white ones. You can put your hand on it. And there is one stripe that is not like the others. It is clay, and it is as thick as your finger. And if you look with a glass, in the stone underneath it, there are hundreds of little tiny shells. And if you look in the stone on top of it there are not any. There are not any big ones either. All the ones with teeth, and the ones with three horns, and the ones as long as a street, they are all under that line, and there is not one on top. So he took a bit of the clay home to his dad. And his dad said, how long did it take to make. And they did not know. So they thought, there is a bit of dust that comes down out of the sky, always, very slowly, we will see how much of that there is in it. And there was too much. There was a hundred and sixty times too much. So it did not come down slowly. It all came at once. It was as big as a mountain, and it was going twenty times as fast as a bullet. And then somebody looked in Denmark, and there was a line there as well. And in New Zealand. Everywhere you dig, there it is. It took them ten years to find the hole. Under it, and then the line, and then on top of it there is us."
SUBJECT = "Cretaceous-Paleogene boundary clay, iridium anomaly, Walter Alvarez, Luis Alvarez, Gubbio, Chicxulub impact, extinction of the dinosaurs"
ORIGIN = {
    "maker": "one very bad afternoon",
    "today": "he is going to take a bit of it home to his dad",
    "needs": "ten years, to find the hole",
}
STONE, BONE, LINE = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def cliff(g, y):
    """How far back the cliff is. Nought is straight behind."""
    return 880 + 46 * math.sin(3 * g + 0.006 * y) + 26 * math.sin(8 * g - 0.011 * y) - 0.08 * y


def build(w):
    n = 72
    for i in range(n):                                                       # it is only as thick as your finger, and it goes all the way round
        g = math.tau * i / n
        o = np.array([math.sin(g), 0, math.cos(g)])
        back = abs((g + math.pi) % math.tau - math.pi) < 1.95
        r = cliff((g + math.pi) % math.tau - math.pi, 0) - 26 if back else 905
        w.part = "line"
        w.plate(o * r + UP * 6, o, np.cross(UP, o), (25, 34, math.tau * r / n * 0.95), LINE)
    rows = 27
    for k in range(rows):
        y = -760 + 56.0 * k
        if abs(y - 6) < 24:
            continue
        m = 62
        for i in range(m):
            g = -1.95 + 3.9 * (i + 0.5 * (k % 2)) / m
            r = cliff(g, y) + 22 * (k % 3 == 0)
            o = np.array([math.sin(g), 0, math.cos(g)])
            p = o * r + UP * (y + 12 * math.sin(2 * g))
            if y > 640 - 150 * math.sin(2.3 * g + 1) ** 2 * 2 or not fits(p, 480, 1165):
                continue
            w.part = "cliff"
            w.plate(p, o + UP * 0.08, np.cross(UP, o), (50, 24, r * 3.9 / m * 0.92), STONE if y < 0 and k % 3 == 0 and i % 3 else W.BLUE)
    c = np.array([-430.0, -430.0, 690.0])                                    # the ones with three horns
    inn = W.unit(-c * np.array([1, 0, 1]))
    s = np.cross(UP, inn)
    for q in W.fibonacci(110):
        frill = q[1] > 0.1
        p = c + s * q[0] * (190 if frill else 120) + UP * q[1] * (180 if frill else 170) + inn * q[2] * 90
        if q[2] > -0.35 and fits(p, 460, 1165):
            w.part = "three horns"
            if not (abs(abs(q[0]) - 0.42) < 0.17 and abs(q[1] + 0.12) < 0.17):
                w.plate(p, s * q[0] + UP * q[1] + inn * q[2] * 2, UP, (36, 15, 36), BONE if q[1] > 0.55 or q[1] < -0.6 else W.BLUE)
    for x, y, long in ((-66, 40, 230), (66, 40, 230), (0, -90, 110)):
        a = c + s * x + UP * y + inn * 80
        for m in range(6):
            t = (m + 0.5) / 6
            w.part = "horn"
            p = a + inn * long * t + UP * (long * 0.45 * t * t)
            if fits(p, 440, 1165):
                w.plate(p, s, inn + UP * 0.9 * t, (38 * (1 - 0.8 * t), 38 * (1 - 0.8 * t), long / 6 * 0.92), BONE)
    c = np.array([450.0, -330.0, 690.0])                                     # and the ones with teeth
    f = W.unit(np.array([-0.95, 0.05, -0.35]))
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    for jaw, tilt, thick in ((1, 0.06, 86), (-1, -0.42, 46)):
        d = W.unit(f + u * tilt)
        v = W.unit(u - d * (u @ d))
        for m in range(8):
            t = m / 7
            half = 74 * (1 - 0.45 * t)
            p0 = c + d * (-60 + 330 * t) + v * (40 * jaw)
            for e in (-1, 1):
                p = p0 + s * half * e
                if fits(p, 440, 1165):
                    w.part = "jaw"
                    w.plate(p, s * e, d, (thick * (1 - 0.35 * t), 15, 45), BONE if m % 3 == 0 else W.BLUE)
                    w.part = "tooth"
                    if m > 1:
                        w.plate(p - v * jaw * (thick * 0.5 + 20), s * e, v, (17, 13, 44 if m % 2 else 32), BONE)
            if fits(p0 + v * jaw * thick * 0.5, 440, 1165):
                w.part = "jaw"
                w.plate(p0 + v * jaw * thick * 0.5, v * jaw, d, (half * 1.7, 14, 45), W.BLUE)
    for m in range(15):                                                      # and the ones as long as a street
        t = m / 14
        g = -1.35 + 2.3 * t
        o = np.array([math.sin(g), 0, math.cos(g)])
        p = o * (cliff(g, -690) - 74) + UP * (-660 + 90 * math.sin(3 * t))
        if fits(p, 460, 1165):
            w.part = "back bone"
            w.plate(p, UP, np.cross(UP, o), (44, 40, 62), BONE if m % 2 else W.BLUE)
            for e in range(3):
                w.plate(p - UP * (40 + 34 * e) - o * 16 * e, o, UP, (17, 13, 32), BONE if 3 < m < 12 else W.BLUE)
    for i in range(130):                                                     # a road, with some stones on
        for j in (0, 1, 2):
            pass
    for i in range(-13, 14):
        for j in range(8):
            p = np.array([66.0 * i, -745.0 + 0.0002 * (66.0 * i) ** 2, -560 + 80.0 * j])
            if fits(p, 500, 1160):
                w.part = "road"
                w.plate(p, UP, X, (72, 13, 59), STONE if j == 4 and i % 2 else W.BLUE)
    man(w, np.array([-60.0, -730.0, -380.0]), UP, np.array([0.2, 0, 1.0]), LINE, 1.5, ((0.9, 1.0), (0.4, 0.2)), hat=STONE, part="man")
    man(w, np.array([120.0, -730.0, -330.0]), UP, np.array([-0.6, 0, 0.6]), STONE, 1.5, ((0.5, 0.3), (0.3, 0.1)), part="dad")
    lad = np.array([-60.0, -735.0, 620.0])                                   # somebody has got a ladder, to put a hand on it
    for m in range(16):
        y = 46.0 * m
        for e in (-1, 1):
            w.part = "ladder"
            w.plate(lad + UP * (y + 20) + X * 42 * e + Z * 8 * m, Z, UP + Z * 0.17, (12, 12, 43), STONE)
        w.plate(lad + UP * y + Z * 8 * m, Z, X, (12, 12, 74), W.BLUE)
    man(w, lad + UP * 500 + Z * 50, UP, Z, LINE, 1.2, ((0.6, 1.1), (0.4, 0.9)), part="man")
    g0 = 0.5                                                                 # and then on top of it there is us
    for i, (g, k, dom) in enumerate(((-0.62, 0.8, STONE), (-0.48, 0.55, LINE), (-0.36, 0.95, BONE), (0.35, 0.9, LINE), (0.5, 0.5, STONE), (0.66, 1.0, BONE))):
        o = np.array([math.sin(g), 0, math.cos(g)])
        man(w, o * 800 + UP * 150, UP, -o, dom, k, ((0.2, 0.9 if i % 2 else 0.1), (0.3, 0.1)), part="us")
        for e in (-1, 0, 1):
            w.part = "ledge"
            q = o * 812 + UP * 140 + np.cross(UP, o) * 58 * e
            w.plate(q, UP, o, (54, 14, 92), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "line", "man", "dad", "us", "horn", "tooth", "three horns", "jaw", "back bone", "ladder", "ledge", "cliff", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1175], [0, -40, 0], 122),
    "bones": eye([60, -260, -560], [0, -380, 700], 104),
    "road": eye([-420, -560, -960], [40, -560, -200], 92),
    "ring": eye([-900, 520, -520], [0, 0, 100], 108),
}
PARTS = {"nucleus": "Snailrace", "membrane": "Ammonites", "cytoplasm": ("Highfive", "streams"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
