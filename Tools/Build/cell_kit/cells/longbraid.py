"""A tower in a wood with one window, no stair and no door.

It was built round somebody. She has gone, and left the way she left by, which was hers and took nineteen years.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "longbraid"
SEED = 1621
NAME = "Let Down Your Hair"
DESCRIPTION = "No door, no stair, and one room at the top with the core in it. The way in is the braid. Follow it up from the thorns, round and round the tower, and go in where it goes in, over the sill. Fly round the core past all four windows, look up into the rafters, then go down through the hole in the floor that nobody ever told her about."
ORIGIN = {
    "maker": "a witch who had been robbed of some lettuces",
    "today": "every cell can be left in any direction",
    "needs": "a living flora that grows down from a height, a strand at a time, until it is long enough to climb",
}
U = W.unit(np.array([0.0, 1.0, 0.0]))
G = W.unit(np.array([0.72, 0.0, 0.69]) - U * (np.array([0.72, 0.0, 0.69]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


ROOM, SILL, TOP = 566.0, -200.0, 420.0


def wide(v):
    """How far out the wall is at a height: a slim shaft that flares to carry the room."""
    if v > -330:
        return ROOM
    if v > -560:
        return 310 + (ROOM - 310) * ((v + 560) / 230) ** 0.6
    return 310 + 90 * ((-560 - v) / 370) ** 2


def build(w):
    stone, roof_, gold = W.TEAMS
    ray = lambda a: P(math.cos(a), 0, math.sin(a))
    looks = [0.95, 0.95 + math.pi / 2, 0.95 + math.pi, 0.95 + 3 * math.pi / 2]
    def opening(a, v, pad=0.0):
        for q in looks:
            x = ((a - q + math.pi) % math.tau - math.pi) * ROOM
            if abs(x) < 190 + pad and SILL - pad < v < 90 + math.sqrt(max(0, (190 + pad) ** 2 - x * x)) * 1.1:
                return True
        return False
    w.part = "wall"
    n, rows = 40, np.arange(-930, TOP, 58)
    for j, v0 in enumerate(rows):
        v = v0 + 29
        r = wide(v)
        k_ = round(n * r / ROOM)
        for k in range(k_):
            a = math.tau * (k + 0.5 * (j % 2)) / k_
            p = ray(a) * r + U * v
            if np.linalg.norm(p) > 1140 or v > SILL and opening(a, v) or (k * 7 + j * 11) % 47 == 0:
                continue
            tilt = -0.55 if -560 < v < -330 else 0
            w.plate(p, W.unit(ray(a) + U * tilt), np.cross(U, ray(a)), (55, 12 if (k + j) % 5 else 26, math.tau * r / k_ * 0.94), stone)
    w.part = "frames"
    for q in looks:
        o, x = ray(q), np.cross(U, ray(q))
        c = o * (ROOM + 22)
        for k in range(15):
            b = math.pi * k / 14
            w.plate(ray(q + 216 * math.cos(b) / ROOM) * (ROOM + 22) + U * (90 + 232 * math.sin(b)), o, W.unit(-x * math.sin(b) + U * math.cos(b)), (42, 44, 48), roof_)
        for z in (-1, 1):
            for k in range(5):
                w.plate(ray(q + 216 * z / ROOM) * (ROOM + 22) + U * (62 - 58 * k), o, U, (42, 44, 54), roof_)
            T.sheet(w, lambda t, y: ray(q + z * 0.42) * (ROOM + 40) + W.unit(o * 0.9 + x * z * 0.55) * 170 * y + U * (SILL + 20 + 330 * t), np.linspace(0, 1, 6), np.linspace(0, 1, 4), roof_, thick=14)
        for k in range(-3, 4):
            w.plate(ray(q + 72 * k / ROOM) * (ROOM + 50) + U * (SILL - 20), U, x, (110, 30, 68), roof_)
    w.part = "roof"
    m = 15
    for i in range(m):
        t = (i + 0.5) / m
        r = 700 * (1 - t) ** 1.12 + 10
        v = TOP - 40 + 730 * t
        k_ = max(5, round(math.tau * r / 92))
        for k in range(k_):
            a = math.tau * (k + 0.5 * (i % 2)) / k_
            if i in (3, 4, 5) and abs((a - 4.0 + math.pi) % math.tau - math.pi) < 0.30:
                continue
            h = W.unit(ray(a) * -0.70 + U * 0.73)
            p = ray(a) * r + U * v
            if np.linalg.norm(p) < 1140:
                w.plate(p, W.unit(ray(a) * 0.80 + U * 0.55), h, (math.tau * r / k_ * 0.94, 22, 78), roof_ if (k + 2 * i) % 6 else gold)
    w.rod([U * v for v in (1080, 1110, 1140)], 26, 26, 28, gold)
    w.part = "rafters"
    for k in range(10):
        a = math.tau * k / 10
        p, q = ray(a) * 540 + U * TOP, U * 960
        w.rod([p + (q - p) * t for t in np.linspace(0.04, 0.92, 8)], 36, 40, 88, gold)
    w.part = "floor"
    for j in range(4):
        r = 500 - 64 * j
        k_ = round(math.tau * r / 92)
        for k in range(k_):
            a = math.tau * (k + 0.5 * (j % 2)) / k_
            p = ray(a) * r + U * -416
            if np.linalg.norm(p) > 440:
                w.plate(p, U, np.cross(U, ray(a)), (60, 20, 86), gold)
    # the braid: over the sill, three times round, and down among the thorns
    w.part = "braid"
    def line(t):
        a = looks[0] - 0.02 + 4.3 * max(0, t - 0.06) ** 1.1
        v = SILL + 34 - 730 * max(0, t - 0.05) ** 1.05
        return ray(a) * (wide(v) + 108 + 20 * math.sin(9 * t)) + U * v
    path = W.resample([line(t) for t in np.linspace(0.05, 1.0, 160)], 34)
    path = [p for p in path if np.linalg.norm(p) < 1125]
    for q in range(3):
        for i in range(1, len(path) - 1):
            d = W.unit(path[i + 1] - path[i - 1])
            o = W.unit(path[i] - U * (path[i] @ U))
            x = np.cross(d, o)
            b = 0.62 * i + math.tau * q / 3
            p = path[i] + x * 50 * math.sin(b) + o * 24 * math.sin(2 * b)
            e = W.unit(d + x * 0.9 * math.cos(b) + o * 0.5 * math.cos(2 * b))
            w.plate(p, o, e, (50, 40, 52), gold)
    end = path[-1]
    d = W.unit(path[-1] - path[-4])
    w.ring(end, d, 58, 30, 24, 9, roof_)
    for k in range(16):
        h = W.unit(d + T.round_about(d, 2.4 * k) * 0.55)
        w.rod([end + h * t for t in (30, 90, 140)], 16, 14, 56, gold)
    w.part = "comb"                                             # what she left on the sill
    c = ray(looks[0] + math.pi / 2) * (ROOM + 60) + U * (SILL + 34)
    x = np.cross(U, ray(looks[0] + math.pi / 2))
    w.plate(c + U * 60, ray(looks[0] + math.pi / 2), x, (30, 18, 170), gold)
    for k in range(-4, 5):
        w.plate(c + x * 18 * k + U * 20, ray(looks[0] + math.pi / 2), U, (10, 12, 60), gold)
    # the thorns at the foot, the wood behind, and the lettuces it was all about
    w.part = "ground"
    floor(w, stone, 520, 0.5, 430)
    w.part = "thorns"
    for q in range(15):
        a0 = math.tau * q / 15
        f = lambda t: ray(a0 + 0.8 * t) * (560 + 170 * math.sin(math.pi * t) + 60 * math.sin(q)) + U * (-880 + (260 + 120 * abs(math.sin(2 * q))) * math.sin(math.pi * t))
        path = [p for p in (f(t) for t in np.linspace(0, 1, 18)) if np.linalg.norm(p) < 1130 and clear(p, 300)]
        if len(path) < 5:
            continue
        w.rod(path, 26, 24, 50, roof_)
        for k, p in enumerate(path[1:]):
            o = T.round_about(W.unit(p), 2.4 * k)
            w.plate(p + o * 32, np.cross(o, W.unit(p)), o, (14, 13, 50), roof_)
            if k % 2:
                T.leaf(w, p - o * 12, -o, W.unit(p), 72, 48, stone, fold=0.3, thick=11)
    w.part = "wood"
    for k, (a, H) in enumerate(((3.3, 1000), (3.95, 1120), (4.6, 1080), (5.25, 1120), (5.95, 960), (2.7, 760))):
        s, g = 985 * math.cos(a), 985 * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 46, roof_, stone, k, low=0.35, n=26, L=210)
    w.part = "lettuces"
    for k in range(10):
        s, g = -330 + 150 * (k % 5), 800 + 130 * (k // 5)
        p = P(s, land(s, g) + 16, g)
        up = W.unit(U - P(s, 0, g) / 2400)
        if not clear(p, 300):
            continue
        for ring_, m_, b in ((64, 7, 0.45), (36, 5, 1.1)):
            for y in range(m_):
                h = W.unit(T.round_about(up, math.tau * y / m_ + ring_) + up * b)
                w.plate(p + h * ring_, W.unit(up - h * 0.3), h, (52, 13, 62), stone if ring_ > 40 else gold)
    w.part = "doves"
    bird(w, ray(looks[1]) * (ROOM + 60) + U * (SILL + 80), W.unit(np.cross(U, ray(looks[1]))), U, 150, stone, gold, -0.7)
    bird(w, P(620, 640, 560), W.unit(P(-0.8, -0.1, -0.2)), U, 190, stone, gold, 0.6)
    for d in T.spread(14, 269, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(600, -150, 930).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "braid": {"pos": P(330, -640, 830).tolist(), "target": P(0, -160, 0).tolist(), "fov": 108},
    "window": {"pos": P(-700, 160, 780).tolist(), "target": P(0, 0, 0).tolist(), "fov": 106},
    "roof": {"pos": P(960, 560, -160).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "CityLights", "cytoplasm": ("Petal", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Gecko", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
