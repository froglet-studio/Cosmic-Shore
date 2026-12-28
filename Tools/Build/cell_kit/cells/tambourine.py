"""A tambourine propped in a wood after the band has gone, with the core in the middle of it.

They had enough drums, so she was given this.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "tambourine"
SEED = 2141
NAME = "They Had Enough Drums"
DESCRIPTION = "Everybody in the band had chosen by the time she got there. There were nine drums, and a trumpet, and this. Fly in through the hoop, round the core, along between the jingles, and out by the ribbons. She did not mind. She came out here to learn it where nobody would laugh, and it turned out that nobody could do the last dance without her. If you go through quickly enough, you can hear why."
ORIGIN = {
    "maker": "whoever first hung something noisy on something round",
    "today": "a pilot goes through a cell without shaking any of it",
    "needs": "a dead flora with loose plates in a hoop, that ring for a while after somebody quick goes by",
}
U = W.unit(np.array([0.06, 0.99, -0.02]))
G = W.unit(np.array([-0.7, 0.05, 0.71]) - U * (np.array([-0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
    leaf_, ribbon, brass = W.TEAMS
    N_ = W.unit(P(0.10, 0.20, 0.97))                            # it leans back a little
    e1 = W.unit(np.cross(U, N_))
    e2 = np.cross(N_, e1)
    o_ = lambda a: e1 * math.cos(a) + e2 * math.sin(a)
    n, half = 126, 150.0
    A = [math.tau * i / n for i in range(n + 1)]
    SLOTS = 7
    slot = lambda a: abs(((a / math.tau * SLOTS) % 1) - 0.5) < 0.27  # seven gaps in the hoop, for the jingles
    w.part = "hoop"
    vs = np.linspace(-half, half, 8)
    open_ = lambda i, j: slot((A[i] + A[i + 1]) / 2) and 1 <= j <= 5
    for r in (720, 772):
        T.sheet(w, lambda a, v: o_(a) * r + N_ * v, A, vs, ribbon, skip=open_, thick=11)
    for v in (-half - 8, half + 8):
        w.ring(N_ * v, N_, 734, 46, 13, 126, ribbon)
        w.ring(N_ * (v * 1.12), N_, 734, 20, 13, 126, leaf_)
    for k in range(SLOTS):                                      # the ends of every slot
        for z in (-1, 1):
            a = math.tau * (k + 0.5 + 0.275 * z) / SLOTS
            for j in range(5):
                w.plate(o_(a) * 746 + N_ * (43 * (j - 2)), np.cross(N_, o_(a)), N_, (38, 12, 40), ribbon)
    w.part = "jingles"                                          # two and two, and loose
    for k in range(SLOTS):
        a = math.tau * (k + 0.5) / SLOTS
        for q, off in enumerate((-0.115, 0.115)):
            c = o_(a + off) * 812
            for i, v in enumerate((-66, -26, 26, 66)):
                tilt = 0.10 * math.sin(5 * k + 3 * q + 2 * i)
                f = W.unit(N_ + tilt * o_(a))
                x = W.unit(np.cross(f, U + 0.01 * S))
                y = np.cross(f, x)
                p = c + N_ * v + o_(a) * 9 * math.sin(3 * i + k)
                for rr, m in ((24, 5), (56, 10), (90, 16)):
                    for h in range(m):
                        b = math.tau * h / m
                        d = x * math.cos(b) + y * math.sin(b)
                        dome = (12 if rr < 40 else 0) * (1 if v > 0 else -1)
                        w.plate(p + d * rr + N_ * dome, f, np.cross(f, d), (31, 13, math.tau * rr / m * 0.92), brass)
            w.rod([c + N_ * v for v in (-96, -46, 0, 46, 96)], 13, 13, 30, leaf_)
    w.part = "stars"                                            # she painted it herself
    for k in range(SLOTS):
        a = math.tau * k / SLOTS
        c = o_(a) * 818
        o = o_(a)
        t = np.cross(N_, o)
        for h in range(5):
            b = math.tau * h / 5
            for r, wd in ((18, 28), (48, 18)):
                w.plate(c + (t * math.cos(b) + N_ * math.sin(b)) * r, o, t * math.cos(b) + N_ * math.sin(b), (wd, 14, 28), brass)
    w.part = "ribbons"                                          # five of them, from the top, on the wind
    a0 = 0.86
    for k in range(5):
        a = a0 + 0.10 * (k - 2)
        c = o_(a) * 822 + N_ * 40 * (k - 2)
        pts = []
        for v in np.linspace(0, 1, 12):
            pts.append(c + e1 * (560 - 70 * k) * v * 0.42 + U * (90 * math.sin(5 * v + k) - 620 * v ** 1.5) + N_ * (190 * math.sin(3.4 * v + 0.6 * k) + 70 * k * v))
        pts = [p for p in W.resample(pts, 40) if 470 < np.linalg.norm(p) < 1120]
        w.rod(pts, 60, 13, 40, (leaf_, brass, ribbon, leaf_, brass)[k])
    w.part = "bow"
    c = o_(a0) * 850
    for z in (-1, 1):
        t = np.cross(N_, o_(a0))
        w.rod([c + t * z * 120 * math.sin(v) + o_(a0) * 60 * math.sin(2 * v) for v in np.linspace(0.05, math.pi - 0.05, 11)], 54, 13, 28, ribbon)
    w.part = "stump"                                            # it is leaning on this, and she sat on it
    s, g = -60, -330
    foot = P(s, land(s, g) - 20, g)
    T.stem(w, [foot + U * v for v in np.linspace(0, 250, 7)], lambda t: 200 - 34 * t, 22, 42, leaf_, thick=13, furrow=0.1)
    for r in (40, 86, 132):
        w.ring(foot + U * 272, U, r, 34, 13, max(5, int(r / 6.5)), ribbon)
    w.part = "music"                                            # with nothing on it for her but a great many rests
    c = P(690, land(690, 470), 470)
    w.rod([c + U * v for v in np.linspace(20, 350, 9)], 22, 22, 39, ribbon)
    for k in range(3):
        a = math.tau * k / 3
        w.rod([c + U * 90 + (S * math.cos(a) + G * math.sin(a) - U * 0.55) * v for v in (10, 50, 90, 130)], 17, 17, 37, ribbon)
    f = W.unit(P(-0.35, 0.40, 0.84))
    x = W.unit(np.cross(U, f))
    y = np.cross(f, x)
    for i in range(7):
        for j in range(5):
            w.plate(c + U * 440 + x * 45 * (i - 3) + y * 45 * (j - 2), f, x, (42, 12, 42), leaf_)
    for i in range(5):
        for j in range(4):
            if (i * 3 + j) % 4:
                w.plate(c + U * 440 + x * 54 * (i - 2) + y * 48 * (j - 1.5) + f * 20, f, y, (22, 12, 13 + 9 * (i % 2)), brass)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 760 or foot @ G > 330):
            tree(w, foot, 980, 48, ribbon, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 760 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 130, 1110).tolist(), "target": P(20, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 260, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 116},
    "ribbons": {"pos": P(900, 480, 420).tolist(), "target": P(60, 40, 0).tolist(), "fov": 116},
    "behind": {"pos": P(330, 330, -1000).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Drumkit", "membrane": "PaperChains", "cytoplasm": ("Campfire", "disc"), "sky": "Settingthepace"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Time"), ("Hornet", "Charge"))]
HIVES = []
