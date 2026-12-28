"""A weeping cherry that is a thousand years old, in the one week. The blossom comes down all round the core in long strings, right to the ground, like a fountain that has stopped, and there are wooden crutches holding up the boughs. Everybody has come, and has put down a mat.

It will be over on Thursday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cherryweek"
SEED = 4903
NAME = "It Is Only This Week"
DESCRIPTION = "They have been ringing up since February. Is it out. It is not out. Is it out now. And a man goes and looks at it every morning, very close to, with his glasses on, and he counts, and when there are six he can say so. Six. And then everybody comes. They bring a mat, and they send the youngest one down at five in the morning to sit on it. There is fish, and there is something in a flask. Somebody has fallen asleep already. Somebody is going to sing. The tree was here for all of their grandmothers. It has got eleven crutches now and it does not get about, and for fifty one weeks nobody asks it how it is. And then it does this. Nobody looks at the fish. On Thursday there will be a bit of wind. Fly in through the strings, they do not mind, they swing back, once round the light, up inside where it is all pink, over the crutches, and out low across the mats. Shoes off."
ORIGIN = {
    "maker": "one week, a thousand times over",
    "today": "a flora is out, and knows that everyone is looking",
    "needs": "a flora is on somebody's rice",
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
    tr = [at(60, -880, -640), at(40, -640, -640), at(-30, -340, -680), at(10, -20, -650), at(40, 260, -560), at(10, 480, -380), at(0, 600, -190)]; w.part = "great trunk"; T.stem(w, W.resample(tr, 32), lambda s: 168 - 82 * s + 14 * math.sin(9 * s), 17, 32, leaf_, thick=14)
    for k in range(7):
        a = math.tau * k / 7 + 0.2; o = X * math.cos(a) + G * math.sin(a); q = [tr[0] + U * 60 + o * 120, tr[0] + U * 6 + o * 210, tr[0] - U * 14 + o * 310, tr[0] - U * 10 + o * 400]; q = [z for z in q if np.linalg.norm(z) < 1120]
        if len(q) > 2:
            rod_(q, 56, 44, leaf_, "great roots", 42)
    top = tr[-1]; tips = []                                     # the boughs, over and out
    NB = 15
    for k in range(NB):
        a = math.tau * (k + 0.5) / NB; o = X * math.cos(a) + G * math.sin(a); R = 790 + 70 * math.sin(2.3 * k); q = [top - o * 20, top + o * 150 + U * (60 + 14 * math.sin(k)), at(0, 660, -90) + o * (R * 0.52), at(0, 600, -40) + o * (R * 0.80), at(0, 470, -10) + o * R]; w.part = "great boughs"; T.stem(w, W.resample(q, 26), lambda s: 46 - 30 * s, 8, 26, second, thick=10)
        qq = W.resample(q, 26); tips += [(qq[int(len(qq) * f)], a + 0.10 * math.sin(7 * f), f) for f in (0.36, 0.50, 0.62, 0.73, 0.83, 0.92, 0.99)]
    n = 0                                                       # and down in long strings
    for i, (p, a, f) in enumerate(tips):
        o = X * math.cos(a) + G * math.sin(a)
        for e in ((-1, 1) if f > 0.6 else (0,)):
            b = p + np.cross(U, o) * e * (30 + 26 * f) + o * 12 * math.sin(3 * i); front = o @ G > 0.78 and abs(o @ X) < 0.5; bot = -560 - 170 * math.sin(2.7 * i + e) ** 2 if not front else 330 - 60 * math.sin(3 * i); y = p @ U - 24
            if math.hypot(b @ X, b @ G) < 470:
                bot = 470
            sway = 0.10 * math.sin(1.3 * i); m = 0
            while y > bot:
                dy = (p @ U) - y; c = b + o * (dy * 0.045 + 16 * math.sin(dy / 170 + i)) + np.cross(U, o) * (dy * sway * 0.35) - U * dy
                if np.linalg.norm(c) > 1120 or np.linalg.norm(c) < 460:
                    y -= 34; continue
                g = X * math.cos(2.4 * m + i) + G * math.sin(2.4 * m + i); s_ = 27 + 7 * math.sin(1.9 * m + i); w.part = "great blossom"; w.plate(c + g * 6, W.unit(g + 0.35 * U), W.unit(U + 0.5 * np.cross(U, g)), (s_ * 1.25, 13, s_ * 1.15), subject); y -= 36; m += 1
    for i in range(150):                                        # and all over the top of it
        q = np.asarray(W.fibonacci(300)[i if W.fibonacci(300)[0][1] > 0 else 299 - i]); d = W.unit(X * q[0] + U * abs(q[1]) + G * q[2]); c = at(0, 610, -70) + X * d[0] * 0 + (X * (d @ X) + G * (d @ G)) * 620 + U * (d @ U) * 230
        if np.linalg.norm(c) < 1110:
            w.part = "crown blossom"; w.plate(c, W.unit(d + 0.6 * U), W.unit(np.cross(d, U + 0.2 * X) + 0.4 * math.sin(i) * U), (54, 16, 60), subject)
    for k in range(11):                                         # the crutches
        a = math.tau * (k + 0.2) / 11 + 0.15; o = X * math.cos(a) + G * math.sin(a); r = 640 + 70 * math.sin(2 * k); p1 = at(0, 560, -50) + o * r; p0 = at(0, -780 + 0.0003 * r * r, 0) + o * (r + 60)
        if o @ G > 0.86 or min(np.linalg.norm(p0 * (1 - s) + p1 * s) for s in np.linspace(0, 1, 12)) < 480:
            continue
        rod_([p0 + (p1 - p0) * s for s in np.linspace(0, 1, 26)], 32, 32, leaf_, "great crutches", 56); t = np.cross(U, o); rod_([p1 - t * 74 + U * 12, p1 + U * 2, p1 + t * 74 + U * 12], 28, 26, leaf_, "great crutches", 44)
    for i in range(210):                                        # the ground
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 210); p = at(r * math.cos(a), -830 + 0.00036 * r * r + 12 * math.sin(r / 70), r * math.sin(a))
        if np.linalg.norm(p) < 1120:
            w.part = "great ground"; w.plate(p, W.unit(U - 0.0007 * (p - U * (p @ U))), W.unit(X + 0.5 * math.sin(i) * G), (102, 14, 102), second)
    rows = [(-420, 470, 0.4), (-130, 600, -0.2), (190, 560, 0.3), (470, 420, -0.5), (0, 380, 0.1), (-640, 170, 1.2), (650, 130, 1.0)]
    for j, (x, z, tw) in enumerate(rows):                       # everybody has put down a mat
        r2 = x * x + z * z; y = -806 + 0.00036 * r2; mx = W.unit(X * math.cos(tw) + G * math.sin(tw)); mz = np.cross(mx, U); c = at(x, y, z)
        for q in range(4):
            w.part = "small mats"; w.plate(c + mx * (-66 + 44 * q), U, mz, (41, 12, 128), leaf_)
        for q in range(3 + j % 2):                              # sitting down
            b = 2.1 * q + j; v = mx * math.cos(b) * 58 + mz * math.sin(b) * 48; pp = c + v + U * 46; f = W.unit(-v + 0.6 * W.unit(-c + U * (c @ U)) * 60); s_ = np.cross(U, f)
            solid(pp, (s_, U, f), (24, 34, 23), 14, (21, 11, 24), lambda e: (second, subject)[(q + j) % 2], "small people"); solid(pp + U * 54 + f * 4, (s_, U, f), (21, 22, 21), 10, (20, 11, 20), lambda e: leaf_, "small heads"); rod_([pp - U * 26 + f * 18 - s_ * 26, pp - U * 28 + f * 32 + s_ * 26], 17, 17, second, "small legs", 30)
        w.part = "small lunch"; w.plate(c + U * 22, U, mx, (32, 20, 32), subject)
    for i in range(80):                                         # there will be a bit of wind
        a = i * W.GOLDEN; v = (i * 0.7549) % 1; r = 520 + 470 * ((i * 0.5698) % 1); p = at(r * math.cos(a), -720 + 1100 * v, r * math.sin(a))
        if 480 < np.linalg.norm(p) < 1110:
            w.part = "loose petals"; w.plate(p, W.unit(X * math.sin(i) + U * math.cos(2 * i) + G * math.sin(3 * i)), W.unit(U + 0.7 * math.cos(i) * X), (19, 9, 24), subject)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small people", "small heads", "small lunch", "small mats", "small legs", "loose petals")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, -60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -440, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Grandpiano", "membrane": "Fourstrings", "cytoplasm": ("Petal", "fountain"), "sky": "Weleftonmonday"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Siskin", "Space"), ("Crane", "Mass"), ("Ladybird", "Charge"), ("Swallow", "Space"), ("Bee", "Time"))]
HIVES = []
