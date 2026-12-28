"""It is the biggest one there has ever been, and it is made of trees.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlytheonce"
SEED = 2902
NAME = "He Only Said He Was Going to Taxi"
DESCRIPTION = "They told him that it would not go. It has got eight engines, and you could stand up inside the wing. And there was not any metal to be had, because of the war, so he made it out of wood, and by the time that he had finished it then there was not a war. And they had him up in front of a lot of men behind a table, and they said, where has all the money gone. And he said, if it does not fly then I will leave the country and I will not come back. So there it was on the water. And there were a lot of people in boats. He had got his lucky hat on. And he said that he was only going to taxi up and down. So he went up, and he went down, and most of the newspaper men went home to write that. And then he did it once more. And there was somebody still on it with a microphone, and the noise of the water stopped. And he said, are we flying. And they were as high as a house, for a mile, for not quite a minute. And he put it down again. And then he put it in a shed, and he had people look after it every day, for thirty years, all ready to go, and he never did it again."
SUBJECT = "Spruce Goose, Hughes H-4 Hercules, Howard Hughes 1947, wooden flying boat, Long Beach harbour, largest seaplane"
ORIGIN = {
    "maker": "a man in his lucky hat, and a great many trees",
    "today": "he is only going to taxi",
    "needs": "to have it kept warm for him for thirty years",
}
WOOD, PROP, SEA = W.TEAMS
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

MID = 655.0                                      # how high up the middle of it is


def tube(z):
    """How wide and how deep it is, along from the nose (-1050) to the tail (1050), and how high its middle is."""
    t = (z + 850) / 2000
    r = 178 * min(1.0, math.sqrt(max(0.0, t) / 0.13)) if t < 0.13 else 178 * (1 - max(0, t - 0.42) ** 1.5 * 1.75)
    return max(18.0, r), MID + (150 * max(0, t - 0.45) ** 1.6 * 1.2)


TILT = 0.38                                      # its nose is up


class Going:
    """Everything that is on it goes up with it."""
    def __init__(self, w):
        self.w, self.part = w, ""

    def turn(self, d):
        d = np.asarray(d, float)
        return np.array([d[0], d[1] * math.cos(TILT) - d[2] * math.sin(TILT), d[1] * math.sin(TILT) + d[2] * math.cos(TILT)])

    def at(self, p):
        return self.turn(np.asarray(p, float) - UP * MID) * 0.92 + np.array([0.0, 640.0, 120.0])

    def plate(self, p, n, along, size, dom):
        self.w.part = self.part
        self.w.plate(self.at(p), self.turn(n), self.turn(along), tuple(x * 0.92 for x in size), dom)


def plane(w):
    v = Going(w)
    ok = lambda p, a, b: fits(v.at(p), a, b)
    n = 32                                                                   # and it is made of trees
    for i in range(n):
        z = -820 + 1640 * (i + 0.5) / n
        r, y = tube(z)
        r2, y2 = tube(z + 10)
        k = max(6, round(math.tau * r / 60))
        for j in range(k):
            g = math.tau * (j + 0.5 * (i % 2)) / k
            o = np.array([math.sin(g) * 0.9, -math.cos(g) * (1.12 if math.cos(g) > 0 else 0.95), 0])
            p = np.array([0, y, z]) + o * r
            along = np.array([0, y2, z + 10]) + o * r2 - p
            if ok(p, 470, 1170):
                v.part = "body"
                window = -0.25 < math.cos(g) + 0.35 < 0.0 and i % 2 == 0
                v.plate(p, o, along, (math.tau * r / k * 0.9, 15, 47), PROP if window else WOOD if i % 8 == 0 or abs(math.cos(g)) > 0.93 else W.BLUE)
    for e in (-1, 1):                                                        # you could stand up inside the wing
        for i in range(17):
            x = 205 + 50.0 * i
            ch = 330 - 11 * i
            y = MID + 120 - 0.20 * (x - 200) * (0.6 + 0.0016 * (x - 200))
            for s in (-1, 1):
                for m in range(5):
                    t = (m + 0.5) / 5
                    z = -330 + ch * t + 3.5 * i
                    thick = (62 - 2.6 * i) * math.sin(math.pi * min(1, 0.12 + t ** 0.7 * 0.9)) ** 0.8
                    p = np.array([e * x, y + s * thick, z])
                    if ok(p, 470, 1168):
                        v.part = "wing"
                        v.plate(p, UP * s - Z * (0.45 if m == 0 else 0), X, (ch / 5 * 0.92, 12, 46), WOOD if m == 0 or i == 16 else W.BLUE)
        for k in range(4):                                                   # eight engines
            x = 270 + 152.0 * k
            y = MID + 120 - 0.20 * (x - 200) * (0.6 + 0.0016 * (x - 200))
            c = np.array([e * x, y, -400.0])
            for m in range(3):
                for j in range(9):
                    g = math.tau * j / 9
                    o = np.array([math.cos(g), math.sin(g), 0])
                    if ok(c + o * 47 + Z * 38 * m, 470, 1168):
                        v.part = "engine"
                        v.plate(c + o * (47 - 5 * (m == 0)) + Z * 38 * m, o, Z, (29, 13, 35), WOOD if m == 0 else W.BLUE)
            for j in range(4):
                g = math.tau * j / 4 + 0.5 * k + 0.4 * e
                o = np.array([math.cos(g), math.sin(g), 0])
                for m in range(3):
                    p = c - Z * 40 + o * (14 + 27 * m + 10)
                    if ok(p, 470, 1170):
                        v.part = "prop"
                        v.plate(p, Z + np.cross(Z, o) * 0.35, o, (25, 10, 25), PROP)
        for m in range(6):                                                   # a float, on a leg
            x = 850.0
            c = np.array([e * x, 330.0 - 0 * m, -250 + 38.0 * m])
            for j in range(6):
                g = math.tau * j / 6
                r = 34 * math.sin(math.pi * (m + 0.7) / 6.4)
                v.part = "float"
                v.plate(c + np.array([math.cos(g), math.sin(g), 0]) * r, [math.cos(g), math.sin(g), 0], Z, (r * 0.95, 11, 35), WOOD)
        for m in range(8):                                                   # and the tail
            for h in range(3):
                p = np.array([e * (70 + 46.0 * m), tube(800)[1] + 60, 690 + 44.0 * h + 6 * m])
                if ok(p, 470, 1168):
                    v.part = "tail"
                    v.plate(p, UP, X, (41, 17, 43), WOOD if h == 0 or m == 7 else W.BLUE)
    for m in range(8):
        for h in range(5 - m // 3):
            p = np.array([0, tube(800)[1] + 85 + 40.0 * m, 650 + 41.0 * h + 13 * m])
            if ok(p, 470, 1170):
                v.part = "fin"
                v.plate(p, X, UP, (38, 19, 37), WOOD if h == 0 or m > 5 else W.BLUE)


def build(w):
    plane(w)
    up = Going(w).turn(UP)                                                   # he had got his lucky hat on
    man(w, Going(w).at(np.array([0.0, tube(-300)[1] + 180, -330.0])), up, Going(w).turn(-Z), PROP, 1.0, ((0.3, 1.3), (0.6, 0.3)), hat=SEA, part="man")
    for i in range(520):                                                     # the water, and the noise of it stopped
        g = i * W.GOLDEN
        r = 850 * math.sqrt((i + 0.5) / 520)
        x, z = r * math.sin(g), -r * math.cos(g)
        h = 16 * math.sin(x / 70.0 + math.sin(z / 110.0)) * math.cos(z / 85.0)
        track = abs(abs(x) - 62) < 40
        p = np.array([x, -770.0 + h + (20 if track else 0), z])
        if fits(p, 480, 1168):
            w.part = "sea"
            w.plate(p, UP + np.array([0.2 * math.cos(x / 70.0), 0, 0.2 * math.sin(z / 85.0)]), Z, (39, 12, 52), SEA if track or h > 10 else W.BLUE)
    for i in range(130):                                                     # that is the last bit of it, falling off
        t = (i * 0.7549) % 1
        s = (i * 0.5698) % 1
        g = math.tau * ((i * 0.618) % 1)
        z = -560 + 1250 * t
        y = -720 + 1100 * s ** 1.4
        x = 40 * math.cos(g) + (1 - s) * 210 * math.cos(g)
        p = np.array([x, y, z])
        if fits(p, 480, 1160) and y < 300 - 0.4 * z:
            w.part = "drip"
            w.plate(p, [math.cos(g), 0, math.sin(g)], UP, (12, 12, 25 + 24 * (1 - s)), SEA if i % 2 else W.BLUE)
    for k, (x, z, yaw) in enumerate(((-480.0, -560.0, 0.4), (470.0, -520.0, -0.5), (-640.0, 100.0, 0.1), (650.0, 60.0, 0.0), (-240.0, -800.0, 0.9), (260.0, -790.0, -0.8))):       # and there were a lot of people, in boats
        c = np.array([x, -735.0, z])
        f = np.array([math.sin(yaw), 0, -math.cos(yaw)])
        s = np.cross(UP, f)
        for m in range(-3, 4):
            wide = 41 * math.sqrt(max(0.08, 1 - (m / 3.7) ** 2))
            for e in (-1, 1):
                p = c + f * 36 * m + s * e * wide + UP * (3.0 * m * m * (m > 0))
                if fits(p, 460, 1168):
                    w.part = "boat"
                    w.plate(p, s * e - UP * 0.5, f, (36, 12, 34), PROP)
            p = c + f * 36 * m - UP * 17
            if fits(p, 460, 1168) and abs(m) < 3:
                w.part = "boat"
                w.plate(p, UP, f, (wide * 1.5, 11, 34), W.BLUE)
        for m in (-1, 1):
            man(w, c + f * 40 * m - UP * 8, UP, np.array([-x, 0, -200.0]) if k < 4 else Z, SEA if m > 0 else PROP, 0.95, ((0.3, 1.2), (0.2, 0.6 * m)), part="crowd")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "crowd", "prop", "engine", "float", "body", "wing", "fin", "tail", "boat", "drip", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1175], [0, 30, 0], 122),
    "under": eye([-560, -520, -860], [0, 420, 0], 104),
    "engines": eye([420, 420, -1060], [420, 720, -400], 88),
    "tail": eye([620, 640, 760], [0, 480, 0], 108),
}
PARTS = {"nucleus": "Minotaur", "membrane": "Rigging", "cytoplasm": ("Samara", "streams"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
