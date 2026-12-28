"""A little steam train going round and round the core on a wooden trestle, down out of the hills with four enormous logs, two and a bit times round and no brakes to speak of.

The driver has been leaning on the whistle since the top.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "trestle"
SEED = 4051
NAME = "All the Way Down with No Brakes"
DESCRIPTION = "It is only the one engine. She goes up in the morning, and it takes her until dinner time, and she says I think I can. And then they put a tree on her. They put four trees on her. And she comes down. And nobody ever says, I think I can, about coming down, you just can. And it was put up by six men, in a hurry, out of whatever was standing there, and it goes round, and it goes round again, because it was that or a tunnel. And every single bit of it is wobbling, and it always has. And the driver has got his hat on back to front. And the fireman has stopped putting coal on, he is just holding on to the shovel. And there is a cow. There is always a cow, down at the bottom, on the line, and she looks up at the same time every day and she gets off, because she has got a watch. Fly in under the rails, round the light, through the legs, and down along behind the last log. Hold on to your hat. Toot toot."
ORIGIN = {
    "maker": "six men in a hurry, and whatever was standing there",
    "today": "a flora is cut down and carried away",
    "needs": "a flora that is having the best ride of its life",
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
    TR = 2.35; rail = lambda t: (lambda a, r: P(math.cos(a) * r, 470 - 860 * t, math.sin(a) * r))(math.tau * TR * t + 0.9, 660 + 90 * math.sin(math.pi * t) + 130 * t)
    tan = lambda t: W.unit(rail(min(1, t + 0.002)) - rail(max(0, t - 0.002))); L = sum(np.linalg.norm(rail((i + 1) / 400) - rail(i / 400)) for i in range(400)); n = int(L / 48)
    for i in range(n):                                          # put up by six men, in a hurry
        t = (i + 0.5) / n; p = rail(t); d = tan(t); o = W.unit(P(p @ S, 0, p @ G)); x = W.unit(np.cross(U, d)); up = np.cross(d, x)
        if ok(p) and p @ U > land(p @ S, p @ G) + 26:
            w.part = "great sleepers"; w.plate(p, up, x, (19, 15, 150), second)
            for s in (-1, 1):
                w.part = "great rails"; w.plate(p + up * 18 + x * s * 46, up, d, (13, 15, 45), subject)
        if i % 5 == 0:                                          # every single bit of it is wobbling
            g0 = land(p @ S, p @ G); under = g0 + 20
            for k in (1, 2):
                if t + k / TR < 1 and rail(t + k / TR) @ U > g0:
                    under = max(under, rail(t + k / TR) @ U + 190)
            top = p @ U - 26
            if top - under > 50:
                m = max(1, int((top - under) / 62)); h = (top - under) / m
                for s in (-1, 1):
                    for j in range(m):
                        v = (top - h * (j + 0.5)); sp = 50 + 0.20 * (top - v); q = P(p @ S, v, p @ G) + x * s * sp; r_ = np.linalg.norm(q)
                        if 440 < r_ < 1090:
                            w.part = "great trestle"; w.plate(q, x, W.unit(U - x * s * 0.20), (22, 22, h * 0.92), second)
                for j in range(m):
                    if j % 2 == 0:
                        v = top - h * (j + 0.5); sp = 50 + 0.20 * (top - v); q = P(p @ S, v, p @ G)
                        if 440 < np.linalg.norm(q) < 1090:
                            w.part = "great braces"; w.plate(q + d * 24, d, W.unit(x + U * 0.45 * (1 if (i + j) % 4 else -1)), (15, 13, 2 * sp * 0.92), second)
    fr = lambda t: (lambda p, d: (p, d, W.unit(np.cross(U, d)), np.cross(d, W.unit(np.cross(U, d)))))(rail(t), tan(t))
    dt = 1 / L; tE = 0.462                                      # it is only the one engine
    p, d, x, up = fr(tE); at = lambda a, b, c: p + x * a + up * b + d * c
    for i in range(6):
        for j in range(12):
            b = math.tau * j / 12; o = x * math.cos(b) + up * math.sin(b); w.part = "great boiler"; w.plate(at(0, 122, -40 + 40 * i) + o * 62, o, d, (30, 17, 37), subject if i != 3 else leaf_)
    for r_, m in ((40, 8), (12, 3)):
        for j in range(m):
            b = math.tau * j / m; o = x * math.cos(b) + up * math.sin(b); w.part = "great smokebox"; w.plate(at(0, 122, 192) + o * r_, d, o, (28, 15, 28), leaf_)
    for i in range(4):
        rr = (24, 24, 32, 44)[i]
        for j in range(8):
            b = math.tau * j / 8; o = x * math.cos(b) + d * math.sin(b); w.part = "great funnel"; w.plate(at(0, 204 + 30 * i, 140) + o * rr, o, up, (math.tau * rr / 8 * 0.86, 13, 27), leaf_)
    solid(at(0, 206, 40), (x, up, d), (30, 28, 30), 16, (23, 14, 23), leaf_, "great dome"); solid(at(0, 128, 214), (x, up, d), (26, 26, 24), 14, (20, 14, 20), second, "great lamp")
    for s in (-1, 1):
        for c, rr in ((-100, 50), (-6, 50), (88, 50), (166, 30)):
            for j in range(9):
                b = math.tau * j / 9; o = up * math.cos(b) + d * math.sin(b); w.part = "great wheels"; w.plate(at(s * 78, 54 if rr > 40 else 38, c) + o * rr, x, np.cross(x, o), (15, 15, math.tau * rr / 9 * 0.86), leaf_)
        rod_([at(s * 96, 56, -106), at(s * 96, 56, 100)], 15, 13, second, "great rods", 42)
        for y in range(4):
            for z in range(3):
                if not (y == 2 and z == 1):
                    w.part = "great cab"; w.plate(at(s * 80, 84 + 44 * y, -176 + 42 * z), x, up, (39, 16, 41), subject)
    for a in range(5):
        for z in range(4):
            w.part = "great cab"; w.plate(at(46 * (a - 2), 262 - 7 * (a - 2) ** 2, -196 + 44 * z), up, d, (43, 14, 41), leaf_)
    for a in range(5):
        rod_([at(24 * (a - 2), 70, 200), at(30 * (a - 2), 26, 270 - 16 * abs(a - 2))], 13, 13, second, "great cowcatcher", 40)
    hdp = at(-104, 196, -120); solid(hdp, (x, up, d), (32, 34, 32), 20, (22, 14, 23), second, "great driver"); rod_([at(-90, 160, -124), hdp - up * 30], 34, 30, leaf_, "great driver", 26); [rod_([hdp + up * (32 + 6 * m) - d * 30, hdp + up * (32 + 6 * m) + d * 30], 58 - 12 * m, 12, leaf_, "great driver", 60) for m in range(2)]
    for i in range(20):                                         # toot toot
        v = i / 19; tt = tE + (150 - 760 * v) * dt; q = rail(tt) + U * (318 + 90 * math.sqrt(v)) + W.unit(rail(tt)) * (18 * math.sin(2.4 * i)); rr = 20 + 24 * math.sqrt(v)
        if ok(q) and np.linalg.norm(q) < 1080:
            w.part = "great steam"; [w.plate(q + e * rr, W.unit(e), T.round_about(W.unit(e), i), (rr * 1.15, 15, rr * 1.15), second if i % 3 else leaf_) for e in (np.asarray(e) for e in W.fibonacci(7))]
    for c in range(4):                                          # they put four trees on her
        tc = tE - (430 + 330 * c) * dt; a0, a1 = rail(tc - 135 * dt), rail(tc + 135 * dt); m_ = (a0 + a1) / 2; dc = W.unit(a1 - a0); xc = W.unit(np.cross(U, dc)); uc = np.cross(dc, xc); w.part = "great logs"
        T.stem(w, [m_ + uc * 158 + dc * v for v in np.arange(-150, 151, 43)], lambda t: 76 + 4 * math.sin(9 * t), 12, 43, lambda a, i: leaf_ if (3 * i + int(2 * a)) % 7 == 0 else subject, thick=17)
        for s in (-1, 1):
            [w.plate(m_ + uc * 158 + dc * s * 176 + (xc * math.cos(b) + uc * math.sin(b)) * 40, dc, xc * -math.sin(b) + uc * math.cos(b), (44, 14, 34), second) for b in np.arange(0, 6.2, 0.898)]; q = rail(tc + s * 100 * dt); rod_([q - xc * 84 + uc * 66, q + xc * 84 + uc * 66], 30, 20, leaf_, "great bogies", 44)
            for s2 in (-1, 1):
                for j in range(7):
                    b = math.tau * j / 7; o = uc * math.cos(b) + dc * math.sin(b); w.part = "great bogies"; w.plate(q + xc * s2 * 74 + uc * 38 + o * 27, xc, np.cross(xc, o), (13, 13, 21), leaf_)
    cw = rail(0.985); cd = tan(0.985); c = cw + cd * 240; c = P(c @ S, land(c @ S, c @ G) + 116, c @ G); f = W.unit(np.cross(U, cd)); xx = np.cross(U, f); solid(c, (xx, U, f), (50, 52, 96), 48, (33, 20, 36), second, "great cow"); h = c + f * 116 + U * 44; solid(h, (xx, U, f), (30, 32, 46), 26, (24, 16, 26), second, "great cow")    # there is always a cow
    for s in (-1, 1):
        [rod_([c + xx * s * 32 + f * z - U * 44, c + xx * s * 32 + f * z - U * 92], 20, 19, second, "great cow", 24) for z in (-64, 64)]; rod_([h + xx * s * 26 + U * 24, h + xx * s * 46 + U * 52], 13, 13, leaf_, "great cow", 30)
    for i in range(26):                                         # whatever was standing there
        a = i * W.GOLDEN; r = 560 + 390 * ((i * 0.7549) % 1); b = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(b @ S, b @ G); H = 210 + 90 * ((i * 0.5698) % 1)
        if any(np.linalg.norm(rail(t) - b - U * (g0 + H * v)) < 190 for t in np.linspace(0, 1, 150) for v in (0.2, 0.6, 1.0)):
            continue
        rod_([b + U * (g0 + 24), b + U * (g0 + H * 0.35)], 22, 22, second, "pines", 40)
        for k in range(5):
            q = H * 0.30 * (1 - 0.17 * k); m = 8 - k; c = b + U * (g0 + H * (0.30 + 0.155 * k))
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = P(math.cos(v), 0, math.sin(v)); e = c + o * q * 0.62
                if ok(e) and np.linalg.norm(e) < 1090:
                    w.part = "pines"; w.plate(e, W.unit(U * 0.75 + o * 0.66), W.unit(o * 0.75 - U * 0.66), (math.tau * q / m * 0.60, 12, q * 0.9), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great driver", "great lamp", "great dome", "great funnel", "great smokebox", "great cowcatcher", "great rods", "great wheels", "great cab", "great boiler", "great bogies", "great logs", "great cow", "great rails", "great sleepers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-70, 150, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 330, 470).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 960, 400).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -300, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Viaducts", "membrane": "Terminus", "cytoplasm": ("Trainset", "streams"), "sky": "Longviaduct"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
