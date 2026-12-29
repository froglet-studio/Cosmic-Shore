"""It is holding on by one corner, and there is somebody underneath who has been pushing since Christmas.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "holdingbyonecorner"
SEED = 2783
NAME = "It Is Only Holding On by One Corner"
DESCRIPTION = "You can move it with your tongue. You can move it right over flat, and it makes a noise, and your brother has gone out of the room. It used to have a long root like all the others. Somebody has been eating it from underneath. There is a big one down there, that was made before you could walk, and it has been waiting for the room, and it is coming up whether anybody has gone or not. It is not even cross. It just dissolves whatever is in the way. Dad has tied one end of a thread round it, and he has tied the other end to the door. He says that he will count to three. He is going to do it on two, he always does."
SUBJECT = "A wobbly milk tooth, its root dissolved by the adult tooth growing under it, jaw, gum, a thread tied to a door."
ORIGIN = {
    "maker": "somebody underneath, who wants the room",
    "today": "one, two",
    "needs": "to be put under a pillow",
}
GUM, NEW, THREAD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def arch(t):
    """The jaw: a horseshoe round the core, with the open end at the back. t from -1 to 1, 0 in front."""
    f = -math.pi / 2 + 2.15 * t
    r = 800 + 30 * abs(t)
    c = np.array([math.cos(f) * r, -150 + 60 * t * t, math.sin(f) * r])
    o = np.array([math.cos(f), 0, math.sin(f)])
    return c, o, np.array([-math.sin(f), 0, math.cos(f)])


def gum(w):
    """The gum, on both sides, with the front of it cut down so that you can see who is there."""
    for i in range(96):
        t = -1 + 2 * (i + 0.5) / 96
        c, o, s = arch(t)
        scallop = 26 * abs(math.sin(math.pi * 7 * (t + 1) / 1.0 * 0.5 * 1.0))
        for m in range(8):
            y = 40 - 58 * m + scallop * (m == 0)
            for e in (-1, 1):
                if e > 0 and abs(t) < 0.75 and 0 < m < 7:
                    continue
                p = c + o * (118 - 5 * (7 - m)) * e + UP * y
                if fits(p, 440, 1160):
                    w.part = "gum"
                    w.plate(p, W.unit(o * e + (0.6 * UP if m == 0 else 0 * UP)), UP, (math.tau * 800 * 0.68 / 96 + 3 * e, 3.4, 54), GUM)
        for k in range(4):
            p = c + o * (-88 + 58 * k) - UP * 400
            if fits(p, 460, 1165):
                w.part = "gum"
                w.plate(p, UP, s, (54, 3.4, 29), GUM)


def tooth(w, c, up, o, wide, high, deep, root, dom, part, eaten=False):
    """A tooth: a crown with a bevelled top and its roots under it."""
    up = W.unit(up)
    o = W.unit(o - up * (o @ up))
    s = np.cross(up, o)
    rows = max(3, round(high / 34))
    for m in range(rows + 1):
        t = m / rows
        k = (0.80 + 0.32 * math.sin(math.pi * (0.15 + 0.62 * t))) * (0.80 if m == rows else 1)
        for i in range(18):
            g = math.tau * i / 18
            a, b = math.cos(g), math.sin(g)
            e = (abs(a) ** 3.2 + abs(b) ** 3.2) ** (-1 / 3.2)
            p = c + up * high * t + (s * a * wide + o * b * deep) * e * k
            if fits(p, 440, 1165):
                w.part = part
                w.plate(p, W.unit(s * a / wide + o * b / deep), up, ((wide + deep) * 0.40, 24 if dom != W.BLUE else 13, high / rows - 2), dom)
    for i in range(3):
        for j in range(3):
            p = c + up * (high + 7 - 5 * (i == 1 and j == 1)) + s * wide * 0.5 * (i - 1) + o * deep * 0.5 * (j - 1)
            w.part = part
            w.plate(p, up, s, (deep * 0.5, 13, wide * 0.5), dom)
    for e in (-1, 1):
        for k in range(int(root / 32)):
            t = 32 * k / max(root, 1)
            r = wide * 0.30 * (1 - 0.62 * t)
            q = c - up * (20 + 32 * k) + s * e * wide * (0.44 + 0.12 * math.sin(3 * t))
            for i in range(7):
                g = math.tau * i / 7
                a = s * math.cos(g) + o * math.sin(g)
                if eaten and (i * 3 + k * 5) % 7 < 2 + k:
                    continue
                if fits(q + a * r, 440, 1165):
                    w.part = part
                    w.plate(q + a * r, a, up, (r * 0.92, 11, 30), dom)


def teeth(w):
    spots = [-0.92, -0.68, -0.45, -0.225, 0.0, 0.225, 0.45, 0.68, 0.92]
    for i, t in enumerate(spots):
        c, o, s = arch(t)
        big = 1.0 + 0.25 * abs(t)
        if i == 4:                                                           # the one: over on its corner
            up = W.unit(UP + 0.62 * s - 0.30 * o)
            tooth(w, c + UP * 150 - s * 40 - o * 10, up, o, 116, 210, 82, 130, W.BLUE, "loose", True)
            knot = c + UP * 150 - s * 40 - o * 10 + up * 34
            for k in range(20):
                g = math.tau * k / 20
                a = (s - up * (s @ up))
                a = W.unit(a)
                b = np.cross(up, a)
                w.part = "thread"
                w.plate(knot + a * math.cos(g) * 146 + b * math.sin(g) * 112, W.unit(a * math.cos(g) + b * math.sin(g)), W.unit(-a * math.sin(g) + b * math.cos(g)), (26, 18, 42), THREAD)
            start = knot + a * 146
            tooth(w, c - UP * 268, UP, o, 104, 190, 74, 60, NEW, "new")      # and who is under it
            continue
        tooth(w, c + UP * 46, UP, o, 104 * big, 200, 76 * big, 170 if i % 2 else 110, W.BLUE, "milk")
        if i in (2, 3, 5, 6):
            tooth(w, c - UP * 300, UP, o, 84, 96 + 26 * (i in (3, 5)), 62, 0, NEW, "new")
    return start


def door(w, start):
    """The door, and the handle, and him with his hand on it."""
    c = np.array([-630.0, 540.0, -260.0])
    n = W.unit([0.45, 0, -1.0])
    s = np.cross(UP, n)
    for i in range(-3, 4):
        for j in range(-5, 6):
            p = c + s * 52 * i + UP * 52 * j
            panel = abs(i) in (1, 2) and abs(j) in (1, 2, 3, 4)
            if fits(p, 460, 1165):
                w.part = "door"
                w.plate(p - n * (12 if panel else 0), n, UP, (49, 21, 49), W.BLUE if panel else THREAD)
    knob = c + s * 128 + n * 46 - UP * 20
    for q in W.fibonacci(24):
        w.part = "knob"
        w.plate(knob + q * 38, q, W.tangent_pair(q)[0], (24, 13, 24), THREAD)
    last = None
    for k in range(60):                                                      # not tight yet
        t = k / 59
        p = start + (knob + n * 44 - start) * t - UP * 150 * math.sin(math.pi * t) + n * 60 * math.sin(math.pi * t)
        r = np.linalg.norm(p)
        if r < 490:
            p = p * 490 / r
        if last is not None:
            w.part = "thread"
            w.plate((p + last) / 2, n, p - last, (22, 18, np.linalg.norm(p - last) + 1), THREAD)
        last = p


def tongue(w):
    """The tongue, which can't leave it alone."""
    for i in range(15):
        for j in range(-3, 4):
            t = i / 14
            x = 58 * j * (1 - 0.35 * t)
            z = 640 - 0 * t
            p = np.array([x, -470 - 60 * math.sin(math.pi * t) + 10 * abs(j), 560 - 1010 * t])
            if fits(p, 455, 1140) and np.linalg.norm(p) > 470:
                w.part = "tongue"
                w.plate(p, UP + 0.12 * j * np.array([1.0, 0, 0]), [0, 0, 1], (54 * (1 - 0.35 * t), 14, 66), GUM if (i + j) % 4 else W.BLUE)


def build(w):
    start = teeth(w)
    door(w, start)
    gum(w)
    tongue(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thread", "knob", "loose", "new", "milk", "door", "gum", "tongue")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 280, -1165], [0, 0, 0], 114),
    "loose": eye([160, 100, -1175], [0, -80, -640], 84),
    "door": eye([-160, 420, -1120], [-460, 380, -300], 92),
    "above": eye([240, 1060, -420], [0, -60, 0], 106),
}
PARTS = {"nucleus": "Besideher", "membrane": "Drizzle", "cytoplasm": ("Snowflake", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
