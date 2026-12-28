"""It says that it is nine miles. It said that it was nine miles at the last one.

Somebody has turned one of them round. It was probably done years ago, by a child, who is a judge now.
"""
import math

import numpy as np

import land
import world as W

KEY = "signposts"
SEED = 1583
NAME = "It Said Nine Miles at the Last One"
DESCRIPTION = "Fourteen crossroads are joined by winding lanes, and at every one of them stands a signpost as tall as a church with an arm for each way you could go. The arms are honest except for one, which has been turned round. Pick an arm, follow its lane between the walls and over the humped bridges, and see if you arrive."
ORIGIN = {
    "maker": "everybody who ever had to stop and ask",
    "today": "roads here are for speed (Rush Hour, Grand Junction)",
    "needs": "a choice at every corner, with its own answer written on it",
}
H = W.frame([0.52, 0.66, 0.54], [0.83, -0.10, -0.55])
G0 = 456.0
N = 14
SPOTS = W.fibonacci(N) @ H.T


def _lanes():
    """Each crossroads to its nearest few, and no lane that would cut across another."""
    out = []
    pairs = sorted((math.acos(np.clip(SPOTS[i] @ SPOTS[j], -1, 1)), i, j) for i in range(N) for j in range(i + 1, N))
    P = lambda i, j: np.array([W.unit(SPOTS[i] * (1 - t) + SPOTS[j] * t) for t in np.linspace(0.12, 0.88, 9)])
    for a, i, j in pairs:
        if a > 1.12:
            break
        q = P(i, j)
        if all({i, j} & {m, n} or np.max(q @ P(m, n).T) < math.cos(0.17) for m, n in out):
            out.append((i, j))
    return out


LANES = _lanes()


def lane(i, j, k):
    """There is no reason for it to bend. It bends."""
    a, b = SPOTS[i], SPOTS[j]
    far = math.acos(np.clip(a @ b, -1, 1))
    n = W.unit(np.cross(a, b))
    P = []
    for t in np.linspace(0, 1, 160):
        d = (a * math.sin((1 - t) * far) + b * math.sin(t * far)) / math.sin(far)
        loose = math.sin(math.pi * t) ** 1.2
        d = W.unit(d + n * loose * (0.105 * math.sin(2.1 * math.pi * t + k) + 0.045 * math.sin(5 * math.pi * t + 2 * k)))
        hump = 74 * math.exp(-((t - 0.5) / 0.10) ** 2) if k % 4 == 1 else 0.0
        P.append(d * (G0 - 4 + hump + 9 * math.sin(3 * math.pi * t) ** 2))
    return np.array(P)


ROADS = [lane(i, j, k) for k, (i, j) in enumerate(LANES)]


def roads(w):
    for k, P in enumerate(ROADS):
        Q = W.resample(P, 34)
        hue = W.TEAMS[k % 3]
        for m in range(2, len(Q) - 3):
            g = W.unit(Q[m + 1] - Q[m])
            c = (Q[m] + Q[m + 1]) / 2
            if math.acos(min(1, np.max(SPOTS @ W.unit(c)))) * G0 < 108:
                continue
            u = W.unit(c - g * (c @ g))
            s = np.cross(u, g)
            high = np.linalg.norm(c) - G0
            w.part = "lane"
            for z in (1, -1):
                w.plate(c + s * 17 * z, u, g, (32, 7, 32.5), hue)
            w.part = "wall"
            for z in (1, -1):
                if min(m, len(Q) - 2 - m) > 2 and (m * 7 + k + (z > 0) * 3) % 13:
                    w.plate(c + s * 46 * z + u * (11 if high < 25 else 14), s, g, (25, 12, 31), W.BLUE)
            if k % 4 == 1 and high > 22:                         # a bridge, with an arch to go under
                w.part = "bridge"
                for z in (1, -1):
                    if high > 52:
                        w.plate(c + s * 40 * z - u * 13, s, g, (18, 9, 32), hue)
                    else:
                        w.plate(c + s * 40 * z - u * (high / 2 + 4), s, u, (31, 9, high), hue)
            if m % 9 == 4:                                       # milestones
                w.part = "mile"
                w.plate(c + s * 64 + u * 15, g, u, (22, 11, 32), W.TEAMS[(k + 1) % 3])
                w.plate(c + s * 64 + u * 34, g, u, (14, 11, 7), W.TEAMS[(k + 1) % 3])


def post(w, i):
    d = SPOTS[i]
    a, b = W.tangent_pair(d)
    tall = 350 + 40 * (i % 3)
    hue = W.TEAMS[i % 3]
    w.part = "post"
    for j in range(int(tall / 33)):
        w.plate(d * (G0 + 10 + 33 * j), W.unit(a + b), d, (24, 24, 31), W.TEAMS[(i + 1) % 3] if j % 2 else W.BLUE)
    for j in range(8):
        e = math.tau * j / 8
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (G0 + 2) + o * 30, W.unit(d + o * 0.8), np.cross(d, o), (26, 9, 21), W.TEAMS[(i + 1) % 3])
        w.plate(d * (G0 + tall + 22) + o * 15, W.unit(o + d * 0.4), d, (11, 6, 25), W.TEAMS[(i + 1) % 3])
    w.part = "green"                                             # where the lanes meet and somebody has to decide
    for r in (58, 84):
        m = round(math.tau * r / 31)
        for j in range(m):
            e = math.tau * j / m
            o = a * math.cos(e) + b * math.sin(e)
            u = W.unit(d * G0 + o * r)
            w.plate(u * (G0 - 8), u, np.cross(d, o), (24, 6, 29), W.TEAMS[(i + 1) % 3])
    w.part = "arm"
    n = 0
    for k, (p, q) in enumerate(LANES):
        if i not in (p, q):
            continue
        P = ROADS[k] if i == p else ROADS[k][::-1]
        g = P[22] - P[0]
        g = W.unit(g - d * (g @ d))
        if i == 5 and n == 1:
            g = -g                                               # this is the one
        s = np.cross(d, g)
        c = d * (G0 + tall - 26 - 62 * n)
        col = W.TEAMS[k % 3]                                     # the same colour as the lane it means
        for x in range(5):
            for h in (-1, 1):
                w.plate(c + g * (40 + 41 * x) + d * 12.5 * h, s, g, (24, 11, 40), col)
        for h in (1, -1):                                        # the point
            v = W.unit(g - d * h * 0.75)
            w.plate(c + g * 243 + d * 13 * h, s, v, (20, 11, 46), col)
        for x in range(5):                                       # what it says, which is mostly the word nine
            for z in (1, -1):
                w.plate(c + g * (46 + 38 * x) + s * 9.5 * z, s, d if x % 2 else g, (7, 4, 27), W.BLUE)
        n += 1


def cottages(w):
    """In the corners. Somebody comes to the door and says that you do not want to start from here."""
    rng = np.random.default_rng(SEED)
    R = np.concatenate([p[::6] for p in ROADS])
    R = R / np.linalg.norm(R, axis=1)[:, None]
    n = 0
    for d in W.fibonacci(420) @ H.T:
        far = math.acos(min(1, np.max(R @ d))) * G0
        if far < 118 or n >= 13 or (n and max(d @ q for q in cottages.at) > math.cos(0.36)):
            continue
        if n == 0:
            cottages.at = []
        cottages.at.append(d)
        near = R[int(np.argmax(R @ d))]
        f = W.unit(near - d * (near @ d))
        s = np.cross(d, f)
        c = d * (G0 - 12)
        hue, trim = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
        w.part = "cottage"
        for h in (18, 50):
            for z in (1, -1):
                for x in (-1, 0, 1):
                    if z == 1 and x == 0 and h == 18:
                        w.plate(c + f * 41 + d * 18, f, d, (22, 5, 34), trim)
                        continue
                    w.plate(c + f * 40 * z + s * 37 * x + d * h, f, s, (30, 7, 35), W.BLUE)
                for x in (-1, 1):
                    w.plate(c + s * 57 * z + f * 19 * x + d * h, s, f, (30, 7, 35), W.BLUE)
        for z in (1, -1):
            g = W.unit(d * 0.95 - f * z)
            for q in range(2):
                for x in (-1, 0, 1):
                    w.plate(c + f * 50 * z + d * 66 + g * (17 + 35 * q) + s * 43 * x, W.unit(f * z + d), s, (33, 8, 41), hue)
        for h in range(2):
            w.plate(c + s * 42 + d * (122 + 27 * h), f, d, (20, 20, 25), trim)
        w.part = "smoke"
        P = []
        for t in np.linspace(0, 1, 40):
            P.append(c + s * (42 + 44 * t * math.sin(5 * t + n)) + f * 90 * t * t + d * (170 + 210 * t))
        P = W.resample(np.array(P), 30)
        for j in range(len(P) - 1):
            g = W.unit(P[j + 1] - P[j])
            w.plate((P[j] + P[j + 1]) / 2, W.unit(np.cross(g, s)), g, (7 + 0.7 * j, 4, 27), W.BLUE)
        n += 1


def ground(w):
    """Fields between, ploughed whichever way suited."""
    R = np.concatenate([p[::4] for p in ROADS])
    R = R / np.linalg.norm(R, axis=1)[:, None]
    F = W.fibonacci(37) @ H.T
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        far = math.acos(min(1, np.max(R @ d))) * G0
        c = F @ d
        k = int(np.argmax(c))
        two = np.sort(np.arccos(np.clip(c, -1, 1)))[:2]
        hedge = (two[1] - two[0]) * G0 < 17
        a, b = W.tangent_pair(F[k])
        t = a * math.cos(1.9 * k) + b * math.sin(1.9 * k)
        t = W.unit(t - d * (t @ d))
        w.part = "field"
        if far < 46 or math.acos(min(1, np.max(SPOTS @ d))) * G0 < 104:
            continue
        w.plate(d * (G0 - (10 if hedge else 20)), d, t, (22 if not hedge else 27, 6 if not hedge else 16, 31), W.BLUE)
        if far > 92 and i % 19 == 0:
            w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 19) % 3])


def build(w):
    for i in range(N):
        post(w, i)
    roads(w)
    cottages(w)
    ground(w)
    land.first(w, "arm", "post", "mile", "green", "cottage", "smoke", "lane", "bridge", "wall", "field")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(i, far, h, th, e=0.0, fov=84):
    d = SPOTS[i]
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(e) + b * math.sin(e)) * far, d * (G0 + th), fov, d)


def along(k, i, h, fov=94):
    P = ROADS[k]
    return look(W.unit(P[i]) * (np.linalg.norm(P[i]) + h), P[min(159, i + 42)] + W.unit(P[i]) * h * 0.7, fov)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "post": by(5, 520, 380, 290, 0.6),
    "lane": along(4, 26, 46),
    "bridge": along(1, 20, 70),
    "cross": by(8, 330, 560, 150, 2.0, 88),
    "far": by(2, 640, 300, 190, 4.0, 90),
}
PARTS = {"nucleus": "Rootball", "membrane": "Tussock", "cytoplasm": ("Samara", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Ram", "Mass", 5), ("Firefly", "Charge", 4))]
HIVES = []
