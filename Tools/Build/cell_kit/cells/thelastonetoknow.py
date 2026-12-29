"""An axolotl's/newt arm growing back: a stump with a cap of skin over it, a bud of cells that have forgotten what they were, and the bones and fingers coming in it, one after another.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thelastonetoknow"
SEED = 2675
NAME = "It Has Grown Back and It Is a Bit Shorter"
DESCRIPTION = "He lost it. It does not matter how. You would think that was that. But the end of it closed over, and under the skin everybody stopped being what they were. The bone stopped being bone and the skin stopped being skin, and they all stood about in a heap being nobody in particular. Then somebody said elbow. After that it was easy, one thing goes on after another, a wrist, a hand, one finger, two fingers. It takes about forty days. Nobody has to tell them when to stop. You have got all the same words in you, only somebody has shut the book."
ORIGIN = {
    "maker": "an accident, that we need not go into",
    "today": "the twenty-sixth day, and there are two fingers",
    "needs": "everybody to forget what they were, and then somebody to say elbow",
}
SKIN, BONE, NOBODY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
NEAR = W.unit([-0.10, 0.10, -0.99])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def spine(t):
    """The way the arm goes, from the shoulder (0) round under the core to the wrist (1)."""
    f = math.pi * (1.02 + 0.98 * t)
    return np.array([760 * math.cos(f), 650 * math.sin(f) + 60, 40 + 60 * math.sin(math.pi * t)])


def way(t):
    return W.unit(spine(t + 0.01) - spine(t - 0.01))


def tube(w, pts, ways, radii, dom, part, thick, gap, pale=6):
    for j, (c, d, r) in enumerate(zip(pts, ways, radii)):
        s = W.unit(np.cross(d, NEAR))
        n0 = np.cross(s, d)
        n0 = n0 if n0 @ NEAR > 0 else -n0
        n = max(6, int(math.tau * r / 66))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            if abs((f + math.pi) % math.tau - math.pi) < gap:
                continue
            o = n0 * math.cos(f) + s * math.sin(f)
            q = c + o * r
            if 450 < np.linalg.norm(q) < 1125:
                w.part = part
                w.plate(q, o, d, (math.tau * r / n * 0.9, thick, 62), W.BLUE if pale and (i + j) % pale == 0 else dom)


def sleeve(w):
    """The skin, with the near side of it let out: old and spotted at the shoulder, and then the join, and then new."""
    ts = np.linspace(0.0, 0.93, 36)
    tube(w, [spine(t) for t in ts], [way(t) for t in ts], [214 - 62 * t - (26 if 0.42 < t < 0.47 else 0) for t in ts], SKIN, "skin", 10, 1.02)
    for i in range(30):
        t = 0.02 + 0.38 * ((i * 0.7549) % 1)
        d = way(t)
        s = W.unit(np.cross(d, NEAR))
        f = 1.4 + 3.4 * ((i * 0.5698) % 1)
        o = -np.cross(d, s) * math.cos(f) + s * math.sin(f)
        q = spine(t) + o * 240
        if 460 < np.linalg.norm(q) < 1120:
            w.part = "spots"
            w.plate(q, o, d, (40, 14, 40), NOBODY)


def bones(w):
    """The bones, one, and then two, and then a lot of little ones, and then the fingers."""
    def bone(a, b, r, dom=BONE):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        n = max(2, int(np.linalg.norm(d) / 48))
        u = W.unit(d)
        p, q = W.tangent_pair(u)
        for j in range(n):
            t = (j + 0.5) / n
            rr = r * (1 + 0.55 * abs(2 * t - 1) ** 3)
            for i in range(5):
                f = math.tau * (i + 0.5 * (j % 2)) / 5
                o = p * math.cos(f) + q * math.sin(f)
                c = a + d * t + o * rr
                if 440 < np.linalg.norm(c) < 1125:
                    w.part = "bones"
                    w.plate(c, o, u, (math.tau * rr / 5 * 0.86, 14, 43), dom)
    for t in np.linspace(0.02, 0.40, 6)[:-1]:
        bone(spine(t), spine(t + 0.068), 44)
    for e in (-1, 1):
        for t in np.linspace(0.49, 0.80, 5)[:-1]:
            s = W.unit(np.cross(way(t), NEAR))
            bone(spine(t) + s * 48 * e, spine(t + 0.068) + s * 48 * e, 27)
    s = W.unit(np.cross(way(0.90), NEAR))
    for i in range(3):
        for k in range(2):
            c = spine(0.85 + 0.045 * k) + s * 46 * (i - 1)
            ball(w, c, 24, BONE, "wrist", 8, 12)
    end, d = spine(0.95), way(0.95)
    for k, (turn, joints) in enumerate(((-0.62, 3), (-0.14, 3), (0.34, 2), (0.80, 0))):    # two are done, one is coming, and one is only a bump
        o = W.unit(d * math.cos(turn) + s * math.sin(turn))
        a = end + o * 60
        for j in range(joints):
            b = a + o * (98 - 16 * j) + NEAR * 10 * j
            bone(a, b - o * 16, 21 - 3 * j)
            a = b
        tip = a if joints else end + o * 74
        rr = 40 if joints == 3 else 58
        ball(w, tip, rr, NOBODY if joints < 3 else SKIN, "tips", 14, 13)
        for j in range(joints * 2):
            c = end + (tip - end) * (0.25 + 0.75 * j / (joints * 2))
            for m in (-1, 1):
                q = c + np.cross(o, NEAR) * 44 * m
                w.part = "fingers"
                w.plate(q, np.cross(o, NEAR) * m, o, (52, 13, 46), SKIN)


def crowd(w):
    """The heap of them, being nobody in particular, at the place where it is still being made up."""
    c0 = spine(0.96)
    for i in range(70):
        d = W.fibonacci(70)[i]
        r = 60 + 88 * ((i * 0.7549) % 1)
        q = c0 + d * r
        if d @ NEAR > -0.2 and 455 < np.linalg.norm(q) < 1120:
            ball(w, q, 19, NOBODY, "nobody", 6, 11)
    for i in range(44):                                                      # and some still on the way from the join
        t = 0.44 + 0.46 * ((i * 0.7549) % 1)
        d = way(t)
        s = W.unit(np.cross(d, NEAR))
        f = i * W.GOLDEN
        q = spine(t) + (s * math.cos(f) + np.cross(d, s) * math.sin(f)) * (96 + 20 * math.sin(i))
        if 455 < np.linalg.norm(q) < 1120:
            ball(w, q, 17, NOBODY, "nobody", 6, 10)


def book(w):
    """The book it is all written down in. You have got the same one, only somebody has shut it."""
    c = np.array([-20.0, 830, 110])
    for e in (-1, 1):
        for i in range(6):
            for k in range(4):
                x = 40 + 62 * i
                q = c + np.array([x * e, 74 * math.sin(i / 5 * math.pi * 0.62) - 0.0003 * x * x, -110 + 74 * k])
                w.part = "pages"
                w.plate(q, UP + np.array([-0.5 * e * math.cos(i / 5 * math.pi * 0.62), 0, 0]), [0, 0, 1], (57, 15, 68), W.BLUE)
                if i in (1, 2, 3, 4) and (i * 3 + k * 5) % 4:
                    w.part = "words"
                    w.plate(q - UP * 28 + np.array([0, 0, -8]), UP, [1, 0, 0], (11, 11, 44), BONE)


def build(w):
    bones(w)
    crowd(w)
    book(w)
    sleeve(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tips", "wrist", "bones", "words", "nobody", "spots", "fingers", "pages", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([330, 60, -1080], [120, 0, 0], 114),
    "hand": eye([900, 300, -760], [680, 40, 60], 100),
    "under": eye([-120, -960, -620], [0, -420, 40], 106),
    "book": eye([330, 1010, -420], [0, 720, 60], 96),
}
PARTS = {"nucleus": "Microscope", "membrane": "Museum", "cytoplasm": ("Catacomb", "clumps"), "sky": "Herons"}
FLORA = [
    {"species": "Spirogyra", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
    {"species": "Micrasterias", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 5), ("Koi", "Space", 4), ("Crab", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
