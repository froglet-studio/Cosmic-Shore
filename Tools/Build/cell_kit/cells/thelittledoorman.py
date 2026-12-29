"""There is a small man at a small door between two rooms, and one of them is getting warmer.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thelittledoorman"
SEED = 2748
NAME = "He Only Has to Open It for the Fast Ones"
DESCRIPTION = "Here are two rooms, and it is the same in both of them. There is a door in the wall, and somebody very small has got hold of the handle. When a fast one comes from the left he lets it through. When a slow one comes from the right he lets it through. That is all he does. After a while one room is hot and the other is cold, and nobody has done any work, and you could run a train off it for nothing. That cannot be right. It took a hundred years to see what was wrong with it. He has to remember who he has seen, and sooner or later he has to forget."
SUBJECT = "Maxwell's demon, a small being at a door between two boxes of gas sorting fast molecules from slow ones."
ORIGIN = {
    "maker": "a man in Scotland, in a letter to a friend",
    "today": "he has been on since 1867 and he has not had a tea break",
    "needs": "somewhere to write it all down",
}
WALL, SLOW, FAST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])
DOOR = np.array([0.0, -30.0, -735.0])


def wall(w):
    """The wall between the two rooms, in bricks, with a gap in it for the door."""
    for j in range(-15, 16):
        for i in range(-11, 12):
            z = 98.0 * (i + 0.5 * (j % 2))
            y = 68.0 * j
            r = math.hypot(y, z)
            if not 478 < r < 950:
                continue
            if abs(z - DOOR[2]) < 128 and -190 < y < 205:
                continue
            w.part = "brick"
            for e in (-1, 1):
                w.plate([19 * e, y, z], X, [0, 0, 1], (62, 7.3, 91), WALL if (i * 5 + j * 3) % 8 else W.BLUE)


def door(w):
    """The door, standing open, its frame, and the one who has hold of the handle."""
    for e in (-1, 1):
        for k in range(7):
            w.part = "frame"
            w.plate([0, -168 + 58 * k, DOOR[2] + 112 * e], [0, 0, 1], UP, (92, 22, 54), W.BLUE)
    for k in range(4):
        w.part = "frame"
        w.plate([0, 226, DOOR[2] - 84 + 56 * k], UP, [0, 0, 1], (92, 22, 52), W.BLUE)
    hinge = np.array([-52.0, 0, DOOR[2] + 100])
    u = W.unit([-0.86, 0, -0.5])
    n = np.cross(UP, u)
    for a in range(4):
        for b in range(6):
            w.part = "door"
            w.plate(hinge + u * (24 + 47 * a) + UP * (-160 + 63 * b), n, UP, (43, 18, 59), FAST if (a in (1, 2) and b in (1, 4)) else SLOW)
    m = np.array([70.0, -196.0, DOOR[2] - 235])                              # and him
    f = W.unit([-0.35, 0, -1.0])
    s = np.cross(UP, f)
    for e in (-1, 1):
        w.part = "man"
        T.limb(w, [m + s * 22 * e, m + s * 20 * e + UP * 74], 15, SLOW, 24)
        w.part = "man"
        w.plate(m + s * 22 * e + f * 16 - UP * 6, UP, f, (27, 13, 46), W.BLUE)
    w.part = "man"
    T.limb(w, [m + UP * 78, m + UP * 172], 38, WALL, 23)
    for k in range(3):
        w.part = "button"
        w.plate(m + UP * (92 + 30 * k) + f * 45, f, UP, (12, 9, 12), FAST)
    w.part = "man"
    T.ball(w, m + UP * 222, 37, UP, lambda o: W.BLUE, 19, 11)
    for e in (-1, 1):
        w.part = "face"
        w.plate(m + UP * 229 + f * 41 + s * 14 * e, f, UP, (9, 8, 13), SLOW)
    w.part = "face"
    w.plate(m + UP * 213 + f * 45, f, s, (9, 9, 34), FAST)
    for k in range(8):
        g = math.tau * k / 8
        o = s * math.cos(g) + f * math.sin(g)
        w.part = "cap"
        w.plate(m + UP * 262 + o * 29, o, UP, (22, 11, 32), WALL)
    w.part = "cap"
    w.plate(m + UP * 280, UP, f, (50, 12, 50), WALL)
    w.part = "cap"
    w.plate(m + UP * 249 + f * 46, UP, s, (24, 9, 52), WALL)
    hand = hinge + u * 176 + UP * 4
    w.part = "man"
    T.limb(w, [m + UP * 160 - s * 40, m + UP * 140 - s * 92 + f * 14, hand], 13, WALL, 23)
    w.part = "man"
    T.limb(w, [m + UP * 160 + s * 40, m + UP * 130 + s * 84, m + UP * 190 + s * 128 + f * 20], 13, WALL, 23)
    for a in range(2):                                                       # his list, which is getting long
        for b in range(9):
            w.part = "list"
            w.plate(m + s * (128 + 40 * a) + f * 32 + UP * (212 - 42 * b), f, UP, (37, 7, 38), W.BLUE if (a + b) % 3 else FAST)


def ball_(w, p, r, dom, part, n):
    for q in W.fibonacci(n):
        w.part = part
        w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 12, r * 3.0 / math.sqrt(n)), dom)


def people(w):
    """On this side the fast ones, with the wind behind them. On that side the slow ones, sitting close."""
    rng = np.random.default_rng(12)
    for side, want, gap in ((-1, 74, 205), (1, 150, 132)):
        put = []
        for _ in range(9000):
            p = W.unit(rng.normal(size=3)) * rng.uniform(510, 1020)
            if p[0] * side < 112 or any(np.linalg.norm(p - q) < gap for q in put):
                continue
            if np.linalg.norm(p - DOOR) < 330:
                continue
            put.append(p)
            if len(put) == want:
                break
        for k, p in enumerate(put):
            if side > 0:
                ball_(w, p, 41, SLOW, "slow", 20)
                w.part = "slow"
                w.plate(p + UP * 50, UP, X, (22, 10, 22), W.BLUE)
            else:
                go_ = W.unit(rng.normal(size=3))
                t = W.tangent_pair(go_)
                ball_(w, p, 27, FAST, "fast", 14)
                for a in range(3):
                    g = math.tau * a / 3
                    o = t[0] * math.cos(g) + t[1] * math.sin(g)
                    for b in range(4):
                        q = p + o * 22 - go_ * (52 + 42 * b)
                        if q[0] < -70 and fits(q, 462, 1140):
                            w.part = "wind"
                            w.plate(q, o, go_, (15 - 2.5 * b, 8, 36), FAST if b < 2 else W.BLUE)


def build(w):
    door(w)
    people(w)
    wall(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "button", "cap", "list", "man", "door", "frame", "fast", "slow", "wind", "brick")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([560, 260, -1060], [-40, 0, 0], 110),
    "man": eye([420, 60, -1190], [30, -60, -820], 78),
    "fast": eye([-1000, 300, -480], [0, 0, 0], 104),
    "slow": eye([1000, -250, -480], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Crazing", "cytoplasm": ("Snowflake", "layers"), "sky": "Askmein"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
