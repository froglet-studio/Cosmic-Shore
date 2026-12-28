"""One dandelion clock, a round of little parasols on their stalks with the core in the middle of it, and one side already blown away and going off down the wind.

It is about ten past.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "dandelion"
SEED = 3527
NAME = "It Is About Ten Past"
DESCRIPTION = "You pick it, and you hold it up, and you blow. And you count. And however many blows it takes, that is what the time is. That is how it was explained to me. And I had a watch on. I had been given it for my birthday, and it said twenty to four. And I blew, and it was one o'clock. And I thought, well, one of these is wrong. And do you know, I looked at them both. And one of them had been made in a factory, and it ticked. And the other one had grown out of a crack by the bins, on its own, and it was perfectly round, and every bit of it was about to go somewhere. So I put it down as one o'clock. I had my dinner again. Fly in on the side that has gone, round the light, between the stalks, and away down the wind with the others. You may land absolutely anywhere. It will come up."
ORIGIN = {
    "maker": "a crack by the bins, nobody weeding, and one breath",
    "today": "a flora tells nobody the time",
    "needs": "a flora that lets go of everything it has, all in one go",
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
    # every one of these is somebody's chute
    def chute(foot, d, L, k, tag):
        """A seed, its stalk and the parasol on the end of it."""
        x = T.round_about(d, 1.9 * k); y = np.cross(d, x)
        w.part = tag + " seeds"
        for m in range(2):
            p = foot + d * (30 * m)
            if ok(p):
                w.plate(p, x, d, (30 - 8 * m, 24 - 6 * m, 28), second)
        w.part = tag + " stalks"
        run = [foot + d * t for t in np.linspace(66, L - 22, max(3, int(L / 44)))]
        if all(ok(p) for p in run):
            w.rod(run, 13, 13, 40, leaf_)
        w.part = tag + " parasols"
        top = foot + d * L
        for q in range(9):
            b = math.tau * q / 9
            h = x * math.cos(b) + y * math.sin(b)
            for m, (r, up_) in enumerate(((40, 4), (90, 20))):
                p = top + h * r + d * up_
                if ok(p):
                    w.plate(p, W.unit(d - h * 0.3), W.unit(h + d * 0.3), (22 - 6 * m, 9, 46), subject)
    gone = W.unit(P(-0.62, 0.16, 0.77))                         # the side that has been blown on
    for k, d in enumerate(W.fibonacci(118)):
        d = P(*d)
        if d @ gone > 0.70 or d @ U < -0.90:
            continue
        chute(d * 484, d, 250, k, "great")
    w.part = "great crown"                                      # and the little pits where they were
    for k, d in enumerate(W.fibonacci(330)):
        d = P(*d)
        if d @ gone > 0.42 and d @ G < 0.90 and k % 2:
            w.plate(d * 458, d, T.round_about(d, k), (30, 15, 30), second)
    wind = W.unit(P(-0.90, 0.28, 0.02))
    for k in range(27):                                         # one o'clock
        t = (k + 0.5) / 27
        p = gone * 640 + wind * (60 + 560 * t) + U * (330 * math.sin(2.4 * k) * (0.4 + t)) + G * (-520 * t + 260 * math.cos(1.7 * k))
        r = np.linalg.norm(p)
        p = p * min(1, 960 / r) * max(1, 620 / r)
        d = W.unit(U * 0.8 + wind * 0.7 + P(0.35 * math.sin(3.3 * k), 0, 0.35 * math.cos(2.1 * k)))
        if clear(p, 450) and ok(p + d * 190) and p @ W.unit(gone + 0.7 * wind) > 380:
            chute(p, d, 190, k, "gone")
    w.part = "great collar"                                     # folded down out of the way
    for q in range(16):
        a = math.tau * q / 16; o = P(math.cos(a), 0, math.sin(a))
        run = [o * (110 + 330 * math.sin(math.pi * 0.62 * t)) + U * (-486 - 210 * t ** 1.6) for t in np.linspace(0.1, 1, 9)]
        for x, y in zip(run, run[1:]):
            p = (x + y) / 2
            if ok(p):
                w.plate(p, W.unit(np.cross(np.cross(y - x, U), y - x)), W.unit(y - x), (62, 13, np.linalg.norm(y - x) * 0.9), leaf_)
    w.part = "great stem"
    run = [P(30 * math.sin(2 * t), -500 - 420 * t, 0) for t in np.linspace(0, 1, 14)]
    T.stem(w, [p for p in W.resample(run, 40) if ok(p)], lambda t: 64, 10, 40, leaf_, thick=12)
    w.part = "leaves"                                           # lion's teeth, which is what it means
    for q in range(11):
        a = math.tau * (q + 0.5) / 11; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = []
        for t in np.linspace(0, 1, 16):
            r = 190 + 760 * t
            run.append(P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 40 + 150 * math.sin(math.pi * t), r * math.sin(a)))
        for m, (x, y) in enumerate(zip(run, run[1:])):
            p = (x + y) / 2; h = W.unit(y - x); t = m / 15
            if ok(p) and clear(p, 260):
                w.plate(p, U, h, (44, 15, np.linalg.norm(y - x) * 0.94), second)
                wd = 30 + 120 * math.sin(math.pi * min(1, 0.15 + 0.8 * t))
                for z in (-1, 1):
                    if m % 2 == 0 or t > 0.7:
                        e = W.unit(sd * z - h * 0.55)
                        w.plate(p + e * (26 + wd / 2), W.unit(U - 0.2 * sd * z), e, (54, 13, wd), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "gone seeds", "great seeds", "gone parasols", "great parasols")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(260, 60, 1075).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(960, 150, 510).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-250, -430, 985).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Dandelionclock", "membrane": "Onestickplease", "cytoplasm": ("Meadow", "hourglass"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Bee", "Charge"), ("Midge", "Space"), ("Ladybird", "Mass"), ("Wisp", "Time"), ("Butterfly", "Space"))]
HIVES = []
