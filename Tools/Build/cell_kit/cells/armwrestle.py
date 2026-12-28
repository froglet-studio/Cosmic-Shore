"""Two big trees arm wrestling across a stump, with the core under their hands. They have both gone red in the bark. There is a very small man standing on the stump with a whistle.

It has been going on since the spring.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "armwrestle"
SEED = 4733
NAME = "Neither of Them Has Blinked Since April"
DESCRIPTION = "It was about some light. The one on the left said that it was his bit of light, and the one on the right said, I will tell you what. And they cleared a stump. That was in April. It has gone over to the left, that much, in June, and there was a lot of shouting, and then he got it back, that was August, nobody saw it, it was a Wednesday. They have both got their eyes shut now. It does not count if you use your other hand. It does not count if you get a bird to help. If you stand quite still you can hear it, it goes eeeeeeee, like a door. The little man says break when he remembers. He brought a sandwich. He brought a chair. He has started bringing his post. Fly in under the hands, round the light, up through the fingers, and over the top of each of them where the leaves are coming off with the effort, and round the back. Is that one smiling. I think he is letting him."
ORIGIN = {
    "maker": "a bit of light that both of them wanted",
    "today": "a flora is on the left hand and is not to help",
    "needs": "a flora has ten pence on the one with the ivy",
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
    for e in (-1, 1):
        tm = subject if e > 0 else second; ln = 0.0 if e > 0 else 1.0
        tr = [at(e * 640, -850), at(e * 690, -600), at(e * 760, -330), at(e * 800, -40, -10), at(e * 770, 200, -10), at(e * 700, 380, -10)]; w.part = "great trunk " + ("right" if e > 0 else "left"); T.stem(w, W.resample(tr, 34), lambda s: 150 - 26 * math.sin(math.pi * s) + 40 * max(0, 0.12 - s) / 0.12, 19, 34, tm, thick=12)
        for k in range(7):                                      # dug in
            a = math.tau * k / 7 + 0.2; o = X * math.cos(a) + G * math.sin(a); q = [tr[0] + U * 60 + o * 120, tr[0] - U * 6 + o * 210, tr[0] - U * 30 + o * 300, tr[0] - U * 14 + o * 370]; rod_([z for z in q if np.linalg.norm(z) < 1150], 50, 40, tm, "great roots " + ("right" if e > 0 else "left"), 40)
        arm = [at(e * 720, 130, 60), at(e * 640, -120, 200), at(e * 500, -360, 190), at(e * 440, -430, 90), at(e * 500, -250, 0), at(e * 520, 60, -10), at(e * 440, 330, 0), at(e * 260, 500, 10), at(e * 80, 590, 14)]      # elbows on the stump
        w.part = "great arm " + ("right" if e > 0 else "left"); T.stem(w, W.resample(arm, 30), lambda s: 78 - 22 * s + 16 * math.exp(-((s - 0.70) / 0.12) ** 2), 11, 30, tm, thick=12)
        for k in range(4):                                      # their hands
            y0 = 545 + 44 * k; rod_([at(e * (60 - 0), y0, 84), at(-e * 20, y0 + 10, 100), at(-e * 92, y0 + 14, 80), at(-e * 128, y0 + 12, 20), at(-e * 118, y0 + 8, -40)], 40, 34, tm, "great fingers " + ("right" if e > 0 else "left"), 32)
        rod_([at(e * 96, 640, 50), at(e * 50, 716, 40), at(-e * 24, 736, 24)], 42, 38, tm, "great fingers " + ("right" if e > 0 else "left"), 32)
        ot = [at(e * 850, 100, 20), at(e * 960, -90, 110), at(e * 960, -260, 190), at(e * 830, -330, 210)]; w.part = "great arm " + ("right" if e > 0 else "left"); T.stem(w, W.resample(ot, 28), lambda s: 52 - 14 * s, 9, 28, tm, thick=11)      # the other one on the hip
        fo = W.unit(G - e * 0.75 * X); fx = W.unit(np.cross(U, fo)); fc = at(e * 772, 210) + fo * 132; ot_ = second if e > 0 else subject; F = lambda x, y, z=0: fc + fx * x * 1.25 + U * y * 1.6 + fo * (z + 26 - 0.0034 * x * x)
        for z in (-1, 1):                                       # eyes shut
            rod_([F(z * (20 + 58 * v), 40 - 16 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 6)], 30, 24, leaf_, "great eyes", 24); rod_([F(z * (16 + 68 * v), 66 + 34 * v) for v in np.linspace(0, 1, 5)], 38, 30, ot_, "great brows", 30)
            w.part = "great cheeks"; w.plate(F(z * 82, -18, -4), W.unit(fo + 0.5 * z * fx), U, (52, 18, 50), ot_)
        w.part = "great noses"; w.plate(F(0, 4, 16), fo, U, (44, 56, 96), tm)
        for x in range(-3, 4):                                  # gritted teeth
            w.part = "great teeth"; w.plate(F(x * 21, -62 + 5 * math.cos(x), 8), fo, U, (22, 17, 52), leaf_)
        for y in (-36, -90):
            rod_([F(x, y + 4 * math.cos(x / 20), 8) for x in np.linspace(-82, 82, 8)], 20, 20, ot_, "great lips", 28)
        cc = at(e * 690, 600)                                   # the leaves are coming off with the effort
        ls = [cc + X * q[0] * 205 + U * (q[1] * 130 + 10) + G * q[2] * 205 for q in map(np.asarray, W.fibonacci(14))]      # in curls, not a ball
        for m, l in enumerate(ls):
            for i in range(44):
                d0 = np.asarray(W.fibonacci(44)[i]); d = W.unit(X * d0[0] + U * d0[1] + G * d0[2]); p = l + d * 112 * (1 + 0.12 * math.sin(3 * m))
                if d @ W.unit(l - cc) < -0.1 or np.linalg.norm(p) > 1150 or min(np.linalg.norm(p - z) for j, z in enumerate(ls) if j != m) < 108 or (p @ U < 460 and (p - cc) @ fo > 40):
                    continue
                y_ = W.unit(np.cross(d, G + 0.2 * U)); w.part = "great crowns"; w.plate(p, d, W.unit(y_ + 0.5 * math.sin(i) * np.cross(d, y_)), (45, 15, 58), leaf_)
        for i in range(16):
            v = (i * 0.7549) % 1; p = cc + at(e * (200 - 560 * v), 130 + 60 * math.sin(3 * i) - 120 * v, 240 * math.sin(2.2 * i)); d = W.unit(np.array([math.sin(3 * i), math.cos(2 * i), math.sin(5 * i)]))
            if 440 < np.linalg.norm(p) < 1120:
                w.part = "loose leaves"; w.plate(p, d, W.unit(np.cross(d, U + 0.1 * X)), (32, 11, 46), leaf_)
    for k in range(1, 11):                                      # they cleared a stump
        r = 46 * k; n = max(3, int(math.tau * r / 52)); w.part = "stump top"
        for j in range(n):
            a = math.tau * (j + 0.5 * (k % 2)) / n; w.plate(at(0, -574) + (X * math.cos(a) + G * math.sin(a)) * (r - 20), U, X * math.cos(a) + G * math.sin(a), (math.tau * r / n * 0.92, 18, 42), subject if k % 3 else second)
    w.part = "stump bark"; T.stem(w, W.resample([at(0, -596), at(0, -740), at(0, -900)], 34), lambda s: 462 - 14 * math.sin(math.pi * s) + 20 * s, 48, 34, second, thick=14)
    Q = 0.9; pm = at(150, -560 + 176 * Q, 405); person(pm, U, W.unit(-G * 0.2 - X + 0.9 * G), Q, (((-70, 130, 40), (-84, 214, 50)), ((60, 120, 50), (24, 178, 60))), (((-26, -88, 4), (-34, -165, 0)), ((26, -88, 4), (36, -165, 6))), leaf_, True, second, subject, leaf_, "small man")
    ch = at(-150, -560, 385)                                    # he brought a chair
    for x in (-1, 1):
        for z in (-1, 1):
            rod_([ch + X * x * 36 + G * z * 36 + U * v for v in ((8, 44, 82) if z > 0 else (8, 62, 120, 178))], 14, 14, leaf_, "small chair", 40)
    w.part = "small chair"; w.plate(ch + U * 92, U, G, (84, 14, 84), leaf_); w.plate(ch - G * 36 + U * 150, G, X, (52, 13, 62), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great teeth", "great brows", "great lips", "small man")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-620, 180, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(260, 1010, 380).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(500, -300, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cucumberslices", "membrane": "Colosseum", "cytoplasm": ("Woodcutting", "even"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Drongo", "Time"), ("Cheirotonus", "Space"), ("StagBeetle", "Mass"), ("Hornet", "Charge"), ("Squirrel", "Space"), ("Moth", "Time"))]
HIVES = []
