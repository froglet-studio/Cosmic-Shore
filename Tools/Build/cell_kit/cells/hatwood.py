"""A lady's best hat, all wire and net, as wide as a village, with the core inside the crown of it, and a whole wood on the brim for the trimming. There are deer in the trimming. There is a bow at the back that you could land on.

There are eleven people sitting behind her, and none of them can see a thing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "hatwood"
SEED = 4597
NAME = "Would the Lady in Front"
DESCRIPTION = "She said that she wanted something for the brim. Just a bit of green. And the man in the shop said, had she thought about a wood. It is a very good hat. It has got a great many trees on it and a pair of deer, and it wants doing with a rake. It comes off sideways. It went to the wedding in its own car. And now it is at the pictures, and the picture has started, and somebody behind has said would the lady in front mind, and she would not mind at all, she has not heard, there is a cuckoo up there. She thinks that it is a lovely picture. It has got a lot of birds in it. Fly in through the net, round the light, out over the ribbon and between the trees, and round under the brim where it is quiet. They can see a bit of it now. They can see a bit of the top. It has got a hat in it."
ORIGIN = {
    "maker": "a man in a shop who was only asked for a bit of green",
    "today": "a flora came with it, there was no extra to pay",
    "needs": "a flora has the seat behind and is watching the hat",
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
    X = -S; nn = W.unit(0.90 * U + 0.40 * G - 0.16 * X); a_ = W.unit(np.cross(nn, G)); a_ = a_ if a_ @ X > 0 else -a_; b_ = np.cross(a_, nn); b_ = b_ if b_ @ G > 0 else -b_; at = lambda a: a_ * math.cos(a) + b_ * math.sin(a); H0 = -210
    def crown(q, v):                                            # it is a very good hat
        s = math.radians(100 * v); return at(q) * (505 * abs(math.cos(math.radians(max(0, 100 * v - 10)))) ** 0.55) + nn * (H0 + 730 * math.sin(math.radians(90 * v)) ** 0.9)
    def brim(q, v, k=0):
        r = 500 + 560 * v; return at(q) * r + nn * (H0 - 34 + k + (60 * math.sin(2 * q + 0.6) + 26 * math.sin(5 * q)) * v * v - 70 * v * v)
    VS = np.linspace(0.24, 0.93, 13)
    for i, v in enumerate(VS):                                  # wire and net, and you can see in between it
        c = [crown(q, v) for q in np.linspace(0, math.tau, max(20, int(130 * math.cos(math.radians(max(0, 100 * v - 10))) ** 0.55)))]; rod_(c, 26, 19, second, "great net", 40)
    for k in range(26):
        q0 = math.tau * k / 26
        for s in (-1, 1):
            rod_([crown(q0 + s * 0.55 * v, v) * (1.0 + 0.045 * s) for v in np.linspace(0.25, 0.90 if k % 2 else 0.66, 24)], 17, 14, second, "great net", 37)
    qs = np.linspace(0, math.tau, 101)
    for n, v in enumerate(np.linspace(0.05, 0.89, 11)):         # as wide as a village
        rod_([brim(q, v) for q in np.linspace(0, math.tau, int(70 + 72 * v))], 44, 13, second, "great brim", 46)
    rod_([brim(q, 0.985, 6) for q in np.linspace(0, math.tau, 150)], 30, 24, subject, "great edge", 44)
    w.part = "great ribbon"; T.sheet(w, lambda q, v: at(q) * 548 + nn * (H0 + 8 + 128 * v), qs, np.linspace(0, 1, 4), subject, thick=15)
    qb = 0.55; B = at(qb) * 600 + nn * (H0 + 96); o = at(qb); t = W.unit(np.cross(nn, o))      # a bow that you could land on
    for s in (-1, 1):
        for d in (0, 1):
            w.part = "great bow"; T.sheet(w, lambda a, v: B + t * s * (30 + 215 * (0.5 - 0.5 * math.cos(a))) + nn * (math.sin(a) * 92 + 50 * (0.5 - 0.5 * math.cos(a))) + o * (20 + 105 * v), np.linspace(0.15, math.tau - 0.15, 19), np.linspace(0, 1, 4), subject, thick=13) if d == 0 else None
        w.part = "great bow"; T.sheet(w, lambda v, a: B + t * s * (24 + 150 * v) + o * (40 + 330 * v) + nn * (-30 * v - 70 * v * v) + W.unit(t - s * 0.45 * o) * a * (44 + 26 * v), np.linspace(0, 1, 12), np.linspace(-1, 1, 4), subject, thick=13)
    solid(B + o * 70, (t, nn, o), (46, 60, 58), 24, (26, 13, 26), lambda e: subject, "great bow")
    n_ = 0
    for i in range(110):                                        # the man in the shop said, had she thought about a wood
        q = i * W.GOLDEN; v = 0.24 + 0.62 * ((i * 0.7549) % 1); dq = (q - qb + math.pi) % math.tau - math.pi
        if abs(dq) < 0.44 or abs((q - 2.55 + math.pi) % math.tau - math.pi) < 0.17:
            continue
        p = brim(q, v, 16)
        if any(np.linalg.norm(p - z) < 128 for z in ([] if n_ == 0 else done)):
            continue
        done = [p] if n_ == 0 else done + [p]; n_ += 1; HH = 170 + 90 * (0.5 + 0.5 * math.sin(2.3 * i)) + 70 * (1 - v); x = W.unit(np.cross(nn, at(q + 1.1 * i)))
        w.part = "pine trunks"; T.stem(w, W.resample([p - nn * 4, p + nn * 40], 22), lambda s: 15, 5, 22, subject, thick=12)
        y2 = np.cross(nn, x)
        for y, r in ((0.20, 0.36), (0.44, 0.28), (0.68, 0.19)):
            w.part = "pines"; T.sheet(w, lambda a, u: p + nn * HH * (y + 0.34 - 0.36 * u) + (x * math.cos(a) + y2 * math.sin(a)) * HH * r * (0.12 + 0.9 * u) * (1 + 0.09 * u * math.cos(7 * a)), np.linspace(0, math.tau, 12), np.linspace(0, 1, 3), leaf_, thick=9)
    for k, (q, v) in enumerate(((2.55, 0.42), (2.50, 0.80))):   # and a pair of deer
        p = brim(q, v, 16); g = W.unit(np.cross(nn, at(q))) * (1 if k else -1); s_ = np.cross(nn, g); z = 1.35; bd = p + nn * 84 * z; solid(bd, (s_, nn, g), (25 * z, 28 * z, 58 * z), 34, (26, 13, 26), lambda e: subject, "great deer"); w.part = "great deer"
        w.plate(bd + g * 66 * z + nn * 38 * z, s_, W.unit(0.5 * g + nn), (22 * z, 18 * z, 62 * z), subject); w.plate(bd + g * 96 * z + nn * 72 * z, nn, W.unit(g - 0.2 * nn), (22 * z, 22 * z, 44 * z), subject)
        for s in (-1, 1):
            for e in (-1, 1):
                w.plate(p + nn * 34 * z + s_ * s * 15 * z + g * e * 40 * z, s_, nn, (12, 12, 58 * z), subject)
            w.part = "great antlers"; h = bd + g * 84 * z + nn * 96 * z; w.plate(h + s_ * s * 16 * z + nn * 20 * z, g, W.unit(nn + s * 0.5 * s_), (17, 17, 50 * z), second); w.plate(h + s_ * s * 42 * z + nn * 48 * z, g, W.unit(nn + s * 0.2 * s_ + 0.4 * g), (17, 17, 42 * z), second); w.part = "great deer"
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1110, d, W.BED)
    first(w, "great deer", "great antlers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-260, 430, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 420, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 980, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(640, -300, 840).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tophat", "membrane": "Thisisyourcard", "cytoplasm": ("Button", "even"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Upupa", "Time"), ("Pteridophora", "Space"), ("Moth", "Mass"),
    ("Butterfly", "Charge"), ("StagBeetle", "Space"), ("Mouse", "Time"))]
HIVES = []
