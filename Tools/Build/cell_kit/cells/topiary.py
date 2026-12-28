"""It was going to be a cone.

Then there was a bit sticking out on the left, so the right had to come in to match, and by teatime it was a rabbit. Nobody has ever stopped cutting a hedge at
the right moment. You find out when that was the next day, from the path.
"""
import math

import numpy as np

import land
import world as W

KEY = "topiary"
SEED = 1493
NAME = "Just a Bit More Off the Left"
DESCRIPTION = "Somebody very patient has been at these hedges. There is a peacock with its tail up, a rabbit, a corkscrew you can wind right down, a tower of balls and a ring to jump through, and two enormous pairs of shears still snipping in the air. Low clipped borders loop about between them."
ORIGIN = {
    "maker": "a slow thing with blades that cannot leave a shape alone",
    "today": "hedges are only walls to get lost in (Hedge Maze)",
    "needs": "a leaf that will grow into any shape and then stop",
}
H = W.frame([0.56, 0.58, 0.59], [0.78, -0.02, -0.62])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))]


def axes(d, t):
    a, b = W.tangent_pair(d)
    f = a * math.cos(t) + b * math.sin(t)
    return f, np.cross(d, f)


def blob(w, c, A, hue, size=26.0, keep=None):
    """An egg of clipped leaves. A is three half-axes, as three vectors."""
    L = [np.linalg.norm(v) for v in A]
    U = [v / l for v, l in zip(A, L)]
    area = 4 * math.pi * (((L[0] * L[1]) ** 1.6 + (L[0] * L[2]) ** 1.6 + (L[1] * L[2]) ** 1.6) / 3) ** (1 / 1.6)
    n = max(14, round(area / (size * size * 1.05)))
    for i, q in enumerate(W.fibonacci(n)):
        p = sum(v * z for v, z in zip(A, q))
        if keep and not keep(c + p):
            continue
        m = W.unit(sum(u * z / l for u, l, z in zip(U, L, q)))
        w.plate(c + p, m, W.tangent_pair(m)[0], (size * 0.90, 8, size * 0.92), hue if i % 9 else W.BLUE)


def tub(w, d, f, s, r, k):
    w.part = "tub"
    n = round(math.tau * r / 30)
    for i in range(n):
        e = math.tau * i / n
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(d * (G0 + 14) + o * r, W.unit(o - d * 0.2), W.unit(d + o * 0.2), (math.tau * r / n * 0.92, 7, 40), W.TEAMS[k % 3] if i % 2 else W.BLUE)
        w.plate(d * (G0 + 38) + o * (r + 7), d, np.cross(d, o), (13, 7, math.tau * (r + 7) / n * 0.94), W.TEAMS[(k + 1) % 3])


def corkscrew(w, d, k):
    f, s = axes(d, 0.4)
    hue, trunk = W.TEAMS[k % 3], W.TEAMS[(k + 2) % 3]
    tub(w, d, f, s, 74, k + 1)
    tall, turns = 540.0, 4.6
    c = d * (G0 + 40)
    w.part = "trunk"
    for i in range(14):
        w.plate(c + d * tall * (i + 0.5) / 14, f, d, (17, 17, tall / 14 * 0.95), trunk)
    w.part = "leaf"
    t = 0.0
    while t < 1:
        r = 176 * (1 - t) ** 0.85 + 26
        e = math.tau * turns * t
        o = f * math.cos(e) + s * math.sin(e)
        g = W.unit(np.cross(d, o) * r * math.tau * turns + d * tall)
        for j in range(max(1, round((r - 14) / 30))):            # a ramp, thick at the rim
            q = r - 15 - 30 * j
            if q < 20:
                break
            w.plate(c + d * tall * t + o * q, np.cross(g, o) * -1, g, (28, 9, 27 * max(0.55, q / r)), hue if j else W.BLUE)
        w.plate(c + d * (tall * t - 15) + o * (r + 1), o, g, (28, 8, 27), hue)
        t += 28.5 / math.hypot(r * math.tau * turns, tall)


def balls(w, d, k):
    f, s = axes(d, 1.1)
    tub(w, d, f, s, 66, k + 1)
    c = d * (G0 + 30)
    h = 0.0
    for i, r in enumerate((104, 80, 59, 40)):
        w.part = "trunk"
        w.plate(c + d * (h + 24), f, d, (17, 17, 52), W.TEAMS[(k + 2) % 3])
        h += 48 + r
        w.part = "leaf"
        blob(w, c + d * h, (f * r, s * r, d * r * 0.92), W.TEAMS[(k + (i % 2)) % 3])
        h += r * 0.92
    w.part = "leaf"
    for i in range(6):
        e = math.tau * i / 6
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(c + d * (h + 20) + o * 8, W.unit(o + d * 0.3), W.unit(d - o * 0.2), (13, 6, 42), W.TEAMS[(k + 1) % 3])


def ring(w, d, k):
    """A hoop standing on edge, with two smaller ones leaning on it."""
    f, s = axes(d, 2.0)
    for R, r, x, y, tilt, hue in ((168, 34, 0, 0, 0.0, k), (92, 25, 150, 84, 0.5, k + 1), (92, 25, -150, -84, 0.5, k + 1)):
        u = W.unit(d * G0 + f * x + s * y)
        a = W.unit(f * math.cos(tilt) + s * math.sin(tilt))
        a = W.unit(a - u * (a @ u))
        b = np.cross(u, a)
        c = u * (G0 + R + r - 6)
        n = round(math.tau * R / 26)
        w.part = "leaf"
        for i in range(n):
            e = math.tau * i / n
            o = a * math.cos(e) + u * math.sin(e)
            g = np.cross(b, o)
            m = round(math.tau * r / 27)
            for j in range(m):
                q = math.tau * (j + 0.5 * (i % 2)) / m
                z = o * math.cos(q) + b * math.sin(q)
                w.plate(c + o * R + z * r, z, g, (math.tau * r / m * 0.90, 8, math.tau * (R + r * math.cos(q)) / n * 0.92), W.TEAMS[hue % 3] if (i + j) % 7 else W.BLUE)


def peacock(w, d, k):
    f, s = axes(d, 0.2)
    c = d * (G0 - 6)
    at = lambda x, y, h: c + f * x + s * y + d * h
    body, tail, eye = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "leaf"
    blob(w, at(20, 0, 128), ((f + d * 0.25) * 92, s * 52, (d - f * 0.25) * 56), body)
    for i in range(7):                                           # the neck, up and a little back and then forward
        t = i / 6
        blob(w, at(92 + 26 * math.sin(2.4 * t), 0, 168 + 150 * t), (f * (33 - 13 * t), s * (31 - 13 * t), d * 20), body, 21.0)
    blob(w, at(112, 0, 336), (f * 30, s * 21, d * 22), body, 18.0)
    w.part = "trim"
    w.plate(at(150, 0, 332), s, f, (10, 9, 26), eye)
    for i in range(5):
        g = W.unit(d + f * 0.27 * (i - 2))
        w.plate(at(108, 0, 352) + g * 24, s, g, (4, 4, 40), tail)
        w.plate(at(108, 0, 352) + g * 50, s, g, (11, 6, 12), eye)
    for z in (1, -1):
        for i in range(3):
            w.plate(at(24, 26 * z, 14 + 27 * i), f, d, (9, 9, 25), eye)
    w.part = "tail"
    root = at(-44, 0, 96)
    back = W.unit(d - f * 0.30)
    for i in range(17):                                          # a wheel of long feathers, an eye on every one
        e = math.radians(-82 + 164 * i / 16)
        g = back * math.cos(e) + s * math.sin(e)
        n = W.unit(np.cross(s, back)) * -1
        q = np.cross(g, n)
        long = 330 if i % 2 else 278
        for j in range(8):
            x = 62 + (long - 62) * (j + 0.5) / 8
            wd = min(38, x * math.radians(10.2) * 0.90)
            w.plate(root + g * x - n * 0.00022 * x * x, n, g, (wd, 6, (long - 62) / 8 * 0.94), tail if (j + i) % 5 else W.BLUE)
        m = root + g * (long + 26) - n * 0.00022 * long * long
        for j in range(8):
            z = math.tau * j / 8
            o = g * math.cos(z) + q * math.sin(z)
            w.plate(m + o * 23, n, np.cross(n, o), (13, 7, 17), eye)
        w.plate(m + n * 3, n, g, (17, 8, 17), body)


def rabbit(w, d, k):
    f, s = axes(d, 2.6)
    c = d * (G0 - 8)
    at = lambda x, y, h: c + f * x + s * y + d * h
    fur, inner = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "leaf"
    blob(w, at(-26, 0, 116), ((f * 0.9 + d * 0.35) * 118, s * 88, (d * 0.95 - f * 0.35) * 98), fur)
    blob(w, at(78, 0, 238), (f * 66, s * 56, d * 58), fur, 23.0)
    for z in (1, -1):
        blob(w, at(-46, 74 * z, 66), (f * 74, s * 30, d * 58), fur)
        blob(w, at(76, 42 * z, 34), (f * 26, s * 22, d * 52), fur, 21.0)
        blob(w, at(20, 82 * z, 14), (f * 66, s * 24, d * 20), fur, 21.0)
        g = W.unit(d - f * (0.30 if z > 0 else 0.05) + s * 0.20 * z)
        b = W.unit(f - g * (f @ g))
        blob(w, at(56, 28 * z, 282) + g * 92, (g * 104, np.cross(g, b) * 27, b * 13), fur, 22.0)
        w.part = "trim"
        for i in range(5):
            w.plate(at(56, 28 * z, 282) + g * (44 + 27 * i) + b * 17, b, g, (24 - 3 * abs(i - 2), 5, 25), inner)
        w.plate(at(112, 40 * z, 258), W.unit(f + s * z), d, (13, 7, 15), W.BLUE)
        for i in range(3):
            w.plate(at(142, 34 * z, 226 + 8 * i), d, W.unit(s * z + f * 0.2 + d * 0.15 * (i - 1)), (3.5, 3.5, 46), W.BLUE)
        w.part = "leaf"
    w.part = "trim"
    w.plate(at(146, 0, 240), f, s, (11, 8, 15), inner)
    w.part = "leaf"
    blob(w, at(-150, 0, 88), (f * 33, s * 33, d * 33), W.BLUE, 20.0)


def shears(w, c, d, g, k, gape):
    """Two blades, one screw, two handles, all of it in the air."""
    s = np.cross(d, g)
    hue, grip = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "shears"
    for z in (1, -1):
        h = W.unit(g * math.cos(gape) + s * z * math.sin(gape))
        q = np.cross(d, h) * z
        lift = d * 5 * z
        for i in range(7):
            wd = 34 - 3.6 * i
            w.plate(c + h * (26 + 34 * i) + q * wd * 0.42 + lift, d, W.unit(h - q * 0.05), (wd, 6, 32), W.BLUE)
            w.plate(c + h * (26 + 34 * i) + q * (wd + 3) + lift, d, h, (5, 9, 32), hue)
        for i in range(6):
            w.plate(c - h * (24 + 31 * i) - q * 9 * math.sin(0.5 * i) + lift, d, h, (12 if i < 2 else 22, 12 if i < 2 else 20, 29), W.BLUE if i < 2 else grip)
    for i in range(8):
        e = math.tau * i / 8
        o = g * math.cos(e) + s * math.sin(e)
        w.plate(c + o * 9, o, d, (7, 5, 30), hue)


def clippings(w, p, d, g, k):
    rng = np.random.default_rng(SEED + k)
    w.part = "clipping"
    for i in range(34):
        t = rng.uniform(0, 1)
        q = p + W.unit(rng.normal(size=3)) * rng.uniform(20, 95) * (0.4 + t) - d * 260 * t
        if np.linalg.norm(q) > G0 + 12:
            n = W.unit(rng.normal(size=3))
            w.plate(q, n, W.tangent_pair(n)[0], (11, 4, 19), W.TEAMS[k % 3])


CORNERS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]


def small(w):
    """The ones that were easy: cones, and cakes of three round shelves."""
    for k, d in enumerate(CORNERS):
        f, s = axes(d, 0.6 * k)
        hue = W.TEAMS[(k // 2) % 3]
        tub(w, d, f, s, 48, k)
        c = d * (G0 + 40)
        w.part = "leaf"
        if k % 2:
            tall = 262
            for i in range(9):
                r = 74 * (1 - (i + 0.5) / 9) + 5
                n = max(4, round(math.tau * r / 27))
                for j in range(n):
                    e = math.tau * (j + 0.5 * (i % 2)) / n
                    o = f * math.cos(e) + s * math.sin(e)
                    w.plate(c + d * tall * (i + 0.5) / 9 + o * r, W.unit(o + d * 0.27), W.unit(d - o * 0.27), (math.tau * r / n * 0.91, 8, tall / 9 * 0.94), hue if (i + j) % 6 else W.BLUE)
        else:
            w.part = "trunk"
            for i in range(6):
                w.plate(c + d * (20 + 40 * i), f, d, (15, 15, 38), W.TEAMS[(k // 2 + 2) % 3])
            w.part = "leaf"
            for h, R in ((62, 96), (150, 72), (232, 47)):
                for r in np.arange(R - 13, 14, -26):
                    n = max(4, round(math.tau * r / 27))
                    for j in range(n):
                        e = math.tau * j / n
                        o = f * math.cos(e) + s * math.sin(e)
                        w.plate(c + d * (h + 0.13 * (R - r)) + o * r, d, np.cross(d, o), (24, 22 if r > R - 14 else 9, math.tau * r / n * 0.92), hue if j % 5 else W.BLUE)


def ground(w):
    """Low borders looping about on gravel, the kind you can only follow from above."""
    w.part = "border"
    for k, d in enumerate(SPOTS):
        f, s = axes(d, 0.0)
        for z, hue in ((0.0, 0), (0.5, 1)):
            P = []
            for t in np.linspace(0, math.tau, 300):
                r = 262 + 34 * math.cos(8 * t + math.tau * z)
                P.append((d * math.cos(r / G0) + (f * math.cos(t) + s * math.sin(t)) * math.sin(r / G0)) * (G0 + 5))
            P = W.resample(np.array(P), 25)
            for i in range(len(P) - 1):
                m = (P[i] + P[i + 1]) / 2
                g = W.unit(P[i + 1] - P[i])
                w.plate(m, W.unit(m), g, (15, 21, 24), W.TEAMS[(k + hue) % 3])
    for i, d in enumerate(W.fibonacci(2000) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        w.part = "gravel"
        w.plate(d * (G0 - 15), d, t, (27, 5, 29), W.TEAMS[(k + 2) % 3] if 196 < q < 218 else W.BLUE)
        if i % 41 == 0 and q > 150:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def cuts():
    out = []
    for k, (n, x, y, h, gx, gy, lean) in enumerate(((0, 250, 60, 470, -1, 0.1, 0.35), (4, 300, -170, 330, -0.8, 0.5, 0.2))):
        d = SPOTS[n]
        f, s = axes(d, 0.4 if n == 0 else 0.2)
        out.append((d * G0 + f * x + s * y + d * h, W.unit(d + 0.4 * s), W.unit(f * gx + s * gy - d * lean), k, d))
    return out


def build(w):
    corkscrew(w, SPOTS[0], 0)
    balls(w, SPOTS[1], 1)
    ring(w, SPOTS[2], 2)
    rabbit(w, SPOTS[3], 0)
    peacock(w, SPOTS[4], 1)
    corkscrew(w, SPOTS[5], 2)
    for c, n, g, k, d in cuts():
        g = W.unit(g - n * (g @ n))
        shears(w, c, n, g, k, 0.34)
        clippings(w, c + g * 150, d, g, k)
    small(w)
    ground(w)
    land.first(w, "trim", "shears", "tail", "clipping", "trunk", "leaf", "tub", "border", "gravel")


def by(k, u, v, h, th=170, fov=82):
    d = SPOTS[k]
    f, s = axes(d, (0.4, 1.1, 2.0, 2.6, 0.2, 0.4)[k])
    c = d * G0
    return {"pos": (c + f * u + s * v + d * h).tolist(), "target": (c + d * th).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "peacock": by(4, 500, 220, 260, 220),
    "rabbit": by(3, 440, 230, 220),
    "screw": by(5, 420, 150, 400, 260),
    "ring": by(2, 90, 440, 210),
    "shears": by(0, 330, 420, 540, 380, 86),
}
PARTS = {"nucleus": "Rootball", "membrane": "Hares", "cytoplasm": ("Luck", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5))]
HIVES = []
