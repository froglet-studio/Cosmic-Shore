"""A log cabin in the snow with no roof on yet and the core sitting where the stove goes, and smoke, and somebody's boots by the door.

The wood has come up quite close to see.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "logcabin"
SEED = 4201
NAME = "Every One of Them Knew Somebody in It"
DESCRIPTION = "He did it with an axe. He was all by himself, and it was him and the axe, and he said to the trees, I am most awfully sorry. And he fitted them together at the corners, like fingers. And there was not one nail. And there is a window with one pane, and there is a door you have to lift. And it is warm. Oh, it is warm. There is a kettle, and there is a sock, and there is something in a pot that has been in the pot since Sunday. And outside it is so cold that the wolves are standing on one leg. And the trees have come up. They come a bit nearer every night, he has noticed. And he used to think that it was to frighten him. And it is not that. They are looking at the walls. They knew that one. That one was ever so funny. Fly in at the door, round the light, up through the rafters, and out along the smoke. Stamp your feet. Shut the door, were you born in a barn."
ORIGIN = {
    "maker": "one axe, one winter, and forty neighbours",
    "today": "a flora is a wall",
    "needs": "a flora that comes and stands at the window, just to see how everybody is",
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
    D = 610; rl = 38; col = lambda k: subject if k % 2 else second
    for k in range(11):                                         # like fingers
        y = -520 + 74 * k
        for s in (-1, 1):
            for ax, ox in ((S, G), (G, S)):
                yy = y + (37 if ax is G else 0); run = [ox * s * D + U * yy + ax * v for v in np.arange(-760, 761, 46)]
                keep_ = [p for p in run if not (ax is S and s > 0 and abs(p @ S) < 215 and yy < 150) and not (ax is G and abs(p @ G) < 135 and -200 < yy < 60) and not (ax is S and s < 0 and abs(p @ S) < 150 and -160 < yy < 80) and 470 < np.linalg.norm(p) < 1090]
                seg = []
                for p in keep_ + [None]:
                    if p is not None and (not seg or np.linalg.norm(p - seg[-1]) < 60):
                        seg.append(p); continue
                    if len(seg) > 1:
                        w.part = "great logs"; T.stem(w, seg, lambda t: rl - 3, 7, 46, col(k), thick=15)
                        for e, q in ((seg[0], -1), (seg[-1], 1)):
                            w.part = "great log ends"; w.plate(e + ax * q * 32, ax, U, (44, 12, 44), leaf_)
                    seg = [p] if p is not None else []
    for s in (-1, 1):                                           # a door you have to lift
        rod_([P(s * 236, -520, D + 4), P(s * 236, 150, D + 4)], 40, 74, leaf_, "great door frame", 46)
    rod_([P(-236, 178, D + 4), P(236, 178, D + 4)], 74, 40, leaf_, "great door frame", 46); hd = W.unit(P(0.45, 0, 0.9))
    for i in range(6):
        for j in range(11):
            p = P(262, 0, D + 50) + hd * (30 + 48 * i) + U * (-480 + 56 * j)
            if np.linalg.norm(p) < 1090:
                w.part = "great door"; w.plate(p, np.cross(hd, U), U, (45, 20, 53), second if j not in (2, 8) else leaf_)
    for i in range(7):                                          # up through the rafters
        z = -660 + 220 * i
        for s in (-1, 1):
            q = [P(s * 700, 250, z), P(s * 350, 520, z), P(0, 790, z)]; q = [p for p in W.resample(q, 46) if np.linalg.norm(p) < 1085]; w.part = "great rafters"
            if len(q) > 2:
                T.stem(w, q, lambda t: 27, 6, 46, second, thick=14)
    for s in (-1, 1):
        for v, y in ((640, 330), (400, 515)):
            rod_([P(s * v, y, z) for z in (-700, 0, 700)], 26, 24, subject, "great purlins", 46)
    rod_([P(0, 815, z) for z in (-690, 0, 690)], 40, 38, subject, "great purlins", 46)
    for i in range(5):                                          # he has got as far as here with the shingles
        for j in range(16):
            s = -1; t = 0.10 + 0.17 * i; z = -690 + 58 * j + 26 * (i % 2); p = P(s * 700 * (1 - t), 270 + 540 * t + 40, z)
            if np.linalg.norm(p) < 1090 and z < 120:
                w.part = "great shingles"; w.plate(p, W.unit(P(s * 0.61, 0.79, 0)), W.unit(P(-s * 0.79, 0.61, 0)), (52, 12, 116), leaf_)
    for i in range(40):                                         # and smoke
        t = i / 39; c = P(430 + 170 * math.sin(4 * t), 640 + 330 * t, -330 + 330 * t + 60 * math.sin(7 * t)); r = 24 + 40 * t
        if np.linalg.norm(c) < 1050:
            w.part = "great smoke"; [w.plate(c + np.asarray(e) * r, W.unit(np.asarray(e)), T.round_about(W.unit(np.asarray(e)), i), (r * 1.1, 14, r * 1.1), leaf_) for e in W.fibonacci(5)]
    for s in (-1, 1):                                           # somebody's boots by the door
        b = P(-330 + 62 * s, land(-330, 760) + 26, 770 + 14 * s); rod_([b + U * 130, b + U * 34], 56, 52, subject, "great boots", 44); rod_([b + U * 26 - G * 14, b + U * 26 + G * 84], 54, 44, subject, "great boots", 42); w.part = "great boots"; w.plate(b + U * 156, U, S, (60, 16, 60), leaf_)
    for i in range(26):                                         # they come a bit nearer every night
        a = math.pi / 2 + math.tau * (i + 0.5) / 26; r = 930 + 44 * (i % 2); b = P(math.cos(a) * r, 0, math.sin(a) * r); g0 = land(b @ S, b @ G) + 20; H = min(430 + 130 * ((i * 0.5698) % 1), math.sqrt(1085 ** 2 - r * r) - g0 - 10); e = P(-math.cos(a), 0, -math.sin(a)); lean = lambda t: b + U * (g0 + H * t) + e * 120 * t * t
        if abs(b @ S) < 300 and b @ G > 0:
            continue
        rod_([lean(0), lean(0.22)], 30, 28, second, "pines", 40)
        for k in range(5):
            q = H * 0.24 * (1 - 0.17 * k); m = 8 - k; c = lean(0.24 + 0.155 * k)
            for j in range(m):
                v = math.tau * (j + 0.5 * (k % 2)) / m; o = P(math.cos(v), 0, math.sin(v)); p = c + o * q * 0.6
                if ok(p) and np.linalg.norm(p) < 1095 and max(abs(p @ S), abs(p @ G)) > 690:
                    w.part = "pines"; w.plate(p, W.unit(U * 0.75 + o * 0.66), W.unit(o * 0.75 - U * 0.66), (math.tau * q / m * 0.62, 12, q * 0.92), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great log ends", "great door frame", "great door", "great boots", "great rafters", "great purlins", "great smoke")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 30, 1094).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 420, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(640, 780, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(200, -300, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Iceage", "cytoplasm": ("Snowmen", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Siskin", "Space"), ("Flittermouse", "Time"))]
HIVES = []
