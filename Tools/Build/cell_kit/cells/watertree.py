"""An old mulberry in a field with a spring coming out of it. The water comes out of a hole half way up the trunk, and goes over the core in one long jump, and lands in the grass.

It only does it when it has rained a lot.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "watertree"
SEED = 5381
NAME = "Somebody Has Left the Tree On"
DESCRIPTION = "It is a perfectly ordinary mulberry. It is a hundred and something. It is hollow, but at that age who is not. And under that field there is a lot of water, going about in the dark, minding its own business, and when it rains hard for three days the water comes up to see what is happening. It comes up through the roots. It comes up the inside of the tree, all the way, and there is a hole there, at about the height of a man, where a branch came off in his grandfather's time. And out it comes. Like a tap. It goes on for a day, or two days, and then it stops, and the tree just stands there with a wet front and does not say anything about it. A man came out to look at it, with his sheep. He has seen it before. He looked for a while. He said, somebody has left the tree on. Fly in at the hole with the water, out over the light with it, down on to the grass, and round through the sheep. You will want a towel."
ORIGIN = {
    "maker": "a lot of water that came up to see what was happening",
    "today": "a flora has moved to where it lands",
    "needs": "a flora is a hundred and something and does not say anything about it",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    def rad(y): return 172 + 120 * max(0, (-y - 260) / 420) ** 2 + 14 * math.sin(y / 60)
    ax = lambda y: at(-700 + 40 * math.sin(y / 260), y, -40)
    hole = at(-540, 210, 60)
    for i in range(23):
        y = -640 + 47 * i; r0 = rad(y); M = int(math.tau * r0 / 48)
        for m in range(M):
            v = math.tau * (m + 0.5 * (i % 2)) / M; p = ax(y) + ring(v) * (r0 + 18 * math.sin(5 * v + y / 90))
            if ok(p) and np.linalg.norm(p - hole) > 118:
                w.part = "great trunk"; w.plate(p, W.unit(ring(v) + 0.12 * math.sin(3 * m + i) * U), W.unit(U + 0.2 * math.sin(v * 3) * np.cross(U, ring(v))), (math.tau * r0 / M * 0.9, 14, 44), second)
    for m in range(16):                                         # where a branch came off in his grandfather's time
        v = math.tau * m / 16; n = W.unit(X + 0.1 * U + 0.35 * G); a = np.cross(n, U); a = W.unit(a); b = np.cross(a, n); o = a * math.cos(v) + b * math.sin(v); w.part = "great knot"; w.plate(hole + o * 116 + n * 12, W.unit(n * 0.6 + o), W.unit(np.cross(n, o)), (40, 20, 41), second)
    path = [hole - X * 60, hole + X * 60 + U * 40, at(-300, 440, 190), at(-20, 560, 240), at(270, 500, 260), at(500, 290, 270), at(650, -10, 280), at(735, -330, 290), at(760, -560, 300)]
    run = W.resample(path, 40); L = len(run)
    for i in range(1, L - 1):                                   # and out it comes
        p = run[i]; t = W.unit(run[i + 1] - run[i - 1]); u = i / L; n = W.unit(np.cross(t, G)); b = np.cross(t, n); ra = 62 + 78 * u ** 1.4; rb = 78 + 120 * u ** 1.3; M = 15 + int(12 * u)
        for m in range(M):
            v = math.tau * m / M; o = n * math.cos(v) * ra + b * math.sin(v) * rb; j = math.sin(12.9 * m + 0.4 * i); q = p + o * (1 + 0.10 * j)
            if ok(q) and (i + 3 * m) % 7 and not (u > 0.55 and (i * 5 + m * 3) % 4 == 0):
                w.part = "great water"; w.plate(q, W.unit(n * math.cos(v) / ra + b * math.sin(v) / rb), t, (19, 11, 41), subject)
    land_ = at(760, -590, 300)
    for i in range(150):                                        # you will want a towel
        v = i * W.GOLDEN; k = (i * 0.7549) % 1; e = ring(v) * (90 + 170 * k) + U * (40 + 240 * k * (1 - 0.6 * k) * (0.5 + 0.5 * math.sin(7 * i))); p = land_ + e
        if ok(p): w.part = "small splash"; w.plate(p, G, W.unit(e + U * 40), (15, 13, 34), subject)
    lumps = []
    for i, (x, y, z, q) in enumerate(((-760, 560, 60, 168), (-560, 720, 120, 172), (-830, 420, 190, 132), (-560, 640, -240, 160), (-330, 830, -60, 150), (-820, 520, -230, 136), (-300, 760, 260, 132), (-900, 300, -80, 120), (-60, 880, 60, 118))):
        c = at(x, y, z); w.part = "great boughs"; T.stem(w, [ax(360), (ax(420) + c) / 2 + U * 20, c], lambda t: 58 - 34 * t, 8, 45, second, thick=13); lumps.append((c, q))
    crown(lumps, 44, (52, 12, 56), leaf_, "great leaves")
    gy = lambda x, z: -640 + 26 * math.sin(x / 210) + 20 * math.cos(z / 170)
    for i in range(620):                                        # the field
        v = i * W.GOLDEN; R = 930 * math.sqrt((i + 0.5) / 620); x, z = R * math.cos(v), R * math.sin(v); p = at(x, gy(x, z), z); d = math.hypot(x - 760, z - 300); wet = d < 250 or abs(z - 300 - 0.0 * x) < 70 + 30 * math.sin(x / 90) and x < 760 and x > -300
        if ok(p):
            w.part = "small stream" if wet else "great field"; w.plate(p, W.unit(U + 0.1 * X * math.sin(x / 120)), X if wet else W.unit(X + 0.6 * G * math.sin(i)), (30, 11, 62) if wet else (50, 11, 58), subject if wet else leaf_)
    def sheep(b, f, Q, head):                                   # he came out to look at it, with his sheep
        sd = np.cross(U, f); solid(b + U * 74 * Q, (sd, U, f), (46 * Q, 46 * Q, 70 * Q), 62, (27 * Q, 17, 28 * Q), second, "small sheep"); h = b + U * (118 + head) * Q + f * 88 * Q; solid(h, (sd, U, f), (21 * Q, 24 * Q, 34 * Q), 20, (18 * Q, 12, 20 * Q), leaf_, "small sheep heads")
        for s in (-1, 1):
            w.part = "small sheep heads"; w.plate(h + sd * s * 30 * Q + U * 8 * Q, U, sd, (13 * Q, 10, 28 * Q), leaf_)
            for e in (-1, 1): rod_([b + sd * s * 24 * Q + f * e * 40 * Q + U * 40 * Q, b + sd * s * 24 * Q + f * e * 40 * Q], 13 * Q, 12, leaf_, "small sheep legs", 30)
    for x, z, a, q, h in ((-250, 640, 0.3, 1.25, 0), (40, 720, -0.5, 1.3, 14), (330, 690, 0.0, 1.2, -46), (-430, 470, 0.9, 1.1, -50), (560, 640, 2.6, 1.1, 0), (250, -600, 0.4, 1.2, 0)):
        sheep(at(x, gy(x, z) + 10, z), ring(-a), q, h)
    p = at(-60, gy(-60, 560) + 8, 540); folk(p, U, W.unit(X * 0.8 - G * 0.5), 1, second, leaf_, 1.5); w.part = "small hat"
    for m in range(8):
        v = math.tau * m / 8; w.plate(p + U * 232 + ring(v) * 38, U, ring(v), (28, 12, 34), leaf_)
    w.plate(p + U * 250, U, X, (44, 26, 44), leaf_); rod_([p + X * 86 + U * 190, p + X * 90 + U * 0], 13, 12, leaf_, "small stick", 34)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small sheep", "small people", "small hat")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 150, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-680, 330, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 860, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(520, -330, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hydrant", "membrane": "Barn", "cytoplasm": ("Ploughing", "streams"), "sky": "Longears"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Space"), ("Hedgehog", "Mass"), ("Bee", "Charge"), ("Hare", "Time"), ("Beetle", "Mass"), ("Mouse", "Time"))]
HIVES = []
