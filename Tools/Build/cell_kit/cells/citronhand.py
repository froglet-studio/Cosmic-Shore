"""A fingered citron, a lemon that grew into a hand, a great many long yellow fingers closing round the core.

It is counting something. It has got to nineteen.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "citronhand"
SEED = 2819
NAME = "Too Many Fingers"
DESCRIPTION = "It set out to be a lemon. All its friends were being lemons. About half way through it had another idea, and then it had that idea nineteen times. There is no juice in it and there are no pips. There is only finger, all the way down. People put one in a bowl on the piano and the whole house smells of a morning in another country, and visitors sit as far away from it as they politely can. It has never picked anything up. It has only ever been practising. Fly in between any two fingers, round the core, across the palm, and out before it finishes counting."
ORIGIN = {
    "maker": "a citrus tree with a change of heart",
    "today": "a flora fruit hangs still until somebody takes it",
    "needs": "a flora fruit whose long fingers shut slowly round whatever stays inside them, and open again when it leaves",
}
U = W.unit(np.array([-0.04, 0.99, 0.04]))
G = W.unit(np.array([0.73, -0.03, -0.68]) - U * (np.array([0.73, -0.03, -0.68]) @ U))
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


PALM = W.unit(-U * 0.72 - G * 0.62 + S * 0.30)                  # the wrist
H1 = T.round_about(PALM, 0.4)
H2 = np.cross(PALM, H1)


def hand(w, c, k, palm, x, y, skin, tip, n, big=True):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1100) if big else (lambda p: 560 < np.linalg.norm(p) < 1100)
    part = w.part
    for q in range(n):
        ring = 0 if q < n * 0.36 else 1
        m = int(n * 0.36) if ring == 0 else n - int(n * 0.36)
        i = q if ring == 0 else q - int(n * 0.36)
        a = math.tau * (i + 0.5 * ring) / m + 0.10 * math.sin(4 * q)
        d = x * math.cos(a) + y * math.sin(a)
        s = np.cross(palm, d)
        reach = 1.95 + 0.55 * ((q * 0.618) % 1) if ring else 1.25 + 0.5 * ((q * 0.618) % 1)
        R = (640 if ring else 860) + 40 * math.sin(2.1 * q)
        side = 0.34 * math.sin(3.3 * q)
        pts = []
        for t in np.linspace(0, 1, 16):                         # out of the wrist, round, and in at the last joint
            b = 0.30 + reach * t
            r = R * (1 + 0.10 * math.sin(math.pi * t)) - (110 * max(0, t - 0.72) / 0.28 if ring else -40 * t)
            if t < 0.2:
                r = r * (0.92 + 0.4 * t)
            p = palm * math.cos(b) + (d * math.cos(side * t) + s * math.sin(side * t)) * math.sin(b)
            pts.append(c + p * r * k)
        run = [p for p in W.resample(pts, 34 if big else 26) if ok(p) and clear(p, 185)]
        if len(run) < 4:
            continue
        w.part = part + " fingers"
        rad = (92 if ring else 80) * k
        if big:
            T.stem(w, run, lambda t, rad=rad: rad * (1 - 0.30 * t) * (1 + 0.07 * math.sin(26 * t)) * (1 if t < 0.93 else 0.72), 8, 33, skin, thick=8)
            e = run[-1]; o = W.unit(run[-1] - run[-3])
            w.part = part + " tips"
            T.turned(w, e + o * 6, o, lambda t, rad=rad: (rad * 0.62 * math.cos(math.pi / 2 * t) ** 0.7 + 3, 62 * t), 7, 4, tip, thick=13)
            w.part = part + " creases"
            for j in (int(len(run) * 0.42), int(len(run) * 0.70)):
                o = W.unit(run[j + 1] - run[j - 1]); z = T.round_about(o, 0); zz = np.cross(o, z)
                rr = rad * (1 - 0.30 * j / len(run)) + 20
                hoop = [run[j] + (z * math.cos(b) + zz * math.sin(b)) * rr for b in np.linspace(0, math.tau, 13)]
                w.rod([p for p in hoop if np.linalg.norm(p) > 446], 12, 11, rr * 0.5, tip)
        else:
            w.rod(run, rad * 1.6, rad * 1.5, 25, skin, taper=lambda t: 1 - 0.45 * t)
    w.part = part


def build(w):
    leaf_, tip, skin = W.TEAMS
    w.part = "great"
    hand(w, U * 0, 1.0, PALM, H1, H2, skin, tip, 19)
    w.part = "wrist"
    AA = np.linspace(0, math.tau, 21); BB = np.linspace(0.12, 0.66, 6)
    f = lambda a, b: (PALM * math.cos(b) + (H1 * math.cos(a) + H2 * math.sin(a)) * math.sin(b)) * (985 - 150 * (b / 0.66) ** 2)
    T.sheet(w, f, AA, BB, skin, thick=9, skip=lambda i, j: not clear(f(AA[i], BB[j]), 170))
    w.part = "stalk"
    top = PALM * 1000
    w.rod([p for p in W.resample([PALM * 960, PALM * 1090], 28)], 60, 56, 27, leaf_)
    w.part = "branch"
    pts = [P(-920, 260, -380), P(-600, 720, -440), P(0, 1000, -360), P(580, 760, -430), P(920, 300, -390)]
    line = [p for p in W.resample(pts, 38) if 640 < np.linalg.norm(p) < 1098]
    T.stem(w, line, lambda t: 42 - 18 * abs(t - 0.5), 6, 37, leaf_, thick=13)
    for q in range(16):
        c = line[int((0.03 + 0.062 * q) * (len(line) - 1))]
        o = W.unit(U * (0.5 if q % 2 else -0.3) + S * math.cos(2.2 * q) + G * 0.7 * math.sin(2.2 * q))
        if clear(c + o * 160, 240) and np.linalg.norm(c + o * 230) < 1108:
            T.leaf(w, c + o * 46, o, W.unit(U + 0.2 * G), 180, 80, leaf_, fold=0.14, thick=11)
        elif clear(c, 200):
            w.rod([c + U * 30, c + U * 58], 12, 12, 26, tip)
    w.part = "others"                                           # still making up their minds
    for q, (s, u, g, n) in enumerate(((-700, 500, -430, 9), (690, 520, -430, 7), (-880, -40, -240, 11), (890, 0, -230, 5), (-260, 780, -520, 3), (320, 780, -520, 8))):
        c = P(s, u, g)
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 960:
            continue
        palm = W.unit(U * 0.9 + 0.35 * S * math.sin(2 * q))
        x = T.round_about(palm, q)
        hand(w, c, 0.15, palm, x, np.cross(palm, x), skin, tip, n, big=False)
        T.turned(w, c + palm * 70, palm, lambda t: (44 * math.cos(math.pi / 2 * t) ** 0.6 + 4, 76 * t), 7, 4, skin, thick=9)
        w.rod([p for p in W.resample([c + palm * 150, c + U * 210, c + U * 250 - G * 40], 28) if np.linalg.norm(p) < 1108], 14, 13, 27, leaf_)
    w.part = "bowl"                                             # on the piano
    c = P(560, land(560, 470) + 26, 470)
    if clear(c + U * 90, 260):
        T.turned(w, c, U, lambda t: (56 + 120 * t ** 0.55, 100 * t), 16, 5, tip, thick=15)
        hand(w, c + U * 150, 0.15, -U, S, G, skin, tip, 10, big=False)
    w.part = "peel"
    for q in range(20):
        a = 2.39996 * q
        r = 240 + 520 * math.sqrt((q + 0.5) / 20)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 26, g)
        if clear(b, 230):
            o = W.unit(S * math.cos(q) + G * math.sin(q)); z = np.cross(U, o)
            w.rod([b + o * 60 * math.sin(t) + z * 60 * math.cos(t) * (1 + 0.3 * t) + U * 12 * t for t in np.linspace(0, 4.2, 9)], 24, 11, 38, skin, normal=U)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 58, tip, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-90, 330, 1080).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1080, 200, 330).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 930, 470).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(-470, -270, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hands", "membrane": "Inthepalm", "cytoplasm": ("Slicing", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
