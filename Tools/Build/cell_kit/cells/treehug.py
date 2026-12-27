"""The biggest oak in the wood with the core shining out through its bark, and nine people holding hands round it to see how big it is.

They are one short.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "treehug"
SEED = 3851
NAME = "We Need One More"
DESCRIPTION = "You all get hold of each other, and you put your face against it. That is how you do it. It is how they did it before there were tape measures. And there was me, and dad, and my cousins, and the lady with the dog who had only come to walk the dog. And you have got your cheek on it and you can hear it. You cannot, dad says, that is your own ear. And you stretch. And everybody shuffles round, and everybody stretches, and you can feel it go all the way round, like a parcel. And then somebody on the other side says, is that you? And it is not. There is a gap. It is about as big as one person. And we shouted, and nobody came. And we stood there for quite a long time, holding on, and nobody wanted to be the one who let go. Fly in at the gap, round the light, up the inside, and out over the hats. If you put your arms out, that would do it."
ORIGIN = {
    "maker": "eight hundred years, a wet Sunday, and a lady who had only come to walk the dog",
    "today": "a flora is measured with a tape",
    "needs": "a flora that is nine people round, and a bit",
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
    gap = math.pi / 2 - 0.30; N = 10
    foot = lambda t, a: 1 + 0.34 * max(0, 0.30 - t) / 0.30 * (0.55 + 0.45 * math.cos(7 * a))
    rad = lambda y, a: (505 + 34 * math.sin(5 * a + 0.7) + 18 * math.sin(11 * a) + 95 * max(0, (-300 - y) / 260) ** 1.5 * (0.6 + 0.6 * math.cos(7 * a)) + 60 * max(0, (y - 480) / 300) ** 2)
    n = 74; w.part = "great bark"
    for i in range(n):                                          # you can hear it
        a0 = math.tau * i / n; y = -585 + 31 * (i % 3)
        while y < 720:
            L = 74 + 26 * math.sin(3.1 * i + 0.01 * y); a = a0 + 0.05 * math.sin(0.007 * y + 0.4 * i); yc = y + L / 2; y += L + 13; r = rad(yc, a) + (22 if i % 2 else 0); p = P(math.cos(a) * r, yc, math.sin(a) * r)
            cr = math.sin(3 * a + 0.004 * yc) + math.sin(7 * a - 0.006 * yc) + 0.6 * math.sin(0.011 * yc + 2 * a)
            dg = abs((a - gap + math.pi) % math.tau - math.pi)
            if dg < 0.62 * math.sqrt(max(0, 1 - ((yc - 20) / 400) ** 2)) or cr > 1.2 or not ok(p) or land(p @ S, p @ G) + 14 > yc:
                continue
            w.plate(p, W.unit(P(math.cos(a), 0, math.sin(a)) + 0.3 * (1 if i % 2 else -1) * P(-math.sin(a), 0, math.cos(a))), U, (math.tau * r / n * 0.82, 9, L), leaf_)
    for q in range(9):                                          # and out it goes
        a = math.tau * q / 9 + 0.2; e = P(math.cos(a), 0, math.sin(a)); pts = [e * (560 + 330 * t) + U * (690 + 150 * math.sin(2.2 * t)) + np.cross(U, e) * 60 * math.sin(3 * t + q) for t in np.linspace(0, 1, 9)]; pts = [p for p in pts if np.linalg.norm(p) < 1085]
        if len(pts) > 3:
            w.part = "great boughs"; T.stem(w, W.resample(pts, 34), lambda t: 52 - 22 * t, 8, 34, leaf_, thick=8)
            for k in range(26):
                b = k * W.GOLDEN; p = pts[len(pts) // 2 + k % (len(pts) // 2)] + P(math.cos(b), 0, math.sin(b)) * (70 + 90 * ((k * 0.7549) % 1)) + U * (40 * math.sin(2.3 * k) - 20)
                if ok(p) and np.linalg.norm(p) < 1100:
                    w.part = "great leaves"; w.plate(p, W.unit(U + 0.5 * T.round_about(U, k)), T.round_about(U, 1.7 * k + q), (40, 10, 58), second)
    for q in range(9):                                          # like a parcel
        a = gap + math.tau * (q + 1) / N; o = P(math.cos(a), 0, math.sin(a)); t_ = np.cross(U, o); k = 1.28 * (1.0, 0.92, 1.05, 0.66, 0.95, 1.0, 0.86, 1.05, 0.95)[q]; R0 = max(rad(y, a) for y in (-200, 0, -350)) + 150
        gy = land(o @ S * R0, o @ G * R0) + 12; b = o * R0; coat = subject if q % 2 == 0 else second
        for s in (-1, 1):                                       # everybody shuffles round
            rod_([b + U * gy + t_ * s * 46 * k + o * 20, b + U * (gy + 235 * k) + t_ * s * 30 * k], 44 * k, 40 * k, second if coat is subject else subject, "great legs"); w.part = "great shoes"
            f = b + U * (gy + 4) + t_ * s * 50 * k + o * 24
            if ok(f):
                w.plate(f + U * 12, U, W.unit(-o + t_ * s * 0.3), (40 * k, 24, 74 * k), second if coat is subject else subject)
        c = b + U * (gy + 350 * k); solid(c, (t_, o, U), (84 * k, 48 * k, 138 * k), int(60 * k), (52 * k, 19, 54 * k), coat, "great coats")
        hd = b + U * (gy + 545 * k) + o * 4; solid(hd, (t_, o, U), (54 * k, 50 * k, 60 * k), int(40 * k), (34 * k, 15, 34 * k), second if coat is subject else leaf_, "great heads")
        solid(hd + U * 26 * k, (t_, o, U), (62 * k, 58 * k, 52 * k), int(34 * k), (39 * k, 14, 39 * k), coat if q % 3 else leaf_, "great hats", keep=lambda e: e[2] > 0.05)
        if q % 3 == 0:
            solid(hd + U * 92 * k, (t_, o, U), (20, 20, 20), 12, (16, 12, 16), second if coat is subject else subject, "great hats")
        for s in (-1, 1):                                       # holding on
            sh = b + U * (gy + 440 * k) + t_ * s * 80 * k; pts = [sh]; last = (q == 8 and s == -1) or (q == 0 and s == 1)
            for v in (0.35, 0.7, 1.0):
                aa = a - s * v * math.pi / N * (0.94 if not last else 0.80); e = P(math.cos(aa), 0, math.sin(aa)); r = max(rad(0, aa), rad(-150, aa), rad(150, aa)) + 112; pts.append(e * r + U * (sh @ U + (1.28 - k) * 170 * v + 26 * math.sin(3 * v)))
            rod_(pts, 50 * k, 40 * k, coat, "great arms", 34)
            if last:                                            # is that you?
                d = W.unit(pts[-1] - pts[-2])
                for m in (-1, 0, 1):
                    w.part = "great fingers"; w.plate(pts[-1] + d * 34 + U * 23 * m, W.unit(pts[-1]), W.unit(d + U * 0.3 * m), (17, 14, 62), second if coat is subject else subject)
    a = gap + 0.10; o = P(math.cos(a), 0, math.sin(a)); c = o * 890; gy = land(c @ S, c @ G); f = W.unit(-o + 0.5 * np.cross(U, o)); x = np.cross(U, f); c = c + U * (gy + 86)
    solid(c, (x, U, f), (34, 38, 78), 56, (25, 14, 27), second, "great dog"); solid(c + f * 88 + U * 62, (x, U, f), (30, 30, 40), 34, (20, 13, 21), second, "great dog head")
    for s in (-1, 1):
        for z in (-54, 50):
            rod_([c + x * s * 24 + f * z - U * 30, c + x * s * 26 + f * z - U * 82], 18, 18, second, "great dog", 26)
        w.part = "great dog ears"; w.plate(c + f * 82 + U * 70 + x * s * 38, x, W.unit(-U + 0.3 * x * s), (26, 11, 44), subject)
    rod_([c - f * 80 + U * 20, c - f * 118 + U * 66, c - f * 122 + U * 112], 15, 15, second, "great dog", 26)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great fingers", "great dog ears", "great dog head", "great dog", "great shoes", "great heads", "great hats", "great arms", "great coats", "great legs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(330, 60, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-790, 150, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 860, 343).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -330, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Clawmachine", "membrane": "Inthepalm", "cytoplasm": ("Oakfall", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
