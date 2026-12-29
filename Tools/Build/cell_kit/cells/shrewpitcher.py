"""One pitcher plant the shape of a lavatory, with a tree shrew sitting on it, licking the lid, and the core in the bowl.

The plant has thought about this very carefully.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "shrewpitcher"
SEED = 3541
NAME = "Do Not Mind Me"
DESCRIPTION = "There is a jug, on a mountain in Borneo, and it is a plant, and most of them eat flies. But this one is up where there are not many flies. And it has a lid, and there is honey on the lid. And a tree shrew comes, which is a small person with a long nose, and it wants the honey. And the only way to reach it is to get up on the rim, one foot each side, and lean. And it is just the right size. It is exactly the right size. And while it is up there it does what one does. And the jug says thank you very much, because that was what it was after, that is all it eats. So it is a lavatory, with a snack. They have both been perfectly happy about it for a million years. And then somebody came with a camera. I looked at the picture, and he looked at me. Fly in at the front, round the light, up behind the seat, and out under the lid. You did not see anybody."
ORIGIN = {
    "maker": "a cold wet mountain with no flies, and somebody with a sweet tooth",
    "today": "a flora eats what falls in",
    "needs": "a flora that has worked out who is coming and built the seat to fit",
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
    prof = lambda v: 640 * math.sin(math.pi * (0.10 + 0.62 * v)) ** 0.7
    yy = lambda v: -720 + 1130 * v
    f = lambda a, v: P(prof(v) * math.cos(a), yy(v), prof(v) * math.sin(a) + 40 * v)
    gap = lambda a, v: abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.74 and 0.28 < v < 0.90
    A, V = np.linspace(0, math.tau, 49), np.linspace(0, 1, 22)
    w.part = "great bowl"
    T.sheet(w, f, A, V, second, thick=6, skip=lambda i, j: gap(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))) or not clear(f(mid(A, i), mid(V, j)), 220))
    w.part = "great wings"                                      # two frills up the front, like all of them have
    for z in (-1, 1):
        for v in np.linspace(0.05, 0.92, 21):
            a = math.pi / 2 + z * 0.80; o = P(math.cos(a), 0, math.sin(a)); p = f(a, v) + o * 40
            if ok(p):
                w.plate(p, W.unit(np.cross(o, U)), W.unit(o + 0.3 * U), (44, 13, 62), leaf_)
    w.part = "great rim"                                        # and a seat
    R_ = prof(1.0)
    n = 54
    for i in range(n):
        a = math.tau * i / n; o = P(math.cos(a), 0, math.sin(a)); t_ = P(-math.sin(a), 0, math.cos(a))
        c = P((R_ - 6) * math.cos(a), 432, (R_ - 6) * math.sin(a) + 40)
        for q in range(6):
            b = -0.5 + 3.8 * q / 5
            h = o * math.cos(b) + U * math.sin(b)
            p = c + h * 58
            if ok(p):
                w.plate(p, h, t_, (44, 13, 52), leaf_ if i % 3 else second)
    w.part = "great lid"                                        # there is honey on it
    us, vs = np.linspace(-1, 1, 12), np.linspace(0, 1, 10)
    def lid(u, v):
        wd = 400 * math.sin(math.pi * (0.13 + 0.80 * v)) ** 0.7
        return P(u * wd, 470 + 560 * v - 40 * u * u, -520 + 190 * v * v + 70 * u * u)
    T.sheet(w, lid, us, vs, second, thick=7, skip=lambda i, j: not ok(lid(mid(us, i), mid(vs, j))))
    w.part = "great honey"
    for k in range(34):
        u, v = -0.8 + 1.6 * ((k * 0.7549) % 1), 0.12 + 0.80 * ((k * 0.5698) % 1)
        p = lid(u, v) + G * 36
        if ok(p):
            w.plate(p, G, U, (24, 24, 30), leaf_)
    # and somebody sitting on it, one foot each side
    seat = P(0, 520, -230)
    w.part = "great shrew"
    spine = [seat + P(0, 330 * t, 40 * math.sin(math.pi * t) + 120 * t * t) for t in np.linspace(0, 1, 14)]
    T.stem(w, W.resample(spine, 34), lambda t: 128 * (1 - 0.42 * t) * (0.72 + 0.28 * math.sin(math.pi * min(1, 0.25 + t))), 13, 34, subject, thick=12)
    hd = seat + P(0, 400, 170); look = W.unit(P(0.18, -0.16, 1.0)); sd = W.unit(np.cross(U, look)); up_ = np.cross(look, sd)
    w.part = "great shrew head"                                 # he looked at me
    T.turned(w, hd - look * 90, look, lambda v: (100 * (1 - v) ** 0.62 * (0.75 + 0.9 * v) + 14, 330 * v), 12, 9, subject, thick=12)
    w.part = "great shrew face"
    for z in (-1, 1):
        w.plate(hd + sd * z * 92 + up_ * 34 + look * 46, W.unit(sd * z + 0.3 * up_ + 0.35 * look), look, (40, 26, 44), leaf_)
        for q in range(5):                                      # ears, which are quite like ours
            b = math.pi * (0.08 + 0.21 * q)
            h = sd * z * math.sin(b) + up_ * math.cos(b)
            w.plate(hd + sd * z * 112 + up_ * 66 - look * 34 + h * 34, W.unit(look), h, (30, 14, 44), second)
    w.plate(hd + look * 252, look, sd, (34, 22, 30), leaf_)
    for z in (-1, 1):
        w.part = "great shrew legs"
        leg = [seat + P(z * 70, 30, 60), seat + P(z * 230, 60, 150), seat + P(z * 330, -10, 190)]
        T.stem(w, W.resample([x + (y - x) * t for x, y in zip(leg, leg[1:]) for t in (0, 0.5, 1)], 32), lambda t: 50 - 20 * t, 8, 32, subject, thick=11)
        for m in range(3):
            w.plate(leg[-1] + P(z * (26 + 4 * m), -4, 30 * (m - 1) + 20), U, W.unit(P(z, -0.3, 0.3 * (m - 1))), (20, 18, 66), second)
        arm = [seat + P(z * 88, 250, 110), seat + P(z * 170, 170, 230), seat + P(z * 80, 130, 300)]
        T.stem(w, W.resample([x + (y - x) * t for x, y in zip(arm, arm[1:]) for t in (0, 0.5, 1)], 30), lambda t: 34 - 12 * t, 7, 30, subject, thick=10)
        for m in range(3):
            w.plate(arm[-1] + P(-z * (10 + 12 * m), -8 * m, 34), U, G, (13, 13, 42), second)
    w.part = "great shrew tail"
    run = [seat + P(-60 - 420 * t, 40 + 190 * math.sin(math.pi * 0.9 * t) - 330 * t ** 2.2, -120 - 60 * t) for t in np.linspace(0, 1, 24)]
    run = [p for p in W.resample(run, 34) if ok(p)]
    T.stem(w, run, lambda t: 34 + 52 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)), 9, 34, lambda k, i: subject if k % 3 else second, thick=11)
    w.part = "tendril"
    run = [P(-250 * math.sin(2.5 * t) - 380 * t, -800 + 60 * math.sin(4 * t) + 720 * t ** 2, -260 - 560 * math.sin(1.7 * t)) for t in np.linspace(0, 1, 34)]
    run = [p for p in W.resample(run, 40) if ok(p)]
    T.stem(w, run, lambda t: 40 - 14 * t, 8, 40, leaf_, thick=12)
    w.part = "leaves"
    for q in range(26):
        a = q * W.GOLDEN; r = 560 + 400 * ((q * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        b0 = P(s, land(s, g_) + 40, g_); h = W.unit(P(math.cos(a), 0.7 + 0.5 * math.sin(3 * q), math.sin(a)))
        if ok(b0) and ok(b0 + h * 300) and clear(b0 + h * 200, 290):
            T.leaf(w, b0, h, W.unit(U - h * 0.3), 320, 76, leaf_, fold=0.2, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great shrew face", "great shrew head", "great shrew legs", "great shrew tail", "great shrew", "great honey")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-560, 500, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(90, 170, 1090).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(280, -330, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hamsterwheel", "membrane": "Palmhouse", "cytoplasm": ("Rain", "even"), "sky": "Murk"}
FLORA = [
    {"species": "MossBeard", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Midge", "Space"), ("Beetle", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Rootvole", "Mass"))]
HIVES = []
