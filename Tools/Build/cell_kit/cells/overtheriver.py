"""They all go over the river to work, and at night they all come home, and one day fewer of them will.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "overtheriver"
SEED = 2762
NAME = "They Go Over in the Day and They Come Home at Night"
DESCRIPTION = "There are a great many small people who live in a tall thin house with a lot of floors. In the morning they put on their hats and go over the river by the holes in the wall. They cannot bring their luggage. That has to go round the other way, by the wire, and while it is going round the wire it lights up your telephone. In the evening you plug it in, and they are all pushed back across, and up the stairs, and to bed. They have done it seven hundred times. Now and then somebody stays over there, or sits down on the bridge. That is why it does not last till teatime any more."
SUBJECT = "Inside a lithium battery, ions crossing through a separator between sheets of graphite and sheets of oxide."
ORIGIN = {
    "maker": "three people who got a prize for it, one of them at ninety-seven",
    "today": "it says that there is fourteen per cent",
    "needs": "plugging in",
}
HOME, WORK, PEOPLE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])


def floors(w):
    """On the left a tall thin house, all floors, each of them a net of sixes. On the right the works, in bricks."""
    e = 62.0
    for m in range(5):
        x = -500.0 - 112 * m
        for i in range(-12, 13):
            for j in range(-10, 11):
                for s in range(3):
                    c = np.array([x, e * 1.5 * j, e * math.sqrt(3) * (i + 0.5 * (j % 2))])
                    g = math.radians(60 * s + 30)
                    d = np.array([0, math.sin(g), math.cos(g)])
                    t = np.array([0, math.cos(g), -math.sin(g)])
                    p = c + d * e * 0.866 * 1.0 + 0 * t
                    if fits(p, 470, 1130):
                        w.part = "net"
                        w.plate(p, X, t, (15, 13, e - 9), HOME if m % 2 == 0 or (i + j) % 4 else W.BLUE)
    for m in range(5):
        x = 500.0 + 112 * m
        for i in range(-11, 12):
            for j in range(-13, 14):
                p = np.array([x, 82.0 * j, 88.0 * (i + 0.5 * (j % 2))])
                if fits(p, 470, 1130) and p[2] > -800 and (i + 2 * j + m) % 3:
                    w.part = "works"
                    w.plate(p, X, [0, 0, 1], (62, 9, 68), WORK if (i * 3 + j + m) % 6 else W.BLUE)


def river(w):
    """The wall down the middle, and it is full of holes."""
    for m in range(16):
        r = 470 + 41.0 * m
        n = int(math.tau * r / 66)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([0, math.sin(g), math.cos(g)])
            if (i * 5 + m * 3) % 7 < 2 or o[2] * r < -590:
                continue
            w.part = "bank"
            w.plate(o * r, X, o, (math.tau * r / n - 8, 13, 35), W.BLUE)


def person(w, p, k, face):
    """One of them, in a hat."""
    for q in W.fibonacci(22):
        w.part = "person"
        w.plate(p + q * 36, q, W.tangent_pair(q)[0], (24, 12, 24), PEOPLE)
    for i in range(9):
        g = math.tau * i / 9
        o = np.array([math.cos(g), 0, math.sin(g)])
        w.part = "hat"
        w.plate(p + UP * 40 + o * 36, UP, o, (24, 9, 25), W.BLUE)
        w.plate(p + UP * 59 + o * 21, o, UP, (13, 9, 27), W.BLUE)
    w.part = "hat"
    w.plate(p + UP * 76, UP, X, (34, 10, 34), W.BLUE)
    for e in (-1, 1):
        w.part = "hat"
        w.plate(p + np.array([12.0 * e, 7, 37 * face]), [0, 0, face], UP, (8, 11, 13), HOME)


def people(w):
    rng = np.random.default_rng(19)
    put = []
    for k in range(9000):
        if len(put) > 118:
            break
        busy = len(put) < 62
        g = rng.uniform(0, math.tau)
        r = rng.uniform(515, 1000)
        x = rng.normal(0, 190) if busy else rng.choice([-1, 1]) * (556 + 112 * rng.integers(0, 4))
        if not busy:
            r = rng.uniform(0, 800)
        p = np.array([x, r * math.sin(g), r * math.cos(g)])
        if not fits(p, 500, 1060) or (p[2] < -560 and p[1] > 40 and abs(x) < 300) or (busy and abs(x) > 430) or any(np.linalg.norm(p - q) < 122 for q in put):
            continue
        put.append(p)
        person(w, p, k, -1 if p[2] < 200 else 1)
        if busy:
            for i in range(3):
                q = p - X * (62 + 34 * i)
                if fits(q, 470, 1150):
                    w.part = "hurry"
                    w.plate(q, UP, X, (13 - 3 * i, 9, 27), PEOPLE)


def wire(w):
    """And the luggage has to go round by the wire, over the top, and it lights the lamp."""
    for i in range(74):
        g = math.pi * (0.13 + 0.74 * i / 73)
        p = np.array([math.cos(g) * 1090, math.sin(g) * 1090, 0])
        t = np.array([-math.sin(g), math.cos(g), 0])
        o = W.unit(p)
        if 33 < i < 40:
            continue
        for a in (o, -o, np.array([0, 0, 1.0]), np.array([0, 0, -1.0])):
            w.part = "wire"
            w.plate(p + a * 17, a, t, (29, 10, 36), W.BLUE if i % 4 else WORK)
        if i % 6 == 2:
            for e in (-1, 1):
                w.part = "bag"
                w.plate(p - o * 58 + np.array([0, 0, 13.0 * e]), [0, 0, e], t, (42, 11, 56), HOME)
            w.part = "bag"
            w.plate(p - o * 31, o, t, (15, 9, 26), W.BLUE)
    c = np.array([0.0, 1010.0, 0])
    for q in W.fibonacci(46):
        w.part = "lamp"
        w.plate(c + q * 78, q, W.tangent_pair(q)[0], (34, 12, 34), PEOPLE if q[1] < 0.6 else W.BLUE)


def build(w):
    people(w)
    wire(w)
    river(w)
    floors(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hat", "person", "bag", "lamp", "hurry", "wire", "bank", "net", "works")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 420, -1090], [0, -20, 0], 114),
    "river": eye([-240, 260, -1000], [60, -60, -400], 96),
    "home": eye([-1050, 260, -460], [-200, 0, 0], 106),
    "wire": eye([420, 640, -960], [0, 760, 0], 96),
}
PARTS = {"nucleus": "Suds", "membrane": "Contours", "cytoplasm": ("Snowflake", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
