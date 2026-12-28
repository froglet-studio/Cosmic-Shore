"""He had a bar of chocolate in his pocket, and then he had not.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notthechocolate"
SEED = 2929
NAME = "It Was Not Even a Hot Day"
DESCRIPTION = "He made the things for finding aeroplanes in the dark. It is a lump of copper with holes in it, and it hums, and it sends something out that you can not see. He was standing in front of one, he was only looking. And he put his hand in his pocket, and it had all gone soft. It was his chocolate, he always had some, for the squirrels. And it was not a hot day. Other people had been stood there and had soft chocolate, and all of them had gone and changed their trousers. But he sent a boy out for some popcorn. He put the bag down in front of it, and he stood back. And there was one. And there was another one. And then it was all of them, it was all over the lab. It went behind the cupboards. The next day he did an egg, in a kettle, and there was a man who would not believe him, and he bent down to look in at the top. It was that man who had the egg. So then they made one that you could buy. It was as tall as a fridge, and it had to be plumbed in like a bath. He had never been to school much. He was an orphan, and he had taught himself all of it at night, on a ship. They gave him two dollars."
SUBJECT = "Percy Spencer discovers microwave cooking 1945, cavity magnetron, Raytheon Radarange, melted chocolate peanut cluster bar, popcorn, exploding egg"
ORIGIN = {
    "maker": "a lump of copper with holes in it, that was only meant for aeroplanes",
    "today": "it was in his pocket, and it was for the squirrels",
    "needs": "somebody to go out for some popcorn",
}
FOIL, PAPER, CHOC = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

A = W.unit(np.array([1.0, 0.20, 0.10]))                                      # along the bar
N = W.unit(np.array([0.10, 0.30, -1.0]) - A * (np.array([0.10, 0.30, -1.0]) @ A))      # out of the front of it
B = np.cross(N, A) * (1 if np.cross(N, A)[1] > 0 else -1)                    # up it
MID = np.array([0.0, 30.0, -640.0])


def sag(x, y):
    """It is still hard at the wrapper end, and at the other end it is not."""
    t = max(0.0, (x + 60) / 700)
    return t * t


def build(w):
    n = 4
    for i in range(7):
        for j in range(4):
            cx, cy = -590 + 196.0 * i, -270 + 180.0 * j
            soft = sag(cx, cy)
            for a in range(n):
                for b in range(n):
                    x, y = (a - 1.5) / 1.5, (b - 1.5) / 1.5
                    edge = max(abs(x), abs(y)) > 0.9
                    px, py = cx + 64 * x, cy + 58 * y
                    drop = 210 * sag(px, py) * (1 + 0.5 * math.sin(px * 0.021 + 1.2))
                    p = MID + A * px + B * py - UP * drop + N * ((8 if edge else 34) * (1 - 0.7 * min(1, soft)))
                    if fits(p, 455, 1150):
                        w.part = "choc"
                        tip = N + (A * x + B * y) * (0.75 if edge else 0.12) * (1 - 0.6 * min(1, soft)) - UP * 0.25 * soft
                        w.plate(p, tip, B, (43, 17, 41), CHOC)
    for k in range(17):                                                      # and it runs
        x = 60 + 41.0 * k
        s = sag(x, 0)
        top = MID + A * x - B * 350 - UP * 215 * s
        long = 70 + 330 * abs(math.sin(k * 1.7)) * min(1, 0.45 + s)
        m = int(long / 34)
        for i in range(m):
            p = top - UP * (34 * i + 10) - Z * 6 * math.sin(i)
            r = 17 + (15 if i == m - 1 else 0) + 6 * (i == 0)
            if fits(p, 455, 1150):
                for e in range(4):
                    g = math.tau * e / 4 + 0.785
                    o = np.array([math.cos(g), 0, math.sin(g)])
                    w.part = "drip"
                    w.plate(p + o * r, o, UP, (r * 1.35, 10, 31), CHOC)
    for i in range(24):                                                      # it is sitting in a pool of itself
        for r in range(1, 9):
            g = math.tau * (i + 0.5 * (r % 2)) / 24
            q = 52.0 * r * (1 + 0.16 * math.sin(3 * g + 1))
            p = np.array([330 + q * 1.15 * math.cos(g), -830 + 6 * math.sin(r), -430 + q * 0.75 * math.sin(g)])
            if fits(p, 470, 1150) and (r > 2 or i % 3 == 0):
                w.part = "pool"
                w.plate(p, UP, np.array([-math.sin(g), 0, math.cos(g)]), (45, 12, min(64, q * 0.24)), CHOC)
    for i in range(12):                                                      # silver paper, folded back
        for j in range(-8, 9):
            t = i / 11
            curl = 1.9 * t
            p = MID - A * (560 + 210 * math.sin(curl)) + B * 47.0 * j + N * (62 + 150 * (1 - math.cos(curl)))
            if fits(p, 455, 1155):
                w.part = "foil"
                nn = N * math.cos(curl) - A * math.sin(curl) * -1
                w.plate(p + N * 5 * ((i + j) % 2), nn + 0.35 * B * (1 if (i + j) % 2 else -1), B, (42, 11, 43), FOIL)
    for i in range(14):
        for j in range(-8, 9):
            p = MID - A * (300 + 47.0 * i) + B * 47.0 * j - N * 52
            if fits(p, 455, 1155):
                w.part = "paper"
                w.plate(p, N, B, (43, 13, 43), PAPER if (i // 2) % 3 else W.BLUE)
    for i in range(11):                                                      # the thing that hums: it is behind, with fins on
        for k in range(30):
            g = math.tau * k / 30
            o = np.array([math.cos(g), 0, math.sin(g)])
            y = 500 + 46.0 * i
            r = 330 if i % 2 else 235
            p = np.array([0, y, 260.0]) + o * r
            if fits(p, 470, 1150):
                w.part = "hum"
                w.plate(p, o + UP * 0.1 if not i % 2 else UP, UP if not i % 2 else o, (math.tau * r / 30 * 0.88, 13, 40 if not i % 2 else 92), PAPER)
    for k in range(5):
        for i in range(34):
            g = math.tau * i / 34
            o = np.array([math.cos(g), math.sin(g), 0])
            r = 520 + 105.0 * k
            p = o * r * np.array([1, 0.86, 0]) + Z * (330 + 40 * k)
            if fits(p, 500, 1150) and (i + 2 * k) % 9 < 6:
                w.part = "wave"
                w.plate(p, o, np.cross(o, Z), (17, 12, math.tau * r / 34 * 0.8), FOIL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "choc", "drip", "foil", "paper", "pool", "hum", "wave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 40, -1175], [0, -60, 0], 118),
    "running": eye([780, -560, -840], [300, -300, -500], 92),
    "wrapper": eye([-900, 380, -700], [-420, -60, -520], 92),
    "hum": eye([-620, 900, -420], [60, 600, 260], 96),
}
PARTS = {"nucleus": "Heisallours", "membrane": "Lightning", "cytoplasm": ("Acorn", "even"), "sky": "Cupcakes"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ocotillo", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Rootvole", "Time", 3), ("SugarGlider", "Space", 3), ("Hummingbird", "Charge", 3), ("Ladybird", "Mass", 2))]
HIVES = []
