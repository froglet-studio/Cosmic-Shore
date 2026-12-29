"""A bird hide in the reeds, a long wooden hut curving round behind the core with a slot in it and six people looking out through glasses, and the bird they have come for standing on the roof.

Nobody has looked up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "birdhide"
SEED = 3823
NAME = "You Should Have Been Here Yesterday"
DESCRIPTION = "You go in, and you shut the door behind you, and nobody says hello. They nod. And there is a slot, and you put your elbows on it. And there is a flask. And it is mostly mud. And somebody says, teal. And somebody writes it down. And I had been there four hours, and I could not feel my feet, and I whispered to the man next to me, has it shown? And he said, it was showing beautifully. Yesterday. It was right in front, he said, it was all over the place, it was practically in here. And we looked at the mud. And he has been coming for eleven years, and he has never seen one, and he does not mind, he says, it is not about that. And there was a sort of a tapping. On the roof. And somebody said, is that rain. And somebody wrote it down. Fly in along the slot, round the light, over the mud, and up onto the roof. She has been there since ten past six. She thinks they are marvellous."
ORIGIN = {
    "maker": "a marsh, a grant, eleven years, and a flask",
    "today": "a flora stands about waiting to be looked at",
    "needs": "a flora full of people with their backs to it",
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
    R_ = 760; A0, A1 = math.pi + 0.10, math.tau - 0.10; f = lambda a, y, k=0.0: P(math.cos(a) * (R_ + k), y, math.sin(a) * (R_ + k)); m = 46; ya, yb, yc, yd = -490, -230, -70, 65
    for i in range(m):                                          # boards, and a slot
        a = A0 + (A1 - A0) * (i + 0.5) / m; o = W.unit(P(math.cos(a), 0, math.sin(a))); t = np.cross(U, o); wd = (A1 - A0) * R_ / m * 0.92
        for y0, y1 in ((ya, yb), (yc, yd)):
            n = max(1, round((y1 - y0) / 66))
            for j in range(n):
                p = f(a, y0 + (y1 - y0) * (j + 0.5) / n); w.part = "great boards"
                if ok(p):
                    w.plate(p, o, U, (wd, 4, (y1 - y0) / n * 0.95), leaf_ if (i * 5 + j) % 9 else second)
        w.part = "great sill"; w.plate(f(a, yb + 12, -30), U, t, (74, 20, wd * 1.04), second)
        for k in range(3):                                      # the roof
            p = f(a, yd + 34 + 26 * k - 9 * k * k * 0.4, -170 + 74 * k)
            if np.linalg.norm(p) < 1096:
                w.part = "great roof"; w.plate(p, W.unit(U - 0.32 * o), o, (wd, 30, 80), second if (i + k) % 2 else subject)
        if i % 9 == 4:
            for y in np.arange(ya - 34, land(p @ S, p @ G) + 20, -40):
                q = f(a, y)
                if ok(q):
                    w.part = "great stilts"; w.plate(q, o, U, (46, 20, 37), leaf_)
            for y in np.arange(yb + 40, yc, 36):
                w.part = "great stilts"; w.plate(f(a, y, 4), o, U, (26, 22, 34), leaf_)
    for q in range(6):                                          # they nod
        a = A0 + 0.27 + (A1 - A0 - 0.54) * q / 5 + 0.05 * math.sin(3 * q)
        if abs(a - 1.5 * math.pi) < 0.2:
            a += 0.22
        o = W.unit(P(math.cos(a), 0, math.sin(a))); fz = -o; fx = np.cross(U, fz); hd = f(a, -148 + 10 * math.sin(2 * q), 46)
        solid(hd, (fx, U, fz), (50, 56, 50), 74, (26, 13, 26), second, "great watchers")
        solid(hd + U * 34, (fx, U, fz), (56, 34, 56), 44, (27, 13, 27), subject if q % 2 else leaf_, "great hats", keep=lambda e: e[1] > -0.1)
        for s in (-1, 1):                                       # with their elbows on it
            c = hd + fx * s * 24 + U * 4 + fz * 62
            if q != 2:
                w.part = "great glasses"
                for r, z in ((21, 0), (28, 40)):
                    for i in range(6):
                        b = math.tau * i / 6; h = fx * math.cos(b) + U * math.sin(b); w.plate(c + fz * (z + 16) + h * r, h, fz, (r * 0.95, 9, 38), leaf_)
                w.plate(c + fz * 80, fz, U, (34, 9, 34), subject)
            w.part = "great elbows"; r_ = W.resample([f(a, -202, -46) + fx * s * 96, hd + fx * s * 66 + fz * 92 - U * 8], 26)
            for x, y in zip(r_, r_[1:]):
                w.plate((x + y) / 2, fz, W.unit(y - x), (27, 25, 25), subject if q % 2 else leaf_)
        if q == 2:                                              # he has brought the big one
            w.part = "great telescope"
            T.stem(w, [hd + fz * (62 + 28 * k) for k in range(8)], lambda t: 22 + 20 * t, 9, 28, lambda k, i: subject if k % 3 == 2 else leaf_, thick=12); w.plate(hd + fz * 274, fz, U, (62, 10, 62), subject)
    # and her
    c = P(-330, 300, -570); fz = W.unit(P(0.75, 0, -0.75)); fx = np.cross(U, fz); up = W.unit(U + 0.10 * fz)
    stripe = lambda e: second if int(9 * (e[0] + 3)) % 2 else subject
    solid(c, (fx, W.unit(U - 0.5 * fz), W.unit(fz * 0.86 + U * 0.5)), (88, 92, 132), 170, (34, 26, 35), stripe, "great bird")
    nk = W.resample([c + fz * 70 + U * 50, c + fz * 100 + U * 125, c + fz * 84 + U * 200, c + fz * 86 + U * 255], 28); w.part = "great bird neck"
    T.stem(w, nk, lambda t: 56 - 24 * t, 12, 28, lambda k, i: second if i % 3 == 0 else subject, thick=14)
    hd = nk[-1] + U * 26; w.part = "great bird head"; bl = W.unit(U + 0.32 * fz)
    solid(hd, (fx, W.unit(fz - bl * (fz @ bl)), bl), (33, 32, 46), 44, (23, 12, 24), subject, "great bird head")
    w.part = "great bird bill"
    for k in range(4):
        p = hd + bl * (56 + 24 * k)
        if np.linalg.norm(p) < 1112:
            w.plate(p, fz, bl, (24 - 5 * k, 20 - 4 * k, 24), leaf_)
    w.part = "great bird eyes"
    for s in (-1, 1):
        w.plate(hd + fx * s * 40 + bl * 10 + fz * 10, W.unit(fx * s + 0.3 * fz), U, (18, 12, 18), leaf_)
        w.part = "great bird legs"; r_ = W.resample([c + fx * s * 34 - U * 80, c + fx * s * 38 - U * 176], 28); w.rod(r_, 16, 16, 26, leaf_)
        for d in (-0.5, 0, 0.5):
            w.plate(c + fx * s * 38 - U * 182 + W.unit(fz + fx * d) * 30, U, W.unit(fz + fx * d), (11, 11, 52), leaf_)
        w.part = "great bird eyes"
    w.part = "great bird tail"
    for i in range(5):
        w.plate(c - fz * 138 - U * 66 + fx * (i - 2) * 26, W.unit(U + 0.5 * fz), W.unit(-fz - 0.5 * U + fx * (i - 2) * 0.1), (24, 12, 70), second if i % 2 else subject)
    for i in range(430):                                        # and it is mostly mud, and reeds
        a, r = i * W.GOLDEN, 430 + 580 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 170 + 260 * ((i * 0.5698) % 1); b = P(s, land(s, g_) + 24, g_)
        if g_ < -380 and r > 640 or abs(s) < 260 and g_ > 0:
            continue
        h = W.unit(U + 0.14 * S + 0.12 * T.round_about(U, 1.7 * i)); run = [b + h * H * t + S * 26 * t * t for t in np.linspace(0, 1, 6)]
        if all(ok(p) for p in run) and clear(run[-1], 260):
            w.part = "reeds"; w.rod(run, 12, 9, H / 5.4, leaf_)
            if i % 3 == 0:
                w.part = "reed heads"
                for k in range(3):
                    w.plate(run[-1] + h * (18 + 26 * k) + S * 7 * k, G, W.unit(h + 0.2 * S), (22 - 5 * k, 14, 27), second)
    for i in range(7):                                          # teal
        s, g_ = -230 + 78 * i, 560 + 70 * math.sin(2.3 * i); p = P(s, land(s, g_) + 58, g_); d = T.round_about(U, i); x = np.cross(U, d)
        if ok(p) and clear(p, 200):
            solid(p, (x, U, d), (24, 20, 38), 24, (20, 11, 21), second, "teal"); w.part = "teal"; w.plate(p + U * 30 + d * 34, x, d, (24, 20, 30), subject); w.plate(p + U * 26 + d * 58, U, d, (13, 9, 20), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bird eyes", "great bird bill", "great bird head", "great bird neck", "great bird legs", "great bird", "great glasses", "great telescope", "great hats", "great elbows", "great watchers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 130, -1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-790, 330, -680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(380, 900, -440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -240, -1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Shelaiditherself", "cytoplasm": ("Joinery", "layers"), "sky": "Nottired"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.5},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Wisp", "Mass"), ("Beetle", "Mass"), ("Grasshopper", "Time"))]
HIVES = []
