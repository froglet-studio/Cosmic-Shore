"""Has anybody got a magnet.
"""
import math

import numpy as np

import land
import world as W

KEY = "somewhereinhere"
SEED = 2393
NAME = "It Is in Here Somewhere"
DESCRIPTION = "The core is a haystack, tied round with rope, and a lot of people are taking it to pieces with pitchforks because somebody has lost a needle in it. The needle is through the middle. It is longer than the haystack and comes out of both sides, and the thread is still in the eye and goes twice round the world before it stops. Nobody has stood far enough back to see it. Follow the thread to the needle, and do not say anything."
ORIGIN = {
    "maker": "a very big tailor, on a farm",
    "today": "things lost here are found by flying round until you hit them",
    "needs": "hay, one needle, and everybody looking down",
}
G0 = 456.0
H = W.frame([0.50, 0.62, 0.60], [0.80, -0.60, -0.05])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = W.unit(X * 0.90 + Y * 0.42 + Z * 0.10)                       # which way the needle points, eye end
P, Q = W.tangent_pair(N)
ROPES = [W.unit(Z * 0.9 + Y * 0.3), W.unit(X * 0.25 + Y * -0.45 + Z * 0.85)]


def hay(w):
    """Straw on straw, combed down from the top."""
    rng = np.random.default_rng(SEED)
    w.part = "hay"
    for i, d in enumerate(W.fibonacci(2100)):
        d = W.unit(H @ np.array(d))
        if abs(d @ N) > 0.990:
            continue
        down = -Y - d * (-Y @ d)
        s, f = W.tangent_pair(d)
        v = W.unit(W.unit(down + s * 0.05) + 0.42 * rng.normal() * np.cross(d, W.unit(down + s * 0.05)))
        lift = rng.uniform(-6, 16)
        w.plate(d * (G0 - 8 + lift), W.unit(d + 0.22 * v * rng.normal()), v, (21, 9, 66), C if i % 5 in (0, 2) else W.BLUE)
        if i % 21 == 0:
            w.sow(d * (G0 + 10), d, (W.BED, W.CLIMB, W.LEDGE)[i // 21 % 3])
    w.part = "straw"                                             # and what sticks out
    for i, d in enumerate(W.fibonacci(420)):
        d = W.unit(H @ np.array(d))
        if abs(d @ N) > 0.985:
            continue
        v = W.unit(d + 0.8 * W.unit(-Y - d * (-Y @ d) + 1e-3) + rng.normal(size=3) * 0.35)
        w.plate(d * (G0 + 14) + v * 30, W.tangent_pair(v)[0], v, (6, 6, 70), C)
    w.part = "tie"
    for n in ROPES:
        s, f = W.tangent_pair(n)
        for i in range(66):
            a = math.tau * (i + 0.5) / 66
            d = s * math.cos(a) + f * math.sin(a)
            if abs(d @ N) > 0.985:
                continue
            t = np.cross(n, d)
            for z in (-1, 1):
                w.plate(d * (G0 + 26) + n * z * 11, W.unit(d + n * z * 0.5), W.unit(t + n * 0.35 * z), (17, 11, 40), B)


def needle(w):
    """Eleven hundred out to the point, and an eye big enough to fly through."""
    w.part = "needle"
    def tube(x, r, long, m=10):
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            d = P * math.cos(a) + Q * math.sin(a)
            w.plate(N * x + d * r, d, N, (math.tau * r / m * 0.94, 8, long * 0.96), A)
    n = 17
    for i in range(n):                                           # the point, out of the far side
        x = 452 + 640 * (i + 0.5) / n
        tube(-x, max(5, 40 * (1 - ((x - 452) / 648) ** 1.6)), 640 / n, 10 if i < 10 else 7 if i < 14 else 4)
    for i in range(5):
        tube(452 + 24 * (i + 0.5), 40 + 2 * i, 24, 10)
    m = 40                                                       # the eye
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        ea = lambda q, g: N * (820 + (232 + g) * math.cos(q)) + P * ((62 + g) * math.sin(q))
        c, v = ea(a, 12), ea(a + 0.05, 12) - ea(a - 0.05, 12)
        out = W.unit(np.cross(v, Q))
        out = out if out @ (c - N * 820) > 0 else -out
        L = np.linalg.norm(ea(a + math.pi / m, 12) - ea(a - math.pi / m, 12)) * 0.94
        for z in (-1, 1):
            w.plate(c + Q * z * 22, Q, v, (36, 8, L), A)
            w.plate(c + out * z * 19, out, v, (36, 8, L), A)


def thread(w):
    """Through the eye, twice round, and an end that has come undone."""
    w.part = "thread"
    pts = []
    for i in range(231):
        t = i / 230
        a = math.tau * 2.1 * t
        r = 800 + 190 * math.sin(math.pi * min(1, t * 1.6)) * (1 - 0.35 * t) + 46 * math.sin(5 * a)
        b = 0.62 * math.sin(a * 0.5 + 0.2) * (1 if t > 0.03 else t / 0.03)
        d = W.unit((N * math.cos(a) + Q * math.sin(a)) * math.cos(b) + P * math.sin(b))
        pts.append(d * r)
    back = [N * 820 + Q * (-26 * k) + P * (3 * k * math.sin(k)) - N * (6 * k) for k in range(9, 0, -1)]
    pts = W.resample(np.array(back + [N * 820] + pts[2:]), 30)
    for p, q in zip(pts, pts[1:]):
        v = q - p
        c = (p + q) / 2
        s, f = W.tangent_pair(W.unit(v))
        for z in (-1, 1):
            w.plate(c + s * z * 8, s, v, (17, 9, np.linalg.norm(v) * 0.95), B)


def lookers(w):
    rng = np.random.default_rng(7)
    done = []
    for i, d in enumerate(W.fibonacci(40)):
        d = W.unit(H @ np.array(d))
        if abs(d @ N) > 0.90 or any(d @ e > 0.90 for e in done) or any(abs(d @ n) < 0.10 for n in ROPES):
            continue
        done.append(d)
        k = len(done)
        s, f = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        fwd = s * math.cos(a) + f * math.sin(a)
        side = np.cross(d, fwd)
        c = d * (G0 + 12)
        w.part = "people"
        lean = W.unit(d + fwd * (0.55 if k % 3 else 0.1))
        person(w, c, lean, fwd, (A, B)[k % 2], C, (1.0, 1.5) if k % 3 else (2.5, 2.4), 1.55)
        w.part = "fork"
        if k % 3:                                                # a pitchfork, in the hay
            v = W.unit(fwd * 0.75 - d * 0.65)
            p = c + d * 92 + fwd * 28
            w.plate(p + v * 40, side, v, (8, 8, 130), W.BLUE)
            for z in (-1, 0, 1):
                w.plate(p + v * 126 + side * z * 13, side, v, (6, 6, 42), A)
            w.plate(p + v * 104, v, side, (8, 8, 34), A)
        w.part = "heap"                                          # what they have been through already
        h = d * (G0 + 8) + side * 104
        for j in range(26):
            x, y = rng.normal(size=2) * 30
            v = W.unit(side * rng.normal() + fwd * rng.normal() + d * 0.35 * rng.normal())
            w.plate(h + side * x + fwd * y + d * (10 + max(0, 62 - math.hypot(x, y) * 1.1) * rng.random()), W.tangent_pair(v)[0], v, (9, 8, 44), C)
        if len(done) >= 13:
            break


def build(w):
    needle(w)
    lookers(w)
    thread(w)
    hay(w)
    land.first(w, "needle", "people", "fork", "thread", "tie", "heap", "straw", "hay")


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(P * 960 + Q * 300 + N * 260, N * 90, 100, Y),
    "eye": look(N * 900 + Q * 420 + P * 120, N * 740, 90, Y),
    "point": look(-N * 700 + P * 330 + Q * 80, -N * 760, 92, Y),
    "work": look(W.unit(P + Q * 0.5 + N * 0.1) * 690, W.unit(P * 0.7 + Q + N * 0.1) * 450, 92, P),
    "thread": look(W.unit(Q - N * 0.2 + P * 0.35) * 1030, W.unit(Q * 0.3 - N + P * 0.1) * 860, 92, P),
    "along": look(N * 1080 + P * 260 + Q * 60, N * 560, 90, Y),
}
PARTS = {"nucleus": "Traffic", "membrane": "Compasses", "cytoplasm": ("Filings", "streams"), "sky": "Seamstress"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Jerboa", "Charge", 4), ("Beetle", "Mass", 4), ("Hare", "Time", 2))]
HIVES = []
