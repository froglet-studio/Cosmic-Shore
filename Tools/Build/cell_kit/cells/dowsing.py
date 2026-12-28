"""Two fists holding a forked hazel twig out over the core, and the point of the twig bending straight down at it while the water goes round and round underneath.

He says he is not doing it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "dowsing"
SEED = 3919
NAME = "I Am Not Doing That"
DESCRIPTION = "You have to hold it like this. No, like this, with your thumbs out. And you do not grip it, and you do not think about it, and you just walk. And we walked. We went all round the edge, and he looked like a man carrying an invisible tray. And my auntie said, it is wet everywhere, it is Wales. And he said nothing. And we went by the gate. And it went. It went down, like a dog that has seen something. And his knuckles were white, and the bark was coming off in his hands, and he said, I am not doing that. He said, look at my hands, I am not doing it. And he gave it to me, and I walked over the same place, and nothing happened at all, and I was a bit sad. And then I was not thinking about it. And it nearly took my arms off. Fly in between the fists, round the light, down with the point, and round with the water. My auntie went and stood by the car."
ORIGIN = {
    "maker": "a hazel hedge, a dry summer, and an uncle who will not explain it",
    "today": "a flora grows towards water",
    "needs": "a flora that has been picked, and is still trying to",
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
    J = P(0, 690, 420); H = {s: P(650 * s, 330, 560) for s in (-1, 1)}
    for s in (-1, 1):                                           # hold it like this
        pts = [H[s] + P(150 * s, -30, 40), H[s], P(500 * s, 440, 545), P(330 * s, 600, 500), P(150 * s, 690, 450), J]; pts = [p * min(1, 1080 / np.linalg.norm(p)) for p in pts]; run = W.resample(pts, 36); w.part = "great twig"
        T.stem(w, run, lambda t: 34 + 10 * t, 9, 36, lambda k, i: leaf_ if (k * 3 + i) % 11 else second, thick=13)
        for q, (v, b) in enumerate(((0.52, 0.4), (0.66, 2.5), (0.80, 1.3))):                    # it is still trying to
            p = run[int(v * (len(run) - 1))]; d = W.unit(run[int(v * (len(run) - 1)) + 1] - p); e = W.unit(T.round_about(d, b) + 0.5 * U); rod_([p + e * 40, p + e * 96], 13, 12, leaf_, "great buds", 28); w.part = "great leaves"
            for m in range(5):
                z = (m + 0.5) / 5; wd = 92 * math.sin(math.pi * (0.12 + 0.80 * z)); q_ = p + e * (108 + 150 * z)
                if np.linalg.norm(q_) < 1096:
                    for h in (-1, 1):
                        sd = W.unit(np.cross(e, d)); w.plate(q_ + sd * h * wd * 0.27, W.unit(d + sd * h * 0.4), W.unit(e + sd * h * 0.35), (wd * 0.48, 10, 29), leaf_)
    tip = W.resample([J, P(0, 735, 250), P(0, 700, 110), P(0, 610, 20), P(0, 480, -10)], 34); w.part = "great twig"       # it went down
    T.stem(w, tip, lambda t: 50 - 14 * t, 10, 34, lambda k, i: leaf_ if (k * 3 + i) % 11 else second, thick=13)
    w.part = "great cut end"; w.plate(P(0, 462, -10), U, S, (52, 16, 52), subject)
    for m in range(3):
        for i in range(8 + 4 * m):                              # like a dog that has seen something
            b = math.tau * (i + 0.5 * m) / (8 + 4 * m); r = 118 + 66 * m; e = P(math.cos(b), 0, math.sin(b)); p = e * r + U * (530 - 26 * m); w.part = "great pull"
            if ok(p):
                w.plate(p, e, W.unit(-U + e * 0.25), (11, 11, 50), subject)
    for s in (-1, 1):                                           # look at my hands
        d = W.unit(P(500 * s, 440, 545) - H[s]) ; ot = W.unit(G - d * (G @ d)); up = W.unit(np.cross(ot, d)); up = up if up @ U > 0 else -up; c = H[s] - d * 10
        solid(c - ot * 24 - up * 16, (d, up, ot), (112, 84, 62), 80, (38, 17, 38), subject, "great palms", keep=lambda e: e[2] < 0.55)
        for m in range(4):
            v = (m - 1.5) * 56; a_ = c + d * v; pts = [a_ + (up * math.cos(b) + ot * math.sin(b)) * r for b, r in ((-0.5, 92), (0.25, 104), (0.95, 108), (1.65, 100), (2.35, 86), (2.95, 74))]; run = W.resample(pts, 26); w.part = "great fingers"
            T.stem(w, run, lambda t: 30 - 5 * t, 8, 26, lambda k, i: second if k == 4 else subject, thick=14)
            q = c + d * v + (up * math.cos(0.3) + ot * math.sin(0.3)) * 138; w.part = "great knuckles"; w.plate(q, W.unit(q - a_), d, (36, 15, 42), second)       # his knuckles were white
        pts = W.resample([c + d * 90 * 1 + up * 30 - ot * 10, c + d * 150 + up * 52 + ot * 20, c + d * 214 + up * 66 + ot * 26], 28); w.part = "great thumbs"
        T.stem(w, pts, lambda t: 34 - 6 * t, 8, 28, subject, thick=14); w.plate(pts[-1] + up * 32 - d * 8, up, d, (40, 13, 46), second)
        wr = c - up * 60 - ot * 40; e = W.unit(P(0.30 * s, -0.75, 0.32)); run = W.resample([wr, wr + e * 150, wr + e * 330], 38); run = [p for p in run if np.linalg.norm(p) < 1085]; w.part = "great sleeves"
        T.stem(w, run, lambda t: 72 + 26 * t, 11, 38, lambda k, i: second if k < 2 or k % 4 == 3 else leaf_, thick=15)
    for m, r in enumerate((470, 560, 655, 750, 850, 950)):      # and round with the water
        n = int(math.tau * r / 62)
        for i in range(n):
            a = math.tau * i / n + 0.3 * m; q = 26 * math.sin(4 * a + 1.1 * m); s_, g_ = (r + q) * math.cos(a), (r + q) * math.sin(a); p = P(s_, land(s_, g_) + 50 + 22 * math.sin(6 * a + 0.9 * m), g_); a2 = a + 0.02; t_ = W.unit(P((r + 26 * math.sin(4 * a2 + 1.1 * m)) * math.cos(a2), 0, (r + 26 * math.sin(4 * a2 + 1.1 * m)) * math.sin(a2)) - P(s_, 0, g_))
            if math.sin(3 * a + 2.2 * m) > 0.72 or not ok(p):
                continue
            w.part = "great water"; w.plate(p, W.unit(U + 0.5 * math.sin(6 * a) * t_), t_, (30, 14, 55), second if m % 2 else subject)
    for i in range(12):
        b = math.tau * i / 12; e = P(math.cos(b), 0, math.sin(b)); rod_([e * 330 + U * (-440 - 40), e * 360 + U * -500], 30, 20, second, "great water", 30)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great cut end", "great knuckles", "great thumbs", "great fingers", "great palms", "great pull", "great leaves", "great buds", "great twig", "great sleeves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(120, 150, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(800, 200, -720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 960, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-200, -280, 1045).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Neurons", "cytoplasm": ("Drop", "even"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
