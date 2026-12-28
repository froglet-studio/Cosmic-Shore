"""One moth orchid on a windowsill, broad as a door, with the core held in its lip and the rest of the spray coming after it.

One ice cube, on Sundays.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "mothorchid"
SEED = 3301
NAME = "One Ice Cube on Sundays"
DESCRIPTION = "It came from a supermarket. It was by the till, in cellophane, and it had been reduced. She did not want an orchid. It is on the windowsill now, and it has a stick up its back, and a clip, and a card that came with it that says one ice cube on Sundays. One. That is what it lives on. So on Sundays she goes and she gets it an ice cube, and she puts it on the bark, and stands there. It has never said anything. It has been in flower for seven months. It just hangs there in the light with its wings out, all the way along the stem, like something that came to the window one night and could not think of a reason to go. She talks to it a bit. She has told it nearly everything. And it is a very odd thing, but lately, if she is late, it leans. Fly in under the wing, round the light, over the lip, and up along the stem past the buds. Mind the ice."
ORIGIN = {
    "maker": "a shelf by a till, a north window, and somebody to talk to",
    "today": "a flora flowers and then it is finished",
    "needs": "a flora that stays open for as long as something keeps coming back to it",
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
    leaf_, lip_, white = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def flower(c, fw, k, part, nu, nv, big):
        sd = W.unit(np.cross(U, fw)); up = np.cross(fw, sd)
        at = lambda s, u, g: c + (sd * s + up * u + fw * g) * k
        # three sepals behind, two great petals before them
        for q, (a0, wide, L) in enumerate(((90, 0.40, 1010), (215, 0.40, 960), (325, 0.40, 960), (12, 0.72, 1040), (168, 0.72, 1040))):
            pet = q > 2
            us, vs = np.linspace(-1, 1, (nu + 4 if pet else nu - 4) + 1), np.linspace(0, 1, nv + 1)
            def f(u, v, a0=a0, wide=wide, L=L, pet=pet):
                a = math.radians(a0) + u * wide * (math.sin(math.pi * (0.22 + 0.62 * v)) ** 0.7 if pet else math.sin(math.pi * (0.20 + 0.66 * v)) ** 0.8)
                r = (460 if big else 60) + (L - (460 if big else 60)) * v * (1 - 0.13 * u * u)
                z = (70 if pet else -90) + (150 if pet else 60) * math.sin(math.pi * 0.8 * v) - (150 if pet else 60) * u * u * v
                return at(r * math.cos(a), r * math.sin(a), z)
            w.part = part + (" petals" if pet else " sepals")
            T.sheet(w, f, us, vs, (white if pet else leaf_) if big else white, thick=12, skip=lambda i, j, f=f: not ok(f(mid(us, i), mid(vs, j))))
            if big and pet:
                w.part = part + " veins"
                for u in (-0.72, -0.45, -0.18, 0.09, 0.36, 0.63):
                    run = [f(u, v) + fw * 36 for v in np.linspace(0.05, 0.62 + 0.14 * math.cos(5 * u), 9)]
                    run = [p for p in W.resample(run, 40) if ok(p)]
                    if len(run) > 2:
                        w.rod(run, 14, 14, 38, lip_, normal=fw)
        return at
    fw = W.unit(G + 0.10 * U)
    at = flower(P(0, 0, 0), fw, 1.0, "great", 14, 13, True)
    w.part = "great lip"                                        # a cup with two arms to it, a tongue, and two curled whiskers
    for m in (-1, 1):
        us, vs = np.linspace(0, 1, 11), np.linspace(0, 1, 9)
        g_ = lambda u, v, m=m: at(m * (470 + 60 * v) * math.cos(-1.45 + 1.35 * u), (500 + 20 * v) * math.sin(-1.45 + 1.35 * u) , 60 + 420 * v * (0.6 + 0.4 * math.sin(math.pi * u)))
        T.sheet(w, g_, us, vs, lip_, thick=13, skip=lambda i, j, g_=g_: not ok(g_(mid(us, i), mid(vs, j))))
    us, vs = np.linspace(-1, 1, 9), np.linspace(0, 1, 13)
    g_ = lambda u, v: at(u * (60 + 230 * math.sin(math.pi * min(1, 0.15 + 0.85 * v)) ** 1.3), -500 - 330 * v, 220 + 330 * math.sin(1.9 * v) + 40 * u * u)
    T.sheet(w, g_, us, vs, lambda i, j: lip_, thick=13, skip=lambda i, j: not ok(g_(mid(us, i), mid(vs, j))))
    w.part = "great whiskers"
    for m in (-1, 1):
        run = [at(m * (60 + 200 * math.sin(2.6 * t) + 60 * t), -850 - 90 * math.sin(3 * t), 520 - 60 * t + 70 * math.cos(4 * t)) for t in np.linspace(0, 1, 16)]
        run = [p for p in W.resample(run, 28) if ok(p)]
        if len(run) > 2:
            w.rod(run, 18, 16, 27, lip_)
    w.part = "great column"                                     # the little hooded person in the middle
    T.turned(w, at(0, 440, 130), W.unit(fw + 0.35 * U), lambda v: (110 * math.sin(math.pi * (0.12 + 0.72 * v)) ** 0.8, 250 * v), 13, 6, white, thick=12)
    w.part = "great stem"                                       # over from behind, in one long bow
    bow = [P(860 * math.sin(2.5 * t - 0.45), -640 + 1620 * math.sin(1.85 * t) ** 1.1 if t > 0 else -640, -720 + 90 * math.sin(3 * t)) for t in np.linspace(0, 1, 40)]
    bow = [p * min(1, 1010 / np.linalg.norm(p)) for p in bow]
    bow = [p for p in W.resample(bow, 34) if ok(p) and np.linalg.norm(p) > 560]
    T.stem(w, bow, lambda t: 40 - 18 * t, 8, 33, leaf_, thick=13)
    n = len(bow)
    for z, frac in enumerate((0.34, 0.48, 0.62, 0.76)):         # those behind it
        p = bow[int(frac * n)]
        c = p + W.unit(-p + G * 500) * 120 - U * 60
        if clear(c, 380) and 700 < np.linalg.norm(c) < 960:
            flower(c, W.unit(G + 0.25 * W.unit(-c) + S * 0.3 * (-1) ** z), 0.19, "spray", 8, 5, False)
            w.part = "spray lips"
            w.plate(c + G * 40 - U * 26, G, U, (62, 40, 84), lip_)
    w.part = "buds"
    for frac in (0.84, 0.89, 0.94, 0.985):
        p = bow[min(n - 1, int(frac * n))]
        d = W.unit(G * 0.6 - U)
        r = 70 * (1.25 - frac) * 2.4
        if np.linalg.norm(p + d * 3 * r) < 1100:
            T.turned(w, p + d * 26, d, lambda v, r=r: (r * math.sin(math.pi * (0.08 + 0.86 * v)) ** 0.8, 2.6 * r * v), 9, 5, white, thick=11)
    w.part = "stick"
    base = bow[0]
    run = [p for p in W.resample([base + S * 46 - U * 100, base + S * 46 + U * 900], 52) if 600 < np.linalg.norm(p) < 1100]
    w.rod(run, 20, 20, 50, lip_)
    w.part = "pot"
    b = P(base @ S, -900, base @ G + 40)
    b = b * min(1, 960 / np.linalg.norm(b))
    T.turned(w, b, U, lambda v: (190 + 60 * v, 260 * v), 20, 6, lip_, thick=13)
    w.part = "pot leaves"
    for j in range(6):
        o = T.round_about(U, math.tau * j / 6 + 0.4)
        q = b + U * 270 + o * 70
        if ok(q + o * 330) and np.linalg.norm(q) < 1080:
            T.leaf(w, q, W.unit(o + 0.40 * U), U, 420, 130, leaf_, fold=0.3, thick=13)
    w.part = "ice"                                              # it is Sunday
    for p in (P(560, land(560, 380) + 120, 380), P(-120, -700, 520)):
        for a_, b_, e in ((S, U, 1), (S, U, -1), (U, G, 1), (U, G, -1), (G, S, 1), (G, S, -1)):
            if clear(p, 260):
                w.plate(p + a_ * e * 62, a_, b_, (96, 11, 96), white)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great lip", "great column", "great veins", "great whiskers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 90, 1112).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 160, 690).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 780, 610).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -480, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itislovelyout", "membrane": "Butterflies", "cytoplasm": ("Hoverby", "layers"), "sky": "Nextcounty"}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Clubmoss", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Mass"), ("MoonMoth", "Time"), ("OrchidMantis", "Space"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Beetle", "Charge"))]
HIVES = []
