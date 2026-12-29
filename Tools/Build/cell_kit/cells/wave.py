"""A sea wrapped round the core with six waves breaking on it, each one chasing the next.

A wave peels along its length: at one end it is a smooth swell, in the middle the lip throws clear of the face and
leaves a tunnel, at the other end the tunnel has fallen in and is foam. The six stand on the octahedron's corners and
each travels towards the next, so the loop closes and there is no shore and no up.
"""
import math

import numpy as np

import land
import world as W

KEY = "wave"
SEED = 97
NAME = "Great Wave"
DESCRIPTION = "A sea wrapped round the core, with six great waves chasing one another over it. Drop in where a face is smooth, race the barrel under the falling lip, and burst out before it closes in foam."
ORIGIN = {
    "maker": "six great swimmers that circled close over a sea of loose prisms, each heaping up a bow wave that broke behind it",
    "today": "what a mover leaves in its path is mass and stays (the wake, ECOSYSTEM 41.3.3); standing prisms are broken by it, never pushed",
    "needs": "loose mass that a passing giant pushes along and heaps up, in place of passing through it",
}
X, Y, Z = np.eye(3)
BASE = 560.0
# (middle, the way it travels, height, radians from its middle to an end, team)
SET = ((X, -Y, 420.0, 0.66, 0), (-Y, Z, 300.0, 0.55, 1), (Z, -X, 420.0, 0.66, 2), (-X, Y, 300.0, 0.55, 0), (Y, -Z, 420.0, 0.66, 1), (-Z, X, 300.0, 0.55, 2))
# the outline of a face from the trough in front, up under the lip, to the lip's edge: (forward, up) in wave heights
SWELL = np.array([(1.20, 0.00), (0.80, 0.05), (0.45, 0.20), (0.18, 0.42), (0.00, 0.60), (-0.12, 0.70), (-0.24, 0.74)])
BARREL = np.array([(1.30, 0.00), (0.70, 0.01), (0.10, 0.15), (-0.12, 0.50), (0.08, 0.88), (0.48, 1.00), (0.90, 0.78)])
SPENT = np.array([(1.30, 0.00), (0.95, 0.02), (0.45, 0.10), (0.20, 0.30), (0.34, 0.52), (0.62, 0.50), (0.86, 0.26)])
BACK = np.array([(-1.75, 0.00), (-1.25, 0.06), (-0.78, 0.24), (-0.36, 0.54)])      # then over the crest


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def spline(P, t):
    """A smooth curve through the points P, t in 0..1."""
    n = len(P) - 1
    i = min(n - 1, int(t * n))
    q = t * n - i
    a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    return 0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3)


def face(s):
    curl, fall = smooth(-0.80, -0.30, s), smooth(0.45, 0.95, s)
    return (SWELL * (1 - curl) + BARREL * curl) * (1 - fall) + SPENT * fall


class Wave:
    def __init__(self, k):
        mid, go, self.tall, self.half, self.team = SET[k]
        self.m, self.g = W.unit(mid), W.unit(go)
        self.c = np.cross(self.m, self.g)

    def size(self, s):
        return self.tall * (0.16 + 0.84 * smooth(-1.05, -0.25, s) * (1 - 0.8 * smooth(0.45, 1.05, s)))

    def at(self, s, f, h):
        """s along the crest (-1..1), f forward and h up in wave heights."""
        k = self.size(s)
        b = s * self.half
        d = self.m * math.cos(b) + self.c * math.sin(b)
        a = -0.22 * s * s + 0.12 * s + (f - 0.2) * k / (BASE + 0.45 * k)
        return (d * math.cos(a) + self.g * math.sin(a)) * (BASE + h * k)

    def front(self, s, t):
        return self.at(s, *spline(face(s), t))

    def back(self, s, t):
        P = face(s)
        return self.at(s, *spline(np.vstack([BACK, [P[5] + (-0.10, 0.09), P[6] + (0.0, 0.07)]]), t))

    def over(self, d):
        """True where the wave stands on the sea at direction d."""
        up, along, go = float(d @ self.m), float(d @ self.c), float(d @ self.g)
        if up < 0.1:
            return False
        s = math.atan2(along, math.hypot(up, go)) / self.half
        if abs(s) > 1.03:
            return False
        s = max(-1.0, min(1.0, s))
        k = self.size(s)
        f = (math.atan2(go, up) + 0.22 * s * s - 0.12 * s) * (BASE + 0.45 * k) / k + 0.2
        return -1.78 < f < 1.34


def pane(w, f, s, t, ds, dt, wide, thick, dom, up=True):
    s0, s1, t0, t1 = s - ds, s + ds, max(0, t - dt), min(1, t + dt)
    a, b = f(s1, t) - f(s0, t), f(s, t1) - f(s, t0)
    run = b if up else a
    n = np.cross(a, b)
    long = np.linalg.norm(run)
    room = np.linalg.norm(n) / max(long, 1e-6)
    if min(room, long) > 6:
        w.plate(f(s, t), n, run, (min(wide, room * 0.76), thick, long * 0.87), dom)


def water(w, q):
    own, other = W.TEAMS[q.team], W.TEAMS[(q.team + 1) % 3]
    cols = round(2 * q.half * (BASE + 0.6 * q.tall) / 27)
    w.part = "face"
    for i in range(cols):
        s = -1 + 2 * (i + 0.5) / cols
        P = [q.front(s, t) for t in np.linspace(0, 1, 40)]
        rows = max(4, round(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / 42))
        for j in range(rows):
            t = (j + 0.5) / rows
            streak = (i + round(2.2 * math.sin(4.0 * t + 0.05 * i))) % 6
            white = t > 0.86 or streak in (0, 3) or w.rng.random() < 0.7 * smooth(0.35, 0.95, s) * (0.4 + t)
            pane(w, q.front, s, t, 1 / cols, 0.5 / rows, 18, 4, W.BLUE if white else other if streak == 5 else own)
    w.part = "back"
    n = round(cols * 0.66)
    rows = round(2.1 * q.tall / 36)
    for j in range(rows):
        t = (j + 0.6) / rows
        for i in range(n):
            s = -1 + 2 * (i + 0.5 * (j % 2) + 0.25) / n
            pane(w, q.back, s, t, 1 / n, 0.5 / rows, 20, 4, W.BLUE if t > 0.86 or j % 4 == 1 else own, up=False)
    for i in range(7):
        s = -0.72 + 0.2 * i
        for t, kind in ((0.34, W.LEDGE), (0.60, W.CLIMB if i % 2 else W.LEDGE)):
            c = q.back(s, t)
            n = W.unit(np.cross(q.back(s + 0.01, t) - c, q.back(s, t + 0.01) - c))
            n = n if n @ c > 0 else -n
            w.sow(c + n * 8, n, kind)
    for s in (-0.2, 0.05, 0.3):
        c = q.front(s, 0.80)
        w.sow(c - W.unit(c) * 10, -W.unit(c), W.WATER)


def foam(w, q):
    """The lip torn into claws, each split in three, and the spray it throws."""
    own = W.TEAMS[q.team]
    w.part = "claw"
    n = round(2 * q.half * (BASE + 0.9 * q.tall) / 33)
    for i in range(n):
        s = -1 + 2 * (i + 0.5) / n
        curl = smooth(-0.75, -0.30, s) * (1 - smooth(0.80, 1.0, s))
        if curl < 0.08:
            continue
        root = q.front(s, 1.0)
        up = W.unit(root)
        lip = W.unit(root - q.front(s, 0.93))
        side = W.unit(q.front(min(1, s + 0.01), 1) - q.front(max(-1, s - 0.01), 1))
        L = 0.29 * q.tall * curl * (0.7 + 0.5 * abs(math.sin(i * 1.9)))

        def hook(x, m):
            """A claw: on along the lip, then down and back under itself; its two side toes part from it halfway."""
            a = 0.2 + 1.9 * x
            return root + lip * (8 + L * math.sin(a) * 0.8) - up * L * (1 - math.cos(a)) * 0.62 + side * m * L * 0.42 * max(0.0, x - 0.25)
        for m in (-1, 0, 1):
            w.rod([hook(x, m) for x in np.linspace(0.0 if m == 0 else 0.55, 1.0 if m == 0 else 0.95, 9)], 11 - 3 * abs(m), 5, 17,
                  W.BLUE, normal=side, taper=lambda x: 1.15 - 0.65 * x)
    w.part = "spray"
    for i in range(round(q.tall / 3.4)):
        s = -0.55 + 1.5 * w.rng.random()
        far = w.rng.random() ** 1.5
        p = q.front(s, 1.0)
        go = W.unit(p - q.front(s, 0.94))
        at = p + go * (20 + 210 * far) + W.unit(p) * (46 + w.rng.normal() * 26 + 60 * far)
        w.plate(at, W.unit(w.rng.normal(size=3)), go, (8, 5, 15 - 6 * far), W.BLUE if i % 2 else own)


def sea(w, all_waves):
    """The open sea: long low swells between the waves, forking as they go round."""
    w.part = "sea"
    train = land.Waves(SEED, 12.5, 0.45, axis=(1, 1, 1))
    team = land.noise(SEED + 1, 3.0)
    for j, ph in enumerate((0.0, 0.17, 0.34, 0.51, 0.68, 0.85)):
        r = BASE - 6 + 15 * math.cos(ph * math.tau)
        for run in train.lines(ph, 0.08):
            n = round(land.span(run) * r / 50)
            if n < 2:
                continue
            mid, go, L = land.even(run, n)
            for k in range(len(mid)):
                if any(q.over(mid[k]) for q in all_waves):
                    continue
                own = W.TEAMS[int(np.digitize(team(mid[k]), (-0.42, 0.42)))]
                w.plate(mid[k] * r, mid[k], go[k], (13, 4, L[k] * r * 0.86), own if j == 0 else W.BLUE)
                if (k + j) % 7 == 3:
                    w.sow(mid[k] * (r + 6), mid[k], W.BED if (k // 7 + j) % 3 else W.BASKET)


def build(w):
    waves = [Wave(k) for k in range(6)]
    for q in waves:
        foam(w, q)
        water(w, q)
    sea(w, waves)


def ride(k, s, f, h, s2, f2, h2, fov=80):
    q = Wave(k)
    a = q.at(s, f, h)
    return {"pos": a.tolist(), "target": q.at(s2, f2, h2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 900, "distance": 1.05, "centreOrigin": True, "fov": 48},
    "front": ride(0, -0.9, 2.4, 1.6, 0.0, 0.0, 0.45, 62),
    "barrel": ride(0, -0.55, 0.50, 0.45, 0.5, 0.35, 0.42, 84),
    "beach": ride(0, -0.5, 1.7, 0.5, 0.15, 0.1, 0.5, 80),
}
PARTS = {"nucleus": "Shattered", "membrane": "Breakers", "cytoplasm": ("Guidinglight", "streams"), "sky": "Straightthrough"}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 3.2},
    {"species": "Frond", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.6},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.WATER, "scale": 0.45},
    {"species": "Anemone", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.3},
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.9},
    {"species": "Snowflake", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Time"), ("Tern", "Space"), ("Copepod", "Time"), ("Salp", "Mass"), ("Nettle", "Charge"), ("Whale", "Space"), ("Swift", "Time"))]
HIVES = []
