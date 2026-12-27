"""It is for the photograph, and he has only got the one rule.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "tallestattheback"
SEED = 2811
NAME = "If You Are Taller Than the Next One Then Swap"
DESCRIPTION = "It is the school photograph, and they have all got to stand in order, and nobody is allowed to shout. He has thought of a way. Look at the one next to you. If you are taller than they are then swap. That is the whole rule. Then do it again. Nobody has to know who is the tallest. Nobody has to stand on a chair and look. The very tall boy who was at the wrong end goes all the way along, one place at a time, saying excuse me. The small ones come back the other way much more slowly. It takes a long time, and there are quicker ways, and people who work with computers get cross if you do it like this. But it always works. Go down through the rows and you can see it getting straight. The last row is the photograph. Somebody has got their eyes shut."
SUBJECT = "Bubble sort, sorting algorithm, comparing neighbours and swapping, children lining up in order of height for a school photograph, computer science, order out of disorder, permutation braid"
ORIGIN = {
    "maker": "a photographer who was not allowed to shout",
    "today": "the top row is how they came in, and the bottom one is the photograph",
    "needs": "everybody to look at the person next to them, and nobody else",
}
SHORT, MIDDLING, TALL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
CLASS = 13
ROWS = 5
R = 800.0


def afternoon():
    """Every one of them only ever looks at the next one. It is really done; nobody has been put anywhere."""
    rng = np.random.default_rng(21)
    line = list(rng.permutation(CLASS))
    out = [list(line)]
    go = 0
    while line != sorted(line):
        for i in range(go % 2, CLASS - 1, 2):
            if line[i] > line[i + 1]:
                line[i], line[i + 1] = line[i + 1], line[i]
        go += 1
        out.append(list(line))
    pick = [round(i * (len(out) - 1) / (ROWS - 1)) for i in range(ROWS)]
    assert out[pick[-1]] == sorted(line)
    return [out[i] for i in pick]


def spot(i, row):
    g = math.pi / 2 - (i - (CLASS - 1) / 2) * 0.365
    y = 500 - 285 * row
    r = math.sqrt(max(0.0, (R + 60) ** 2 - (0.72 * y) ** 2))
    d = np.array([math.cos(g), 0, math.sin(g)])
    return d * r + UP * y, d, np.cross(UP, d)


def child(w, c, d, s, size, who):
    """One of them. size goes from nought to one."""
    f = -d
    dom = W.TEAMS[min(2, who * 3 // CLASS)]
    tall = 84 + 122 * size
    wide = 37 + 9 * size
    n = 3
    w.part = "child"
    for m in range(n):                                                       # a jersey, or a frock
        flare = 1.35 - 0.2 * m if who % 2 else 1.0
        for k in range(6):
            g = math.tau * k / 6
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(c + UP * (22 + tall * 0.62 * (m + 0.5) / n) + o * wide * 0.8 * flare, o, UP, (wide * 0.86 * flare, 9, tall * 0.62 / n - 2), dom)
    for e in (-1, 1):
        w.part = "leg"
        w.plate(c + UP * 10 + s * 17 * e, f, UP, (17, 15, 20), W.BLUE)
        w.part = "arm"
        w.plate(c + UP * (22 + tall * 0.36) + s * e * wide * 1.35 + f * 6, s, UP + s * 0.2 * e, (11, 10, tall * 0.42), dom)
    h = c + UP * (22 + tall * 0.62 + 32)
    w.part = "head"
    for q in W.fibonacci(12):
        w.plate(h + q * 28, q, W.tangent_pair(q)[0], (27, 11, 27), W.BLUE if q @ f > 0.1 and q[1] < 0.6 else dom)
    if who % 3 == 0:
        for e in (-1, 1):
            w.plate(h + s * 43 * e + UP * 4, s, UP, (15, 12, 24), dom)
    elif who % 3 == 1:
        w.plate(h + UP * 36, UP, f, (50, 13, 50), dom)


def benches(w):
    for row in range(ROWS):
        for i in range(CLASS * 2):
            c, d, s = spot(i / 2 - 0.25, row)
            if fits(c, 470, 1150):
                w.part = "bench"
                w.plate(c - UP * 9 + d * 4, UP, s, (92, 11, np.linalg.norm(c - UP * c[1]) * 0.1825 * 0.92), W.BLUE)


def ribbons(w, rows):
    """The very tall boy, all the way along, saying excuse me."""
    for who, dom in ((CLASS - 1, TALL),):
        pts = []
        for row, line in enumerate(rows):
            c, d, s = spot(line.index(who), row)
            pts.append((line.index(who), row))
        for (i0, r0), (i1, r1) in zip(pts, pts[1:]):
            for k in range(9):
                t = (k + 0.5) / 9
                c, d, s = spot(i0 + (i1 - i0) * t, r0 + t)
                c2, _, _ = spot(i0 + (i1 - i0) * (t + 0.02), r0 + t + 0.02)
                p = c + d * 78 + UP * 40
                if fits(p, 470, 1160):
                    w.part = "way"
                    w.plate(p, d, c2 - c, (20, 11, max(20, np.linalg.norm(c2 - c) / 0.02 / 9 * 0.86)), dom)


def camera(w):
    """Him, under his cloth, with one hand out."""
    c = np.array([330.0, -560.0, -640.0])
    f = W.unit(np.array([-0.35, 0.18, 0.92]))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    b = c + UP * 330
    w.part = "camera"
    T.box(w, b, s, u, f, (150, 150, 130), MIDDLING)
    for m in range(4):
        for k in range(10):
            g = math.tau * k / 10
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "camera"
            w.plate(b + f * (80 + 25 * m) + o * (48 - 5 * m), o, f, (27 - 2 * m, 11, 23), W.BLUE if m % 2 else MIDDLING)
    for g in (0.4, 2.5, 4.6):
        foot = c + np.array([150 * math.cos(g), -90, 150 * math.sin(g)])
        w.part = "camera"
        T.limb(w, [b - u * 84, foot], 11, W.BLUE, 34)
    for i in range(-3, 4):                                                   # the cloth
        for m in range(7):
            g = i * 0.42
            o = s * math.sin(g) + u * math.cos(g)
            p = b - f * (80 + 34 * min(m, 3)) + o * 86 - UP * 47 * max(0, m - 2)
            if fits(p, 455, 1165):
                w.part = "cloth"
                w.plate(p, o - f * 0.5 * (m > 2), -f if m < 3 else -UP, (36, 10, 43), TALL if (i + m) % 3 else W.BLUE)
    w.part = "camera"
    T.limb(w, [b - f * 130 + s * 90, b - f * 60 + s * 170 + u * 40, b + s * 200 + u * 150], 14, W.BLUE, 26)
    for q in W.fibonacci(14):
        w.plate(b + s * 204 + u * 184 + q * 26, q, W.tangent_pair(q)[0], (18, 10, 18), SHORT)


def build(w):
    rows = afternoon()
    camera(w)
    for row, line in enumerate(rows):
        for i, who in enumerate(line):
            c, d, s = spot(i, row)
            if fits(c + UP * 90, 480, 1140):
                child(w, c, d, s, who / (CLASS - 1), who)
    ribbons(w, rows)
    benches(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "child", "arm", "leg", "camera", "cloth", "way", "bench")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "photograph": eye([-120, -420, -560], [60, -560, 700], 100),
    "side": eye([-420, 300, -640], [300, 0, 500], 104),
    "above": eye([160, 1110, -360], [0, 0, 60], 104),
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Courthouse", "cytoplasm": ("Acorn", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
