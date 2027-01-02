"""You get the first one going and it is easy.

You get the second one going and you look back at the first one. By the ninth you are not doing plates at all, you are doing running. The trick is not to stop
them falling. The trick is to be just about to be there.
"""
import math

import numpy as np

import land
import world as W

KEY = "plates"
SEED = 1531
NAME = "Back to the First One"
DESCRIPTION = "Thirty painted plates are spinning on the tips of tall thin poles, and nobody is looking after them. The fast ones are flat and steady, the slow ones lean and swing, and two have just come off. Slide between the poles under a sky of crockery, tip round a wobbling rim, and mind the towers of teacups."
ORIGIN = {
    "maker": "a stem that holds up one flat thing by never being still",
    "today": "things that spin here stand on the ground (Still Spinning)",
    "needs": "a dish that leans further the slower it goes",
}
H = W.frame([0.49, 0.67, 0.56], [0.85, -0.12, -0.5])
G0 = 456.0
N = 30
SPOTS = W.fibonacci(N) @ H.T


def axes(d, t=0.0):
    a, b = W.tangent_pair(d)
    f = a * math.cos(t) + b * math.sin(t)
    return f, np.cross(d, f)


def dish(w, c, up, R, k, part="plate", missing=()):
    """Middle, slope, rim and lip. Every other plate has petals on it, the rest have bands."""
    f, s = axes(up, 0.7 * k)
    hue, second = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = part
    rings = ((0.13, 0.26, 0.0, 0.0), (0.41, 0.27, 0.01, 0.0), (0.66, 0.22, 0.05, 0.42), (0.89, 0.23, 0.13, 0.20))
    for q, (r, wide, h, tilt) in enumerate(rings):
        n = max(5, round(math.tau * r * R / 33))
        for i in range(n):
            e = math.tau * (i + 0.5 * (q % 2)) / n
            if q in missing and i % 3 == 0:
                continue
            o = f * math.cos(e) + s * math.sin(e)
            nrm = W.unit(up * math.cos(tilt) - o * math.sin(tilt))
            if k % 2:
                c2 = second if q == 3 and i % 2 else W.BLUE if q == 1 else hue
            else:
                c2 = second if q in (0, 3) else W.BLUE if q == 2 and i % 2 else hue
            w.plate(c + o * r * R + up * h * R, nrm, W.unit(o * math.cos(tilt) + up * math.sin(tilt)), (math.tau * r * R / n * 0.92, 6, wide * R * 0.94), c2)
    n = round(math.tau * R / 30)
    for i in range(n):                                           # the lip, so that it can be seen from underneath
        e = math.tau * i / n
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(c + o * R * 1.02 + up * 0.17 * R, o, np.cross(up, o), (11, 6, math.tau * R / n * 0.94), second)


def spinning(w):
    for k, d in enumerate(SPOTS):
        f, s = axes(d, 2.1 * k)
        R = 74 + 13 * (k % 4)
        tall = 265 + 62 * ((k * 3) % 7)
        slow = ((k * 7) % 10) / 10.0                             # 0 is fast, 1 is about to go
        lean = 0.05 + 0.50 * slow ** 2
        foot = d * (G0 - 6)
        sway = f * 38 * math.sin(1.7 * k) + s * 20 * slow
        P = W.resample(np.array([foot + d * tall * t + sway * t * t for t in np.linspace(0, 1, 40)]), 38)
        w.part = "pole"
        for i in range(len(P) - 1):
            g = P[i + 1] - P[i]
            L = np.linalg.norm(g)
            r = 13 - 7 * i / len(P)
            w.plate((P[i] + P[i + 1]) / 2, f, g / L, (r, r, L * 0.95), W.BLUE if i % 3 else W.TEAMS[(k + 2) % 3])
        w.part = "foot"
        for i in range(6):
            e = math.tau * i / 6
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(foot + d * 9 + o * 22, W.unit(d + o * 0.7), np.cross(d, o), (18, 7, 22), W.TEAMS[(k + 2) % 3])
        if k in (7, 18):                                         # this one has gone
            fallen(w, k, d, f, s, P[-1], R)
            continue
        e = 2.7 * k
        up = W.unit(d * math.cos(lean) + (f * math.cos(e) + s * math.sin(e)) * math.sin(lean))
        dish(w, P[-1] + up * 8, up, R, k)
        w.part = "spin"                                          # how fast it is going, drawn as long as it is
        reach = 1.9 * (1 - slow) + 0.25
        x, y = axes(up, 0.7 * k)
        for z in (0, math.pi):
            m = max(1, round(reach * R * 1.22 / 33))
            for i in range(m):
                q = z + reach * (i + 0.5) / m
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(P[-1] + up * (8 + 0.12 * R) + o * R * 1.24, up, np.cross(up, o), (9 * (1 - 0.6 * i / m), 4, reach * R * 1.24 / m * 0.9), W.BLUE)


def fallen(w, k, d, f, s, top, R):
    """Three moments of it on the way down, and then the floor."""
    for j, (h, out, tip) in enumerate(((0.86, 60, 0.7), (0.46, 128, 1.9))):
        c = d * (G0 + (np.linalg.norm(top) - G0) * h) + f * out
        up = W.unit(d * math.cos(tip) + f * math.sin(tip))
        dish(w, c, up, R, k, "falling")
    rng = np.random.default_rng(SEED + k)
    w.part = "piece"
    m = W.unit(d * G0 + f * 178)
    x, y = axes(m)
    for i in range(26):
        e, r = math.tau * i / 26 + rng.uniform(-0.1, 0.1), rng.uniform(15, 105)
        o = x * math.cos(e) + y * math.sin(e)
        n = W.unit(m + 0.8 * rng.normal(size=3))
        w.plate(m * (G0 + 8 + 34 * rng.uniform() * (r / 105)) + o * r, n, W.tangent_pair(n)[0], (13 + 9 * rng.uniform(), 6, 24), W.TEAMS[(k + (i % 3 == 0)) % 3])


def cup(w, c, up, R, k):
    f, s = axes(up, 1.9 * k)
    hue, second = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "saucer"
    for r, wide, h in ((0.75, 0.5, 0.02), (1.22, 0.42, 0.10)):
        n = round(math.tau * r * R / 26)
        for i in range(n):
            e = math.tau * i / n
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + o * r * R + up * h * R, W.unit(up - o * 0.25), o, (math.tau * r * R / n * 0.91, 5, wide * R * 0.94), second if r > 1 else W.BLUE)
    w.part = "cup"
    for j, (r, h) in enumerate(((0.52, 0.28), (0.82, 0.66), (0.96, 1.10))):
        n = round(math.tau * r * R / 26)
        t = (0.75, 0.42, 0.14)[j]
        for i in range(n):
            e = math.tau * i / n
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + o * r * R + up * h * R, W.unit(o - up * t), W.unit(up + o * t), (math.tau * r * R / n * 0.91, 6, R * 0.43), second if j == 1 and i % 2 else hue)
    for i in range(6):
        q = -1.2 + 2.4 * i / 5
        o = f * math.cos(q) + up * math.sin(q)
        w.plate(c + f * R * 0.98 + up * 0.80 * R + o * R * 0.36, W.unit(o), np.cross(s, o), (9, 9, R * 0.17), hue)


def towers(w):
    """Between the poles, six cups high and leaning, because there was nowhere else to put them."""
    used = 0
    for q in (W.fibonacci(90) @ H.T)[4:]:
        if max(q @ d for d in SPOTS) > math.cos(0.29) or used >= 7:
            continue
        f, s = axes(q, 1.3 * used)
        R = 38.0
        c = q * (G0 + 2)
        for i in range(4 + used % 3):
            up = W.unit(q + f * 0.10 * math.sin(1.4 * i + used) + s * 0.06 * i)
            cup(w, c, up, R, used + i)
            c = c + up * R * 1.40
        used += 1


def ground(w):
    """A ring at the bottom of a tent: a star round the foot of every pole."""
    S = SPOTS
    for i, d in enumerate(W.fibonacci(2150) @ H.T):
        c = np.arccos(np.clip(S @ d, -1, 1))
        k = int(np.argmin(c))
        q = c[k] * G0
        f, s = axes(S[k], 0.4 * k)
        e = math.atan2(d @ s, d @ f)
        t = np.cross(S[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else f
        star = q < 96 * (0.52 + 0.48 * abs(math.cos(2.5 * e)))
        two = np.sort(c)[:2]
        seam = (two[1] - two[0]) * G0 < 15
        w.part = "floor"
        w.plate(d * (G0 - (12 if star or seam else 16)), d, t, (25, 5, 28), W.TEAMS[k % 3] if star else W.TEAMS[(k + 1) % 3] if seam else W.BLUE)
        if i % 41 == 0 and q > 60:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    spinning(w)
    towers(w)
    ground(w)
    land.first(w, "plate", "falling", "cup", "saucer", "spin", "piece", "pole", "foot", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


_s = lambda k: W.tangent_pair(SPOTS[k])
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "under": look(SPOTS[12] * (G0 + 70) + _s(12)[0] * 110, SPOTS[12] * (G0 + 330) + _s(12)[0] * -160, 100),
    "over": look(SPOTS[5] * 1130 + _s(5)[1] * 200, SPOTS[5] * 700 - _s(5)[1] * 160, 88),
    "falling": look(SPOTS[7] * (G0 + 260) + axes(SPOTS[7], 14.7)[1] * 400 + axes(SPOTS[7], 14.7)[0] * 60, SPOTS[7] * (G0 + 180) + axes(SPOTS[7], 14.7)[0] * 60, 86),
    "along": look(SPOTS[20] * (G0 + 210) + _s(20)[0] * 330, SPOTS[20] * (G0 + 290), 92),
    "level": look(SPOTS[15] * (G0 + 420) + _s(15)[1] * 420, SPOTS[15] * (G0 + 330), 84),
}
PARTS = {"nucleus": "Crockery", "membrane": "Hewashesyoudry", "cytoplasm": ("Sherd", "streams"), "sky": "Everybodysball"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
