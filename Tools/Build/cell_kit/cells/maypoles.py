"""The first of May, all the way round.

Half go one way and half the other, and each dancer goes under the next and over the one after. Nobody has to know what they are making.
It comes down the pole a hand's breadth at a time, and if one of them forgets, it is there for the rest of the afternoon.
"""
import math

import numpy as np

import land
import world as W

KEY = "maypoles"
SEED = 1277
NAME = "Under One and Over the Next"
DESCRIPTION = "Seven maypoles stand round the world, each with a ring of dancers winding ribbons down it, and every ribbon goes under one and over the next. Fly up through the spinning skirts, between the ribbons, and round the flowers at the top."
ORIGIN = {
    "maker": "a flock that weaves by dancing, and keeps the cloth",
    "today": "cloth here is woven flat on frames (The Loom)",
    "needs": "a weave that is made by going round",
}
H = W.frame([0.57, 0.62, 0.54], [0.8, -0.5, -0.2])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]
N = 6                                                            # ribbons each way
TALL = 1085.0
DONE = (0.62, 0.38, 0.50, 0.28, 0.70, 0.45, 0.55)                # how much of each pole is wound


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.1 * k
    return d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)


def pole(w, k):
    d, x, y = axes(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    o = lambda e: x * math.cos(e) + y * math.sin(e)
    w.part = "pole"
    n = int((TALL - G0) / 23)
    for j in range(n):
        for i in range(5):
            e = math.tau * (i + 0.27 * j) / 5
            w.plate(d * (G0 + 8 + 23 * j) + o(e) * 17, o(e), d, (18, 6, 21), third if i < 2 else W.BLUE)
    w.part = "crown"                                             # flowers on a hoop, and one on the very top
    for i in range(12):
        e = math.tau * i / 12
        c = d * (TALL - 22) + o(e) * 96
        w.plate(c, W.unit(o(e) + 0.5 * d), np.cross(d, o(e)), (36, 8, 36), team if i % 2 else other)
        w.plate(c + W.unit(o(e) + 0.5 * d) * 9, W.unit(o(e) + 0.5 * d), d, (14, 8, 14), W.BLUE)
        if i % 3 == 0:
            w.rod([d * (TALL - 30) + o(e) * 24, c - o(e) * 20], 5, 5, 22, W.BLUE, normal=d, fill=0.94)
    for r, m, lift in ((22, 5, 34), (48, 8, 16)):
        for i in range(m):
            e = math.tau * (i + 0.5 * (m == 8)) / m
            g = W.unit(o(e) + d * (0.9 if m == 5 else 0.35))
            w.plate(d * (TALL + lift - 12) + o(e) * r, W.unit(d - o(e) * 0.7), g, (20 if m == 5 else 29, 6, 40), third if m == 5 else team)

    # the ribbons: a braid on a tube, then out and down to a hand
    top, low = TALL - 74, G0 + 100
    knot = top - (top - low) * DONE[k]
    turns = 0.0072                                               # how fast they go round, in radians to a unit of height
    end = turns * (top - knot)
    for way in (1, -1):
        for i in range(N):
            hue = (team if i % 2 else other) if way > 0 else (third if i % 3 else W.BLUE)
            P, Nn = [], []
            for h in np.linspace(top, knot, int((top - knot) / 7)):
                e = math.tau * i / N + way * turns * (top - h)
                r = 60 + way * 8.0 * math.cos(N * e)             # under one, over the next
                P.append(d * h + o(e) * r)
            w.part = "braid"
            w.rod(np.array(P), 33, 5, 24, hue, normal=lambda q, d=d: q - d * (q @ d), fill=0.95)
            e0 = math.tau * i / N + way * end
            e1 = e0 + way * 0.50
            hand = d * (G0 + 92) + o(e1) * (222 if way > 0 else 168)
            start = d * (knot - 8) + o(e0 + way * 0.05) * (61 + way * 8.0 * math.cos(N * e0))
            Q = [start * (1 - t) + hand * t - d * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]
            w.part = "ribbon"
            w.rod(np.array(Q), 21, 4, 26, hue, normal=np.cross(np.cross(d, o(e1)), hand - start), fill=0.94)
            dancer(w, d, o(e1), np.cross(d, o(e1)) * way, 222 if way > 0 else 168, hue, W.TEAMS[(k + i) % 3], hand, i)


def dancer(w, d, out, go, r, hue, skirt, hand, i):
    """Skirt flying, one arm up on the ribbon, one foot off the grass."""
    hop = 5 + 6 * (i % 2)
    foot = W.unit(d * G0 + out * r) * (G0 + hop)
    up = W.unit(d * 0.95 + go * 0.22 - out * 0.18)
    side = np.cross(up, go)
    w.part = "dancer"
    for j, (h, rad, m) in enumerate(((24, 31, 9), (45, 19, 6))):
        for q in range(m):
            e = math.tau * (q + 0.5 * j) / m
            s = go * math.cos(e) + side * math.sin(e)
            w.plate(foot + up * h + s * rad, W.unit(s + up * 0.75), W.unit(up - s * 0.75), (math.tau * rad / m * 0.88, 5, 26), skirt if (q + j) % 3 else W.BLUE)
    w.plate(foot + up * 70, go, up, (18, 13, 24), hue)
    w.plate(foot + up * 92, go, up, (15, 15, 15), W.BLUE)
    w.plate(foot + up * 103 - go * 3, up, go, (20, 5, 21), skirt)
    a = foot + up * 78
    w.rod([a + W.unit(hand - a) * 14, hand], 6, 6, 14, W.BLUE, normal=go, fill=0.9)
    for z in (1, -1):
        w.plate(foot + up * 4 + side * z * 9 + go * z * 11, side, W.unit(up + go * z * 0.6), (7, 7, 18), W.BLUE)


def bunting(w):
    """Little flags from every pole to its neighbours."""
    done = set()
    for k in range(7):
        near = sorted((q for q in range(7) if q != k), key=lambda q: -(SPOTS[q] @ SPOTS[k]))[:3]
        for q in near:
            if (min(k, q), max(k, q)) in done:
                continue
            done.add((min(k, q), max(k, q)))
            a, b = SPOTS[k], SPOTS[q]
            ang = math.acos(max(-1, min(1, a @ b)))
            side = W.unit(np.cross(a, b))
            P = []
            for t in np.linspace(0.07, 0.93, 60):
                d = (a * math.sin((1 - t) * ang) + b * math.sin(t * ang)) / math.sin(ang)
                P.append(d * (1010 - 150 * math.sin(math.pi * t)))
            P = W.resample(np.array(P), 27)
            w.part = "string"
            w.rod(P, 4, 4, 27, W.BLUE, normal=side, fill=0.94)
            w.part = "flag"
            for i in range(1, len(P) - 1, 2):
                d = W.unit(P[i])
                g = W.unit(P[i + 1] - P[i - 1])
                n = W.unit(np.cross(g, d) + 0.5 * g * math.sin(i))
                for j, (h, wide) in enumerate(((13, 23), (27, 15), (39, 7))):
                    w.plate(P[i] - d * h, n, d, (wide, 4, 12), W.TEAMS[(i // 2) % 3])


def ground(w):
    """Grass mown in rings round every pole, trodden where they dance, with daisies where nobody has been."""
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        s = np.cross(SPOTS[k], d)
        s = W.unit(s) if np.linalg.norm(s) > 1e-6 else W.tangent_pair(d)[0]
        w.part = "grass"
        trod = 140 < q < 252
        band = int(q // 34) % 2
        w.plate(d * (G0 - 12 + (0 if trod else 4)), W.unit(d + 0.10 * np.cross(s, d) * (1 if band else -1)), s, (25, 6, 27), W.TEAMS[(k + 2) % 3] if trod and i % 2 else W.TEAMS[k % 3] if band and q > 252 and i % 3 == 0 else W.BLUE)
        if q > 270 and i % 9 == 0:
            w.part = "daisy"
            c = d * (G0 + 14)
            a, b = W.tangent_pair(d)
            for m in range(5):
                e = math.tau * m / 5 + i
                g = a * math.cos(e) + b * math.sin(e)
                w.plate(c + g * 10 + d * 2, W.unit(d - 0.3 * g), W.unit(g + 0.3 * d), (7, 3, 13), W.TEAMS[(k + 1) % 3])
        if i % 47 == 0 and not trod:
            w.sow(d * (G0 + 1), d, (W.BED, W.CLIMB)[(i // 47) % 2])


def build(w):
    for k in range(7):
        pole(w, k)
    bunting(w)
    ground(w)
    land.first(w, "crown", "braid", "ribbon", "dancer", "flag", "string", "pole", "daisy", "grass")


def by(k, h, back, turn, look, fov=82):
    d, x, y = axes(k)
    o = x * math.cos(turn) + y * math.sin(turn)
    return {"pos": (d * h + o * back).tolist(), "target": (d * look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "dance": by(0, 660, 340, 0.4, 640),
    "braid": by(1, 930, 260, 2.2, 900, 74),
    "crown": by(2, 1100, 290, 2.0, 1020),
    "under": by(3, 545, 95, 0.9, 900, 96),
    "ring": by(4, 545, 330, 1.7, 560, 78),
}
PARTS = {"nucleus": "Linked", "membrane": "Stringsattached", "cytoplasm": ("Sweethearts", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lupin", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Hummingbird", "Charge", 5), ("Ram", "Mass", 4))]
HIVES = []
