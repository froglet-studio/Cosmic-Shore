"""One flower of the snake gourd at two in the morning, five white petals round the core that come to pieces at the edge into yards of curled lace, and moths.

By breakfast it is a wet rag. It does not do this for you.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "laceflower"
SEED = 2927
NAME = "Gone by Breakfast"
DESCRIPTION = "It starts at dusk. It shakes itself out, and it goes on shaking itself out, and there is yards of it, every thread with a curl on the end and every curl with a smaller curl, and by two in the morning it is the finest piece of lace for forty miles and there is nobody up. That is the point. It is for the moths. A moth cannot tell you what it thought of it, it just goes rather quiet and stays longer than it meant to. At six o'clock the sun comes over the wall and the whole thing goes like a wet handkerchief, and what is left behind turns, slowly, into a vegetable shaped like a snake. Fly in through the lace, it will not catch, round the core, and out before it is light."
ORIGIN = {
    "maker": "a warm wall, a moonless night, and a great deal of patience",
    "today": "a flora looks the same at any hour",
    "needs": "a flora that unfolds over minutes while no one is near and is gone at the first trail that lights it",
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


def curl(p, d, n, L, turn, m=9):
    """A thread that sets off along `d` and winds up at the end of it, in the plane across `n`."""
    s = np.cross(n, d)
    pts, a, q = [p], 0.0, p
    for i in range(m):
        t = (i + 1) / m
        a += turn * (0.10 + 1.25 * t ** 2.2)
        q = q + (d * math.cos(a) + s * math.sin(a)) * (L / m) * (1.25 - 0.75 * t)
        pts.append(q)
    return pts


def lace(w, c, k, d, x, white, thread, big=True):
    """The flower held flat to `d`: five wedges, and a hem that keeps on dividing."""
    y = np.cross(d, x)
    ok = (lambda p: 440 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1108)
    part = w.part
    def lay(pts, wide, dom, step):
        run = []
        for p in list(W.resample(pts, step)) + [None]:
            if p is not None and ok(p):
                run.append(p)
            else:
                if len(run) > 1:
                    w.rod(run, wide, max(10, wide * 0.8), step - 1, dom, normal=d)
                run = []
    for q in range(5):
        a = math.tau * q / 5 + math.pi / 2
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o)
        def f(v, t):
            r = 480 + 270 * t
            g = 0.50 * v * (0.50 + 0.40 * t)
            return c + ((o * math.cos(g) + s * math.sin(g)) * r + d * (30 + 50 * t * t - 30 * v * v)) * k
        nu, nt = (11, 9) if big else (4, 3)
        us, vs = np.linspace(-1, 1, nu), np.linspace(0, 1, nt)
        w.part = part + " petals"
        T.sheet(w, f, us, vs, (lambda i, j: thread if i in (3, 6) else white) if big else white, thick=13 if big else 11,
                skip=lambda i, j, f=f: not ok(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)))
        w.part = part + " lace"
        nl = 5 if big else 3
        for i in range(nl):
            v = -1 + 2 * (i + 0.5) / nl
            p = f(v, 1.0)
            e = W.unit(f(v * 1.15, 1.5) - p)
            z = 1 if v > 0 else -1
            L = (330 - 60 * abs(v)) * k if big else 330 * k
            stem = [p + e * 9, p + e * L * 0.42]
            lay(stem, 40 if big else 10, white, 34)
            if not big:
                continue
            b = stem[-1]
            for m, (turn, l2) in enumerate(((0.62 * z, 1.0), (-0.75 * z, 0.74))):
                dd = W.unit(e + np.cross(d, e) * (0.35 if m == 0 else -0.55) * z)
                pts = curl(b + dd * 10, dd, d, L * l2, turn)
                lay(pts, 27, white, 30)
                h = pts[3]                                      # and a smaller one off each
                d3 = W.unit(pts[3] - pts[2] - np.cross(d, pts[3] - pts[2]) * np.sign(turn))
                lay(curl(h + d3 * 12, d3, d, L * 0.42, -turn * 1.0, 6), 16, thread, 28)
    w.part = part


def moth(w, c, d, n, L, wing, body):
    s = np.cross(d, n)
    for t, r in ((-0.30, 0.15), (0.02, 0.24), (0.33, 0.18)):    # tail, middle, head
        w.plate(c + d * L * t, n, d, (L * r, L * r, L * 0.29), body)
    for m in (-1, 1):
        for g, l2, wd in ((0.55, 1.0, 0.46), (-0.45, 0.72, 0.40)):
            T.leaf(w, c + s * m * L * 0.22 + d * L * 0.06, W.unit(s * m + d * g + n * 0.35), n, L * l2, L * wd, wing, fold=0.06, thick=10)
        w.rod([c + d * L * 0.44 + s * m * 6, c + d * L * 0.74 + s * m * L * 0.22, c + d * L * 0.86 + s * m * L * 0.42], 10, 10, L * 0.3, body)


def build(w):
    leaf_, thread, white = W.TEAMS
    d = W.unit(G * 0.94 + U * 0.30 + S * 0.10)
    x = W.unit(S - d * (S @ d))
    w.part = "great"
    lace(w, U * 0, 1.0, d, x, white, thread)
    w.part = "tube"                                             # it stands on a long one
    line = [-d * 470, -d * 640 - U * 40, -d * 780 - U * 160, -d * 860 - U * 330]
    T.stem(w, [p for p in W.resample(line, 33) if 455 < np.linalg.norm(p) < 1080], lambda t: 78 - 30 * t, 9, 32, thread, thick=12)
    w.part = "moths"                                            # who stayed longer than they meant to
    for q, (s, u, g, L) in enumerate(((-360, 420, 640, 120), (430, 330, 640, 100), (-560, -160, 640, 90), (620, 620, 260, 130), (-720, 560, 200, 110), (280, -330, 700, 90))):
        c = P(s, u, g)
        if clear(c, 290) and 600 < np.linalg.norm(c) < 1000:
            dd = W.unit(-c + 260 * S * math.sin(2 * q))
            moth(w, c, dd, W.unit(d + 0.5 * U - dd * ((d + 0.5 * U) @ dd)), L, thread, leaf_)
    w.part = "gourds"                                           # what is left behind, later on
    for q, (s, g, L) in enumerate(((-700, -330, 560), (720, -350, 620), (-330, -780, 640), (360, -790, 520), (-880, 60, 420), (900, 40, 440))):
        top = P(s, 640 - 60 * (q % 3), g)
        pts = []
        for i in range(16):
            t = i / 15
            pts.append(top - U * L * t + S * 46 * math.sin(5.5 * t + q) * t + G * 46 * math.cos(5.0 * t + q) * t)
        pts = [p for p in W.resample(pts, 34) if 520 < np.linalg.norm(p) < 1080 and clear(p, 320)]
        if len(pts) < 6:
            continue
        T.stem(w, pts, lambda t: 34 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.4, 8, 33, thread, thick=11)
        w.rod([pts[0] + U * 26, pts[0] + U * 130], 12, 11, 50, leaf_)
    w.part = "vine"
    for z in (-1, 1):
        pts = [P(z * (120 + 95 * i), 860 - 26 * i + 40 * math.sin(1.7 * i), -430 + 8 * i) for i in range(9)]
        pts = [p for p in W.resample(pts, 36) if 520 < np.linalg.norm(p) < 1090 and clear(p, 280)]
        if len(pts) < 5:
            continue
        w.rod(pts, 24, 22, 35, leaf_)
        for i in range(1, len(pts), 6):
            e = W.unit(-U * 0.3 + G * 0.5 + S * 0.6 * math.sin(3 * i))
            for m in (-0.9, 0, 0.9):                            # leaves like hands
                e2 = W.unit(e + m * W.unit(np.cross(e, G)))
                if np.linalg.norm(pts[i] + e2 * 190) > 480 and np.linalg.norm(pts[i] + e2 * 190) < 1100:
                    T.leaf(w, pts[i] + e2 * 24, e2, G, 170, 74, leaf_, fold=0.12, thick=11)
            c_ = curl(pts[i] + U * 16, W.unit(U + 0.4 * S * math.sin(i)), G, 170, 0.8)
            c_ = [p for p in c_ if np.linalg.norm(p) < 1106]
            if len(c_) > 4:
                w.rod(c_, 11, 10, 18, leaf_)
    w.part = "small ones"
    for q, (s, u, g) in enumerate(((-600, -330, 430), (640, -330, 420), (-860, -240, -130), (880, -250, -140), (-420, 700, -520), (450, 690, -520), (-150, -500, 640), (240, -560, 580))):
        c = P(s, u, g)
        if not clear(c, 300) or not 640 < np.linalg.norm(c) < 1000:
            continue
        d2 = W.unit(G + 0.5 * U + 0.4 * S * math.sin(q))
        lace(w, c, 0.14, d2, T.round_about(d2, q), white, thread, big=False)
        b = P(s, land(s, g), g)
        if u < 0:
            w.rod([c - d2 * 20, (c + b) / 2 - G * 30, b], 12, 11, 60, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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

    order.first(w, "moths")
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 200, 1100).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 260, 700).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 860, 700).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(430, -360, 970).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tuba", "membrane": "Webweaver", "cytoplasm": ("Butterfly", "layers"), "sky": "Hebroughtflowers"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Wisp", "Mass"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Wisp", "Space"), ("Ant", "Charge"))]
HIVES = []
