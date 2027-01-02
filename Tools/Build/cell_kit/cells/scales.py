"""A pound of feathers and a pound of lead weigh the same. Everybody knows that.

Go and stand under each of them, though.
"""
import math

import numpy as np

import land
import world as W

KEY = "scales"
SEED = 1601
NAME = "Give or Take a Feather"
DESCRIPTION = "Ten giant balances stand round a chequered world, every beam tipped just as far as the load in its pans says it should be. Iron weights sit in one pan and something else in the other, balls, blocks, a heap of coins or a single feather. Weave between the chains, fly under a pan, and find the two that agree."
ORIGIN = {
    "maker": "two people who did not trust each other",
    "today": "balance here is something that hangs from the sky (Hanging Balance)",
    "needs": "a question, a beam and an honest answer",
}
H = W.frame([0.53, 0.64, 0.56], [0.83, -0.12, -0.55])
G0 = 456.0
N = 10
SPOTS = W.fibonacci(N) @ H.T
# the load in each pan, as (what it is, how much there is of it)
LOADS = [(("iron", 3), ("balls", 6)), (("iron", 2), ("feather", 0)), (("iron", 3), ("blocks", 3)), (("balls", 4), ("iron", 1)), (("coins", 5), ("iron", 4)),
         (("feather", 0), ("feather", 0)), (("blocks", 5), ("iron", 2)), (("iron", 1), ("coins", 4)), (("balls", 7), ("iron", 2)), (("iron", 4), ("balls", 3))]
HEAVY = {"iron": 2.0, "balls": 1.0, "blocks": 1.3, "coins": 1.0, "feather": 0.1}


def tip(k):
    a, b = (HEAVY[x] * max(1, n) for x, n in LOADS[k])
    return 0.42 * math.tanh(0.45 * (b - a))


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.35 * k
    s = a * math.cos(t) + b * math.sin(t)
    return d, np.cross(s, d), s


def hoop(w, c, up, r, wide, thick, n, hue, tall=None):
    a, b = W.tangent_pair(up)
    for i in range(n):
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, o if tall else up, up if tall else o, (math.tau * r / n * 0.93, thick, tall or wide), hue)


def iron(w, c, up, n, k):
    """The biggest at the bottom, each with a knob to lift it by."""
    w.part = "iron"
    h = 4.0
    for i in range(n):
        r = 43 - 7.5 * i
        for j in range(2 if i == 0 else 1):
            hoop(w, c + up * (h + 14), up, r, 0, 7, max(7, round(math.tau * r / 24)), W.TEAMS[k % 3] if j == 0 else W.BLUE, 27)
            h += 29
        hoop(w, c + up * (h + 1), up, r * 0.55, r * 0.75, 6, max(5, round(math.tau * r * 0.55 / 22)), W.TEAMS[(k + 1) % 3])
        h += 7
    w.plate(c + up * (h + 10), W.tangent_pair(up)[0], up, (15, 15, 18), W.TEAMS[(k + 1) % 3])


def ball(w, c, R, hue):
    for d in W.fibonacci(18):
        w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.62, 5, R * 0.62), hue)


def load(w, c, up, what, n, k):
    a, b = W.tangent_pair(up)
    rng = np.random.default_rng(SEED + k)
    if what == "iron":
        iron(w, c, up, n, k)
    elif what == "balls":
        w.part = "load"
        for i in range(n):
            ring = i < 5
            e = math.tau * i / min(n, 5) + 0.3
            p = c + (a * math.cos(e) + b * math.sin(e)) * (37 if ring else 14 * (n > 6)) + up * (22 if ring else 58)
            ball(w, p, 19, W.TEAMS[(k + 2) % 3] if i % 2 else W.TEAMS[(k + 1) % 3])
    elif what == "blocks":
        w.part = "load"
        for i in range(n):
            z = 0.4 * i + k
            x, y = a * math.cos(z) + b * math.sin(z), b * math.cos(z) - a * math.sin(z)
            m = c + up * (24 + 43 * i) + x * 5 * math.sin(3 * i)
            for v, u in ((x, up), (-x, up), (y, up), (-y, up)):
                w.plate(m + v * 27, v, u, (43, 6, 38), W.TEAMS[(k + 1 + i) % 3])
            w.plate(m + up * 19, up, x, (44, 6, 44), W.BLUE)
    elif what == "coins":
        w.part = "load"
        for i in range(n * 6):
            q = math.tau * (i % 5) / 5 + 0.4 * (i // 5)
            p = c + (a * math.cos(q) + b * math.sin(q)) * (36 - 2.5 * (i // 5)) + up * (9 + 11 * (i // 5))
            u = W.unit(up + 0.16 * rng.normal(size=3))
            w.plate(p, u, W.tangent_pair(u)[0], (30, 6, 30), W.TEAMS[2] if i % 3 else W.TEAMS[(k + 1) % 3])
    else:                                                        # one feather, curled up at both ends
        w.part = "feather"
        P = np.array([c + a * x + up * (13 + 0.0070 * x * x) for x in np.linspace(-74, 74, 30)])
        P = W.resample(P, 20)
        for j in range(len(P) - 1):
            g = W.unit(P[j + 1] - P[j])
            m = (P[j] + P[j + 1]) / 2
            u = np.cross(b, g)
            w.plate(m, u, g, (6, 6, 19), W.BLUE)
            if j > 1:
                for z in (1, -1):
                    v = W.unit(b * z - g * -0.7)
                    w.plate(m + b * z * 15, W.unit(np.cross(v, g)), v, (15, 4, 31 * math.sin(math.pi * (j + 1) / (len(P) + 1)) + 9), W.TEAMS[(k + 1) % 3])


def balance(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall, arm = 372.0 + 26 * (k % 3), 205.0
    t = tip(k)
    top = d * (G0 + tall)
    w.part = "foot"
    for j, (r, h) in enumerate(((84, 4), (60, 20), (36, 36))):
        hoop(w, d * (G0 + h), d, r, 30, 13, round(math.tau * r / 36), (hue, trim, hue)[j])
    w.part = "column"
    n = int((tall - 60) / 34)
    for j in range(n):
        r = 17 + 6 * math.cos(math.tau * j / (n - 1))
        for i in range(5):
            e = math.tau * i / 5
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(d * (G0 + 62 + 34 * j) + o * r, o, d, (r * 1.2, 7, 32), trim if j in (0, n - 1, n // 2) else W.BLUE)
    g = s * math.cos(t) - d * math.sin(t)
    v = np.cross(g, f) * (1 if np.cross(g, f) @ d > 0 else -1)
    w.part = "beam"                                              # deep in the middle and fine at the ends
    for z in (1, -1):
        for i in range(6):
            x = arm * (i + 0.5) / 6
            deep = 48 * (1 - i / 7.5)
            if i % 2 == 0:
                w.plate(top + g * z * x, f, g, (deep, 13, arm / 6 * 0.95), hue)
            else:
                for q in (1, -1):
                    w.plate(top + g * z * x + v * q * (deep / 2 - 4), f, g, (9, 13, arm / 6 * 0.95), hue)
    w.part = "needle"                                            # and what it says
    for i in range(4):
        w.plate(top + v * (44 + 26 * i), f, v, (10 - 2 * i, 7, 25), trim)
    for i in range(11):
        e = -0.5 + 0.1 * i
        o = d * math.cos(e) + s * math.sin(e)
        w.plate(top + o * 152, o, np.cross(f, o), ((22 if i % 5 == 0 else 11), 6, 13), trim if i % 5 == 0 else W.BLUE)
    for z, (what, m) in zip((-1, 1), LOADS[k]):
        hook = top + g * z * (arm + 4)
        c = hook - d * 222
        w.part = "pan"
        hoop(w, c - d * 8, d, 24, 45, 6, 7, trim)
        hoop(w, c - d * 3, W.unit(d), 60, 25, 6, 13, trim)
        a, b = W.tangent_pair(d)
        for i in range(17):
            e = math.tau * i / 17
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + d * 6 + o * 80, W.unit(d - o * 1.1), W.unit(o + d * 0.9), (math.tau * 80 / 17 * 0.93, 6, 23), hue)
        w.part = "chain"
        for i in range(3):
            e = math.tau * i / 3 + 0.5
            o = a * math.cos(e) + b * math.sin(e)
            P = W.resample(np.array([hook - d * 6 + o * 7, c + o * 88 + d * 17]), 26)
            for j in range(len(P) - 1):
                q = W.unit(P[j + 1] - P[j])
                w.plate((P[j] + P[j + 1]) / 2, o if j % 2 else np.cross(q, o), q, (8, 4, 23), W.BLUE)
        load(w, c, d, what, m, k)


def sets(w):
    """The rest of the weights, put away in order in their box, which has no lid."""
    n = 0
    for d in W.fibonacci(48) @ H.T:
        if max(d @ p for p in SPOTS) > math.cos(0.42) or n >= 9:
            continue
        a, b = W.tangent_pair(d)
        w.part = "set"
        x = -98.0
        for i in range(5):
            r = 30 - 4.6 * i
            x += r
            tall = 62 - 9 * i
            c = d * (G0 - 4) + a * x
            hoop(w, c + d * tall / 2, d, r, 0, 6, max(6, round(math.tau * r / 22)), W.TEAMS[(n + i) % 3], tall)
            w.plate(c + d * (tall + 4), d, a, (r * 1.2, 6, r * 1.2), W.BLUE)
            w.plate(c + d * (tall + 17), a, d, (11, 11, 18), W.TEAMS[(n + i) % 3])
            x += r + 9
        n += 1


def ground(w):
    """Black and white, or as near as we have."""
    A = H[:, 1]
    f, s = H[:, 0], H[:, 2]
    m = 46
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, 2 * round(math.tau * r / 62))
        for i in range(n):
            e = math.tau * i / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            dark = (i // 2 + j // 2) % 2
            w.part = "floor"
            w.plate(d * (G0 - (12 if dark else 17)), d, np.cross(A, o), (math.pi * G0 / m * 0.94, 6, math.tau * r / n * 0.94), W.TEAMS[min(2, j // 16)] if dark else W.BLUE)
            if not dark and (i + 5 * j) % 17 == 0:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        balance(w, k)
    sets(w)
    ground(w)
    land.first(w, "feather", "load", "iron", "needle", "beam", "pan", "chain", "column", "foot", "set", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, out, side, h, th=230, fov=84):
    d, f, s = axes(k)
    return look(d * (G0 + h) + f * out + s * side, d * (G0 + th) + s * side * 0.3, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "front": by(0, 440, 40, 260),
    "feather": by(1, 300, 210, 330, 260),
    "agree": by(5, 420, -40, 330, 260),
    "under": by(6, 170, -300, 60, 260, 94),
    "along": by(8, 90, 470, 330, 230, 88),
}
PARTS = {"nucleus": "Armillary", "membrane": "Bothends", "cytoplasm": ("Wager", "streams"), "sky": "Dontreaditout"}
FLORA = [
    {"species": "Lupin", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Hummingbird", "Charge", 5), ("Swallow", "Time", 5), ("Silkmoth", "Space", 4))]
HIVES = []
