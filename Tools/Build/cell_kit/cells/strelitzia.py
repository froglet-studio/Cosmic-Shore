"""A bird of paradise flower with the core for its head, a beak in front and a crest behind.

A real bird has to stand on the beak to get a drink. That is what opens the flower.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "strelitzia"
SEED = 2377
NAME = "Not Actually a Bird"
DESCRIPTION = "It has a beak. It has a crest, and it puts it up when it is excited, and it is always excited. It has a long neck, and it stands very still among big leaves looking off to one side, as if it had heard something. It is not actually a bird. A real one comes and stands on the beak, and the blue part opens under its feet and dusts its toes, and neither of them thinks that this is strange. Fly along the beak, round the head, up through the crest, and away before it turns to look."
ORIGIN = {
    "maker": "a warm riverbank, and a sunbird with yellow feet",
    "today": "a creature in a cell can eat from a flora, and nothing else passes between them",
    "needs": "a flora that opens only under the weight of the right creature, and sends it on carrying something",
}
U = W.unit(np.array([-0.04, 0.99, 0.03]))
G = W.unit(np.array([-0.7, -0.01, 0.71]) - U * (np.array([-0.7, -0.01, 0.71]) @ U))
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



def bird(w, c, k, s, g, beak, crest, tongue, fine=1.0, thick=12):
    """A strelitzia about c, k its size, its beak along s and its face towards g."""
    part = w.part
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    n = lambda m: max(4, int(m * fine))
    at = lambda a, b, f: c + (s * a + U * b + g * f) * k
    w.part = part + " beak"
    tt = [0, 0.12, 0.35, 0.65, 0.88, 1]
    def boat(v, t):
        b = v * 1.72
        wd, dp = np.interp(t, tt, [70, 190, 235, 150, 56, 10]), np.interp(t, tt, [90, 210, 260, 175, 70, 14])
        return at(-560 + 1650 * t, -455 - 60 * math.sin(math.pi * t) + 70 * t * t - dp * math.cos(b) * (1 if abs(b) < 1.57 else 0.6), wd * math.sin(b))
    T.sheet(w, boat, np.linspace(-1, 1, n(17)), np.linspace(0, 1, n(38)), beak, thick=thick, skip=lambda i, j: not ok(boat(0.9, (j + 0.5) / (n(38) - 1))) or not ok(boat(0, (j + 0.5) / (n(38) - 1))))
    w.part = part + " lip"
    for m in (-1, 1):
        pts = [boat(m, t) + U * 22 * k for t in np.linspace(0.06, 0.95, 44)]
        w.rod([p for p in W.resample([p for p in pts if ok(p)], max(26, 38 * fine))], max(14, 26 * fine), max(13, 20 * fine), max(25, 37 * fine), crest)
    w.part = part + " crest"
    blades = (((-300, -430, -250), (-640, 130, -330), (-900, 600, -200), 1.0), ((-250, -430, -330), (-430, 330, -500), (-500, 960, -330), 1.05),
              ((-120, -430, -380), (-60, 330, -620), (30, 1080, -300), 1.1), ((40, -430, -380), (330, 300, -560), (560, 900, -330), 1.0),
              ((-330, -430, 200), (-660, 60, 330), (-930, 470, 260), 0.95), ((-280, -440, 300), (-560, 200, 480), (-700, 760, 300), 1.0))
    for p0, p1, p2, wide in blades:
        p0, p1, p2 = np.array(p0, float), np.array(p1, float), np.array(p2, float)
        mid = lambda t: p0 * (1 - t) ** 2 + (2 * p1 - 0.5 * p0 - 0.5 * p2) * 2 * t * (1 - t) + p2 * t * t
        def f(u, t):
            m = mid(t)
            d = W.unit(mid(min(1, t + 0.02)) - mid(max(0, t - 0.02)))
            out = W.unit(m - d * (m @ d))
            sd = np.cross(d, out)
            q = m + sd * u * 135 * wide * math.sin(math.pi * (0.10 + 0.87 * t)) ** 0.8 - out * 34 * abs(u)
            return at(*q)
        T.sheet(w, f, np.linspace(-1, 1, n(7)), np.linspace(0, 1, n(25)), crest, thick=thick, skip=lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (n(7) - 1), (j + 0.5) / (n(25) - 1))))
    w.part = part + " tongue"                                   # an arrow, and two barbs on it
    q0, q1, q2 = np.array((300, -400, 0.0)), np.array((640, -150, 0.0)), np.array((960, 330, 0.0))
    mid = lambda t: q0 * (1 - t) ** 2 + (2 * q1 - 0.5 * q0 - 0.5 * q2) * 2 * t * (1 - t) + q2 * t * t
    def tg(u, t):
        d = W.unit(mid(min(1, t + 0.02)) - mid(max(0, t - 0.02)))
        up = np.array((-d[1], d[0], 0.0))
        wd = np.interp(t, [0, 0.45, 0.62, 0.64, 1], [46, 60, 170, 172, 6])
        back = 90 * abs(u) if 0.5 < t < 0.8 else 0
        return at(*(mid(t) + np.array((0, 0, 1.0)) * u * wd + up * 40 * u * u - d * back))
    T.sheet(w, tg, np.linspace(-1, 1, n(7)), np.linspace(0, 1, n(23)), tongue, thick=thick + 4)
    w.part = part


def build(w):
    leaf_, tongue, crest = W.TEAMS
    w.part = "bird"
    bird(w, U * 0, 1.0, S, G, leaf_, crest, tongue)
    w.part = "neck"
    line = [p for p in W.resample([P(-600, -500, 0), P(-760, -600, -60), P(-700, land(-700, -160) + 60, -160), P(-660, land(-660, -230), -230)], 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 74, 10, 40, leaf_, thick=13)
    w.part = "flock"
    for q, (s, u, g, k, a) in enumerate(((620, 540, -560, 0.23, 2.7), (-330, 420, -840, 0.20, 0.3), (830, 60, -420, 0.19, 2.4), (-860, -80, -420, 0.17, 0.8))):
        c = P(s, u, g)
        sx = W.unit(S * math.cos(a) + G * 0.5 * math.sin(a))
        bird(w, c, k, sx, W.unit(np.cross(sx, U)), leaf_, crest, tongue, fine=0.42, thick=11)
        e = c - sx * 590 * k - U * 480 * k
        b = P((e @ S) * 0.96, land((e @ S) * 0.96, (e @ G) * 0.96), (e @ G) * 0.96)
        pts = [p for p in W.resample([e, e - U * 70 - sx * 16, (e + b) / 2 - sx * 30, b], 38) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 34, 32, 37, leaf_)
    w.part = "paddles"                                          # torn a little, by the wind
    for q in range(12):
        a = math.pi * 1.02 + math.pi * 0.96 * (q + 0.5) / 12
        r = 700 + 150 * (q % 3) / 2
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g), g)
        H = 430 + 420 * ((q * 0.618) % 1)
        t0 = b + U * H * 0.55
        w.rod([p for p in W.resample([b, t0], 38) if np.linalg.norm(p) < 1112], 32, 28, 37, leaf_)
        d = W.unit(U + 0.18 * P(math.cos(a), 0, math.sin(a)))
        nor = W.unit(-P(math.cos(a), 0, math.sin(a)) + 0.4 * S * math.sin(3 * q))
        sd = W.unit(np.cross(d, nor))
        f = lambda u, t: t0 + d * 430 * t + nor * (-36 * abs(u) + 70 * t * t) + sd * u * 124 * math.sin(math.pi * (0.12 + 0.82 * t)) ** 0.6
        T.sheet(w, f, np.linspace(-1, 1, 7), np.linspace(0, 1, 12), lambda i, j: tongue if i in (2, 3) and q % 2 else leaf_, thick=11,
                skip=lambda i, j: (abs(i - 2.5) > 1.6 and (3 * j + q + i) % 5 == 0) or not 480 < np.linalg.norm(f(0, (j + 0.5) / 11)) < 1112)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 280):
            tree(w, foot, 980, 48, tongue, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 280):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 60, 1115).tolist(), "target": P(0, 60, 0).tolist(), "fov": 124},
    "beak": {"pos": P(1010, -90, 520).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "crest": {"pos": P(330, 760, 760).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 120},
    "below": {"pos": P(-100, -560, 960).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Heisallours", "membrane": "Hivehall", "cytoplasm": ("Nesting", "layers"), "sky": "Recitals"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Gecko", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
