"""A spray of lily of the valley, with the core hung in the lowest bell where the clapper would be.

It is about as long as your hand. Nobody has told it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "lilyvalley"
SEED = 2503
NAME = "It Does Not Ring"
DESCRIPTION = "People have tried. They have gone down on their hands and knees, in the wet, in their good clothes, and flicked it with one finger, and listened. It does not ring. It never said that it did. It is bell shaped because the rain comes straight down and it has something in there that it wants to keep dry. But they always look a little sad about it, so sometimes, when they have gone, it has a go. Fly up from the moss in under the bell, between the turned back points, round the core, and out and away up the stem from bell to bell."
ORIGIN = {
    "maker": "the shade under a north wall, and a great deal of rain",
    "today": "a flower in a cell makes no sound",
    "needs": "a flora with a row of bells that each give one note when a pilot goes through",
}
U = W.unit(np.array([-0.03, 0.99, 0.05]))
G = W.unit(np.array([0.71, 0.04, 0.7]) - U * (np.array([0.71, 0.04, 0.7]) @ U))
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


MOUTH = W.unit(G * 0.80 - U * 0.60 - S * 0.06)


def bell(w, c, k, m, skin, line=None, na=48, nt=22, thick=11):
    """A round bell about c, k its size, open towards m, with six points that turn back."""
    x = T.round_about(m, 0.0)
    y = np.cross(m, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    def f(a, t):
        r = np.interp(t, [0, 0.05, 0.18, 0.36, 0.55, 0.72, 0.84, 0.93, 1], [70, 260, 500, 640, 665, 610, 640, 770, 850])
        z = np.interp(t, [0, 0.05, 0.18, 0.36, 0.55, 0.72, 0.84, 0.93, 1], [-640, -625, -490, -260, 30, 270, 390, 420, 350])
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + m * z) * k
    def cut(a, t):                                              # between two points there is nothing
        if t < 0.80:
            return False
        off = abs(((a * 6 / math.tau) % 1) - 0.5) * 2           # 0 on a point, 1 between two
        return off > 1.02 - ((t - 0.80) / 0.20) ** 1.3 * 0.95
    part = w.part
    w.part = part + " bell"
    T.sheet(w, f, [math.tau * i / na for i in range(na + 1)], np.linspace(0, 1, nt), skin, thick=thick,
            skip=lambda i, j: cut(math.tau * (i + 0.5) / na, (j + 0.5) / (nt - 1)) or not ok(f(math.tau * (i + 0.5) / na, (j + 0.5) / (nt - 1))) or not clear(f(math.tau * (i + 0.5) / na, (j + 0.5) / (nt - 1)), 150))
    if line:
        w.part = part + " lining"
        T.sheet(w, lambda a, t: f(a, 0.10 + 0.64 * t) + (c - f(a, 0.10 + 0.64 * t)) * 0.10, [math.tau * i / 42 for i in range(43)], np.linspace(0, 1, 15), line, thick=12,
                skip=lambda i, j: not ok(f(math.tau * (i + 0.5) / 42, 0.10 + 0.64 * (j + 0.5) / 14) * 0.90))
    w.part = part


def build(w):
    leaf_, dark, white = W.TEAMS
    w.part = "great"
    bell(w, U * 0, 1.0, MOUTH, white, dark)
    w.part = "stamens"                                          # six, short and fat
    x = T.round_about(MOUTH, 0.0)
    y = np.cross(MOUTH, x)
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([o * 500 + MOUTH * 60, o * 480 + MOUTH * 190, o * 440 + MOUTH * 290], 30, 26, 40, leaf_)
        w.plate(o * 430 + MOUTH * 340, MOUTH, o, (46, 50, 46), leaf_)
    w.part = "stem"                                             # all its bells on one side, like people on a pier
    top = -MOUTH * 660
    foot = P(460, land(460, -640), -640)
    ctrl = [foot, P(560, -300, -760), P(600, 200, -790), P(480, 620, -710), P(200, 850, -580), P(-120, 900, -470), P(-330, 830, -400)]
    raw = np.array(ctrl)
    s_ = np.linspace(0, 6, 80)
    line = np.stack([np.interp(s_, range(7), raw[:, i]) for i in range(3)], 1)
    ker = np.ones(15) / 15
    line = np.stack([np.convolve(np.pad(line[:, i], 7, mode="edge"), ker, "valid") for i in range(3)], 1)
    line = [p for p in W.resample(list(line), 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 40 - 18 * t, 8, 38, leaf_, thick=12)
    near = min(line, key=lambda p: np.linalg.norm(p - P(60, 860, -520)))
    hang = [near, near + G * 60 + U * 20, (near + top) / 2 + G * 40 + U * 30, top]
    w.rod([p for p in W.resample(hang, 34) if 440 < np.linalg.norm(p) < 1112], 26, 24, 33, leaf_)
    w.part = "row"
    for q, (t, k) in enumerate(((0.36, 0.25), (0.47, 0.235), (0.58, 0.22), (0.86, 0.16), (0.95, 0.13), (0.27, 0.22))):
        p = line[int(t * (len(line) - 1))]
        side = W.unit(G * 0.5 + S * (0.75 if q < 3 or q == 5 else -0.4) + U * 0.05)
        c = p + side * (120 + 380 * k) - U * (40 + 640 * k)
        r_ = np.linalg.norm(c)
        if r_ > 960:
            c = c * 960 / r_
        if np.linalg.norm(c) < 760 or not clear(c, 330):
            continue
        m = W.unit(-U + 0.35 * G + 0.15 * S * math.sin(q))
        bell(w, c, k, m, white, None, na=18, nt=11)
        b = c - m * 640 * k
        w.rod([p for p in W.resample([p, (p + b) / 2 + U * 44, b], 30) if np.linalg.norm(p) < 1112], 16, 15, 29, leaf_)
        w.rod([c + m * 60 * k, c + m * 420 * k], 26, 26, 40, dark)
    w.part = "blades"                                           # two of them, one round the other
    for q, (s0, g0, lean, tw, H, wide) in enumerate(((-330, -640, -0.30, 0.35, 1330, 250), (40, -800, 0.12, -0.25, 1450, 270), (-700, -330, -0.12, 0.9, 1080, 200), (780, -330, 0.10, -0.9, 1050, 190))):
        def blade(v, t, s0=s0, g0=g0, lean=lean, tw=tw, H=H, wide=wide):
            wd = wide * np.interp(t, [0, 0.12, 0.35, 0.6, 0.85, 1], [0.22, 0.45, 0.95, 1.0, 0.55, 0.03])
            o = S * math.cos(tw) + G * math.sin(tw)
            z = np.cross(o, U)
            z = z if z @ G > 0 else -z
            p = P(s0, land(s0, g0), g0) + U * H * t + S * lean * H * t * t + o * wd * v + z * (0.34 * wd * v * v - 60 * t + 170 * t ** 4)
            n = np.linalg.norm(p)
            return p * min(1, 1100 / n)
        T.sheet(w, blade, np.linspace(-1, 1, 11), np.linspace(0, 1, 27), leaf_, thick=11,
                skip=lambda i, j, f=blade: not 700 < np.linalg.norm(f(-1 + 0.2 * (i + 0.5), (j + 0.5) / 26)) < 1118 or not clear(f(0, (j + 0.5) / 26), 240))
        for v in (-0.6, -0.2, 0.2, 0.6):
            pts = [blade(v, t) + G * 24 for t in np.linspace(0.08, 0.92, 40)]
            w.rod([p for p in W.resample(pts, 42) if 720 < np.linalg.norm(p) < 1112 and clear(p, 240)], 13, 11, 41, dark)
    w.part = "more"                                             # it never comes up on its own
    for q in range(7):
        a = 0.3 + 0.44 * q
        s, g = 640 * math.cos(a), 430 * math.sin(a) + 130
        b = P(s, land(s, g), g)
        if not clear(b + U * 160, 300) or np.linalg.norm(b + U * 200) < 560:
            continue
        o = W.unit(P(math.cos(a), 0, 0.4 * math.sin(a)))
        arch = [b, b + U * 130 + o * 10, b + U * 210 + o * 60, b + U * 225 + o * 130]
        arch = [p for p in W.resample(arch, 30) if np.linalg.norm(p) < 1100]
        w.rod(arch, 14, 13, 29, leaf_)
        for i, m in enumerate((3, 5, 7, 9)):
            if m < len(arch):
                c = arch[m] - U * 44 + G * 12
                if np.linalg.norm(c) < 1100 and np.linalg.norm(c) > 460:
                    T.turned(w, c + U * 22, -U, lambda t: (np.interp(t, [0, 0.3, 0.75, 1], [8, 25, 22, 31]), 44 * t), 8, 4, white, thick=11)
        T.leaf(w, b, W.unit(U + 0.45 * o), np.cross(o, U), 230, 84, leaf_, fold=0.18, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, dark, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-190, -300, 1080).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "front": {"pos": P(-330, 260, 1060).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "above": {"pos": P(-560, 880, 430).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 0, 280).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bandstand", "membrane": "Carillon", "cytoplasm": ("Butterfly", "layers"), "sky": "Croakers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
