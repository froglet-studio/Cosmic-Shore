"""It was the best of anybody's, and it was for sewing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewrotethenotes"
SEED = 2865
NAME = "She Said It Could Do a Tune"
DESCRIPTION = "There was a machine that was not there. Somebody had thought of it, and he had drawn it, and he had used up all of the money. It was going to do sums. And there was a young lady with a very bad father, a poet, and her mother had made her do nothing but sums, in case. She had to put somebody's piece about the machine into English. And she put in some notes of her own at the end, and the notes were three times as long. She said, it will not only do sums. If you could say a tune in numbers then it could do you a tune. It could do a picture. It would weave you sums, she said, the way that a loom does you leaves and flowers. And she wrote down how. You do this, and you do that, and you go back to here and you do it again. That was the very first one. There was nothing in the whole world to try it on. It was a hundred years. When they had made one they found that there was one mistake in it, and it was very likely the printer. She signed it with only the letters, so nobody would mind."
SUBJECT = "Ada Lovelace, first computer program, Note G, Bernoulli numbers, Analytical Engine, punched cards, Menabrea translation, algorithm loop, daughter of Lord Byron"
ORIGIN = {
    "maker": "a machine that was never made, and a lady who read the drawings",
    "today": "she has got as far as the letter G",
    "needs": "a hundred years",
}
CARDS, WHEELS, LADY = W.TEAMS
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

AXIS = W.unit(np.array([0.10, 0.93, -0.36]))
A = W.unit(np.cross(AXIS, Z))
B = np.cross(AXIS, A)


def way(t):
    """The way that the cards go: round and round and down, and at the end you go back to the start and do it again."""
    g = math.tau * 2.3 * t - 0.6
    r = 800 + 70 * math.cos(math.tau * t)
    return A * r * math.cos(g) + B * r * math.sin(g) + AXIS * (430 - 800 * t)


def build(w):
    n = 104
    for k in range(n):                                                       # cards, tied together with string, with the sum punched in them
        t = (k + 0.5) / n
        p = way(t)
        d = W.unit(way(t + 0.002) - p)
        o = W.unit(p - AXIS * (p @ AXIS))
        u = np.cross(d, o)
        o = np.cross(u, d)
        if not fits(p, 520, 1100):
            continue
        for x in range(3):
            for y in range(5):
                if (x * 5 + y * 3 + k * 7 + x * y) % 7 in (0, 3) and 0 < y < 4:
                    continue                                                 # a hole
                q = p + d * 31 * (x - 1) + u * 33 * (y - 2)
                if fits(q, 440, 1165):
                    w.part = "card"
                    w.plate(q, o, d, (30, 10, 28), CARDS if y in (0, 4) or k % 6 == 0 else W.BLUE)
        for e in (-1, 1):
            w.part = "string"
            w.plate(p + d * 53 + u * 52 * e, o, d, (10, 10, 13), W.BLUE)
    for i in range(9):                                                       # the machine, which was not there. It goes up in towers
        g = 1.30 + (math.tau - 2.60) * (i + 0.5) / 9
        o = np.array([math.sin(g), 0, -math.cos(g)])
        c = o * 610
        for m in range(11):
            y = -700 + 74 * m
            p = c + UP * y
            if np.linalg.norm(p) < 560:
                p = p + o * 0
            r = 74 if m % 3 else 86
            if not (fits(p - o * r, 440, 1165) and fits(p + o * r, 440, 1100)):
                continue
            teeth = 12
            for j in range(teeth):
                b = math.tau * j / teeth + 0.26 * (m % 2)
                q = np.array([math.cos(b), 0, math.sin(b)])
                w.part = "wheel"
                w.plate(p + q * r, q, UP, (math.tau * r / teeth * 0.6, 10, 34), WHEELS if j % 3 == 0 or m % 3 == 0 else W.BLUE)
                if j % 2 == 0:
                    w.plate(p + q * r * 0.52, UP, q, (20, 10, r * 0.55), W.BLUE)
            for j in range(4):
                b = math.tau * j / 4
                q = np.array([math.cos(b), 0, math.sin(b)])
                w.part = "post"
                w.plate(p + q * 13 + UP * 30, q, UP, (17, 9, 34), W.BLUE)
    f = W.unit(np.array([0.72, 0, -0.60]))                                   # there she is, writing down how
    c = np.array([-190.0, -905.0, -500.0])
    s = np.cross(UP, f)
    man(w, c, UP, f, LADY, 1.75, ((0.8, -0.05), (0.75, 0.1)), part="lady")
    for m in range(5):                                                       # in a good deal of skirt
        r = 62 + 22 * m
        for i in range(16):
            g = math.tau * i / 16
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "skirt"
            w.plate(c + o * r + UP * (174 - 36 * m), o + UP * 0.45, UP - o * 0.6, (math.tau * r / 16 * 0.92, 12, 40), LADY if m % 2 == 0 else W.BLUE)
    d = c + f * 190
    for x in range(-2, 3):
        for y in (-1, 0, 1):
            w.part = "desk"
            w.plate(d + s * 54 * x + f * 48 * y + UP * 192, UP, s, (45, 13, 50), W.BLUE if (x + y) % 2 else WHEELS)
    for x in (-1, 1):
        for y in (-1, 1):
            for m in range(4):
                w.plate(d + s * 118 * x + f * 60 * y + UP * (166 - 42 * m), f, UP, (17, 17, 39), WHEELS)
    for m in range(13):                                                      # and the notes, which were three times as long
        x = -20 - 0 * m
        p = d + s * 40 + f * (74 + 6 * m) + UP * (206 - 34 * max(0, m - 2))
        w.part = "notes"
        w.plate(p, UP if m < 3 else f, f if m < 3 else UP, (84, 10, 32), LADY if m % 3 == 1 else W.BLUE)
    for i in range(12):                                                      # it could do you a tune
        t = i / 11
        g = 0.25 + 2.6 * t
        p = np.array([math.cos(g + 0.3) * 640, 520 + 300 * math.sin(g) * 0.7, -560 * math.sin(g) * 0.55 - 160])
        p = p * (900 / np.linalg.norm(p))
        o = W.unit(-Z + p / 3000)
        for q in W.fibonacci(12):
            w.part = "tune"
            w.plate(p + q * np.array([32, 24, 20]), q, W.tangent_pair(q)[0], (24, 11, 24), LADY)
        for m in range(4):
            w.plate(p + np.array([28.0, 26 + 32 * m, 0]), Z, UP, (12, 12, 30), LADY)
        if i % 2:
            w.plate(p + np.array([48.0, 116.0, 0]), Z, X - UP * 0.5, (22, 12, 38), LADY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lady", "skirt", "desk", "notes", "tune", "card", "string", "wheel", "post")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 80, -1170], [0, -60, 0], 120),
    "lady": eye([120, -560, -1010], [-120, -760, -480], 84),
    "cards": eye([-820, 420, -700], [-300, 100, -200], 100),
    "towers": eye([200, 100, 1100], [0, -100, 300], 108),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Knitting", "cytoplasm": ("Note", "even"), "sky": "Neighbour"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
