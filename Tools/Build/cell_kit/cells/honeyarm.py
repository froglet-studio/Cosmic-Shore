"""A bear with one whole arm down a hollow tree after the honey, and its cheek squashed against the bark, and about four hundred bees round its head.

It has got hold of some. It can not get its fist out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "honeyarm"
SEED = 4007
NAME = "It Is Nearly Worth It"
DESCRIPTION = "It is a very small hole. It was made by a woodpecker, for a woodpecker. And it goes in, and it goes down, and there is a warm sort of a smell. And the bear had a think about it, and it put one claw in. And then it put a hand in. And that was Tuesday. And it has got hold of some. You can tell by the face. It has got its cheek flat up against the bark, and its eyes shut, and its tongue out at the side. And the thing is, it would come out if it let go. And it is not going to let go. And they are coming out of every other hole there is, they are ever so cross, they are going in its ears. And one has gone up its nose. And it says ow. And it says ow. And then you can see it give it another little stretch. Fly in under the elbow, round the light, through the bees, and out by the door at the bottom. There is some running down the back. Nobody has told it."
ORIGIN = {
    "maker": "a hollow lime tree, sixty pounds of honey, and one long arm",
    "today": "a flora feeds the bees",
    "needs": "a flora that feeds the bees, that feed a bear, that is stuck in the flora",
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
    T_ = P(-700, 0, 330); gy = land(T_ @ S, T_ @ G); R = lambda y: 178 - 26 * (y - gy) / 1200 + 150 * max(0, 1 - (y - gy) / 190) ** 2; ctr = lambda y: T_ + U * y + S * 20 * math.sin(y / 230); dr = lambda a: P(math.cos(a), 0, math.sin(a))
    hole = ctr(330) + dr(0.25) * R(330); door = ctr(-430) + dr(0.95) * R(-430); holes = ((hole, 74), (door, 92), (ctr(90) + dr(1.2) * R(90), 40), (ctr(560) + dr(1.3) * R(560), 40)); w.part = "great trunk"
    for i, y in enumerate(np.arange(gy + 30, 800, 44)):
        m = int(math.tau * R(y) / 50)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m; p = ctr(y) + dr(a) * (R(y) + 8 * math.sin(6 * a + y / 80))
            if ok(p) and np.linalg.norm(p) < 1085 and all(np.linalg.norm(p - h) > r + 14 for h, r in holes):
                w.plate(p, dr(a), U, (math.tau * R(y) / m * 0.92, 5, 40), leaf_)
    for m in range(6):
        b = math.tau * m / 6 + 0.4; a = ctr(560 + 34 * m); e = P(math.cos(b), 0.7, math.sin(b)); r_ = [p for p in W.resample([a + e * 150, a + e * 270, a + e * 390 + U * 40], 38) if ok(p) and np.linalg.norm(p) < 1085]
        if len(r_) > 2:
            w.part = "boughs"; T.stem(w, r_, lambda t: 40 - 18 * t, 7, 38, second, thick=9)
    for k in range(90):
        a = k * W.GOLDEN; q = 160 + 300 * ((k * 0.7549) % 1); p = ctr(720) + P(math.cos(a) * q, 130 - 260 * ((k * 0.5698) % 1), math.sin(a) * q)
        if ok(p) and np.linalg.norm(p) < 1098 and np.linalg.norm(p - hole) > 300:
            w.part = "leaves"; w.plate(p, W.unit(U + 0.6 * T.round_about(U, k)), T.round_about(U, 2.1 * k), (66, 12, 88), second)
    for i, (h, r) in enumerate(holes):                          # some running down
        o = W.unit(P((h - T_) @ S, 0, (h - T_) @ G)); x = np.cross(U, o)
        for v in range(3 if r < 60 else 5):
            L = 120 + 90 * ((v * 0.618 + i * 0.3) % 1); q = h + o * 30 - U * r * 0.9 + x * (v - 2) * r * 0.36; rod_([q, q - U * L], 26, 24, second, "great honey", 34); w.part = "great honey"; w.plate(q - U * (L + 14), o, U, (36, 34, 32), second)
    # one whole arm
    k = 1.7; hd = hole + P(212, 40, 96); bc = P(-250, -190, 620); f = W.unit(hd - bc); up = f; fz = W.unit(P(-0.90, 0, 0.10)); fz = W.unit(fz - up * (fz @ up)); x = np.cross(up, fz)
    mid = bc * 0.55 + hd * 0.45 - f * 20; solid(mid - f * 90, (x, up, fz), (150, 250, 140), 150, (54, 17, 58), subject, "great bear"); hip = mid - f * 300; solid(hip, (x, up, fz), (165, 150, 160), 100, (54, 17, 56), subject, "great bear")
    hf = W.unit(P(-0.42, 0.30, 0.86)); hu = W.unit(U + 0.35 * S - hf * ((U + 0.35 * S) @ hf)); hx = np.cross(hu, hf); solid(hd, (hx, hu, hf), (128, 116, 120), 92, (46, 18, 48), subject, "great bear head"); solid(hd + hf * 122 - hu * 26, (hx, hu, hf), (62, 48, 56), 30, (32, 22, 34), second, "great snout"); w.part = "great nose"; w.plate(hd + hf * 186 - hu * 6, hf, hx, (34, 26, 48), leaf_)
    for s in (-1, 1):
        w.part = "great eyes shut"; [w.plate(hd + hf * 126 + hx * (s * 58 + 17 * (m - 1)) + hu * (34 + 9 * (m - 1) ** 2), hf, W.unit(hx + hu * 0.6 * (m - 1)), (13, 22, 19), leaf_) for m in range(3)]
        for m in range(7):
            b = math.pi * m / 6; w.part = "great ears"; w.plate(hd + hu * 112 + hx * s * 82 + (hx * math.cos(b) + hu * math.sin(b)) * 42, hf, W.unit(-hx * math.sin(b) + hu * math.cos(b)), (28, 26, 24), subject)
        kn = hip + x * s * 120 + P(0, -90, 40); ft = P(kn @ S + s * 30, 0, kn @ G + 20); ft = ft + U * (land(ft @ S, ft @ G) + 50); w.part = "great bear legs"; r_ = [p for p in W.resample([hip + x * s * 90, kn, ft], 44) if ok(p)]; T.stem(w, r_, lambda t: 84 - 22 * t, 9, 44, subject, thick=18) if len(r_) > 2 else None
        solid(ft + G * 40, (S, U, G), (60, 34, 84), 24, (38, 26, 42), subject, "great feet")
    rod_([hd + hf * 176 - hu * 60 + hx * 30, hd + hf * 190 - hu * 110 + hx * 46, hd + hf * 176 - hu * 150 + hx * 50], 42, 18, leaf_, "great tongue", 30)
    sh = mid + f * 130; w.part = "great arm"; T.stem(w, W.resample([sh - S * 90, (sh + hole) / 2 + G * 40 - U * 40, hole + dr(0.25) * 40], 40), lambda t: 82 - 22 * t, 10, 40, subject, thick=18)
    el = sh + P(170, -10, 90); hn = sh + P(270, 170, 60); w.part = "great arm"; T.stem(w, W.resample([sh + S * 60, el, hn], 40), lambda t: 74 - 18 * t, 9, 40, subject, thick=18); solid(hn + U * 40, (S, U, G), (58, 60, 40), 26, (36, 24, 36), subject, "great paw"); [rod_([hn + U * 92 + S * 27 * (m - 1.5), hn + U * 130 + S * 34 * (m - 1.5)], 15, 15, leaf_, "great claws", 36) for m in range(4)]
    for i in range(130):                                        # they are ever so cross
        a = i * W.GOLDEN; h = 1 - 2 * ((i * 0.7549) % 1); q = math.sqrt(1 - h * h); r = 190 + 260 * ((i * 0.5698) % 1); p = hd + P(q * math.cos(a), 0.8 * h, q * math.sin(a)) * r
        if ok(p) and np.linalg.norm(p) < 1085 and np.linalg.norm(p - hd) > 185:
            d = W.unit(T.round_about(U, 2.3 * i) + 0.3 * U); w.part = "great bees"; w.plate(p, U, d, (19, 19, 32), second); w.plate(p + U * 22, U, np.cross(d, U), (14, 6, 46), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great nose", "great eyes shut", "great tongue", "great claws", "great snout", "great ears", "great bear head", "great paw", "great feet", "great arm", "great bear", "great bear legs", "great bees", "great honey")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 160, 1085).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(520, 420, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(60, 980, 430).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(230, -330, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Beehivecut", "cytoplasm": ("Orchard", "clumps"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Midge", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Siskin", "Space"))]
HIVES = []
