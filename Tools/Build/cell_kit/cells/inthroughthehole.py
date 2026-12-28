"""Everything that anybody has ever seen came in through a hole this big.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "inthroughthehole"
SEED = 2704
NAME = "You Have Never Seen Anything the Right Way Up"
DESCRIPTION = "The light comes in at the front through a hole that somebody opens and shuts, and through a glass that somebody squeezes, and lands on the back of the dark upside down. There is a house and a tree and a person waving, all standing on their heads. Where the wire goes out there is a place with nothing in it at all, and you have never noticed, because somebody colours it in. By the time it has got to where you are it is the right way up and a tenth of a second old. You are told that this is now."
SUBJECT = "The inside of an eye, pupil, iris, lens and retina, with the picture upside down on the back, a camera obscura."
ORIGIN = {
    "maker": "a hole, a glass, and the back of the dark",
    "today": "a house and a tree and somebody waving, all standing on their heads",
    "needs": "somebody to put it the right way up and not mention it",
}
WALL, IRIS, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
BACK = 1040.0


def ball_of_it(w):
    """The round wall of the eye, open at the front where you are looking in, and over the top."""
    for j in range(-13, 14):
        lat = 0.114 * j
        r = BACK * math.cos(lat)
        n = max(6, int(math.tau * r / 88))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            d = np.array([math.cos(f) * math.cos(lat), math.sin(lat), math.sin(f) * math.cos(lat)])
            if d[2] < -0.18 or (d[2] < 0.30 and abs(d[0]) < 0.72 and d[1] > 0.45):
                continue
            w.part = "wall"
            w.plate(d * BACK, -d, np.cross(UP, d) + 0.001, (92, 5.5, math.tau * r / n * 0.86), W.BLUE if (i * 3 + j) % 17 == 0 else WALL)
    rng = np.random.default_rng(5)
    hole = W.unit([-0.42, -0.02, 0.90])                                      # where the wire goes out, and there is nothing to see with
    for k in range(13):                                                      # and the little red rivers that all come out of it
        p, q = W.tangent_pair(hole)
        f = math.tau * k / 13
        d = hole + (p * math.cos(f) + q * math.sin(f)) * 0.10
        pts = []
        turn = f
        for _ in range(26):
            d = W.unit(d + (p * math.cos(turn) + q * math.sin(turn)) * 0.052)
            turn += rng.normal(0, 0.16)
            if d[2] > -0.15:
                pts.append(d * (BACK - 24))
        if len(pts) > 3:
            w.part = "rivers"
            w.rod(pts, 13, 11, 44, IRIS)
    p, q = W.tangent_pair(hole)
    for r in (62, 96):
        n = int(math.tau * r / 34)
        for i in range(n):
            f = math.tau * i / n
            o = p * math.cos(f) + q * math.sin(f)
            w.part = "nothing here"
            w.plate(W.unit(hole * BACK + o * r) * (BACK - 34), hole, np.cross(hole, o), (24, 15, 28), IRIS if r > 70 else W.BLUE)


def front(w):
    """The hole, which somebody opens and shuts, and the glass, which somebody squeezes."""
    z = -560.0
    for m in range(7):                                                       # the coloured part, in rays
        r = 330 + 47 * m
        n = 60
        for i in range(n):
            f = math.tau * i / n + 0.02 * m
            c = np.array([math.cos(f) * r, math.sin(f) * r, z + 26 * m * 0.9])
            if fits(c) and (i * 5 + m * 3) % 11:
                w.part = "iris"
                w.plate(c, [0, 0, -1], [math.cos(f), math.sin(f), 0], (math.tau * r / n * (0.62 if i % 2 else 0.80), 10, 41), IRIS if (i + m) % 6 else W.BLUE)
    for i in range(46):                                                      # the threads that pull the glass thin
        f = math.tau * i / 46
        a = np.array([math.cos(f) * 470, math.sin(f) * 470, -130.0])
        b = np.array([math.cos(f) * 690, math.sin(f) * 690, -270.0])
        w.part = "threads"
        w.rod([x for x in (a, (a + b) / 2, b) if fits(x)], 9, 9, 50, LIGHT)
    for s in (-1, 1):                                                        # the lids, with lashes on
        for m in range(3):
            for i in range(26):
                f = math.pi * (i + 0.5) / 26
                r = 700 + 52 * m
                c = np.array([math.cos(f) * r * 1.12, s * math.sin(f) * r * 0.92, -440.0 + 62 * m])
                if fits(c, far=1120):
                    w.part = "lid"
                    w.plate(c, W.unit([math.cos(f) * 0.6, s * math.sin(f) * 0.6, -0.8]), [-math.sin(f), s * math.cos(f), 0], (56, 11, 78), IRIS)
        for i in range(25):
            f = math.pi * (i + 0.5) / 25
            a = np.array([math.cos(f) * 740, s * math.sin(f) * 610, -500.0])
            d = W.unit([math.cos(f) * 0.7, s * (0.6 * math.sin(f) + 0.2), -0.75])
            pts = [a + d * t + UP * s * t * t / 900 for t in np.linspace(20, 230, 9)]
            w.part = "lash"
            w.rod([x for x in pts if fits(x, far=1130)], 13, 12, 40, IRIS)


def seen(w):
    """What there is to be seen, thrown on the back of the dark upside down: a house, a tree, and somebody waving."""
    def put(x, y, wide, tall, dom=LIGHT, lean=0.0, part="picture"):
        """In the picture's own terms, x across and y up; it lands turned right over."""
        a, b = -x / 470.0, 0.60 - y / 470.0
        d = W.unit([math.sin(a) * math.cos(b), math.sin(b) - 0.02, math.cos(a) * math.cos(b)])
        c = d * (BACK - 47)
        u = W.unit(-UP + d * d[1])
        r = np.cross(u, d)
        w.part = part
        w.plate(c, -d, u * math.cos(lean) + r * math.sin(lean), (wide * 1.32, 20, tall * 1.32), dom)
    for i in range(5):                                                       # the house
        for j in range(4):
            if not (i == 2 and j < 2) and not (i in (1, 3) and j == 2):
                put(-150 + 54 * i, -150 + 54 * j, 47, 47)
    for i in range(4):
        for s in (-1, 1):
            put(-42 + s * (150 - 48 * i), 70 + 40 * i, 24, 58, LIGHT, s * 0.86)
    for j in range(3):
        put(66, 128 + 38 * j, 28, 32, W.BLUE)
    for j in range(5):                                                       # the tree
        put(250, -170 + 44 * j, 30, 38)
    for i in range(24):
        f = i * W.GOLDEN
        r = 112 * math.sqrt((i + 0.5) / 24)
        put(250 + r * math.cos(f), 130 + r * math.sin(f), 38, 38, LIGHT, f)
    for j in range(3):                                                       # and somebody
        put(-330, -66 + 40 * j, 52 - 6 * j, 34)
    put(-330, 76, 44, 44, W.BLUE)
    for s in (-1, 1):
        put(-330 + 17 * s, -146, 20, 100)
    put(-282, 58, 17, 90, LIGHT, -0.5)
    put(-378, 6, 17, 84, LIGHT, 0.45)
    for i in range(-9, 10):                                                  # what they are standing on
        put(50 * i, -206 + 8 * math.sin(i), 43, 16)
    for k, (x, y) in enumerate(((-420, 260), (-200, 330), (60, 350))):       # clouds
        for i in range(4):
            put(x + 42 * i, y + 13 * math.sin(2 * i + k), 36, 26, W.BLUE)


def rays(w):
    """The light: in from everywhere outside, all through the one place, and out the other side the wrong way up."""
    for k in range(10):
        f = math.tau * (k + 0.5) / 10
        o = np.array([math.cos(f), math.sin(f) * 0.8, 0]) * 0.42
        d = W.unit(o + np.array([0, 0, 1.0]))
        for s in (-1, 1):
            pts = [d * s * t for t in np.arange(472, 985 if s > 0 else 1100, 24.0)]
            w.part = "light"
            w.rod([x for x in pts if fits(x)], 12, 11, 47, LIGHT, fill=0.62)


def build(w):
    seen(w)
    front(w)
    rays(w)
    ball_of_it(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "picture", "nothing here", "iris", "light", "lash", "threads", "rivers", "lid", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-200, 560, 60], [40, 560, 800], 110),
    "other way": eye([420, 520, -60], [-160, 480, 800], 108),
    "in front": eye([0, 0, -1160], [0, 0, 0], 112),
    "side": eye([1010, 220, -480], [0, 0, 60], 110),
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Prisonbreak", "cytoplasm": ("Dust", "streams"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lemur", "Mass", 3), ("Cuttlefish", "Space", 3), ("Chameleon", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
