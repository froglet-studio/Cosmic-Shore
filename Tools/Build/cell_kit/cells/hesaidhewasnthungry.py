"""They only wanted the dinner to come.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhewasnthungry"
SEED = 2836
NAME = "It Was Only the Bell"
DESCRIPTION = "He was not looking at the dogs. He was looking at their dinners. He had got a prize for it. He wanted to know what your mouth does when there is something nice, and he had little glass tubes to catch it in, and he counted the drops. And the dogs would keep getting it wrong. They were dribbling before there was anything to eat. They did it when they heard the man with the bucket, coming down the passage in his boots. He was very cross about it, and then he stopped being cross. So he rang a bell and brought the dinner. He rang a bell and brought the dinner. And one day he only rang the bell. There they were, nine dogs, sitting up, looking at the door, and going drip, drip, drip. They were not being silly. They had noticed something. You do it. You have got one in your pocket that goes ping. It works on the man as well. Whenever the dogs dribbled, he got out his little book and wrote something down."
SUBJECT = "Pavlov's dogs, classical conditioning, Ivan Pavlov, bell and food, conditioned reflex, salivation measured in tubes, stimulus and response, behaviourism"
ORIGIN = {
    "maker": "a man who only wanted to know how much they dribbled",
    "today": "it was only the bell",
    "needs": "somebody to bring the dinner after all",
}
BELL, DOG, MAN = W.TEAMS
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


def dog(w, c, f, k, dom):
    """Sitting up, looking at you, and going drip."""
    f = W.unit(f)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "dog"
    T.limb(w, [h(-46, 30), h(-30, 74), h(2, 112), h(12, 134)], 33 * k, dom, 23 * k)
    for q in W.fibonacci(24):
        w.part = "head"
        w.plate(h(24, 176) + q * 37 * k, q, W.tangent_pair(q)[0], (24 * k, 17, 24 * k), dom)
    T.limb(w, [h(54, 170), h(78, 165), h(98, 163)], 19 * k, W.BLUE, 20 * k)
    w.plate(h(110, 170), f, s, (15 * k, 13 * k, 19 * k), dom)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h(16 - 3 * m, 194 - 25 * m, (39 + 5 * m) * e), s, UP, (27 * k, 11, 24 * k), dom if m < 2 else W.BLUE)
        w.plate(h(58, 190, 16 * e), f, UP, (11 * k, 12 * k, 12 * k), W.BLUE)
        w.part = "dog"
        T.limb(w, [h(20, 98, 22 * e), h(30, 52, 23 * e), h(34, 7, 23 * e)], 11 * k, dom, 22 * k)
        for q in W.fibonacci(8):
            w.plate(h(-28, 26, 34 * e) + q * 23 * k, q, W.tangent_pair(q)[0], (25 * k, 17, 25 * k), dom)
        w.plate(h(8, 5, 40 * e), UP, f, (18 * k, 12, 46 * k), W.BLUE)
    for m in range(4):                                                       # drip, drip, drip
        w.part = "drip"
        w.plate(h(96, 138 - 33 * m), f, UP, ((9 + 2 * m) * k, 10, 19 * k), MAN)


def build(w):
    prof = ((985, 96), (965, 210), (915, 330), (835, 430), (740, 505), (640, 556), (538, 592), (436, 620), (334, 646), (232, 676), (134, 716), (44, 772), (-34, 846), (-94, 924))
    for m, (y, r) in enumerate(prof):                                        # the bell, and the core is what it says it with
        a, b = prof[max(0, m - 1)], prof[min(len(prof) - 1, m + 1)]
        t = np.array([b[1] - a[1], b[0] - a[0]], dtype=float)
        t /= np.linalg.norm(t)
        n = int(math.tau * r / 62)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            front = abs((g + math.pi / 2 + math.pi) % math.tau - math.pi)
            if front < 0.80 * min(1.0, (985 - y) / 520.0) and m > 2:         # with a piece out of the front, or you could not see it
                continue
            o = np.array([math.cos(g), 0, math.sin(g)])
            along = o * t[0] + UP * t[1]
            nn = np.cross(np.cross(UP, o), along)
            p = o * r + UP * y
            if fits(p, 470, 1168):
                w.part = "bell"
                w.plate(p, nn, along, (math.tau * r / n * 0.93, 7, 96 if m < 13 else 60), BELL if m in (3, 4, 9, 13) or (m in (6, 7) and i % 2) else W.BLUE)
    for i in range(60):                                                      # the lip
        g = math.tau * i / 60
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = o * 965 - UP * 148
        if fits(p, 470, 1168):
            w.part = "bell"
            w.plate(p, o + UP * 0.5, np.cross(UP, o), (40, 13, 92), MAN if i % 3 else W.BLUE)
    for i in range(9):                                                       # nine of them, and they have all noticed
        g = math.radians(-90 + 34 * (i - 4))
        o = np.array([math.cos(g), 0, math.sin(g)])
        k = 1.62 if i % 2 else 1.42
        c = o * (640 if i % 2 else 740) - UP * (740 if i % 2 else 775)
        dog(w, c, o + np.array([0, 0, -0.5]), k, DOG)
    c = np.array([610.0, -690.0, -640.0])                                    # him, writing something down
    f = W.unit(np.array([-0.6, 0, -0.6]))
    man(w, c, UP, f, MAN, 1.5, ((0.8, 0.1), (0.9, 0.3)), part="man")
    for m in range(4):                                                       # his beard
        w.part = "man"
        w.plate(c + (f * 27 + UP * (166 - 15 * m)) * 1.5, f, UP, ((34 - 6 * m) * 1.5, 13, 20), W.BLUE)
    for e in (-1, 1):
        w.part = "book"
        w.plate(c + (f * 88 + UP * 142 + np.cross(UP, f) * 25 * e) * 1.5, UP - f * 0.4 + 0.3 * e * np.cross(UP, f), f, (62, 11, 74), W.BLUE)
    for m in range(4):                                                       # and a rope up to the bell, for whoever is ringing it
        pass
    d = np.array([-640.0, -690.0, -600.0])
    f = W.unit(np.array([0.55, 0, -0.7]))
    man(w, d, UP, f, MAN, 1.5, ((0.8, 1.0), (0.8, 0.85)), part="man")
    a, b = d + (f * 60 + UP * 200) * 1.5, np.array([-700.0, -130.0, -640.0]) + UP * 30
    for m in range(7):
        p = a + (b - a) * (m + 0.5) / 7
        if fits(p, 455, 1165):
            w.part = "rope"
            w.plate(p, Z, b - a, (14, 14, np.linalg.norm(b - a) / 7 * 0.9), W.BLUE if m % 2 else MAN)
    for i in range(3):                                                       # one bucket, and there is nothing in it
        for k in range(14):
            g = math.tau * k / 14
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "bucket"
            w.plate(np.array([0.0, -905 + 40 * i, -560.0]) + o * (62 + 9 * i), o - UP * 0.2, UP + o * 0.2, (27, 11, 37), MAN if i != 1 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "dog", "man", "book", "drip", "bucket", "rope", "bell")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1174], [0, -20, 0], 118),
    "dogs": eye([-120, -560, -1010], [60, -640, -500], 104),
    "side": eye([-1080, -160, -360], [0, 0, 0], 110),
    "under": eye([300, -1040, -460], [0, 100, 0], 110),
}
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Restaurant", "cytoplasm": ("Bone", "even"), "sky": "Beacon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
