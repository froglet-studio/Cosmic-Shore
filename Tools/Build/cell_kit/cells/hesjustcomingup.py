"""There is nothing on the paper, and then there is somebody looking at you.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hesjustcomingup"
SEED = 2759
NAME = "Do Not Open the Door, He Is Just Coming Up"
DESCRIPTION = "It is the cupboard under the stairs with a red lamp in it. You shine the picture on the paper and there is nothing there. It is quite blank, it looks like a mistake. Then you slide it under the water, which is not water, and rock it. You count. There is a sort of a smudge. There were ten little bits of silver in a grain that had been touched by the light, and now they are telling all the others. Then there are two eyes, and an ear, and it is the dog. It is the dog, in the garden, in about nineteen seventy. He had been in there all the time. Shut the door."
SUBJECT = "A photograph of a dog coming up in the developing tray in a darkroom, silver grains, an enlarger and a red lamp."
ORIGIN = {
    "maker": "somebody's father, on Sunday nights",
    "today": "you can see one of his ears",
    "needs": "the door kept shut",
}
RED, PRINT, TRAY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])
# who it is: # is black, + is grey, . is the white of the paper
DOG = """
........................
.....###........###.....
....#####......#####....
...######++++++######...
...#####++++++++#####...
...####++++++++++####...
...###++##++++##++###...
...###++##++++##++###...
....##++++++++++++##....
....##++++####++++##....
.....#+++######+++#.....
......+++.####.+++......
......++...##...++......
.......+.######.+.......
.......++......++.......
........++####++........
....+++++++##+++++++....
..++++++++++++++++++++..
.++++++++++++++++++++++.
.++++++++++++++++++++++.
""".strip().split('\n')


def paper(w):
    """The paper, in the tray, tipped up so that you can see it come."""
    c = np.array([0.0, -722.0, -150.0])
    n = W.unit([0.0, 0.62, -0.78])
    up = W.unit(np.array([0, 0.78, 0.62]))
    e = 36.0
    for j, row in enumerate(DOG):
        for i, ch in enumerate(row):
            p = c + X * (i - 11.5) * e + up * (9.5 - j) * e
            wet = 5 * math.sin(0.9 * i + 0.6 * j)
            late = j > 13 and (i * 7 + j * 5) % 3 == 0                       # this bit has not come up yet
            if not fits(p, 440, 1150):
                continue
            w.part = "print"
            w.plate(p + n * wet, W.unit(n + 0.05 * X * math.cos(0.9 * i + 0.6 * j)), up, (33, 14 if ch == "." else 17, 33), W.BLUE if ch == "." or late else PRINT if ch == "#" else RED)
    for s in (-1, 1):                                                        # the sides of the tray
        for k in range(21):
            p = c + X * s * 462 + up * (k - 10) * 37 + n * 8
            if fits(p, 440, 1165):
                w.part = "tray"
                w.plate(p, X * s, up, (70, 17, 34), TRAY)
        for k in range(25):
            p = c + up * s * 390 + X * (k - 12) * 37 + n * 8
            if fits(p, 440, 1165):
                w.part = "tray"
                w.plate(p, up * s, X, (70, 17, 34), TRAY)


def lamp(w):
    """The red lamp, which is all the light there is."""
    c = np.array([-640.0, 590.0, -300.0])
    for q in W.fibonacci(70):
        if q[1] < 0.55:
            w.part = "lamp"
            w.plate(c + q * 108, q, W.tangent_pair(q)[0], (39, 13, 39), RED if abs(q[1]) > 0.1 else W.BLUE)
    for m in range(4):
        r = 118 - 27 * m
        for i in range(16):
            g = math.tau * i / 16
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "lamp"
            w.plate(c + o * r + UP * (74 + 27 * m), W.unit(o * 0.6 + UP), o, (math.tau * r / 16 - 3, 13, 36), W.BLUE)
    for i, q in enumerate(W.fibonacci(60)):
        if q[1] > 0.5:
            continue
        for k in range(3):
            p = c + q * (160 + 58 * k)
            if fits(p, 480, 1130):
                w.part = "glow"
                w.plate(p, W.tangent_pair(q)[0], q, (13, 9, 38), RED)


def enlarger(w):
    """The thing that you shine it with: a head on a post, a bellows, and what comes out of the bottom."""
    c = np.array([560.0, 700.0, 170.0])
    for m, (r, y) in enumerate(((60, 210), (100, 172), (124, 128), (124, 78), (124, 28), (96, -14), (112, -44), (84, -74), (100, -104), (70, -134), (52, -168), (52, -202))):
        k = max(8, int(math.tau * r / 40))
        for i in range(k):
            g = math.tau * i / k
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + o * r + UP * y
            if fits(p, 455, 1165):
                w.part = "enlarger"
                w.plate(p, W.unit(o + UP * (0.7 if m < 2 else 0.5 * (-1) ** m if 4 < m < 10 else 0)), UP, (math.tau * r / k - 4, 13, 42 if m < 5 else 32), W.BLUE if m in (3, 6, 8) else TRAY)
    for k in range(26):
        p = np.array([700.0, 820 - 58 * k, 400.0])
        if fits(p, 470, 1150):
            w.part = "post"
            for o in (X, -X, np.array([0, 0, 1.0]), np.array([0, 0, -1.0])):
                w.plate(p + o * 18, o, UP, (30, 11, 54), TRAY if k % 4 else W.BLUE)
    for s in range(12):
        g = math.tau * s / 12
        o = np.array([math.cos(g), 0, math.sin(g)])
        for k in range(9):
            p = c + UP * (-250 - 62 * k) + o * (40 + 21 * k)
            if fits(p, 480, 1150):
                w.part = "beam"
                w.plate(p, o, W.unit(o * 0.34 - UP), (15, 8, 47), W.BLUE)


def line_(w):
    """The ones from before, hung up to dry with pegs."""
    for i in range(60):
        g = math.radians(18) + math.radians(144) * i / 59
        o = np.array([math.cos(g), 0, math.sin(g)])
        y = 520 - 42 * abs(math.sin(math.pi * i / 59 * 5))
        w.part = "string"
        w.plate(o * 905 + UP * y, UP, np.cross(UP, o), (11, 11, 34), W.BLUE)
    for m in range(5):
        g = math.radians(18 + 144 * (m + 0.5) / 5)
        o = np.array([math.cos(g), 0, math.sin(g)])
        s = np.cross(UP, o)
        top = o * 905 + UP * 455
        for i in range(-3, 4):
            for j in range(9):
                y = -28 - 35 * j
                a, b = i / 3.0, (j - 4) / 4.0
                edge = abs(i) == 3 or j in (0, 8)
                ink = {0: b > 0.25 + 0.2 * a, 1: a * a + (b + 0.1) ** 2 < 0.42, 2: abs(a) < 0.4 and b > -0.5, 3: b > 0.5 - 0.7 * abs(a), 4: abs(a - 0.5 * b) < 0.36}[m]
                w.part = "dry"
                w.plate(top + s * 35 * i + UP * y + o * 9 * math.sin(0.5 * j + m), -o, UP, (32, 11, 32), W.BLUE if edge or not ink else PRINT if (i + j) % 2 else RED)
        for e in (-1, 1):
            w.part = "peg"
            w.plate(top + s * 78 * e + UP * 12, -o, UP, (15, 26, 66), TRAY)


def tongs(w):
    """The tongs, because you must not put your fingers in it."""
    a = np.array([-430.0, -560.0, -300.0])
    d = W.unit([-0.62, 0.62, -0.38])
    s = W.unit(np.cross(d, [0, 0, 1.0]))
    for e in (-1, 1):
        for k in range(11):
            t = k / 10
            p = a + d * 42 * k + s * e * (12 + 62 * math.sin(math.pi * (0.15 + 0.6 * t)) - 40 * t * t)
            if fits(p, 470, 1150):
                w.part = "tongs"
                w.plate(p, s * e, d, (34, 13, 38), PRINT if k > 1 else W.BLUE)


def build(w):
    paper(w)
    lamp(w)
    enlarger(w)
    line_(w)
    tongs(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "print", "tongs", "peg", "dry", "lamp", "enlarger", "post", "tray", "string", "beam", "glow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 200, -1160], [0, -130, 0], 112),
    "print": eye([-60, -160, -1060], [0, -700, -180], 84),
    "line": eye([-420, 380, -480], [150, 330, 800], 96),
    "lamp": eye([-300, 560, -1000], [-420, 400, -200], 96),
}
PARTS = {"nucleus": "Iris", "membrane": "Steam", "cytoplasm": ("Snowflake", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
