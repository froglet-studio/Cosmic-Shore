"""It has got a seam in it, all the way round, like a cricket ball.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aseaminit"
SEED = 2907
NAME = "He Said That It Was Girl Talk"
DESCRIPTION = "They would not let her go on the ship. They said that it was unlucky. So they went out on the sea, and they went ping, and they wrote down how long it took to come back. And they brought it all home to her in boxes. And she sat at a table and she drew it. She did a little dot for every one, and she joined them up, and it took her years, and she was the first person in the whole world to see what is under the sea. And there are mountains. There is a row of them all down the middle, and it is longer than any there are on the land. And right along the top of the mountains, there is a crack. She did it again to make sure. And she said to her friend, look, it is coming apart. And he said that is girl talk. And he made her rub it out. So she put it back. And there was somebody at the next table, and he was doing a map of where all the earthquakes were, and one day they put a lamp under the two of them and they were the same. They were all in the crack. It goes round the whole world. And a man with a submarine said, that is nonsense, I will show you, and he went and took a film. And there it was. He played it to everybody, and he was very nice about it."
SUBJECT = "Marie Tharp and Bruce Heezen, ocean floor map, Mid-Atlantic Ridge rift valley, sea floor spreading, plate tectonics, echo sounding"
ORIGIN = {
    "maker": "a lot of boxes with pings in, and a lady with a pen",
    "today": "she has put it back in",
    "needs": "the other map, and a lamp",
}
RIDGE, PEN, CRACK = W.TEAMS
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


def seam(t):
    """The way that the crack goes, all round the world and back to where it started, like the seam on a ball."""
    g = math.tau * t
    b = 0.62
    v = np.array([math.cos(g) * (1 - b * 0.5) + b * 0.5 * math.cos(3 * g), 1.02 * math.sin(2 * g) * 0.92, math.sin(g) * (1 - b * 0.5) - b * 0.5 * math.sin(3 * g)])
    v = v + 0.05 * np.array([math.sin(9 * g), math.cos(11 * g), math.sin(13 * g)])
    q = W.unit(v)
    return np.array([q[0], q[1] * math.cos(0.5) - q[2] * math.sin(0.5), q[1] * math.sin(0.5) + q[2] * math.cos(0.5)])


LINE = [seam(i / 420) for i in range(420)]
PTS = np.array(LINE)
BLANKS = [(W.unit(np.array(v, float)), r) for v, r in (([0.62, 0.42, -0.66], 0.40), ([-0.9, -0.1, -0.42], 0.36), ([0.1, -0.9, 0.42], 0.44), ([-0.2, 0.5, 0.84], 0.42), ([0.94, -0.3, 0.1], 0.26))]


def build(w):
    for i, q in enumerate(W.fibonacci(2300)):                                # she did a little dot for every one, and she joined them up
        d = float(np.max(PTS @ q))
        a = math.acos(min(1, d))
        near = PTS[int(np.argmax(PTS @ q))]
        shore = min(math.acos(max(-1, min(1, q @ c))) - r * (1 + 0.16 * math.sin(6 * math.atan2(q @ W.tangent_pair(c)[0], q @ W.tangent_pair(c)[1]))) for c, r in BLANKS)
        if a < 0.062:
            continue                                                         # and right along the top of the mountains there is a crack
        h = 215 * math.exp(-a / 0.13) * (0.80 + 0.34 * math.sin(31 * a + 9 * q[0]))
        rough = 16 * math.sin(23 * q[0]) * math.cos(19 * q[1] + 11 * q[2])
        if shore < 0:                                                        # nobody had asked her about the land
            if shore > -0.075:
                w.part = "shore"
                w.plate(q * 668, q, W.tangent_pair(q)[0], (40, 14, 40), PEN)
            continue
        if a > 0.42 and i % 3 == 0:
            continue
        p = q * (585 + h + rough)
        n = W.unit(q + 0.9 * (q - near * d) / max(0.05, math.sin(a)) * (1 if a < 0.30 else 0) * math.exp(-a / 0.14))
        w.part = "ridge" if a < 0.17 else "floor"
        w.plate(p, n, np.cross(n, near) if a < 0.4 else W.tangent_pair(n)[0], (46, 15, 46), RIDGE if a < 0.13 else W.BLUE)
    for i in range(0, 420, 3):
        q, q2 = PTS[i], PTS[(i + 3) % 420]
        d = q2 - q
        w.part = "crack"
        w.plate((q + q2) / 2 * 660, q, d, (46, 26, np.linalg.norm(d) * 660 * 0.9), CRACK)
        if i % 9 == 0:                                                       # they were all in the crack
            o = W.unit(np.cross(q, d))
            for m in range(3):
                p = q * (830 + 32 * m) + o * 9 * math.sin(i + m)
                if fits(p, 470, 1165):
                    w.part = "quake"
                    w.plate(p, o, q, (13, 13, 25), CRACK)
    for k in range(3):                                                       # and they went ping, and wrote down how long it took to come back
        c = W.unit(np.array([(-0.42, 0.75, -0.52), (0.95, 0.42, 0.0), (-0.55, 0.62, 0.55)][k]))
        f = W.unit(np.cross(c, Z if k else X))
        s = np.cross(c, f)
        for m in range(-3, 4):
            wide = 30 * math.sqrt(max(0.1, 1 - (m / 3.8) ** 2))
            for e in (-1, 1):
                p = c * 990 + f * 34 * m + s * e * wide
                w.part = "ship"
                w.plate(p, s * e - c * 0.5, f, (30, 11, 32), PEN)
        for m in range(3):
            w.part = "ship"
            w.plate(c * (1010 + 26 * m) - f * 20, s, c, (30 - 7 * m, 26, 24), W.BLUE if m < 2 else PEN)
        for m in range(4):
            r = 22 + 20 * m
            for i in range(6 + 3 * m):
                g = math.tau * i / (6 + 3 * m)
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "ping"
                p = c * (945 - 40 * m) + o * r
                if fits(p, 470, 1165):
                    w.plate(p, c, np.cross(c, o), (8, 8, 15), W.BLUE)
    c = np.array([-250.0, -905.0, -560.0])                                   # she sat at a table and she drew it
    for i in range(-5, 6):
        for j in range(-2, 3):
            p = np.array([90.0 + 58 * i, -852.0 + 11 * j, -545.0 + 56 * j])
            if fits(p, 470, 1172):
                w.part = "table"
                n = np.array([0, 1.0, -0.2])
                w.plate(p, n, X, (54, 13, 56), CRACK if abs(((i + 20) % 4) - 2 + 0.7 * math.sin(j)) < 0.6 else W.BLUE)
    man(w, c, UP, np.array([1.0, 0, 0.05]), PEN, 1.5, ((0.9, 0.15), (0.7, 0.3)), part="lady")
    a, b = np.array([-60.0, -818.0, -560.0]), np.array([-150.0, -600.0, -600.0])
    d = W.unit(b - a)
    e1, e2 = W.tangent_pair(d)
    for m in range(8):
        for i in range(5):
            g = math.tau * i / 5
            o = e1 * math.cos(g) + e2 * math.sin(g)
            r = 15 if m > 1 else 7 + 5 * m
            w.part = "pen"
            p = a + d * (16 + 31 * m) + o * r
            if fits(p, 440, 1172):
                w.plate(p, o, d, (r * 1.1, 8, 29), PEN if m != 5 else CRACK)
    man(w, np.array([500.0, -880.0, -430.0]), UP, np.array([-0.9, 0, -0.3]), W.BLUE, 1.35, ((0.5, 0.9), (0.2, -0.5)), hat=RIDGE, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crack", "pen", "lady", "man", "ridge", "shore", "floor", "ship", "table", "quake", "ping")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1175], [0, -40, 0], 122),
    "crack": eye([-560, 620, -640], [-120, 200, -300], 104),
    "table": eye([-40, -560, -1010], [0, -800, -540], 88),
    "behind": eye([420, 260, 1060], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Suds", "membrane": "Eitherendofit", "cytoplasm": ("Boat", "even"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
