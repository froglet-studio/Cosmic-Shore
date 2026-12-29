"""An old bent hawthorn by a spring with the core in its arms, and hundreds of strips of cloth tied all over it, one for everybody who ever came with something the matter.

You are not to take one off.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "clootie"
SEED = 3793
NAME = "You Tie It On and You Go Home"
DESCRIPTION = "You tear a bit off something you have had on. It has to be you that wore it. And you wet it in the spring, and you put it where it hurts, and you tie it on the tree, and you go home. And as it goes, it goes. That is all there is to it. It is not a wish. People think it is a wish. It is more like leaving your coat with somebody. And there is a bit of a school tie on there. There is a bit off a wedding. There is a very small sock. And some of them have been there so long that the tree has got them, it has grown over the knot, it has got the whole thing. And I had a look for mine. And I could not find it. And I stood there looking for quite some time before I thought, oh. And there were nine buses parked in the lay-by and nobody was speaking above a whisper. Fly in under the arms, round the light, up through the ribbons, and out over the spring. Do not take one off. It is still somebody's."
ORIGIN = {
    "maker": "a spring that never stopped, a thorn tree, and everybody",
    "today": "a flora has its own troubles",
    "needs": "a flora that said, give it here, I am not doing anything",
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
    tips = []
    def limb(pts, r0, r1, dep):
        run = [p for p in W.resample([np.asarray(p, float) for p in pts], 34) if ok(p) and np.linalg.norm(p) < 1085]
        if len(run) < 4:
            return run
        w.part = "great limbs" if dep < 2 else "twigs"
        if dep < 2:
            T.stem(w, run, lambda t: r0 + (r1 - r0) * t, 10 if dep == 0 else 7, 34, leaf_, thick=11, furrow=0.22)
        else:
            w.rod(run, 17, 17, 32, leaf_, taper=lambda t: 1.1 - 0.5 * t)
        tips.extend((p, dep, W.unit(b - a)) for p, a, b in zip(run[2::2], run[1::2], run[3::2]))
        return run
    root = P(430, land(430, -80) + 20, -80); tr = []            # leaning, the way the wind goes
    for t in np.linspace(0, 1, 70):
        a = -0.95 + 3.75 * t; r = 655 + 50 * math.sin(4 * t) + 70 * t; tr.append(P(math.cos(a) * r * 1.02, math.sin(a) * r, -70 - 90 * math.sin(2.4 * t)))
    main = limb([root] + tr, 128, 40, 0)
    for q in range(15):
        p0 = main[int(len(main) * (0.24 + 0.049 * q))]; o = W.unit(p0); z = 1 if q % 2 else -1; f = W.unit(G * z * 0.95 + o * 0.35 - S * 0.35 + U * 0.12); L = 470 - 11 * q
        pts = [p0 + f * L * t + U * (60 * math.sin(2.6 * t) - 70 * t * t) + S * 34 * math.sin(4 * t + q) for t in np.linspace(0, 1, 24)]; pts = [p * max(1, 560 / np.linalg.norm(p)) for p in pts]; run = limb(pts, 42, 17, 1)
        for k in range(3):
            if len(run) > 6:
                b0 = run[int(len(run) * (0.35 + 0.27 * k))]; h = W.unit(T.round_about(f, 2.2 * k + q) + o * 0.7); limb([b0 + h * 210 * t + U * 26 * math.sin(3 * t) for t in np.linspace(0, 1, 10)], 0, 0, 2)
    for q in range(6):
        a = math.tau * q / 6; run = [root + P(math.cos(a) * r, 0, math.sin(a) * r) for r in np.linspace(60, 330, 10)]; run = [P(p @ S, land(p @ S, p @ G) + 34, p @ G) for p in run]; run = [p for p in W.resample(run, 34) if ok(p) and clear(p, 200)]
        if len(run) > 3:
            w.part = "great roots"; T.stem(w, run, lambda t: 46 - 30 * t, 7, 34, leaf_, thick=11)
    k = 0
    for i, (p, dep, d) in enumerate(tips):                      # one for everybody
        for m in range(2 if dep else 1):
            k += 1; L = 190 + 300 * ((k * 0.7549) % 1); wd = 34 + 22 * ((k * 0.5698) % 1); dm = subject if k % 5 < 3 else second; q = p + d * 17 * (m - 0.5) - U * (24 if dep else 54); sw = T.round_about(U, 2.4 * k); tag = "great cloths" if dm == subject else "great old cloths"
            if not ok(q):
                continue
            w.part = "great knots"
            w.plate(q + U * 10, W.unit(sw), S, (wd * 0.9, 24, 26), dm); w.part = tag; n = max(3, int(L / 38)); pr = q - U * 10
            for j in range(n):
                t = (j + 1) / n; nx = q - U * (10 + L * t) + sw * (30 * math.sin(3.2 * t + k) * t) - S * 46 * t * t; c = (pr + nx) / 2
                if ok(c) and np.linalg.norm(c) < 1090:
                    w.plate(c, W.unit(sw + 0.5 * math.sin(4 * t + k) * np.cross(U, sw)), W.unit(nx - pr), (wd, 10, np.linalg.norm(nx - pr) * 0.93), dm)
                pr = nx
    c0 = P(-420, land(-420, 420) + 34, 420); w.part = "great spring"       # that never stopped
    for r, m in ((58, 7), (108, 14), (160, 20)):
        for i in range(m):
            b = math.tau * (i + 0.5 * (r > 100)) / m; p = c0 + P(math.cos(b) * r, 9 * math.sin(3 * b), math.sin(b) * r)
            if ok(p) and clear(p, 180):
                w.plate(p, U, P(-math.sin(b), 0, math.cos(b)), (42, 12, math.tau * r / m * 0.86), second)
    for i in range(15):
        b = math.tau * i / 15; h = 34 + 14 * math.sin(3 * i); p = c0 + P(math.cos(b) * 232, h * 0.5, math.sin(b) * 232)
        if ok(p) and clear(p, 180):
            solid(p, (P(-math.sin(b), 0, math.cos(b)), U, P(math.cos(b), 0, math.sin(b))), (46, h, 34), 26, (31, 15, 32), leaf_, "great stones")
    run = [P(-420 - 330 * t + 40 * math.sin(6 * t), 0, 640 + 210 * t) for t in np.linspace(0, 1, 16)]
    for j in (-1, 0, 1):
        r_ = [P(p @ S + 34 * j, land(p @ S + 34 * j, p @ G) + 32, p @ G) for p in run]; w.part = "great spring"
        for a, b in zip(r_, r_[1:]):
            if ok((a + b) / 2) and clear(a, 180):
                w.plate((a + b) / 2, U, W.unit(b - a), (28, 9, np.linalg.norm(b - a) * 0.9), second)
    w.part = "may"                                              # and it is out
    for i, (p, dep, d) in enumerate(tips):
        if dep == 2:
            for m in range(3):
                h = T.round_about(d, 2.1 * m + i); q = p + h * 30
                if ok(q):
                    w.plate(q, h, d, (24, 13, 24), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great knots", "great cloths", "great old cloths", "great limbs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 170, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(760, 330, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Mindthestep", "membrane": "Fourseasons", "cytoplasm": ("Petal", "fountain"), "sky": "Wishingwells"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Bee", "Charge"), ("Moth", "Space"), ("Wisp", "Time"), ("Beetle", "Mass"), ("Midge", "Charge"))]
HIVES = []
