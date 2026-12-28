"""It will do it as big as you like, but it has got to have something to copy.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdoesyourssmaller"
SEED = 2871
NAME = "It Does What You Do, Only Bigger"
DESCRIPTION = "It is four sticks, and they are pinned at the corners. You put one end down so that it will not move. There is a point in the middle, and you go round something with that, the edge of a leaf, or your brother. And out at the far end there is a pencil, and it is going round too. It is doing just what you do, only twice as big. When you go wrong it goes wrong twice as much. It cannot see. It does not know that it is a leaf. It is only that the sticks have got to stay the same way as each other whatever you do, it is all that they know. There was a man who was tired of copying things out. He was a priest, and he was four hundred years ago. And then you can turn it about, and put the pencil in the middle, and then everything comes out little. They did a whole prayer on a thing the size of a pinhead. They made the letters for books like that. There is one on the top of a train. It is not drawing anything, that one, it is only keeping its hand on the wire."
SUBJECT = "Pantograph, parallelogram linkage, Christoph Scheiner 1603, copying and enlarging a drawing, similar triangles, microengraving, type punch cutting, train current collector"
ORIGIN = {
    "maker": "four sticks, with a pin at every corner",
    "today": "it has got as far as the end of the leaf",
    "needs": "something to copy",
}
STICKS, LITTLE, BIG = W.TEAMS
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

N = W.unit(np.array([0.0, 0.88, -0.47]))         # the paper, and it is on a slope
A = X
B = np.cross(N, A)
if B[1] < 0:
    B = -B


def on(x, y, up=0.0):
    return A * x + B * y - N * (610 - up)


PIN = np.array([-900.0, -300.0])                 # it is held down here, and that will not move
K = 2.6                                          # how many times as big


HERE = np.array([-440.0, -300.0])


def outline(t):
    """The leaf that it is going round: a maple leaf, near enough."""
    g = math.tau * t
    r = 104 * (1 + 0.42 * math.cos(5 * g) * (1 - 0.35 * abs(math.sin(g / 2))) + 0.13 * math.cos(15 * g))
    return HERE + np.array([math.sin(g), math.cos(g)]) * r * 1.15


def inside(q):
    """Whether a place is on the little leaf."""
    d = q - HERE
    t = math.atan2(d[0], d[1]) / math.tau % 1
    return np.linalg.norm(d) < np.linalg.norm(outline(t) - HERE)


def big(q):
    return PIN + (q - PIN) * K


def rod(w, a, b, dom, part, wide, up, thick=16):
    d = b - a
    L = np.linalg.norm(d)
    n = max(1, round(L / 50))
    for m in range(n):
        q = a + d * (m + 0.5) / n
        p = on(*q, up)
        if fits(p, 440, 1165):
            w.part = part
            w.plate(p, N, A * d[0] + B * d[1], (wide, thick, L / n * 0.93), dom if m % 3 != 1 else W.BLUE)


def build(w):
    T0 = 0.93                                                                # how far round it has got
    n = 132
    pts = [outline(i / n) for i in range(n + 1)]
    for i in range(n):                                                       # the leaf, and the one that it has made of it
        rod(w, pts[i], pts[i + 1], LITTLE, "little", 32, 16, 34)
        if (i + 1) / n <= T0:
            rod(w, big(pts[i]), big(pts[i + 1]), BIG, "big", 74, 16, 34)
    for j in range(5):                                                       # with veins in
        g = math.tau * j / 5
        for m in range(1, 5):
            for f, dom, part, wide in ((lambda q: q, LITTLE, "little", 9), (big, BIG, "big", 15)):
                if f is big and j == 4 and m > 3:
                    continue
                q = HERE + np.array([math.sin(g), math.cos(g)]) * 20 * m
                q2 = HERE + np.array([math.sin(g), math.cos(g)]) * (20 * m + 14)
                rod(w, f(q), f(q2), dom if m % 2 else W.BLUE, part, wide, 14)
    p = outline(T0)
    P = big(p)
    d = P - PIN                                                              # four sticks. They have got to stay the same way as each other, it is all that they know
    L = 800.0
    h = math.sqrt(max(100.0, L * L - (np.linalg.norm(d) / 2) ** 2))
    e = W.unit(np.array([-d[1], d[0]]))
    if e[1] > 0:                                                             # the elbow is out this way, over the front of the table
        e = -e
    top = PIN + d / 2 + e * h
    a = PIN + (top - PIN) / K
    b = top + (P - top) / K
    rod(w, PIN, top, STICKS, "stick", 66, 90, 26)
    rod(w, top, P, STICKS, "stick", 66, 130, 26)
    rod(w, a, p, STICKS, "stick", 66, 130, 26)
    rod(w, p, b, STICKS, "stick", 66, 90, 26)
    for q in (PIN, top, a, b, p, P):                                         # the pins
        for m in range(5):
            for i in range(8):
                g = math.tau * i / 8
                o = A * math.cos(g) + B * math.sin(g)
                c = on(*q, 22 + 34 * m) + o * 46
                if fits(c, 430, 1165):
                    w.part = "pin"
                    w.plate(c, o, N, (34, 13, 31), STICKS if m in (0, 4) else W.BLUE)
    for q, dom in ((p, LITTLE), (P, BIG)):                                   # a point, and a pencil
        for m in range(9):
            r = 12 + 9 * min(m, 4)
            for i in range(6):
                g = math.tau * i / 6
                o = A * math.cos(g) + B * math.sin(g)
                c = on(*q, 200 + 34 * m) + o * r
                if fits(c, 430, 1165):
                    w.part = "pencil"
                    w.plate(c, o, N, (r * 0.95 + 4, 11, 31), dom if m != 7 else W.BLUE)
    for x in range(-14, 15):                                                 # the paper
        for y in range(-10, 11):
            q = on(68.0 * x, 68.0 * y, -14)
            if fits(q, 470, 1165):
                w.part = "paper"
                w.plate(q, N, A, (64, 11, 64), (LITTLE if inside(np.array([68.0 * x, 68.0 * y])) else BIG if inside(PIN + (np.array([68.0 * x, 68.0 * y]) - PIN) / K) else W.BLUE))
    man(w, on(-700, 130, 0), UP, np.array([0.6, 0, -0.8]), LITTLE, 1.35, ((0.9, 0.0), (0.5, 0.2)), part="man")
    for i in range(9):                                                       # little ones, and the same ones, bigger
        g = 1.95 + (math.tau - 3.9) * (i + 0.5) / 9
        o = np.array([math.sin(g), 0, -math.cos(g)])
        k = 0.42 * 1.17 ** i
        c = o * (760 + 20 * (i % 2)) + UP * -300
        if fits(c, 480, 1165) and fits(c + UP * 230 * k, 480, 1165):
            man(w, c, UP, -o, LITTLE if i < 4 else BIG, max(0.6, k * 1.25), ((0.8, 0.8), (0.4, -0.2)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pencil", "stick", "pin", "little", "big", "man", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 420, -1090], [0, -180, -40], 116),
    "small": eye([-420, 120, -1060], [-300, -560, -200], 88),
    "large": eye([900, 260, -680], [200, -460, -60], 100),
    "above": eye([0, 1130, -200], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Paperdolls", "cytoplasm": ("Leaf", "even"), "sky": "Blueprint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
