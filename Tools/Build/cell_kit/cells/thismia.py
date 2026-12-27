"""One fairy lantern, a glass jar on the forest floor with three arms that meet over the top, and the core alight inside.

Nobody has seen this one twice.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "thismia"
SEED = 3323
NAME = "Not Seen Since Chicago"
DESCRIPTION = "There was a student in Chicago, in 1912, who was looking for moss. And on a bit of wet ground by a railway there was a tiny glass lantern, about as big as a pea, with a light green top and three little arms that came up and held hands. She had never seen anything like it. Nobody had. She found some more that week. She drew it, and wrote it up, and got her degree. And the next year it was not there. And it has not been there since. They have built something on it. People go out every summer, forty of them in a line, on their hands and knees, with a flask, and they find a great deal of moss. It does not need the sun, you see. It lives underneath and only comes up when it feels like it. Fly in between the arms, down the throat, round the light, and out through the glass. And do not tell anybody where you saw it. They would only bring sandwiches."
ORIGIN = {
    "maker": "a wet prairie, a friendly fungus, and one good week in July",
    "today": "a flora makes its living from the light, and stands where the light is",
    "needs": "a flora that lives on what is under the ground and lights its own lamp",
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
    r_ = lambda v: 640 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.55 * (1 - 0.10 * v) + 10
    f = lambda a, v: P(r_(v) * math.cos(a), -720 + 1230 * v, r_(v) * math.sin(a))
    na, nv = 48, 24
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    front = lambda a: abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
    w.part = "great jar"                                        # glass, with twelve green lines down it, and every pane between them open or shut
    T.sheet(w, f, A, V, lambda i, j: second if i % 4 == 0 else subject, thick=11,
            skip=lambda i, j: (i % 4 != 0 and 4 < j < 18 and (i // 4 + j // 5) % 2 == 0) or (front(mid(A, i)) < 0.46 and 5 < j < 19) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great hoops"
    for v, wd in ((0.23, 36), (0.75, 36)):
        run = [f(a, v) * 1.05 for a in np.linspace(math.pi / 2 + (0.5 if v > 0 else 0), math.pi / 2 + math.tau - 0.5, 80)]
        run = [p for p in W.resample(run, 46) if ok(p)]
        w.rod(run, wd, 20, 44, leaf_, normal=U)
    w.part = "great collar"                                     # the rim, a ring lying flat with a hole in it
    aa, vv = np.linspace(0, math.tau, 43), np.linspace(0, 1, 5)
    g = lambda a, v: P((440 + 300 * v) * math.cos(a), 540 + 70 * math.sin(math.pi * v) - 60 * v, (440 + 300 * v) * math.sin(a))
    T.sheet(w, g, aa, vv, lambda i, j: second if j in (0, 3) else leaf_, thick=13, skip=lambda i, j: not ok(g(mid(aa, i), mid(vv, j))))
    w.part = "great arms"                                       # three, up and over, holding hands
    for q in range(3):
        a0 = math.pi / 2 + math.tau * (q + 0.5) / 3
        o = P(math.cos(a0), 0, math.sin(a0)); sd = np.cross(U, o)
        us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, 17)
        h = lambda u, v, o=o, sd=sd: o * (660 * math.cos(math.pi / 2 * v) ** 0.8 + 40) + U * (560 + 420 * math.sin(math.pi / 2 * v)) + sd * u * (120 - 40 * math.sin(math.pi * v) + 30 * v) + o * -26 * u * u
        T.sheet(w, h, us, vs, lambda i, j: second if i in (0, 4) else subject, thick=13, skip=lambda i, j, h=h: not ok(h(mid(us, i), mid(vs, j))))
        w.part = "great whips"                                  # and a long thread from each knuckle
        for z in (-1, 1):
            run = [h(z * 0.9, 0.42) + o * 40 * t + sd * z * (60 + 260 * t) + U * (150 * t - 420 * t * t) + o * 170 * t for t in np.linspace(0, 1, 12)]
            run = [p for p in W.resample(run, 42) if ok(p)]
            if len(run) > 2:
                w.rod(run, 18, 16, 40, second)
        w.part = "great arms"
    w.part = "great clasp"
    T.turned(w, P(0, 952, 0), U, lambda v: (126 * math.cos(math.pi / 2 * 0.95 * v), 90 * v), 13, 4, second, thick=13)
    w.part = "great root"
    for q in range(7):
        a = math.tau * q / 7 + 0.3
        run = [P((120 + 640 * t) * math.cos(a + 0.7 * t), -760 - 130 * math.sin(math.pi * t) - 40 * t, (120 + 640 * t) * math.sin(a + 0.7 * t)) for t in np.linspace(0, 1, 14)]
        run = [p for p in W.resample(run, 40) if ok(p) and p @ U > land(p @ S, p @ G) + 20]
        if len(run) > 2:
            w.rod(run, 34, 26, 38, subject)
    for q, (s, g_, k) in enumerate(((-780, 260, 0.24), (800, 240, 0.21), (-860, -180, 0.28), (850, -230, 0.3), (-560, -700, 0.31), (560, -720, 0.27), (0, -900, 0.33), (-380, 700, 0.14), (420, 690, 0.15))):
        lo = land(s, g_); c = P(s, lo + 760 * k + 30, g_)
        if not clear(c, 320) or np.linalg.norm(c) > 1010:
            continue
        w.part = "others"                                       # you never see one of anything
        T.turned(w, c - U * 700 * k, U, lambda v, k=k: (r_(v) * k, 1200 * k * v), 12, 7, subject, thick=11, skip=lambda i, j: i % 3 == 1 and 1 < j < 5)
        w.part = "others arms"
        for z in range(3):
            o = T.round_about(U, math.tau * z / 3 + q)
            run = [c + U * k * (520 + 430 * math.sin(math.pi / 2 * t)) + o * k * 560 * math.cos(math.pi / 2 * t) for t in np.linspace(0, 0.94, 7)]
            run = [p for p in run if ok(p)]
            if len(run) > 2:
                w.rod(W.resample(run, 34), 36, 14, 32, second, normal=o)
    w.part = "litter"                                           # and what it lives under
    for i in range(170):
        a, r = i * W.GOLDEN, 1000 * math.sqrt((i + 0.5) / 170)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 50 + 26 * ((i * 0.7549) % 1), g_)
        if np.linalg.norm(p) < 1106 and clear(p, 210):
            T.leaf(w, p, W.unit(T.round_about(U, 2.1 * i) + 0.18 * U), W.unit(U + 0.3 * T.round_about(U, i)), 130, 46, leaf_, fold=0.2, thick=10)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great arms", "great clasp", "great hoops")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 190, 1098).tolist(), "target": P(0, 240, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 160, 630).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-500, 860, 500).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -480, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Paperdragon", "cytoplasm": ("Glowflies", "clumps"), "sky": "Redwoods"}
FLORA = [
    {"species": "Clubmoss", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Wisp", "Space"), ("Tarsier", "Time"), ("Ant", "Space"), ("Cassida", "Time"), ("Wisp", "Mass"))]
HIVES = []
