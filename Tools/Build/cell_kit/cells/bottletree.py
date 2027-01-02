"""A bare old tree outside a kitchen door with a blue bottle pushed on to the end of every branch. The core is in the middle where the light comes through them all. It is to catch whatever comes by at night.

There is something in one of them.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bottletree"
SEED = 5407
NAME = "There Is One in the Third Bottle Along"
DESCRIPTION = "Her grandmother had one, and her grandmother had one, and it came over the sea with somebody who was not allowed to bring anything else. You want a dead tree. A cedar is good, a crepe myrtle is good. You take off all the leaves and you cut the twigs short, and on the end of every single one you put a bottle. Blue is best. Because they come about at night, you see, those things, they get in under the door, they sit on your chest. But they cannot leave a blue bottle alone. They think, oh, look at that. And they go in. And it is nice in there. And then they cannot find the way out, and in the morning the sun comes up and that is that. And if there is a wind, late, you can hear them in there, going whoo. Fly in by the kitchen door, up between the bottles, once round the light, and out over the top. Do look. Do not look for long. It is how they got all of the others."
ORIGIN = {
    "maker": "a grandmother, and her grandmother, and a lot of empty bottles",
    "today": "a flora is keeping well away from the third one along",
    "needs": "a flora thought, oh, look at that",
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
    bows = [([at(120, -900, -80), at(80, -680, -140), at(-40, -560, -330), at(-90, -260, -520), at(-60, 120, -560)], 92, 60)]
    tips = []
    def bough(a, b, c, r0, r1, sub):
        w.part = "great boughs"; T.stem(w, [a, b, c], lambda t: r0 - (r0 - r1) * t, 7, 45, second, thick=6); tips.append((c, W.unit(W.unit(c - b) + 0.5 * U)))
        for q, d, L in sub:
            p = a * (1 - q) ** 2 + 2 * b * q * (1 - q) + c * q * q; d = W.unit(d); e = p + d * L
            if 520 < np.linalg.norm(e) < 960: w.part = "great boughs"; T.stem(w, [p, p + d * L * 0.5 + U * 12, e], lambda t: 20 - 8 * t, 5, 44, second, thick=6); tips.append((e, W.unit(d + 0.5 * U)))
    w.part = "great trunk"; T.stem(w, bows[0][0], lambda t: 92 - 32 * t, 12, 45, second, thick=7)
    top = at(-60, 110, -560); mid_ = at(-90, -260, -520); low = at(-20, -560, -310)
    bough(top, at(-160, 480, -480), at(-200, 760, -190), 50, 16, ((0.35, X * 0.7 + U * 0.5 - G * 0.4, 210), (0.6, X * -1 + U * 0.5, 220), (0.8, X * 0.8 + U * 0.8, 190)))
    bough(top, at(180, 420, -560), at(420, 660, -300), 46, 16, ((0.4, U + G * -0.5, 220), (0.7, X + G * -0.3, 210), (0.85, U * 0.9 - X * 0.3, 190)))
    bough(at(-200, 700, -260), at(-120, 860, 60), at(60, 780, 380), 30, 14, ((0.5, U * 0.3 - X, 190), (0.75, X + U * 0.5, 180)))
    bough(mid_, at(-520, -160, -440), at(-780, 180, -160), 56, 16, ((0.35, U * 0.9 - G * 0.6, 220), (0.6, U - X * 0.2, 230), (0.75, -X - U * 0.2 - G * 0.4, 170), (0.9, G + U * 0.3, 210)))
    bough(at(-740, 120, -200), at(-840, 260, 120), at(-640, 330, 430), 28, 14, ((0.4, U + X * -0.2, 190), (0.6, -U * 0.6 - X * 0.4, 180), (0.85, X * 0.4 + U, 180)))
    bough(mid_, at(380, -240, -480), at(730, 40, -220), 56, 16, ((0.4, U * 0.8 - G * 0.7, 220), (0.65, U + X * 0.1, 220), (0.85, X - U * 0.3, 160)))
    bough(at(700, 0, -240), at(850, 120, 90), at(690, 240, 400), 28, 14, ((0.4, X * 0.5 + U, 180), (0.65, -U + X * 0.3, 190), (0.85, U - X * 0.3, 190)))
    bough(low, at(-420, -620, -40), at(-620, -420, 330), 52, 16, ((0.5, -X - U * 0.1, 220), (0.7, -U * 0.4 + G * 0.8, 200), (0.85, -X + G * 0.3, 190)))
    bough(low, at(440, -640, 0), at(560, -480, 400), 52, 16, ((0.45, X + U * 0.3 - G * 0.2, 230), (0.7, X + U * 0.2 + G * 0.2, 210), (0.85, -U * 0.5 + G, 170)))
    bough(at(-420, -560, 120), at(-240, -700, 420), at(40, -640, 640), 28, 14, ((0.6, -U * 0.8 + G * 0.4, 150),))
    prof = ((-34, 14), (6, 15), (30, 19), (54, 40), (84, 46), (118, 46), (150, 45), (176, 36))
    def bottle(e, d, q, dom, tag):                               # blue is best
        a = W.unit(np.cross(d, G + 0.3 * X)); b = np.cross(d, a)
        for i, ((y0, r0), (y1, r1)) in enumerate(zip(prof, prof[1:])):
            M = 7 if r1 < 22 else 10
            for m in range(M):
                v = math.tau * m / M; o = a * math.cos(v) + b * math.sin(v); p0, p1 = e + (d * y0 + o * r0) * q, e + (d * y1 + o * r1) * q; p = (p0 + p1) / 2; t = W.unit(p1 - p0)
                if ok(p): w.part = tag; w.plate(p, W.unit(np.cross(np.cross(d, o), t)), t, (math.tau * (r0 + r1) / 2 * q / M * 0.84, 11, np.linalg.norm(p1 - p0) * 0.92), dom)
        for m in range(4):
            v = math.tau * m / 4; o = a * math.cos(v) + b * math.sin(v); w.part = tag; w.plate(e + (d * 182 + o * 18) * q, d, o, (28 * q, 8, 30 * q), dom)
    for i, (e, d) in enumerate(tips):
        q = 1.0 + 0.32 * ((i * 0.618) % 1)
        if np.linalg.norm(e + d * 190 * q) < 1096: bottle(e, d, q, subject if i % 4 == 2 else leaf_, "great bottles")
    e, d = at(330, -330, 520), W.unit(U * 0.9 + X * 0.16 + G * 0.1); T.stem(w, [at(520, -500, 340), at(400, -470, 470), e], lambda t: 26 - 10 * t, 6, 44, second, thick=6); bottle(e, d, 2.0, leaf_, "great bottles")
    c = e + d * 235; f = G; sd = X                                 # do look. Do not look for long
    solid(c, (X, d, G), (62, 74, 60), 40, (30, 12, 32), subject, "small haint")
    for s in (-1, 1): w.part = "small haint eyes"; w.plate(c + G * 104 + X * s * 30 + U * 18, G, U, (26, 16, 36), second); w.plate(c + G * 106 + X * s * 78 - U * 26, G, U, (24, 14, 40), subject)
    w.part = "small haint eyes"; w.plate(c + G * 106 - U * 40, G, U, (24, 16, 34), second)
    for i in range(210):                                         # the yard
        v = i * W.GOLDEN; R = 700 * math.sqrt((i + 0.5) / 210); p = ring(v) * R - U * (800 - 0.0002 * R * R)
        if ok(p): w.part = "small yard"; w.plate(p, W.unit(U + 0.2 * ring(3 * i)), ring(2 * i), (54, 7, 60), second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "small haint eyes", "small haint")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 30, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-780, -160, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-260, 980, 430).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -560, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Lasttoleave", "cytoplasm": ("Fryup", "even"), "sky": "Bothways"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Owl", "Space"), ("Duskbat", "Space"), ("Bee", "Charge"), ("Mouse", "Time"), ("Beetle", "Mass"), ("Gecko", "Time"))]
HIVES = []
