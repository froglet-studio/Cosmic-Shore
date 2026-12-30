"""It shines all by itself, and it will go on doing it for longer than you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "pointedwithherlips"
SEED = 2924
NAME = "They Did Their Teeth for a Joke"
DESCRIPTION = "It is for telling the time in the dark. There is a paint that shines all by itself, you do not have to put a light on it. And there were a lot of girls, in a long room with big windows, and they each had a dish and a brush, and they did the numbers. One, two, three. They did two hundred and fifty watches a day. It is a very little number, on a lady's watch. So you have got to have a point on your brush. And the man said, you put it in your mouth, like this, and turn it. So they did that. They did it after every number. It did not taste of anything. And they said, does it do you any harm. And the man said no. He said it would give them pink cheeks. It got in their hair, and it got on their frocks, and when they went home in the dark then they were all shining, and people called them the ghost girls. They wore their best dress to work on a Friday, so that it would shine at the dance. And one of them did her teeth, for a joke. And then they got ill. And the man said, it is not that. It was that. So five of them went to see a judge, and one of them could not lift her arm up to promise. And they won. It is because of them that somebody has got to tell you. And if you had the right sort of box with you, and you went where they are, it would still be ticking."
SUBJECT = "Radium Girls, radium dial painters, lip pointing, luminous watch dials, Grace Fryer, United States Radium Corporation, Undark"
ORIGIN = {
    "maker": "a dish, a brush, and a man who said that it would give them pink cheeks",
    "today": "it is Friday, and she has got her best dress on",
    "needs": "somebody to listen to them",
}
CASE, GIRL, SHINE = W.TEAMS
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

N = W.unit(np.array([0.10, 0.30, -1.0]))
A = W.unit(np.cross(UP, N)) * -1
B = np.cross(N, A) * (1 if np.cross(N, A)[1] > 0 else -1)
NUMBERS = {                                                                  # how you do each one, from corner to corner
    1: ((0.5, 1, 0.5, 0),), 2: ((0, 1, 1, 1), (1, 1, 1, 0.5), (1, 0.5, 0, 0), (0, 0, 1, 0)), 3: ((0, 1, 1, 1), (1, 1, 0.4, 0.55), (0.4, 0.55, 1, 0.3), (1, 0.3, 0.6, 0), (0.6, 0, 0, 0)),
    4: ((0.2, 1, 0, 0.4), (0, 0.4, 1, 0.4), (0.75, 0.8, 0.75, 0)), 5: ((1, 1, 0, 1), (0, 1, 0, 0.55), (0, 0.55, 1, 0.5), (1, 0.5, 0.9, 0), (0.9, 0, 0, 0)),
    6: ((0.9, 1, 0, 0.5), (0, 0.5, 0, 0), (0, 0, 1, 0), (1, 0, 1, 0.5), (1, 0.5, 0, 0.5)), 7: ((0, 1, 1, 1), (1, 1, 0.35, 0)),
    8: ((0, 1, 1, 1), (0, 1, 1, 0), (1, 1, 0, 0), (0, 0, 1, 0)), 9: ((1, 0.5, 0, 0.5), (0, 0.5, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0.5), (1, 0.5, 0.5, 0)), 0: ((0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0)),
}


def at(g, r, h=0.0):
    """A place on the watch. Nought is twelve o'clock."""
    return A * math.sin(g) * r + B * math.cos(g) * r + N * h


def digit(w, c, d, k, dom):
    for x0, y0, x1, y1 in NUMBERS[d]:
        p, q = c + A * (x0 - 0.5) * 62 * k + B * (y0 - 0.5) * 104 * k, c + A * (x1 - 0.5) * 62 * k + B * (y1 - 0.5) * 104 * k
        n = max(1, round(np.linalg.norm(q - p) / 38))
        for m in range(n):
            w.part = "number"
            w.plate(p + (q - p) * (m + 0.5) / n, N, q - p, (17 * k, 17, np.linalg.norm(q - p) / n * 0.92), dom)


def build(w):
    for k in range(7):                                                       # a very little number, on a lady's watch
        r = 560.0 + 68 * k
        n = round(math.tau * r / 66)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            p = at(g, r)
            if fits(p, 470, 1165):
                w.part = "face"
                w.plate(p, N, at(g + 0.01, r) - at(g - 0.01, r), (61, 13, math.tau * r / n * 0.9), W.BLUE)
    for i in range(12):
        g = math.tau * i / 12
        c = at(g, 810, 34)
        v = 12 if i == 0 else i
        dom = SHINE if i != 5 else W.BLUE                                    # she has not done that one yet
        if v < 10:
            digit(w, c, v, 1.9, dom)
        else:
            for e, d in ((-1, v // 10), (1, v % 10)):
                digit(w, c + A * 54 * e * (1 if d != 1 or e > 0 else 0.8), d, 1.45, dom)
    for i in range(60):
        g = math.tau * i / 60
        w.part = "tick"
        w.plate(at(g, 960, 22), N, at(g, 1.0), (18 if i % 5 == 0 else 9, 14, 34), SHINE if i % 5 == 0 else W.BLUE)
    for k in range(4):                                                       # the case
        r = 1010 + 18 * (k in (1, 2))
        n = 92
        for i in range(n):
            g = math.tau * i / n
            p = at(g, r, -54 + 38 * k)
            if fits(p, 470, 1168):
                w.part = "case"
                w.plate(p, at(g, 1.0), at(g + 0.01, r) - at(g - 0.01, r), (35, 11, math.tau * r / n * 0.9), CASE if k in (0, 3) else W.BLUE)
    for g, long, wide in ((-1.05, 690, 40), (0.98, 860, 26)):                # ten past ten, because that is when watches are
        for m in range(round((long - 520) / 42)):
            p = at(g, 540 + 42 * m, 74)
            w.part = "hand"
            w.plate(p, N, at(g, 1.0), (wide * (1 - 0.55 * m / 9), 15, 39), CASE if m % 2 else SHINE)
    for k in range(3):                                                       # and a thing to wind it with
        for i in range(10):
            q = math.tau * i / 10
            o = B * math.cos(q) + N * math.sin(q)
            p = A * (1056 + 32.0 * k) + o * 44
            if fits(p, 440, 1172):
                w.part = "winder"
                w.plate(p, o, A, (24, 13, 29), CASE)
    spots = ((3.55, GIRL, 0.6), (3.0, GIRL, 0.9), (2.62, GIRL, 1.0), (4.05, GIRL, 0.5))
    for j, (g, dom, up) in enumerate(spots):                                 # and they each had a dish and a brush
        c = at(g, 690 if j % 2 else 720, 26)
        f = W.unit(at(g, 1.0) + B * 0.4)
        man(w, c - B * 60 + N * 8, W.unit(N * 0.9 + B * 0.5), -f if j == 1 else f, dom, 1.35, ((0.9, 0.2), (0.6, up)), part="girl")
        u = W.unit(N * 0.9 + B * 0.5)
        base = c - B * 60 + N * 8
        for m in range(3):
            r = 27 + 12 * m
            a, b = W.tangent_pair(u)
            for k in range(9):
                q = math.tau * k / 9
                o = a * math.cos(q) + b * math.sin(q)
                w.part = "best dress"
                w.plate(base + u * (106 - 27 * m) + o * r, o + u * 0.35, u, (math.tau * r / 9 * 0.92, 9, 26), SHINE if (k + m) % 3 == 0 else GIRL)
        w.part = "teeth"                                                     # one of them did her teeth, for a joke
        if j == 1:
            ff = W.unit(-f - u * (-f @ u))
            w.plate(base + u * 238 + ff * 42, ff, np.cross(u, ff), (14, 9, 34), SHINE)
    tip = at(math.tau * 5 / 12, 800, 60)                                     # so you have got to have a point on your brush
    d = W.unit(N * 0.75 - B * 0.35 + A * 0.55)
    for m in range(11):
        r = (5, 16, 26, 29, 25, 20, 20, 20, 20, 19, 17)[m]
        w.part = "brush"
        e1, e2 = W.tangent_pair(d)
        k = 5 if r < 20 else 7
        for i in range(k):
            q = math.tau * i / k
            o = e1 * math.cos(q) + e2 * math.sin(q)
            p = tip + d * (12 + 33 * m) + o * r
            if fits(p, 440, 1172):
                w.plate(p, o, d, (math.tau * max(r, 9) / k * 0.9, 9, 30), SHINE if m < 4 else GIRL if m % 2 else W.BLUE)
    for i in range(130):                                                     # it would still be ticking
        q = W.fibonacci(130)[i]
        p = q * (1070 + 60 * math.sin(5.0 * i))
        if abs(q @ N) > 0.30 and fits(p, 700, 1165):
            w.part = "shine"
            w.plate(p, W.tangent_pair(q)[0], q, (7, 7, 38), SHINE if i % 4 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "girl", "best dress", "teeth", "brush", "number", "hand", "tick", "winder", "case", "face", "shine")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1178], [0, 0, 0], 124),
    "girls": eye([-60, -640, -900], [-60, -700, -160], 100),
    "brush": eye([760, -360, -860], [380, -640, -260], 92),
    "edge": eye([-960, 620, -300], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Lightbulb", "membrane": "Bottles", "cytoplasm": ("Spore", "even"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
