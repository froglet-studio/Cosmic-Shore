"""Air would rather not be bothered.

Give it something round and it goes politely round. Give it something flat and it stops dead, thinks about it, and then falls off the edges in a temper, first
one side and then the other. You can hear that. It is the noise a wire makes in a gale.
"""
import math

import numpy as np

import land
import world as W

KEY = "slipstream"
SEED = 1489
NAME = "The Easiest Way Past"
DESCRIPTION = "One wind is drawn in ribbons right round the world, and five things are standing in its way. It slides round the ball, lifts over the wing, closes up behind the teardrop, and breaks into curls behind the slab and the post. Pick a ribbon and ride it, and see what it does when it gets there."
ORIGIN = {
    "maker": "a wind that has been made to leave a mark",
    "today": "wind here is known by what it bends (Windbent, Dust Devils)",
    "needs": "ribbons that go where air really goes round a shape",
}
H = W.frame([0.40, 0.80, 0.44], [0.9, -0.25, -0.35])
G0 = 456.0
UP = H[:, 1]
MID = 812.0                                                      # how far out the middle of the wind is
THINGS = ("ball", "slab", "wing", "post", "drop")
AT = [math.tau * k / 5 for k in range(5)]
SIZE = {"ball": 142.0, "slab": 118.0, "wing": 96.0, "post": 72.0, "drop": 112.0}


def place(x, y, z):
    """x along the wind, y toward the pole, z away from the core."""
    r = MID + z
    e = x / MID
    q = y / MID
    return (UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)) * r


def pushed(x, y0, z0):
    """Where the ribbon that started at (y0, z0) is by the time it gets to x."""
    y, z = y0, z0
    for k, kind in enumerate(THINGS):
        dx = (x - AT[k] * MID + math.pi * MID) % (math.tau * MID) - math.pi * MID
        if abs(dx) > 520:
            continue
        a = SIZE[kind]
        if kind in ("ball", "drop", "slab"):
            # round a ball: along a stream surface p*p*(1 - a^3/r^3) does not change
            q0 = math.hypot(y0, z0)
            long = dx / 2.3 if kind == "drop" and dx > 0 else dx * (1.35 if kind == "slab" and dx < 0 else 0.42 if kind == "slab" else 1.0)
            lo, hi = q0, q0 + 2 * a
            for _ in range(26):
                p = (lo + hi) / 2
                r = math.hypot(p, long)
                val = p * p * (1 - (a / r) ** 3) if r > a else -1
                lo, hi = (p, hi) if val < q0 * q0 else (lo, p)
            s = hi / max(q0, 1e-6)
            y, z = y * s, z * s
        elif kind == "post":                                     # a post stands up through it, so everything goes left or right
            q0 = abs(y0)
            lo, hi = q0, q0 + 2 * a
            for _ in range(26):
                p = (lo + hi) / 2
                r = math.hypot(p, dx * (0.55 if dx > 0 else 1))
                val = p * (1 - (a / r) ** 2) if r > a else -1
                lo, hi = (p, hi) if val < q0 else (lo, p)
            y = math.copysign(hi, y0 if y0 else 1) + (y - y0)
        else:                                                    # over the wing it is lifted, and let down behind lower than it came
            near = math.exp(-(y0 / 210.0) ** 4)
            t = dx / 150.0
            over = 1 if z0 > -8 else -1
            swell = 46 * math.exp(-t * t) * math.exp(-abs(z0) / 120) * over
            wash = -30 / (1 + math.exp(-1.6 * (t - 0.5))) * math.exp(-abs(z0) / 170) * math.exp(-(max(0, t - 1.2) / 1.6) ** 2)
            z += near * (swell + wash + 16 * math.exp(-(t + 1.1) ** 2))
    return y, z


def curls(dx, y, z, kind, k):
    """What a blunt thing leaves behind it: a row of curls, off one side and then the other."""
    if kind == "post":
        out = 0.0
        if 60 < dx < 620 and abs(y) < 170:
            out = 62 * math.sin(math.tau * (dx - 60) / 235) * min(1, (dx - 60) / 120) * max(0, 1 - (dx - 60) / 560)
        return y + out, z
    if kind == "slab":
        if 50 < dx < 520 and math.hypot(y, z) < 190:
            amp = 46 * min(1, (dx - 50) / 110) * max(0, 1 - (dx - 50) / 470)
            e = math.tau * (dx - 50) / 190
            return y + amp * math.cos(e), z + amp * math.sin(e)
    return y, z


FAR = (26, 78, 134, 194, 258)                                    # one sheet of ribbons lying flat and one standing on edge, so that both ways round can be seen
SEEDS = [(y * z, 0.0) for y in FAR for z in (1, -1)] + [(0.0, y * z) for y in FAR for z in (1, -1)]


def ribbons(w):
    N = 760
    for n, (y0, z0) in enumerate(SEEDS):
        P = []
        for i in range(N + 1):
            x = math.tau * MID * i / N
            y, z = pushed(x, y0, z0)
            for k, kind in enumerate(THINGS):
                dx = (x - AT[k] * MID + math.pi * MID) % (math.tau * MID) - math.pi * MID
                if kind in ("post", "slab") and dx > 0:
                    y, z = curls(dx, y, z, kind, k)
            P.append(place(x, y, z))
        P = np.array(P)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        hue = W.TEAMS[(0, 2, 1, 2, 0)[FAR.index(max(abs(y0), abs(z0)))]]
        s, k = 40.0 * (n % 5), 0
        while s < L[-1] - 40:                                    # long dashes, so that there is a way out of the middle
            a, b = (np.array([np.interp(q, L, P[:, j]) for j in range(3)]) for q in (s, s + 37))
            if (k + 3 * n) % 9 < 7:
                g = b - a
                m = (a + b) / 2
                u = W.unit(m)
                w.part = "wind"
                w.plate(m, W.unit(u - g * (u @ g) / (g @ g)), W.unit(g), (21, 5, 36), hue if (k + 3 * n) % 9 else W.BLUE)
            s += 39.5
            k += 1


def things(w):
    for k, kind in enumerate(THINGS):
        c = place(AT[k] * MID, 0, 0)
        d = W.unit(c)
        f = W.unit(place(AT[k] * MID + 5, 0, 0) - place(AT[k] * MID - 5, 0, 0))
        s = np.cross(d, f)
        hue, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
        a = SIZE[kind] - 22
        w.part = "thing"
        if kind in ("ball", "drop"):
            tail = 2.3 if kind == "drop" else 1.0
            rows = 9 if kind == "ball" else 13
            t = np.linspace(0, math.pi, rows + 1)
            X = [-a * math.cos(q) * (tail if q > math.pi / 2 else 1) for q in t]
            R = [a * math.sin(q) * (math.sin(q) ** (0.35 if q > math.pi / 2 and kind == "drop" else 0)) for q in t]
            for i in range(rows):
                L = math.hypot(X[i + 1] - X[i], R[i + 1] - R[i])
                r = (R[i] + R[i + 1]) / 2
                m = max(5, round(math.tau * r / 27))
                g0, g1 = (X[i + 1] - X[i]) / L, (R[i + 1] - R[i]) / L
                for j in range(m):
                    e = math.tau * j / m
                    o = d * math.cos(e) + s * math.sin(e)
                    w.plate(c + f * (X[i] + X[i + 1]) / 2 + o * r, o * g0 - f * g1, f * g0 + o * g1, (math.tau * r / m * 0.92, 6, L * 0.94), trim if i in (rows // 3, rows - 2) else hue)
        elif kind == "slab":
            for i in range(4):
                for j in range(4):
                    for x in (-14, 14):
                        w.plate(c + f * x + d * (i - 1.5) * 46 + s * (j - 1.5) * 46, f, s, (43, 6, 43), trim if (i + j) % 2 else hue)
        elif kind == "post":
            for h in range(17):
                z = G0 - MID + 14 + 38 * h
                if MID + z > 1140:
                    break
                for j in range(8):
                    e = math.tau * j / 8
                    o = f * math.cos(e) + s * math.sin(e)
                    w.plate(c + d * z + o * 46, o, d, (34, 6, 36), trim if h % 5 == 2 else hue)
        else:                                                    # a real wing section, round at the front and sharp behind
            chord = 290.0
            sec = []
            for q in np.linspace(0, math.tau, 19)[:-1]:
                x = 0.5 * (1 + math.cos(q))
                t = 0.60 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4) * 1.45
                camber = 0.16 * x * (1 - x) * 1.6
                sec.append((chord * (x - 0.42), chord * (camber + math.copysign(t, math.sin(q)) * 0.62)))
            for j in range(9):
                y = (j - 4) * 38
                small = 1 - 0.07 * abs(j - 4)
                for i in range(18):
                    (x0, z0), (x1, z1) = sec[i], sec[(i + 1) % 18]
                    L = math.hypot(x1 - x0, z1 - z0)
                    if L < 4:
                        continue
                    g = f * (x1 - x0) / L + d * (z1 - z0) / L
                    n = np.cross(s, g)
                    w.plate(c + (f * (x0 + x1) / 2 + d * (z0 + z1) / 2) * small + s * y, n, s, (L * small * 0.92, 5, 36), trim if j in (0, 8) else hue if j % 4 else W.BLUE)
        if kind != "post":                                       # it stands on a sting, as they do
            w.part = "stand"
            low = {"ball": 122, "slab": 96, "wing": 40, "drop": 92}[kind]
            top = MID - low
            m = round((top - G0) / 38)
            for i in range(m):
                p = d * (G0 + (top - G0) * (i + 0.5) / m)
                w.plate(p, s, d, (22 - 9 * i / m, 8, (top - G0) / m * 0.94), W.BLUE if i % 3 else trim)
        w.part = "stand"
        for j in range(10):
            e = math.tau * j / 10
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(d * (G0 + 3) + o * 58, W.unit(d + o * 0.5), np.cross(d, o), (22, 6, 34), trim)


FANS = [W.unit(H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) for e in (AT[0] + math.pi / 5, AT[2] + math.pi / 5)]


def fans(w):
    """Two of them, to keep it going. The blades are wide apart and everything here is meant to go through."""
    for k, d in enumerate(FANS):
        f = W.unit(np.cross(d, UP)) * -1
        s = np.cross(d, f)
        c = d * MID
        hue, trim = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
        w.part = "fan"
        for r, thick in ((322, 22), (338, 8)):
            n = round(math.tau * r / 38)
            for j in range(n):
                e = math.tau * j / n
                o = d * math.cos(e) + s * math.sin(e)
                w.plate(c + o * r, o if r == 322 else f, np.cross(f, o), (thick * 2 if r == 322 else 16, 7, 36), hue if j % 6 else W.BLUE)
        for i in range(6):
            e = math.tau * i / 6 + 0.3
            o = d * math.cos(e) + s * math.sin(e)
            q = np.cross(f, o)
            for j in range(7):
                r = 44 + 38 * j
                sweep = 0.0016 * r
                oo = o * math.cos(sweep) + q * math.sin(sweep)
                qq = np.cross(f, oo)
                twist = 1.15 - 0.10 * j
                for z in (1, -1):
                    wd = 30 + 5 * math.sin(math.pi * j / 6)
                    v = qq * math.cos(twist) + f * math.sin(twist)
                    w.plate(c + oo * r + v * z * wd / 2, np.cross(v, oo), oo, (wd * 0.93, 5, 36), trim if j < 6 else hue)
        for j in range(9):
            e = math.tau * j / 9
            o = d * math.cos(e) + s * math.sin(e)
            w.plate(c + o * 22, o, f, (14, 6, 62), hue)
            w.plate(c + o * 11 - f * 40, W.unit(o - f), W.unit(o + f), (12, 5, 27), hue)


def ground(w):
    """Ruled along the wind, with tufts of wool stuck down all over it to see which way it blows."""
    for i, d in enumerate(W.fibonacci(2000) @ H.T):
        t = np.cross(d, UP)
        t = -W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        q = math.asin(max(-1, min(1, d @ UP))) * G0 / 95
        on = min(q % 1, 1 - q % 1) < 0.15
        w.part = "floor"
        w.plate(d * (G0 - (9 if on else 15)), d, t, (27, 5, 30), W.TEAMS[2] if on else W.BLUE)
        if i % 13 == 5:
            w.part = "tuft"
            for j in range(3):
                g = W.unit(t + d * (0.55 - 0.22 * j))
                w.plate(d * (G0 + 7 + 7 * j) + t * (9 + 19 * j), np.cross(g, np.cross(d, t)), g, (5, 5, 19), W.TEAMS[0])
        elif i % 41 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    things(w)
    fans(w)
    ribbons(w)
    ground(w)
    land.first(w, "thing", "fan", "stand", "wind", "tuft", "floor")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": W.unit(t).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "ball": look(place(AT[0] * MID - 60, 420, 200), place(AT[0] * MID, 0, 0)),
    "slab": look(place(AT[1] * MID + 220, 430, 210), place(AT[1] * MID + 120, 0, 0), 86),
    "wing": look(place(AT[2] * MID + 30, 440, 60), place(AT[2] * MID, 0, 0)),
    "post": look(place(AT[3] * MID + 260, 60, 330), place(AT[3] * MID + 170, 0, 0), 88),
    "fan": look(FANS[0] * MID + UP * 60 + np.cross(FANS[0], UP) * 470, FANS[0] * MID, 88),
}
PARTS = {"nucleus": "Windings", "membrane": "Filings", "cytoplasm": ("Feather", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Ray", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
