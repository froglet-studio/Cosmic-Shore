"""A wood in cross stitch on a round of cloth in a wooden hoop, with the core for the sun in the middle and the needle still in it.

Please do not look at the back.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "sampler"
SEED = 4229
NAME = "Please Do Not Look at the Back"
DESCRIPTION = "Every bit of it is a little x. It is little x after little x. And you have to count. And she did the pine tree, and she did the house, and she did a deer, and it has got one leg longer than the others because there was somebody at the door. And she has done A, B, C, so that you know that it is educational. And you must only look at it from here. From here it is a wood, and it is ever so neat, and there is a light on. And if you go round the back, you will see. It is all string. It is all knots, and there is a bit where she went from the owl to the house without cutting it, because life is too short. And everybody has got a back. Fly in past the needle, round the light, along the front from tree to tree, and out through the hoop. Go on, then. Have a look at the back. She will never know."
ORIGIN = {
    "maker": "somebody very patient, with a cup of tea going cold",
    "today": "a flora is all little crosses",
    "needs": "a flora that is very neat at the front, and asks you to stay there",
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
    X = -S; C0 = 44; lift = lambda r: 0.62 * (r - 700)
    cl = lambda i, j: X * C0 * i + U * C0 * j + G * lift(C0 * math.hypot(i, j)); on = lambda i, j: 10.9 < math.hypot(i, j) < 19.9
    ART = {"pine": "...G...|..GGG..|..GGG..|.GGGGG.|.GGGGG.|GGGGGGG|...P...|...P...", "house": ".P.....|.PPPP..|PPPPPP.|.G..G..|.GPPG..|.GPPG..|.GGGG..", "deer": "P.P....|.PP....|.PP...P|..PPPP.|..PPPP.|..P..P.|..P..P.|..P....",
           "owl": "P...P|PPPPP|GPPPG|PPGPP|PPPPP|.PPP.|.G.G.", "abc": "GG.PP.G|GG.P..G|GG.PP.G", "toad": "..PPP..|.PGPPP.|PPPPGPP|PGPPPPP|...G...|...G...|..GGG..", "tree": "..GGG..|.GGGGG.|GGGPGGG|GGGGGGG|.GGPGG.|...P...|...P...", "bird": "...G...|G.GGG..|GGGGPP.|.GGG...|..P.P.."}
    st = {}
    for n_, (name, a) in enumerate(zip(("deer", "pine", "owl", "tree", "bird", "pine", "house", "pine", "toad", "tree", "abc2", "pine"), range(12))):
        a = math.tau * a / 12; rows = (ART.get(name) or "GGG.PP.|G.G.P.P|GGG.PP.|G.G.P.P|G.G.PP.").split("|"); ci, cj = round(15.3 * math.cos(a)), round(15.3 * math.sin(a)); wd = max(map(len, rows))
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch != "." and on(ci + c - wd // 2, cj + len(rows) // 2 - r):
                    st[(ci + c - wd // 2, cj + len(rows) // 2 - r)] = leaf_ if ch == "G" else second
    for i in range(-20, 21):                                    # every bit of it is a little x
        for j in range(-20, 21):
            if not on(i, j):
                continue
            p = cl(i, j); a, b = cl(i + 0.5, j) - cl(i - 0.5, j), cl(i, j + 0.5) - cl(i, j - 0.5); n = W.unit(np.cross(a, b)); n = n if n @ G > 0 else -n
            w.part = "great cloth"; w.plate(p, n, b, (np.linalg.norm(np.cross(W.unit(b), a)) * 0.90, 10, np.linalg.norm(b) * 0.90), subject)
            if (i, j) in st:
                w.part = "great stitches"; w.plate(p + n * 15, n, W.unit(a + b), (17, 12, 55), st[(i, j)]); w.plate(p + n * 30, n, W.unit(a - b), (17, 12, 55), st[(i, j)])
    for k, r in enumerate((905, 948)):                          # a wooden hoop
        n = 118 + 6 * k
        for i in range(n):
            a = math.tau * (i + 0.5) / n; o = X * math.cos(a) + U * math.sin(a)
            for d in (-1, 1):
                if k and abs(a - math.pi / 2) < 0.05:
                    continue
                w.part = "great hoop"; w.plate(o * r + G * (lift(885) + 27 * d), o, X * -math.sin(a) + U * math.cos(a), (36, 22, math.tau * r / n * 0.93), second)
    for s in (-1, 1):                                           # and the screw that does it up
        w.part = "great screw"; w.plate(U * 1000 + X * s * 40 + G * lift(885), X, U, (70, 26, 60), leaf_)
    rod_([U * 1008 - X * 150 + G * lift(885), U * 1008 + X * 120 + G * lift(885)], 26, 26, second, "great screw", 34)
    [setattr(w, "part", "great screw") or w.plate(U * 1008 - X * 168 + G * lift(885) + (U * math.cos(v) + G * math.sin(v)) * 34, X, U * -math.sin(v) + G * math.cos(v), (30, 24, 30), leaf_) for v in np.arange(0, 6.2, math.tau / 6)]
    tip, eye = X * 560 - U * 330 + G * -210, X * 250 - U * 640 + G * 640; d = W.unit(eye - tip); L = np.linalg.norm(eye - tip); x = W.unit(np.cross(d, U)); y = np.cross(d, x)          # the needle still in it
    for i in range(int(L / 40)):
        t = (i + 0.5) * 40 / L; q = 9 + 21 * min(1, 2.2 * t); p = tip + d * L * t
        if t > 0.90:
            continue
        for k in range(4):
            v = math.tau * k / 4; o = x * math.cos(v) + y * math.sin(v); w.part = "great needle"; w.plate(p + o * q * 0.75, o, d, (q * 1.35, 13, 37), leaf_)
    for s in (-1, 1):
        rod_([tip + d * L * 0.89 + x * s * 14, tip + d * (L * 0.94) + x * s * 34, tip + d * (L * 1.0) + x * s * 26, tip + d * (L * 1.03)], 24, 22, leaf_, "great needle", 30)
    e0 = tip + d * L * 0.965
    q = [e0 - y * 70, e0, e0 + y * 60 - U * 60, -X * 100 - U * 760 + G * 640, -X * 460 - U * 620 + G * 600, -X * 700 - U * 260 + G * 560, -X * 720 + U * 160 + G * 540, -X * 560 + U * 470 + G * 520, -X * 600 + U * 500 + G * 200, cl(-13, 9) + G * 30]; rod_(q, 25, 20, second, "great thread", 42)
    keys = sorted(st)
    for i in range(74):                                         # and if you go round the back, you will see
        a, b = keys[(i * 37) % len(keys)], keys[(i * 37 + 9 + (i * 13) % 40) % len(keys)]
        if np.linalg.norm(np.array(a) - np.array(b)) > 15 or a == b:
            continue
        p, q = cl(*a) - G * 22, cl(*b) - G * 22; m = (p + q) / 2 - G * (46 + 16 * (i % 5)) - U * 26 * (i % 3); rod_([p, m, q], 15, 13, st[a], "tangles", 40)
    for i in range(13):
        a = keys[(i * 61) % len(keys)]; p = cl(*a) - G * 24; rod_([p, p - G * 50 - U * 20, p - G * 70 - U * (90 + 20 * (i % 4)) + X * 20 * math.sin(i)], 15, 13, second, "tangles", 34)
    for i in range(9):
        a = math.tau * (i + 0.3) / 9; w.sow((X * math.cos(a) + U * math.sin(a)) * 985 + G * lift(885), X * math.cos(a) + U * math.sin(a), W.BED)
    first(w, "great stitches", "great needle", "great thread", "great screw", "great hoop", "tangles", "great cloth")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 40, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-700, 140, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(160, 760, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-60, -60, -1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Workbasket", "cytoplasm": ("Haberdashery", "even"), "sky": "Rime"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Siskin", "Mass"))]
HIVES = []
