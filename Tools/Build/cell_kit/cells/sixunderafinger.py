"""It is a story about a dog, and she is reading it in the dark, and she has got to the good part.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sixunderafinger"
SEED = 2770
NAME = "Six Is as Many as You Can Get Under a Finger"
DESCRIPTION = "There was a captain who thought of writing with bumps. He used twelve of them for a letter, and it was too many, you had to go looking for the rest of it. Then a boy of fifteen made it six. Six will go under the end of one finger all at once, so that you do not feel dots, you feel a T. He made them with a saddler's awl. He knew about those. There are little things like onions in the end of your finger, and they do not notice a bump at all, they notice it going past. So you have to keep moving. Her other hand has gone on ahead to find the next line. The light has been off for an hour, and nobody has told her to stop, because nobody can tell."
SUBJECT = "Braille, raised dots in cells of six read by a moving fingertip, a blind reader, touch corpuscles and nerves in the skin."
ORIGIN = {
    "maker": "a boy of fifteen, with an awl",
    "today": "she has got to the part with the river in it",
    "needs": "nobody to come up and check",
}
SKIN, NERVE, DOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TIP = np.array([470.0, -470.0, -400.0])
BACK = W.unit([0.42, 0.86, 0.26])
LETTERS = {"t": (2, 3, 4, 5), "h": (1, 2, 5), "e": (1, 5), "d": (1, 4, 5), "o": (1, 3, 5), "g": (1, 2, 4, 5), "s": (2, 3, 4), "w": (2, 4, 5, 6), "a": (1,), "m": (1, 3, 4), "r": (1, 2, 3, 5), "i": (2, 4), "v": (1, 2, 3, 6), " ": ()}
LINES = ("the dog", "swam a", "river to", "get home")


def page(x, z):
    """The page, which is a bit curled up at the edges."""
    y = -640 + 230 * (abs(x) / 1000) ** 2.4 + 90 * (abs(z) / 900) ** 3
    n = W.unit([-230 * 2.4 / 1000 * (abs(x) / 1000) ** 1.4 * (1 if x > 0 else -1), 1, -270 / 900 * (abs(z) / 900) ** 2 * (1 if z > 0 else -1)])
    return np.array([x, y, z]), n


def paper(w):
    for i in range(-15, 16):
        for j in range(-13, 14):
            p, n = page(66.0 * i, 66.0 * j)
            if fits(p, 470, 1150):
                w.part = "page"
                w.plate(p - n * 9, n, [0, 0, 1], (62, 10, 62), W.BLUE)


def dots(w):
    for row, line in enumerate(LINES):
        z = 590 - 372 * row
        for col, ch in enumerate(line):
            x = -770 + 226 * col
            for k in range(1, 7):
                px, pz = x + 88 * ((k - 1) // 3), z - 88 * ((k - 1) % 3)
                p, n = page(px, pz)
                if not fits(p, 490, 1120):
                    continue
                a, b = W.tangent_pair(n)
                if k in LETTERS[ch]:
                    for m, (r, h, c) in enumerate(((38, 15, 9), (24, 41, 6), (0, 53, 1))):
                        for i in range(c):
                            g = math.tau * i / c
                            o = a * math.cos(g) + b * math.sin(g)
                            w.part = "dot"
                            w.plate(p + o * r + n * h, W.unit(o * (1.0 if m == 0 else 0.6 if m == 1 else 0) + n * (0.35 + 0.5 * m)), np.cross(n, o) if m < 2 else a, (30, 16, 25) if m < 2 else (28, 16, 28), DOT)
                else:
                    w.part = "dot"
                    w.plate(p + n * 3, n, a, (15, 9, 15), W.BLUE)


def finger(w, tip, back, long, r, cut, dom):
    """A finger, standing on its end. cut: the near side has been left off, so that you can see how it does it."""
    f = W.unit(back)
    s = W.unit(np.cross(f, [0.35, 0.1, -1.0]))
    o0 = np.cross(s, f)
    if o0[2] > 0:
        o0, s = -o0, -s
    rows = int(long / 40)
    for m in range(rows):
        h = 40 * m + 10
        rr = r * (1 - max(0.0, 1 - h / (r * 1.15)) ** 2.2) ** 0.5 * (1 + 0.05 * math.cos(h / 74))
        n = max(5, int(math.tau * rr / 44))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = s * math.cos(g) + o0 * math.sin(g)
            if cut and math.sin(g) > 0.10 and h > 70:
                continue
            p = tip + f * h + o * rr
            q = W.unit(o - f * max(0.0, 1 - h / (r * 1.15)) * 1.3)
            if fits(p, 440, 1160):
                nail = math.sin(g) < -0.62 and 60 < h < 300
                w.part = "nail" if nail else "finger"
                w.plate(p + (q * 9 if nail else 0), q, f, (math.tau * rr / n - 3, 17 if nail else 6, 37), W.BLUE if nail or m % 6 == 5 else dom)
    if not cut:
        return
    for i in range(17):                                                      # the onions, just under the skin
        g = -0.5 + 0.0 * i
        x = (i % 5 - 2) * r * 0.36 + (r * 0.18 if (i // 5) % 2 else 0)
        h = 66 + 96 * (i // 5) + 0.16 * abs(x)
        c = tip + f * (h + 26) + s * x + o0 * (r * 0.18 - 30 * (i // 5))
        if abs(x) > r * 0.80 or not fits(c, 500, 1100):
            continue
        for m in range(5):
            u = -36 + 18 * m
            q = 36 * (1 - (u / 52) ** 2) ** 0.5
            for k in range(6):
                a = math.tau * k / 6 + 0.5 * m
                e = s * math.cos(a) + o0 * math.sin(a)
                w.part = "onion"
                w.plate(c + f * u + e * q, e, np.cross(f, e), (21, 15, 25), DOT if m % 2 else W.BLUE)
        last = c + f * 46
        for k in range(1, 26):                                               # and the thread that goes up from each
            t = k / 25
            hh = h + 72 + (long - h - 90) * t
            q = tip + f * hh + s * (x * (1 - t) ** 1.6 + 9 * math.sin(i + 9 * t) + 7 * (i % 5 - 2)) + o0 * ((r * 0.18 - 30 * (i // 5)) * (1 - t) + 8 * (i // 5 - 1))
            if fits(q, 450, 1150):
                w.part = "nerve"
                w.plate((q + last) / 2, o0, q - last, (19, 17, np.linalg.norm(q - last) - 2), NERVE)
            last = q


def build(w):
    dots(w)
    finger(w, TIP, BACK, 900, 226, True, SKIN)
    p, n = page(-690, -330)
    finger(w, p + n * 30, [-0.36, 0.90, 0.22], 640, 186, False, SKIN)
    paper(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "onion", "nerve", "nail", "dot", "finger", "page")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 420, -1080], [0, -160, 0], 114),
    "finger": eye([260, 60, -1130], [470, -220, -340], 88),
    "page": eye([-300, 700, -760], [0, -640, 60], 104),
    "far": eye([-700, 260, 820], [160, -240, 0], 106),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Longdog", "cytoplasm": ("Reading", "layers"), "sky": "Patchwork"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
