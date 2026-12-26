"""A jar with two metals in it and some sour water, and somebody has found out why the frog kicked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thefrogkicked"
SEED = 2721
NAME = "The Frog Was Dead and It Kicked Him"
DESCRIPTION = "A disc of silver, a disc of zinc, and a piece of card that has been in salt water. And then again, and again, as high as it will go before it falls over. He put a wet finger on the top and a wet finger on the bottom and it bit him, and it went on biting him. Until then it had only ever come out of the sky, or off a cat, and gone at once. This one stayed. It had begun with a friend of his and a frog's leg, and they had not been able to agree whose electricity it was. It was not the frog's."
SUBJECT = "The first battery, Volta's pile of zinc and copper discs, and Galvani's twitching frog legs."
ORIGIN = {
    "maker": "a disagreement about a frog",
    "today": "still biting",
    "needs": "salt water, and a wet finger",
}
ZINC, CARD, SPARK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
LAYERS = 33
GAP = 52.0


def pile(w):
    """Silver, zinc, wet card, and again, as high as it will go before it falls over."""
    for a in range(LAYERS):
        y = GAP * (a - (LAYERS - 1) / 2)
        kind = a % 3
        lean = np.array([22 * math.sin(0.13 * a + 0.4), 0, 14 * math.sin(0.21 * a)])
        out = {0: 640, 1: 652, 2: 612}[kind] + 9 * math.sin(2.7 * a)
        rows = (out, out - 66) if abs(y) < 640 else (out, out - 66, out - 134, out - 205) if abs(y) < 800 else (out - 40, out - 106, out - 172, out - 240)
        for m, r in enumerate(rows):
            n = int(math.tau * r / 62)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n + 0.3 * a
                o = np.array([math.cos(f), 0, math.sin(f)])
                if o[2] < -0.62 and abs(y) < 470:                            # a slice left out at the front, to see in by
                    continue
                p = o * r + UP * y + lean
                if fits(p, 455, 1130):
                    w.part = ("silver", "zinc", "card")[kind]
                    w.plate(p, UP, o, (math.tau * r / n - 6, (7, 4.3, 3.7)[kind], 60), (W.BLUE, ZINC, CARD)[kind])


def rods(w):
    """Three glass rods to keep it up, on a wooden foot."""
    for q in range(3):
        f = math.pi / 2 + math.tau * q / 3
        o = np.array([math.cos(f), 0, math.sin(f)])
        for i in range(27):
            p = o * 735 + UP * (-690 + 54.0 * i)
            if fits(p, far=1130):
                w.part = "rod"
                w.plate(p, o, UP, (22, 22, 49), W.BLUE if i % 4 else CARD)


def wire(w):
    """A wire from the top and a wire from the bottom, and what happens where they nearly meet."""
    for s in (-1, 1):
        pts = []
        for i in range(30):
            t = i / 29
            f = -math.pi / 2 + s * 0 + (0.95 - 0.62 * t)
            r = 650 + 330 * math.sin(math.pi * min(1, 1.25 * t)) ** 0.8 * (1 - 0.35 * t)
            pts.append(np.array([r * math.cos(f), s * (890 * (1 - t) ** 0.8 + 62), r * math.sin(f)]))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            m = (a + b) / 2
            if fits(m, 470, 1135):
                d = W.unit(b - a)
                w.part = "wire"
                w.plate(m, W.tangent_pair(d)[0], d, (42, 42, np.linalg.norm(b - a) * 0.92), SPARK if i % 5 else W.BLUE)
        end = pts[-1]
    c = end * [1, 0, 1]
    for i, q in enumerate(W.fibonacci(60)):
        for k in range(2):
            p = c + q * (40 + 46 * k + 26 * ((i * 0.618) % 1))
            if fits(p, 470):
                w.part = "spark"
                w.plate(p, W.tangent_pair(q)[0], q, (18 - 5 * k, 18 - 5 * k, 36), SPARK)


def hand(w, c, s):
    """A wet finger, and it bit him."""
    p = lambda x, y, z: np.asarray(c, float) + np.array([x, s * y, z])
    w.part = "hand"
    T.limb(w, [p(0, 30, 0), p(30, 84, 0), p(110, 128, 10)], 21, SPARK, 27)
    T.limb(w, [p(110, 130, 10), p(230, 110, 26)], 50, SPARK, 30)
    for k in range(3):
        T.limb(w, [p(100, 118, -34 + 34 * k), p(56, 132 + 12 * k, -40 + 38 * k), p(88, 164, -40 + 38 * k)], 15, SPARK, 25)
    T.limb(w, [p(230, 110, 26), p(330, 60, 60)], 60, lambda k, n: W.BLUE if k == 0 else CARD, 32)


def frog(w):
    """The frog that it was not the electricity of, on a plate, kicking."""
    c = np.array([-810.0, 60.0, -430.0])
    n = W.unit([0.55, 0.42, -0.72])
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    p = lambda a, b, h=0.0: c + x * a + y * b + n * h
    for m, (r, k) in enumerate(((0, 1), (50, 7), (100, 13), (150, 19), (200, 25))):
        for i in range(k):
            f = math.tau * i / k
            w.part = "plate"
            q = p(r * math.cos(f), r * math.sin(f), -30 + (14 if m == 4 else 0))
            if fits(q, far=1140):
                w.plate(q, n, x * math.cos(f) + y * math.sin(f), (44, 9, 44), W.BLUE)
    w.part = "frog"
    T.limb(w, [p(0, 120, 20), p(0, 60, 30), p(0, -10, 22)], 46, SPARK, 28, lambda t: 0.6 + 0.6 * math.sin(math.pi * (0.2 + 0.65 * t)))
    for s in (-1, 1):
        T.ball(w, p(28 * s, 112, 58), 15, n, lambda o: ZINC, 14, 8)
        T.limb(w, [p(38 * s, 84, 16), p(92 * s, 60, 20), p(100 * s, 110, 14)], 15, SPARK, 24)
        T.limb(w, [p(28 * s, -10, 20), p(112 * s, -40 + 50 * (s > 0), 34)], 25, SPARK, 25)
        T.limb(w, [p(112 * s, -40 + 50 * (s > 0), 34), p((70 if s < 0 else 210) * s, -130 + 70 * (s > 0), 24)], 19, SPARK, 25)
        T.limb(w, [p((70 if s < 0 else 210) * s, -130 + 70 * (s > 0), 24), p((130 if s < 0 else 268) * s, -176 + 170 * (s > 0), 20)], 14, SPARK, 24)
        w.part = "frog"
    for k in range(3):
        for i in range(5):
            f = -0.5 + 0.25 * i
            w.part = "kick"
            q = p(290 + 24 * k + 20 * math.cos(f), 10 + 150 * math.sin(f), 16)
            if fits(q, far=1140):
                w.plate(q, n, -x * math.sin(f) + y * math.cos(f), (9, 9, 30), SPARK)


def cat(w):
    """And the cat, that was what people had to use before."""
    c = np.array([780.0, -330.0, 330.0])
    w.part = "cat"
    T.ball(w, c, 104, UP, lambda o: CARD, 33, 12, None, 1.2)
    h = c + np.array([-30.0, 176, -60])
    T.ball(w, h, 66, UP, lambda o: CARD, 27, 11)
    for s in (-1, 1):
        w.plate(h + np.array([36.0 * s, 70, 0]), [0, 0, -1], W.unit([0.3 * s, 1, 0]), (32, 14, 40), CARD)
        w.plate(h + np.array([24.0 * s, 10, -66]), [0, 0, -1], UP, (14, 10, 18), SPARK)
        T.limb(w, [c + np.array([44.0 * s, -60, -60]), c + np.array([48.0 * s, -140, -90])], 22, CARD, 26)
    for i, q in enumerate(W.fibonacci(90)):                                  # every hair of it on end
        p = c + q * 138 * [1, 1.15, 1]
        if fits(p, far=1140) and p[1] < h[1] - 50:
            w.part = "hair"
            w.plate(p, W.tangent_pair(q)[0], q, (6, 6, 34), W.BLUE if i % 3 else SPARK)


def build(w):
    frog(w)
    cat(w)
    hand(w, [120, 852, -180], 1)
    hand(w, [120, -852, -180], -1)
    wire(w)
    pile(w)
    rods(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "frog", "cat", "hand", "wire", "spark", "kick", "silver", "zinc", "card", "rod", "hair", "plate")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 120, -1130], [0, 0, 0], 112),
    "frog": eye([-600, 260, -900], [-800, 70, -430], 84),
    "slice": eye([120, 40, -900], [0, 0, 0], 104),
    "top": eye([-430, 960, -430], [120, 820, -60], 98),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Lightning", "cytoplasm": ("Croaking", "layers"), "sky": "Stillwater"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Eel", "Charge", 4), ("Moth", "Space", 3), ("Mouse", "Time", 3))]
HIVES = []
