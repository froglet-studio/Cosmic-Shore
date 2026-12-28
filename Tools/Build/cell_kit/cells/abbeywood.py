"""An abbey with no roof. The roof went five hundred years ago, and the trees came in and stood where the pillars had been, in two rows, and they have met over the top. The core is in the middle, in front of the big round window.

They are very quiet. One of them has coughed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "abbeywood"
SEED = 5039
NAME = "They Have Been Standing Since the Second Hymn"
DESCRIPTION = "The king wanted the lead. So they came with ladders, and they had the lead off, and then it rained in, and the monks all went to live with their sisters. There were some stairs, that somebody took for a barn. And there was just the outside of it, for a while, with the sky in. Then one day there was an ash tree in the doorway. It did not like to come in. It stood at the back. And then there was another one, and they had a look at each other, and they went and stood down the sides, because that is where you stand. Nobody told them. They have got the height about right. They go up, and they lean over, and they join hands at the top, just like it was before, only it moves a bit, and it is green, and there are birds in it, which there always were. The owl does the sermon. It is one word. When the sun comes through the round window they all go gold down the one side. Fly in at the west door, up between the rows, once round the light, through the window where the glass was, and take your hat off."
ORIGIN = {
    "maker": "some lead, and five hundred years",
    "today": "a flora is late, and is standing at the back",
    "needs": "a flora is in the pulpit, and has not prepared anything",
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
    zw = -560                                                   # the big round window
    ring = lambda r, n, a=0.0: [at(r * math.cos(b + a), 40 + r * math.sin(b + a), zw) for b in np.linspace(0, math.tau, n)]
    rod_(ring(560, 66), 44, 40, leaf_, "great window", 56); rod_(ring(500, 60), 22, 26, leaf_, "great window", 56); rod_(ring(150, 24), 28, 30, leaf_, "great window", 42)
    for k in range(12):
        b = math.tau * k / 12; d = X * math.cos(b) + U * math.sin(b); c0 = at(0, 40, zw); rod_([c0 + d * r for r in np.linspace(172, 480, 8)], 24, 30, leaf_, "great window", 48); b2 = b + math.pi / 12; d2 = X * math.cos(b2) + U * math.sin(b2)
        rod_([c0 + d2 * 405 + (X * math.cos(q) + U * math.sin(q)) * 66 for q in np.linspace(0, math.tau, 15)], 17, 24, leaf_, "great window", 30)
        w.part = "great glass"
        for r, wd in ((225, 74), (300, 118)):
            w.plate(c0 + d2 * r, G, d2, (wd, 14, 62), subject)
        if k % 5 != 2:                                          # there is some of it left
            w.plate(c0 + d2 * 405, G, d2, (78, 9, 78), subject)
        d3 = X * math.cos(b) + U * math.sin(b); w.plate(c0 + d3 * 92, G, d3, (40, 9, 66), subject)
    for e in (-1, 1):                                           # the walls that are left, with windows in
        for k in range(6):
            z = -470 + 205 * k; tops = 330 + 190 * math.sin(1.9 * k + e) ** 2 - 60 * (k > 3); x = e * 800
            for y in np.arange(-700, tops, 62):
                for dz in (-78, -40):
                    p = at(x, y, z + dz + 20)
                    if np.linalg.norm(p) < 1120:
                        w.part = "great walls"; w.plate(p, X * e, U, (36, 40, 57), leaf_)
            arch = [at(x, -260, z + 14), at(x, 60, z + 14)] + [at(x, 60 + 150 * math.sin(q), z + 78 - 64 * math.cos(q) * (1 if q < 1.5 else 1)) for q in np.linspace(0.2, math.pi - 0.2, 9)] + [at(x, 60, z + 142), at(x, -260, z + 142)]
            if tops > 220:
                arch = [p for p in arch if np.linalg.norm(p) < 1115]
                if len(arch) > 4:
                    rod_(W.resample(arch, 36), 24, 26, leaf_, "great walls", 48)
    for e in (-1, 1):                                           # where the pillars had been
        for k in range(6):
            z = -440 + 190 * k; j = 0.6 * math.sin(2.3 * k + e); x = e * (590 + 24 * math.sin(3 * k)); q = [at(x, -800, z), at(x + 10 * j, -500, z + 14 * j), at(x - e * 6, -150, z), at(x - e * 10, 160, z + 16 * j), at(x - e * 70, 420, z + 10), at(x - e * 230, 640, z + 14 * j), at(x - e * 420, 760, z + 20), at(-e * 20, 800, z + 34 * e)]; q = [p for p in q if np.linalg.norm(p) < 1118]; q = W.resample(q, 30); w.part = "great trees"; T.stem(w, q, lambda s: 50 - 34 * s, 8, 30, second, thick=12)
            for m in range(3):                                  # and lean over, and join hands
                i0 = int(len(q) * (0.60 + 0.10 * m)); f = 1 if m % 2 else -1; z2 = [q[i0], q[i0] - X * e * 60 + U * 86 + G * 70 * f, q[i0] - X * e * 150 + U * 130 + G * 130 * f, q[i0] - X * e * 250 + U * 130 + G * 160 * f]; z2 = [p for p in z2 if np.linalg.norm(p) < 1110]
                if len(z2) > 2:
                    w.part = "great trees"; T.stem(w, W.resample(z2, 30), lambda s: 24 - 12 * s, 5, 30, second, thick=11)
    for i in range(430):                                        # only it moves a bit
        u = (i * 0.618) % 1; v = (i * 0.7549) % 1; a = math.pi * (0.13 + 0.74 * u); z = -560 + 1130 * v; r = 850 + 40 * math.sin(3 * i); p = at(r * math.cos(a) * 0.98, 60 + r * math.sin(a) * 0.98, z)
        if np.linalg.norm(p) > 1118:
            p = p * 1112 / np.linalg.norm(p)
        w.part = "great leaves"; n_ = W.unit(at(math.cos(a), math.sin(a), 0.3 * math.sin(i))); w.plate(p, W.unit(n_ + 0.35 * math.sin(1.3 * i) * X), T.round_about(n_, 2.1 * i), (56, 17, 62), subject)
    for i in range(-6, 7):                                      # the floor, with the grass through it
        for j in range(-6, 7):
            p = at(92 * i, -822 + 8 * math.sin(3 * i + 5 * j), 92 * (j + 0.5 * (i % 2)))
            if np.linalg.norm(p) < 1115 and (i * 7 + j * 3) % 11 != 4:
                w.part = "great floor"; w.plate(p, W.unit(U + 0.05 * math.sin(i + 2 * j) * X), G, (82, 14, 82), leaf_ if (i + j) % 2 else second)
    for e in (-1, 1):                                           # seven at the front who got a seat
        for k in range(4):
            c = at(e * 270, -742, 300 + 120 * k)
            if np.linalg.norm(c) < 1100:
                rod_([c + X * v for v in np.linspace(-130, 130, 6)], 40, 14, second, "small pews", 54); rod_([c + X * v + G * 26 + U * 40 for v in np.linspace(-130, 130, 6)], 14, 46, second, "small pews", 54)
    pc = at(-300, -560, -350)                                   # the owl does the sermon
    for m in range(8):
        b = math.tau * m / 8; d = X * math.cos(b) + G * math.sin(b)
        for h in (0, 46):
            w.part = "small pulpit"; w.plate(pc + d * 62 + U * h, d, U, (46, 13, 42), leaf_)
    rod_([pc - U * v for v in (40, 90, 140, 190, 240)], 36, 36, leaf_, "small pulpit", 50); oc = pc + U * 120; f = W.unit(G + X * 0.35); sd = np.cross(U, f); solid(oc, (sd, U, f), (46, 66, 40), 36, (26, 13, 27), lambda e: subject, "small owl")
    for e in (-1, 1):
        w.part = "small owl"; w.plate(oc + U * 34 + sd * e * 20 + f * 46, f, U, (32, 14, 32), leaf_); w.plate(oc + U * 34 + sd * e * 20 + f * 60, f, U, (13, 11, 13), second); w.plate(oc + U * 78 + sd * e * 26, W.unit(sd * e + 0.6 * U), U, (16, 12, 34), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small owl", "small pulpit", "small pews", "great window", "great glass")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -40, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-420, 120, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-300, 360, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(160, -560, 940).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Cathedralworks", "cytoplasm": ("Leaf", "even"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Owl", "Space"), ("Badger", "Mass"), ("Butterfly", "Charge"), ("Starling", "Space"), ("Duskbat", "Time"))]
HIVES = []
