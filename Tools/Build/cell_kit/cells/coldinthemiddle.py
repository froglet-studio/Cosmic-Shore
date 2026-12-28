"""It is boiling round the edge and it is still frozen in the middle.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "coldinthemiddle"
SEED = 2760
NAME = "It Says Two Minutes and Then Leave It to Stand"
DESCRIPTION = "It is a tin box, and there are waves in it, and they cannot get out by the holes in the door because the holes are too small. They go across, and they come back, and where they meet going both ways they stand still. In some places it is all shaking and in others there is nothing doing at all. All the water in the pie has a front and a back and is trying to face the right way, and the right way changes five thousand million times in a second. So that is hot. But the middle of the pie is sitting where there is nothing doing. That is why it goes round."
SUBJECT = "Inside a microwave oven, standing waves in a tin box heating a pie on a turntable, with a cold spot in the middle."
ORIGIN = {
    "maker": "a man who found that the chocolate had melted in his pocket",
    "today": "one minute and forty seconds to go",
    "needs": "to go round",
}
TIN, COLD, HOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
A, B, C = 700.0, 560.0, 610.0
X = np.array([1.0, 0, 0])
Z = np.array([0.0, 0, 1.0])


def box(w):
    """The tin: a floor, a lid, a back and two sides, with the front of it open."""
    e = 70.0
    for i in range(-10, 10):
        for k in range(-9, 9):
            x, z = (i + 0.5) * e, (k + 0.5) * e
            for y in (-B - 20, B + 20):
                if abs(z) < C and fits([x, y, z], 440, 1160) and (y < 0 or (i + k) % 2 == 0 or abs(i + 0.5) > 8 or z > 540 or z < -540):
                    w.part = "tin"
                    w.plate([x, y, z], [0, np.sign(y), 0], Z, (e - 5, 4.5, e - 5), TIN if (i + k) % 7 not in (0, 3) else W.BLUE)
    for j in range(-8, 8):
        y = (j + 0.5) * e
        for i in range(-10, 10):
            x = (i + 0.5) * e
            if fits([x, y, C + 20], 440, 1160):
                w.part = "tin"
                w.plate([x, y, C + 20], Z, UP, (e - 5, 4.5, e - 5), TIN if (i + j) % 7 not in (0, 3) else W.BLUE)
        for k in range(-9, 9):
            z = (k + 0.5) * e
            for s in (-1, 1):
                if abs(z) < C and fits([s * (A + 20), y, z], 440, 1160):
                    w.part = "tin"
                    w.plate([s * (A + 20), y, z], X * s, UP, (e - 5, 4.5, e - 5), TIN if (j + k) % 7 not in (0, 3) else W.BLUE)


def waves(w):
    """Where the waves stand still and shake: four lumps this way, three that way, and nothing in between."""
    for ix in range(4):
        for iy in range(3):
            for iz in range(3):
                c = np.array([(ix - 1.5) * 330, (iy - 1) * 330 + 90, (iz - 1) * 380])
                if not 545 < np.linalg.norm(c) < 960 or c[1] < -260:
                    continue
                r = 92 if (ix + iy + iz) % 2 else 74
                for m in range(4):                                           # a lump is four hoops, one in another
                    n = W.unit([math.sin(0.8 * m), math.cos(0.8 * m), 0.35 * (-1) ** m])
                    a, b = W.tangent_pair(n)
                    q = r - 17 * m
                    k = max(9, int(math.tau * q / 30))
                    for i in range(k):
                        g = math.tau * i / k
                        o = a * math.cos(g) + b * math.sin(g)
                        if fits(c + o * q, 450, 1150):
                            w.part = "wave"
                            w.plate(c + o * q, n, np.cross(n, o), (15, 11, math.tau * q / k - 4), HOT if (ix + iy + iz) % 2 else W.BLUE)


def pie(w):
    """The pie, on its plate, which goes round. It is hot in a ring and cold in the middle."""
    y = -B + 46
    for m in range(9):
        r = 34 + 55 * m
        n = max(6, int(math.tau * r / 56))
        for i in range(n):
            g = math.tau * i / n + 0.2 * m
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "plate"
            w.plate(o * r + UP * (y - 34), UP, o, (math.tau * r / n - 4, 10, 51), W.BLUE)
    for m in range(8):
        r = 22 + 48 * m
        n = max(5, int(math.tau * r / 46))
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r + UP * (y + 48 + 34 * math.cos(r / 250))
            slit = m in (2, 3) and i % (n // 6) == 0
            if fits(p, 428, 1160):
                w.part = "crust"
                w.plate(p, W.unit(UP + o * r / 900), o, (math.tau * r / n - 4, 30, 44), COLD if m < 4 else HOT)
                if m == 7:
                    for e in range(2):                                       # the crimp round the edge
                        w.plate(o * (r + 27) + UP * (y + 22 + 30 * e), W.unit(o + UP * 0.5 * e), UP, (math.tau * r / n - 9, 21, 32), HOT if (i + e) % 2 else W.BLUE)
    for k in range(6):                                                       # ice, still, in the middle of it
        g = math.tau * k / 6
        o = np.array([math.cos(g), 0, math.sin(g)])
        for j in range(5):
            w.part = "ice"
            w.plate(o * (190 + 20 * j) + UP * (y + 128 - 3 * j), UP, o, (15, 12, 18), W.BLUE)
    for s in range(12):
        g = math.tau * s / 12
        for k in range(9):
            t = k / 9
            p = np.array([math.cos(g + 0.5 * t) * (400 + 60 * t), y + 110 + 330 * t, math.sin(g + 0.5 * t) * (400 + 60 * t)])
            if fits(p, 470, 1100):
                w.part = "steam"
                w.plate(p, [math.cos(g), 0, math.sin(g)], [0.6 * math.cos(9 * t + s), 1, 0], (26 - 16 * t, 9, 34), HOT)


DIGIT = {"1": "010110010010111", "4": "101101111001001", "0": "111101101101111", ":": "000010000010000"}


def door(w):
    """The door, swung open, with the holes in it that are too small to get out by, and the numbers."""
    h = np.array([-A - 20, 0, -C + 10.0])
    u = W.unit([-0.30, 0, -1.0])
    n = np.cross(UP, u)
    for i in range(9):
        for j in range(-7, 8):
            p = h + u * (30 + 54 * i) + UP * 62 * j
            rim = i in (0, 8) or abs(j) > 5
            if fits(p, 470, 1165):
                w.part = "door"
                if rim:
                    w.plate(p, n, UP, (50, 46, 58), COLD if abs(j) < 7 or i % 2 else W.BLUE)
                else:
                    for e in (-1, 1):
                        w.plate(p + u * 13 * e, n, UP, (9, 12, 58), W.BLUE)
                        w.plate(p + UP * 15 * e, n, u, (9, 12, 15), W.BLUE)
    for d, ch in enumerate("1:40"):
        for k, on in enumerate(DIGIT[ch]):
            if on == "1":
                p = np.array([-195.0 + 130 * d + 33 * (k % 3), B + 118 - 33 * (k // 3) + 40, -C - 20])
                if fits(p, 470, 1165):
                    w.part = "digit"
                    w.plate(p, -Z, UP, (30, 30, 30), HOT)


def build(w):
    door(w)
    pie(w)
    waves(w)
    box(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "digit", "ice", "crust", "wave", "steam", "door", "plate", "tin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, 200, -1165], [0, -40, 0], 112),
    "pie": eye([-280, 40, -800], [40, -480, 0], 100),
    "door": eye([420, 260, -1080], [-700, 0, -760], 88),
    "waves": eye([500, 300, -560], [-160, 60, 200], 110),
}
PARTS = {"nucleus": "Blessyou", "membrane": "Carillon", "cytoplasm": ("Thaw", "layers"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
