"""They were cut out of a book, and they had hatpins in.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadhatpinsin"
SEED = 2857
NAME = "There Are Fairies at the Bottom of the Garden"
DESCRIPTION = "There were two girls who kept coming home wet. They had been in the beck. And they said, well, we go to see the fairies. So they borrowed a camera, and they were gone for half an hour, and there was a picture. There she is with her chin on her hand and a flower in her hair, and there are four of them, dancing, right in front of her, with wings. And they have got very nice hair, haven't they, for fairies. It is quite the latest thing. It went up to London. There was a man who had thought of the cleverest detective that there ever was, and he looked at it through a magnifying glass, and he said that it was true. And then they could not say. He was so pleased, and he was so famous, and his son had been killed. So they did not say for sixty-six years. They were two old ladies. It was paper, and she could draw, and they had stuck them in the bank with hatpins. But the little one always said that the last picture was real."
SUBJECT = "The Cottingley Fairies, Elsie Wright and Frances Griffiths, photographs 1917, Arthur Conan Doyle, paper cut-outs, hatpins, hoax, beck, Midg camera"
ORIGIN = {
    "maker": "two girls with wet feet, a book, and a box of hatpins",
    "today": "she is trying not to laugh",
    "needs": "sixty-six years",
}
FAIRY, GIRL, GARDEN = W.TEAMS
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


def wing(w, root, out, up, n, long, dom):
    """One paper wing: rows that get wider and then narrower, all in one flat sheet."""
    side = W.unit(np.cross(n, out))
    k = 6
    for m in range(k):
        t = (m + 0.6) / k
        wide = long * 0.62 * math.sin(math.pi * min(1, t * 0.86 + 0.12))
        c = max(1, round(wide / 30))
        for j in range(c):
            v = (j - (c - 1) / 2) * wide / c
            w.part = "wing"
            w.plate(root + out * long * t + side * v, n, out, (wide / c * 0.92, 10, long / k * 0.92), W.BLUE if (0 < j < c - 1 or m in (2, 3)) and c > 1 else dom)


def fairy(w, c, u, f, k, dance, dom, pin=True):
    u, f = W.unit(u), W.unit(f)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    man(w, c, u, f, dom, k, ((0.35, 0.9 if dance else 0.2), (0.35, 0.2 if dance else 0.95)), stride=0.8 if dance else -0.8, part="fairy")
    for i in range(9):                                                       # a skirt
        g = math.tau * i / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "fairy"
        w.plate(c + (u * 62 + o * 34) * k, o + u * 0.5, u - o * 0.5, (25 * k, 9 * k, 40 * k), dom if i % 2 else W.BLUE)
    b = c + (u * 128 - f * 34) * k
    for e in (-1, 1):
        wing(w, b, W.unit(s * e + u * 0.75), u, f, 150 * k, dom)
        wing(w, b - u * 22 * k, W.unit(s * e - u * 0.35), u, f, 108 * k, dom)
    if pin:                                                                  # you can see it if you look
        for m in range(5):
            w.part = "pin"
            w.plate(c + (u * (-14 - 25 * m) - f * 16) * k, f, u, (10, 10, 23 * k), GARDEN)


def flower(w, c, r, dom, tall):
    for m in range(int(tall / 34)):
        w.part = "stalk"
        w.plate(c + UP * 34 * m, Z, UP, (13, 13, 31), GARDEN)
    h = c + UP * tall
    n = W.unit(np.array([0.0, 0.6, -0.8]))
    a, b = W.tangent_pair(n)
    w.part = "flower"
    for i in range(8):
        g = math.tau * i / 8
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(h + o * r, n + o * 0.3, o, (r * 0.66, 11, r * 1.15), dom)
    w.plate(h + n * 14, n, a, (r * 0.6, 14, r * 0.6), W.BLUE)


def build(w):
    low = -640.0
    man(w, np.array([-40.0, low - 200, -420.0]), UP, np.array([0.10, 0, -1.0]), GIRL, 2.75, ((0.55, 0.45), (0.7, -0.15)), part="girl")
    h = np.array([-40.0, low - 200 + 182 * 2.75, -420.0])                    # flowers in her hair
    for i in range(9):
        g = math.pi * (i + 0.5) / 9
        p = h + np.array([92 * math.cos(g), 92 * math.sin(g), -8.0])
        w.part = "flower"
        for k in range(5):
            b = math.tau * k / 5
            w.plate(p + np.array([15 * math.cos(b), 15 * math.sin(b), -14.0]), Z, [math.cos(b), math.sin(b), 0], (15, 11, 17), GARDEN if i % 2 else FAIRY)
        w.plate(p + np.array([0, 0, -24.0]), Z, UP, (12, 12, 12), W.BLUE)
    for k, x in enumerate((-430.0, -205.0, 185.0, 400.0)):                   # four of them, dancing, in front of her
        z = -760.0 + 0.00035 * x * x * 2.2
        fairy(w, np.array([x, low + 45 + (0, 46, 26, 60)[k], z]), UP + X * (0.12, -0.10, 0.14, -0.12)[k], np.array([(0.45, 0.2, -0.3, -0.5)[k], 0, -1.0]), (0.92, 0.86, 0.94, 0.88)[k], k % 2, FAIRY)
    for i in range(9):                                                       # and the ones that nobody has ever explained
        g = 1.1 + (math.tau - 2.2) * (i + 0.5) / 9
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * 800 + UP * (120 + 330 * math.sin(i * 2.1))
        fairy(w, p, UP + np.cross(UP, o) * 0.4 * math.sin(i * 3), o + np.cross(UP, o) * 0.4, 1.15, i % 2, FAIRY if i % 3 else GIRL, False)
    c = np.array([395.0, low + 20, 330.0])                                   # the camera is round the back, on three legs
    for x in range(-2, 3):
        for y in range(-2, 3):
            for z in (-1, 1):
                w.part = "camera"
                w.plate(c + np.array([33.0 * x, 220 + 33 * y, 62.0 * z]), Z, UP, (31, 12, 31), W.BLUE if max(abs(x), abs(y)) == 1 and z < 0 else GIRL)
    for x in (-1, 1):
        for y in range(-2, 3):
            w.plate(c + np.array([84.0 * x, 220 + 33 * y, 0]), X, UP, (110, 12, 31), GIRL)
    for m in range(3):
        g = math.tau * m / 3 + 0.5
        T.limb(w, [c + UP * 130, c + np.array([110 * math.cos(g), -60, 110 * math.sin(g)])], 11, W.BLUE, 27)
    man(w, c + np.array([20.0, -70.0, 230.0]), UP, np.array([-0.1, 0, -1.0]), GIRL, 1.35, ((0.8, 0.1), (0.8, 0.1)), hat=GARDEN, part="girl")
    for i in range(30):                                                      # the bank, and the beck
        g = i * W.GOLDEN
        r = 560 + 330 * ((i * 0.7549) % 1)
        p = np.array([r * math.sin(g), low - 66, -r * math.cos(g)])
        if abs(p[0]) < 540 and p[2] < -300 or not fits(p, 520, 1080):
            continue
        flower(w, p, 27 + 12 * ((i * 0.5698) % 1), (GARDEN, FAIRY, GIRL)[i % 3], 70 + 80 * ((i * 0.33) % 1))
    for i in range(640):
        g = i * W.GOLDEN
        r = 930 * math.sqrt((i + 0.5) / 640)
        x, z = r * math.sin(g), -r * math.cos(g)
        y = low - 88 + 26 * math.sin(x / 130) * math.cos(z / 150)
        beck = abs(x - 0.45 * z - 420 - 60 * math.sin(z / 110)) < 70
        p = np.array([x, y - (30 if beck else 0), z])
        if fits(p, 480, 1160):
            w.part = "beck" if beck else "grass"
            if beck:
                w.plate(p, UP, [0.45, 0, 1], (20, 11, 70), W.BLUE)
            else:
                w.plate(p, [math.cos(i), 0.2, math.sin(i)], UP, (15, 10, 38), GARDEN if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "girl", "pin", "fairy", "wing", "flower", "camera", "stalk", "beck", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1165], [0, -140, 0], 118),
    "dance": eye([80, -420, -1070], [-20, -520, -600], 100),
    "camera": eye([760, -160, 840], [160, -420, 200], 100),
    "above": eye([-300, 960, -560], [0, -180, -60], 108),
}
PARTS = {"nucleus": "Swordinstone", "membrane": "Comicpage", "cytoplasm": ("Butterfly", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
