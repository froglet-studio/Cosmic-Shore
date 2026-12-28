"""He had to count them himself, and there were a great many.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threetoone"
SEED = 2841
NAME = "It Was in There, It Only Did Not Say"
DESCRIPTION = "He was a monk, and he had a garden about as big as a cricket pitch, and he grew peas in it. He had green ones and he had yellow ones. He got a little brush, and he put the one with the other, and he waited for a year. They were all yellow. Not a green one anywhere. You would say that the green had gone. But he sowed those, and waited another year, and shelled them all on the kitchen table, and there it was again, as green as ever. It had been in there. It had only not said. He counted them, and there were six thousand and twenty-two yellow ones, and two thousand and one green. That is three to one. He did that for eight years, with wrinkly ones, and tall ones, and it was always three to one. He read it out to forty people, and nobody asked a question. They made him head of the monastery, and he had to do the accounts. It was thirty-four years before anybody noticed, and then three people did in the same spring. You have got your grandmother's ears."
SUBJECT = "Gregor Mendel's pea experiments, dominant and recessive inheritance, three to one ratio, green and yellow peas, genetics, monastery garden in Brno, genes, pea pods"
ORIGIN = {
    "maker": "a monk with a little brush and a great deal of patience",
    "today": "he is shelling them on the kitchen table, and there it is again",
    "needs": "thirty-four years",
}
POD, YELLOW, GREEN = W.TEAMS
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
IN = W.unit(np.array([0.08, 0.20, -1.0]))
A = W.unit(np.cross(IN, UP))
B = np.cross(A, IN)
R = 800.0


def on(g, r=R, y=0.0):
    """g in degrees, from the bottom, round the core."""
    a = math.radians(g - 90)
    return A * r * math.cos(a) + B * r * math.sin(a) + IN * y


def build(w):
    n, half = 12, 118.0                                                      # twelve in the pod, and three of them are green
    for i in range(n):
        g = -half * 0.86 + 2 * half * 0.86 * i / (n - 1)
        k = 1.0 - 0.38 * abs(2 * i / (n - 1) - 1) ** 2.2
        green = i in (2, 6, 9)
        for q in W.fibonacci(int(105 * k * k)):
            w.part = "pea"
            w.plate(on(g, R, 40) + q * 104 * k, q, W.tangent_pair(q)[0], (32, 12, 32), (GREEN if green else YELLOW) if q @ W.unit(IN + UP * 0.5) < 0.9 else W.BLUE)
        w.part = "stalk"                                                     # what each of them is held on by
        w.plate(on(g, R + 122 * k, 20), IN, on(g, 1), (17, 17, 30), POD)
    for side in (-1, 1):                                                     # the two halves of the pod, coming open
        for i in range(62):
            t = 2 * (i + 0.5) / 62 - 1
            g = half * t
            k = max(0.0, 1 - abs(t) ** 3.2) ** 0.55
            for j in range(7):
                b = math.radians(12 + 17.5 * j + 3 * k)
                r = 154 * k + 6
                p = on(g, R + r * math.cos(b) * 0.95, 40 + side * r * math.sin(b) * 1.12)
                if side > 0 and j > 3:                                       # the near half has been bent back, to see them
                    p = on(g, R + r * 1.02 + 34 * (j - 3) * k, 40 + r * 0.95 + 20 * (j - 3) * k)
                nn = on(g, math.cos(b)) + IN * side * math.sin(b)
                if side > 0 and j > 3:
                    nn = IN - on(g, 0.5)
                if fits(p, 455, 1168):
                    w.part = "pod"
                    w.plate(p, nn, on(g + 1, 1) - on(g - 1, 1), (34, 9, math.tau * R * half / 180 / 62 * 0.94), W.BLUE if i % 6 == 0 or j == 6 else POD)
    for e in (-1, 1):                                                        # the stalk at one end, and a tail at the other
        for m in range(9):
            p = on(e * (half + 3 + 3.1 * m), R + (26 * math.sin(m * 0.8) if e > 0 else 5 * m), 40)
            if fits(p, 455, 1165):
                w.part = "stalk"
                w.plate(p, IN, on(e * (half + 5 + 3 * m), 1) - on(e * (half + 2 + 3 * m), 1), (30 - 2.2 * m, 24 - 1.6 * m, 40), POD)
    for i, (x, y, z) in enumerate(((-520, 700, -260), (520, 690, -240), (0, 900, 150), (-300, 760, 480), (360, 720, 520))):   # flowers, like somebody in a bonnet
        c = np.array([x, y, z], dtype=float)
        f = W.unit(np.array([-x * 0.3, -200, -900.0]))
        u = W.unit(UP - f * (UP @ f))
        s = np.cross(u, f)
        for a in range(-4, 5):
            for m in range(3):
                b = 0.27 * a
                p = c + (u * math.cos(b) + s * math.sin(b)) * (42 + 38 * m) - f * (9 * m * m)
                w.part = "flower"
                w.plate(p, f + u * 0.3, u * math.cos(b) + s * math.sin(b), (13 + 10 * m, 9, 36), W.BLUE if m == 2 else (GREEN, YELLOW)[i % 2])
        for e in (-1, 1):
            for m in range(3):
                w.part = "flower"
                w.plate(c + s * e * (17 + 5 * m) - u * (16 + 13 * m) + f * (30 + 13 * m), s * e + f * 0.4, f - u * 0.4, (37, 9, 25), (YELLOW, GREEN)[i % 2])
        for m in range(26):                                                  # and a tendril, looking for something to hold
            t = m / 25
            p = c - f * 50 + u * (60 * t) + s * (1 if x < 0 else -1) * (-1) * 210 * t + (u * math.cos(20 * t) + f * math.sin(20 * t)) * 34 * (0.3 + t)
            if fits(p, 455, 1165):
                w.part = "tendril"
                w.plate(p, f, s + u * -math.sin(20 * t), (10, 10, 25), POD)
    c = np.array([-30.0, -330.0, -960.0]) + np.array([0, -330.0, 260.0]) * 0 # him, sitting on the edge of it with his brush
    c = on(24, R - 118, 330) * 1.0
    c = np.array([420.0, -330.0, -620.0])
    f = W.unit(np.array([-0.75, 0, -0.65]))
    man(w, c, UP, f, GREEN, 1.35, ((0.9, 0.2), (0.6, -0.2)), part="man")
    s = np.cross(UP, f)
    for m in range(4):                                                       # a habit, down to the ground
        for k in range(12):
            g = math.tau * (k + 0.5 * (m % 2)) / 12
            o = f * math.cos(g) + s * math.sin(g)
            r = 62 + 9 * m
            p = c + UP * (96 - 29 * m) + o * r
            if fits(p, 455, 1165):
                w.part = "man"
                w.plate(p, o + UP * 0.3, UP - o * 0.3, (math.tau * r / 12 * 0.93, 10, 28), GREEN if k % 4 else W.BLUE)
    a = c + (f * 74 + UP * 142 - s * 44) * 1.35
    for m in range(5):
        w.part = "brush"
        w.plate(a + (f * 0.8 + UP * 0.4) * 27 * m, s, f * 0.8 + UP * 0.4, (10 if m < 4 else 22, 10 if m < 4 else 18, 25), W.BLUE if m < 4 else YELLOW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "brush", "pea", "stalk", "pod", "flower", "tendril")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 120, -1170], [0, -20, 0], 118),
    "peas": eye([-260, -300, -1100], [-260, -640, 0], 92),
    "monk": eye([120, -240, -1140], [380, -360, -560], 88),
    "side": eye([-1080, 260, -200], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Trellis", "cytoplasm": ("Petal", "clumps"), "sky": "Hush"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
