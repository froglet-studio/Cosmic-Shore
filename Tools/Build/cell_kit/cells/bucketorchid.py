"""One bucket orchid, a pail hung under a pair of wings with a tap dripping into it, and three bees, one in the water, one on the rim, and one squeezing out of the little door at the back.

There is only one way out, and it is a tight one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bucketorchid"
SEED = 3529
NAME = "Everybody Falls In"
DESCRIPTION = "It is a flower, and it has got a bucket. It has a tap over the bucket, two taps, and they drip, and it fills up to about there. And round the edge it is very slippery, and it smells wonderful. And the bees come, only the gentlemen, because they want the smell. It is for putting on. It is so that the ladies will like them. And they are all round the rim, getting it on their back legs, and somebody pushes. And somebody goes in. And he swims about, in his good scent, and there is one step. Just the one, somebody has thought of that. And he gets up on it, and there is a little tunnel, and he squeezes, and it holds on to him. For ten minutes. And it glues two yellow bags on his back. And then it lets him out. And he sits there and dries off. And then he goes to another one, and falls in. Fly in over the rim, round the light, and out by the little door. Breathe in."
ORIGIN = {
    "maker": "a hot wet forest, a tap that drips, and a crowd round a narrow rim",
    "today": "a flora asks to be visited",
    "needs": "a flora that pushes you in and has thought about how you get out",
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
    rim = lambda a: 110 - 260 * math.sin(a) * (0.7 + 0.3 * math.sin(a))      # low at the front, for coming in
    def f(a, v):
        y = -640 + (rim(a) + 640) * v
        r = 640 * math.sqrt(max(0.02, 1 - min(1, abs(y + 0) / 690) ** 2.3)) * (0.94 + 0.10 * v) + 110 * max(0, v - 0.86) / 0.14
        return P(r * math.cos(a), y, r * math.sin(a))
    A, V = np.linspace(0, math.tau, 53), np.linspace(0, 1, 15)
    door = lambda a, v: abs((a - math.pi * 0.98 + math.pi) % math.tau - math.pi) < 0.20 and 0.42 < v < 0.76
    w.part = "great bucket"
    T.sheet(w, f, A, V, lambda i, j: second if j == 13 else subject, thick=13, skip=lambda i, j: door(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great spots"                                      # it is freckled, inside
    for k in range(120):
        a, v = k * W.GOLDEN, 0.30 + 0.58 * ((k * 0.7549) % 1)
        p = f(a, v); q = P(p[0], 0, p[2]); p = p - W.unit(q) * 44
        if ok(p) and not door(a, v):
            w.plate(p, W.unit(q), U, (28, 12, 34), second)
    w.part = "great water"                                      # up to about there
    for ring, r in enumerate((474, 532)):
        n = int(math.tau * r / 66)
        for i in range(n):
            a = math.tau * (i + 0.5 * ring) / n
            p = P(r * math.cos(a), -214 + 8 * math.sin(5 * a + ring), r * math.sin(a))
            if ok(p) and not door(a, 0.6) and p[1] < rim(a) - 50:
                w.plate(p, W.unit(U + 0.10 * T.round_about(U, 3 * a)), P(-math.sin(a), 0, math.cos(a)), (48, 14, 56), leaf_)
    w.part = "great tap"
    top = P(0, 800, -420)
    neck = [top + P(0, -330 * t + 40 * math.sin(3 * t), 60 * t) for t in np.linspace(0, 1, 10)]
    T.stem(w, [p for p in W.resample(neck, 38) if ok(p)], lambda t: 104 - 26 * t, 11, 38, second, thick=13)
    for z in (-1, 1):
        run = [P(z * (40 + 150 * math.sin(math.pi * t / 2)), 540 - 40 * t, -340 + 420 * t) for t in np.linspace(0, 1, 9)]
        T.stem(w, [p for p in W.resample(run, 36) if ok(p)], lambda t: 40 - 10 * t, 7, 36, second, thick=11)
        for m, (y, s) in enumerate(((455, 26), (0, 0))):        # drip
            if s:
                w.plate(P(z * 190, y, 86), U, S, (s, 34, s), leaf_)
    for z in (-1, 1):                                           # and wings, for the look of it
        w.part = "great wings"
        us, vs = np.linspace(0, 1, 17), np.linspace(0, 1, 13)
        def g(u, v):
            root = P(z * 90, 500, -430)
            out = P(z * (830 * u ** 0.9), 330 * math.sin(math.pi * 0.8 * u) - 120 * u * u, 90 * math.sin(math.pi * u))
            down = P(z * 70 * v, -(210 + 480 * math.sin(math.pi * (0.12 + 0.80 * u)) + 50 * math.sin(9 * u)) * v, -140 * math.sin(math.pi * v))
            return root + out + down
        T.sheet(w, g, us, vs, lambda i, j: second if i % 4 == 0 else subject, thick=12, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
    def bee(c, d, up, L, tag, bags=False):
        """A gentleman, freshly scented."""
        up = W.unit(up - d * (up @ d)); sd = np.cross(up, d)
        w.part = tag
        run = [c + d * L * (t - 0.5) for t in np.linspace(0, 1, 12)]
        T.stem(w, run, lambda t: L * 0.24 * (0.5 + 0.5 * abs(math.sin(math.pi * (1.42 * t + 0.10)))), 10, L / 10, lambda k, i: second if (k // 2) % 2 else leaf_, thick=11)
        w.part = tag + " bits"
        for e in W.fibonacci(16):
            w.plate(c + d * L * 0.60 + P(*e) * L * 0.13, P(*e), T.round_about(P(*e), 1), (L * 0.10, 12, L * 0.10), leaf_)
        for z in (-1, 1):
            w.plate(c + d * L * 0.66 + sd * z * L * 0.13 + up * L * 0.05, W.unit(sd * z + d), up, (L * 0.09, 14, L * 0.13), subject)
            for fore in (0, 1):
                h = W.unit(sd * z * (0.9 if fore else 0.6) - d * (0.35 if fore else 0.85) + up * 0.55)
                w.plate(c + d * L * (0.12 - 0.06 * fore) + up * L * 0.24 + h * L * (0.30 + 0.06 * fore), W.unit(np.cross(h, d)), h, (L * 0.17, 10, L * (0.46 + 0.12 * fore)), second)
            for m in range(3):
                h = W.unit(sd * z - up * 0.7 + d * (0.5 - 0.5 * m))
                w.plate(c + d * L * (0.18 - 0.13 * m) + h * L * 0.30, d, h, (12, 12, L * 0.24), leaf_)
        if bags:
            for z in (-1, 1):
                w.plate(c + up * L * 0.34 + sd * z * L * 0.08 + d * L * 0.02, up, d, (L * 0.12, L * 0.10, L * 0.18), second)
    a = math.pi * 0.98
    bee(P(-770, -170, 60), W.unit(P(-0.95, 0.10, 0.28)), U, 310, "bee out", True)
    bee(P(300, -95, 520), W.unit(P(-0.55, 0.45, -0.70)), U, 290, "bee in")
    bee(P(690, 130, 200), W.unit(P(-0.45, -0.20, 0.87)), W.unit(P(0.35, 0.9, 0.1)), 300, "bee rim")
    w.part = "great stalk"
    run = [top + P(-40 * t, 200 * t, -230 * t) for t in np.linspace(0, 1, 7)]
    T.stem(w, [p for p in W.resample(run, 38) if ok(p)], lambda t: 66, 9, 38, leaf_, thick=12)
    w.part = "leaves"
    for q in range(30):
        a = -math.pi / 2 + 2.3 * ((q * 0.618) % 1 - 0.5) * 1.6; r = 860 + 120 * ((q * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        b0 = P(s, land(s, g_) + 40, g_); h = W.unit(U * 1.2 + T.round_about(U, 2.1 * q) * 0.8)
        if ok(b0 + h * 330) and clear(b0 + h * 200, 280):
            T.leaf(w, b0, h, W.unit(-b0 + U * 60), 350, 70, leaf_, fold=0.25, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "bee out bits", "bee in bits", "bee rim bits", "bee out", "bee in", "bee rim", "great tap")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-820, 300, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-160, 110, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -240, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Honeybear", "membrane": "Rainforest", "cytoplasm": ("Orchard", "streams"), "sky": "Overgrown"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.4},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Bee", "Time"), ("Hummingbird", "Space"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Wisp", "Mass"))]
HIVES = []
