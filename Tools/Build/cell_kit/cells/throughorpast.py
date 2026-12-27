"""It is a jersey, really, and it went to the moon.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "throughorpast"
SEED = 2798
NAME = "She Went Through It or She Went Past It"
DESCRIPTION = "It is a lot of very small rings, and a wire. If the wire goes through the ring then that is a one. If it goes past then it is a nought. That is all there is to it, and there are thousands and thousands of them. They got women from the watch factory and the cloth mill to do it, because they were the only people who could, and they sat across from each other and passed the needle through. It took eight weeks to knit one. If you went past when you ought to have gone through, then it would think the wrong thing, for ever, a long way from home. Nothing can make it forget. You can drop it, and you can hit it with lightning, and somebody did, twelve and a half miles after they left, and all the lights went out. When they came on again it still knew the way to the moon."
SUBJECT = "Core rope memory, magnetic core memory, tiny ferrite rings threaded on wires, woven by hand for the Apollo guidance computer, binary ones and noughts."
ORIGIN = {
    "maker": "two women who used to make watches, and a needle",
    "today": "row four hundred and six",
    "needs": "eight weeks, and nobody talking to them while they count",
}
HAND, WIRE, ONE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
ROWS, COLS = 13, 21
MOON = (".....................",                 # what it says, if you stand far enough off
        "..####...........#...",
        ".####...........###..",
        "####............###..",
        "###.............###..",
        "###.............#.#..",
        "###.............###..",
        "###.............###..",
        "####.......#...#####.",
        ".#####..##.....#####.",
        "..######.......##.##.",
        "....###..........#...",
        ".................#...")


def sheet(i, j):
    """Where row i and column j are: a wide curved cloth, round the back and the sides."""
    g = math.pi / 2 + (j - (COLS - 1) / 2) * 0.205
    y = 74.0 * ((ROWS - 1) / 2 - i)
    r = 800.0
    o = np.array([math.cos(g), 0, math.sin(g)])
    return o * r + UP * y, o, np.array([-math.sin(g), 0, math.cos(g)])


def cloth(w):
    for i in range(ROWS):
        for j in range(COLS):
            p, o, s = sheet(i, j)
            one = MOON[i][COLS - 1 - j] == "#"
            turn = 1 if (i + j) % 2 else -1
            axis = W.unit(s + turn * UP)
            u, v = o, np.cross(axis, o)
            for k in range(9):
                g = math.tau * k / 9
                d = u * math.cos(g) + v * math.sin(g)
                w.part = "one" if one else "nought"
                w.plate(p + d * 41, d, axis, (28, 13, 25), ONE if one else W.BLUE)
    for i in range(ROWS):                                                    # a wire for every row, and it goes behind the noughts
        last = None
        for k in range((COLS - 1) * 3 + 1):
            j = k / 3
            p, o, s = sheet(i, j)
            near = MOON[i][COLS - 1 - int(round(j))] == "#"
            p = p + o * (0 if near else 76) - UP * 0
            if last is not None:
                w.part = "wire"
                w.plate((p + last) / 2, o, p - last, (13, 13, np.linalg.norm(p - last)), WIRE)
            last = p
    for j in range(COLS):                                                    # and one for every column
        last = None
        for k in range((ROWS - 1) * 2 + 1):
            p, o, s = sheet(k / 2, j)
            p = p - o * 60
            if last is not None and j % 2 == 0:
                w.part = "wire"
                w.plate((p + last) / 2, o, p - last, (8, 8, np.linalg.norm(p - last) - 1), W.BLUE)
            last = p
        for e in (-1, 1):                                                    # the frame, with a pin for each
            p, o, s = sheet(6 + 7.2 * e, j)
            w.part = "frame"
            w.plate(p, UP, s, (118, 22, 158), HAND if j % 2 else W.BLUE)
            w.plate(p + UP * 34 * -e, o, UP, (17, 17, 38), WIRE)
    for j in (-0.8, COLS - 0.2):
        for k in range(15):
            p, o, s = sheet(-0.6 + 0.943 * k, j)
            w.part = "frame"
            w.plate(p, o, UP, (54, 26, 66), HAND)


def hand(w, wrist, palm, aim, side, needle):
    """A hand, holding a needle by the very end."""
    f = W.unit(aim)
    s = W.unit(side - f * (side @ f))
    u = np.cross(f, s)
    w.part = "hand"
    T.limb(w, [wrist, (wrist + palm) / 2 + u * 14, palm], 60, HAND, 32, lambda t: 1 - 0.12 * t)
    for i in range(-2, 3):
        for j in range(3):
            for e in (-1, 1):
                w.plate(palm + s * 33 * i + f * 33 * j + u * 30 * e, u * e, f, (31, 13, 31), HAND)
    tip = palm + f * 250 - u * 34
    for k in range(4):
        root = palm + s * (44 * (k - 1.5)) + f * 92
        end = tip - s * 22 * (1.2 - k) * (1 if k < 2 else -2.3) - f * (0, 0, 34, 74)[k]
        T.limb(w, [root, (root + end) / 2 + u * (52 - 9 * k), end], 21, HAND, 24)
        w.plate(end + u * 25, u, f, (24, 11, 26), W.BLUE)
    T.limb(w, [palm - s * 84 + f * 10, palm - s * 104 + f * 100 - u * 34, tip - u * 26 - s * 26], 24, HAND, 25)
    for k in range(9):
        p = tip + f * (28 * (k - 1))
        w.part = "needle"
        w.plate(p, u, f, (15 - 1.3 * k, 13, 26), needle)
    return tip - f * 30


def build(w):
    a = hand(w, np.array([-1000.0, -420.0, -300.0]), np.array([-700.0, -190.0, -640.0]), np.array([1.0, 0.30, 0.10]), np.array([0.1, -0.5, -0.85]), ONE)
    b = hand(w, np.array([930.0, -500.0, -420.0]), np.array([640.0, -330.0, -700.0]), np.array([-1.0, 0.24, 0.12]), np.array([0.1, 0.5, 0.85]), ONE)
    e, _o, _s = sheet(6, COLS - 1)
    start = [a, a + np.array([-60.0, -160, 90]), np.array([-560.0, -520.0, -420.0]), np.array([0.0, -640.0, -560.0]), np.array([420.0, -600.0, -520.0]), b + np.array([60.0, -170, 60]), b]
    pts = np.array(start)
    dense = []
    for t in np.linspace(0, len(pts) - 1, 60):                               # the thread between them
        i = min(int(t), len(pts) - 2)
        f = t - i
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        dense.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    for p, q in zip(dense, dense[1:]):
        if fits((p + q) / 2, 455, 1165):
            w.part = "thread"
            w.plate((p + q) / 2, W.tangent_pair(W.unit(q - p))[0], q - p, (15, 15, np.linalg.norm(q - p)), WIRE)
    cloth(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "thread", "hand", "one", "wire", "nought", "frame")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1172], [0, 0, 0], 118),
    "hands": eye([-160, -60, -1165], [-40, -240, -620], 96),
    "cloth": eye([-260, 180, -460], [60, 0, 800], 108),
    "behind": eye([520, 420, 960], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Washingline", "membrane": "Allthewayup", "cytoplasm": ("Snowflake", "layers"), "sky": "Snowmen"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
