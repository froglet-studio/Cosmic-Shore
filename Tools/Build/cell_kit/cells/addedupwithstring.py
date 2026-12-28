"""It is the Moon, and the Sun, and all of the others, added up with a bit of string.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "addedupwithstring"
SEED = 2884
NAME = "It Knows What Time You Can Paddle"
DESCRIPTION = "The sea goes up and down, because of the Moon. And because of the Sun, only not so much. And because the Moon is not always as far off, and because it leans over, and because the bay is a funny shape. There are about thirty reasons. Every one of them only goes round and round, it is very simple, but they are all at different speeds. So a man got thirty wheels. He gave a wheel to every reason, a big one if it mattered. And he hung a pulley on each of them, so it goes up and down. And there is one long string, and it goes over that one and under this one, over and under, all the way along, and there is a pen on the end. So whatever they are doing, the string adds it up. You wind the handle, and it draws you next year. It took it four hours to do a year for one harbour, and before that it was people, and it was months. They kept it in a big room by the sea. One time somebody sent them some numbers and would not say where it was. It was a beach. They had to know what day the water would be just right, very early, with a moon. They wound and they wound, and they did not tell anybody."
SUBJECT = "Tide-predicting machine, Lord Kelvin 1872, pulleys and one wire summing harmonic constituents, Arthur Doodson in Liverpool, D-Day tides 1944, analogue computer"
ORIGIN = {
    "maker": "thirty wheels, one string, and a pen",
    "today": "it has got as far as the sixth of June",
    "needs": "somebody to wind it, and not tell anybody",
}
WHEEL, STRING, INK = W.TEAMS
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

DEPTH = 330.0


def ring(w, c, r, dom, part, wide=24, step=36, spokes=5, turn=0.0, every=3):
    k = max(9, round(math.tau * r / step))
    for i in range(k):
        g = math.tau * i / k + turn
        o = X * math.cos(g) + UP * math.sin(g)
        if fits(c + o * r, 430, 1172):
            w.part = part
            w.plate(c + o * r, o, np.cross(Z, o), (wide, 14, math.tau * r / k * 0.92), dom if i % every else W.BLUE)
    for i in range(spokes):
        g = math.tau * i / spokes + turn
        o = X * math.cos(g) + UP * math.sin(g)
        if r > 40 and fits(c + o * r * 0.5, 430, 1172):
            w.part = part
            w.plate(c + o * r * 0.5, Z, o, (13, 12, r * 0.74), W.BLUE)


def tide(t):
    """Twice a day, and twice a month it is a big one."""
    return 62 * math.cos(t) + 27 * math.cos(1.035 * t * 1.0 + 0.5) * 1.0 + 25 * math.cos(1.12 * t + 1.0) + 17 * math.cos(0.52 * t + 2.0) + 12 * math.cos(0.48 * t)


def build(w):
    big = [168, 120, 96, 140, 82, 66, 104, 74, 58, 88]
    xs = [-870, -640, -425, -190, 40, 240, 435, 640, 800, 930]
    pul = []
    for row, y0 in ((1, 640.0), (-1, -330.0)):                               # a wheel for every reason, and a big one if it matters
        for i, (x, r) in enumerate(zip(xs, big if row > 0 else big[::-1])):
            y = y0 - (0.00030 * x * x if row > 0 else -0.00012 * x * x)
            c = np.array([x, y, DEPTH])
            if not fits(c, 430, 1120):
                continue
            turn = 1.3 * i + row
            ring(w, c, r * 0.86, WHEEL, "wheel", 27, 34, 5, turn)
            crank = c + (X * math.cos(turn) + UP * math.sin(turn)) * r * 0.55 - Z * 46      # each of them has got a crank, and a pulley hung on it
            for m in range(3):
                w.part = "crank"
                w.plate(c * (1 - m / 2) + (crank + Z * 46) * (m / 2) - Z * 30, Z, X * math.cos(turn) + UP * math.sin(turn), (19, 15, 24), WHEEL)
            q = np.array([crank[0], crank[1] - row * (r * 0.4 + 82), DEPTH - 84])
            for m in range(5):
                t = (m + 0.5) / 5
                p = crank * (1 - t) + q * t
                if fits(p, 430, 1172):
                    w.part = "crank"
                    w.plate(p, Z, q - crank, (13, 12, np.linalg.norm(q - crank) / 5 * 0.9), W.BLUE)
            if fits(q, 470, 1120):
                ring(w, q, 44, INK, "pulley", 22, 26, 0, 0, 4)
                pul.append((q, row))
    pul.sort(key=lambda a: a[0][0])
    pts = [np.array([-1010.0, -120.0, DEPTH - 84])]                          # one long string, over that one and under this one, all the way along
    for q, row in pul:
        for a in (0.80, 0.4, 0.0, -0.4, -0.80):
            pts.append(q + np.array([-54 * math.sin(a), 54 * row * math.cos(a), 0]))
    end = np.array([1010.0, -240.0, DEPTH - 120])
    pts += [end, np.array([900.0, -640.0, -60.0]), np.array([250.0, -560.0, -430.0])]
    for a, b in zip(pts, pts[1:]):
        L = np.linalg.norm(b - a)
        k = max(1, round(L / 46))
        for m in range(k):
            p = a + (b - a) * (m + 0.5) / k
            if fits(p, 425, 1172):
                w.part = "string"
                w.plate(p, W.tangent_pair(W.unit(b - a))[1], b - a, (12, 12, L / k * 0.93), STRING)
    for x in range(-13, 14):                                                 # the paper. It has been going for hours, and it goes right on over the floor
        for m in range(17):
            t = m / 16
            z = 60 - 900 * t
            y = -545 - 60 * math.sin(math.pi * t) - 150 * t * t
            y2 = -545 - 60 * math.sin(math.pi * (t + 0.01)) - 150 * (t + 0.01) ** 2
            p = np.array([42.0 * x, y, z])
            if fits(p, 430, 1172):
                w.part = "paper"
                w.plate(p, np.cross([0, y2 - y, -9.0], X) * -1 if np.cross([0, y2 - y, -9.0], X)[1] < 0 else np.cross([0, y2 - y, -9.0], X), X, (51, 9, 39), W.BLUE)
    for line in range(5):                                                    # every line of it is a week. It has got to be very early, with a moon
        last = None
        for i in range(120):
            u = i / 119
            x = -510 + 1020 * u
            t = 0.11 + 0.19 * line - 0.00078 * tide(u * 40 + line * 9)
            z = 60 - 900 * t
            p = np.array([x, -545 - 60 * math.sin(math.pi * t) - 150 * t * t + 17, z])
            if last is not None:
                d = p - last
                if fits(p, 430, 1172):
                    w.part = "ink"
                    L = np.linalg.norm(d)
                    k = max(1, round(L / 38))
                    for j in range(k):
                        w.plate(last + d * (j + 0.5) / k, UP, d, (13, 12, L / k * 0.9), INK)
            last = p
    for m in range(7):                                                       # the pen
        w.part = "pen"
        w.plate(np.array([250.0, -560.0, -430.0]) + np.array([3.0 * m, 26.0 * m - 40, 9 * m]), Z, [0.1, 1, 0.3], (14 + 4 * min(m, 3), 14 + 4 * min(m, 3), 25), STRING if m else INK)
    for e in (-1, 1):                                                        # what it is all hung on
        for m in range(17):
            p = np.array([985.0 * e, -440.0 + 54 * m, DEPTH + 60])
            if fits(p, 430, 1172):
                w.part = "frame"
                w.plate(p, Z, UP, (44, 34, 51), WHEEL if m % 4 == 0 else W.BLUE)
    for y in (820, -520):
        for x in range(-13, 14):
            p = np.array([66.0 * x, y - (0.00042 * (66 * x) ** 2 if y > 0 else 0), DEPTH + 60])
            if fits(p, 430, 1172):
                w.part = "frame"
                w.plate(p, Z, X, (44, 34, 62), WHEEL if x % 4 == 0 else W.BLUE)
    man(w, np.array([-660.0, -800.0, -330.0]), UP, np.array([0.9, 0, 0.2]), STRING, 1.6, ((0.8, 0.1), (0.7, 0.5)), part="man")       # they wound, and they wound
    c = np.array([-560.0, -590.0, -290.0])
    ring(w, c, 92, STRING, "handle", 24, 32, 6)
    for m in range(4):
        w.part = "handle"
        w.plate(c + np.array([0, 92.0, -24 - 25 * m]), UP, Z, (22, 22, 23), STRING)
    man(w, np.array([680.0, -800.0, -360.0]), UP, np.array([-0.9, 0, -0.2]), STRING, 1.5, ((0.5, 0.1), (0.3, 1.0)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pen", "string", "pulley", "ink", "crank", "wheel", "man", "handle", "frame", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -70, 0], 122),
    "paper": eye([-260, -160, -1100], [40, -620, -340], 92),
    "wheels": eye([-760, 420, -820], [-420, 260, 330], 104),
    "back": eye([260, 160, 1130], [0, 0, 300], 112),
}
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Ammonites", "cytoplasm": ("Tideline", "beads"), "sky": "Allintogether"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
