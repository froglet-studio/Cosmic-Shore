"""There is always one that goes round and round the ring.

Everyone stops. The people who jumped are still in the air. It goes round once more, to be sure that they are all looking, and then it makes up its mind.
"""
import math

import numpy as np

import land
import world as W

KEY = "basketball"
SEED = 1579
NAME = "Round the Rim"
DESCRIPTION = "Twelve tall hoops with boards and nets stand all over a wooden floor, and the air between them is full of shots. Each one is drawn as a high arc of balls on its way from a painted spot to a ring. Follow a shot up over the top, drop through the ring and out of the bottom of the net, and look for the ball that cannot decide."
ORIGIN = {
    "maker": "a peach box nailed to a balcony",
    "today": "balls here are knocked along the ground (The Break, Oh, Was That Yours)",
    "needs": "a hole that is entered from above",
}
H = W.frame([0.54, 0.62, 0.57], [0.82, -0.12, -0.55])
G0 = 456.0
N = 12
SPOTS = W.fibonacci(N) @ H.T
RING, UP = 60.0, 250.0


def axes(k):
    """The way the board faces is towards the hoop next door but one."""
    d = SPOTS[k]
    order = np.argsort(-(SPOTS @ d))
    f = SPOTS[order[2]] - d * (SPOTS[order[2]] @ d)
    f = W.unit(f)
    return d, f, np.cross(d, f)


def rim(k):
    d, f, s = axes(k)
    tall = UP + 42 * (k % 3)
    return d * (G0 + tall) + f * 34, d, f, s, tall


def stand(w, k):
    c, d, f, s, tall = rim(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "ring"
    for i in range(16):
        e = math.tau * i / 16
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(c + o * RING, o, np.cross(d, o), (12, 10, math.tau * RING / 16 * 0.97), trim)
    w.part = "net"                                               # strings that cross, narrowing
    for i in range(10):
        for z in (1, -1):
            P = []
            for t in np.linspace(0.05, 1, 14):
                e = math.tau * i / 10 + z * 0.95 * t
                r = (RING - 5) * (1 - 0.42 * t + 0.10 * t * t) - (7 if z > 0 else 0)
                P.append(c - d * 108 * t + (f * math.cos(e) + s * math.sin(e)) * r)
            P = W.resample(np.array(P), 31)
            for j in range(len(P) - 1):
                g = W.unit(P[j + 1] - P[j])
                o = P[j] - c
                o = W.unit(o - d * (o @ d))
                w.plate((P[j] + P[j + 1]) / 2, W.unit(o - g * (o @ g)), g, (4.5, 4, 29), W.BLUE)
    w.part = "board"                                             # glass, so only its edges and the square
    b = c - f * (RING + 26) + d * 52
    for x, h, L, v in ((0, 78, 206, s), (0, -62, 206, s), (103, 8, 128, d), (-103, 8, 128, d)):
        for q in range(3):
            w.plate(b + s * x + d * h + v * L * ((q + 0.5) / 3 - 0.5), f, v, (14, 9, L / 3 * 0.95), hue)
    for x, h, L, v in ((0, 22, 80, s), (0, -34, 80, s), (40, -6, 44, d), (-40, -6, 44, d)):
        w.plate(b + s * x + d * h, f, v, (8, 6, L), trim)
    for x in (-68, 68):
        for h in (-28, 8, 44):
            w.plate(b + s * x + d * h, f, d, (3.5, 3.5, 30), W.BLUE)
    w.part = "post"                                              # a neck that comes up from behind and leans over
    P = [d * (G0 - 8) - f * 176]
    for t in np.linspace(0, 1, 16):
        P.append(d * (G0 + tall * (0.62 * t + 0.43 * t * t)) - f * (176 - 76 * t ** 2.2))
    P = W.resample(np.array(P), 32)
    for j in range(len(P) - 1):
        g = W.unit(P[j + 1] - P[j])
        w.plate((P[j] + P[j + 1]) / 2, s, g, (22, 20, 31), hue if j % 2 else trim)
    for i in range(6):
        e = math.tau * i / 6
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(d * (G0 - 2) - f * 182 + o * 36, W.unit(d + o * 0.5), o, (34, 9, 32), hue)


def ball(w, c, up, t, R, hue, part="ball", band=None):
    """Two halves and the line round the middle that the panels meet at."""
    f = W.unit(t - up * (t @ up))
    s = np.cross(up, f)
    w.part = part
    rows = 5 if R > 24 else 4
    for q in range(rows):
        lat = -math.pi / 2 + math.pi * (q + 0.5) / rows
        r = R * math.cos(lat)
        n = max(4, round(math.tau * r / (0.74 * R)))
        for i in range(n):
            e = math.tau * (i + 0.5 * (q % 2)) / n
            o = up * math.sin(lat) + (f * math.cos(e) + s * math.sin(e)) * math.cos(lat)
            w.plate(c + o * R, o, W.unit(np.cross(up, o)), (math.pi * R / rows * 0.84, 4, math.tau * r / n * 0.84), band if band is not None and q == rows // 2 else hue)


def shots(w):
    """From where the feet were to the middle of the ring. Five of them go in."""
    for k in range(N):
        c, d, f, s, tall = rim(k)
        hue = W.TEAMS[(k + 2) % 3]
        for m in range(2 if k % 2 else 1):
            e = (-0.7, 0.62)[m] + 0.25 * math.sin(k)
            far = 0.86 + 0.16 * (k % 3) - 0.25 * m
            o = f * math.cos(e) + s * math.sin(e)
            a = d * math.cos(far) + o * math.sin(far)
            start = a * (G0 + 70)
            goal = c + d * 8
            miss = (k + m) % 3 == 2
            if miss:
                goal = goal + s * 74 + d * 8
            top = 330 + 60 * ((k + m) % 3)
            P = []
            for t in np.linspace(0, 1, 90):
                q = far * (1 - t)
                u = d * math.cos(q) + o * math.sin(q)
                p = u * (np.linalg.norm(start) * (1 - t) + np.linalg.norm(goal) * t + 4 * top * t * (1 - t) * (0.75 + 0.5 * t))
                P.append(p + (goal - d * np.linalg.norm(goal)) * t ** 3)
            P = np.array(P)
            big = 0.30 + 0.5 * ((k * 7 + 3 * m) % 10) / 10       # how far it has got
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            at = lambda x: np.array([np.interp(x * L[-1], L, P[:, i]) for i in range(3)])
            w.part = "arc"
            n = int(L[-1] / 42)
            for j in range(n):
                x = (j + 0.5) / n
                if abs(x - big) * L[-1] < 62:
                    continue
                g = W.unit(at(min(1, x + 0.004)) - at(max(0, x - 0.004)))
                p = at(x)
                z = W.unit(np.cross(g, p))
                w.plate(p, z, g, (15 if x < big else 7, 6, 38 if x < big else 24), hue if x < big else W.BLUE)
            p = at(big)
            ball(w, p, W.unit(p + 200 * d), W.unit(at(big + 0.01) - p), 44, hue, "ball", W.BLUE)
            w.part = "spot"                                      # the painted place it was thrown from
            x, y = W.tangent_pair(a)
            for i in range(9):
                z = math.tau * i / 9
                v = x * math.cos(z) + y * math.sin(z)
                w.plate(a * (G0 + 1) + v * 44, a, np.cross(a, v), (18, 6, 29), hue)
        if k in (1, 6, 10):                                      # it is still going round
            w.part = "dither"
            for j in range(26):
                z = 0.21 * math.tau * j / 4.4
                v = f * math.cos(z) + s * math.sin(z)
                w.plate(c + v * (RING + 6 - 0.6 * j) + d * (26 + 3.6 * (25 - j)), v, W.unit(np.cross(d, v) - d * 0.05), (9, 5, 17), W.TEAMS[k % 3])


def ground(w):
    """Boards, and the lines that everybody argues about."""
    F = [axes(k) for k in range(N)]
    A = H[:, 1]
    m = int(math.pi * G0 / 27)
    f0, s0 = H[:, 0], H[:, 2]
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 50))
        for i in range(n):
            e = math.tau * (i + 0.37 * (j % 3)) / n
            o = f0 * math.cos(e) + s0 * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = int(np.argmax(SPOTS @ d))
            c, f, s = F[k]
            x, y = (d @ f) * G0, (d @ s) * G0
            key = abs(y) < 74 and -110 < x < 120
            arch = abs(math.hypot(x + 60, y) - 214) < 15 and x > -110
            w.part = "floor"
            w.plate(d * (G0 - (11 if arch else 15 if key else 18)), d, np.cross(A, o), (24.5, 6, math.tau * r / n * 0.96), W.TEAMS[(k + 1) % 3] if arch else W.TEAMS[k % 3] if key else W.BLUE)
            if not key and not arch and (i + 5 * j) % 23 == 0:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        stand(w, k)
    shots(w)
    ground(w)
    land.first(w, "ring", "net", "ball", "board", "arc", "dither", "post", "spot", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(k, out, side, h, th=0.0, fov=84):
    c, d, f, s, tall = rim(k)
    return look(c + f * out + s * side + d * h, c + d * th, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "front": by(4, 300, 60, -70),
    "down": by(7, 40, 20, 330, 0, 84),
    "under": by(2, 10, 0, -215, 0, 96),
    "rim": by(6, 210, 130, 90, 0, 84),
    "court": by(9, 560, -180, 160, -40, 90),
}
PARTS = {"nucleus": "Orrery", "membrane": "Mindthecandles", "cytoplasm": ("Ring", "streams"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Trumpet", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Space", 6), ("Hare", "Time", 4), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
