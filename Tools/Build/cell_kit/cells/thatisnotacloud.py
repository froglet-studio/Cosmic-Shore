"""It is a very little boat, and that is not a cloud.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatisnotacloud"
SEED = 2916
NAME = "He Thought That It Was the Sky Clearing Up"
DESCRIPTION = "Their ship had got squashed, and there were twenty two of them left on a beach, living under two boats. So six went to get somebody. It was eight hundred miles, and the boat was as long as three beds. The carpenter had made a lid for it, out of sledges and a bit of old tent, and he had filled in the holes with a seal and somebody's oil paints. They had to lie on the stones, inside, and the sleeping bags had gone all bald. And one of them had to find out where they were. He had to look at the sun, and there was only a sun four times. Two people had to hold on to him while he did it, and then he had to do the sums, and the book was so wet that the pages came off like cabbage. And if he was wrong by a bit then they would miss it, and after that there is nothing at all until you get to Africa. And one night the boss was steering, and he saw a white line, along the top of the dark. He said, it is all right, boys, it is clearing up. And then he looked at it. It was not the sky. It was the top of a wave. It took them all the way up it, and all the way down it, and they were still there, and they got the cups and they started baling. They got there. He went back for all the others, and he counted them from a long way off, and there were twenty two."
SUBJECT = "Voyage of the James Caird 1916, Ernest Shackleton, Frank Worsley sextant navigation, South Georgia, rogue wave, Elephant Island"
ORIGIN = {
    "maker": "three sledges, some old tent, a seal, and somebody's oil paints",
    "today": "the boss is steering, and he thinks that it is clearing up",
    "needs": "everybody to hold on",
}
SAIL, WOOD, SEA = W.TEAMS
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


def wave(x, t):
    """The one wave. t goes along it, from out here in front, down in the dip, up the back, and over the top."""
    k = 1 - 0.20 * (x / 900) ** 2
    pts = np.array([(-1000, -430), (-760, -575), (-470, -700), (-130, -735), (230, -655), (520, -430), (690, -100), (720, 250), (610, 560), (380, 760), (100, 850), (-150, 815), (-330, 700)], float)
    s = max(0.0, min(0.9999, t)) * (len(pts) - 1)
    i = int(s)
    u = s - i
    at = lambda j: pts[max(0, min(len(pts) - 1, j))]
    p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
    z, y = 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    z += 34 * math.sin(x / 170.0 + 2 * t)
    y += 16 * math.sin(x / 95.0 + 9 * t)
    return np.array([x, y * (k if y > -300 else 1), z])


def build(w):
    for i in range(-15, 16):                                                 # it took them all the way up it, and all the way down it
        x = 58.0 * i
        for j in range(52):
            t = (j + 0.5) / 52
            if t > 0.90 - 0.10 * (0.5 + 0.5 * math.sin(i * 1.9)):            # the top of it is in bits
                continue
            p, q, r = wave(x, t), wave(x, t + 0.009), wave(x + 8, t)
            n = np.cross(q - p, r - p)
            if not fits(p, 470, 1160):
                continue
            line = math.sin(23 * t - 0.5 * math.sin(x / 120.0) * 3) > 0.62
            w.part = "wave"
            w.plate(p, n, q - p, (52, 13 if t < 0.75 else 20, 43), SEA if t > 0.80 or line and t < 0.24 else WOOD if line and t < 0.50 else SAIL if line and t < 0.76 else W.BLUE)
    for i in range(330):                                                     # and it was white, all along the top
        s = (i * 0.7549) % 1
        v = (i * 0.5698) % 1
        x = -880 + 1760 * ((i * W.GOLDEN / math.tau) % 1)
        p = wave(x, 0.86 + 0.13 * s) + np.array([0, -150.0 * v * v * s, -170 * v * s]) + UP * 30 * math.sin(7 * i)
        if fits(p, 480, 1165):
            w.part = "spray"
            big = 1 - 0.6 * v
            w.plate(p, [math.sin(i), math.cos(2 * i), math.sin(3 * i)], W.tangent_pair(W.unit(np.array([math.sin(i), math.cos(2 * i), math.sin(3 * i)])))[0], (30 * big, 15, 30 * big), SEA if i % 4 == 0 else W.BLUE)
    c = np.array([0.0, -590.0, -560.0])                                      # it is as long as three beds
    f = W.unit(np.array([0.93, 0.17, -0.18]))
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    L, B = 285.0, 82.0
    for m in range(-7, 8):
        t = m / 7.6
        half = B * (1 - abs(t) ** 2.6)
        for e in (-1, 1):
            for k in range(3):
                out = half * (0.45 + 0.27 * k)
                p = c + f * L * t + s * e * out + u * (-46 + 31 * k + 26 * t * t)
                if fits(p, 440, 1168):
                    w.part = "boat"
                    w.plate(p, s * e - u * (0.75 - 0.25 * k), f, (32, 11, 37), WOOD if k != 1 else W.BLUE)
        if half > 24 and m != -4:                                            # the carpenter had made a lid for it
            w.part = "lid"
            w.plate(c + f * L * t + u * (36 + 26 * t * t), u, f, (half * 1.85, 10, 34), W.BLUE if m % 3 else WOOD)
    for x, high, wide in ((60.0, 300.0, 150.0), (-120.0, 200.0, 100.0)):
        foot = c + f * x + u * 40
        n = round(high / 36)
        for m in range(n):
            w.part = "mast"
            q = foot + u * (18 + 36 * m)
            if fits(q, 440, 1168):
                w.plate(q, f, u, (13, 13, 33), WOOD)
        for a in range(5):
            for b in range(5):
                v = (b + 0.5) / 5
                q = foot + u * high * (0.16 + 0.78 * v) + (f * ((a - 2) / 5) * wide * (1.15 - 0.55 * v) * 1.35) + s * (22 + 24 * math.cos((a - 2) * 0.7))
                if fits(q, 440, 1168):
                    w.part = "sail"
                    w.plate(q, s - f * 0.3 * (a - 2) / 2, u, (wide * (1.15 - 0.55 * v) * 0.25, 9, high * 0.145), SAIL)
    man(w, c - f * 205 + u * 44, u, f, SAIL, 0.74, ((0.6, 0.0), (0.1, -0.2)), hat=WOOD, part="boss")
    man(w, c - f * 20 + u * 42 + s * -26, u, -s, SAIL, 0.66, ((0.7, 0.9), (0.7, 0.8)), part="crew")
    man(w, c + f * 150 + u * 48 + s * -14, u, -s, SAIL, 0.62, ((0.6, -0.5), (0.6, -0.4)), part="crew")
    g = np.array([-600.0, 250.0, -720.0])                                    # there is always one of these
    for e in (-1, 1):
        for m in range(8):
            t = (m + 0.5) / 8
            q = g + X * e * 190 * t + UP * (64 * math.sin(2.3 * t)) + Z * 18 * t * t
            if fits(q, 440, 1168):
                w.part = "albatross"
                w.plate(q, UP - X * e * 0.55 * math.cos(2.3 * t), X * e, (46 * (1 - 0.62 * t), 9, 23), SAIL if m > 5 else W.BLUE)
    for m in range(6):
        w.part = "albatross"
        q = g + Z * (-62 + 25 * m)
        w.plate(q, UP, Z, ((17, 30, 36, 34, 25, 40)[m], (15, 26, 30, 28, 18, 8)[m], 23), WOOD if m == 0 else W.BLUE)
    for i in range(40):                                                      # behind it there are some stars, but only a few
        q = W.fibonacci(40)[i]
        if q[1] > 0.2 and q[2] < 0.3:
            w.part = "star"
            w.plate(q * 1130, q, W.tangent_pair(q)[0], (11, 11, 11), SAIL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "boss", "crew", "mast", "sail", "boat", "lid", "albatross", "star", "wave", "spray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1175], [0, -40, 0], 122),
    "boat": eye([-300, -380, -1090], [20, -500, -540], 84),
    "side": eye([1150, 60, -200], [0, 0, 0], 112),
    "top": eye([-360, 760, -800], [60, 520, 300], 108),
}
PARTS = {"nucleus": "Bigbrolly", "membrane": "Towpath", "cytoplasm": ("Stiffbreeze", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
