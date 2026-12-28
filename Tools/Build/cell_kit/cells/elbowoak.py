"""An oak so old and so wide that it has got tired of holding its arms up. They come out over the core, down to the ground, have a rest on their elbows, and go up again. It has grey moss hung all over it like washing.

It is wider than it is tall by a very long way.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "elbowoak"
SEED = 5101
NAME = "It Has Put Its Elbows on the Table"
DESCRIPTION = "It is not a tall tree. People are quite surprised, they have come a long way, and they get out of the car and say, oh. And then they go on looking, because it is still going. It starts here and it goes over to there, and there is a bit behind the shop. It used to hold them all up. It did that for about three hundred years, straight out sideways, with nothing under them, which you try, with a bag of shopping. And then one afternoon it was very hot and there was nobody about, and it just let one down. Only on the elbow. Only for a minute. The ground was lovely. It has got eight of them down now, and not one of them has got up, and the ends have all gone off up again into the light as if nothing had happened. There is a man who goes round it in the evening and asks people not to sit on the arms. Everybody has sat on the arms. Fly in under one, there is a lot of room, mind the moss, once round the light, and out by whichever elbow you like. No need to get up."
ORIGIN = {
    "maker": "one hot afternoon, with nobody about",
    "today": "a flora is hanging off an arm and says that it is not a moss at all",
    "needs": "a flora is sitting where you are not to sit",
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
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    def land(x, z):
        return -545 - 0.00022 * (x * x + z * z) + 14 * math.sin(x / 130 + z / 190)
    for i in range(27):
        for j in range(27):
            x, z = -1040 + 80 * (i + 0.5 * (j % 2)), -1040 + 80 * j; p = at(x, land(x, z), z); r = np.linalg.norm(p)
            if 560 < r < 1115 and (i * 3 + j * 5) % 13:
                w.part = "great ground"; w.plate(p, W.unit(U + 0.06 * math.sin(i + j) * X), G if (i + j) % 2 else X, (68, 12, 68), second)
    n = 8; arms = []
    for k in range(n):                                          # out, and down for a rest, and up again
        a = math.tau * (k + 0.5) / n + 0.05 * math.sin(3 * k); b = 0.22 * math.sin(2.1 * k + 1); up = 70 + 120 * math.sin(1.7 * k) ** 2; far = 760 + 50 * math.sin(2.3 * k); o = lambda c: X * math.cos(c) + G * math.sin(c)
        g = lambda c, R: land(R * math.cos(c), R * math.sin(c))
        q = [at(0, -590) + o(a) * 130, at(0, -470) + o(a) * 300, at(0, -250) + o(a) * 480, at(0, up * 0.5) + o(a + b * 0.2) * 575, at(0, up + 40) + o(a + b * 0.45) * 660, at(0, up - 60) + o(a + b * 0.7) * 745, at(0, -260) + o(a + b * 0.9) * 790, at(0, g(a + b, far) + 34) + o(a + b) * far, at(0, g(a + b, 850) + 60) + o(a + b * 1.15) * 855, at(0, -330) + o(a + b * 1.3) * 915, at(0, -190 + 60 * math.sin(3 * k)) + o(a + b * 1.4) * 930]
        q = [p for p in q if np.linalg.norm(p) < 1108]; q = W.resample(q, 28); arms.append(q); w.part = "great arms"; T.stem(w, q, lambda s: 76 - 60 * s ** 0.7, 9, 28, subject, thick=12)
        for m in range(5):                                      # and all the little ones, off up into the light
            v = 0.30 + 0.12 * m; i0 = int(v * len(q)); p0 = q[i0]; e = 1 if m % 2 else -1; d = W.unit(U * 0.9 + np.cross(U, o(a)) * 0.7 * e + o(a) * 0.35 * math.sin(m + k)); L = 170 + 60 * math.sin(2.7 * m + k); st = [p0 + d * 30, p0 + d * L * 0.5 + U * 20, p0 + d * L + U * 60]
            st = [p if np.linalg.norm(p) > 480 else p * 480 / np.linalg.norm(p) for p in st]; st = [p for p in st if np.linalg.norm(p) < 1105]
            if len(st) < 3:
                continue
            w.part = "great twigs"; T.stem(w, W.resample(st, 27), lambda s: 18 - 9 * s, 5, 27, subject, thick=10); c = st[-1] + U * 30
            for j in range(17):
                f = np.asarray(W.fibonacci(17)[j]); f = W.unit(X * f[0] + U * f[1] + G * f[2]); p = c + f * 84 - U * (f @ U) * 40
                if 470 < np.linalg.norm(p) < 1120:
                    w.part = "great leaves"; w.plate(p, W.unit(f + 0.5 * U), T.round_about(f, 2.1 * j + k), (42, 12, 46), leaf_)
        c = q[-1] + U * 20
        for j in range(20):
            f = np.asarray(W.fibonacci(20)[j]); f = W.unit(X * f[0] + U * f[1] + G * f[2]); p = c + f * 98 - U * (f @ U) * 40
            if 470 < np.linalg.norm(p) < 1120:
                w.part = "great leaves"; w.plate(p, W.unit(f + 0.5 * U), T.round_about(f, 2.1 * j + k), (44, 12, 48), leaf_)
        for m in range(15):                                     # moss, like washing
            i0 = int((0.24 + 0.034 * m) * len(q)); p0 = q[i0] - U * (82 - 60 * (i0 / len(q)) ** 0.8) + np.cross(U, o(a)) * 24 * math.sin(3 * m); L = 90 + 110 * ((m * 0.618 + k * 0.37) % 1); s0 = [p0 - U * L * v + X * 8 * math.sin(5 * v + m) for v in np.linspace(0.02, 1, 6)]
            s0 = [p for p in s0 if np.linalg.norm(p) > 460 and p @ U > land(p @ X, p @ G) + 30 and np.linalg.norm(p) < 1115]
            if len(s0) > 2:
                rod_(s0, 25, 10, second, "great moss", 30)
    for k in range(26):                                         # what it is all standing on
        a = math.tau * k / 26; o = X * math.cos(a) + G * math.sin(a); s0 = [at(0, -600) + o * 150, at(0, -590) + o * 260, at(0, land(400 * math.cos(a), 400 * math.sin(a)) + 16) + o * (390 + 50 * math.sin(3 * k))]
        if k % 3:
            rod_(s0, 34, 26, subject, "great feet", 36)
    for k, x in enumerate((-250, 210)):                         # everybody has sat on the arms
        z = 860; c = at(x, land(x, z) + 62, z); f = W.unit(-G - X * 0.2 * (1 if x > 0 else -1)); sd = np.cross(U, f); solid(c, (sd, U, f), (30, 46, 25), 22, (21, 12, 22), lambda e: leaf_ if k else second, "small people"); h = c + U * 74; solid(h, (sd, U, f), (24, 25, 24), 15, (18, 11, 18), lambda e: second if k else leaf_, "small people")
        for e in (-1, 1):
            rod_([c - U * 34 + sd * e * 15, c - U * 40 + sd * e * 17 + f * 52, c - U * 62 + sd * e * 18 + f * 60], 18, 18, leaf_, "small people", 32)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small people", "great leaves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 330, 1060).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-540, 420, 850).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 860, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(380, -330, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Octopus", "membrane": "Swamphouse", "cytoplasm": ("Joinery", "clumps"), "sky": "Lanterns"}
FLORA = [
    {"species": "MossBeard", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Time"), ("Siskin", "Space"), ("Hedgehog", "Mass"), ("Firefly", "Charge"), ("Swallow", "Space"), ("Butterfly", "Time"))]
HIVES = []
