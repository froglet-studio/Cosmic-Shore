"""A crooked wooden hut standing up in a wood on two enormous chicken legs, with the core underneath it for an egg and somebody looking out of the window.

It would like you to move back.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "chickenhut"
SEED = 3907
NAME = "It Has Been Broody All Week"
DESCRIPTION = "It gets like this in the spring. You go in the evening and it is by the well, and in the morning it is on the other side of the wood, and it has got its back to you, and you have to ask it to turn round. Politely. And there is a lady in there, and you do not want to bother her either. And this week it will not get up. She has banged on the floor with a broom. She has been out on the step, she has said, I have got things to do, I have got a prince at four. And it only fluffs itself up. It has found something. We do not know what it thinks it is. It is round, and it is warm, and it was just lying there. And it has got both its feet round it, and it is making a noise like a very big door. Fly in between the knees, round the light, up under the floor, and past the window. She waved. She is not so bad. She says it can stay until it hatches."
ORIGIN = {
    "maker": "a lady who did not want neighbours, and a hen that would not take no for an answer",
    "today": "a flora stays where you left it",
    "needs": "a flora you have to ask to turn round",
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
    x0, z0, y0, y1 = 420, 320, 506, 728; tilt = lambda p: p + S * 0.09 * (p @ U - y0)
    for q in range(4):                                          # a crooked wooden hut
        for j in range(6):
            y = y0 + 20 + 37 * j; w.part = "great logs"
            a, b = ((P(-x0 - 34, y, z0), P(x0 + 34, y, z0)), (P(-x0 - 34, y, -z0), P(x0 + 34, y, -z0)), (P(x0, y + 18, -z0 - 30), P(x0, y + 18, z0 + 30)), (P(-x0, y + 18, -z0 - 30), P(-x0, y + 18, z0 + 30)))[q]
            r_ = W.resample([a, b], 44); d = W.unit(b - a); o = (G, -G, S, -S)[q]
            for m, n in zip(r_, r_[1:]):
                p = (m + n) / 2
                if q == 0 and (abs(p @ S - 100) < 74 and 1 <= j <= 4 or abs(p @ S + 130) < 64 and j <= 4):
                    continue
                if np.linalg.norm(tilt(p)) < 1096:
                    w.plate(tilt(p), o, d, (34, 24, 41), leaf_ if (j + q) % 3 else second)
    for x in np.arange(-x0 + 24, x0, 50):                       # she has banged on the floor
        for z in np.arange(-z0 + 24, z0 + 60, 50):
            w.part = "great floor"; w.plate(P(x, y0 - 14, z), U, G, (45, 16, 45), leaf_)
    for s in (-1, 1):                                           # thatch, fluffed up
        for i in range(8):
            for j in range(15):
                u = i / 7; x = -x0 - 66 + (2 * x0 + 132) * (j + 0.5) / 15; p = tilt(P(x, y1 + 6 + 222 * (1 - u) ** 0.9 - 34 * abs(x / 400) ** 2 + 8 * math.sin(3 * j + i), s * (24 + 376 * u))); n_ = W.unit(U + s * G * 1.0); w.part = "great thatch"
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(n_ + 0.15 * T.round_about(n_, i * 3 + j)), W.unit(s * G * 0.82 - U * 0.57 + S * 0.10 * math.sin(2 * i + j)), (54, 18, 66), second if (i + j) % 4 else subject)
    for k in range(3):                                          # and a chimney
        for m in range(4):
            b = math.tau * m / 4 + 0.78; e = S * math.cos(b) + G * math.sin(b); p = P(-210, 850 + 40 * k, -40) + e * 34; w.part = "great chimney"
            if np.linalg.norm(p) < 1098:
                w.plate(p, e, U, (46, 15, 36), leaf_)
    for s in (-1, 1):
        w.part = "great shutters"
        for j in range(3):
            w.plate(tilt(P(100 + s * 104, 592 + 48 * j, z0 + 34)), W.unit(G + S * s * 0.5), U, (46, 14, 44), subject)
    c = tilt(P(100, 640, z0 - 26)); solid(c, (S, U, G), (42, 50, 40), 44, (24, 13, 24), leaf_, "great lady"); solid(c + U * 12, (S, U, G), (54, 56, 48), 44, (29, 14, 30), subject, "great scarf", keep=lambda e: e[2] < 0.42); w.part = "great nose"
    w.plate(c + G * 58 - U * 4, S, W.unit(G - 0.5 * U), (20, 20, 48), leaf_)
    for s in (-1, 1):
        w.plate(c + G * 44 + S * s * 17 + U * 14, G, U, (12, 12, 14), subject)
    rod_([c - S * 40 - U * 40, c - S * 84 + G * 50 - U * 6, c - S * 92 + G * 66 + U * 60], 24, 22, second, "great lady arms", 30)
    for j in range(5):                                          # and a step, to stand on and shout
        w.part = "great steps"; w.plate(P(-130, y0 - 26 - 34 * j, z0 + 52 + 26 * j), U, S, (34, 15, 116), leaf_)
    for s in (-1, 1):                                           # it has got both its feet round it
        hip = P(230 * s, 494, 30); knee = P(585 * s, 250, 150); hock = P(560 * s, -150, -60); gy = land(570 * s, 170) + 34; ft = P(545 * s, gy, 150)
        T_ = W.resample([hip, (hip + knee) / 2 + P(70 * s, 50, 20), knee], 36); w.part = "great thighs"; T.stem(w, T_, lambda t: 122 - 50 * t, 12, 36, lambda k, i: subject if (k + i) % 2 else second, thick=17)
        sh = W.resample([knee, knee * 0.5 + hock * 0.5 + P(46 * s, 0, 30), hock], 34); w.part = "great shanks"; T.stem(w, sh, lambda t: 66 - 14 * t, 9, 34, subject, thick=15)
        sh = W.resample([hock, hock * 0.5 + ft * 0.5 + P(14 * s, 0, -30), ft], 34); T.stem(w, sh, lambda t: 52 + 8 * t, 9, 34, lambda k, i: subject if k % 3 else second, thick=15)
        for e, L in ((P(-0.50 * s, 0, 1), 350), (P(0.22 * s, 0, 1), 370), (P(0.95 * s, 0, 0.45), 260), (P(0.35 * s, 0, -1), 150)):
            e = W.unit(e); pts = [ft + e * L * v + U * (34 * math.sin(math.pi * v) - 8 * v) for v in np.linspace(0.12, 1, 6)]; pts = [P(p @ S, max(p @ U, land(p @ S, p @ G) + 52), p @ G) for p in pts]; w.part = "great toes"
            pts = [p for p in pts if np.linalg.norm(p) < 1085]; T.stem(w, W.resample(pts, 32), lambda t: 50 - 14 * t, 9, 32, lambda k, i: subject if k % 2 else second, thick=14); q = pts[-1]
            for m in range(3):
                w.part = "great claws"; w.plate(q + e * (36 + 38 * m) - U * (4 + 10 * m * m * 0.5), W.unit(U + e * 0.2 * m), W.unit(e - U * 0.25 * m), (48 - 13 * m, 32 - 7 * m, 40), leaf_)
    for i in range(44):                                         # it would like you to move back
        b = math.tau * i / 44; r = 830 + 30 * math.sin(5 * b); s_, g_ = r * math.cos(b), r * math.sin(b)
        if abs(b - math.pi / 2) < 0.34:
            continue
        gy = land(s_, g_); H = 190 + 46 * math.sin(2.7 * i); q = P(s_ + 14 * math.sin(3 * i), gy + H, g_); rod_([P(s_, gy + 14, g_), q], 30, 24, leaf_, "great fence", 46)
        if i % 4 == 0:
            solid(q + U * 40, (S, U, G), (26, 30, 26), 22, (19, 12, 19), second, "great lanterns"); w.part = "great lanterns"; w.plate(q + U * 40 - W.unit(P(s_, 0, g_)) * 34, W.unit(P(s_, 0, g_)), U, (18, 14, 18), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great nose", "great scarf", "great lady", "great lady arms", "great shutters", "great claws", "great toes", "great shanks", "great thighs", "great lanterns")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-70, 40, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-690, 180, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 560, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -290, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Shelaiditherself", "cytoplasm": ("Joinery", "even"), "sky": "Weleftonmonday"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Flittermouse", "Space"), ("Moth", "Space"), ("Wisp", "Time"))]
HIVES = []
