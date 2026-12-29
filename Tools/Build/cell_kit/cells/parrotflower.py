"""One parrot flower, a cockatoo hanging by its back from a thread, with the core in its breast.

Nobody believed the drawing.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "parrotflower"
SEED = 3163
NAME = "Nobody Believed the Drawing"
DESCRIPTION = "It grows in one valley, in the hills on the way up from Burma, and it is a parrot. A man drew it in 1901, and sent the drawing to London, and London wrote back to say that it was very nice but would he please stop drawing parrots. It has a hooked beak. It has a crest, and folded wings, and a tail that goes to a curl, and it hangs in the air by a thread in the middle of its back, and turns, and there is a row of them, in the rain, going round and looking at you. It is a sort of busy Lizzie. It cannot talk. It has been waiting a hundred and twenty years for somebody to ask it whether it can. Fly in under the wing, round the core, up the neck, and out over the beak. Go on. Ask."
ORIGIN = {
    "maker": "one valley, a great deal of rain, and a man that nobody believed",
    "today": "a flora is held up from below",
    "needs": "a flora that hangs by a thread from its back and swings round to look when something goes by",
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


def parrot(w, c, k, fwd, up, coat, gold, big=True):
    """A round breast, a neck, a head with a hooked beak and a crest, two folded wings and a curled tail."""
    s = np.cross(fwd, up)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda l, u, o=0: c + (fwd * l + up * u + s * o) * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    part = w.part
    w.part = part + " breast"
    ax = W.unit(fwd * 0.42 + up * 0.91)
    x = W.unit(fwd - ax * (fwd @ ax)); y = np.cross(ax, x)
    na, nv = (44, 26) if big else (8, 5)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.02, 0.98, nv + 1)
    def f(a, v):
        r = 575 * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.62
        return c + ((x * math.cos(a) * (1.06 if math.cos(a) > 0 else 0.96) + y * math.sin(a)) * r + ax * (-640 + 1230 * v)) * k
    window = lambda a, v: abs(abs((a + math.pi) % math.tau - math.pi) - 1.55) < 0.72 * math.sin(math.pi * min(1, max(0, (v - 0.14) / 0.72))) ** 0.6 and 0.16 < v < 0.84
    T.sheet(w, f, A, V, (lambda i, j: gold if (i * 3 + 5 * j) % 17 == 0 else coat) if big else coat, thick=15 if big else 11,
            skip=lambda i, j: (big and window(mid(A, i), mid(V, j))) or not ok(f(mid(A, i), mid(V, j))))
    w.part = part + " head"
    h0 = at(215, 560)
    hx = W.unit(fwd * 0.72 + up * 0.69)
    T.turned(w, h0, hx, lambda v: (285 * k * math.sin(math.pi * (0.12 + 0.76 * v)) ** 0.6, 430 * k * v), 18 if big else 6, 11 if big else 3, coat, thick=13 if big else 11)
    w.part = part + " beak"                                     # the hook
    if big:
        for z, pts in ((1, ((560, 800), (730, 770), (840, 650), (830, 500), (770, 400))), (0, ((520, 610), (620, 560), (680, 500)))):
            run = [p for p in W.resample([at(*q) for q in pts], 30) if ok(p)]
            if len(run) > 2:
                T.stem(w, run, (lambda t: 176 - 150 * t) if z else (lambda t: 78 - 44 * t), 12 if z else 8, 29, gold, thick=13)
        w.part = part + " eye"
        for m in (-1, 1):
            e = at(400, 700, 318 * m)
            for i in range(7):
                o = fwd * math.cos(i * math.tau / 7) + up * math.sin(i * math.tau / 7)
                if ok(e + o * 58):
                    w.plate(e + o * 58, s, o, (44, 14, 46), gold)
        w.part = part + " crest"
        for i in range(6):
            b = at(330 - 82 * i, 1010 - 40 * i, 0)
            o = W.unit(-fwd * (0.30 + 0.16 * i) + up * (1.0 - 0.10 * i))
            L = min(190, max(0, 1098 - np.linalg.norm(b)) * 1.1)
            if ok(b) and L > 70 and np.linalg.norm(b + o * L) < 1100:
                T.leaf(w, b, o, s, L, 44, gold, fold=0.1, thick=12)
    else:
        w.plate(at(740, 730), up, W.unit(fwd - 0.5 * up), (110 * k, 90 * k, 260 * k), gold)
        w.plate(at(340, 1010), s, W.unit(up - 0.4 * fwd), (70 * k, 12, 330 * k), gold)
    w.part = part + " wings"                                    # folded, long, crossed behind
    for z in (-1, 1):
        us, vs = np.linspace(-1, 1, 8 if big else 3), np.linspace(0, 1, 20 if big else 4)
        def g(v, t, z=z):
            l, u = 170 - 960 * t, 470 - 760 * t
            wd = 190 * math.sin(math.pi * (0.14 + 0.82 * t)) ** 0.7
            return at(l - 0.55 * wd * v, u + 0.80 * wd * v, z * (610 - 60 * v * v - 380 * t ** 2.2))
        T.sheet(w, g, us, vs, (lambda i, j: gold if i % 3 == 2 else coat) if big else coat, thick=13 if big else 11, skip=lambda i, j, g=g: not ok(g(mid(us, i), mid(vs, j))))
    w.part = part + " tail"                                     # one long spur, curled up at the end
    run = [at(-60 - 330 * math.sin(1.5 * t) - 40 * t, -600 - 330 * t + 330 * max(0, t - 0.6) ** 1.2) for t in np.linspace(0, 1.25, 24)]
    run = [p for p in W.resample(run, 32 if big else 200 * k) if ok(p)]
    if len(run) > 2:
        if big:
            T.stem(w, run, lambda t: 96 - 76 * t, 10, 31, gold, thick=13)
        else:
            w.rod(run, 14, 13, 190 * k, gold)
    w.part = part


def build(w):
    leaf_, gold, coat = W.TEAMS
    fwd = W.unit(S * 0.95 + G * 0.30)
    w.part = "great"
    parrot(w, U * 0, 1.0, fwd, U, coat, gold)
    first(w, "great beak", "great eye")
    w.part = "thread"                                           # by the middle of the back, and the leaf it comes from
    run = [p for p in W.resample([U * 640 - fwd * 260, U * 800 - fwd * 400, U * 930 - fwd * 480], 32) if 460 < np.linalg.norm(p) < 1100]
    T.stem(w, run, lambda t: 20, 6, 31, leaf_, thick=11)
    for i in range(5):
        o = W.unit(T.round_about(U, math.tau * i / 5) + 0.05 * U)
        b = U * 930 - fwd * 480
        L = 300
        if np.linalg.norm(b + o * L) < 1100:
            T.leaf(w, b, o, U, L, 100, leaf_, fold=0.2, thick=12)
    w.part = "others"                                           # in the rain, going round
    for q, (s, u, g, k) in enumerate(((-760, 420, 340, 0.17), (-860, 60, 60, 0.19), (-420, 700, -430, 0.21), (450, 640, -520, 0.21), (-620, 60, -700, 0.22), (640, 40, -690, 0.22), (-560, -420, 620, 0.13), (600, -430, 590, 0.13))):
        c = P(s, u, g)
        if not clear(c, 320) or not 680 < np.linalg.norm(c) < 940:
            continue
        f2 = W.unit(T.round_about(U, 0.4 + 1.1 * q) + 0.6 * fwd)
        f2 = W.unit(f2 - U * (f2 @ U))
        parrot(w, c, k, f2, U, coat, gold, big=False)
        top = c * (1080 / np.linalg.norm(c)) * 0.4 + 0.6 * (c + U * 420)
        run = [p for p in W.resample([c + U * 560 * k - f2 * 300 * k, top], 58) if 500 < np.linalg.norm(p) < 1105]
        if len(run) > 1:
            w.rod(run, 13, 12, 56, leaf_)
    w.part = "rain"
    for i in range(60):
        a, r = i * W.GOLDEN, 520 + 480 * ((i * 0.7549) % 1)
        p = P(r * math.cos(a), -300 + 900 * ((i * 0.377) % 1), r * math.sin(a))
        if 520 < np.linalg.norm(p) < 1080 and clear(p, 230):
            w.plate(p, T.round_about(U, i), W.unit(U + 0.12 * S), (12, 11, 66), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, gold, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 110, 1112).tolist(), "target": P(20, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 130, 660).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-560, 800, 560).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-240, -420, 1010).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flutter", "membrane": "Blossom", "cytoplasm": ("Butterfly", "streams"), "sky": "Settled"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Wisp", "Space"), ("Ant", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"))]
HIVES = []
