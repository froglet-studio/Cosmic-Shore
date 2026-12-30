"""It is going to and fro, and it is the only thing in the room that is standing still.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theroomturns"
SEED = 2707
NAME = "It Is Not the Weight That Is Turning, It Is You"
DESCRIPTION = "There is a long wire from the top of a dome, and a brass ball on the end of it, and round it on the floor a ring of small pegs. It goes to and fro. Every few minutes it knocks over a peg, and always the next one. Nobody has touched it. It is going the way it always went, and the floor is turning under it, and the dome, and the street outside, and all the people who came in to look. They used to know that the world went round. This was the first time that anybody could stand and watch it."
SUBJECT = "Foucault's pendulum, swinging in one plane while the Earth turns, knocking over pegs."
ORIGIN = {
    "maker": "somebody who had it hung in a dome so that everybody could come",
    "today": "swinging",
    "needs": "a floor that goes round",
}
STONE, DARK, BRASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
FLOOR = -640.0
TOP = np.array([0.0, 1010.0, 90.0])
SWING = -0.80                                                                # which way it goes, and always went


def weight(w):
    """A long wire, and a brass ball with a point on it."""
    d = np.array([math.cos(SWING), 0, math.sin(SWING)])
    c = d * 640 + UP * (FLOOR + 250)
    line = c - TOP
    n = W.unit(line)
    a, b = W.tangent_pair(n)
    ball(w, c, 112, BRASS, "weight", 72, 20)
    for k, r in ((-64, 116), (0, 134), (64, 116)):
        for i in range(24):
            f = math.tau * i / 24
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "band"
            w.plate(c + n * k + o * r, o, n, (28, 9, 9), W.BLUE if k else BRASS)
    for i in range(4):
        w.part = "point"
        w.plate(c + n * (142 + 20 * i), a, n, (30 - 7 * i, 30 - 7 * i, 18), BRASS)
    far = np.linalg.norm(line) - 130
    for i in range(int(far / 36)):
        p = TOP + n * (30 + 36 * i)
        if fits(p, 440, 1140):
            w.part = "wire"
            w.plate(p, a, n, (12, 12, 32), W.BLUE if i % 4 else BRASS)
    for g in range(1, 6):                                                    # where it was, a moment ago, and a moment before
        t = 1 - 0.19 * g - 0.035 * g * g
        e = d * 640 * t + UP * (FLOOR + 250 - 160 * (1 - t * t) * 0.35)
        if fits(e, 520):
            for i, q in enumerate(W.fibonacci(30)):
                if i % (g + 1) == 0:
                    w.part = "was"
                    w.plate(e + q * 104, q, W.tangent_pair(q)[0], (24, 9, 24), BRASS)


def pegs(w):
    """The pegs, standing in a ring, and the ones that it has knocked over, always the next one."""
    n = 96
    for i in range(n):
        f = math.tau * i / n
        o = np.array([math.cos(f), 0, math.sin(f)])
        t = np.array([-o[2], 0, o[0]])
        p = o * 770 + UP * (FLOOR + 14)
        turn = (f - SWING) % math.pi
        down = turn < 1.15
        for k in range(2):
            w.part = "peg"
            if down:
                w.plate(p + W.unit(o + 0.35 * t) * (14 + 29 * k) + UP * 9, UP, W.unit(o + 0.35 * t), (15, 13, 26), BRASS)
            else:
                w.plate(p + UP * (18 + 30 * k), -o, UP, (17, 14, 27), W.BLUE if k else BRASS)


def floor(w):
    """A clock face laid in marble, and it is the clock that is moving."""
    for m in range(14):
        r = 60 + 62.0 * m
        n = max(6, 6 * int(round(math.tau * r / 62 / 6)))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            c = o * r + UP * FLOOR
            if m == 11:
                continue
            star = abs(((f * 12 / math.tau) % 1) - 0.5) < 0.5 * (1 - m / 9.5)
            w.part = "marble"
            w.plate(c, UP, o, (math.tau * r / n - 7, 12, 54), STONE if star else DARK if (m + i) % 2 or m > 11 else W.BLUE)
    for i in range(144):                                                     # hours and minutes, let into the ring under the pegs
        f = math.tau * i / 144
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "hours"
        w.plate(o * 742 + UP * FLOOR, UP, o, (11 if i % 6 else 24, 13, 34 if i % 6 else 56), STONE if i % 6 else BRASS)


def dome(w):
    """Columns all round, and a round roof in squares, and people leaning on the rail."""
    n = 16
    for i in range(n):
        f = math.tau * (i + 0.5) / n
        if abs(f - 1.5 * math.pi) < 0.42:
            continue                                                         # the door
        o = np.array([math.cos(f), 0, math.sin(f)])
        t = np.array([-o[2], 0, o[0]])
        for k in range(12):
            for e in range(6):
                g = math.tau * e / 6
                q = o * math.cos(g) + t * math.sin(g)
                w.part = "column"
                w.plate(o * 965 + UP * (FLOOR + 62 + 62 * k) + q * 27, q, UP, (24, 11, 56), W.BLUE if k in (0, 11) else STONE)
    for m in range(7):
        b = 0.24 + 0.17 * m
        r, y = 1075 * math.cos(b), 1075 * math.sin(b)
        k = max(8, int(round(math.tau * r / 112 / 4)) * 4)
        for i in range(k):
            f = math.tau * i / k
            d = np.array([math.cos(f) * math.cos(b), math.sin(b), math.sin(f) * math.cos(b)])
            t = np.array([-math.sin(f), 0, math.cos(f)])
            v = np.cross(t, d)
            for s in (-1, 1):                                                # each square is a frame, with a gold flower in it
                w.part = "square"
                w.plate(d * 1075 + t * s * 38, -d, v, (12, 10, 128), DARK)
                w.plate(d * 1075 + v * s * 64, -d, t, (12, 10, 60), DARK)
            w.part = "flower"
            w.plate(d * 1092, -d, t, (34, 16, 34), BRASS if (i + m) % 2 else W.BLUE)


def people(w):
    """All the people who came in to look, and every one of them is going round."""
    for i in range(44):
        f = math.tau * i / 44
        o = np.array([math.cos(f), 0, math.sin(f)])
        t = np.array([-o[2], 0, o[0]])
        w.part = "rail"
        w.plate(o * 858 + UP * (FLOOR + 62), -o, t, (13, 13, 112), W.BLUE)
        w.plate(o * 858 + UP * (FLOOR + 30), -o, UP, (11, 11, 46), W.BLUE)
        if i % 7 in (0, 3):
            continue
        tall = 1 + 0.35 * math.sin(5.1 * i)
        p = o * 902 + UP * (FLOOR + 14)
        lean = W.unit(UP - 0.18 * o)
        dom = STONE if i % 3 else DARK
        w.part = "person"
        w.plate(p + lean * 36 * tall, -o, lean, (32, 20, 60 * tall), dom)
        w.plate(p + lean * 86 * tall, -o, lean, (42, 22, 36 * tall), dom)
        w.part = "face"
        w.plate(p + lean * 122 * tall, -o, lean, (22, 20, 24), W.BLUE)
        if i % 5 == 1:
            w.plate(p + lean * 140 * tall, lean, t, (34, 9, 34), BRASS)      # a hat
        if i % 9 == 2:
            w.plate(p + lean * 110 * tall - o * 38 + t * 14, t, -o, (10, 10, 44), dom)      # there, look


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    weight(w)
    pegs(w)
    people(w)
    floor(w)
    dome(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "weight", "band", "point", "wire", "peg", "face", "person", "rail", "hours", "was", "marble", "column", "flower", "square")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, -60, -1090], [60, -230, 0], 108),
    "pegs": eye([-80, -400, -760], [560, -470, -330], 100),
    "above": eye([-330, 720, -560], [120, -500, 80], 110),
    "people": eye([-520, -470, -200], [560, -430, 420], 104),
}
PARTS = {"nucleus": "Higherplease", "membrane": "Constellation", "cytoplasm": ("Dust", "rings"), "sky": "Hush"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Time", 3), ("Moth", "Space", 4), ("Lantern", "Charge", 3), ("Goose", "Mass", 3))]
HIVES = []
