"""A pumpkin that was asked to be a coach for one evening.

It has always wondered whether anybody would ask. It has been practising.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "coach"
SEED = 1543
NAME = "Home by Twelve"
DESCRIPTION = "Ten minutes ago this was in a vegetable bed. The vines ran out into wheels, the stalk went into a curl, and a door opened in the side for the core to get in. Fly in where the door stands wide, round behind the core and out by the far window, then go down through a wheel. If you hear a clock, do not stop to count."
ORIGIN = {
    "maker": "somebody's godmother, in a hurry",
    "today": "a flora is the shape of its kind and will be until it dies",
    "needs": "a living flora that can be something else until midnight, and remembers it had a lovely time",
}
U = W.unit(np.array([0.05, 0.99, -0.08]))
G = W.unit(np.array([0.86, 0.0, 0.5]) - U * (np.array([0.86, 0.0, 0.5]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


RIBS = 12


def rind(a, t, r=0.0):
    """The pumpkin: `a` round it, `t` from the foot (-1) to the stalk (1)."""
    b = t * math.pi / 2
    q = (670 + r) * math.cos(b) ** 0.72 * (1 - 0.105 * (1 - abs(math.sin(a * RIBS / 2)) ** 0.7))
    dip = 90 * math.exp(-((math.cos(b) / 0.32) ** 2))
    return P(q * math.cos(a) * 1.06, (560 + r) * math.copysign(abs(math.sin(b)) ** 0.86, b) - math.copysign(dip, b), q * math.sin(a) * 0.98)


def curl(w, c, n, r, start, turns, wide, dom, step=36, shrink=0.24):
    """A tendril in the plane across `n`, tightening from radius r."""
    x = T.round_about(n, 0.0)
    y = np.cross(n, x)
    pts = [c + (x * math.cos(a) + y * math.sin(a)) * r * math.exp(-shrink * abs(a - start)) for a in np.linspace(start, start + turns, 60)]
    pts = [p for p in pts if 430 < np.linalg.norm(p) < 1140]
    if len(pts) > 4:
        w.rod(W.resample(pts, step), wide, wide * 0.8, step, dom, normal=lambda p: n)


def gleaf(w, at, along, up, L, wide, dom):
    """A broad five-pointed leaf: five plates from one place, like a hand."""
    side = np.cross(up, along)
    for q in (-2, -1, 0, 1, 2):
        h = W.unit(along * math.cos(0.62 * q) + side * math.sin(0.62 * q) - up * 0.10 * abs(q))
        l = L * (1 - 0.14 * abs(q))
        w.plate(at + h * l * 0.54, W.unit(np.cross(h, np.cross(up, h))), h, (wide * 0.30, 12, l * 0.86), dom)


def build(w):
    vine, gilt, rind_ = W.TEAMS
    N, M = 96, 30
    an, tn = np.linspace(0, math.tau, N + 1), np.linspace(-0.97, 0.97, M + 1)
    off = lambda a, b: ((a - b + math.pi) % math.tau - math.pi)
    door = math.pi / 2
    windows = (-math.pi / 2, door - 0.86, door + 0.86, -math.pi / 2 - 0.86, -math.pi / 2 + 0.86)

    def cut(a, t):
        """0 where the rind is whole, 1 in an opening, 2 on the frame round it."""
        x, y = off(a, door) / 0.30, (t + 0.02) / 0.50
        d = max(abs(x), abs(y)) if y < 0.3 else math.hypot(x, (y - 0.3) / 0.7)
        best = d
        for b in windows:
            x, y = off(a, b) / 0.24, (t - 0.12) / 0.28
            best = min(best, max(abs(x), abs(y)) if y < 0 else math.hypot(x, y))
        return 1 if best < 1 else 2 if best < 1.26 else 0
    w.part = "pumpkin"
    mid = lambda i, j: cut((an[j] + an[j + 1]) / 2, (tn[i] + tn[i + 1]) / 2)
    T.sheet(w, lambda t, a: rind(a, t), tn, an, lambda i, j: gilt if mid(i, j) == 2 else vine if i > M - 3 else rind_, thick=15, fill=0.95, skip=lambda i, j: mid(i, j) == 1)
    w.part = "rib"                                              # a gilded line down every furrow
    for k in range(RIBS):
        a = math.tau * k / RIBS
        run = []
        for t in np.linspace(-0.93, 0.93, 60):
            if cut(a, t):
                if len(run) > 5:
                    w.rod(W.resample(run, 40), 20, 14, 40, gilt)
                run = []
            else:
                run.append(rind(a, t, 24))
        if len(run) > 5:
            w.rod(W.resample(run, 40), 20, 14, 40, gilt)
    # the door, standing open, and three steps let down
    w.part = "door"
    h0 = lambda t: rind(door - 0.33, t, 26)
    e = W.unit(G * 0.86 + S * 0.62)
    for i in range(6):
        for j in range(12):
            t = -0.46 + 0.84 * (j + 0.5) / 12
            x = 28 + 58 * i
            if t > 0.16 and math.hypot((x - 175) / 185, (t - 0.16) / 0.26) > 1 or 0.02 < t < 0.24 and i in (2, 3):
                continue
            p = P(h0(0) @ S, h0(t) @ U, h0(0) @ G) + e * x
            w.plate(p, np.cross(e, U), U, (54, 17, 62), gilt if i in (0, 5) or j in (0, 11) else rind_)
    for k in range(3):
        for i in range(4):
            w.plate(P(-90 + 60 * i, -400 - 90 * k, 690 + 62 * k), U, S, (62, 20, 56), gilt)
    # the stalk, turned over in a crook, and leaves about it like a collar
    w.part = "stalk"
    line = [P(0, 470, 0), P(20, 590, 10), P(0, 720, 0), P(-90, 830, -10), P(-230, 880, 0), P(-350, 830, 20), P(-370, 730, 20), P(-290, 690, 20)]
    T.stem(w, W.resample(line, 36), lambda t: 84 * (1 - 0.72 * t), 8, 36, lambda k, i: vine, thick=16, fill=0.95)
    for k in range(9):
        o = T.round_about(U, k * math.tau / 9)
        gleaf(w, U * 505 + o * 130, W.unit(o + U * 0.25), W.unit(U - o * 0.2), 250, 200, vine)
    # the carriage: two long scrolls under the body, axles, and wheels made of tendrils
    w.part = "carriage"
    for z in (-1, 1):
        pts = [P(s, -640 + 130 * (s / 700) ** 2 - 20 * math.cos(s / 110), z * 250) for s in np.linspace(-700, 700, 40)]
        w.rod(W.resample(pts, 48), 46, 40, 48, gilt)
        curl(w, P(-700, -400, z * 250), G, 150, -1.3, -5.6, 34, gilt)
        curl(w, P(700, -400, z * 250), G, 150, -1.85, 5.6, 34, gilt)
    w.part = "wheel"
    for s, r in ((-500, 196), (510, 172)):
        w.rod([P(s, -700, g) for g in np.linspace(-400, 400, 17)], 40, 36, 48, gilt)
        for z in (-1, 1):
            c = P(s, -700, z * 440)
            w.ring(c, G, r, 34, 50, int(r / 7.6), gilt, face="out")
            w.ring(c, G, 36, 30, 80, 8, gilt, face="out")
            for q in range(7):
                o = T.round_about(G, q * math.tau / 7)
                y = np.cross(G, o)
                pts = [c + o * (56 + (r - 82) * t) + y * 34 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
                w.rod(W.resample(pts, 30), 20, 20, 30, vine)
    # a box for the driver, two lamps, and reins that go to nobody yet
    w.part = "seat"
    T.sheet(w, lambda t, g: P(790 + 110 * t, -130 - 60 * math.sin(math.pi * t), g), np.linspace(0, 1, 4), np.linspace(-190, 190, 7), gilt, thick=18)
    T.sheet(w, lambda t, g: P(785 - 30 * t, -120 + 190 * t, g), np.linspace(0, 1, 4), np.linspace(-190, 190, 7), vine, thick=18)
    for z in (-1, 1):
        w.rod(W.resample([P(700, -520, z * 160), P(840, -330, z * 160), P(840, -160, z * 160)], 40), 30, 28, 40, gilt)
        w.rod(W.resample([P(880, -90, z * 60), P(960, -190, z * 120), P(1010, -420, z * 150), P(960, -600, z * 160)], 34), 12, 12, 34, vine)
        c = P(760, 210, z * 300)
        w.rod(W.resample([rind(z * 0.42, 0.05, 20), c - U * 120], 30), 20, 20, 30, gilt)
        T.turned(w, c, U, lambda v: (float(np.interp(v, [0, .12, .8, 1], [30, 62, 62, 14])), 170 * (v - 0.5)), 8, 7, lambda i, j: gilt if j in (0, 6) or i % 2 == 0 else rind_, thick=11, skip=lambda i, j: 1 <= j <= 5 and i % 2)
    # the bed it was growing in: runners, broad leaves on stalks, flowers, and its younger brothers
    w.part = "bed"
    for k in range(9):
        a = math.tau * k / 9 + 0.3
        o, y = T.round_about(U, a), np.cross(U, T.round_about(U, a))
        pts = [P(0, -900, 0) + o * (140 + 640 * t) + y * 130 * math.sin(5 * t + k) + U * (170 * t ** 3) for t in np.linspace(0, 1, 30)]
        path = W.resample([p for p in pts if np.linalg.norm(p) < 1140], 46)
        w.rod(path, 34, 32, 46, vine)
        for i in range(2, len(path) - 1, 2):
            H = 130 + 120 * abs(math.sin(i * 1.9 + k))
            c = path[i] + U * H + y * 80 * (-1) ** (i // 2)
            if not clear(c, 230) or np.linalg.norm(c) > 1090 or c @ U > -520 and math.hypot(c @ S, c @ G) < 780:
                continue
            w.rod([path[i] + (c - path[i]) * t for t in np.linspace(0.1, 1, 4)], 16, 16, H / 3.3, vine)
            if i % 6 == 4:
                for q in range(5):
                    h = W.unit(T.round_about(U, q * math.tau / 5) + U * 0.7)
                    w.plate(c + h * 52, W.unit(U - h * 0.4), h, (46, 11, 84), rind_)
            else:
                gleaf(w, c, W.unit(o * 0.6 + y * math.sin(i)), W.unit(U + o * 0.2), 190, 180, vine)
        w.sow(path[len(path) // 2] + U * 24, U, W.BED)
    w.part = "brother"
    for s, g, r in ((-860, 330, 120), (-760, -480, 150), (560, -740, 128), (250, 820, 96), (880, 430, 96)):
        c = P(s, -500, g)
        if np.linalg.norm(c) + r < 1165 and clear(c, 250 + r):
            T.turned(w, c, U, lambda v: (r * math.sin(math.pi * (0.06 + 0.88 * v)) ** 0.7, r * 1.4 * (v - 0.5)), 20, 9, rind_, thick=13, flute=lambda a: 1 - 0.12 * abs(math.cos(5 * a)) ** 3)
            w.rod([c + U * r * (0.7 + 0.3 * q) + S * 12 * q for q in range(3)], 26, 24, r * 0.32, vine)
    # tall bean rows behind, and the sparks of it still coming down
    w.part = "bean"
    placed = 0
    for k in range(60):
        a = k * W.GOLDEN
        r = 950 + 60 * math.sin(k)
        p = P(r * math.cos(a), 0, r * math.sin(a))
        if not all(np.linalg.norm(p - np.array(z["pos"]) + U * (np.array(z["pos"]) @ U)) > 480 for z in SHOTS.values()) or placed >= 13:
            continue
        placed += 1
        hi = math.sqrt(1110 ** 2 - r * r)
        w.rod([p + U * v for v in np.linspace(-hi, hi, 18)], 20, 20, hi / 8.8, gilt)
        for q in range(int(hi / 15)):
            v = -hi + 30 * q
            o = T.round_about(U, q * 0.9)
            c = p + U * v + o * 44
            if np.linalg.norm(c) < 1130:
                w.plate(c, o, W.unit(np.cross(U, o) + U * 0.55), (17, 15, 44), vine)
                if q % 2 == 0:
                    gleaf(w, c + o * 14, W.unit(o + U * 0.2), W.unit(U - o * 0.3), 96, 88, vine)
    w.part = "spark"
    for k in range(70):
        t = k / 70
        a = 11 * t + 0.6
        p = P((760 + 90 * math.sin(3 * a)) * math.cos(a), 760 - 900 * t, (760 + 90 * math.sin(3 * a)) * math.sin(a))
        if np.linalg.norm(p) > 1120 or not clear(p, 170):
            continue
        n = T.round_about(U, a + k)
        for q in range(2):
            w.plate(p, n, T.round_about(n, q * math.pi / 2 + k), (9, 9, 52 - 20 * q), gilt)
    for d in T.spread(14, 173, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-390, 120, 1050).tolist(), "target": P(30, -90, 0).tolist(), "fov": 114},
    "front": {"pos": P(960, 330, 480).tolist(), "target": P(0, -60, 0).tolist(), "fov": 108},
    "wheel": {"pos": P(-760, -640, 520).tolist(), "target": P(60, -160, 0).tolist(), "fov": 108},
    "stalk": {"pos": P(-420, 960, 420).tolist(), "target": P(0, 60, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Castle", "membrane": "Rails", "cytoplasm": ("Bolt", "layers"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Space"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Mass"))]
HIVES = []
