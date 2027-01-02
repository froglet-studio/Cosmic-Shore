"""A rocking horse as big as a hill, made out of what was lying about in a wood. He has boughs for ribs, leaves for a mane and willow for a tail, and the core is where his heart would be, and you can see it from both sides.

There is somebody on him with a stick, winning.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "rockingwood"
SEED = 4721
NAME = "He Has Never Once Left the Room"
DESCRIPTION = "Nobody has told him that he does not go anywhere. He has been at it since breakfast. He has done the desert, he has done the big hill with the wolves on, he has been in two battles and he was very good in one of them. He goes creak. He goes creak, and creak, and all his leaves go one way, and then all his leaves go the other way, and the carpet has got two long dents in it. He was made out of a wood, in a week, by a grandfather who had been told a hobby would be nice. You can see the hazel in him. You can see right through him. He does not mind that, it is cooler on the hills. Charge, says somebody. And he does. Fly in between his ribs, round the light, out over his shoulder and up through the mane, past both ears, and down the long tail, and under him between the rockers while he is up at that end. Quick. He is coming back."
ORIGIN = {
    "maker": "a grandfather who was told that a hobby would be nice",
    "today": "a flora is in the mane and has been in both battles",
    "needs": "a flora lies under the rocker and holds its breath",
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
    for k in range(24):                                         # boughs for ribs, the long way
        a = math.tau * (k + 0.5) / 24
        if abs(math.cos(a)) > 0.80 and k % 2:                   # you can see the core from both sides
            continue
        pt = lambda x: at(x, 0) + (G * math.cos(a) + U * math.sin(a)) * ((476 + 12 * math.sin(x / 90 + 2 * k)) * math.sqrt(max(0.0, 1 - (x / 662) ** 2)) + 12) * (1.08 if math.sin(a) < -0.5 else 1)
        rod_([pt(x) for x in np.sin(np.linspace(-1.42, 1.42, 40)) * 655], 32, 15, second, "great ribs", 38)
        for z in range(5):                                      # still in leaf
            x = -520 + 240 * z + 70 * math.sin(3 * k + z); p = pt(x); o = W.unit(p); d = W.unit(X * (1 if (k + z) % 2 else -1) + 0.55 * o + 0.6 * np.cross(o, X) * math.sin(2 * k + z))
            for v in range(2):
                w.part = "great leaves"; w.plate(p + o * 34 + d * (30 + 40 * v), W.unit(np.cross(d, np.cross(o, d))), d, ((46, 30)[v], 16, 40), leaf_)
    for k in range(7):                                          # hazel, going round
        x = -480 + 160 * k; r = (476 * math.sqrt(1 - (x / 662) ** 2) + 44); rod_([at(x + 16 * math.sin(3 * a), 0) + (G * math.cos(a) + U * math.sin(a) * (1.04 if math.sin(a) < 0 else 1)) * r for a in np.linspace(0, math.tau, 45)], 28, 13, second, "great hazel", 40)
    NK = [at(440, 270), at(540, 420), at(600, 560), at(628, 690)]; w.part = "great neck"; T.stem(w, W.resample(NK, 28), lambda s: 176 - 82 * s, 18, 28, subject, thick=9)
    HD = [at(596, 752), at(668, 716), at(752, 646), at(832, 566), at(886, 510)]; hr = lambda s: 92 + 16 * math.sin(math.pi * min(1, s * 2.2)) - 46 * min(1, max(0, s - 0.3) / 0.4) + 10 * max(0, s - 0.8) / 0.2; w.part = "great face"; T.stem(w, W.resample(HD, 26), hr, 14, 26, subject, thick=9)
    hx = W.unit(HD[-1] - HD[1]); hu = W.unit(np.cross(G, hx)); hu = hu if hu @ U > 0 else -hu
    solid(HD[-1] + hx * 6, (G, hu, hx), (62, 60, 48), 30, (26, 13, 26), lambda e: subject, "great nose", lambda e: e[2] > 0); solid(HD[0], (G, hu, hx), (90, 90, 60), 34, (30, 13, 30), lambda e: subject, "great nose", lambda e: e[2] < 0)
    for e in (-1, 1):
        c = at(700, 716, e * 100); w.part = "great eyes"; w.plate(c, G * e, hx, (42, 13, 50), leaf_); w.plate(c + G * e * 20, G * e, hx, (24, 13, 28), second)
        rod_([c + G * e * 12 + hx * v * 44 + hu * (42 - 14 * v * v) for v in np.linspace(-1, 1, 5)], 15, 15, second, "great brows", 24)
        w.part = "great nostrils"; w.plate(HD[-1] + G * e * 64 + hu * 16 + hx * 14, G * e, hx, (20, 13, 26), second)
        rod_([HD[-1] + hx * 22 - hu * 30 + G * e * 54, HD[-1] - hx * 46 - hu * 26 + G * e * 66, HD[-1] - hx * 96 - hu * 14 + G * e * 72], 13, 13, second, "great smile", 28)
        b = at(612, 818, e * 52); w.part = "great ears"             # both ears
        for j in range(4):
            w.plate(b + (U * 0.9 + 0.2 * X + 0.25 * G * e) * 34 * j, W.unit(X - 0.4 * U), W.unit(U * 0.9 + 0.2 * X + 0.25 * G * e), ((44, 50, 36, 18)[j], 14, 32), subject)
        rod_([HD[-2] + G * e * 84, at(660, 560, e * 128), at(420, 640, e * 90), at(300, 640, e * 40)], 15, 15, leaf_, "great reins", 36)
    for s, kk in ((0.52, 24), (0.93, 24)):                      # bridle
        c = HD[1] * (1 - s) + HD[-1] * s; rr = hr(0.22 + 0.75 * s) + 15; rod_([c + (G * math.cos(a) + hu * math.sin(a)) * rr for a in np.linspace(0, math.tau, 19)], 22, 15, second, "great bridle", 30)
    for i in range(74):                                         # leaves for a mane
        s = (i // 2) / 36; p = at(330, 420) * (1 - s) ** 2 + at(400, 700) * 2 * s * (1 - s) + at(600, 860) * s * s; e = 1 if i % 2 else -1; d = W.unit(-X * (0.8 + 0.35 * math.sin(2.3 * i)) + U * (0.55 * s - 0.25 + 0.35 * math.sin(1.7 * i)) + G * e * 0.55); n_ = W.unit(np.cross(d, np.cross(U, d)))
        for h in range(3):
            w.part = "great mane"; w.plate(p + d * (24 + 46 * h) - U * 7 * h * h, n_, d, ((54, 84, 50)[h], 22, 47), leaf_)
    for i in range(17):                                         # willow for a tail
        a = 2.4 * i; o = (U * math.cos(a) + G * math.sin(a)) * 11 * math.sqrt(i); q = lambda v: at(-628 - 300 * v + 90 * v * v, 190 + 250 * v - 780 * v * v, 0) + o * (1 + 3.4 * v); L = 0.80 + 0.2 * ((i * 0.618) % 1); pts = [q(v * L) for v in np.linspace(0, 1, 12)]; rod_(pts, 34, 24, leaf_, "great tail", 44)
        for v in np.linspace(0.30, 1, 5):
            p = q(v * L); t = W.unit(q(v * L + 0.02) - q(v * L - 0.02))
            for e in (-1, 1):
                d = W.unit(t + e * 0.55 * W.unit(np.cross(t, G + 0.3 * o / 20))); w.part = "great tail leaves"; w.plate(p + d * 88, W.unit(np.cross(d, np.cross(G, d))), d, (30, 20, 62), leaf_)
    ry = lambda x: -1000 + x * x / 2700
    for e in (-1, 1):
        for s in (-1, 1):                                       # four fine legs
            pts = [at(s * 380, -300, e * 150), at(s * 500, -470, e * 178), at(s * 556, -620, e * 188), at(s * 640, ry(640) + 78, e * 196)] if s > 0 else [at(-400, -290, e * 150), at(-560, -430, e * 178), at(-560, -610, e * 188), at(-660, ry(660) + 78, e * 196)]
            w.part = "great legs"; T.stem(w, W.resample(pts, 27), lambda v: 84 - 42 * min(1, v * 1.5), 11, 27, subject, thick=8)
            w.part = "great hooves"; T.stem(w, W.resample([pts[-1] + U * 12, pts[-1] - U * 48], 20), lambda v: 52 + 14 * v, 11, 20, second, thick=14)
        for z in (-1, 1):                                       # the rockers
            rod_([at(x, ry(x) - 8, e * 196 + z * 20) for x in np.linspace(-860, 860, 50)], 36, 46, subject, "great rockers", 40)
        for s in (-1, 1):
            rod_([at(s * (860 + 34 * math.sin(v)), ry(860) + 34 - 34 * math.cos(v), e * 196) for v in np.linspace(0.2, 4.3, 9)], 40, 30, subject, "great rockers", 26)
    for k in range(8):
        x = -770 + 220 * k; w.part = "great slats"; rod_([at(x, ry(x) + 26, z) for z in np.linspace(-168, 168, 8)], 52, 20, second, "great slats", 42)
    for i in range(26):                                         # moss on it, and a fern or two
        x = -800 + 1600 * ((i * 0.618) % 1); e = 1 if i % 2 else -1; b = at(x, ry(x) + 24, e * 196); 
        if min(abs(x - z) for z in (640, -660)) < 80:
            continue
        for j in range(4):
            d = W.unit(U * 1.1 + X * math.cos(1.57 * j + i) * 0.9 + G * math.sin(1.57 * j + i) * 0.9); w.part = "great ferns"; w.plate(b + d * 36, W.unit(np.cross(d, np.cross(U, d))), d, (24, 11, 58), leaf_)
    for i in range(-3, 4):                                      # saddle
        for j in range(-6, 7):
            a = math.pi / 2 + j * 0.115; x = 60 + i * 46; r = 476 * math.sqrt(1 - (x / 662) ** 2) + 78 + 12 * abs(i) ** 1.4 * (abs(j) < 3); w.part = "great saddle"; o = G * math.cos(a) + U * math.sin(a); w.plate(at(x, 0) + o * r, o, X, (52, 22, 43), leaf_)
    Q = 1.0; hp = at(60, 640); person(hp, U, X, Q, (((-70, 118, 60), (-46, 74, 128)), ((70, 160, 10), (96, 250, 40))), (((-92, -40, 50), (-128, -120, 20)), ((92, -40, 50), (128, -120, 20))), subject, True, second, subject, second, "great rider")
    g = W.unit(np.cross(U, X)); rod_([hp + U * (250 + 34 * j) + X * (44 + 30 * j) + g * 96 for j in range(6)], 20, 16, second, "great stick", 32)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "great eyes", "great nostrils", "great smile", "great rider")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 260, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 960, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -560, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Derby", "membrane": "Justthefringe", "cytoplasm": ("Gallop", "even"), "sky": "Listening"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hobby", "Time"), ("Grasshopper", "Space"), ("Beetle", "Mass"), ("Ladybird", "Charge"), ("Mouse", "Space"), ("Moth", "Time"))]
HIVES = []
