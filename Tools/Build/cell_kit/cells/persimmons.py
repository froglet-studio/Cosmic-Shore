"""A drying rack in November, with peeled persimmons hanging on strings like a bead curtain all round the core, and a bare tree behind with one left at the top for the birds.

They have to be rubbed, every few days, very gently.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "persimmons"
SEED = 3691
NAME = "You Have to Rub Them"
DESCRIPTION = "If you eat one now it is like eating a jumper. Your whole mouth goes. So you do not. You pick them, with a bit of twig on, like a handle. And you peel them, and you tie them on a string, and you hang them up where there is a wind. And then you leave them, and everyone thinks that is it. It is not it. After a week you go along, and you take hold of each one, and you give it a little rub. Between the finger and the thumb. You are breaking up the hard bit. You are saying, it is all right. And you do that every few days, and there are three hundred of them. And they go small, and dark, and they go soft all the way in. And then one morning they have all got frost on, only it is not frost. It is the sugar, it has come out by itself to see who it was. Fly in between the strings, round the light, along the row, and out under the pole. Mind them. You can touch."
ORIGIN = {
    "maker": "a north wind, a bamboo pole, and a grandmother with nothing on till Thursday",
    "today": "a flora is eaten off the branch, or it is not eaten",
    "needs": "a flora nobody could eat, that somebody was kind to for six weeks",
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
    rows = []                                                   # (pole from, pole to, where the strings go)
    H = 860
    for g_, sp in ((-560, np.linspace(-600, 600, 9)), (430, (-640, -515, 515, 640))):
        rows.append((P(-700, H - 40 * (g_ > 0), g_), P(700, H - 40 * (g_ > 0), g_), [(P(s, 0, g_), abs(s)) for s in sp]))
    for s_ in (-1, 1):
        rows.append((P(s_ * 700, H - 20, -520), P(s_ * 700, H - 20, 400), [(P(s_ * 700, 0, g_), 0) for g_ in (-370, -215, -60, 95, 250)]))
    lens = 1.0
    for q, (a, b, st) in enumerate(rows):
        w.part = "great poles"; fit = [a + (b - a) * t for t in np.linspace(0, 1, 60)]; fit = [p * min(1, 1085 / np.linalg.norm(p)) for p in fit]
        run = W.resample(fit, 36)
        T.stem(w, run, lambda t: 27, 8, 36, lambda k, i: second if k % 6 == 0 else leaf_, thick=13)
        for i, (p0, k) in enumerate(st):
            y1 = min(H - 40, math.sqrt(max(1, 1075 ** 2 - p0 @ p0))) - 14; m = 7
            for j in range(m):
                y = y1 - 78 - 158 * j - 22 * math.sin(1.9 * i + q); c = p0 + U * y + G * 10 * math.sin(2.3 * j + i) + S * 9 * math.sin(3.1 * j + 2 * i)
                if not ok(c) or np.linalg.norm(c) < 520 or y < land(p0 @ S, p0 @ G) + 90:
                    continue
                dry = 0.86 + 0.14 * math.sin(2.7 * i + 1.3 * j + q); z = (S, U, G)
                solid(c, z, (55 * dry, 61, 55 * dry), 58, (30, 15, 31), subject, "great persimmons")
                w.part = "great persimmons tips"; w.plate(c - U * 70, S, U, (17, 17, 18), subject)
                w.part = "great caps"                           # a bit of twig on, like a handle
                for v in range(4):
                    b_ = math.tau * v / 4 + 0.4 * i; h = S * math.cos(b_) + G * math.sin(b_); w.plate(c + U * 72 + h * 30, W.unit(U + 0.35 * h), h, (36, 12, 44), second)
                w.plate(c + U * 94, S, U, (15, 15, 30), leaf_); w.plate(c + U * 98 + G * 16, G, S, (13, 13, 52), leaf_)
                w.part = "great strings"
                w.rod([c + U * 112 + S * 13, c + U * 150 + S * 13], 9, 9, 18, leaf_)
    for s_ in (-1, 1):                                          # what is holding it up
        for g_ in (-560, 430):
            x = [P(s_ * 700, y, g_) for y in np.arange(land(s_ * 700, g_) + 20, H, 34)]; x = [p for p in x if ok(p) and np.linalg.norm(p) < 1085]
            w.part = "great posts"
            if len(x) > 4:
                T.stem(w, x, lambda t: 30, 8, 34, second, thick=12)
    w.part = "great tree"                                       # and one for the birds
    tr = [P(-60 + 40 * math.sin(3 * t), -620 + 1560 * t, -800 + 250 * t * t) for t in np.linspace(0, 1, 50)]; tr = [p for p in W.resample(tr, 36) if ok(p) and np.linalg.norm(p) < 1085]
    T.stem(w, tr, lambda t: 62 - 40 * t, 9, 36, leaf_, thick=13, furrow=0.18)
    for q in range(12):
        p0 = tr[min(len(tr) - 1, 12 + int((len(tr) - 14) * q / 12))]; z = 1 if q % 2 else -1; L = 330 - 18 * q
        run = [p0 + S * z * L * t + U * (150 * t - 60 * math.sin(3 * t)) - G * 60 * t * math.sin(q) for t in np.linspace(0.06, 1, 14)]; run = [p for p in run if ok(p) and np.linalg.norm(p) < 1090]
        if len(run) > 4:
            w.part = "branches"; w.rod(run, 20, 20, 30, leaf_, taper=lambda t: 1.1 - 0.6 * t)
    solid(P(20, 985, -400), (S, U, G), (52, 50, 52), 52, (29, 15, 30), subject, "great last one")
    w.part = "peel"
    for i in range(16):                                         # all in one piece, if you are her
        a, r = i * W.GOLDEN, 420 + 420 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); y = land(s, g_) + 34
        if clear(P(s, y, g_), 260):
            for m in range(9):
                b = 0.75 * m + i; p = P(s + (24 + 8 * m) * math.cos(b), y + 3 * m, g_ + (24 + 8 * m) * math.sin(b))
                if ok(p):
                    w.plate(p, U, P(-math.sin(b), 0, math.cos(b)), (26, 11, 40), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great persimmons tips", "great persimmons", "great caps", "great last one", "great poles")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 130, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 300, 890).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(150, 985, 60).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -360, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Squirrels", "cytoplasm": ("Cordial", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Siskin", "Mass"), ("Moth", "Space"), ("Ladybird", "Charge"), ("Wisp", "Time"), ("Beetle", "Mass"))]
HIVES = []
