"""He had dreamed how to do it, and he could not read his writing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "couldnotreadhiswriting"
SEED = 2878
NAME = "He Got Up and Wrote It Down, and Then He Could Not Read It"
DESCRIPTION = "He woke up in the night, and he knew. He had been wondering about it for seventeen years. So he wrote it down on a bit of paper, and he went back to sleep, very pleased. And in the morning it was only a scribble. He looked at it all day. He held it up to the light. He said that it was the longest day of his life. And the next night, at three o'clock, he had the same dream again. He did not write it down that time. He got up, and he went and did it, in his slippers. He had two hearts, they were frogs' hearts, going bump bump in two little jars, all by themselves. And one of them had got its nerve on. So he gave that a tickle, and it went slowly. And then he took a drop of the water out of that jar, only the water, and he put it in with the other one. And that one went slowly too. Nobody had tickled it. So it had been told. It was in the water. That is how they do it, all of them, it is not all sparks. They pass one another notes. He got a prize for it. And you are doing it now, in your head, reading this."
SUBJECT = "Otto Loewi 1921, two frog hearts experiment, vagus nerve, Vagusstoff acetylcholine, chemical neurotransmission, discovery in a dream, Nobel Prize"
ORIGIN = {
    "maker": "a dream, at three o'clock in the morning",
    "today": "he has just moved a drop from one jar to the other",
    "needs": "not to go back to sleep",
}
FIRST_, SECOND, NOTE = W.TEAMS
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


def heart(w, c, r, dom, part, beat=1.0):
    """A frog's heart: two little rooms on top and one big one, and a pipe that forks."""
    for i, q in enumerate(W.fibonacci(150)):
        x, y, z = q
        rr = r * beat * (0.86 + 0.14 * y - 0.20 * max(0, -y) ** 2 * (1 - 0.2 * abs(x)) + 0.20 * abs(x) * max(0, y) - 0.16 * math.exp(-(x / 0.16) ** 2) * max(0, y))
        p = c + np.array([x * rr * 0.92, y * rr * 1.18, z * rr * 0.80])
        s = rr * math.sqrt(4 * math.pi / 150) * 0.92
        if fits(p, 425, 1172):
            w.part = part
            groove = abs(x * 0.8 + y * 0.45 + 0.05) < 0.10
            w.plate(p, q, W.tangent_pair(q)[0], (s, 14, s), W.BLUE if groove or i % 4 == 0 else dom)
    for e in (-1, 1):
        for m in range(5):
            for i in range(8):
                g = math.tau * i / 8
                d = W.unit(np.array([0.5 * e * (m / 3), 1.0, 0]))
                a, b = W.tangent_pair(d)
                o = a * math.cos(g) + b * math.sin(g)
                p = c + np.array([e * (18 + 9 * m * m * 0.7) * r / 130, r * (0.94 + 0.17 * m), 0]) + o * r * 0.15
                if fits(p, 425, 1172):
                    w.part = part
                    w.plate(p, o, d, (r * 0.11, 10, r * 0.155), dom if m % 2 else W.BLUE)


def jar(w, c, r, tall, dom):
    """Only the ribs of it, and the rims, and the water."""
    for y, rr in ((0, r), (tall, r), (tall + 26, r * 1.08)):
        k = round(math.tau * rr / 42)
        for i in range(k):
            g = math.tau * i / k
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(c + o * rr + UP * y, 425, 1172):
                w.part = "jar"
                w.plate(c + o * rr + UP * y, o, np.cross(UP, o), (22, 15, math.tau * rr / k * 0.92), dom)
    for i in range(16):
        g = math.tau * (i + 0.5) / 16
        o = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(int(tall / 46)):
            p = c + o * r + UP * (25 + 46 * m)
            if fits(p, 425, 1172):
                w.part = "glass"
                w.plate(p, o, UP, (15, 9, 41), W.BLUE)
    n = 110
    for i in range(n):
        g = i * W.GOLDEN
        q = (r - 24) * math.sqrt((i + 0.5) / n)
        p = c + np.array([q * math.cos(g), tall * 0.90 + 5 * math.sin(q / 15), q * math.sin(g)])
        if q > r * 0.62 and fits(p, 425, 1172):
            w.part = "water"
            w.plate(p, UP, [math.sin(g), 0, -math.cos(g)], (17, 9, 38), W.BLUE if i % 3 else dom)


def build(w):
    a, b = np.array([-650.0, 60.0, -200.0]), np.array([650.0, -430.0, -200.0])
    jar(w, a, 215, 470, FIRST_)
    jar(w, b, 215, 470, SECOND)
    heart(w, a + UP * 200, 150, FIRST_, "heart", 1.0)
    heart(w, b + UP * 200, 150, SECOND, "other heart", 0.92)
    top = a + UP * 370                                                       # that one has still got its nerve on, and he is tickling it
    for m in range(26):
        t = m / 25
        p = top + np.array([-20 + 330 * t, 80 + 340 * t - 120 * t * t, -30 + 90 * math.sin(3 * t)])
        d = np.array([330.0, 340 - 240 * t, 270 * math.cos(3 * t)])
        if fits(p, 425, 1165):
            w.part = "nerve"
            w.plate(p, Z, d, (17, 17, 17), NOTE if m % 4 else W.BLUE)
    c = top + np.array([330.0, 310.0, 0])
    for e in (-1, 1):
        for m in range(9):
            w.part = "spark"
            p = c + np.array([20 * e * (1 + 0.5 * m), 34 + 23 * m, 0])
            if fits(p, 425, 1165):
                w.plate(p, Z, [0.45 * e, 1, 0], (13, 13, 24), FIRST_ if m > 2 else W.BLUE)
    s = a + np.array([190.0, -30.0, -120.0])                                 # and here goes the drop. It has been told
    e0 = b + np.array([-60.0, 560.0, 0.0])
    for i in range(12):
        t = (i + 0.5) / 12
        p = s * (1 - t) + e0 * t + np.array([0, 120 * math.sin(math.pi * t), -430 * math.sin(math.pi * t)])
        r = 27 + 14 * math.sin(math.pi * t)
        for q in W.fibonacci(18):
            y = q[1]
            k = 1.0 - 0.45 * max(0, y)
            pt = p + np.array([q[0] * r * k, y * r * (1.5 if y > 0 else 1.0), q[2] * r * k])
            if fits(pt, 425, 1170):
                w.part = "drop"
                w.plate(pt, q, W.tangent_pair(q)[0], (r * 0.68, 11, r * 0.68), NOTE)
    page = np.array([0.0, -720.0, -400.0])                                   # what he wrote down. You try
    n = W.unit(np.array([0.10, 0.86, -0.50]))
    x1 = W.unit(np.cross(n, Z))
    x1 = x1 if x1[0] > 0 else -x1
    y1 = np.cross(x1, n)
    y1 = y1 if y1[1] > 0 else -y1
    for x in range(-6, 7):
        for y in range(-4, 5):
            p = page + x1 * 60 * x + y1 * 60 * y
            if fits(p, 425, 1168):
                w.part = "page"
                w.plate(p, n, x1, (57, 11, 57), W.BLUE)
    last = None
    for i in range(420):
        t = i / 419 * 5
        row = int(min(4, t))
        u = (t - row) * 2 - 1
        g = 0.9 * i + 2.1 * math.sin(i * 0.31)
        p = page + n * 20 + x1 * (330 * u + 17 * math.sin(g)) + y1 * (190 - 95 * row + 27 * math.sin(g * 0.63 + row) - 40 * max(0, u) * (row % 2))
        if last is not None and row == last[1]:
            d = p - last[0]
            L = np.linalg.norm(d)
            if 9 < L < 90 and i % 2:
                w.part = "scribble"
                w.plate((p + last[0]) / 2, n, d, (9, 9, L * 0.8), NOTE)
        last = (p, row)
    c = np.array([-520.0, -770.0, -520.0])                                   # he went in his slippers
    man(w, c, UP, np.array([0.75, 0, -0.35]), SECOND, 1.75, ((0.7, 1.1), (0.7, 0.5)), part="man")
    for m in range(5):                                                       # and his nightcap
        g = 0.42 * m
        w.part = "cap"
        w.plate(c + UP * (372 + 27 * m - 5 * m * m) + np.array([-13.0 * m * m * 0.7, 0, 0]), Z, [-0.35 * m, 1, 0], (62 - 12 * m, 46 - 8 * m, 30), FIRST_ if m % 2 == 0 else W.BLUE)
    for i in range(11):                                                      # and all of these are asleep. It is three o'clock in the morning
        g = 1.55 + (math.tau - 3.1) * (i + 0.5) / 11
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.cross(UP, o)
        c = o * 860 + UP * (-560 + 24 * (i % 2))
        for x in range(4):
            for y in range(3):
                p = c + o * (56 * (x - 1.5)) + t * 42 * (y - 1)
                hump = 26 * (x < 3) * (1 - abs(y - 1) * 0.5)
                if fits(p, 440, 1165):
                    w.part = "bed"
                    w.plate(p + UP * hump, UP + t * 0.45 * (y - 1), o, (39, 14, 52), (FIRST_, SECOND, NOTE)[i % 3] if x < 3 and (x + y) % 2 else W.BLUE)
        for q in W.fibonacci(12):
            w.part = "bed"
            w.plate(c + o * 108 + UP * 44 + q * 24, q, W.tangent_pair(q)[0], (21, 10, 21), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "drop", "nerve", "spark", "heart", "other heart", "cap", "man", "jar", "scribble", "water", "glass", "page", "bed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -60, 0], 120),
    "first": eye([-560, 420, -1000], [-520, 250, -200], 84),
    "note": eye([60, -330, -1100], [0, -700, -400], 88),
    "beds": eye([200, 260, 1120], [0, -360, 200], 108),
}
PARTS = {"nucleus": "Countingsheep", "membrane": "Thebottomline", "cytoplasm": ("Tadpole", "even"), "sky": "Windowopen"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
