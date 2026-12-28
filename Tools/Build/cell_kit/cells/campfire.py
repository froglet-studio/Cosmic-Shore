"""A campfire burning down in a clearing at night, with the core for the heart of it, the logs leaning together, a ring of stones, four logs to sit on and seven marshmallows held out on sticks.

Nobody is saying anything. It is nice.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "campfire"
SEED = 3709
NAME = "It Is Following Me"
DESCRIPTION = "It always blows on me. I have moved twice. I was over there, and it blew on me, so I came round here, and it has come round as well. And everybody else is fine. And he said it goes for the nice one, and I said, does it, and I moved again. And after a bit nobody was talking. It was not like when nobody is talking in a car. Everybody was looking at the same bit. There is a bit in the middle, where it is orange and it goes in and out, like something asleep. And you could look at that all night. And I think people have been. I think that is how long we have been at it. Mine had caught fire by then, and I blew it out, and it was black on the outside and I ate it, and it was the best thing I have ever had, and I have not been able to get it to happen at home. Fly in between the logs, round the light, up with the sparks, and back down along somebody's stick. Budge up."
ORIGIN = {
    "maker": "a clearing, a lot of dry sticks, and nobody having to be anywhere",
    "today": "a flora stands up and does not burn",
    "needs": "a flora lying down, giving back all the summers it ever had, in one evening",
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
    n = 9
    for q in range(n):                                          # leaning together
        a = math.tau * (q + 0.5) / n + 0.06 * math.sin(3 * q) + math.pi / 2; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        if o @ G > 0.90:
            continue
        lo_ = o * 800; lo_ = lo_ + U * (land(lo_ @ S, lo_ @ G) + 60); hi = o * (290 + 30 * math.sin(2 * q)) + sd * 90 + U * (830 + 50 * math.sin(1.7 * q)); mid_ = (lo_ + hi) / 2
        k = max(1, 560 / max(1, np.linalg.norm(mid_ - U * 60))); pts = [lo_ + (hi - lo_) * t for t in np.linspace(-0.02, 1.03, 60)]
        run = [p for p in W.resample(pts, 36) if ok(p) and np.linalg.norm(p) > 520]
        w.part = "great logs"
        if len(run) > 5:
            T.stem(w, run, lambda t: 58 - 14 * t, 10, 36, lambda k_, i, L=len(run): second if k_ > L * 0.42 and (k_ * 3 + i * 5) % 7 < 3 else leaf_, thick=6, furrow=0.2)   # it has caught
            e = run[-1]; d = W.unit(run[-1] - run[-3]); u, v = W.tangent_pair(d)
            for r, m in ((14, 3), (34, 7)):
                for i in range(m):
                    h = u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m); w.plate(e + h * r + d * 16, d, h, (24, 12, 19), second)
    for q in range(16):                                         # tongues
        a = q * W.GOLDEN; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o); H = 520 + 330 * ((q * 0.7549) % 1); r0 = 500 + 40 * math.sin(q); W_ = 96 + 36 * math.sin(2.1 * q)
        if o @ G > 0.72:
            H *= 0.45
        def f(u, v, k=0.0):
            y = -330 + (H + 330) * v; r = max(r0 * (1 - 0.55 * max(0, v - 0.35) ** 1.1), math.sqrt(max(0, 505 ** 2 - y * y))); lean = 95 * math.sin(3.3 * v + q) * v
            return o * (r + k + 24 * math.sin(5 * v + q)) + U * y + sd * (u * W_ * math.sin(math.pi * min(1, 0.16 + 0.84 * v)) ** 0.8 * (1.2 - 0.5 * v) + lean)
        w.part = "great flames"; us, vs = np.linspace(-1, 1, 5), np.linspace(0, 0.98, 15)
        T.sheet(w, f, us, vs, subject, thick=12, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
    w.part = "great stones"
    for q in range(21):
        a = math.tau * q / 21; r = 880 + 16 * math.sin(3 * q); s, g_ = r * math.cos(a), r * math.sin(a); h = 44 + 12 * math.sin(2.3 * q); p = P(s, land(s, g_) + h * 0.7, g_)
        if ok(p) and clear(p, 200):
            o = P(math.cos(a), 0, math.sin(a)); solid(p, (np.cross(U, o), U, o), (84, h + 14, 62), 46, (42, 26, 42), second, "great stones")
    for q, a in enumerate((0.45, 2.55, 3.75, 5.55)):            # budge up
        o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o); c = o * 930; pts = [c + sd * x + U * (land((c + sd * x) @ S, (c + sd * x) @ G) + 72) for x in np.linspace(-230, 230, 20)]
        run = [p for p in W.resample(pts, 36) if ok(p)]; w.part = "great seats"
        if len(run) > 4:
            T.stem(w, run, lambda t: 58, 11, 36, leaf_, thick=4, furrow=0.15)
            for e, d in ((run[0], run[0] - run[1]), (run[-1], run[-1] - run[-2])):
                d = W.unit(d); u, v = W.tangent_pair(d)
                for r, m in ((12, 3), (36, 8)):
                    for i in range(m):
                        h = u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m); w.plate(e + h * r + d * 26, d, np.cross(d, h), (20, 12, math.tau * r / m * 0.85), second)
    for q in range(7):                                          # and seven of these
        a = 0.15 + math.tau * q / 7 + 0.1 * math.sin(2 * q); o = P(math.cos(a), 0, math.sin(a))
        if o @ G > 0.93:
            a += 0.4; o = P(math.cos(a), 0, math.sin(a))
        e = o * (640 + 20 * math.sin(q)) + U * (120 + 130 * math.sin(1.9 * q)); b = o * 965 + U * (-250 + 60 * math.sin(q)); d = W.unit(e - b)
        w.part = "great sticks"; w.rod(W.resample([b, (e + b) / 2 - U * 16, e], 34), 17, 17, 32, leaf_)
        u, v = W.tangent_pair(d); c = e + d * 26; w.part = "great marshmallows"
        for m in range(11):
            h = u * math.cos(math.tau * m / 11) + v * math.sin(math.tau * m / 11)
            for z in (-1, 1):
                w.plate(c + h * 52 + d * z * 26, h, d, (27, 34, 46), subject if q == 2 else second)
        for z in (-1, 1):
            for m in range(7):
                h = u * math.cos(math.tau * m / 7) + v * math.sin(math.tau * m / 7); w.plate(c + h * 25 + d * z * 58, d, h, (21, 24, 40), subject if q == 2 else second)
    w.part = "sparks"                                           # up with the sparks
    for i in range(110):
        t = (i * 0.7549) % 1; a = i * W.GOLDEN; y = 560 + 470 * t; r = 60 + 240 * ((i * 0.5698) % 1) + 90 * t; p = P(r * math.cos(a) - 130 * t, y, r * math.sin(a))
        if ok(p) and np.linalg.norm(p) < 1085:
            w.plate(p, T.round_about(U, i), W.unit(U + 0.5 * T.round_about(U, 2 * i)), (11, 11, 30 - 10 * t), subject)
    for i in range(13):                                         # and the dark coming right up to the edge
        a, r = i * W.GOLDEN + 0.7, 985; s, g_ = r * math.cos(a), r * math.sin(a); run = [P(s, y, g_) for y in np.arange(land(s, g_) + 24, math.sqrt(1085 ** 2 - r * r), 40)]
        if len(run) > 5 and all(clear(p, 330) for p in run):
            w.part = "trees"; T.stem(w, run, lambda t: 30, 7, 38, leaf_, thick=5)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great marshmallows", "great sticks", "great stones", "great flames")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 200, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 360, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(250, -330, 1025).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Wagontrain", "membrane": "Goldenallover", "cytoplasm": ("Cinders", "layers"), "sky": "Ladderup"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Moth", "Charge"), ("Flittermouse", "Space"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Midge", "Time"))]
HIVES = []
