"""A zip wire through the tree tops, with somebody halfway along it screaming past the front of the core, a queue on the platform holding on to the tree, and somebody at the far end upside down in the net.

It was perfectly safe the whole time.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "zipwire"
SEED = 3863
NAME = "You Have to Actually Let Go"
DESCRIPTION = "There is a man called Marcus and he has clipped you on twice and he has pulled it, look, he has pulled it, he says you could hang a cow off that. And you are standing on a plank. And there is a tree, and you have got both arms round it. And everybody has gone. Your sister has gone. A lady of seventy has gone, and she said wheee. And he says, sit back in it. And he says, you just have to step off, and I said, I am going to, and he said, you have to actually let go of the tree. And I said I have. And he said, you have not. And there were eleven people behind me. And then there is a noise like a bee in a tin, and it is you. And it is all going past, it is going past very fast and it is all green, and there is a second, about half way, when you are not frightened of anything. And then there are wood chips. And then you want to go again. Fly in off the platform, down along the wire, round the light, and into the net. Marcus says mind your teeth."
ORIGIN = {
    "maker": "two tall trees, a drum of steel cable, and a man called Marcus",
    "today": "a flora stays where it is put",
    "needs": "a flora that is mostly a way of getting from one tree to another, screaming",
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
    TA, TB = P(800, 0, 250), P(-800, 0, 250); ya, yb = 640, 330; w1 = lambda t: P(800 - 1600 * t, ya + (yb - ya) * t - 170 * math.sin(math.pi * t) * 0.62, 250 + 330 * math.sin(math.pi * t) ** 0.8)
    for i, (T_, top, r) in enumerate(((TA, 740, 74), (TB, 700, 84), (P(330, 0, -760), 720, 60), (P(-380, 0, -740), 730, 66))):
        gy = land(T_ @ S, T_ @ G); pts = [T_ + U * y for y in np.arange(gy + 20, top, 44)]; pts = [p for p in pts if ok(p) and np.linalg.norm(p) < 1085]; w.part = "great trunks" if i < 2 else "trunks"
        if len(pts) > 3:
            T.stem(w, pts, lambda t: r * (1.25 - 0.45 * t), 10 if i < 2 else 8, 44, leaf_, thick=3)
        for k in range(46):                                     # it is all green
            a = k * W.GOLDEN + i; q = 60 + 210 * ((k * 0.7549) % 1); p = T_ + P(math.cos(a) * q, top + 30 - 190 * ((k * 0.5698) % 1), math.sin(a) * q)
            if ok(p) and np.linalg.norm(p) < 1095 and min(np.linalg.norm(p - w1(t)) for t in np.linspace(0, 1, 21)) > 150 and (i > 1 or p @ U > top - 60):
                w.part = "leaves"; w.plate(p, W.unit(U + 0.6 * T.round_about(U, k)), T.round_about(U, 2.1 * k), (50, 6, 74), leaf_ if k % 3 else second)
    w.part = "great wire"; run = W.resample([w1(t) for t in np.linspace(0, 1, 60)], 40)
    for a, b in zip(run, run[1:]):
        w.plate((a + b) / 2, G, W.unit(b - a), (15, 14, np.linalg.norm(b - a) * 0.94), second)
    for T_, y, s in ((TA, 380, -1), (TB, 60, 1)):               # you are standing on a plank
        w.part = "great platforms"
        for x in np.arange(-150, 151, 50):
            for z in (-105, -35, 35, 105):
                if abs(x) < 90 and abs(z) < 90 and math.hypot(x, z) < 105:
                    continue
                p = T_ + P(x, y, z)
                if ok(p):
                    w.plate(p, U, G, (45, 26, 66), second)
        for x, z in ((-150, -130), (150, -130), (-150, 130), (150, 130)):
            if x * s < 0 or z < 0 or True:
                q = T_ + P(x, y, z); rod_([q + U * 16, q + U * 130], 18, 18, second, "great rails", 38); rod_([q - U * 14, T_ + P(x * 0.5, y - 150, z * 0.5)], 20, 18, second, "great rails", 38)
        for z in (-130, 130):
            rod_([T_ + P(-150, y + 128, z), T_ + P(150, y + 128, z)], 18, 16, second, "great rails", 42)
    def head(c, x, u, f, k, hat, face, mouth):
        solid(c, (x, u, f), (42 * k, 46 * k, 42 * k), 40, (25 * k, 13, 25 * k), face, "great heads"); solid(c + u * 12 * k, (x, u, f), (52 * k, 52 * k, 52 * k), 42, (31 * k, 14, 31 * k), hat, "great helmets", keep=lambda e: e[1] > 0.25)
        w.part = "great faces"
        for s in (-1, 1):
            w.plate(c + f * 48 * k + x * s * 16 * k + u * 4 * k, f, u, (14 * k, 12, 16 * k), leaf_)
        w.plate(c + f * 48 * k - u * 20 * k, f, u, (22 * k, 12, (26 if mouth else 9) * k), leaf_)
    # and it is you
    Q = 1.62; t0 = 0.38; A = w1(t0); d = W.unit(w1(t0 + 0.02) - w1(t0 - 0.02)); f = W.unit(0.55 * d + 0.83 * G); f = W.unit(f - U * (f @ U)); x = np.cross(U, f); D, F, X, V = d * Q, f * Q, x * Q, U * Q
    w.part = "great pulley"; w.plate(A - U * 30, f, d, (60, 34, 96), leaf_); hip = A - V * 318 - D * 26; ch = A - V * 205 + D * 4
    solid((hip + ch) / 2, (x, W.unit(ch - hip), np.cross(x, W.unit(ch - hip))), (56 * Q, 92 * Q, 42 * Q), 78, (30 * Q, 34, 32 * Q), subject, "great body")
    hd = ch + V * 74 + F * 14; head(hd, x, U, f, 1.15 * Q, second, subject, True)
    for s in (-1, 1):
        rod_([ch + X * s * 52 + V * 20, ch + X * s * 66 + V * 100 + F * 10, A - U * 62 + x * s * 26], 27 * Q, 25 * Q, subject, "great arms", 40)
        e = hip + X * s * (84 + 20 * s) + F * 190 + V * (30 + 44 * s); rod_([hip + X * s * 30, hip + X * s * 58 + F * 92 + V * 24, e], 36 * Q, 32 * Q, second, "great legs", 42); w.part = "great shoes"
        w.plate(e + F * 20 + V * 8, f, U, (34 * Q, 26, 58 * Q), leaf_)
    for m in range(5):                                          # like a bee in a tin
        q = hip - d * (190 + 24 * m) + U * (330 - 92 * m) - f * 20; rod_([q, q - d * (150 + 34 * (m % 3))], 24, 20, subject, "great whoosh", 42)
    # you have to actually let go of the tree
    Q = 1.45; b = TA + P(-128, 394, 20); f = S; x = np.cross(U, f); F, X, V = f * Q, x * Q, U * Q; solid(b + V * 116, (x, U, f), (46 * Q, 78 * Q, 38 * Q), 56, (29 * Q, 28, 30 * Q), subject, "great queue"); head(b + V * 232, x, U, W.unit(f * 0.3 + G), 0.95 * Q, second, subject, False)
    for s in (-1, 1):
        rod_([b + X * s * 26 + V * 8, b + X * s * 24 + V * 50], 30 * Q, 26 * Q, second, "great queue", 34); rod_([b + X * s * 46 + V * 166, b + X * s * 104 + F * 60 + V * 174, b + X * s * 72 + F * 130 + V * 180], 26 * Q, 24 * Q, subject, "great queue arms", 36)
    # and then there are wood chips
    c = TB + P(180, 250, 60); w.part = "great net"
    for i in range(9):
        for j in range(8):
            for q, (u1, v1) in enumerate(((1, 0), (0, 1))):
                g_ = lambda a_, b_: TB + P(130 + 40 * math.sin(math.pi * a_ / 9) * math.sin(math.pi * b_ / 8), 90 + 34 * b_, -140 + 34 * a_)
                a_, b_ = g_(i, j), g_(i + u1, j + v1)
                if ok((a_ + b_) / 2):
                    w.plate((a_ + b_) / 2, S, W.unit(b_ - a_), (9, 9, 28), second)
    up = W.unit(P(-0.1, -1, 0.1)); f = W.unit(S + 0.8 * G); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); c = TB + P(250, 330, 40)
    Q = 1.4; solid(c, (x, up, f), (44 * Q, 74 * Q, 36 * Q), 52, (28 * Q, 28, 29 * Q), subject, "great upside down"); head(c + up * 116 * Q, x, up, f, 0.95 * Q, second, subject, True)
    for s in (-1, 1):
        rod_([c - up * 104 + x * s * 34, c - up * 210 + x * s * 92, c - up * 225 + x * s * 185 - f * 24], 40, 34, second, "great upside down", 30); rod_([c + up * 62 + x * s * 62, c + up * 118 + x * s * 160], 32, 28, subject, "great upside down", 30)
    for i in range(190):
        a, r = i * W.GOLDEN, 300 * math.sqrt((i * 0.7549) % 1); s_, g_ = -760 + r * math.cos(a), 320 + r * math.sin(a); p = P(s_, land(s_, g_) + 34 + 30 * (1 - r / 300), g_)
        if ok(p):
            w.part = "wood chips"; w.plate(p, W.unit(U + 0.7 * T.round_about(U, i)), T.round_about(U, 2 * i), (38, 28, 60), subject if i % 2 else second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great faces", "great helmets", "great heads", "great pulley", "great arms", "great body", "great shoes", "great legs", "great queue arms", "great queue", "great upside down", "great wire", "great whoosh")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-300, 560, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-110, 130, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 930, 420).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -300, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Bigcoaster", "cytoplasm": ("Treetops", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
