"""There were forty thousand of them, and there was a hymn.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "afuneralforpizza"
SEED = 2943
NAME = "Mushroom, Mostly"
DESCRIPTION = "Somebody said that there was something wrong with the mushrooms. And a man had just made a lot of pizzas, and they had all got mushrooms on, and they were all frozen. There were nearly thirty thousand. He could not sell them. So he had a hole dug, and it was as deep as three men, and he asked everybody to come. The governor came. He did a speech. And the lorries backed up, one after another, and they tipped them in, and they all slid down. And then he put some flowers on. And then he gave everybody some pizza. And it turned out there was nothing wrong with the mushrooms. It was the mice."
SUBJECT = "The Great Michigan Pizza Funeral, 1973: tens of thousands of frozen mushroom pizzas tipped from lorries into a pit with a ceremony by Mario Fabbrini"
ORIGIN = {
    "maker": "a man called Mario, who did not want any trouble",
    "today": "they have dug the hole, and the governor has done his speech",
    "needs": "everybody to take their hat off, and then to have a slice",
}
EARTH, MUSHROOMS, CRUST = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def pizza(w, c, n, r, part, k=0, gone=None):
    """A small one. It has got six slices, and a crust, and it is mostly mushrooms."""
    n = W.unit(n)
    x, y = W.tangent_pair(n)
    for m in range(max(1, round(r / 44))):
        a = r * (m + 0.5) / round(r / 44)
        q = max(5, round(math.tau * a / 46))
        edge = m == round(r / 44) - 1
        for i in range(q):
            g = math.tau * (i + 0.5 * (m % 2)) / q
            o = x * math.cos(g) + y * math.sin(g)
            bit = (i * 3 + m * 5 + k) % 7 in (1, 4) and not edge
            fill(w, c + o * a + n * (5 if edge else 0), n, o, (math.tau * a / q * 0.86, 24 if edge else 13, 39), CRUST if not bit else MUSHROOMS, part)


def build(w):
    n = W.unit(np.array([0.24, 0.80, -0.55]))                                # the last one. It goes right round the middle of the world
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    gap = (4.62, 5.42)                                                       # somebody has had a slice
    for m in range(11):
        r = 452.0 + 47 * m
        q = round(math.tau * r / 50)
        for i in range(q):
            g = math.tau * (i + 0.5 * (m % 2)) / q
            out = 0.0
            if gap[0] < g < gap[1]:
                out = 150.0
            if abs(g - gap[0]) < 0.035 or abs(g - gap[1]) < 0.035:
                continue
            h = 0.5 * (gap[0] + gap[1])
            o = x * math.cos(g) + y * math.sin(g)
            d = x * math.cos(h) + y * math.sin(h)
            p = o * r + d * out - n * 0.35 * out + n * (12 if m > 8 else 0)
            dom = CRUST if m > 8 or m < 1 else CRUST if (i * 5 + m * 3) % 11 < 9 else W.BLUE
            fill(w, p, n, o, (math.tau * r / q * 0.9, 30 if m > 8 else 10, 42), dom, "pizza", 440)
    for k in range(30):                                                      # mushrooms. You can see that they are, they have got the stalk on
        g = k * W.GOLDEN
        if gap[0] - 0.12 < g % math.tau < gap[1] + 0.12:
            continue
        r = 520 + 300 * ((k * 0.7549) % 1)
        o = x * math.cos(g) + y * math.sin(g)
        t = np.cross(n, o)
        c = o * r + n * 27
        for i in range(-2, 3):
            a = 0.62 * i
            fill(w, c + t * 50 * math.sin(a) + o * 50 * math.cos(a) - o * 10, n, t * math.cos(a) - o * math.sin(a), (29, 19, 27), MUSHROOMS, "mushroom")
        for i in range(2):
            fill(w, c - o * (5 + 27 * i), n, o, (24 - 3 * i, 19, 24), MUSHROOMS, "mushroom")
    for s in (0, 1):                                                         # it is still on by the cheese
        g = gap[s]
        o = x * math.cos(g) + y * math.sin(g)
        h = 0.5 * (gap[0] + gap[1])
        d = x * math.cos(h) + y * math.sin(h)
        for i in range(5):
            a = o * (560 + 62.0 * i)
            for m in range(3):
                fill(w, a + (d * 150 - n * 52) * (m + 0.5) / 3 - UP * 20 * math.sin(math.pi * (m + 0.5) / 3), n, d, (15 - 3 * (m == 1), 11, 44), W.BLUE, "cheese")
    for m in range(9):                                                       # the hole, in steps
        r = 560 + 62.0 * m
        yy = -1010 + 58 * m
        q = round(math.tau * r / 66)
        for i in range(q):
            g = math.tau * (i + 0.5 * (m % 2)) / q
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * r + UP * yy, UP, o, (math.tau * r / q * 0.88, 13, 56), EARTH if (i * 3 + m) % 9 else W.BLUE, "hole")
            if m < 8:
                fill(w, o * (r + 33) + UP * (yy + 30), -o, UP, (math.tau * r / q * 0.88, 11, 36), EARTH, "hole")
    k = 0
    for i in range(74):                                                      # and here they come, in a sort of slide
        s = i % 3
        t = (i // 3) / 24
        g = (-2.25, -0.80, 1.5)[s] + 1.25 * t
        r = 1030 - 640 * t
        yy = -470 - 400 * t + 40 * math.sin(9 * t) * (1 - t)
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = o * r + UP * yy + UP * 34
        if fits(p, 560, 1090):
            pizza(w, p, UP + o * -0.7 + np.array([math.sin(5 * i), 0, math.cos(3 * i)]) * 0.4, 68, "frozen pizza", i)
    for k, g in enumerate((-2.42, -0.72, 1.4)):                              # lorries, with their backs up
        o, t = np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)])
        c = o * 960 - UP * 420
        up = W.unit(UP + o * -0.55)
        ax = np.cross(t, up) * (1 if np.cross(t, up) @ o > 0 else -1)
        for i in range(-2, 3):
            for m in range(3):
                for e in (-1, 1):
                    fill(w, c + ax * 46 * i + up * (50 + 45 * m) + t * e * 80, t * e, ax, (41, 13, 42), MUSHROOMS, "lorry")
            for e in (-1, 0, 1):
                fill(w, c + ax * 46 * i + up * 190 + t * e * 52, up, ax, (48, 13, 42), MUSHROOMS, "lorry")
                fill(w, c + ax * 46 * i + up * 22 + t * e * 52, up, ax, (48, 13, 42), MUSHROOMS, "lorry")
    c = np.array([-40.0, -470, -960])                                         # him, saying a few words
    for m in range(3):
        for i in range(-1, 2):
            fill(w, c + np.array([44.0 * i, -20 - 40.0 * m, 0]), -Z, UP, (40, 34, 36), CRUST, "box")
    man(w, c + UP * 4 + Z * 0, UP, Z * 1.0 + X * 0.2, MUSHROOMS, 1.0, ((0.5, 0.9), (0.4, 0.1)), part="governor")
    for k in range(18):                                                      # and flowers. They were red ones and white ones
        g = -1.571 + (k - 8.5) * 0.085
        if abs(k - 8.5) < 2:
            continue
        o = np.array([math.cos(g), 0, math.sin(g)])
        c = o * 1000 - UP * (470 + 0)
        T.limb(w, [c, c + UP * 40, c + UP * 82], 7, EARTH, 36)
        for i in range(6):
            a = math.tau * i / 6
            q = np.array([math.cos(a), 0, math.sin(a)])
            fill(w, c + UP * 104 + q * 22, UP + q * 0.7, q, (19, 10, 26), CRUST if k % 2 else MUSHROOMS, "flower")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "governor", "box", "flower", "mushroom", "cheese", "pizza", "lorry", "limb", "frozen pizza", "hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -40, 0], 118),
    "slice": eye([-500, 560, -900], [60, 40, -200], 100),
    "lorry": eye([180, -120, -1100], [640, -480, -560], 92),
    "hole": eye([-300, -300, 1080], [80, -640, 60], 104),
}
PARTS = {"nucleus": "Mowing", "membrane": "Notsomuchmustard", "cytoplasm": ("Toadcap", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StagBeetle", "Charge", 4), ("Mantid", "Space", 4), ("Shieldbug", "Mass", 4), ("MoleCricket", "Time", 4), ("Rootvole", "Time", 3))]
HIVES = []
