"""A record, a long way into side two, with the core for the label it turns on and the needle down.

The song is the wobble in the walls. Somebody sang into a horn, the horn shook a needle, and the needle cut one groove from the rim to the middle that
sways as the voice did. To hear it, do the same again backwards. The other side has another song.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "sidetwo"
SEED = 911
NAME = "Side Two"
DESCRIPTION = "A record with the core for its label. The song is the wobble in the walls of the groove. Go in at the weight behind the post, down the hollow arm to the needle, drop into the record and ride one long groove from the rim to the middle. The other side has another song."
ORIGIN = {
    "maker": "a voice, a horn to catch it, and something soft enough to take a scratch and hard enough to keep it",
    "today": "sound here comes and goes, and marks nothing",
    "needs": "ground that keeps what it hears, so a cell's own noise is cut into it and can be flown again later",
}
UP = W.unit(np.array([0.10, -0.24, 0.965]))
EX, EY = W.tangent_pair(UP)
TURNS = 6
IN, OUT = 512.0, 1088.0
WIDE = (OUT - IN) / TURNS
ARM = 0.42                                                               # where round the record the needle stands


def go(p):
    return np.asarray(p, float)


def at(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


def song(t, face):
    """The voice, as the needle heard it: two notes and a slow breath, with rests between the lines. t is in turns from the rim."""
    a = math.tau * t
    loud = max(0.0, math.sin(a * 0.86 + face)) ** 0.6
    return loud * (16.0 * math.sin(a * (19 if face > 0 else 13)) + 7.5 * math.sin(a * 31 + 1.3)) + 3 * math.sin(a * 5)


def ridge(t, face):
    """The crest between one turn of the groove and the next."""
    return OUT - WIDE * t + song(t, face)


def record(w):
    """Both faces. Every turn is a valley: two leaning walls that sway together, a pale crest, and a bright thread along the bottom."""
    for face in (1, -1):
        for turn in range(TURNS + 1):
            mid = OUT - WIDE * (turn + 0.5)
            n = max(40, int(math.tau * max(mid, IN) / 40))
            for j in range(n):
                t0, t1 = turn + j / n, turn + (j + 1) / n
                t = (t0 + t1) / 2
                if t > TURNS + 0.02:
                    break
                a, b = math.tau * t0 * face, math.tau * t1 * face
                p, q = at(a, ridge(t0, face), 0), at(b, ridge(t1, face), 0)
                f = W.unit(q - p)
                o = W.unit(np.cross(f, UP))
                o = o if o @ (p + q) > 0 else -o
                c, L = (p + q) / 2, np.linalg.norm(q - p)
                if np.linalg.norm(c) + 30 > 1140:
                    continue
                w.part = "crest"
                w.plate(go(c + UP * face * 48), go(UP * face), go(f), (13, 9, L * 0.94), W.BLUE)
                for side in (1, -1):                                     # the wall leans from the crest down to the thread
                    if side > 0 and turn == 0:
                        continue
                    if side < 0 and t > TURNS - 0.02:
                        continue
                    lean = W.unit(UP * face * 0.62 + o * side * 0.78)
                    w.part = "wall"
                    w.plate(go(c + o * side * 21 + UP * face * 21), go(lean), go(f), (47, 8, L * 0.94), W.TEAMS[1])
                if t < TURNS - 0.5:
                    m = at((a + b) / 2, (ridge(t, face) + ridge(t + 1, face)) / 2, 0)
                    w.part = "thread"
                    w.plate(go(m + UP * face * 7), go(UP * face), go(f), (24, 7, L * 0.86 * np.linalg.norm(m) / np.linalg.norm(c)), W.TEAMS[0])
    for q in range(2):                                                   # what shows of the paper label, and its gilt ring
        m = 74
        for j in range(m):
            a = math.tau * (j + 0.5 * q) / m
            w.part = "label"
            w.plate(go(at(a, 446 + 33 * q, 0)), go(UP), go(at(a + math.pi / 2, 1, 0)), (29, 26, math.tau * (446 + 33 * q) / m * 0.93), W.TEAMS[2] if q else W.TEAMS[0])


PIVOT = ARM + 1.08


def pipe(s):
    """Down the middle of the arm, from the head (0) in a slow S over the grooves to the post outside the rim (1)."""
    K = np.array([at(ARM, 770, 132), at(ARM + 0.10, 838, 168), at(ARM + 0.34, 800, 214), at(ARM + 0.62, 800, 232), at(ARM + 0.86, 930, 226), at(PIVOT, 1062, 214)])
    x = s * (len(K) - 1)
    i = min(int(x), len(K) - 2)
    u = x - i
    p0, p1, p2, p3 = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def bore(s):
    return 58 + 10 * s


def arm(w):
    """A tube of twelve staves, wide enough to fly down, with a pale stave along the top and a collar every so often."""
    n, m = 26, 12
    for i in range(n):
        s = (i + 0.5) / n
        c = pipe(s)
        t = pipe((i + 1) / n) - pipe(i / n)
        long = np.linalg.norm(t)
        t = t / long
        y = W.unit(UP - t * (UP @ t))
        x = np.cross(y, t)
        collar = i in (3, 11, 19)
        for j in range(m):
            e = math.tau * j / m
            d = y * math.cos(e) + x * math.sin(e)
            r = bore(s) + (11 if collar else 0)
            w.part = "collar" if collar else "arm"
            w.plate(go(c + d * r), go(d), go(t), (math.tau * r / m * 0.9, 24 if collar else 20, long * 0.93), W.BLUE if j == 0 or collar else W.TEAMS[2])


def head(w):
    """The head at the end of the arm: an open box, broad at the back and narrow at the nose, a finger lift, and the needle down in the groove."""
    c = pipe(0.0)
    t = W.unit(pipe(0.0) - pipe(0.03))
    t = W.unit(t - UP * (t @ UP))
    x = np.cross(UP, t)
    for i in range(4):
        half = 70 - 9 * i
        q = c + t * (20 + 38 * i)
        for side in (1, -1):
            for k in range(2):
                w.part = "head"
                w.plate(go(q + x * side * half + UP * (22 - 40 * k)), go(x * side), go(t), (37, 14, 35), W.TEAMS[0])
        for k in range(3):
            w.part = "head"
            w.plate(go(q + UP * 52 + x * half * (k - 1) * 0.62), go(UP), go(t), (half * 0.57, 14, 35), W.TEAMS[0])
    for i in range(5):
        w.part = "lift"
        w.plate(go(c + t * 96 + x * (84 + 21 * i) + UP * (48 + 2.6 * i * i)), go(UP - x * 0.25 * i), go(x + UP * 0.25 * i), (24, 8, 20), W.TEAMS[0])
    tip = at(ARM, 770, 18) + t * 60
    top = c + t * 60 - UP * 42
    for i in range(3):
        s = (i + 0.5) / 3
        for j in range(4):
            e = math.tau * j / 4 + math.pi / 4
            d = x * math.cos(e) + t * math.sin(e)
            w.part = "needle"
            w.plate(go(top + (tip - top) * s + d * (15 * (1 - s) + 3)), go(d), go(UP), (19 * (1 - s) + 5, 7, np.linalg.norm(tip - top) / 3 * 0.9), W.TEAMS[0])


def post(w):
    """What the arm swings on: a turned post beyond the rim, and the weight behind that lets the needle press no harder than a leaf."""
    o = at(PIVOT, 1, 0)
    f = at(PIVOT + math.pi / 2, 1, 0)
    for i in range(9):
        h = -210 + 42 * i
        r = 44 + 22 * abs(math.cos(i * 0.9)) + (16 if i == 0 else 0)
        for j in range(12):
            e = math.tau * (j + 0.5 * (i % 2)) / 12
            d = o * math.cos(e) + f * math.sin(e)
            w.part = "post"
            w.plate(go(at(PIVOT, 1096, h) + d * min(r, 52)), go(d), go(UP), (math.tau * min(r, 52) / 12 * 0.9, 14, 38), W.TEAMS[0])
    back = at(PIVOT + 0.115, 1030, 222)
    t = W.unit(at(PIVOT + 0.16, 1010, 222) - pipe(0.97))
    y = W.unit(UP - t * (UP @ t))
    x = np.cross(y, t)
    for i in range(3):
        for j in range(16):
            e = math.tau * (j + 0.5 * (i % 2)) / 16
            d = y * math.cos(e) + x * math.sin(e)
            p = back + t * (24 + 44 * i) + d * 96
            if np.linalg.norm(p) < 1140:
                w.part = "weight"
                w.plate(go(p), go(d), go(t), (34, 34, 40), W.TEAMS[2])


def heard(w):
    """The song once it is out: every line of it hangs in the air over the side it came from, drawn the way sound is drawn."""
    e = setting.Empty(w, at(ARM + 0.2, 830, 760), 300)
    for k, L in enumerate(e.lines(48, lambda p: np.cross(UP, p) + UP * 34 * math.sin(p @ EX / 210), 900, 62, 175)):
        face = 1 if L[len(L) // 2] @ UP > 0 else -1
        loud = lambda i, k=k, face=face: (0.25 + 0.75 * max(0.0, math.sin(0.085 * i + k)) ** 0.7) * (0.55 + 0.45 * math.sin(0.9 * i + k) * math.cos(0.37 * i))
        setting.waveform(w, L, UP, loud, W.TEAMS[2] if face > 0 else W.TEAMS[0], tall=120, part="sound")


def build(w):
    record(w)
    arm(w)
    head(w)
    post(w)
    for k in range(20):
        a = math.tau * k / 20 + 0.2
        t = (2.5 if k % 2 else 4.5) - 0.0
        face = 1 if k % 4 < 2 else -1
        w.sow(go(at(a, OUT - WIDE * (int(t) + (a * face / math.tau) % 1), face * 58)), go(UP * face), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    heard(w)
    land.first(w, "needle", "lift", "head", "collar", "arm", "weight", "post", "label", "crest", "thread", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(at(ARM + 0.2, 830, 760), at(ARM + 0.75, 330, 0), 112),
    "groove": eye(at(2.3, OUT - WIDE * 2.86, 62), at(2.75, OUT - WIDE * 2.94, 30), 104),
    "needle": eye(at(ARM - 0.36, 900, 210), at(ARM + 0.06, 770, 110), 88),
    "arm": eye(at(ARM + 0.25, 640, 470), at(ARM + 0.62, 860, 170), 104),
    "under": eye(at(ARM - 1.2, 940, -560), at(ARM - 1.2, 100, 0), 106),
}
PARTS = {"nucleus": "Meander", "membrane": "Strata", "cytoplasm": ("Dust", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
