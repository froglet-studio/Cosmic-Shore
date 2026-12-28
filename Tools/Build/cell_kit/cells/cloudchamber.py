"""You will not see it. Nobody ever has. It was in and out again before there was time to look up.

But it was cold in there, and damp, and wherever it went the fog had to sit down.
"""
import math

import numpy as np

import land
import world as W

KEY = "cloudchamber"
SEED = 1597
NAME = "Something Just Went Through"
DESCRIPTION = "Things too small to see have crossed the whole world and left trails of droplets hanging where they went. Everything here bends the same way round one great magnet, tight for the slow ones and wide for the fast, and in seven places something was hit and burst into a spray of curls. Follow a curl inward until it runs out, or trace a spray back to where it began."
ORIGIN = {
    "maker": "a magnet, a mist and a stranger passing through",
    "today": "curves here belong to storms, shells and roads (Never Twice the Same, Opposites Attract)",
    "needs": "a line that is the only thing left of whatever drew it",
}
H = W.frame([0.50, 0.64, 0.58], [0.85, -0.13, -0.52])
G0 = 456.0
B = H[:, 1]                                                      # the way the magnet points
LOW, HIGH = 500.0, 1120.0
HITS = [W.unit(H @ np.array(v, float)) * r for v, r in (
    ((1, 0.35, 0.2), 760), ((-0.5, 0.6, 0.8), 700), ((-0.9, -0.2, -0.5), 800), ((0.3, -0.75, 0.7), 740), ((0.45, 0.35, -1), 720),
    ((-0.1, 1, -0.25), 790), ((0.2, -1, -0.4), 760))]


def curl(p, v, bend, tired, steps, ds=9.0):
    """Walk with a constant turn about the magnet. The turn tightens as it tires."""
    P = [p]
    q = v - B * (v @ B)
    along = 0.30 * (v @ B) if abs(bend) > 0.002 else v @ B      # most of what is hit goes round, not up
    flat = np.linalg.norm(q)
    e1 = W.unit(q)
    e2 = np.cross(B, e1)
    a, s = 0.0, 0.0
    for _ in range(steps):
        s += ds
        a += bend * ds * (1 + tired * s) ** 1.6
        slow = 1 / (1 + 0.5 * tired * s)
        p = p + (e1 * math.cos(a) + e2 * math.sin(a)) * flat * ds + B * along * ds * slow
        r = np.linalg.norm(p)
        if not LOW < r < HIGH:
            break
        P.append(p)
        if bend * (1 + tired * s) ** 1.6 > 1 / 24.0 or bend * (1 + tired * s) ** 1.6 < -1 / 24.0:
            break
    return np.array(P)


def beads(w, P, hue, wide=12.0, step=31.0, thin=0.45, fill=0.74):
    """Droplets in a row. Fatter where it was going slowest is the truth, but the tail has to fit in the curl."""
    if len(P) < 3:
        return
    Q = W.resample(P, step)
    for j in range(len(Q) - 1):
        g = Q[j + 1] - Q[j]
        L = np.linalg.norm(g)
        if L < 6:
            continue
        g = g / L
        k = wide * (1 - thin * j / len(Q))
        u = W.unit(B - g * (B @ g)) if abs(B @ g) < 0.95 else W.tangent_pair(g)[0]
        w.plate((Q[j] + Q[j + 1]) / 2, u, g, (k, k * 0.8, L * fill), hue)


def sprays(w):
    rng = np.random.default_rng(SEED)
    for k, c in enumerate(HITS):
        o = W.unit(c)
        came = W.unit(np.cross(o, rng.normal(size=3)))           # what hit it, arriving along the ground
        w.part = "came"
        beads(w, curl(c, -came + o * 0.12, 0.0004, 0.0, 90), W.TEAMS[2], 17, 36, 0.0, 0.9)
        w.part = "burst"
        for d in W.fibonacci(12):
            w.plate(c + d * 19, d, W.tangent_pair(d)[0], (13, 7, 13), W.TEAMS[2])
        n = 7
        for i in range(n):
            e = math.tau * i / n + 0.3 * k
            x, y = W.tangent_pair(came)
            v = W.unit(came * rng.uniform(0.25, 1.1) + (x * math.cos(e) + y * math.sin(e)) * 0.85 + o * 0.12)
            sign = 1 if i % 2 else -1
            fast = rng.uniform(0, 1) ** 1.3
            w.part = "curl"
            beads(w, curl(c + v * 34, v, sign * (0.0125 - 0.0093 * fast), 0.0011, 260), W.TEAMS[0] if sign > 0 else W.TEAMS[1], 14 if fast > 0.5 else 11)
        # one that leaves no trail at all until it comes apart
        v = W.unit(came * 0.5 - np.cross(o, came) * 0.8 + o * 0.35)
        w.part = "ghost"
        P = np.array([c + v * (40 + 10 * t) for t in range(20)])
        P = P[np.linalg.norm(P, axis=1) < HIGH - 60]
        beads(w, P, W.BLUE, 5, 38, 0.0, 0.35)
        s = np.cross(v, B)
        w.part = "vee"
        for z in (1, -1):
            beads(w, curl(P[-1] + v * 14 + s * z * 7, W.unit(v + s * z * 0.22), z * 0.0062, 0.0022, 200), W.TEAMS[0] if z > 0 else W.TEAMS[1], 12)


def crossings(w):
    """From a very long way off, straight in and straight out, with little curls where they brushed against something."""
    rng = np.random.default_rng(SEED + 3)
    n = 0
    for i in range(200):
        if n >= 7:
            break
        m = W.unit(rng.normal(size=3))
        t = W.unit(np.cross(m, rng.normal(size=3)))
        r = rng.uniform(560, 960)
        half = math.sqrt(HIGH ** 2 - r ** 2)
        if min(np.linalg.norm(np.cross(c - m * r, t)) for c in HITS) < 75:
            continue
        P = np.array([m * r + t * x for x in np.linspace(-half, half, 80)])
        hue = (W.TEAMS[2], W.BLUE)[n % 2]
        w.part = "straight"
        beads(w, P, hue, 16, 40, 0.0, 0.92)
        w.part = "small"
        for x in np.linspace(-half * 0.75, half * 0.75, 5):
            p = m * r + t * (x + rng.uniform(-50, 50))
            s = W.unit(np.cross(t, rng.normal(size=3)))
            beads(w, curl(p + s * 16, W.unit(s + t * 0.8), -rng.uniform(0.018, 0.034), 0.0022, 90, 6.0), W.TEAMS[1], 8, 22)
        n += 1


def magnet(w):
    """Two great coils to bend them with, one above and one below."""
    f, s = W.tangent_pair(B)
    w.part = "coil"
    for z in (1, -1):
        for j, (r, h) in enumerate(((905, 640), (935, 612), (905, 584), (875, 612))):
            n = 118
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                if i % 30 < 2:
                    continue
                o = f * math.cos(e) + s * math.sin(e)
                u = (B * z, o, -B * z, -o)[j]
                w.plate(B * z * h + o * r, u, np.cross(B, o), (31, 7, math.tau * r / n * 0.95), W.TEAMS[(i // 10) % 3] if j == 3 else W.BLUE)


def ground(w):
    """Copper, wound round and round and round, with the crosses that the pictures are measured by."""
    f, s = W.tangent_pair(B)
    marks = W.fibonacci(26) @ H.T
    for j in range(1, 60):
        q = math.pi * j / 60
        r = G0 * math.sin(q)
        n = max(5, round(math.tau * r / 47))
        for i in range(n):
            e = math.tau * (i + 0.31 * j) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = B * math.cos(q) + o * math.sin(q)
            k = int(np.argmax(marks @ d))
            if marks[k] @ d > math.cos(0.085):
                continue
            w.part = "floor"
            w.plate(d * (G0 - (10 if j % 5 == 0 else 17)), d, np.cross(B, o), (19, 10 if j % 5 == 0 else 7, math.tau * r / n * 0.96), W.TEAMS[(j // 5) % 3] if j % 5 == 0 else W.BLUE)
            if j % 5 != 0 and (i + 7 * j) % 31 == 0:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "cross"
    for k, d in enumerate(marks):
        a, b = W.tangent_pair(d)
        for v in (a, -a, b, -b):
            w.plate(d * (G0 - 12) + v * 19, d, v, (9, 8, 25), W.TEAMS[k % 3])


def build(w):
    sprays(w)
    crossings(w)
    magnet(w)
    ground(w)
    land.first(w, "burst", "vee", "curl", "came", "small", "straight", "coil", "ghost", "cross", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def near(k, far, h=60, e=0.0, fov=84):
    c = HITS[k]
    a, b = W.tangent_pair(W.unit(c))
    return look(c + (a * math.cos(e) + b * math.sin(e)) * far + W.unit(c) * h, c, fov)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "spray": near(0, 360, 60, 1.3),
    "axis": look(HITS[1] + B * 330, HITS[1], 86, H[:, 0]),
    "two": near(5, 480, 120, 2.0, 88),
    "close": near(3, 230, 40, 4.0, 92),
    "coil": look(B * 860 + H[:, 0] * 420, B * 600 + H[:, 0] * 300 + H[:, 2] * 700, 88),
}
PARTS = {"nucleus": "Linked", "membrane": "Onestickplease", "cytoplasm": ("Rod", "clumps"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Hummingbird", "Time", 4), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
