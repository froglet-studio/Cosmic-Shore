"""One buttercup, five wide shining petals round the core, held up under somebody small who has their chin in the air, and a patch of yellow light on the chin.

Everybody likes butter. That is not the point.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "likebutter"
SEED = 3643
NAME = "Do You Like Butter"
DESCRIPTION = "You have to sit still, and put your chin up. And somebody gets a buttercup, and holds it underneath, and you can feel them breathing. And they have a look. And there is a yellow light on you. And that means you like butter. And I used to lie awake. I thought, how does it know? I had only had it on toast. And they have found out, now. It is the petal, it has got a sort of a mirror in it, with air behind, there is hardly another flower that does it. It throws the sun straight back up. It is for the bees. It says, over here. And it says it to everybody, it does not mind whether you are a bee. But you did not want to know about the mirror. You wanted somebody to come that close, and look at you that hard, and say yes. Fly in over the edge of a petal, round the light, up the shine, and round the chin. It is yes."
ORIGIN = {
    "maker": "a hayfield, a slow afternoon, and somebody with their chin up",
    "today": "a flora shines for the bees",
    "needs": "a flora that lights up whoever is nearest, and lets them think it means something",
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
    n = 5; low = P(0, -90, 60)
    for q in range(n):
        a = math.pi / 2 + math.tau * (q + 0.5) / n; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        us, vs = np.linspace(-1, 1, 12), np.linspace(0, 1, 14)
        def f(u, v, k=0.0):
            lat = -1.30 + 1.42 * v; r = 575 + 130 * v ** 3 + k - (16 if q % 2 else 0)
            half = math.pi / n * 1.16 * (0.55 + 0.62 * v if v < 0.72 else 1.0 - 0.9 * (v - 0.72) ** 2 * 4)
            a_ = a + u * half * (1 if v < 0.85 else 1 - 0.25 * (v - 0.85) / 0.15)
            return low + P(r * math.cos(lat) * math.cos(a_), r * math.sin(lat) + 40 * v * v - 34 * u * u * v, r * math.cos(lat) * math.sin(a_))
        w.part = "great petals"
        T.sheet(w, f, us, vs, subject, thick=12, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
        w.part = "great mirror"                                 # with air behind it
        g = lambda u, v: f(u * 0.82, 0.30 + 0.58 * v, -40)
        T.sheet(w, g, np.linspace(-1, 1, 8), np.linspace(0, 1, 7), second, thick=9, skip=lambda i, j: not ok(g(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / 6)) or np.linalg.norm(g(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / 6)) < 478 or (i + j) % 2 == 0)
        w.part = "great sepals"
        run = [low + (P(math.cos(a + 0.63), 0, math.sin(a + 0.63)) * math.cos(b) + U * math.sin(b)) * (640 + 60 * t) for t, b in ((t, -1.15 + 0.75 * t) for t in np.linspace(0, 1, 9))]
        for x, y in zip(run, run[1:]):
            if ok((x + y) / 2):
                c = (x + y) / 2; w.plate(c, W.unit(c - low), W.unit(y - x), (84, 13, np.linalg.norm(y - x) * 0.93), leaf_)
    w.part = "stem"
    run = [P(40 * math.sin(2 * t), -720 - 200 * t, 40) for t in np.linspace(0, 1, 7)]
    run = [p for p in W.resample(run, 36) if ok(p)]
    if len(run) > 2:
        T.stem(w, run, lambda t: 50, 8, 36, leaf_, thick=12)
    # somebody small, with their chin up
    c = P(0, 640, -430); look = W.unit(P(0.0, 0.30, 1.0)); sd = S; up = W.unit(np.cross(look, sd)); up = up if up @ U > 0 else -up
    sz = np.array((275, 300, 265))
    def on(e, k=1.0):
        return c + (sd * e[0] * sz[0] + up * e[1] * sz[1] + look * e[2] * sz[2]) * k
    w.part = "great face"
    for i, e in enumerate(W.fibonacci(440)):
        p = on(e)
        if ok(p):
            chin = e[1] < -0.42 and e[2] > -0.15
            w.plate(p, W.unit(sd * e[0] / sz[0] + up * e[1] / sz[1] + look * e[2] / sz[2]), T.round_about(e, i), (46, 15, 46), subject if chin else second)
    w.part = "great eyes"                                       # screwed up tight
    for z in (-1, 1):
        for m in range(5):
            b = (m - 2) * 0.17; e = W.unit(np.array((z * 0.36 + b, 0.22 + 0.09 * math.cos(3.4 * b), 0.88))); p = on(e, 1.13)
            if ok(p):
                w.plate(p, look, W.unit(sd - up * 0.55 * b * 3), (24, 16, 42), leaf_)
    w.part = "great smile"
    for m in range(9):
        b = (m - 4) * 0.105; e = W.unit(np.array((b, -0.30 + 1.2 * b * b, 0.90))); p = on(e, 1.13)
        if ok(p):
            w.plate(p, W.unit(look - 0.3 * up), W.unit(sd + up * 2.4 * b), (26, 16, 34), leaf_)
    w.part = "great nose"
    for i, e in enumerate(W.fibonacci(12)):
        w.plate(on((0, 0.02, 1.08)) + P(*e) * 36, P(*e), T.round_about(P(*e), i), (28, 13, 28), second)
    w.part = "great hair"
    for i, e in enumerate(W.fibonacci(230)):
        e = np.asarray(e)
        if e[1] > 0.45 - 0.9 * max(0, -e[2]) and e[2] < 0.80 and e[1] > -0.5:
            p = on(e, 1.19); h = W.unit(-up * 0.8 - look * 0.4 + sd * e[0]); n_ = W.unit(p - c)
            if ok(p):
                w.plate(p, n_, W.unit(h - n_ * (h @ n_)), (46, 16, 72), leaf_)
    for z in (-1, 1):                                           # and two plaits
        w.part = "great plaits"
        for m in range(9):
            p = c + sd * z * (345 + 50 * math.sin(0.45 * m)) - U * (10 + 50 * m) - look * 40
            for k in (-1, 1):
                q = p + look * k * 15
                if ok(q):
                    w.plate(q, sd, W.unit(-U + look * 0.7 * k * (1 if m % 2 else -1)), (50, 38, 54), leaf_)
        p = c + sd * z * (345 + 50 * math.sin(4.0)) - U * 470 - look * 40
        for k in (-1, 1):
            if ok(p):
                w.plate(p + S * k * 34, look, W.unit(S * k + U * 0.3), (40, 18, 56), subject)
    for i in range(22):                                         # a hayfield
        a, r = i * W.GOLDEN, 560 + 440 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 170 + 260 * ((i * 0.5698) % 1)
        b0 = P(s, land(s, g_) + 24, g_); o = T.round_about(U, 2.1 * i); run = [b0 + U * H * u + o * 50 * u * u for u in np.linspace(0, 1, 9)]
        if not all(ok(p) for p in run) or not clear(run[-1], 330) or np.linalg.norm(run[-1]) < 780:
            continue
        w.part = "field stalks"; w.rod(run, 16, 16, 34, leaf_)
        w.part = "field"; x, y = W.tangent_pair(W.unit(U + 0.4 * o)); d = W.unit(U + 0.4 * o)
        for q in range(5):
            h = x * math.cos(math.tau * q / 5) + y * math.sin(math.tau * q / 5); p = run[-1] + h * 42 + d * 30
            if ok(p):
                w.plate(p, W.unit(d - h * 0.8), W.unit(h + d * 0.9), (56, 12, 62), subject)
    w.part = "grass"
    for i in range(230):
        a, r = i * W.GOLDEN + 0.4, 420 + 620 * ((i * 0.5698) % 1); s, g_ = r * math.cos(a), r * math.sin(a); L = 90 + 150 * ((i * 0.7549) % 1)
        b0 = P(s, land(s, g_) + 24, g_); h = W.unit(U + 0.4 * T.round_about(U, 1.7 * i))
        if ok(b0 + h * L) and clear(b0 + h * L, 260):
            w.plate(b0 + h * L * 0.55, W.unit(np.cross(h, S)), h, (20, 9, L), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great smile", "great nose", "great face", "great plaits", "great mirror")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 330, 1055).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-640, 420, 800).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(520, 640, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(260, -400, 995).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Insidethefridge", "cytoplasm": ("Lawn", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Butterfly", "Space"), ("Ladybird", "Charge"), ("Grasshopper", "Mass"), ("Wisp", "Mass"), ("Siskin", "Space"))]
HIVES = []
