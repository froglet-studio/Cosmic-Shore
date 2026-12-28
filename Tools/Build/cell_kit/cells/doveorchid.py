"""One dove orchid, a round white flower with a small white dove inside it, wings up, and the core held against its breast.

It is going to be all right.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "doveorchid"
SEED = 3209
NAME = "Everybody Lowers Their Voice"
DESCRIPTION = "It is a tall plain plant and it grows by the road in Panama, and in August it has a row of white flowers on it, round, like cups, like something you would keep an egg in. And people walk past it. And then somebody short, a child usually, looks in. And after that nobody walks past it. They come up one at a time and they bend down, and they look, and they do not say anything, and they go and get somebody else. There is a dove in it. There is one in every one of them. White, about so big, with its wings just up and its head bent, as if you had come in while it was thinking. It has been in there the whole time. Fly in over the lip, under the wing, round the light, and out again as quietly as you can."
ORIGIN = {
    "maker": "a wet August, a roadside, and nobody in a hurry",
    "today": "a flora is the same inside as it is outside",
    "needs": "a flora that keeps something small and calm in the middle of it, and quietens every fauna that looks in",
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
    leaf_, gold, white = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    ax = W.unit(G * 0.94 + U * 0.30)                            # which way the cup is looking
    x = W.unit(U - ax * (U @ ax)); y = np.cross(ax, x)
    w.part = "great cup"                                        # five broad petals, each over the next, one grid a petal
    for q in range(5):
        a0 = math.tau * (q + 0.5) / 5
        us, vs = np.linspace(-1, 1, 14), np.linspace(0.06, 1, 21)
        def f(u, v, a0=a0, q=q):
            a = a0 + u * 0.70 * math.sin(math.pi * (0.10 + 0.72 * v)) ** 0.55
            t = 0.05 + 0.66 * v                                 # from behind the light to the lip
            r = (930 if q % 2 else 890) * math.sin(math.pi * t) ** 0.75
            tip = 1 - 0.10 * u * u * v
            return (x * math.cos(a) + y * math.sin(a)) * r - ax * (800 * math.cos(math.pi * t) * tip)
        T.sheet(w, f, us, vs, lambda i, j: leaf_ if j == 19 or i in (0, 12) else gold, thick=6, skip=lambda i, j, f=f: not ok(f(mid(us, i), mid(vs, j))))
    # the dove
    c0 = -U * 40
    at = lambda s, u, g: c0 + P(s, u, g)
    w.part = "dove head"
    T.turned(w, at(0, 470, 40), W.unit(U * 0.9 + G * 0.45), lambda v: (150 * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.62, 250 * v), 15, 8, white, thick=13)
    w.part = "dove neck"
    T.sheet(w, lambda a, v: at((150 + 330 * v ** 1.5) * math.sin(a), 520 - 260 * v, -40 + (120 + 330 * v ** 1.5) * math.cos(a)), np.linspace(0, math.tau, 25), np.linspace(0, 1, 7), white, thick=13,
            skip=lambda i, j: not ok(at((150 + 330 * mid(np.linspace(0, 1, 7), j) ** 1.5) * math.sin(mid(np.linspace(0, math.tau, 25), i)), 520 - 260 * mid(np.linspace(0, 1, 7), j), -40 + (120 + 330 * mid(np.linspace(0, 1, 7), j) ** 1.5) * math.cos(mid(np.linspace(0, math.tau, 25), i)))))
    w.part = "dove beak"
    b = at(0, 610, 235)
    T.stem(w, W.resample([b, b + G * 60 - U * 40, b + G * 84 - U * 110], 28), lambda t: 42 - 32 * t, 7, 27, gold, thick=12)
    for m in (-1, 1):
        w.part = "dove eyes"
        w.plate(at(m * 128, 640, 160), W.unit(S * m + 0.6 * G), U, (46, 16, 46), gold)
        w.part = "dove wings"                                   # just up
        us, vs = np.linspace(0, 1, 9), np.linspace(0, 1, 19)
        def g(u, v, m=m):                                       # v out along the arm, u down the feathers
            s = 210 + 560 * v ** 0.9
            top = 330 + 400 * math.sin(math.pi / 2 * min(1, 1.25 * v)) - 130 * max(0, v - 0.8) / 0.2
            deep = 640 * math.sin(math.pi * (0.22 + 0.70 * v)) ** 0.7 * (1 + 0.10 * (1 if int(v * 18) % 3 == 0 else 0) * u)
            return at(m * (s + 70 * u * v), top - deep * u, 60 + 250 * math.sin(math.pi * 0.8 * v) - 190 * u)
        T.sheet(w, g, us, vs, lambda i, j: gold if i == 2 else white, thick=13, skip=lambda i, j, g=g: not ok(g(mid(us, i), mid(vs, j))))
    w.part = "dove tail"
    for j in range(7):
        a = (j - 3) * 0.20
        d = W.unit(-U * math.cos(a) + S * math.sin(a) + 0.35 * G)
        b = at(0, -400, 60) + d * 130
        if ok(b + d * 100):
            T.leaf(w, b, d, G, 300, 64, white, fold=0.1, thick=15)
    first(w, "dove head", "dove neck", "dove beak", "dove eyes", "dove wings", "dove tail")
    w.part = "stalk"                                            # and more of them, up the stem, each with somebody in
    stem = [P(-560 + 60 * math.sin(3 * t), -760 + 1500 * t, -640 + 40 * math.sin(2 * t)) for t in np.linspace(0, 1, 40)]
    stem = [p for p in W.resample(stem, 36) if 560 < np.linalg.norm(p) < 1100 and clear(p, 250)]
    T.stem(w, stem, lambda t: 40 - 14 * t, 8, 35, leaf_, thick=16)
    for q, (s, u, g, k) in enumerate(((-800, 330, -60, 0.21), (-860, -60, -260, 0.22), (-640, 640, -300, 0.19), (780, 360, -80, 0.21), (870, -90, -240, 0.22), (560, 700, -280, 0.20), (160, 560, -800, 0.21), (-740, -330, 430, 0.15), (760, -350, 420, 0.15))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 960:
            continue
        w.part = "others"
        a2 = W.unit(G - 0.4 * W.unit(c) + 0.15 * U)
        T.turned(w, c - a2 * 720 * k, a2, lambda v: (900 * k * math.sin(math.pi * (0.08 + 0.60 * v)) ** 0.7, 1150 * k * v), 9, 4, gold, thick=7)
        s2 = W.unit(np.cross(U, a2)); u2 = np.cross(a2, s2)
        w.part = "others doves"
        w.plate(c + a2 * 200 * k, a2, u2, (230 * k, 15, 560 * k), white)
        for m in (-1, 1):
            w.plate(c + a2 * 250 * k + (s2 * m * 330 + u2 * 190) * k, a2, W.unit(s2 * m + 0.8 * u2), (240 * k, 13, 430 * k), white)
        w.part = "others stems"
        foot = P(s * 0.97, max(land(s * 0.97, g * 0.97), u - 600), g * 0.97)
        run = [p for p in W.resample([c - a2 * 760 * k, (c + foot) / 2 - a2 * 200 * k, foot], 56) if 540 < np.linalg.norm(p) < 1105]
        if len(run) > 2:
            w.rod(run, 15, 14, 54, leaf_)
    w.part = "blades"                                           # tall pleated leaves, like a church
    for i in range(12):
        a = math.tau * i / 12 + 0.12
        s, g = 900 * math.cos(a), 820 * math.sin(a)
        if g > 200:
            continue
        b = P(s, land(s, g), g)
        L = min(700, math.sqrt(max(0, 1090 ** 2 - s * s - g * g)) - land(s, g))
        if clear(b + U * 300, 300) and L > 200:
            T.leaf(w, b, W.unit(U + 0.05 * S * math.cos(a)), W.unit(-P(s, 0, g)), L, 120, leaf_, fold=0.25, thick=12)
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
    "whole": {"pos": P(-40, 210, 1095).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, 260, 850).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-360, 860, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -240, 1050).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Inthepalm", "cytoplasm": ("Sweethearts", "even"), "sky": "Skeps"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Wisp", "Time"), ("MoonMoth", "Mass"), ("Wisp", "Mass"), ("Quetzal", "Time"), ("Butterfly", "Charge"))]
HIVES = []
