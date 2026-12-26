"""It is a very small ring, and it is a present.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "incaseitcomesinhandy"
SEED = 2793
NAME = "In Case It Comes in Handy"
DESCRIPTION = "One of them has got a tube out and has pulled the other one up close. They are not related. They only met just now. It has a spare ring, written all the way round on both sides, and it is letting one side of it go down the tube, and each of them will write in the missing half, and then they will both have one. It says how to take a certain medicine to pieces. It cost a lot to find out. Everybody who did not know it is dead. And here it is giving it away, to anybody, in the time that it takes you to eat your lunch, and that one will give it to the next one. The doctor said to finish the packet. Did you finish the packet?"
SUBJECT = "Bacterial conjugation, one bacterium passing antibiotic resistance to another on a plasmid through a pilus, horizontal gene transfer."
ORIGIN = {
    "maker": "somebody who survived, and does not know the other one at all",
    "today": "one side of it is half way down the tube",
    "needs": "about as long as it takes to eat your lunch",
}
GIVER, TAKER, WORDS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
MID = 765.0
R = 285.0
HALF = 260.0


def skin(w, e, dom):
    """One of them, with the front left off."""
    c = np.array([MID * e, 0.0, 30.0])
    for m in range(-13, 14):
        s = 40.0 * m
        y = max(-HALF, min(HALF, s))
        over = s - y
        a = min(math.pi / 2, abs(over) / R)
        r = R * math.cos(a)
        up = np.sign(over) * math.sin(a)
        n = max(5, int(math.tau * r / 42))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g) * math.cos(a), up, math.sin(g) * math.cos(a)])
            p = c + UP * y + o * R
            front = o[2] < -0.30 and abs(m) < 11
            if fits(p, 452, 1165) and not front:
                w.part = "skin"
                w.plate(p, o, np.cross(UP, o), (38, 4.5, math.tau * r / n - 3), W.BLUE if m % 4 == 0 else dom)
                if (i + 2 * m) % 5 == 0 and fits(p + o * 34, 452, 1165):       # short hairs
                    w.plate(p + o * 34, W.tangent_pair(o)[0], o, (8, 8, 44), dom)
            elif fits(p - o * 34, 452, 1165) and not front and m % 2 == 0:
                pass
    rng = np.random.default_rng(3 + e)
    for i in range(3):                                                       # its tails
        last = c + UP * (-HALF - R * 0.80) + np.array([70.0 * (i - 1), 30, 40])
        for k in range(16):
            p = last + np.array([-e * 15.0 + 26 * math.sin(0.9 * k + i), -9 - 9 * (i == 1), 34.0 + 0 * k])
            if fits(p, 460, 1165) and fits(last, 460, 1165):
                w.part = "tail"
                w.plate((p + last) / 2, UP, p - last, (11, 11, np.linalg.norm(p - last)), dom)
            last = p


def tangle(w, e, dom):
    """Its own words, which it is keeping. They go round and round and are never put away."""
    last = None
    for k in range(190):
        t = math.tau * k / 190
        p = np.array([MID * e + 122 * math.sin(5 * t) + 34 * math.sin(11 * t), -120 + 176 * math.sin(3 * t + 0.4) + 40 * math.cos(8 * t), 90 + 86 * math.cos(7 * t)])
        if last is not None and fits(p, 455, 1150):
            w.part = "tangle"
            w.plate((p + last) / 2, W.tangent_pair(W.unit(p - last))[0], p - last, (15, 13, np.linalg.norm(p - last)), dom if k % 5 else W.BLUE)
        last = p


def ring(w, c, n, r, both, part):
    """The present: a ring, written on both sides, or on one so far."""
    a = W.unit([1.0, 0.0, 0.35])
    b = W.unit([0.0, 1.0, 0.25])
    b = W.unit(b - a * (a @ b))
    z = np.cross(a, b)
    for i in range(n):
        g = math.tau * i / n
        o = a * math.cos(g) + b * math.sin(g)
        d = b * math.cos(g) - a * math.sin(g)
        for e in (-1, 1) if both else (1,):
            tw = 4 * g + (math.pi if e > 0 else 0)
            p = c + o * (r + 25 * math.cos(tw)) + z * 25 * math.sin(tw)
            w.part = part
            w.plate(p, o * math.cos(tw) + z * math.sin(tw), d + 0.45 * (z * math.cos(tw) - o * math.sin(tw)), (26, 24, math.tau * r / n + 5), WORDS if e > 0 else W.BLUE)
        if i % 2 == 0:
            tw = 4 * g
            m = o * math.cos(tw) + z * math.sin(tw)
            w.part = "rung"
            w.plate(c + o * r + (m * 9 if both else -m * 5), d, m, (11, 10, 30 if both else 18), WORDS if i % 4 else GIVER)


def tube(w):
    """The tube, from one to the other, across the front of the core, and one side of it going down."""
    pts = []
    for k in range(61):
        t = k / 60
        x = -500 + 1000 * t
        y = 265 + 70 * math.sin(math.pi * t)
        z = -60 - 520 * math.sin(math.pi * t) ** 0.8
        pts.append(np.array([x, y, z]))
    for k in range(60):
        a, b = pts[k], pts[k + 1]
        d = W.unit(b - a)
        s, u = W.tangent_pair(d)
        for i in range(12):
            g = math.tau * i / 12 + 0.26 * k
            o = s * math.cos(g) + u * math.sin(g)
            c = (a + b) / 2 + o * 64
            open_ = o[2] < -0.25 and 5 < k < 55
            if fits(c, 440, 1165) and not open_:
                w.part = "tube"
                w.plate(c, o, d, (31, 7, np.linalg.norm(b - a) - 1), GIVER if (i + k) % 4 else W.BLUE)
        if k % 6 == 0:
            for i in range(16):
                g = math.tau * i / 16
                o = s * math.cos(g) + u * math.sin(g)
                c = a + o * 78
                if fits(c, 440, 1165):
                    w.part = "tube"
                    w.plate(c, o, np.cross(d, o), (17, 14, 29), GIVER)
        if k < 50:                                                           # the words
            for j in range(2):
                p = a + (b - a) * (0.25 + 0.5 * j)
                g = 0.9 * (k + 0.5 * j)
                o = s * math.cos(g) + u * math.sin(g)
                w.part = "words"
                w.plate(p + o * 22, o, d, (27, 24, np.linalg.norm(b - a) * 0.5 + 6), WORDS)
                w.part = "rung"
                w.plate(p + o * 2, d, o, (10, 9, 22), WORDS if (k + j) % 3 else TAKER)


def pills(w):
    """The medicine. Some of it has been taken to pieces already."""
    rng = np.random.default_rng(14)
    put = []
    for _ in range(4000):
        p = W.unit(rng.normal(size=3)) * rng.uniform(540, 1060)
        if (abs(abs(p[0]) - MID) < 370 and abs(p[1]) < 590 and abs(p[2]) < 380) or p[2] < -120 or any(np.linalg.norm(p - q) < 330 for q in put):
            continue
        put.append(p)
        d = W.unit(rng.normal(size=3))
        broken = p[0] < 60
        for half in (-1, 1):
            c = p + d * half * (44 if broken else 21)
            turn = W.unit(d + 0.6 * half * W.tangent_pair(d)[0]) if broken else d
            s, u = W.tangent_pair(turn)
            for m in range(4):
                r = (30, 30, 25, 13)[m]
                for i in range((9, 9, 8, 4)[m]):
                    g = math.tau * i / (9, 9, 8, 4)[m]
                    o = s * math.cos(g) + u * math.sin(g)
                    q = c + turn * half * (20 * m) + o * r
                    if fits(q, 460, 1150):
                        w.part = "pill"
                        w.plate(q, o + turn * half * (m > 1) * (m - 1), turn, (math.tau * r / (9, 9, 8, 4)[m] - 1, 9, 19), W.BLUE if half > 0 else WORDS)


def build(w):
    tube(w)
    ring(w, np.array([-MID, 195.0, -70]), 46, 128, True, "ring")
    ring(w, np.array([MID, 195.0, -70]), 46, 128, False, "ring")
    tangle(w, -1, GIVER)
    tangle(w, 1, TAKER)
    skin(w, -1, GIVER)
    skin(w, 1, TAKER)
    pills(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "words", "ring", "rung", "tube", "tangle", "skin", "tail", "pill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1168], [0, 20, 0], 118),
    "giver": eye([-420, 260, -1080], [-640, 60, 0], 96),
    "taker": eye([460, 300, -1060], [620, 80, 0], 96),
    "above": eye([80, 1090, -420], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Tendrils", "cytoplasm": ("Snowflake", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
