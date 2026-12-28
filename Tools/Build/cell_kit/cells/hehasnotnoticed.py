"""It is only the lift that is falling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehasnotnoticed"
SEED = 2789
NAME = "He Has Not Noticed Yet"
DESCRIPTION = "There was a man at a desk in the patent office, and he looked out of the window and thought, if somebody fell off that roof then he would not feel his own weight. He said afterwards that it was the happiest thought of his life. It was not so happy for the one on the roof. So here is a lift, and the rope has gone. Inside it nothing has happened. His hat has come up off his head, and so have his keys, and there is an apple just hanging there where he let go of it. If he had no window then he could not tell. He would say that he was out in space, a long way from anything, and he would be right, for about four floors. Somebody has pressed the bell."
SUBJECT = "A falling lift, elevator in free fall, weightlessness, Einstein's equivalence principle, the happiest thought of his life, general relativity."
ORIGIN = {
    "maker": "a rope that had been meaning to go for years",
    "today": "somebody has pressed the bell",
    "needs": "a very long way to go",
}
CAGE, HIM, THINGS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X, Y, Z = 600.0, 600.0, 560.0
DROP = W.unit([0.05, 1.0, 0.03])


def bar(w, a, b, wide, dom, part, step=54):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, round(np.linalg.norm(b - a) / step))
    d = W.unit(b - a)
    for i in range(n):
        p = a + (b - a) * (i + 0.5) / n
        if fits(p, 455, 1160):
            w.part = part
            w.plate(p, W.unit([p[0] * (abs(d[0]) < 0.5), p[1] * (abs(d[1]) < 0.5), p[2] * (abs(d[2]) < 0.5) + 0.01]), d, (wide, 13, np.linalg.norm(b - a) / n - 3), dom)


def cage(w):
    """The lift: brass and iron, with the front of it open."""
    for x in (-X, X):
        for z in (-Z, Z):
            bar(w, [x, -Y, z], [x, Y, z], 46, CAGE, "post")
    for y in (-Y, Y):
        for z in (-Z, Z):
            bar(w, [-X, y, z], [X, y, z], 40, CAGE, "post")
        for x in (-X, X):
            bar(w, [x, y, -Z], [x, y, Z], 40, CAGE, "post")
    for i in range(-5, 6):                                                   # the back and the sides are bars with a scroll in them
        x = 104.0 * i
        bar(w, [x, -Y, Z], [x, Y, Z], 15, W.BLUE, "bar")
        if i % 2 == 0:
            for k in range(30):
                g = math.tau * k / 30 * 1.0
                p = np.array([x + math.sin(g) * 44, 250 + math.cos(g) * 44, Z - 24])
                w.part = "bar"
                w.plate(p, [0, 0, 1], [math.cos(g), -math.sin(g), 0], (9, 9, 9), CAGE)
    for e in (-1, 1):
        for i in range(-4, 5):
            bar(w, [e * X, -Y, 108.0 * i], [e * X, Y, 108.0 * i], 15, W.BLUE, "bar")
        for y in (-230, 230):
            bar(w, [e * X, y, -Z], [e * X, y, Z], 26, CAGE, "bar")
        for k in range(4):                                                   # the folding gate, folded
            for s in (-1, 1):
                for m in range(7):
                    a = np.array([e * (X - 20 - 13 * k), -540 + 154 * m, -Z - 24])
                    bar(w, a - s * np.array([13.0, 74, 0]), a + s * np.array([13.0, 74, 0]) * 1.0, 11, THINGS, "gate", 150)
    for i in range(-5, 6):                                                   # floor and roof
        for j in range(-5, 6):
            p = np.array([108.0 * i, -Y - 30, 100.0 * j])
            w.part = "floor"
            w.plate(p, UP, [0, 0, 1], (103, 15, 95), W.BLUE if (i + j) % 2 else CAGE)
            if max(abs(i), abs(j)) > 1 and (i + j) % 2 == 0:
                w.plate(p + UP * (2 * Y + 60), UP, [0, 0, 1], (103, 13, 95), W.BLUE)
    for k in range(6):                                                       # the buttons, and one is lit
        p = np.array([X - 26, 190 - 62.0 * k, -330])
        w.part = "button"
        w.plate(p, [1, 0, 0], UP, (34, 14, 34), THINGS if k == 3 else W.BLUE)


def rope(w):
    """The rope, which has let go."""
    pts = [np.array([0, Y + 70, 0]), np.array([30, Y + 180, 20]), np.array([-60, Y + 290, -40]), np.array([90, Y + 360, -150]), np.array([260, Y + 330, -230]), np.array([330, Y + 210, -330]), np.array([250, Y + 120, -390])]
    w.part = "rope"
    T.limb(w, [p.astype(float) for p in pts], 24, THINGS, 28)
    for i in range(7):
        g = math.tau * i / 7
        d = W.unit(np.array([math.cos(g) - 0.5, -0.7, math.sin(g) - 0.5]))
        for k in range(3):
            w.part = "rope"
            w.plate(pts[-1] + d * (28 + 25 * k), np.cross(d, UP), d, (8, 8, 23), THINGS)
    for a in (0, 1, 2, 3):                                                   # the wheel on top
        for i in range(12):
            g = math.tau * i / 12
            p = np.array([math.cos(g) * 62, Y + 105 + math.sin(g) * 62 * 0.6, -60 + 34.0 * a])
            w.part = "wheel"
            w.plate(p, [math.cos(g), math.sin(g), 0], [0, 0, 1], (30, 13, 30), CAGE)


def him(w):
    """Him. He was reading the paper, and he still is, only not on the floor."""
    c = np.array([-350.0, 40.0, -560.0])
    u = W.unit([0.42, 0.90, -0.05])
    f = W.unit([0.86, -0.38, -0.32])
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda a, b, d=0.0: c + 1.3 * (f * a + u * b + s * d)
    w.part = "him"
    T.limb(w, [h(0, -70), h(6, 10), h(0, 92)], 80, HIM, 30, lambda t: 1 - 0.1 * t)
    T.limb(w, [h(0, 104), h(4, 130)], 24, W.BLUE, 20)
    for q in W.fibonacci(54):
        w.part = "face"
        w.plate(h(12, 190) + (f * q[0] + u * q[1] + s * q[2]) * 78, f * q[0] + u * q[1] + s * q[2], W.tangent_pair(f * q[0] + u * q[1] + s * q[2])[0], (35, 13, 35), HIM if q[1] > 0.35 or q[0] < -0.45 else W.BLUE)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(h(74, 200, 23 * e), f, u, (20, 13, 27), HIM)
        for k in range(4):                                                   # a good moustache
            w.plate(h(76 - 5 * k, 170 - 5 * abs(k - 1), e * (9 + 17 * k)), f, s * e + u * 0.2, (20, 18, 21), HIM)
        w.part = "him"
        T.limb(w, [h(4, 76, 62 * e), h(50, 10, 104 * e), h(130, 40, 66 * e)], 27, HIM, 25)
        T.limb(w, [h(0, -92, 32 * e), h(58 + 30 * e, -178, 44 * e), h(10 + 50 * e, -282, 50 * e)], 35, HIM, 30)
        w.part = "shoe"
        for k in range(3):
            w.plate(h(14 + 50 * e + 25 * k, -302, 50 * e), u, f, (43, 26, 31), W.BLUE)
    for i in range(-3, 4):                                                   # the paper
        for j in range(-3, 4):
            w.part = "paper"
            w.plate(h(158 + 13 * abs(i), 52 + 33 * j, 38 * i), f + 0.32 * np.sign(i) * s, u, (47, 11, 40), THINGS if j in (-2, 0, 2) and i else W.BLUE)


def things(w):
    """His hat, his keys, an apple, and a case with sandwiches in it."""
    c = np.array([-90.0, 470.0, -350.0])
    u = W.unit([0.5, 0.8, -0.35])
    a, b = W.tangent_pair(u)
    for m in range(5):
        r = 104 if m == 0 else 64
        n = 18 if m == 0 else 13
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "hat"
            w.plate(c + o * r + u * (27 * m), u if m == 0 else o, np.cross(u, o), ((46, 13, 34) if m == 0 else (24, 13, 29)), THINGS if m != 1 else HIM)
    for q in W.fibonacci(18):
        if q[1] > 0.25:
            w.part = "hat"
            w.plate(c + u * 100 + (a * q[0] + u * q[1] * 0.45 + b * q[2]) * 62, u, a, (27, 12, 27), THINGS)
    c = np.array([300.0, 170.0, -500.0])                                     # the apple
    for q in W.fibonacci(64):
        k = 1 - 0.22 * max(0, q[1]) ** 3
        w.part = "apple"
        w.plate(c + q * 92 * np.array([1.06, 0.92 * k, 1.06]), q, W.tangent_pair(q)[0], (36, 13, 36), THINGS if q[0] - q[1] * 0.4 > -0.45 else W.BLUE)
    w.plate(c + UP * 106, [1, 0, 0], UP + np.array([0.3, 0, 0]), (10, 10, 40), CAGE)
    w.plate(c + UP * 118 + np.array([34.0, 8, 0]), [0.4, 1, 0], [1, 0.2, 0], (26, 9, 46), CAGE)
    c = np.array([420.0, -210.0, -430.0])                                    # the keys
    for i in range(14):
        g = math.tau * i / 14
        w.part = "keys"
        w.plate(c + np.array([math.cos(g), math.sin(g), 0]) * 44, [math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], (11, 11, 18), THINGS)
    for g in (-0.3, 0.7, 1.9):
        d = np.array([math.cos(g), math.sin(g), -0.2])
        s = np.array([-d[1], d[0], 0])
        for k in range(5):
            w.part = "keys"
            w.plate(c + d * (62 + 25 * k), [0, 0, 1], d, (13 if k else 44, 10, 23), THINGS)
        for k in (3, 4):
            w.plate(c + d * (62 + 25 * k) + s * 19, [0, 0, 1], s, (11, 10, 22), THINGS)
    c = np.array([70.0, -470.0, -330.0])                                     # the case, open, with a sandwich on its way out
    n = W.unit([0.25, 0.9, -0.4])
    a = W.unit(np.cross(n, [0, 0, 1.0]))
    b = np.cross(n, a)
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.part = "case"
            w.plate(c + a * 44 * i + b * 44 * j, n, a, (41, 13, 41), HIM)
            if abs(i) == 3 or abs(j) == 2:
                w.plate(c + a * 44 * i + b * 44 * j + n * 36, a * np.sign(i) if abs(i) == 3 else b * np.sign(j), n, (40, 11, 46), HIM)
    for k in range(4):
        for i in range(3 - k):
            w.part = "case"
            w.plate(c + n * 120 + a * (40 * i + 20 * k - 60) + b * 34 * k, n, a, (32, 30, 38), W.BLUE if (i + k) % 2 else THINGS)


def shaft(w):
    """The floors, on their way up."""
    rng = np.random.default_rng(8)
    for i in range(210):
        f = math.tau * i * 0.6180339
        r = rng.uniform(880, 1090)
        y = rng.uniform(-700, 700)
        p = np.array([math.cos(f) * r, y, math.sin(f) * r])
        if not fits(p, 860, 1130) or (p[2] < -300 and abs(p[0]) < 760):
            continue
        for k in range(3):
            q = p + UP * 47 * (k - 1)
            if fits(q, 860, 1165):
                w.part = "streak"
                w.plate(q, [p[0], 0, p[2]], UP, (11 - 2 * k, 9, 44), W.BLUE)


def build(w):
    him(w)
    things(w)
    rope(w)
    cage(w)
    shaft(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "face", "paper", "shoe", "him", "keys", "apple", "hat", "case", "rope", "wheel", "button", "gate", "post", "bar", "floor", "streak")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1172], [0, 20, 0], 116),
    "him": eye([-120, 160, -1150], [-260, 60, -480], 84),
    "rope": eye([560, 980, -380], [0, 420, 0], 106),
    "side": eye([1000, -240, -540], [0, -40, -60], 108),
}
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Twisters", "cytoplasm": ("Snowflake", "layers"), "sky": "Office"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
