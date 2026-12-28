"""You wanted the big one at the top.

You got the one that you always get. Have you got another coin?
"""
import math

import numpy as np

import land
import world as W

KEY = "gumballs"
SEED = 1693
NAME = "Not the One I Wanted"
DESCRIPTION = "Six gumball machines as tall as towers stand round the world, each a glass globe full of balls on a painted base. Under each globe the balls come down a spiral slide you can see and fly into, roll out through the flap, and go off across the floor. Go in at the top, where the lid is off, and follow one all the way round."
ORIGIN = {
    "maker": "a sweet shop, a coin and a wish for the big one at the top",
    "today": "things that roll here run on marble tracks (Marble Run) or fall as dice (Lucky Seven)",
    "needs": "a globe with an inside, and a way down out of it",
}
H = W.frame([0.49, 0.74, 0.46], [0.86, -0.23, -0.45])
G0 = 456.0
N = 6
SPOTS = W.fibonacci(N) @ H.T
BALL = 19.0
GLOBE, MID = 122.0, 336.0                                        # the glass, and how high its middle is
NECK = 212.0


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.5 + 1.9 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def gum(w, c, up, team, R=BALL, spin=0.0):
    """One of them: twelve faces, round enough."""
    a, b = W.tangent_pair(up)
    for z, n in ((1, 1), (0.45, 5), (-0.45, 5), (-1, 1)):
        for i in range(n):
            e = math.tau * (i + (0.5 if z < 0 else 0)) / n + spin
            o = a * math.cos(e) + b * math.sin(e)
            v = up * z if n == 1 else W.unit(o * math.sqrt(1 - z * z) + up * z)
            w.plate(c + v * (R - 3), v, a if n == 1 else np.cross(up, o), (R * 0.84, 4.5, R * 0.90), team)


def machine(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    ring = lambda e: f * math.cos(e) + s * math.sin(e)
    w.part = "base"                                              # eight sides, open in front and behind so that you can see the slide
    for h, r in ((8, 104), (34, 92)):
        for i in range(8):
            o = ring(math.tau * (i + 0.5) / 8)
            w.plate(d * (G0 + h) + o * r, W.unit(o + d * 0.3), np.cross(d, o), (25, 12, 2 * r * math.tan(math.pi / 8) * 0.95), trim if h == 8 else hue)
    for i in range(8):
        e = math.tau * (i + 0.5) / 8
        o = ring(e)
        for h in range(4):
            w.plate(d * (G0 + 66 + 34 * h) + o * (90 - 3 * h), o, d, (14, 13, 32), trim)
    for i in range(8):
        e = math.tau * i / 8
        o = ring(e)
        w.plate(d * (G0 + 184) + o * 78, o, np.cross(d, o), (26, 9, 60), hue)
        w.plate(d * (G0 + 205) + o * 90, W.unit(d + o * 0.4), np.cross(d, o), (24, 9, 70), trim)
    w.part = "dial"                                              # turn it all the way
    c = d * (G0 + 148) + f * 92
    for i in range(12):
        e = math.tau * i / 12
        o = s * math.cos(e) + d * math.sin(e)
        w.plate(c + o * 27, f, np.cross(f, o), (9, 10, 13.5), hue)
    v = s * math.cos(0.5 + k) + d * math.sin(0.5 + k)
    w.plate(c + f * 8, f, v, (12, 16, 58), trim)
    w.part = "flap"
    c = d * (G0 + 40) + f * 118
    w.plate(c + d * 40, W.unit(f + d * 1.1), s, (34, 6, 52), hue)
    for z in (-1, 1):
        w.plate(c + s * 30 * z + d * 10, s, f, (44, 6, 44), hue)
    w.part = "glass"                                             # hoops and ribs, no panes
    for z, wide in ((-0.80, 8), (-0.40, 5), (0.0, 7), (0.42, 5)):
        r = GLOBE * math.sqrt(1 - z * z)
        n = round(math.tau * r / 29)
        for i in range(n):
            o = ring(math.tau * i / n)
            w.plate(d * (G0 + MID + GLOBE * z) + o * r, W.unit(o * r + d * GLOBE * z), np.cross(d, o), (wide, 5, math.tau * r / n * 0.95), W.BLUE)
    for i in range(12):
        o = ring(math.tau * (i + 0.5) / 12)
        for j in range(8):
            a = -0.90 + 1.72 * (j + 0.5) / 8
            v = o * math.cos(a) + d * math.sin(a)
            w.plate(d * (G0 + MID) + v * GLOBE, v, W.unit(d * math.cos(a) - o * math.sin(a)), (5, 5, 1.72 * GLOBE / 8 * 0.94), W.BLUE)
    w.part = "lid"                                               # off, and leaning
    c = d * (G0 + MID + GLOBE + 44) + s * 74
    tip = W.unit(d + s * 0.7)
    a = W.unit(f - tip * (f @ tip))
    b = np.cross(tip, a)
    for j, r in enumerate((13, 38, 62)):
        n = max(6, round(math.tau * r / 28))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * r - tip * 0.004 * r * r, W.unit(tip + o * 0.008 * r), np.cross(tip, o), (23.5, 7, math.tau * r / n * 0.95), trim if j == 1 else hue)
    gum(w, c + tip * 26, tip, trim, 17)
    w.part = "gum"                                               # packed as they settle, more or less, and lower on one side
    rng = np.random.default_rng(SEED + k)
    count = 0
    step = 2 * BALL * 1.04
    for h in range(6):
        z = -GLOBE + 30 + h * step * 0.80
        reach = math.sqrt(max(0, (GLOBE - BALL - 5) ** 2 - z * z))
        for x in range(-4, 5):
            for y in range(-4, 5):
                p = np.array([(x + 0.5 * (y % 2) + 0.5 * (h % 2)) * step, (y + 0.33 * (h % 2)) * step * 0.866])
                if np.hypot(*p) > reach or z > 8 + 0.30 * p[0] or (z < 0 and np.hypot(*p) < reach - 48):
                    continue
                team = (hue, trim, W.TEAMS[(k + 2) % 3], W.BLUE)[int(rng.integers(4))]
                gum(w, d * (G0 + MID + z) + f * p[0] + s * p[1], W.unit(rng.normal(size=3)), team)
                count += 1
    w.part = "slide"                                             # two turns and a half, then out under the flap
    n = 44
    P = []
    for i in range(n + 1):
        t = i / n
        e = math.tau * 2.0 * t + math.pi
        r = 20 + 34 * min(1, 3 * t)
        P.append(d * (G0 + NECK - 6 - 168 * t) + ring(e) * r)
    for i in range(1, n):
        g = W.unit(P[i + 1] - P[i - 1])
        o = W.unit(P[i] - d * (P[i] @ d))
        L = np.linalg.norm(P[i + 1] - P[i - 1]) / 2
        u = W.unit(np.cross(g, np.cross(d, g)))
        w.plate(P[i], u, g, (31, 5, L * 0.93), W.BLUE)
        w.plate(P[i] + o * 18 + u * 8, o, g, (15, 4, L * 0.93), trim)
    w.part = "falling"
    for i in (6, 17, 27, 36):
        u = d
        gum(w, P[i] + u * (BALL - 1), W.unit(rng.normal(size=3)), (hue, W.TEAMS[(k + 2) % 3])[i % 2], 15)


def loose(w):
    """The ones that got away, each with the way that it came."""
    for k in range(N):
        d, f, s = axes(k)
        for q in range(4):
            a = (-0.55, -0.1, 0.35, 0.8)[q]
            g = f * math.cos(a) + s * math.sin(a)
            far = (0.52, 0.78, 0.62, 0.44)[q]
            u = d * math.cos(far) + g * math.sin(far)
            if np.max(np.delete(SPOTS, k, 0) @ u) > math.cos(0.36):
                continue
            w.part = "loose"
            gum(w, u * (G0 + 14), W.unit(u + g), W.TEAMS[(k + q) % 3], 24)
            w.part = "trail"
            for i in range(6):
                e = far - 0.10 - 0.042 * i
                v = d * math.cos(e) + g * math.sin(e)
                w.plate(v * (G0 - 8), v, g * math.cos(e) - d * math.sin(e), (9 - i, 4, 15), W.TEAMS[(k + q) % 3])


def coins(w):
    n = 0
    for d in W.fibonacci(70) @ H.T:
        if np.max(SPOTS @ d) > math.cos(0.62) or n >= 7:
            continue
        a, b = W.tangent_pair(d)
        t = 2.2 * n
        g = a * math.cos(t) + b * math.sin(t)
        tip = W.unit(d * 0.35 + g) if n % 2 else W.unit(d + g * 0.12)
        c = d * (G0 + (46 if n % 2 else 4))
        a = W.unit(np.cross(tip, d) if n % 2 else g - tip * (g @ tip))
        b = np.cross(tip, a)
        w.part = "coin"
        for i in range(18):
            e = math.tau * i / 18
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * 48, tip, np.cross(tip, o), (11, 13, 16), W.TEAMS[n % 3])
        for x in range(-1, 2):
            w.plate(c + a * 21 * x, tip, b, (19.5, 8, 76 - 16 * abs(x)), W.TEAMS[(n + 1) % 3] if x == 0 else W.BLUE)
        n += 1


def floor(w):
    """A shop floor in big checks."""
    A = H[:, 1]
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = int(np.argmax(SPOTS @ d))
            far = math.acos(np.clip(SPOTS[k] @ d, -1, 1)) * G0
            w.part = "floor"
            w.plate(d * (G0 - 20), d, np.cross(A, o), (29, 6, math.tau * r / n * 0.95), W.TEAMS[k % 3] if 150 < far < 185 else W.BLUE)
            if far > 215 and (i + 5 * j) % 8 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        machine(w, k)
    loose(w)
    coins(w)
    floor(w)
    land.first(w, "falling", "gum", "dial", "flap", "lid", "slide", "loose", "coin", "base", "glass", "trail", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, x, y, h, th, fov=80):
    d, f, s = axes(k)
    return look(d * (G0 + h) + f * x + s * y, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "front": by(1, 440, 90, 250, 230),
    "globe": by(3, 170, 210, 430, 320),
    "slide": by(4, 150, -40, 120, 120, 90),
    "top": by(0, 60, -190, 560, 330),
    "loose": by(2, 470, 330, 170, 130, 84),
}
PARTS = {"nucleus": "Orrery", "membrane": "Lampions", "cytoplasm": ("Coin", "clumps"), "sky": "Wasburied"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Trumpet", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Hummingbird", "Time", 5), ("Firefly", "Charge", 5), ("Jerboa", "Space", 4))]
HIVES = []
