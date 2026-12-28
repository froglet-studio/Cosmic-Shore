"""One pelican flower as wide as a barn door, a heart covered in purple veins with a dark throat in the middle and a long tail, and the core in the throat.

Children wear it as a hat.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "pelicanflower"
SEED = 3461
NAME = "Children Wear It as a Hat"
DESCRIPTION = "There is a flower in the West Indies that is so big that children put it on their heads. It is on a vine, up a tree, and before it opens it looks like a pelican asleep, it has a beak and a neck, and everything. And then it opens, and it is about the size of a dustbin lid. It is all over veins, purple, like something in a jar at the medical school. It has got a hole in the middle, and it has a tail a yard long that hangs down for no reason. And it smells. On the first day. My word. And a fly comes along and thinks, that is what I like, and goes in the hole, and it cannot get out. It is dark, it is full of hairs. And it has to stay the night. And in the morning the hairs lie down, and there is a small window, and the fly goes home covered in pollen, and by lunchtime it is in another one. You cannot tell a fly. Fly in at the throat, round the light, down the pipe at the back, and out by the tail."
ORIGIN = {
    "maker": "a vine up a wet tree, a sleeping pelican, and a fly that does not learn",
    "today": "a flora lets its visitors go when they like",
    "needs": "a flora that keeps its visitors in overnight and lets them out in the morning",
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
    def edge(a):                                                # how far out the flower goes, a from the top; a heart, with its point down
        c = math.cos(a)
        return 930 * (1 - 0.32 * max(0, c) ** 10 + 0.12 * abs(math.sin(a)) ** 1.5 * (1 if c > -0.2 else 0.4) - 0.10 * max(0, -c) * (1 + c) * 4 + 0.10 * max(0, -c) ** 8)
    def f(a, v, m=0.0):
        r = 455 + (edge(a) - 455) * v
        d = S * math.sin(a) + U * math.cos(a)
        return d * r + G * (130 - 150 * v ** 1.5 + 40 * v * math.sin(6 * a) + m)
    na, nv = 96, 15
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    seat = lambda p: 452 < np.linalg.norm(p) < 1104 and clear(p, 180)
    def vein(i, j):                                             # main roads, side roads, lanes
        if i % 12 == 0 or (j > 4 and i % 6 == 0) or (j > 9 and i % 3 == 0):
            return True
        return j in (4, 9) or (j == 12 and (i // 3) % 2 == 0) or (j == 6 and (i // 6) % 2 == 0)
    w.part = "great face"
    T.sheet(w, f, A, V, lambda i, j: second if vein(i, j) else subject, thick=13, skip=lambda i, j: not seat(f(mid(A, i), mid(V, j))))
    w.part = "great throat"                                     # the hole, and the hairs, all pointing in
    for r_, g_, wd in ((456, 170, 46),):
        run = [(S * math.sin(a) + U * math.cos(a)) * r_ + G * g_ for a in np.linspace(0, math.tau, 80)]
        w.rod([p for p in run if 440 < np.linalg.norm(p)], wd, 34, 34, second, normal=G)
    w.part = "great hairs"
    for k in range(66):
        a = math.tau * k / 66
        d = S * math.sin(a) + U * math.cos(a)
        p = d * (505 + 26 * (k % 3)) + G * 196
        w.plate(p, W.unit(np.cross(d, G)), W.unit(d * 0.35 + G), (13, 13, 92 + 22 * (k % 3)), leaf_)
    w.part = "great pipe"                                       # the way down, for anybody staying the night
    run = [G * (-40 - 1000 * math.sin(math.pi / 2 * min(1, 1.25 * t)) * 0.86) + U * (-20 - 640 * max(0, t - 0.32) ** 1.2 * 1.5) for t in np.linspace(0, 1, 40)]
    run = [p for p in W.resample(run, 44) if p @ G < -70]
    T.stem(w, run, lambda t: 560 - 330 * t ** 0.7, 26, 44, lambda k, i: second if i % 5 == 0 else subject, thick=13, skip=lambda t, a, k, i: (i % 5 in (2, 3) and k % 6 in (2, 3, 4)))
    w.part = "great tail"                                       # a yard of it, for no reason
    us, vs = np.linspace(-1, 1, 4), np.linspace(0, 1, 26)
    g = lambda u, v: P(120 * math.sin(4.2 * v) + u * (74 - 50 * v), -870 - 40 * math.sin(math.pi * v), -190 + 780 * v)
    T.sheet(w, g, us, vs, subject, thick=13, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))) or not clear(g(mid(us, i), mid(vs, j)), 260))
    w.part = "great vine"
    for q, z in enumerate((-1, 1)):
        run = [P(z * (240 + 760 * math.sin(1.4 * t)), 900 - 1300 * t + 60 * math.sin(6 * t + q), -480 - 260 * math.cos(2 * t)) for t in np.linspace(0, 1, 40)]
        run = [p * min(1, 1060 / np.linalg.norm(p)) for p in run]
        run = [p for p in W.resample(run, 40) if ok(p) and np.linalg.norm(p) > 700]
        T.stem(w, run, lambda t: 34, 8, 40, leaf_, thick=11)
        w.part = "great leaves"                                 # hearts, like the flower, but with some sense
        for k in range(4, len(run) - 2, 6):
            o = W.unit(run[k] - U * (run[k] @ U)); h = W.unit(S * z * 0.55 - U * 0.8 + G * 0.35 * math.sin(k))
            nn = W.unit(o * 0.4 + G * 0.8 - h * ((o * 0.4 + G * 0.8) @ h)); sd = np.cross(nn, h)
            u5, v5 = np.linspace(-1, 1, 7), np.linspace(0, 1, 9)
            l_ = lambda u, v: run[k] + h * (44 + 250 * v - 60 * abs(u) * (1 - v)) + sd * u * 142 * math.cos(math.pi / 2 * v ** 1.4) + nn * (26 * abs(u) + 30)
            T.sheet(w, l_, u5, v5, leaf_, thick=11, skip=lambda i, j: not ok(l_(mid(u5, i), mid(v5, j))) or not clear(l_(mid(u5, i), mid(v5, j)), 300))
        w.part = "great vine"
    for q, (s, v_, g_) in enumerate(((-760, -420, 480), (800, -380, 440))):
        c = P(s, v_, g_)                                        # two that are still asleep, with their beaks on their chests
        if not clear(c, 380):
            continue
        z = 1 if s < 0 else -1
        w.part = "pelicans"
        run = [c + P(z * 230 * math.sin(2.7 * t), 300 - 520 * t + 190 * max(0, t - 0.62) * 2.2, 60 * t) for t in np.linspace(0, 1, 30)]
        T.stem(w, [p for p in W.resample(run, 36) if ok(p)], lambda t: 30 + 88 * math.sin(math.pi * min(1, 0.05 + 1.15 * t)) ** 2, 10, 36, lambda k, i: second if i % 3 == 0 else subject, thick=11)
    w.part = "flies"                                            # you cannot tell a fly
    for i in range(26):
        d = W.fibonacci(26)[i]
        p = d * (640 + 330 * ((i * 0.7549) % 1))
        if ok(p) and clear(p, 260) and (p @ G > 150):
            e = T.round_about(d, 1.9 * i)
            w.plate(p, d, e, (26, 24, 52), leaf_)
            for z in (-1, 1):
                w.plate(p + np.cross(d, e) * z * 36 + d * 16, W.unit(d + np.cross(d, e) * z * -0.3), W.unit(np.cross(d, e) * z - e * 0.6), (22, 8, 46), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great throat", "great hairs", "great tail")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 40, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(880, 230, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 820, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -430, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Saucers", "membrane": "Butterflies", "cytoplasm": ("Lovestruck", "streams"), "sky": "Countingonit"}
FLORA = [
    {"species": "Orchid", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Monstera", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Space"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("TreeFrog", "Charge"), ("Wisp", "Mass"), ("Hummingbird", "Space"))]
HIVES = []
