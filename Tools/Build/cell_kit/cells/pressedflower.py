"""One heavy book fallen open, with a pressed flower on the left-hand page and the brown shape of it on the right, and the core between the pages.

There is a bus ticket in there as well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "pressedflower"
SEED = 3637
NAME = "Page Two Hundred and Six"
DESCRIPTION = "It was a dictionary. And I was after a word, and it fell open by itself, and it was not at the word. It was at page two hundred and six. And there was a flower in it. It was as flat as a stamp, and it had gone the colour of tea. And on the other page there was another one, only that one was not there, it was just where it had been leaning. They had been looking at each other in the dark for sixty years. And there was a bus ticket. A number nine. And there was not a name on it, or a date. But somebody had got off a bus, one day, and picked that. And had not wanted it to stop. And had looked round for the heaviest thing in the house. And I never told anybody. I put it back, and I was careful. I still do not know how to spell the word. Fly in between the pages, round the light, along the lines, and out over the top. Shut it gently."
ORIGIN = {
    "maker": "one particular afternoon, a number nine bus, and the heaviest book in the house",
    "today": "a flora is over by the weekend",
    "needs": "a flora that somebody could not bear to see the end of",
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
    tilt = 0.42
    def turn(p):                                                # it is leaning back a bit
        c_, s_ = math.cos(tilt), math.sin(tilt); return P(p[0], p[1] * c_ + p[2] * s_, -p[1] * s_ + p[2] * c_)
    raw = lambda *x: np.array(x, float)
    gut = 640
    def page(z, u, v, k=0.0):                                   # u from the fold to the edge, v up it
        x = 40 + 880 * u; d = -gut + 700 * u ** 1.12 + 90 * math.sin(math.pi * u) * -1
        t = 1.12 * 700 * u ** 0.12 / 880 - 90 * math.pi * math.cos(math.pi * u) / 880; n_ = W.unit(raw(-z * t, 0, 1))
        return turn(raw(z * x, -560 + 1120 * v, d) + n_ * k), turn(n_), W.unit(turn(raw(z, 0, t)))
    us, vs = np.linspace(0, 1, 18), np.linspace(0, 1, 21)
    for z in (-1, 1):
        w.part = "great pages"
        T.sheet(w, lambda u, v: page(z, u, v)[0], us, vs, second, thick=7, skip=lambda i, j: not ok(page(z, mid(us, i), mid(vs, j))[0]))
        w.part = "great under pages"                            # there are nine hundred more
        for lay in (1, 2, 3):
            for v in (0.0, 1.0):
                for i in range(20):
                    p, n_, t_ = page(z, (i + 0.5) / 20, v, -26 * lay)
                    if ok(p):
                        w.plate(p, n_, t_, (22, 9, 42), second)
            for j in range(24):
                p, n_, t_ = page(z, 1.0, (j + 0.5) / 24, -26 * lay)
                if ok(p):
                    w.plate(p, n_, turn(raw(0, 1, 0)), (22, 9, 44), second)
        w.part = "great cover"
        for i in range(10):
            for j in range(12):
                p, n_, t_ = page(z, (i + 0.5) / 9.6, (j + 0.5) / 12 * 1.06 - 0.03, -112)
                if ok(p):
                    w.plate(p, n_, turn(raw(0, 1, 0)), (90, 4, 96), leaf_)
        w.part = "great lines"                                  # the word is not on here
        for j in range(19):
            v = 0.90 - 0.045 * j; u = 0.10
            for i in range(13):
                L = 0.030 + 0.034 * abs(math.sin(3.1 * i + 1.7 * j)); m_ = u + L / 2; u += L + 0.016
                if m_ > 0.93 or ((m_ - 0.52) / 0.46) ** 2 + ((v - 0.50) / 0.44) ** 2 < 1:
                    continue
                p, n_, t_ = page(z, m_, v, 22)
                if ok(p):
                    w.plate(p, n_, t_, (13, 9, L * 1050), leaf_)
    def flower(z, k, thick, dom, eye, stem, tag):
        """As flat as a stamp."""
        def at(x, y, kk=0.0):
            p, n_, t_ = page(z, 0.52 + x / 960, 0.58 + y / 1120, k + kk); return p, n_, t_ * 1.0, turn(raw(0, 1, 0))
        for q in range(7):
            b = math.tau * q / 7 + 0.35 + 0.10 * math.sin(3 * q); L = 215 + 26 * math.sin(2.3 * q)
            w.part = tag + " petals"
            for m in range(5):
                r = 58 + (L - 40) * (m + 0.5) / 5; wd = 30 + 74 * math.sin(math.pi * (0.16 + 0.70 * (m + 0.5) / 5))
                for s in ((-0.25, 0.25) if wd > 62 else (0,)):
                    x, y = r * math.cos(b) - s * wd * math.sin(b), r * math.sin(b) + s * wd * math.cos(b)
                    p, n_, t_, u_ = at(x, y, 14 * (q % 2)); h = W.unit(t_ * math.cos(b) + u_ * math.sin(b))
                    if ok(p):
                        w.plate(p, n_, h, (wd * (0.47 if s else 0.92), thick, (L - 40) / 5 * 0.92), dom)
        w.part = tag + " eye"
        for i in range(17):
            r = 46 * math.sqrt((i + 0.3) / 17); a = i * W.GOLDEN; p, n_, t_, u_ = at(r * math.cos(a), r * math.sin(a), 26)
            w.plate(p, n_, t_, (20, thick * 1.4, 20), eye)
        w.part = tag + " stalk"
        pts = [at(-36 * math.sin(2.6 * t) , -60 - 470 * t) for t in np.linspace(0.22, 1, 14)]
        for (x, n_, _, _), (y, _, _, _) in zip(pts, pts[1:]):
            if ok((x + y) / 2):
                w.plate((x + y) / 2, n_, W.unit(y - x), (22, thick, np.linalg.norm(y - x) * 0.92), stem)
        for s, y0 in ((-1, -330), (1, -400)):
            for m in range(4):
                p, n_, t_, u_ = at(s * (44 + 46 * m), y0 + 34 * m); h = W.unit(t_ * s + u_ * 0.75)
                if ok(p):
                    w.plate(p, n_, h, (24 + 34 * math.sin(math.pi * (m + 0.7) / 4.4), thick, 52), stem)
    flower(1, 50, 42, subject, leaf_, leaf_, "great flower")
    flower(-1, 24, 9, leaf_, leaf_, leaf_, "great stain")       # only that one was not there
    w.part = "great ticket"                                     # a number nine
    for i in range(3):
        for j in range(2):
            p, n_, t_ = page(-1, 0.80 + 0.055 * i, 0.10 + 0.055 * j, 40)
            if ok(p):
                w.plate(p, W.unit(n_ + 0.1 * t_), W.unit(t_ + 0.25 * turn(raw(0, 1, 0))), (56, 28, 50), subject)
    w.part = "great ribbon"
    run = [turn(raw(30 * math.sin(5 * t), 600 - 1290 * t, -gut + 46 + 70 * math.sin(math.pi * t) * 0 + 260 * max(0, t - 0.86))) for t in np.linspace(0, 1, 40)]
    for x, y in zip(run, run[1:]):
        if ok((x + y) / 2):
            w.plate((x + y) / 2, turn(raw(0, 0, 1)), W.unit(y - x), (40, 20, np.linalg.norm(y - x) * 0.94), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great flower eye", "great flower petals", "great flower stalk", "great ticket", "great stain eye", "great stain petals", "great ribbon")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 960, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-420, 500, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(0, 650, 890).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(280, -330, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Bookstacks", "cytoplasm": ("Reading", "streams"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silverfish", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Midge", "Charge"))]
HIVES = []
