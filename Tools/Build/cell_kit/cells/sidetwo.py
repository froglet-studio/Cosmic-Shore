"""A gramophone, a long way into side two, with the core for the label the record turns on.

The song is the wobble in the walls. Somebody sang into a horn, the horn shook a needle, and the needle cut one groove from the rim to the middle that
sways as the voice did. To hear it, do the same again backwards. The other side has another song.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sidetwo"
SEED = 911
NAME = "Side Two"
DESCRIPTION = "A gramophone with the core for its label. The song is the wobble in the walls of the groove. Fly in at the great flowered horn, down its throat to the needle, drop into the record and race the groove from rim to middle. It has another song underneath."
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


def pipe(s):
    """Down the middle of the horn, from the sound box (0) over the top of the core to the mouth (1)."""
    K = np.array([at(ARM, 770, 232), at(ARM, 868, 420), at(ARM, 790, 650), at(ARM, 520, 772), at(ARM, 180, 770), at(ARM + math.pi, 150, 742), at(ARM + math.pi, 440, 770)])
    x = s * (len(K) - 1)
    i = min(int(x), len(K) - 2)
    u = x - i
    p0, p1, p2, p3 = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)


def bore(s):
    return 62 + 66 * s ** 1.6 + 212 * s ** 7.5


def horn(w):
    """A morning glory in brass: eight petals, a pale seam down every join, and a rolled rim cut in scallops."""
    S = [0.0]
    while S[-1] < 1:                                                     # rows of even length, however fast it flares
        s = S[-1]
        d = 0.002
        slant = np.linalg.norm(pipe(min(1, s + d)) - pipe(min(1, s + d) - d)) / d
        S.append(s + 37 / math.hypot(slant, (bore(s + d) - bore(s)) / d))
    S = [s for s in S if s <= 1]
    x = None
    for i in range(len(S) - 1):
        s = (S[i] + S[i + 1]) / 2
        c = pipe(s)
        t = W.unit(pipe(min(1, s + 0.004)) - pipe(max(0, s - 0.004)))
        x = W.unit(np.cross(at(ARM + math.pi / 2, 1, 0), t)) if x is None else W.unit(x - t * (x @ t))
        y = np.cross(t, x)
        r = bore(s)
        dr = (bore(S[i + 1]) - bore(S[i]))
        dl = np.linalg.norm(pipe(S[i + 1]) - pipe(S[i]))
        L = math.hypot(dr, dl)
        m = 16 * max(1, int(round(math.tau * r / 16 / 33)))
        for j in range(m):
            e = math.tau * (j + 0.5) / m
            petal = abs(math.cos(4 * e))
            if s > 0.965 and petal < 0.42:                               # the scallops
                continue
            k = r * (1 + 0.075 * petal * s ** 3)
            d = x * math.cos(e) + y * math.sin(e)
            p = c + d * k
            if not 424 < np.linalg.norm(p) < 1150:
                continue
            seam = j % (m // 8) == 0
            w.part = "horn"
            w.plate(go(p), go(d * dl - t * dr), go(t * dl + d * dr), (math.tau * k / m * 0.92, 15 if seam else 10, L * 0.93), W.BLUE if seam else W.TEAMS[2])


def box(w):
    """The sound box: a drum on edge, its thin skin still shaking, a pillar of a needle under it, and the point down in the groove."""
    c = pipe(0.0) - UP * 8
    f = at(ARM + math.pi / 2, 1, 0)                                      # the drum's axle
    o = at(ARM, 1, 0)
    for side in (1, -1):
        for i in range(4):
            r = 22 + 23 * i
            m = max(6, int(math.tau * r / 25))
            for j in range(m):
                e = math.tau * (j + 0.5 * (i % 2)) / m
                d = o * math.cos(e) + UP * math.sin(e)
                if r > 40 and math.sin(e) > 0.35:                        # the way through from the horn's throat
                    continue
                w.part = "drum"
                w.plate(go(c + d * r + f * side * (44 - 3 * (i % 2))), go(f * side), go(d), (math.tau * r / m * 0.9, 8, 21), W.TEAMS[0])
    for j in range(22):
        e = math.tau * j / 22
        if math.sin(e) > 0.35:
            continue
        d = o * math.cos(e) + UP * math.sin(e)
        w.part = "drum"
        w.plate(go(c + d * 108), go(d), go(np.cross(d, f)), (100, 15, 28), W.TEAMS[0])
    tip = at(ARM, 770, 18)
    top = c - UP * 112
    for i in range(5):
        s = (i + 0.5) / 5
        for j in range(4):
            e = math.tau * j / 4 + math.pi / 4
            d = o * math.cos(e) + f * math.sin(e)
            w.part = "needle"
            w.plate(go(top + (tip - top) * s + d * (13 * (1 - s) + 3)), go(d), go(UP), (17 * (1 - s) + 4, 6, np.linalg.norm(tip - top) / 5 * 0.9), W.TEAMS[0])


def build(w):
    record(w)
    horn(w)
    box(w)
    for k in range(20):
        a = math.tau * k / 20 + 0.2
        t = (2.5 if k % 2 else 4.5) - 0.0
        face = 1 if k % 4 < 2 else -1
        w.sow(go(at(a, OUT - WIDE * (int(t) + (a * face / math.tau) % 1), face * 58)), go(UP * face), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "needle", "drum", "horn", "label", "crest", "thread", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(at(ARM - 1.75, 1010, 560), at(ARM - 1.75, 0, 190), 112),
    "groove": eye(at(2.3, OUT - WIDE * 2.86, 62), at(2.75, OUT - WIDE * 2.94, 30), 104),
    "needle": eye(at(ARM - 0.42, 860, 170), at(ARM, 770, 130), 84),
    "mouth": eye(at(ARM + math.pi, 890, 700), pipe(0.8), 100),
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
