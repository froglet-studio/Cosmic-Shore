"""He is pedalling as hard as he can, and he is going over the sea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keeponpedalling"
SEED = 2914
NAME = "He Went Up to Say That He Was Stopping"
DESCRIPTION = "It is a bicycle, and it is an aeroplane, and it is mostly nothing. It is as wide as a big one, that you go on your holidays in, and you can pick it up with one hand. It is made of that stuff that you put over a sandwich. And there was a man in it, and he had to pedal it all the way to France. If he stopped then he would be in the sea, because it was only as high as a door. It should have been two hours. And then the wind got up, and it had been two hours, and he could not see France. His radio had gone, so that he could hear them and they could not hear him. And he had drunk all his water. And he had a cramp in this leg, and then he had a cramp in that one. So he thought, that is it. And he pointed to say, I am stopping, come and hook me on. And you have to go up a bit to be hooked on. So he pedalled as hard as he could, only that once, and he went up. And it was nice up there. It was smooth. It was only down by the waves that it had been so bumpy. So he shook his head at them, and he went on. It was nearly three hours. There was a beach, and there was a rock on it, and he went round the rock, and he stopped pedalling, and that was France."
SUBJECT = "Gossamer Albatross, Bryan Allen 1979 human-powered flight across the English Channel, Paul MacCready, Mylar, pedal aircraft"
ORIGIN = {
    "maker": "a bicycle, and that stuff that you put over a sandwich",
    "today": "he has gone up to say that he is stopping, and it is nice up there",
    "needs": "France",
}
FILM, MAN_, SEA = W.TEAMS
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


def wing(w, c, span, chord, droop, rib, part, tint):
    """It is mostly nothing. There are the ribs, and there is a shine on it here and there."""
    n = 2 * round(span / 58)
    for i in range(-n // 2, n // 2 + 1):
        x = i * 58.0
        t = abs(x) / span
        ch = chord * (1 - 0.45 * t ** 2)
        y = -droop * t ** 1.8
        tilt = X * 0 + UP - X * np.sign(x) * droop * 1.8 * t ** 0.8 / span
        for m in range(6):
            u = (m + 0.5) / 6
            p = c + np.array([x, y + 34 * math.sin(math.pi * min(1, u * 1.1 + 0.08)), ch * (u - 0.35)]) - UP * ch * (u - 0.35) * 0.5
            if fits(p, 440, 1168):
                slope = 34 * math.pi * math.cos(math.pi * min(1, u * 1.1 + 0.08)) / ch
                w.part = part
                if i % 2 == 0:
                    w.plate(p, X, Z + UP * (slope - 0.5), (26, 12, ch / 6 * 0.93), FILM if m in (0, 5) or i % 6 == 0 else W.BLUE)
                elif (i * 5 + m * 3) % 7 < 5 or m == 0:
                    w.plate(p, tilt - Z * (slope - 0.5), X, (ch / 6 * 0.9, 7 if m else 15, 90), tint if m == 0 else W.BLUE)


def build(w):
    c = np.array([0.0, 640.0, -60.0])
    wing(w, c, 910.0, 370.0, 150.0, 0, "wing", FILM)                         # as wide as a big one, that you go on your holidays in
    wing(w, np.array([0.0, 560.0, -650.0]), 330.0, 150.0, 26.0, 0, "little wing", FILM)
    for m in range(14):                                                      # a stick, to keep them together
        w.part = "pole"
        w.plate(np.array([0.0, 640 - 5.0 * m, -110 - 42.0 * m]), UP, Z, (17, 17, 39), MAN_ if m % 3 == 0 else W.BLUE)
    for e in (-1, 1):                                                        # and a lot of string
        for x in (330.0, 620.0):
            a, b = np.array([e * x, 640 - 150 * (x / 910) ** 1.8 - 26, -60.0]), np.array([0, 385.0, -470.0])
            for m in range(12):
                p = a + (b - a) * (m + 0.5) / 12
                if fits(p, 500, 1165):
                    w.part = "wire"
                    w.plate(p, Z, b - a, (5, 5, np.linalg.norm(b - a) / 12 * 0.8), W.BLUE)
    base = np.array([0.0, 285.0, -640.0])                                    # and there was a man in it
    f = np.array([-1.0, 0.0, 0.0])
    f = W.unit(np.array([-0.35, 0, -1.0]))
    man(w, base + UP * 22, UP + f * 0.12, f, MAN_, 1.35, ((0.8, 0.5), (0.8, 0.3)), stride=0.9, hat=SEA, part="man")
    s = np.cross(UP, f)
    for r, dom in ((40, MAN_), (22, W.BLUE)):                                # and he had to pedal
        for i in range(14 if r > 30 else 8):
            g = math.tau * i / (14 if r > 30 else 8)
            o = f * math.cos(g) + UP * math.sin(g)
            q = base + UP * 12 + f * 14 + s * 34 + o * r
            if fits(q, 440, 1168):
                w.part = "pedal"
                w.plate(q, o, np.cross(s, o), (13, 11, math.tau * r / (14 if r > 30 else 8) * 0.9), dom)
    for i in range(9):                                                       # he is in a sort of a bag
        for j in range(12):
            a = math.pi * (i + 0.5) / 9
            g = math.tau * j / 12
            p = base + np.array([0, 105, 10]) + UP * 190 * math.cos(a) + (f * 165 * math.cos(g) + s * 86 * math.sin(g)) * math.sin(a)
            if fits(p, 440, 1168) and (i + j) % 2 == 0:
                w.part = "bag"
                w.plate(p, UP * math.cos(a) / 190 + (f * math.cos(g) / 165 + s * math.sin(g) / 86) * math.sin(a), UP, (32, 6, 46), FILM if i in (0, 8) or j % 6 == 0 else W.BLUE)
    hub = np.array([0.0, 600.0, 330.0])                                      # it pushes from the back
    for m in range(6):
        w.part = "prop"
        w.plate(np.array([0.0, 606.0, 95 + 40.0 * m]), UP, Z, (15, 15, 36), W.BLUE)
    for e in (-1, 1):
        for m in range(8):
            o = X * math.cos(0.7) * e + UP * math.sin(0.7) * e
            p = hub + o * (18 + 34 * m)
            if fits(p, 440, 1168):
                w.part = "prop"
                w.plate(p, Z + np.cross(Z, o) * 0.5, o, (46 - 3.4 * m, 10, 32), MAN_)
    for i in range(1500):                                                    # it was only down by the waves that it had been so bumpy
        g = i * W.GOLDEN
        r = 900 * math.sqrt((i + 0.5) / 1500)
        x, z = r * math.sin(g), -r * math.cos(g)
        h = 46 * math.sin(z / 62.0 + 1.4 * math.sin(x / 200.0)) + 13 * math.sin(x / 40.0 + z / 90.0)
        p = np.array([x, -700.0 + h, z])
        n = np.array([-0.3 * math.cos(x / 40.0 + z / 90.0), 1, -0.70 * math.cos(z / 62.0 + 1.4 * math.sin(x / 200.0))])
        if z > 560 and abs(x) < 480 or not fits(p, 480, 1165):
            continue
        w.part = "sea"
        w.plate(p, n, X, (28, 12, 42), SEA if h > 27 else W.BLUE)
    for i in range(130):                                                     # and there was a rock on it, and he went round the rock, and that was France
        g = i * W.GOLDEN
        r = 230 * math.sqrt((i + 0.5) / 130)
        p = np.array([1.7 * r * math.sin(g), -690 + 60 * math.exp(-(r / 120) ** 2), 720 - r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "beach"
            w.plate(p, UP, X, (40, 13, 46), MAN_ if i % 5 == 0 else W.BLUE)
    for i, q in enumerate(W.fibonacci(70)):
        p = np.array([120.0, -585.0, 730.0]) + q * np.array([84.0, 118, 70]) * (1 + 0.14 * math.sin(5 * i))
        if q[1] > -0.6 and fits(p, 480, 1165):
            w.part = "rock"
            w.plate(p, q + 0.3 * np.array([math.sin(i), 0, math.cos(i)]), W.tangent_pair(q)[0], (42, 20, 42), SEA if i % 4 == 0 else W.BLUE)
    for k, (x, z) in enumerate(((-560.0, -420.0), (520.0, -360.0))):         # come and hook me on
        c = np.array([x, -640.0, z])
        for m in range(-3, 4):
            wide = 46 * math.sqrt(max(0.1, 1 - (m / 3.8) ** 2))
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + Z * 38 * m + X * e * wide, X * e - UP * 0.5, Z, (40, 12, 36), MAN_)
            if abs(m) < 3:
                w.plate(c + Z * 38 * m - UP * 18, UP, X, (35, 11, wide * 1.5), W.BLUE)
        man(w, c + UP * -8, UP, np.array([-x, 0, -200.0]), SEA, 1.15, ((0.4, 1.2), (0.4, 1.0)), part="crew")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "pedal", "crew", "pole", "prop", "little wing", "wing", "bag", "wire", "boat", "rock", "beach", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1175], [0, 40, 0], 122),
    "man": eye([260, 380, -1090], [0, 380, -600], 80),
    "wing": eye([-640, 900, -560], [100, 600, -100], 104),
    "france": eye([420, -260, 1010], [60, -560, 640], 96),
}
PARTS = {"nucleus": "Halfanhourround", "membrane": "Oceanliner", "cytoplasm": ("Gull", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
