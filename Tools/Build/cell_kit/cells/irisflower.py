"""A bearded iris in a wet wood, three petals up round the core and three down.

It has painted lines on it and laid a carpet, in case the bees should miss the door.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "irisflower"
SEED = 2309
NAME = "Follow the Yellow Carpet"
DESCRIPTION = "Three petals go up and three come down, and that is the whole idea, and queens have put it on flags. The ones that come down have a yellow carpet along the middle, and lines painted either side of it, all of them pointing the same way. You could not get lost if you tried. Fly in along a carpet, under the roof, round the core, up inside the three tall ones where the light comes through, and down another carpet and away. Please wipe your feet. That is what it is for."
ORIGIN = {
    "maker": "a ditch with ambitions",
    "today": "a pilot finds the core because it glows",
    "needs": "a flora with lines on it that light up one after another towards the core when a pilot is near",
}
U = W.unit(np.array([-0.04, 0.99, 0.05]))
G = W.unit(np.array([0.71, 0.05, 0.7]) - U * (np.array([0.71, 0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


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



def iris(w, c, k, x, y, z, pet, line, gold, nu=15, nt=24, thick=10, beard=True):
    """An iris about c, k its size, y up; z is the way its first carpet runs."""
    part = w.part
    ok = lambda p: 425 < np.linalg.norm(p) < 1122
    tt = [0, 0.15, 0.35, 0.55, 0.75, 1]
    for q in range(3):
        a = math.tau * q / 3
        o, s = z * math.cos(a) + x * math.sin(a), -z * math.sin(a) + x * math.cos(a)
        rr, uu, ww = [330, 500, 720, 900, 1010, 985], [-400, -210, -60, -90, -270, -560], [80, 130, 215, 300, 320, 150]
        def fall(u, t):
            ruf = 26 * math.sin(6 * t + 5 * u + q) * abs(u) ** 2
            return c + (o * np.interp(t, tt, rr) + y * (np.interp(t, tt, uu) - 70 * u * u * t + ruf) + s * u * np.interp(t, tt, ww) * (1 - 0.0 * t)) * k
        w.part = part + " falls"
        mid = nu // 2
        T.sheet(w, fall, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), lambda i, j: line if j < 0.56 * nt and abs(i - (nu - 2) / 2) > 0.6 and int(abs(i - (nu - 2) / 2)) % 2 == 1 and abs(i - (nu - 2) / 2) < 0.34 * nu + 0 else pet, thick=thick,
                skip=lambda i, j: not ok(fall(-1 + 2 * i / (nu - 1), j / (nt - 1))))
        if beard:
            w.part = part + " carpet"
            for m in range(44):
                t = 0.10 + 0.46 * m / 43
                side = (-1, 0, 1)[m % 3]
                p = fall(0.11 * side, t)
                n = W.unit(np.cross(s, fall(0, t + 0.03) - fall(0, t - 0.03)))
                n = n if n @ y > 0 else -n
                w.rod([p + n * 20, p + n * 56 + s * side * 10, p + n * 92 + s * side * 26], 19, 18, 34, gold)
        a2 = a + math.pi / 3
        o2, s2 = z * math.cos(a2) + x * math.sin(a2), -z * math.sin(a2) + x * math.cos(a2)
        r2, u2, w2 = [330, 480, 620, 640, 500, 170], [-400, -190, 170, 500, 800, 985], [70, 150, 330, 400, 340, 130]
        def stand(u, t):
            ruf = 24 * math.sin(7 * t + 4 * u + q) * u * u
            W_ = np.interp(t, tt, w2)
            R = np.interp(t, tt, r2)
            return c + (o2 * (R - 0.42 * W_ * u * u + ruf) + y * (np.interp(t, tt, u2) - 60 * u * u * t) + s2 * u * W_ * (1 - 0.10 * u * u)) * k
        w.part = part + " standards"
        T.sheet(w, stand, np.linspace(-1, 1, nu + 2 if nu > 9 else nu), np.linspace(0, 1, nt), pet, thick=thick,
                skip=lambda i, j: not ok(stand(-1 + 2 * i / (nu + 1 if nu > 9 else nu - 1), j / (nt - 1))))
    w.part = part


def build(w):
    leaf_, gold, pet = W.TEAMS
    w.part = "iris"
    iris(w, U * 0, 1.0, S, U, G, pet, gold, gold)
    w.part = "stem"
    T.turned(w, -U * 430, -U, lambda t: (np.interp(t, [0, 0.3, 1], [250, 130, 66]), 190 * t), 18, 5, leaf_, thick=13)
    w.rod([U * v for v in np.arange(-650, land(0, 0) - 20, -38)] or [-U * 640, -U * 700], 84, 80, 37, leaf_)
    w.part = "swords"                                           # a fan of them, very upright
    for q in range(21):
        s = -800 + 80 * q
        g = -330 - 170 * abs(math.sin(2.1 * q))
        if q % 5 == 2:
            s, g = s * 0.95, 130 + 60 * math.sin(q)
        b = P(s, land(s, g), g)
        lean = s / 2600 + 0.05 * math.sin(3 * q)
        H = 760 + 330 * abs(math.sin(1.7 * q))
        nor = W.unit(G + 0.25 * math.sin(q) * S)
        sd = W.unit(np.cross(U, nor))
        f = lambda u, t: b + U * H * t + S * lean * H * t * (0.6 + t) + sd * u * 44 * math.sin(math.pi * (0.30 + 0.67 * t)) + nor * 10 * abs(u)
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 20), leaf_, thick=12,
                skip=lambda i, j: not 640 < np.linalg.norm(f(0, j / 19)) < 1115 or not clear(f(0, j / 19), 230))
    w.part = "young"                                            # two younger, and three still rolled up
    for q, (s, u, g, k) in enumerate(((-700, 330, -480, 0.20), (690, 430, -470, 0.18), (330, 760, -620, 0.15))):
        c = P(s, u, g)
        yaw = 0.8 * q
        z = W.unit(G * math.cos(yaw) + S * math.sin(yaw))
        iris(w, c, k, W.unit(np.cross(U, z)), U, z, pet, gold, gold, nu=6, nt=9, thick=11, beard=False)
        w.rod([p for p in W.resample([c - U * 420 * k, P(s * 1.02, (u + land(s, g)) / 2, g * 1.05), P(s, land(s, g), g)], 36) if np.linalg.norm(p) < 1112], 32, 30, 35, leaf_)
    for q, (s, u, g) in enumerate(((-420, 520, -700), (900, 60, -330), (-900, 0, -260))):
        T.turned(w, P(s, u, g), W.unit(U + 0.1 * S * math.sin(q)), lambda t: ((62 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.8) * (1 + 0.12 * math.cos(9 * t)), 250 * t), 11, 9, lambda i, j: leaf_ if j < 3 else pet, thick=11)
        w.rod([p for p in W.resample([P(s, u - 10, g), P(s, land(s, g), g)], 36) if np.linalg.norm(p) < 1112], 28, 26, 35, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900 or foot @ G > 300):
            tree(w, foot, 980, 48, gold, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-480, 330, 960).tolist(), "target": P(0, 90, 0).tolist(), "fov": 122},
    "carpet": {"pos": P(130, 640, 910).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(1060, 230, 260).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "behind": {"pos": P(-300, 420, -980).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Genie", "membrane": "Caravanserai", "cytoplasm": ("Petal", "layers"), "sky": "Tulips"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Dragonfly", "Time"), ("TreeFrog", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
