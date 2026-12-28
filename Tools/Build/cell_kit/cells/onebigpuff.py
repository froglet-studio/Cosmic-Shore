"""A paper windmill on a stick with the core for its pin: six sails of stiff paper, each cut and curled over to the middle like a scoop, a breath arriving in a curl from one side, and a very small fist round the stick.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onebigpuff"
SEED = 2441
NAME = "One Big Puff"
DESCRIPTION = "It was one pound fifty and it was that or a stick of rock. It is only paper. Somebody has cut it nearly to the middle and bent every other corner over and put a pin through the lot, and the core is the pin. That is a whole machine. There is a scoop on every sail, and the air gets into a scoop and has to go somewhere. Fly in at the wide end of one and you come out at the middle, turning. On the front it has spots. At the back it is plain, because nobody looks at the back. That small fist will not let go of the stick until Thursday. There is no wind at all today, not a breath, so there are two cheeks, and they are as round as anything, and they are going red. Ready. One big puff."
ORIGIN = {
    "maker": "a sheet of paper, a pin, and a wet Sunday",
    "today": "the sea front, no wind, eleven o'clock",
    "needs": "six cuts, six folds, one pin, and all the breath that there is",
}
SAIL, STICK, AIR = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
N = W.unit([0.34, 0.10, 0.93])                                               # the way that the front looks
S = W.unit(np.cross(UP, N))
T = np.cross(N, S)


def ok(p, lo=446, hi=1168):
    return lo < np.linalg.norm(p) < hi


def paper(k, r, a):
    """A sail: r out from the middle, a round the curl. Under zero it lies flat at the back; past zero it comes up and over."""
    f = math.tau * k / 6
    e, g = S * math.cos(f) + T * math.sin(f), -S * math.sin(f) + T * math.cos(f)
    wide = 0.235 * r
    p = e * r * (1 - 0.05 * max(0, a)) - N * 60
    if a < 0:
        return p + g * a * wide * 1.0
    return p + g * wide * math.sin(a) * 1.05 + N * wide * 1.25 * (1 - math.cos(a))


def sails(w):
    for k in range(6):
        for i in range(13):
            r = 470 + 53 * i
            wide = 0.235 * r
            n = max(6, int(wide * 4.4 / 62))
            for j in range(n):
                a = -0.95 + 4.55 * (j + 0.5) / n
                if a > 3.0 and i > 10 - 4 * (a - 3.0) / 0.6:                 # the corner that was bent over is cut on the slant
                    continue
                p = paper(k, r, a)
                da, dr = paper(k, r, a + 0.04) - paper(k, r, a - 0.04), paper(k, r + 5, a) - paper(k, r - 5, a)
                o = np.cross(da, dr)
                size = np.linalg.norm(da) / 0.08 * 4.55 / n
                spot = (i % 4 == 1 and j % 4 == 1) or (i % 4 == 3 and j % 4 == 3)
                edge = i == 12 or j == n - 1
                if ok(p):
                    w.part = "sail"
                    w.plate(p, o, dr, (size * 0.94, 7, 50), W.BLUE if edge or k % 2 == 1 and not spot else AIR if spot and k % 2 == 0 else SAIL)


def middle(w):
    """The bead on the front, the pin through it, and the bent end at the back."""
    for q, r, n in ((N * 506, 48, 22), (N * -500, 40, 16)):
        for d in W.fibonacci(n):
            p = q + d * r
            if ok(p):
                w.part = "bead"
                w.plate(p, d, W.tangent_pair(d)[0], (r * 0.74, 12, r * 0.74), STICK if d @ N < 0.6 else W.BLUE)
    for i in range(9):
        f = math.tau * i / 9
        e = S * math.cos(f) + T * math.sin(f)
        for r, y, col in ((250, 390, STICK), (170, 435, W.BLUE), (320, 335, W.BLUE)):
            p = e * r + N * y
            if ok(p):
                w.part = "rosette"
                w.plate(p, N + e * r / 460, e, (math.tau * r / 9 * 0.9, 24, 62), col)


def stick(w):
    """The stick, with a stripe going round it, and the fist."""
    z = N * -505
    for i in range(26):
        y = -30 - 41 * i
        for j in range(6):
            f = math.tau * j / 6
            e = S * math.cos(f) + N * math.sin(f)
            p = z * (1 - 0.25 * i / 26) + UP * y + e * 27
            if ok(p):
                w.part = "stick"
                w.plate(p, e, UP, (29, 18, 38), W.BLUE if (i + j) % 6 < 2 else STICK)
    c = z * 0.82 + UP * -850
    for i in range(4):                                                       # four fingers, round it, and a thumb on the top
        for j in range(7):
            f = -0.6 + 4.6 * j / 6
            e = S * math.cos(f) + N * math.sin(f)
            q = c + UP * (75 - 50 * i) + e * (70 if j < 6 else 58)
            if ok(q):
                w.part = "fist"
                w.plate(q, e, UP, (50, 34, 45), SAIL)
    w.part = "fist"
    w.rod([p for p in (c + S * 84 + UP * 100 + N * 10, c + S * 40 + UP * 128 + N * 62, c - S * 26 + UP * 124 + N * 74) if ok(p)], 40, 36, 44, SAIL)
    for i in range(5):                                                       # a cuff with a stripe
        for j in range(9):
            f = math.tau * j / 9
            a = W.unit(S * 0.9 - UP * 0.36 - N * 0.2)
            u, v = W.tangent_pair(a)
            e = u * math.cos(f) + v * math.sin(f)
            q = c + a * (105 + 46 * i) + e * (62 + 7 * i)
            if ok(q):
                w.part = "cuff"
                w.plate(q, e, a, (44 + 5 * i, 13, 43), W.BLUE if i % 2 else AIR)


def puff(w):
    """Two cheeks, two lips, a nose and shut eyes, and what comes out: a rope of air that opens and goes into the scoops."""
    c = N * 900 + S * -560 + UP * 60
    c = c * 985 / np.linalg.norm(c)
    g = W.unit(-c * 0.9 + S * 330 + N * 330)
    u = W.unit(np.cross(UP, g))
    v = np.cross(g, u)
    for s in (-1, 1):
        for d in W.fibonacci(40):
            q = c + u * 92 * s + d * 90
            if d @ g > -0.35 and ok(q):
                w.part = "cheek"
                w.plate(q, d, W.tangent_pair(d)[0], (47, 11, 47), STICK if d @ g > 0.72 else SAIL)
        for t in range(4):                                                   # an eye, screwed up
            q = c + v * (128 + 13 * math.sin(math.pi * t / 3)) + u * s * (44 + 27 * t) + g * (48 - 8 * t)
            if ok(q):
                w.part = "eye"
                w.plate(q, g, u, (12, 14, 26), STICK)
    for i in range(3):
        w.part = "cheek"
        w.plate(c + v * (112 - 30 * i) + g * (62 + 18 * i), g, v, (30 + 9 * i, 26, 30), SAIL)
    for j in range(9):
        f = math.tau * j / 9
        e = u * math.cos(f) + v * math.sin(f)
        w.part = "lips"
        w.plate(c + g * 104 + e * 26 - v * 6, g, e, (19, 22, 17), STICK)
    m = c + g * 130
    for s in range(7):
        pts = []
        for t in np.linspace(0, 1, 60):
            f = math.tau * s / 7 + 3.4 * t
            p = m + g * 760 * t + (u * math.cos(f) + v * math.sin(f)) * (12 + 235 * t ** 1.3)
            n = np.linalg.norm(p)
            if n < 520:
                break
            pts.append(p)
        w.part = "puff"
        w.rod([p for p in pts if ok(p, 500)], 24, 18, 44, W.BLUE if s % 3 == 0 else AIR)


def turning(w):
    """Which way it goes: thin arcs left in the air off the tips."""
    for k in range(6):
        for r, a, b in ((1140, 0.30, 0.86), (1105, 0.36, 0.74)):
            pts = [(S * math.cos(math.tau * k / 6 + t) + T * math.sin(math.tau * k / 6 + t)) * r - N * 70 for t in np.linspace(a, b, 14)]
            w.part = "turning"
            w.rod(pts, 13, 9, 46, W.BLUE if r > 1120 else AIR)


def build(w):
    sails(w)
    middle(w)
    stick(w)
    puff(w)
    turning(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lips", "eye", "cheek", "sail", "fist", "bead", "stick", "cuff", "rosette", "puff", "turning")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(N * 1000 + S * 520 + T * 180, [0, -30, 0], 116),
    "side": eye(S * 860 + N * 700 + UP * 200, [0, 0, 0], 110),
    "scoop": eye(S * 1120 + T * 190 + N * 190, S * 300 + N * 60, 100),
    "back": eye(N * -1060 - S * 330 - UP * 160, [0, -60, 0], 114),
}
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Houseofcards", "cytoplasm": ("Parade", "streams"), "sky": "Windmills"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Crab", "Mass", 3), ("Moth", "Charge", 4), ("Starling", "Time", 4))]
HIVES = []
