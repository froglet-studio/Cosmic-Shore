"""A charcoal burner keeping watch, a great turf-covered mound with a fire shut up inside it and the core for the fire, broken open at the front, smoking at the vents, and an old man beside it on a stool with one leg.

If he nods off he falls over. That is what it is for.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "charcoal"
SEED = 3769
NAME = "It Has Only Got One Leg"
DESCRIPTION = "You put it all in a heap, a proper heap, and you put turf on it, and earth, and then you set fire to it and you do not let it burn. That is the whole of it. If it burns you have got ash. If it goes out you have got wood. And you have to sit with it. Five days. And the nights. And he had a stool, and it had one leg. And I said to him, your stool is broken. And he said it is not, it is the best stool there is. Because you can sit on it, and you can sit on it all night. But you cannot go to sleep on it. If you go to sleep it lets you know. And he was watching the smoke. It comes out white, and then it comes out blue, and when it is blue it is nearly done. And he had his eyes shut. And he was going, a bit, to the left. And I did not like to say. Fly in where the turf has gone, round the light, up the chimney, and down past the ladder. Shh. Wait. There he goes."
ORIGIN = {
    "maker": "nine cords of alder, forty barrows of turf, and somebody who has to stay awake",
    "today": "a flora burns, or it does not",
    "needs": "a flora that was shut in with a fire for five days and made to think about it",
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
    front = lambda a: abs((a - math.pi / 2 - 0.12 + math.pi) % math.tau - math.pi)
    base = -500; top = 700
    prof = lambda v: 760 * math.sqrt(max(0, 1 - (v * 0.97) ** 2.3)) + 26
    def at(a, v, k=0.0):
        r = prof(v) + k + 15 * math.sin(3 * a + 5 * v) + 11 * math.sin(7 * a - 3 * v); y = base + (top - base) * v + 0.45 * k * v; return P(math.cos(a) * r, y, math.sin(a) * r)
    gap = lambda a, v: front(a) < 0.62 * math.sqrt(max(0, 1 - ((v - 0.36) / 0.48) ** 2)) + 0.05 * math.sin(17 * v)
    vents = [(2.35, 0.50), (3.05, 0.62), (0.52, 0.48), (4.1, 0.50), (5.2, 0.58), (0.0, 0.70), (3.6, 0.78), (1.95, 0.88)]
    w.part = "great turf"
    rows = 25
    for j in range(rows):
        v = (j + 0.5) / rows; r = prof(v); m = max(7, int(math.tau * r / 62)); lean = max(0.0, 1.15 * v ** 1.6)
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            if gap(a, v) or any(((a - va + math.pi) % math.tau - math.pi) ** 2 * r * r + ((v - vv) * 1200) ** 2 < 52 ** 2 for va, vv in vents) or v > 0.965:
                continue
            p = at(a, v); o = P(math.cos(a), 0, math.sin(a)); n_ = W.unit(o * math.cos(lean) + U * math.sin(lean) + 0.10 * T.round_about(U, 2 * i + j))
            if ok(p) and np.linalg.norm(p) < 1095:
                w.plate(p, n_, np.cross(U, o), (54, 17, math.tau * r / m * 0.90), leaf_)
    w.part = "great cordwood"                                   # a proper heap
    for q in range(46):
        a = math.tau * q / 46
        if front(a) < 0.34:
            continue
        for lay in (0, 1):
            run = [at(a + 0.02 * math.sin(3 * q), v, -62 - 58 * lay) for v in np.linspace(0.03, 0.90, 30)]
            for i, (x, y) in enumerate(zip(run, run[1:])):
                p = (x + y) / 2; o = P(math.cos(a), 0, math.sin(a))
                if ok(p) and np.linalg.norm(p) > 470 and i % 10 != 9 and (not lay or q % 2):
                    w.plate(p, o, W.unit(y - x), (math.tau * np.linalg.norm(p - U * (p @ U)) / 46 * 0.66 + 6, 22, np.linalg.norm(y - x) * 0.94), subject if (q * 3 + i // 10) % 3 else second)
    w.part = "great edge"                                       # where the turf has gone
    for z in (-1, 1):
        for v in np.linspace(0.0, 0.83, 27):
            h = 0.62 * math.sqrt(max(0, 1 - ((v - 0.36) / 0.48) ** 2))
            if h > 0.06:
                p = at(math.pi / 2 + 0.12 + z * h, v, 14)
                if ok(p):
                    w.plate(p, W.unit(p), W.unit(U + 0.4 * T.round_about(U, 9 * v)), (40, 34, 46), second)
    for q, (a, v) in enumerate(vents + [(0.0, 0.99)]):          # white, and then blue
        c = at(a, v, 8) if v < 0.98 else P(0, 716, 0); o = W.unit(P(math.cos(a), 0, math.sin(a)) * (1 - v) + U * v); x, y = W.tangent_pair(o); w.part = "great vents"
        for m in range(9):
            b = math.tau * m / 9; h = x * math.cos(b) + y * math.sin(b)
            if ok(c + h * 46):
                w.plate(c + h * 46 + o * 14, W.unit(h + 0.4 * o), np.cross(o, h), (24, 16, 30), subject)
        pts = []; p = c + o * 40; d = W.unit(o * 0.7 + U)
        for t in np.linspace(0, 1, 40):
            k = p + d * 26 * 40 * t * 0.36 + U * 190 * t + S * (150 * t * t + 34 * math.sin(7 * t + q)) + G * 26 * math.cos(6 * t + 2 * q); pts.append(k)
        run = [k for k in W.resample(pts, 30) if 446 < np.linalg.norm(k) < 1085 and clear(k, 170)]; w.part = "great smoke"
        for i, (x_, y_) in enumerate(zip(run, run[1:])):
            if np.linalg.norm(y_ - x_) < 60:
                e = W.unit(y_ - x_); n_ = T.round_about(e, 0.32 * i + q)
                for s in (-1, 1):
                    w.plate((x_ + y_) / 2 + np.cross(e, n_) * s * (9 + 0.6 * i), n_, e, (15 + 0.9 * i, 11, 28), second)
    # and he had his eyes shut
    sc = P(690, land(690, 640) + 24, 640); lean = W.unit(P(0.30, 1, 0.06)); w.part = "great stool"
    w.rod([sc + W.unit(P(0.16, 1, 0.03)) * t for t in np.linspace(0, 108, 5)], 26, 26, 26, leaf_); st = sc + W.unit(P(0.16, 1, 0.03)) * 122
    for r, m in ((16, 4), (48, 10)):
        for i in range(m):
            b = math.tau * i / m; w.plate(st + S * r * math.cos(b) + G * r * math.sin(b), W.unit(lean + U), P(-math.sin(b), 0, math.cos(b)), (30, 18, math.tau * r / m * 0.86), leaf_)
    f = W.unit(P(-0.35, 0, 0.94)); x = W.unit(np.cross(lean, f)); f = np.cross(x, lean); c = st + lean * 112
    solid(c, (x, lean, f), (72, 98, 58), 130, (31, 15, 32), subject, "great burner"); hd = c + lean * 142 + x * 14 + f * 14; hl = W.unit(lean + x * (0.30 if x @ S > 0 else -0.30) + f * 0.25); hf = W.unit(f - hl * (f @ hl)); hx = np.cross(hl, hf)
    solid(hd, (hx, hl, hf), (52, 58, 54), 84, (27, 14, 27), second, "great burner head"); w.part = "great burner eyes"
    for s in (-1, 1):
        w.plate(hd + hx * s * 21 + hl * 10 + hf * 62, hf, hx, (8, 12, 27), leaf_)
    w.part = "great burner beard"
    for i in range(15):
        a = (i % 5 - 2) * 0.42; j = i // 5; w.plate(hd - hl * (26 + 30 * j) + hx * (30 - 7 * j) * (i % 5 - 2) * 0.62 + hf * (62 - 4 * abs(i % 5 - 2) - 8 * j), W.unit(hf + 0.3 * hx * a), -hl, (20, 13, 32), leaf_)
    w.part = "great burner hat"
    for r, m, k in ((60, 12, 40), (86, 16, 36), (38, 8, 78), (20, 4, 100)):
        for i in range(m):
            b = math.tau * i / m; h = hx * math.cos(b) + hf * math.sin(b); w.plate(hd + hl * k + h * r, W.unit(hl + (0.9 * h if k > 60 else 0 * h)), np.cross(hl, h), (28, 15, math.tau * r / m * 0.88), subject)
    for s in (-1, 1):
        w.part = "great burner limbs"
        for run, dm, wd in (([c + x * s * 40 - lean * 82 + f * 20, c + x * s * 50 - lean * 78 + f * 128, c + x * s * 54 - lean * 214 + f * 142], leaf_, 34), ([c + x * s * 76 + lean * 46, c + x * s * 96 - lean * 24 + f * 40, c + x * s * 34 - lean * 48 + f * 92], subject, 28)):
            r_ = W.resample(run, 28)
            for a, b in zip(r_, r_[1:]):
                p = (a + b) / 2
                if ok(p):
                    w.plate(p, W.unit(np.cross(b - a, x) + 0.01 * f), W.unit(b - a), (wd, 27, 27), dm)
    la, lb = P(-640, land(-640, 560) + 26, 560), at(math.pi - 0.85, 0.90, 60); d = W.unit(lb - la); x = W.unit(np.cross(d, W.unit(P(-0.7, 0.3, 0.6)))); w.part = "great ladder"
    for s in (-1, 1):
        w.rod(W.resample([la + x * s * 62, lb + x * s * 50 + d * 40], 38), 24, 22, 36, second)
    for t in np.linspace(0.06, 0.97, 13):
        w.plate(la + (lb - la) * t, np.cross(d, x), x, (20, 18, 96), second)
    for i in range(12):
        a, r = i * W.GOLDEN + 0.4, 975; s, g_ = r * math.cos(a), r * math.sin(a); run = [P(s, y, g_) for y in np.arange(land(s, g_) + 24, math.sqrt(1085 ** 2 - r * r), 40)]
        if len(run) > 5 and all(clear(p, 330) for p in run) and np.linalg.norm(P(s, 0, g_) - P(690, 0, 640)) > 260:
            w.part = "trees"; T.stem(w, run, lambda t: 30, 7, 38, leaf_, thick=9)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great burner eyes", "great burner beard", "great burner hat", "great burner head", "great burner limbs", "great burner", "great stool", "great ladder")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 150, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, 330, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Watchers", "cytoplasm": ("Cinders", "layers"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Flittermouse", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Midge", "Charge"), ("Siskin", "Mass"))]
HIVES = []
