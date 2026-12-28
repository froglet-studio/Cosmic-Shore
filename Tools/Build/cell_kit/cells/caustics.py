"""If you lie on your back at the bottom and let your breath out, a little at a time, you can stay there for quite a while.

Nobody can say anything to you there. There is a net of light on everything, and on you as well, and it does not mind who you are.
"""
import math

import numpy as np

import land
import world as W

KEY = "caustics"
SEED = 1621
NAME = "At the Bottom of the Deep End"
DESCRIPTION = "You are under water, and the whole surface is overhead with the sun coming down through it. Every wave bends the light a little, so it falls in slanting shafts and gathers on the floor into a bright net that joins up all the way round the world. Swim up a shaft to the wave that made it, and pass through a few of the rings that somebody has thrown in."
ORIGIN = {
    "maker": "the sun, and a surface that will not keep still",
    "today": "water here is looked at from above (Great Wave, Two Stones in a Pond)",
    "needs": "a pattern on the floor whose cause is on the ceiling",
}
H = W.frame([0.52, 0.65, 0.56], [0.83, -0.12, -0.54])
G0, SKIN = 456.0, 985.0
_rng = np.random.default_rng(SEED)
WAVES = [(W.unit(_rng.normal(size=3)) * f, _rng.uniform(0, math.tau), a) for f, a in
         ((9.0, 1.0), (10.5, 1.0), (12.0, 0.9), (13.5, 0.8), (8.0, 0.9), (16.0, 0.5), (19.0, 0.35), (11.2, 0.9))]


def wave(D):
    """How high the surface is, and which way it slopes, from a few trains of waves crossing."""
    h = np.zeros(len(D))
    g = np.zeros((len(D), 3))
    for k, p, a in WAVES:
        q = D @ k + p
        h += a * np.sin(q)
        g += (a * np.cos(q))[:, None] * k[None, :]
    g -= D * np.sum(g * D, axis=1)[:, None]
    return h / 2.4, g / 2.4


BEND = 0.0135


def fall(D):
    """Where the light that goes in at D comes down. It is bent towards the crests, which is what gathers it."""
    _, g = wave(D)
    P = D + BEND * g
    return P / np.linalg.norm(P, axis=1)[:, None]


def tiles():
    """The floor, in rings, and how much light has come down on each piece of it."""
    A = H[:, 1]
    out = []
    m = 53
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 29))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            out.append((A * math.cos(q) + o * math.sin(q), np.cross(A, o), math.tau * r / n))
    return out


def light(D):
    F = fall(W.fibonacci(90000))
    best = np.empty(len(F), int)
    for s in range(0, len(F), 6000):
        best[s:s + 6000] = np.argmax(F[s:s + 6000] @ D.T, axis=1)
    return np.bincount(best, minlength=len(D)).astype(float)


def floor(w):
    T = tiles()
    D = np.array([t[0] for t in T])
    L = light(D) / np.array([t[2] for t in T])
    order = np.argsort(np.argsort(L)) / len(L)
    S = W.fibonacci(3) @ H.T
    bright = []
    for i, (d, t, wide) in enumerate(T):
        w.part = "net" if order[i] > 0.75 else "floor"
        k = min(2, int((d @ H[:, 1] + 1) * 1.5))
        if order[i] > 0.75:
            w.plate(d * (G0 - 8), d, t, (26, 9, wide * 0.97), W.TEAMS[k])
            if order[i] > 0.94:
                bright.append(d)
        else:
            w.plate(d * (G0 - 18), d, t, (25.5, 5, wide * 0.95), W.BLUE)
            if order[i] < 0.30 and i % 5 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 5) % 3])
    return bright


def shafts(w, bright):
    """From the brightest places, back up along the light to wherever on the surface it came in."""
    D = W.fibonacci(26000)
    F = fall(D)
    chosen = []
    for d in bright:
        if all(d @ q < math.cos(0.27) for q in chosen):
            chosen.append(d)
    w.part = "shaft"
    for n, d in enumerate(chosen[:46]):
        near = np.where(F @ d > math.cos(0.022))[0]
        if len(near) < 4:
            continue
        src = D[near]
        far = np.argsort(src @ d)
        pick = [src[far[0]], src[far[len(far) // 2]], src[far[-1]]] if n % 2 else [src[far[0]], src[far[-1]]]
        for q, s in enumerate(pick):
            a, b = s * (SKIN - 26), d * (G0 + 6)
            P = W.resample(np.array([a, b]), 44)
            g = W.unit(b - a)
            u = W.tangent_pair(g)[0]
            for j in range(len(P) - 1):
                t = (j + 0.5) / (len(P) - 1)
                w.plate((P[j] + P[j + 1]) / 2, u, g, (15 - 9 * t, 4, 41), W.TEAMS[min(2, int((d @ H[:, 1] + 1) * 1.5))] if q == 0 else W.BLUE)


def surface(w):
    """From underneath, in lines that follow the crests, with the sky showing between."""
    A = H[:, 1]
    w.part = "skin"
    m = 62
    for j in range(2, m - 1):
        q = math.pi * j / m
        n = max(5, round(math.tau * SKIN * math.sin(q) / 52))
        E = np.array([math.tau * i / n for i in range(n + 1)])
        D = np.array([A * math.cos(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.sin(q) for e in E])
        h, g = wave(D)
        for i in range(n):
            if h[i] + h[i + 1] < 0.55:                           # only the crests, or nobody could see out
                continue
            p0, p1 = D[i] * (SKIN + 20 * h[i]), D[i + 1] * (SKIN + 20 * h[i + 1])
            v = p1 - p0
            u = W.unit(D[i] - 0.05 * g[i])
            w.plate((p0 + p1) / 2, W.unit(u - W.unit(v) * (u @ W.unit(v))), W.unit(v), (25, 5, np.linalg.norm(v) * 0.94), W.BLUE)


def torus(w, c, up, R, r, n, sides, hue, trim, part):
    a, b = W.tangent_pair(up)
    w.part = part
    for i in range(n):
        e = math.tau * i / n
        o = a * math.cos(e) + b * math.sin(e)
        for j in range(sides):
            q = math.tau * (j + 0.5) / sides
            u = o * math.cos(q) + up * math.sin(q)
            w.plate(c + o * R + u * r, u, np.cross(up, o), (2 * r * math.tan(math.pi / sides) * 0.93, 5, math.tau * (R + r * math.cos(q)) / n * 0.93), hue if (i * 4 // n) % 2 else trim)


def toys(w):
    """What was thrown in, and what was left floating."""
    P = W.fibonacci(30) @ W.frame([0.2, 0.9, 0.4], [1, 0, 0]).T
    for k in range(9):                                           # dive rings, sinking, tilted however they like
        d = P[(3 * k + 1) % 30]
        a, b = W.tangent_pair(d)
        up = W.unit(a * math.cos(2 * k) + b * math.sin(2 * k) + d * 0.5 * math.sin(3 * k))
        torus(w, d * (565 + 43 * (k % 5)), up, 68, 9, 16, 4, W.TEAMS[k % 3], W.TEAMS[k % 3], "ring")
    for k in range(6):                                           # rubber rings, seen from below
        d = P[(5 * k + 3) % 30]
        torus(w, d * (SKIN - 34), d, 74, 30, 14, 6, W.TEAMS[(k + 1) % 3], W.BLUE, "float")
    for k in range(4):                                           # and ladders down the side, except there is no side
        d = P[(7 * k + 12) % 30]
        a, b = W.tangent_pair(d)
        w.part = "ladder"
        for z in (1, -1):
            for j in range(9):
                w.plate(d * (SKIN - 40 - 34 * j) + a * 33 * z, b, d, (9, 9, 33), W.BLUE)
            w.plate(d * (SKIN - 18) + a * 33 * z - b * 15, a, W.unit(b - d), (9, 9, 36), W.BLUE)
        for j in range(7):
            w.plate(d * (SKIN - 62 - 43 * j), d, a, (15, 6, 58), W.TEAMS[k % 3])


def build(w):
    toys(w)
    bright = floor(w)
    shafts(w, bright)
    surface(w)
    land.first(w, "ring", "float", "ladder", "net", "shaft", "skin", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def at(v, r):
    return W.unit(H @ np.array(v, float)) * r


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "down": look(at((0.6, 0.5, 0.7), 900), at((0.4, 0.4, 0.8), 456), 92),
    "along": look(at((1, 0.2, 0), 610), at((0.6, 0.3, 0.75), 620), 96),
    "up": look(at((-0.6, 0.4, 0.7), 500), at((-0.4, 0.3, 0.9), 985), 100),
    "net": look(at((0.1, -0.8, 0.6), 760), at((0.3, -0.9, 0.3), 456), 84),
    "rings": look(at((-1, 0.1, -0.3), 720), at((-0.5, 0.2, -0.85), 660), 92),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Ripples", "cytoplasm": ("Minnow", "streams"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 6), ("Hippo", "Space", 3), ("Dragonfly", "Time", 4), ("Firefly", "Charge", 5))]
HIVES = []
