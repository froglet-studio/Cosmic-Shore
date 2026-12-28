"""A Christmas tree far too tall for its room, its top bent over along the ceiling with the star hanging off, the core lit up in the middle of it, and somebody lying underneath doing up the screw.

It is nearly straight.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "christmastree"
SEED = 3853
NAME = "It Looked Smaller Outside"
DESCRIPTION = "It was in a field with the others, and it looked all right. It looked, if anything, a bit small. And he put his hand up in the air and he said, that is about the ceiling. And we got it home on the roof, and we got it through the door, backwards, because you go backwards, and it opened. That is the only way I can put it. It opened, and we lost the settee. And the top went up as far as it could go, and then it went along. And mum looked at it. And she did not say anything about measuring. And he is underneath, and he has been underneath for forty minutes, with the screw. And he says, is it straight now? And we say, left a bit. And the cat has gone up it. And somebody turned the lights on. And everybody stopped. Fly in through the branches, round the light, past the cat, and up to the top and along. Is it straight now? Yes. It is lovely. Come and see."
ORIGIN = {
    "maker": "a field on a hill, a small car, and a man with his hand up in the air",
    "today": "a flora grows until something stops it",
    "needs": "a flora that has come indoors, and found the ceiling",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    base = -452; R = lambda y: 60 + 690 * (1 - (y + 330) / 1180) ** 0.92 if y > -330 else 750; ceil = 792
    axis = lambda y: P(0, y, 0)
    door = lambda a: abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
    tiers = 12
    for k in range(tiers):                                      # it opened
        y0 = -300 + 82 * k; r1 = R(y0); n = max(10, int(math.tau * r1 / 74)); r0 = max(445 if abs(y0) < 420 else math.sqrt(max(0, 452 ** 2 - y0 ** 2)), r1 * 0.45)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n + 0.05 * math.sin(5 * i + k); e = P(math.cos(a), 0, math.sin(a)); tt = np.cross(U, e)
            if door(a) < 0.60 and -250 < y0 < 330:              # so you can see the lights
                continue
            L = 150 + 34 * math.sin(2.7 * i + k); r_ = r1 + 26 * math.sin(3.7 * i)
            for m in range(3):
                q = e * (r_ - L + 62 * m) + U * (y0 + 34 - 22 * m - 8 * m * m); w.part = "great needles"
                if ok(q) and np.linalg.norm(q) < 1090:
                    w.plate(q, W.unit(U + e * (0.42 + 0.22 * m)), W.unit(e - U * (0.42 + 0.22 * m)), (62 - 13 * m, 10, 60), second)
            for s in (-1, 1):
                q = e * (r_ - 36) + U * (y0 + 6) + tt * s * 31
                if ok(q) and np.linalg.norm(q) < 1090 and i % 2 == 0:
                    w.plate(q - U * 12, W.unit(U + e * 0.7), W.unit(e + tt * s * 0.9 - U * 0.7), (14, 8, 54), second)
    top = W.resample([P(0, 640, 0), P(10, 720, 10), P(70, 752, 40), P(190, 742, 110), P(330, 726, 190), P(440, 690, 250)], 26); w.part = "great top"      # and then it went along
    T.stem(w, top, lambda t: 24 - 10 * t, 6, 26, leaf_, thick=9)
    for i in range(2, len(top) - 1):
        d = W.unit(top[i + 1] - top[i]); x = W.unit(np.cross(U, d))
        for m in range(5):
            b = math.tau * m / 5 + 0.6 * i; h = x * math.cos(b) + np.cross(d, x) * math.sin(b); L = 92 - 2.2 * i; q = top[i] + h * (24 + L * 0.5) + d * 24
            if np.linalg.norm(q) < 1090 and q @ U < ceil - 14:
                w.part = "great needles"; w.plate(q, W.unit(np.cross(d, h)), W.unit(h + 0.6 * d), (26, 9, L), second)
    c = top[-1] + P(34, -78, 20); f = W.unit(P(0.2, 0, 1)); x = np.cross(U, f); w.part = "great star"             # with the star hanging off
    for m in range(5):
        b = math.tau * m / 5 + 0.35; h = U * math.cos(b) + x * math.sin(b); z = np.cross(f, h)
        for s in (-1, 1):
            w.plate(c + h * 46 + z * s * 10, W.unit(f + 0.3 * z * s), W.unit(h - z * s * 0.27), (24, 14, 78), subject)
    w.plate(c, f, U, (30, 18, 30), subject)
    w.part = "great ceiling"
    for sx in np.arange(-500, 501, 100):
        for gz in np.arange(-500, 501, 100):
            p = P(sx, ceil, gz)
            if math.hypot(sx - 150, gz - 80) < 440:
                w.plate(p, U, G, (92, 7, 92), leaf_)
    turns = 5.2; nb = 170; run = []                             # and somebody turned the lights on
    for i in range(nb):
        t = i / nb; y = -290 + 930 * t; a = math.tau * turns * t + 2.1; r = R(y) + 34; p = P(math.cos(a) * r, y - 24, math.sin(a) * r); run.append((p, a))
    for i, ((p, a), (q, _)) in enumerate(zip(run, run[1:])):
        if door(a) < 0.56 and -250 < p @ U < 330 or not ok(p) or np.linalg.norm(p) > 1090:
            continue
        o = P(math.cos(a), 0, math.sin(a)); w.part = "great flex"; w.plate((p + q) / 2, o, W.unit(q - p), (10, 9, np.linalg.norm(q - p) * 0.92), leaf_)
        if i % 2 == 0:
            w.part = "great bulbs"; w.plate(p + o * 26 - U * 6, o, U, (26, 24, 34), subject)
    for i in range(34):                                         # the ones that are older than you
        y = -250 + 800 * ((i * 0.7549) % 1); a = i * W.GOLDEN + 0.4; r = R(y) + 22; o = P(math.cos(a), 0, math.sin(a)); p = o * r + U * (y - 66); s_ = 34 + 16 * ((i * 0.5698) % 1)
        if door(a) < 0.62 and -300 < y < 380 or np.linalg.norm(p) > 1060 or not ok(p) or p @ U < land(p @ S, p @ G) + 60:
            continue
        solid(p, (np.cross(U, o), U, o), (s_, s_, s_), 30, (s_ * 0.62, 12, s_ * 0.62), subject if i % 3 else leaf_, "great baubles"); w.part = "great baubles"; w.plate(p + U * (s_ + 12), o, U, (15, 15, 20), leaf_)
    # he has been underneath for forty minutes
    c = P(150, 0, 700); gy = land(150, 700) + 14
    for s in (-1, 1):
        h = P(120 + 44 * s, gy + 40, 560); k_ = P(140 + 74 * s, gy + (150 if s > 0 else 46), 690); f_ = P(150 + 90 * s, gy + 34, 830); rod_([h, k_, f_], 48, 40, subject, "great legs", 34); w.part = "great slippers"
        w.plate(f_ + U * 34 + G * 14, G, W.unit(U + S * 0.35 * s), (46, 30, 92), second)
    solid(P(116, gy + 46, 500), (S, U, G), (76, 46, 66), 44, (36, 15, 36), second, "great jumper", keep=lambda e: e[2] > -0.3)
    for i, (x_, z_, a_, b_, h_) in enumerate(((-300, 640, 150, 120, 96), (-430, 520, 110, 110, 150), (-230, 770, 96, 96, 70), (440, 610, 170, 120, 80), (520, 440, 100, 100, 130), (-560, 640, 120, 90, 60), (330, 770, 80, 120, 52))):      # presents
        gy = land(x_, z_) + 16; dm = subject if i % 2 else leaf_; ot = leaf_ if i % 2 else subject; w.part = "great presents"; rot = 0.5 * math.sin(3 * i + 1); X = S * math.cos(rot) + G * math.sin(rot); Z = np.cross(X, U); c = P(x_, gy + h_ / 2, z_)
        for ax, d1, sz, d2, s2 in ((X, a_, h_, Z, b_), (Z, b_, h_, X, a_)):
            for s in (-1, 1):
                for j in (-1, 1):
                    w.plate(c + ax * s * d1 / 2 + d2 * j * s2 * 0.27, ax, U, (s2 * 0.40, 11, sz * 0.94), dm)
                w.plate(c + ax * s * (d1 / 2 + 3), ax, U, (s2 * 0.12, 15, sz), ot)
        for j in (-1, 1):
            w.plate(c + U * h_ / 2 + X * j * a_ * 0.27, U, Z, (a_ * 0.40, 11, b_ * 0.94), dm)
            w.part = "great bows"; w.plate(c + U * (h_ / 2 + 22) + X * j * 24, W.unit(U + X * j * 0.8), X, (30, 11, 44), ot); w.part = "great presents"
        w.plate(c + U * h_ / 2, U, Z, (a_ * 0.12, 14, b_), ot)
    a = math.pi / 2 - 0.92; o = P(math.cos(a), 0, math.sin(a)); c = o * 660 + U * 130; x = np.cross(U, o)                    # and the cat has gone up it
    solid(c, (x, U, o), (50, 66, 46), 48, (26, 14, 27), leaf_, "great cat"); hd = c + U * 84 + o * 26; solid(hd, (x, U, o), (46, 38, 38), 38, (22, 13, 22), leaf_, "great cat head")
    for s in (-1, 1):
        w.part = "great cat ears"; w.plate(hd + U * 44 + x * s * 27, o, W.unit(U + x * s * 0.35), (22, 14, 36), leaf_); w.part = "great cat eyes"; w.plate(hd + o * 44 + x * s * 18 + U * 6, o, U, (15, 14, 20), subject)
    rod_([c - U * 56 + o * 20, c - U * 120 + o * 62 + x * 20, c - U * 178 + o * 60 - x * 16], 18, 17, leaf_, "great cat", 26)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great star", "great cat eyes", "great cat ears", "great cat head", "great cat", "great slippers", "great legs", "great jumper", "great bows", "great presents", "great baubles", "great bulbs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 40, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 150, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(520, 560, 790).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -300, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Toytrain", "membrane": "Whosearethose", "cytoplasm": ("Needles", "twine"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Space"), ("Wisp", "Charge"), ("Siskin", "Time"), ("Beetle", "Mass"), ("Midge", "Time"), ("Butterfly", "Space"))]
HIVES = []
