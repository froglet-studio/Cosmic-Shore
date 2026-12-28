"""One century plant, a great rosette of grey blades with teeth down the sides closing round the core, and the mast it has put up at last, thirty feet of it, with plates of flowers all the way to the top.

It has been saving up.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "agave"
SEED = 3539
NAME = "It Has Been Saving Up"
DESCRIPTION = "It has been in that pot since before the war. Nobody has ever seen it do anything. It just sits there, with its elbows out, and it is sharp, and you have to go round it with the shopping. Forty years. And then one Tuesday it puts up a pole. And it does not stop. It is doing six inches a day, and you can hear it, and it goes up past the kitchen and past the bathroom and past the roof, and there it opens, right at the top, about ten thousand flowers. On plates, like a tea at a hotel. And every bat for miles comes. And that is that, it has spent the lot. The whole plant goes flat and grey and falls over. And you think, what a shame. And I thought about it, and I do not know that it is. I should quite like to go like that. Fly in between the blades, round the light, up the pole, and stop at every plate."
ORIGIN = {
    "maker": "a gravel yard in the sun, forty quiet years, and one good summer",
    "today": "a flora flowers every year, a bit",
    "needs": "a flora that does it once, and does it properly",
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
    def blade(a, reach, lift, L, wd, curl, tag):
        """One of them, guttered, with teeth."""
        o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        us, vs = np.linspace(-1, 1, 6), np.linspace(0, 1, max(9, int(L / 58)))
        spine = lambda v: o * (190 + reach * math.sin(math.pi / 2 * v) ** (0.9)) + U * (-660 + lift * v ** 1.25 - curl * v ** 4)
        wide = lambda v: wd * (0.62 + 0.85 * v) * (1 - v ** 3) ** 0.8 + 6
        def f(u, v):
            p = spine(v)
            return p + sd * u * wide(v) + (U * 0.6 - o * 0.6) * (wide(v) * 0.42 * u * u)
        w.part = tag + " blades"
        T.sheet(w, f, us, vs, lambda i, j: second, thick=10, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))) or not clear(f(mid(us, i), mid(vs, j)), 250))
        w.part = tag + " teeth"                                 # you have to go round it with the shopping
        for v in np.linspace(0.12, 0.93, max(5, int(L / 96))):
            for z in (-1, 1):
                h = W.unit(sd * z + (spine(min(1, v + 0.05)) - spine(v)) / 300)
                p = f(z, v) + h * 26
                if ok(p) and clear(p, 250):
                    w.plate(p, W.unit(np.cross(h, sd * z + U)) if abs(h @ U) > 0.05 else U, h, (26, 14, 40), subject)
        w.part = tag + " spines"
        h = W.unit(spine(1.0) - spine(0.94))
        for m in range(3):
            p = spine(1.0) + h * (26 + 34 * m)
            if ok(p) and clear(p, 250):
                w.plate(p, sd, h, (26 - 7 * m, 26 - 7 * m, 32), subject)
    for q in range(9):                                          # the old ones, with their elbows out
        blade(math.pi / 2 + math.tau * (q + 0.5) / 9, 780, 330, 900, 92, 330, "outer")
    for q in range(8):
        blade(math.pi / 2 + math.tau * (q + 0.5) / 8, 610, 900, 1100, 96, 60, "middle")
    for q in range(6):
        a = math.pi / 2 + math.tau * (q + 0.5) / 6
        blade(a, 400, 1190, 1250, 92, -10, "inner")
    w.part = "great mast"                                       # and one Tuesday
    base, tip = P(-60, -560, -600), P(-330, 985, -340)
    line = lambda t: base + (tip - base) * t + P(0, 0, -60 * math.sin(math.pi * t))
    run = [p for p in W.resample([line(t) for t in np.linspace(0, 1, 50)], 42) if ok(p)]
    T.stem(w, run, lambda t: 74 - 44 * t, 10, 42, leaf_, thick=13)
    w.part = "great scales"
    for k in range(18):
        t = 0.10 + 0.40 * k / 18; b = k * W.GOLDEN; h = P(math.cos(b), 0, math.sin(b)); p = line(t) + h * 84
        if ok(p):
            w.plate(p, W.unit(h - U * 0.2), U, (56, 14, 96), leaf_)
    for k in range(15):                                         # and then a tea at a hotel
        t = 0.54 + 0.46 * k / 14; b = 2.4 * k; h = P(math.cos(b), 0.30, math.sin(b)); L = 330 * (1.08 - t) ** 0.75 + 40
        a0 = line(t); c = a0 + W.unit(h) * L
        c = c * min(1, 1050 / np.linalg.norm(c))
        w.part = "great arms"
        arm = [a0 + (c - a0) * s - U * 40 * math.sin(math.pi * s) for s in np.linspace(0.2, 1, 8)]
        arm = [p for p in W.resample(arm, 34) if ok(p)]
        if len(arm) > 2:
            w.rod(arm, 22, 22, 32, leaf_)
        w.part = "great plates"
        R_ = 130 * (1.25 - 0.55 * t)
        for i in range(19):
            r = R_ * math.sqrt((i + 0.4) / 19); g_ = i * W.GOLDEN
            p = c + P(r * math.cos(g_), 24 + 16 * math.cos(3 * i), r * math.sin(g_))
            if ok(p):
                w.plate(p, W.unit(U + 0.5 * P(math.cos(g_), 0, math.sin(g_)) * r / R_), T.round_about(U, i), (42, 34, 42), subject)
                if i % 3 == 0 and ok(p + U * 46):
                    w.plate(p + U * 44, S, U, (10, 10, 46), subject)
    w.part = "stones"
    for i in range(130):
        a, r = i * W.GOLDEN, 1040 * math.sqrt((i + 0.5) / 130)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 36, g_)
        if ok(p) and clear(p, 230):
            z = 34 + 50 * ((i * 0.7549) % 1)
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, 1.9 * i)), T.round_about(U, i), (z, 26, z * 1.2), leaf_ if i % 3 else second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great plates", "great arms", "great mast")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 330, 1056).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-860, 240, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -300, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cactus", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Spore", "streams"), "sky": "Tyrants"}
FLORA = [
    {"species": "BarrelCactus", "element": "Mass", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.4},
    {"species": "Lithops", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Charge"), ("Hummingbird", "Space"), ("Gecko", "Mass"), ("Jerboa", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"))]
HIVES = []
