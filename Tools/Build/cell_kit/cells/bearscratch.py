"""A brown bear up on its back legs with its back against a birch and its eyes shut, scratching, and the core in the fork beside it shaking like a lamp, while a cub has a go on a smaller tree.

Do not talk to it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bearscratch"
SEED = 3917
NAME = "Left a Bit"
DESCRIPTION = "You cannot reach it. That is the whole trouble with being a bear, you have got the best scratching things in the wood and they do not go round the back. And it has been there since October. You go to sleep with it, and you wake up with it. And you come out, and you have not eaten for five months, and you have not had a drink, and you have not said good morning to anybody, and there is only one thing in your head, and it is a tree. And it is the same tree. It was your mother's tree. It has got a dent in it. And you stand up, and you turn round, and you go down a bit. And up a bit. And left a bit. And your leg goes. And the birds all get off, and it is raining bits, and there is a noise coming out of you that you have never heard before, and you do not care who hears it. Oh. There. There. Just there. Fly in past the elbow, round the light, down the back, and up. Do not stop."
ORIGIN = {
    "maker": "five months in a hole, a birch tree, and somewhere you cannot reach",
    "today": "a flora is eaten, or slept in, or walked past",
    "needs": "a flora that knows exactly where",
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
    def tree(pts, r0, r1, n, tag, dent=None):
        run = W.resample([np.asarray(p, float) for p in pts], 42); run = [p for p in run if ok(p) and np.linalg.norm(p) < 1092]; w.part = tag
        T.stem(w, run, lambda t: r0 + (r1 - r0) * t, n, 42, lambda k, i: second if math.sin(2.1 * k + 1.3 * i) > 0.80 or k % 7 == 3 and i % 3 else leaf_, thick=9)
        return run
    gy = land(410, 300); tr = tree([P(470, gy + 20, 330), P(455, -260, 300), P(470, 60, 290), P(520, 400, 260), P(610, 720, 200)], 88, 44, 12, "great birch")
    t2 = tree([P(-420, land(-420, 210) + 20, 210), P(-455, -200, 190), P(-480, 100, 170), P(-440, 420, 150), P(-330, 760, 110)], 70, 36, 10, "great birch"); t3 = tree([P(-640, land(-640, 520) + 20, 520), P(-648, -160, 510), P(-670, 160, 480), P(-720, 420, 440)], 36, 18, 7, "small birch")
    tree([P(180, land(180, -640) + 20, -640), P(170, 100, -650), P(230, 720, -600)], 60, 32, 9, "birches"); tree([P(-300, land(-300, -680) + 20, -680), P(-310, 100, -690), P(-260, 640, -680)], 54, 30, 9, "birches")
    for i in range(150):                                        # and it is raining bits
        h = (i * 0.7549) % 1; a = i * W.GOLDEN; r = 60 + 240 * ((i * 0.5698) % 1); c = (tr[-3], t2[-3], tr[-7])[i % 3]; p = c + P(math.cos(a) * r, 90 - 240 * h if i % 4 else -300 - 420 * h, math.sin(a) * r)
        if ok(p) and np.linalg.norm(p) < 1095:
            w.part = "leaves"; w.plate(p, T.round_about(U, 2.3 * i) + 0.4 * U, T.round_about(U, 1.1 * i) + 0.6 * U, (36, 9, 48), leaf_ if i % 3 else second)
    def bear(at, yaw, k, tag, lean):                            # there, just there
        f = W.unit(G * math.cos(yaw) + S * math.sin(yaw)); x = np.cross(U, f); L = lambda a, b, c: at + (x * a + U * b + f * c) * k; up = W.unit(U + x * lean)
        solid(L(0, 250, 0), (np.cross(up, f), up, f), (150 * k, 218 * k, 120 * k), int(190 * k ** 1.2), (50 * k ** 0.6, 20, 52 * k ** 0.6), subject, tag + " body")
        solid(L(4, 220, 34), (np.cross(up, f), up, f), (104 * k, 158 * k, 100 * k), int(66 * k), (46 * k ** 0.6, 18, 48 * k ** 0.6), second, tag + " tummy", keep=lambda e: e[2] > 0.25)
        h = L(30 * lean * 5, 540, 26); hf = W.unit(f * 0.80 + U * 0.60); hu = W.unit(U - hf * (U @ hf)); hx = np.cross(hu, hf)
        solid(h, (hx, hu, hf), (104 * k, 94 * k, 98 * k), int(104 * k), (42 * k ** 0.6, 18, 42 * k ** 0.6), subject, tag + " head"); m_ = h + hf * 108 * k - hu * 24 * k; solid(m_, (hx, hu, hf), (52 * k, 42 * k, 56 * k), int(40 * k) + 10, (30 * k ** 0.6, 15, 30 * k ** 0.6), second, tag + " muzzle")
        w.part = tag + " nose"; w.plate(m_ + hf * 60 * k + hu * 18 * k, hf, hx, (30 * k, 24, 46 * k), leaf_)
        w.plate(m_ + hf * 44 * k - hu * 50 * k, W.unit(hf - 0.6 * hu), hu, (34 * k, 14, 58 * k), leaf_)
        for s in (-1, 1):
            for v in (-1, 0, 1):                                # its eyes shut
                w.part = tag + " eyes"; w.plate(h + hf * 90 * k + hx * (s * 46 + 13 * v) * k + hu * (34 - 8 * v * v) * k, W.unit(hf + 0.3 * hx * s), W.unit(hx - hu * v * 0.6), (10 * k, 15, 15 * k), leaf_)
            for r in (0, 1):
                w.part = tag + " ears"
                for q in range(5 if r == 0 else 1):
                    b = math.pi * (q + 0.5) / 5 if r == 0 else 0; c = h + hx * s * 84 * k + hu * 84 * k; e = hx * math.cos(b) + hu * math.sin(b)
                    w.plate(c + (e * 34 * k if r == 0 else hf * 6), W.unit(e if r == 0 else hf), hf if r == 0 else hu, (24 * k, 14, 26 * k) if r == 0 else (34 * k, 12, 34 * k), subject if r == 0 else second)
            sh = L(118 * s, 400, 20); el = L(236 * s, 500 + 30 * s, 50); hd = L((190 - 22 * s) * s, 640 + 30 * s, 60); run = W.resample([sh, el, hd], 34); w.part = tag + " arms"
            T.stem(w, run, lambda t: (62 - 14 * t) * k, 9, 34, subject, thick=16); solid(hd + U * 20 * k, (x, U, f), (56 * k, 52 * k, 38 * k), 30, (28 * k ** 0.6, 15, 28 * k ** 0.6), subject, tag + " paws")
            for v in range(4):
                w.part = tag + " claws"; w.plate(hd + U * 82 * k + x * (v - 1.5) * 24 * k + f * 18 * k, f, W.unit(U + f * 0.5), (12 * k, 14, 46 * k), leaf_)
            hp = L(84 * s, 110, 20); kn = L(142 * s, 40, 76); ft = L((116 + (50 if s > 0 else 0)) * s, 16 + (56 if s > 0 else 0), 66 + (70 if s > 0 else 0)); run = W.resample([hp, kn, ft], 32); w.part = tag + " legs"
            T.stem(w, run, lambda t: (84 - 24 * t) * k, 10, 32, subject, thick=16); solid(ft + f * 44 * k, (x, W.unit(U + 0.8 * f * (s > 0)), W.unit(f - 0.8 * U * (s > 0))), (54 * k, 34 * k, 84 * k), 36, (30 * k ** 0.6, 15, 30 * k ** 0.6), second, tag + " feet")
            for m in range(3):                                  # and a bit
                b = (m - 1) * 0.5; c = L(s * (190 + 40 * m), 250 + 110 * (m - 1), -40); w.part = "great wiggle"
                if ok(c):
                    w.plate(c, f, W.unit(U + 0.4 * s * (m - 1) * x), (13, 12, 92 * k), leaf_)
    bear(P(350, land(350, 505) + 30, 505), 0.22, 1.02, "great bear", 0.10); bear(P(-590, land(-590, 700) + 20, 700), -0.30, 0.44, "small bear", -0.10)
    for i in range(24):                                         # the birds all get off
        a = i * W.GOLDEN; p = P(640 + 130 * math.cos(a), 640 + 200 * ((i * 0.7549) % 1), 60 + 260 * math.sin(a)); d = W.unit(P(math.cos(a), 0.7, math.sin(a))); x = W.unit(np.cross(U, d))
        if ok(p) and np.linalg.norm(p) < 1070 and i % 3 == 0:
            for s in (-1, 1):
                w.part = "birds"; w.plate(p + x * s * 24, W.unit(U - x * s * 0.6), W.unit(x * s + U * 0.5 - d * 0.3), (22, 9, 46), second)
            w.plate(p, U, d, (14, 14, 40), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bear eyes", "great bear nose", "great bear claws", "great bear ears", "great bear muzzle", "great bear paws", "great bear arms", "great bear head", "great bear tummy", "great bear feet", "great bear legs", "great bear body", "small bear eyes", "small bear claws", "small bear paws", "small bear nose", "small bear muzzle", "small bear ears", "small bear head", "small bear tummy", "small bear body")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-190, -60, 1080).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 380, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 640, 830).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(120, -300, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Holdverystill", "membrane": "Heisnothim", "cytoplasm": ("Picnicthief", "even"), "sky": "Notcomingdown"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
