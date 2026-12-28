"""A china pig in a wood with its side broken open and the core inside, which is what it was all saved up for.

There was also four pounds and a button.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "piggybank"
SEED = 2203
NAME = "Every Penny of It"
DESCRIPTION = "It went in a bit at a time, on birthdays, and once from down the back of a chair. It was for something, and it was going to be wonderful. Fly in where the side has gone, round the core, under the slot in the back where the light comes down, and out again past the coins. Whoever it was has grown up now, and could buy the thing on any afternoon at all. They came out here with a hammer, and then sat for a while and did not use it. It cracked by itself, in the frost."
ORIGIN = {
    "maker": "a potter, for a child who wanted something",
    "today": "a cell is never saving up",
    "needs": "a dead flora that keeps whatever small thing each pilot drops through its slot, and opens when it is full",
}
U = W.unit(np.array([-0.04, 0.99, 0.03]))
G = W.unit(np.array([-0.71, 0.05, 0.7]) - U * (np.array([-0.71, 0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)



def build(w):
    leaf_, coin, pig = W.TEAMS
    n = 64
    A = [math.tau * i / n for i in range(n + 1)]
    o_ = lambda a: U * math.sin(a) + G * math.cos(a)
    xs = [-748, -735, -700, -560, -300, 0, 300, 520, 660, 720]
    rs = [30, 170, 280, 460, 575, 610, 580, 470, 330, 215]
    X = np.concatenate([[-748, -745, -741, -737, -726, -713, -700, -665, -625], np.linspace(-585, 720, 32)])
    skin = lambda a, x: S * x + o_(a) * np.interp(x, xs, rs) * (1 - 0.06 * abs(math.sin(a)))
    def gone(a, x):                                             # the broken side, all points and corners
        a = ((a + math.pi) % math.tau) - math.pi
        r = math.hypot((x + 20) / 430, (a - 0.12) / 0.86)
        t = math.atan2((a - 0.12) / 0.86, (x + 20) / 430)
        return r < 0.92 + 0.20 * (abs(((t * 7 / math.tau) % 1) - 0.5) * 2 - 0.5)
    def slot(a, x):
        return abs(a - math.pi / 2) < 0.12 and abs(x) < 170
    w.part = "pig"
    T.sheet(w, skin, A, X, pig, skip=lambda i, j: gone((A[i] + A[i + 1]) / 2, (X[j] + X[j + 1]) / 2) or slot((A[i] + A[i + 1]) / 2, (X[j] + X[j + 1]) / 2), thick=10)
    w.part = "snout"
    T.turned(w, S * 706, S, lambda t: (np.interp(t, [0, 0.8, 1], [196, 178, 190]), 120 * t), 22, 4, pig, thick=10)
    w.ring(S * 836, S, 176, 36, 22, 22, coin)
    for r in (40, 100):
        w.ring(S * 822, S, r, 56, 13, int(r / 6) + 1, pig)
    for z in (-1, 1):
        w.ring(S * 846 + G * z * 62, S, 26, 22, 20, 6, leaf_)
    w.part = "face"
    for z in (-1, 1):
        a = math.pi / 2 - z * 0.80
        p = skin(a, 600)
        o = W.unit(o_(a) + S * 0.7)
        T.turned(w, p + o * 14, o, lambda t: (44 * math.cos(1.4 * t), 32 * t), 11, 3, leaf_, thick=12)
        q = skin(math.pi / 2 - z * 0.60, 440)                   # the ears fold over at the front
        f = W.unit(o_(math.pi / 2 - z * 0.60) * 1.0 + S * 0.30)
        side = W.unit(np.cross(f, S))
        T.sheet(w, lambda x, t: q + f * (290 * t - 150 * t ** 3) + S * 170 * t ** 2 + side * 150 * x * (1 - t) ** 0.6, np.linspace(-1, 1, 6), np.linspace(0.05, 0.94, 7), pig, thick=13)
    w.rod([S * (640 + 40 * math.cos(v)) + U * -250 + G * 150 * math.sin(v) for v in np.linspace(-0.9, 0.9, 9)], 22, 20, 30, leaf_)
    w.part = "trotters"
    for s in (-380, 370):
        for z in (-1, 1):
            p = P(s, -480, z * 270)
            foot = P(s * 1.05, -800, z * 310)
            T.stem(w, W.resample([p, foot], 42), lambda t: 122 - 28 * t, 16, 42, pig, thick=10)
            w.ring(foot + U * 4, W.unit(foot - p), 106, 44, 26, 17, coin)
    w.part = "tail"
    pts = [S * (-740 - 26 * v) + U * (60 + 74 * math.sin(v)) + G * 74 * math.cos(v) for v in np.linspace(0, 10.5, 40)]
    w.rod([p for p in W.resample(pts, 34) if np.linalg.norm(p) < 1110], 34, 28, 33, leaf_)
    w.part = "flowers"                                          # painted on, by hand, and none of them the same
    for k in range(13):
        a, x = 1.35 + 0.42 * k, -470 + 460 * ((k * 0.618) % 1) * 2
        p = skin(a, x)
        if gone(a, x) or gone(a + 0.2, x) or gone(a - 0.2, x) or slot(a, x) or np.linalg.norm(p) > 1050:
            continue
        o = W.unit(o_(a) + S * (x / 1400))
        u1 = W.unit(np.cross(o, S))
        u2 = np.cross(o, u1)
        m = 5 + k % 3
        for h in range(m):
            b = math.tau * h / m
            d = u1 * math.cos(b) + u2 * math.sin(b)
            w.plate(p + o * 26 + d * 52, o, d, (38, 14, 52), leaf_ if k % 2 else coin)
        w.plate(p + o * 28, o, u1, (32, 15, 32), coin if k % 2 else leaf_)
    w.part = "shards"                                           # as they fell
    for k in range(9):
        s, g = -330 + 82 * k + 26 * math.sin(3 * k), 690 + 60 * math.sin(2 * k)
        c = P(s, land(s, g) + 44, g)
        o = W.unit(P(0.5 * math.sin(2.1 * k), 0.8, 0.5 * math.cos(1.3 * k)))
        x = W.unit(np.cross(o, S + 0.4 * k * G))
        y = np.cross(o, x)
        for i in range(3):
            for j in range(3 - i):
                p = c + x * (42 * (j - (2 - i) / 2)) + y * 40 * i
                if np.linalg.norm(p) < 1120:
                    w.plate(p, o, x, (37, 12, 39), pig)
    w.part = "coins"
    def penny(c, o, r):
        x = W.unit(np.cross(o, S + 0.1 * U))
        y = np.cross(o, x)
        for rr, m in ((r * 0.28, 4), (r * 0.74, 11)):
            for h in range(m):
                a = math.tau * h / m
                d = x * math.cos(a) + y * math.sin(a)
                w.plate(c + d * rr, o, np.cross(o, d), (r * 0.44, 14, math.tau * rr / m * 0.92), coin)
    for k in range(11):                                         # some on the ground, and some still coming out
        s, g = -260 + 62 * k + 40 * math.sin(5 * k), 560 + 40 * math.cos(3 * k)
        if k < 7:
            c = P(s, land(s, g) + 84 + 12 * (k % 3), g)
        else:
            c = P(-190 + 120 * (k - 7), -330 - 60 * (k % 2), 520)
        if 480 < np.linalg.norm(c) < 1090:
            penny(c, W.unit(P(0.6 * math.sin(4 * k), 0.75, 0.6 * math.cos(2 * k))), 54)
    penny(U * 690, W.unit(P(0.12, 0, 1)), 92)                   # and one that somebody has put in the slot since
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 340):
            tree(w, foot, 980, 48, coin, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800 or p @ G > 340):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(640, 230, 900).tolist(), "target": P(170, 0, 0).tolist(), "fov": 122},
    "snout": {"pos": P(1080, 150, 330).tolist(), "target": P(200, 0, 0).tolist(), "fov": 116},
    "slot": {"pos": P(-260, 1010, 400).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "tail": {"pos": P(-900, 260, -560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Carousel", "membrane": "Departmentstore", "cytoplasm": ("Sty", "layers"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
