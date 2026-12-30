"""A spruce as thick as a house with a violin halfway out of it, the core where the sound will be, and an old man with a chisel standing back to look.

The left side is still a tree.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "violinwood"
SEED = 4153
NAME = "There Was One in There All Along"
DESCRIPTION = "You go round the wood and you knock on them. You knock, and you put your ear on it, and you wait. And that one says, plank. And that one says, plank. And that one says, shed. And then you get to one, up at the cold end, that has been standing in the wind for three hundred years, and you knock, and it says, oh. And that is the one. And you do not make it, that is what nobody understands. It is in there. You just take off all of the bits that are not it. And he has been eleven years, and he has got one side out, and it is all curves, and it is ever so thin. And the other side is still a tree. It has got a bird in it. And he will not start on that until she has finished with the nest. And when the wind blows, look, half of it rustles and the other half hums. Fly in under the strings, round the light, up behind the neck, and out round the curl at the top. Listen. It is only tuning up."
ORIGIN = {
    "maker": "three hundred years of wind, and a man who can hear what is in there",
    "today": "a flora is knocked on and listened to",
    "needs": "a flora that has had a tune in it since before there were any",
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
    half = lambda y: float(np.interp(y, (-545, -500, -400, -250, -120, 0, 110, 230, 350, 440, 490), (330, 590, 770, 790, 650, 520, 540, 660, 640, 480, 250)))
    ys = np.linspace(-545, 490, 260); right = W.resample([P(-half(y), y, 0) for y in ys], 46); left = W.resample([P(min(half(y) + 30, 740), y, 0) for y in ys], 46)
    for i in range(len(right) - 1):                             # and it is all curves, and it is ever so thin
        a, b = right[i], right[i + 1]; d = W.unit(b - a); n = np.cross(d, G)
        for j in range(6):
            w.part = "great ribs"; w.plate((a + b) / 2 + G * 45 * (j - 2.5), n, d, (42, 15, 44), subject)
        for s in (-1, 1):
            w.part = "great edges"; w.plate((a + b) / 2 + G * s * 152 - n * 6, G, d, (34, 22, 44), second)
    flats = lambda x, y: abs(x) < half(y) - 26
    if True:                                                    # the belly of it, with the way in
        for i, y in enumerate(np.arange(-520, 480, 46)):
            for j, x in enumerate(np.arange(-790, 60, 46)):
                r = math.hypot(x, y); f1 = abs(x + 385 + 40 * math.sin((y + 70) / 110)) < 26 and -250 < y < 130
                if flats(x, y) and r > 500 and not f1:
                    arch = 40 * (1 - (abs(x) / half(y)) ** 2); w.part = "great belly"; w.plate(P(x, y, 172 + arch), W.unit(G + S * 0.10 * x / half(y)), U, (43, 13, 43), subject)
                if flats(x, y) and r > 470 and j % 2 == 0:
                    w.part = "great back"; w.plate(P(x, y, -172 - 30 * (1 - (abs(x) / half(y)) ** 2)), -G, U, (74, 13, 43), subject)
    for q in (P(-392, -262, 196), P(-372, 140, 206)):
        for j in range(8):
            v = math.tau * j / 8; o = S * math.cos(v) + U * math.sin(v); w.part = "great f holes"; w.plate(q + o * 34, G, np.cross(G, o), (17, 22, 27), second)
    tr = [p for y in np.arange(-540, 880, 47) for p in [P(720 - 0.10 * y + 30 * math.sin(y / 190), y, -40)] if np.linalg.norm(p) < 1000]     # and the other side is still a tree
    w.part = "great spruce"; T.stem(w, tr, lambda t: 205 - 62 * t, 20, 47, second, thick=17, furrow=0.13)
    for i in range(len(left) - 1):                              # coming out of it
        a, b = left[i], left[i + 1]; d = W.unit(b - a)
        if i % 3 != 2:
            for j in range(6):
                if (i * 3 + j * 5) % 7 > 1:
                    w.part = "great ribs"; w.plate((a + b) / 2 - S * 34 + G * 45 * (j - 2.5), np.cross(d, G), d, (42, 15, 44), subject)
    for m in range(18):                                         # half of it rustles
        y = -230 + 58 * m; o = W.unit(P(0.75 + 0.2 * math.sin(m), -0.12, math.sin(2.4 * m))); b = P(720 - 0.10 * y, y, -40) + o * 150; L = 250 - 7 * m; q = [b, b + o * L * 0.5 - U * 20, b + o * L - U * 10]
        if np.linalg.norm(q[2]) > 1090:
            q[2] = q[2] * 1080 / np.linalg.norm(q[2]); q[1] = (q[0] + q[2]) / 2 - U * 14
        rod_(q, 21, 20, second, "great boughs", 42)
        for k, p in enumerate(W.resample(q, 34)[1:]):
            x = np.cross(U, o)
            for s in (-1, 1):
                e = p + x * s * (34 + 4 * k); w.part = "great needles"
                if ok(e) and np.linalg.norm(e) < 1095:
                    w.plate(e - U * 14, W.unit(U + 0.3 * s * x), W.unit(x * s + o * 0.7 - U * 0.3), (30, 12, 86 - 7 * k), leaf_)
    rod_([P(0, 500, 60), P(0, 700, 80), P(0, 880, 70)], 92, 60, second, "great neck", 47)                                 # and round the curl at the top
    for i in range(34):
        t = i / 33; a = -0.5 * math.pi + 2.0 * math.tau * t * 0.92; r = 132 * (1 - 0.80 * t); c = P(0, 930, 110); p = c + G * math.sin(a + 0.5 * math.pi) * r - U * math.cos(a + 0.5 * math.pi) * r * 0.9; d = G * math.cos(a + 0.5 * math.pi) + U * math.sin(a + 0.5 * math.pi) * 0.9
        if np.linalg.norm(p) < 1100:
            w.part = "great scroll"; w.plate(p, np.cross(W.unit(d), S), W.unit(d), (100 + 40 * t, 22, max(12, math.tau * 0.92 * 2 * r / 34 * 0.95)), subject)
    for k in range(4):                                          # peg, peg, peg, peg
        s = -1 if k % 2 else 1; y = 760 + 38 * k; rod_([P(s * 52, y, 74), P(s * 176, y, 74)], 20, 20, leaf_, "great pegs", 40); w.part = "great pegs"; w.plate(P(s * 200, y, 74), G, S, (58, 20, 40), leaf_)
        x = 54 * (k - 1.5); rod_([P(x * 0.45, 745, 150), P(x, 300, 420), P(x * 1.25, -20, 560), P(x * 1.1, -330, 440), P(x * 0.8, -455, 300)], 12, 12, leaf_, "great strings", 46)
    for i in range(7):
        for j in range(5):
            x = 40 * (i - 3); y = -60 - 42 * j
            if not (j in (1, 2) and abs(i - 3) in (0, 2)):
                w.part = "great bridge"; w.plate(P(x * (1 + 0.10 * j), y, 545 - 9 * j), G, U, (38, 20, 40), second)
    for i in range(5):
        for j in range(5):
            x = (28 + 5 * j) * (i - 2); w.part = "great tailpiece"; w.plate(P(x, -480 + 42 * j, 270 + 30 * j), W.unit(G - 0.5 * U), W.unit(U + 0.6 * G), (26 + 5 * j, 20, 42), leaf_)
    s_, g_ = -330, 830; Q = 1.25; h = P(s_, land(s_, g_) + 22 + 176 * Q, g_); f = W.unit(P(0.55, 0, -0.65)); x = np.cross(U, f); person(h, W.unit(U - 0.10 * f), f, Q, (((-92, 100, 60), (-60, 180, 90)), ((94, 60, 20), (112, -10, 50))), (((-30, -88, 6), (-38, -172, 0)), ((30, -88, 6), (38, -172, 0))), leaf_, True, second, leaf_, subject, "great man")      # standing back to look
    e = h + x * 112 * Q - U * 14 * Q + f * 60 * Q; rod_([e, e + f * 70 - U * 20], 24, 22, subject, "great chisel", 34); rod_([e + f * 74 - U * 21, e + f * 190 - U * 56], 26, 12, leaf_, "great chisel", 40)
    for i in range(34):                                         # all of the bits that are not it
        a = i * W.GOLDEN; r = 300 + 620 * math.sqrt((i * 0.7549) % 1); c = P(math.cos(a) * r, 0, math.sin(a) * r); c = c + U * (land(c @ S, c @ G) + 62); ax = T.round_about(U, 2.2 * a); y = np.cross(U, ax); rr = 30 + 14 * (i % 3)
        if c @ S > 480 or np.linalg.norm(c - h) < 330:
            continue
        for j in range(13):
            v = 0.62 * j; p = c + (y * math.cos(v) + U * math.sin(v)) * rr * (1 - 0.03 * j) + ax * 10 * (j - 6)
            if ok(p) and np.linalg.norm(p) < 1095:
                w.part = "great shavings"; w.plate(p, y * math.cos(v) + U * math.sin(v), -y * math.sin(v) + U * math.cos(v), (32, 9, rr * 0.58), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great chisel", "great f holes", "great strings", "great pegs", "great bridge", "great tailpiece", "great scroll", "great neck", "great edges", "great ribs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-330, 60, 1046).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 120, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 760, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Heisallours", "membrane": "Pines", "cytoplasm": ("Carpentry", "layers"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Moth", "Time"))]
HIVES = []
