"""It was in the water all the time, and it was only lime.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "washyourhands"
SEED = 2854
NAME = "Would You Mind Washing Your Hands"
DESCRIPTION = "There were two wards for having babies in, one on each side of the hall. And the ladies used to beg to go in the other one. They would go down on their knees. They would have it in the street sooner. Nobody could say why, and they had looked at everything, they had even told the priest not to ring his bell. In the one there were midwives. In the other there were doctors, and very clever ones, and the doctors came straight up from the cellar where they cut up the dead. They wiped them on their coats. So he put a basin beside the door. That was all it was, it was a basin, with something in it that stung, and he stood there. And it stopped. It stopped the same month. You would think that they would have carried him round the town. But if he was right then it had been them. So they said that a gentleman's hands are clean, and they sent him away, and they moved the basin. He used to stop people in the street and tell them. It is twenty seconds. You can sing something."
SUBJECT = "Ignaz Semmelweis, handwashing, childbed fever, Vienna General Hospital 1847, chlorinated lime, two maternity wards, midwives and doctors, germ theory"
ORIGIN = {
    "maker": "a doctor who had counted, and a basin that stung",
    "today": "somebody has been asked, and is doing it",
    "needs": "twenty seconds, and something to sing",
}
SKIN, WATER, WARD = W.TEAMS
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


def hand(w, e):
    """One great hand, standing up beside the core with the palm in. e is which side."""
    c = np.array([610.0 * e, -120.0, 40.0])
    n = W.unit(np.array([-0.74 * e, 0.0, -0.67]))                             # the way that the palm looks
    u = W.unit(np.array([-0.16 * e, 0.98, 0.0]))
    u = W.unit(u - n * (u @ n))
    s = np.cross(u, n) * e                                                   # towards you, on both hands
    for x in range(-3, 4):
        for y in range(-3, 4):
            for side in (-1, 1):
                dish = 26 * (1 - (x / 3.6) ** 2) * (1 - (y / 3.8) ** 2)
                p = c + s * 45 * x + u * 46 * y + n * (side * (34 + 0.6 * dish) - (dish if side > 0 else 0))
                if fits(p, 440, 1165):
                    w.part = "palm"
                    w.plate(p, n * side + s * 0.07 * x, u, (42, 13, 43), W.BLUE if side > 0 and (y in (0, 1) and x < 2 or x + y == -2) else SKIN)
        for side in (0,):
            for y in range(-3, 4):
                if abs(x) == 3:
                    w.plate(c + s * 45 * (x + 0.55 * np.sign(x)) + u * 46 * y, s, u, (62, 12, 43), SKIN)
    for j in range(4):                                                       # four fingers, coming over the top
        x = (-2.55 + 1.7 * j) * 45
        long = (205, 245, 230, 165)[j]
        a = c + s * x + u * 172
        b = a + u * long * 0.5 + n * long * 0.10
        d = b + u * long * 0.36 + n * long * 0.34
        g = d + u * long * 0.12 + n * long * 0.34
        pts = [q for q in (a, b, d, g) if np.linalg.norm(q) < 1130 and np.linalg.norm(q) > 480]
        w.part = "finger"
        T.limb(w, pts, 36 - 2 * abs(j - 1.5), SKIN, 33)
        w.part = "nail"
        w.plate(pts[-1] - n * 40 + u * 12, -n, u, (38, 13, 40), W.BLUE)
    w.part = "thumb"
    T.limb(w, [c + s * 150 - u * 90, c + s * 235 - u * 5 + n * 20, c + s * 262 + u * 90 + n * 55], 37, SKIN, 33)
    for m in range(5):                                                       # his cuff
        for i in range(16):
            g = math.tau * i / 16
            q = s * math.cos(g) * 150 + n * math.sin(g) * 78
            p = c - u * (190 + 45 * m) + q
            if fits(p, 440, 1165):
                w.part = "cuff"
                w.plate(p, q, u, (58, 13, 42), WARD if m > 1 else W.BLUE)


def build(w):
    for e in (-1, 1):
        hand(w, e)
    for i in range(44):                                                      # the basin
        g = math.tau * i / 44
        o = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(6):
            a = 0.24 + 0.22 * m
            r, y = 600 * math.sin(a) ** 0.8, -560 - 330 * math.cos(a) ** 1.0
            p = o * r + UP * y
            if (m < 2 and i % 2) or not fits(p, 470, 1160):
                continue
            w.part = "basin"
            w.plate(p, -o * math.sin(a) + UP * math.cos(a), o * math.cos(a) + UP * math.sin(a), (math.tau * r / (22 if m < 2 else 44) * 0.94, 12, 112), WATER if m == 5 else W.BLUE)
        w.part = "basin"
        w.plate(o * 632 - UP * 440, UP, np.cross(UP, o), (74, 22, math.tau * 632 / 44 * 0.95), WATER if i % 2 else W.BLUE)
    for i in range(330):                                                     # the water, with the light on it
        g = i * W.GOLDEN
        r = 545 * math.sqrt((i + 0.5) / 330)
        p = np.array([r * math.cos(g), -548 + 13 * math.sin(r / 31), r * math.sin(g)])
        w.part = "water"
        w.plate(p, UP, [math.sin(g), 0, -math.cos(g)], (18, 11, 46), WATER if i % 3 else W.BLUE)
    for i in range(7):                                                       # and the water that is coming down
        for m in range(11):
            g = math.tau * i / 7
            p = np.array([26 * math.cos(g), 470.0 + 48 * m, 26 * math.sin(g)])
            if fits(p, 440, 1165):
                w.part = "tap"
                w.plate(p, [math.cos(g), 0, math.sin(g)], UP, (19, 11, 43), WATER if m < 7 else WARD)
    for i in range(46):                                                      # bubbles
        q = W.fibonacci(46)[i]
        p = q * (560 + 330 * ((i * 0.7549) % 1))
        if q[1] < -0.35 or (abs(p[0]) > 440 and p[2] < -60):
            continue
        r = 24 + 26 * ((i * 0.5698) % 1)
        for k in W.fibonacci(12):
            w.part = "bubble"
            w.plate(p + k * r, k, W.tangent_pair(k)[0], (r * 0.62, 9, r * 0.62), WATER if k[1] > 0.5 else W.BLUE)
    for e in (-1, 1):                                                        # the two wards. Look how many are up, on this side
        for k in range(5):
            g = math.pi + e * (0.30 + 0.27 * k)
            o = np.array([math.sin(g), 0, -math.cos(g)])
            t = np.cross(UP, o)
            c = o * 930 - UP * 130
            for x in range(4):
                w.part = "bed"
                w.plate(c + o * (44 * x - 66), UP, o, (112, 18, 41), W.BLUE if x else WARD)
            for x in (-90, 90):
                for y in range(3):
                    w.part = "bed"
                    w.plate(c + o * x + UP * (34 * y - 20), o, UP, (112, 12, 31), WARD)
            if e > 0 or k == 2:
                man(w, c + t * 116 - UP * 34, UP, -o, WATER if k % 2 else WARD, 1.05, ((0.5, 0.4), (0.5, 0.4)), hat=W.BLUE, part="mother")
            else:
                T.limb(w, [c + UP * 34 - o * 52, c + UP * 38 + o * 30], 22, W.BLUE, 26)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nail", "palm", "finger", "thumb", "cuff", "tap", "mother", "bed", "bubble", "basin", "water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1165], [0, -60, 0], 118),
    "palm": eye([-60, 260, -1060], [560, -20, -300], 92),
    "wards": eye([0, 240, 1120], [0, -200, 200], 112),
    "above": eye([60, 1080, -400], [0, -220, -60], 108),
}
PARTS = {"nucleus": "Hands", "membrane": "Hewashesyoudry", "cytoplasm": ("Bubbles", "even"), "sky": "Shallows"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
