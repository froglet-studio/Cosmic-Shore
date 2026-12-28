"""A swarm of bees hanging off a bough in one great lump with the core in the middle of it, and a man underneath with a straw basket and a brave face.

Twenty thousand of them have left home and nobody has asked where they are going.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "beeswarm"
SEED = 4091
NAME = "She Will Know It When She Sees It"
DESCRIPTION = "They have all moved out. They got up from the table, twenty thousand of them, and they went out of the front door, and nobody had packed. And she sat down here. So they all sat down here. And they are holding on to her, and they are holding on to each other, and somebody at the bottom is holding on to nothing at all and being very good about it. And they have sent some girls out to look at places. And one has come back and she has found a chimney, and she is dancing it, look, it is that way, and it is so big, and it has got a view. And one has found a hole in a church. And one has found a post box, and she is the loudest. And there is a man underneath with a basket. He has put a clean sheet down. He has rubbed the basket with a bit of mint. He is saying, ladies. Fly in under the bough, round the light, in through the bees, and out where it is thin. Hum. It is only manners."
ORIGIN = {
    "maker": "twenty thousand sisters, and one who has not said",
    "today": "a flora holds out an arm",
    "needs": "a flora that has been sat on by a whole town",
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
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    tr = [P(700, y, 40 + 60 * math.sin(y / 230)) for y in np.arange(land(700, 40) + 24, 760, 48)]; tr = [p for p in tr if ok(p)]; w.part = "great trunk"; T.stem(w, tr, lambda t: 128 * (1.18 - 0.42 * t), 14, 48, second, thick=17, furrow=0.1)      # holds out an arm
    c = [P(660, 470, 50), P(480, 650, 50), P(190, 725, 50), P(-130, 735, 40), P(-420, 700, 120), P(-660, 600, 160)]; bg = [p for p in W.resample(c, 46)]; w.part = "great bough"; T.stem(w, bg, lambda t: 72 - 44 * t, 10, 46, second, thick=17, furrow=0.1)
    for m in range(6):
        v = math.tau * m / 6 + 0.3; o = P(math.cos(v), 0, math.sin(v)); g0 = land(700, 40); rod_([P(700, g0 + 120, 40) + o * 130, P(700, g0 + 30, 40) + o * 270], 44, 40, second, "great trunk", 48)
    k_ = 0
    for i in range(3, len(bg), 2):                              # leaves over the top of everybody
        for s in (-1, 1):
            d = W.unit(bg[min(len(bg) - 1, i + 1)] - bg[i - 1]); x = np.cross(U, d) * s; q = [bg[i] + x * 40, bg[i] + x * 130 + U * 60 + d * 30, bg[i] + x * 215 + U * 70 + d * 90]; k_ += 1
            if (i + (s > 0)) % 3 == 0:
                continue
            rod_(q, 15, 15, second, "great bough", 38)
            for j in range(7):
                o = T.round_about(U, j * 0.9 + i); p = q[-1] - x * 40 + o * 74 + U * 18 * math.sin(2 * j)
                if ok(p) and np.linalg.norm(p) < 1090:
                    w.part = "great leaves"; w.plate(p, W.unit(U + 0.4 * T.round_about(U, j)), o, (48, 13, 92), leaf_)
    # and they are holding on to each other
    def bee(p, f, n, k, a, b, tag):
        x = np.cross(n, f); w.part = tag; w.plate(p, n, f, (30 * k, 24 * k, 26 * k), a); w.plate(p - f * 26 * k, n, f, (30 * k, 24 * k, 22 * k), b); w.plate(p + f * 25 * k, n, f, (24 * k, 21 * k, 20 * k), b)
        w.part = tag + " wings"; [w.plate(p + n * 19 * k + x * s * 25 * k - f * 10 * k, W.unit(n + 0.3 * s * x), W.unit(x * s - f * 0.8), (17 * k, 9, 40 * k), leaf_) for s in (-1, 1)]
    N = 560
    for i in range(N):
        h = 1 - 2 * (i + 0.5) / N; a = i * W.GOLDEN; r = math.sqrt(1 - h * h); d = P(math.cos(a) * r, h, math.sin(a) * r); gap = d @ G > 0.55 and abs(d @ S + 0.12) < 0.42 and -0.34 < h < 0.36
        if gap:
            continue
        y = h * 560 if h > 0 else h * 640; q = 512 * r * (1 + 0.10 * h) + (30 if i % 3 == 0 else 0); p = P(math.cos(a) * q, y, math.sin(a) * q)
        nr = np.linalg.norm(p)
        if nr < 500:
            p = p * 500 / nr
        if p @ U < land(p @ S, p @ G) + 60 or min(np.linalg.norm(p - b) for b in bg) < 96:
            continue
        n = W.unit(p); f = W.unit(U + 0.5 * T.round_about(U, 3 * a)); f = W.unit(f - n * (f @ n)) if abs(f @ n) < 0.97 else T.round_about(n, a); bee(p, f, n, 1.18, subject, subject, "great bees")
    for i in range(46):                                         # they have sent some girls out
        a = i * W.GOLDEN; r = 690 + 270 * ((i * 0.7549) % 1); y = -330 + 760 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, y, math.sin(a) * r)
        if ok(p) and np.linalg.norm(p) < 1070 and p @ G > -500 and not (p @ G > 640 and abs(p @ S) < 260):
            f = W.unit(P(-math.sin(a), 0.3 * math.sin(2 * a), math.cos(a))); bee(p, f, W.unit(U - f * (U @ f)), 1.0, subject, second, "scouts")
    s_, g_ = -500, 520; y = land(s_, g_) + 24; Q = 1.35; hp = P(s_, y + 176 * Q, g_); f = W.unit(P(0.55, 0, 0.75)); x = np.cross(U, f); person(hp, U, f, Q, (((-92, 130, 70), (-70, 176, 150)), ((92, 130, 70), (70, 176, 150))), (((-34, -88, 6), (-44, -172, 0)), ((34, -88, 6), (44, -172, 0))), leaf_, True, second, second, second, "great man")
    sk = hp + f * 190 * Q + U * 236 * Q                         # and a basket, upside down
    for i in range(6):
        rr = (34, 56, 72, 80, 84, 86)[i]; m = max(6, int(math.tau * rr / 34)); [setattr(w, 'part', 'great skep') or w.plate(sk - U * (70 - 27 * i) + (x * math.cos(b) + f * math.sin(b)) * rr, x * math.cos(b) + f * math.sin(b), x * -math.sin(b) + f * math.cos(b), (25, 16, math.tau * rr / m * 0.92), subject if i % 2 else second) for b in np.arange(0, math.tau - 0.01, math.tau / m)]
    for i in range(6):                                          # a clean sheet
        for j in range(5):
            p = P(-60 + 62 * (i - 2.5), 0, 800 + 58 * (j - 2)); p = p + U * (land(p @ S, p @ G) + 44)
            if ok(p):
                w.part = "great sheet"; w.plate(p, U, S, (54, 13, 58), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great skep", "great sheet", "great bees", "great bees wings", "scouts")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, -80, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-930, 60, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 300, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -360, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hive", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Bee", "streams"), "sky": "Hollowtree"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Time"), ("Moth", "Space"))]
HIVES = []
