"""One monkey pot, a wooden urn with its lid off, and a monkey on the rim with one arm in it up to the shoulder, holding the core.

It can have the nut or it can have the arm.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "monkeypot"
SEED = 3433
NAME = "Let Go of the Nut"
DESCRIPTION = "It is a pot. It is made of wood, it grows on a tree, and it has a lid. And when it is ready the lid comes off, all by itself, and falls in the river. And inside there are nuts, and they are very good nuts, they are better than Brazils. And a monkey comes along and puts a hand in. And it gets hold of a nut. And it makes a fist. And now the hand will not come out. You see the difficulty. The hole is big enough for a hand, and it is not big enough for a hand with a nut in it. And all the monkey has to do is let go. That is all. It knows that, I think, at the back of its mind. It has been there since Wednesday. There is a proverb about it, that an old monkey does not put its hand in a pot, and I have looked, and there is one in there now with a white beard. Fly in over the rim, down past the arm, round the light, and out through the crack. Do not try to help."
ORIGIN = {
    "maker": "a tall tree by a brown river, a hard lid, and a monkey with a good grip",
    "today": "a flora throws its seed as far as it can",
    "needs": "a flora that puts its seed in a jar, and lets somebody else learn about jars",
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
    X = W.unit(G * 0.62 + U * 0.78)                             # the way the mouth looks
    Y = W.unit(U - X * (U @ X)); Z = np.cross(X, Y)
    Q = lambda a, r, h: X * h + (Y * math.cos(a) + Z * math.sin(a)) * r
    A, V = np.linspace(0, math.tau, 49), np.linspace(0.02, 1, 25)
    prof = lambda v: (700 * math.sin(math.pi * (0.02 + 0.74 * v)) ** 0.62, -650 + 1080 * v)
    f = lambda a, v: Q(a, prof(v)[0] * (1 + 0.012 * math.cos(8 * a)), prof(v)[1])
    crack = lambda a, v: abs((a - 4.3 - 0.25 * math.sin(7 * v) + math.pi) % math.tau - math.pi) < 0.05 + 0.34 * max(0, v - 0.35) or abs((a - 1.4 + math.pi) % math.tau - math.pi) < 0.20 and 0.25 < v < 0.55
    w.part = "great pot"
    T.sheet(w, f, A, V, subject, thick=13, skip=lambda i, j: crack(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great band"                                       # the rim, and the scar where the lid was
    for r_, h, wd in ((560, 462, 44), (742, 60, 36)):
        run = [Q(a, r_, h) for a in np.linspace(0, math.tau, 100)]
        w.rod([p for p in run if ok(p)], wd, 32, 34, second, normal=X)
    w.part = "great lid"                                        # it has got as far as this
    c = P(570, -590, 470); o = W.unit(P(-0.55, 0.62, 0.55))
    T.turned(w, c - o * 40, o, lambda v: (236 * (1 - v ** 3) + 8, 100 * v), 22, 5, second, thick=13)
    T.turned(w, c - o * 160, o, lambda v: (80 + 90 * v, 104 * v), 12, 3, subject, thick=13)
    w.part = "great nuts"                                       # very good nuts
    for q in range(11):
        a = math.tau * q / 11 + 0.2
        if abs((a - 4.3 + math.pi) % math.tau - math.pi) < 0.3:
            continue
        run = [Q(a + 0.10 * math.sin(3 * t), 470 + 74 * math.sin(math.pi * t), -330 + 430 * t) for t in np.linspace(0, 1, 9)]
        run = [p for p in run if 480 < np.linalg.norm(p)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 40 * math.sin(math.pi * (0.14 + 0.72 * t)) ** 0.7, 7, 44, leaf_, thick=11)
    # the monkey, who has been there since Wednesday
    hd = P(-60, 838, -40)
    look = W.unit(P(0.05, -0.30, 1.0)); top = W.unit(U - look * (U @ look)); sd = np.cross(top, look)
    w.part = "great head"
    T.turned(w, hd - top * 165, top, lambda v: (178 * math.sin(math.pi * (0.06 + 0.88 * v)) ** 0.75, 330 * v), 17, 9, second, thick=13)
    w.part = "great face"                                       # pale, and thinking
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = i * 38, j * 38 - 12
            if (x / 135) ** 2 + (y / 130) ** 2 > 1 or (abs(i) in (1, 2) and j == 1):
                continue
            p = hd + sd * x + top * y + look * (205 - 0.0016 * (x * x + y * y))
            w.plate(p, look, top, (34, 18, 34), subject)
    w.part = "great eyes"
    for z in (-1, 1):
        w.plate(hd + sd * z * 58 + top * 26 + look * 214, look, top, (58, 26, 34), leaf_)
        w.part = "great ears"
        e = hd + sd * z * 232 + top * 30
        for k in range(9):
            b = math.tau * k / 9
            h = sd * z * math.cos(b) + top * math.sin(b)
            w.plate(e + h * 52, look, h, (34, 18, 44), second)
        w.plate(e, look, top, (52, 18, 52), subject)
        w.part = "great eyes"
    w.plate(hd - top * 74 + look * 226, look, sd, (22, 22, 96), leaf_)
    w.part = "great body"
    bod = [hd - top * 170 + P(-60 * t, -60 * t, -330 * t) + P(-60, -230, -120) * t * t for t in np.linspace(0.05, 1, 12)]
    bod = [p for p in bod if ok(p)]
    if len(bod) > 3:
        T.stem(w, bod, lambda t: 120 + 50 * math.sin(math.pi * t), 12, 42, second, thick=13)
    w.part = "great arms"                                       # one in the pot, up to the shoulder; one on the rim, for purchase
    a1 = [P(-170, 720, -60), P(-420, 760, 160), P(-520, 610, 330), P(-470, 380, 330), P(-380, 200, 260), P(-330, 60, 330)]
    a2 = [P(90, 720, -80), P(330, 780, 60), P(470, 700, 200), P(500, 560, 300)]
    for run in (a1, a2):
        run = [p for p in W.resample(run, 38) if ok(p)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 56 - 14 * t, 8, 40, second, thick=12)
        e = run[-1]
        for k in range(4):                                      # it will not let go
            h = W.unit(W.unit(run[-1] - run[-3]) + sd * (k - 1.5) * 0.45)
            if 440 < np.linalg.norm(e + h * 62):
                w.plate(e + h * 66 + sd * (k - 1.5) * 8, look, h, (24, 24, 78), subject)
    w.part = "great tail"
    run = [P(-120 + 700 * t + 90 * math.sin(6 * t), 560 + 130 * math.sin(3 * t), -520 - 180 * math.sin(2.6 * t)) + (S * math.cos(9 * t) + U * math.sin(9 * t)) * 150 * max(0, t - 0.55) for t in np.linspace(0, 1, 60)]
    run = [p for p in W.resample(run, 38) if ok(p)]
    if len(run) > 4:
        T.stem(w, run, lambda t: 34 - 10 * t, 7, 38, second, thick=11)
    w.part = "great leaves"
    for q in range(8):
        a = -math.pi / 2 + (q - 3.5) * 0.40
        c = P(880 * math.cos(a), -160 + 150 * (q % 3), 880 * math.sin(a))
        for z in range(4):
            h = W.unit(T.round_about(U, z * 1.571 + q) - U * 0.25)
            if clear(c + h * 200, 300) and ok(c + h * 270) and ok(c + h * 40):
                T.leaf(w, c + h * 40, h, W.unit(U + h * 0.35), 240, 88, leaf_, fold=0.25, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great face", "great eyes", "great ears", "great head", "great arms", "great band")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 250, 1084).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-850, 230, 670).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 860, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -400, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Ascent", "cytoplasm": ("Sherd", "clumps"), "sky": "Candlelight"}
FLORA = [
    {"species": "Monstera", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Time"), ("Squirrel", "Mass"), ("Butterfly", "Charge"), ("TreeFrog", "Space"), ("Wisp", "Mass"), ("Ant", "Charge"))]
HIVES = []
