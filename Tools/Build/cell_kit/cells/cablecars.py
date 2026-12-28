"""One cable round six peaks, with cabins going both ways on it, and a chair lift lower down for those who like to see their feet.

A rope between two towers hangs in a curve and each cabin pulls it down a little where it is, so the line is never straight and never still.
"""
import math

import numpy as np

import land
import world as W

KEY = "cablecars"
SEED = 881
NAME = "Cable Cars"
DESCRIPTION = "One cable strung from peak to peak right round the world, with cabins as big as houses swinging along it both ways. Fly through a cabin, race the chairs up the snow, and pass clean through a mountain station."
ORIGIN = {
    "maker": "spinners that share one long thread and travel by it",
    "today": "a thread here is spun, hung and left; nobody rides it (ECOSYSTEM 41.3)",
    "needs": "bodies that hold on and move along",
}
H = W.frame([0.33, 0.52, 0.79], [0.9, -0.2, -0.3])
G0 = 455.0
PEAK = [(0.0, 0.10, 268), (1.05, -0.30, 215), (2.12, 0.24, 292), (3.10, -0.16, 236), (4.20, 0.30, 276), (5.22, -0.24, 228)]


def at(e, la):
    return H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])


TOPS = [at(e, la) * (G0 + h) for e, la, h in PEAK]


def mountain(w, d, h, r, k, sides=11):
    """A hollow peak of long facets: rock at the foot, snow above a ragged line, with every other facet standing proud like a rib."""
    a, b = W.tangent_pair(d)
    rows = max(3, round(h / 52))

    def rim(i, q):
        e = math.tau * i / sides + 0.4 * k
        jag = 1 + 0.13 * math.sin(2.6 * i + k) + (0.11 if i % 2 else -0.07)
        away = r * jag * (1 - q) ** 1.18 + 0.055 * (1 - q) + 0.035
        g = W.unit(d + (a * math.cos(e) + b * math.sin(e)) * math.tan(min(away, 1.2)))
        return g * (G0 + (h - 14) * q)
    for j in range(rows):
        for i in range(sides):
            p = [rim(i, j / rows), rim(i + 1, j / rows), rim(i + 1, (j + 1) / rows), rim(i, (j + 1) / rows)]
            up = (p[2] + p[3] - p[0] - p[1]) / 2
            over = (p[1] + p[2] - p[0] - p[3]) / 2
            m = sum(p) / 4
            n = np.cross(over, up)
            snow = (j + 0.5) / rows > 0.42 + 0.16 * math.sin(3.7 * i + k)
            parts = 2 if np.linalg.norm(over) > 92 else 1
            for q in range(parts):
                f = (q + 0.5) / parts - 0.5
                w.part = "snow" if snow else "rock"
                w.plate(m + over * f, n if n @ m > 0 else -n, up, (np.linalg.norm(over) / parts * 0.86, 8, np.linalg.norm(up) * 0.93), W.BLUE if snow else W.TEAMS[k % 3])


def station(w, k):
    """A shed on the summit, open at both ends, that the line goes through."""
    d = W.unit(TOPS[k])
    f = W.unit(TOPS[(k + 1) % 6] - TOPS[k - 1])
    f = W.unit(f - d * (f @ d))
    s = np.cross(d, f)
    c = TOPS[k] + d * 16
    team, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    w.part = "station"
    for x in range(-1, 2):
        for g in (-1, 0, 1):
            w.plate(c + f * x * 50 + s * g * 64 + d * 4, d, f, (59, 10, 46), W.BLUE if (x + g) % 2 else trim)
        for g in (-1, 1):
            w.plate(c + f * x * 50 + s * g * 102 + d * 34, s, f, (38, 9, 46), team)
            w.plate(c + f * x * 50 + s * g * 102 + d * 118, s, f, (26, 9, 46), team)
            for i in range(3):                                   # a roof in a barrel's curve
                e = 0.30 + 0.52 * i
                o = s * g * math.cos(e) + d * math.sin(e)
                if x == 0 or i != 1:
                    w.plate(c + d * 116 + s * g * 104 * math.cos(e) + d * 62 * math.sin(e), W.unit(s * g * math.cos(e) * 0.6 + d * math.sin(e)), f, (44, 8, 47), trim if i == 2 else team)
        if x:
            for g in (-1, 1):
                w.plate(c + f * x * 50 + s * g * 102 + d * 76, s, d, (15, 11, 48), trim)
    w.part = "bullwheel"
    for g in (-1, 1):
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + d * 136 + o * 44 + f * g * 66, d, np.cross(d, o), (12, 9, 21), trim)
    w.sow(c + d * 196, d, W.BASKET)


def rope(k, q, g):
    """Where cable g (one each way) is at the share q of the span from peak k to the next."""
    a, b = TOPS[k], TOPS[(k + 1) % 6]
    da, db = W.unit(a), W.unit(b)
    ang = math.acos(np.clip(da @ db, -1, 1))
    d = (da * math.sin((1 - q) * ang) + db * math.sin(q * ang)) / math.sin(ang)
    r = (np.linalg.norm(a) + 152) * (1 - q) + (np.linalg.norm(b) + 152) * q
    s = W.unit(np.cross(d, np.cross(np.cross(da, db), d)))
    return d * (r + 190 * q * (1 - q) - 4 * (q * (1 - q)) ** 2 * 60) + s * g * 62


def cabin(w, c, f, team, trim, sway):
    """A car on its hanger: floor, roof, window posts, and nothing at either end."""
    d = W.unit(c)
    f = W.unit(f - d * (f @ d))
    s0 = np.cross(d, f)
    d, s = d * math.cos(sway) + s0 * math.sin(sway), s0 * math.cos(sway) - d * math.sin(sway)
    w.part = "hanger"
    w.plate(c + d * 9, s, f, (13, 15, 74), trim)
    w.rod(np.array([c - d * 4, c - d * 40 + s * 0, c - d * 74]), 15, 11, 34, trim, normal=lambda _c: s)
    m = c - d * 132
    w.part = "cabin"
    for x in (-1, 0, 1):
        for g in (-1, 1):
            w.plate(m + d * 55 + f * x * 46 + s * g * 21, W.unit(d + s * g * 0.25), f, (40, 9, 43), team)
            w.plate(m - d * 55 + f * x * 46 + s * g * 21, d, f, (39, 9, 43), W.BLUE)
            w.plate(m - d * 31 + f * x * 46 + s * g * 46, s, f, (40, 8, 43), team if x else trim)
    for x in (-1.5, -0.5, 0.5, 1.5):
        for g in (-1, 1):
            w.plate(m + d * 20 + f * x * 44 + s * g * 46, s, d, (9, 8, 54), trim)


def lines(w):
    for k in range(6):
        for g in (-1, 1):
            w.part = "cable"
            pts = np.array([rope(k, q, g) for q in np.linspace(0.10, 0.90, 80)])
            w.rod(pts, 10, 8, 44, W.TEAMS[2] if g > 0 else W.TEAMS[0], normal=lambda c: c)
            for q in ((0.36,) if g > 0 else (0.66,)):
                c = rope(k, q, g)
                cabin(w, c - W.unit(c) * 14, rope(k, q + 0.01, g) - rope(k, q - 0.01, g), W.TEAMS[(k + (g > 0)) % 3], W.TEAMS[(k + (g > 0) + 1) % 3], 0.10 * math.sin(5 * q + k))


def chairs(w):
    """The chair lift: a slow loop round the world on short towers, off to one side of the peaks."""
    n = 11

    def way(e):
        la = 0.92 + 0.10 * math.sin(2 * e)
        return at(e, la) * (G0 + 165 + 14 * math.cos(n * e))
    for s in (1, -1):
        def path(e, s=s):
            p = way(e)
            return p - 2 * H[:, 2] * (p @ H[:, 2]) if s < 0 else p
        w.part = "chairline"
        w.rod(np.array([path(e) for e in np.linspace(0, math.tau, 300, endpoint=False)]), 8, 7, 42, W.TEAMS[1], normal=lambda c: c, closed=True)
        for i in range(n):
            e = math.tau * i / n
            p = path(e)
            d = W.unit(p)
            f = W.unit(path(e + 0.01) - path(e - 0.01))
            t = np.cross(d, f)
            w.part = "tower"
            w.rod([d * (G0 + 2), p - d * 16], 17, 17, 45, W.TEAMS[1], normal=lambda _c, f=f: f)
            w.plate(p - d * 9, d, t, (13, 9, 76), W.TEAMS[2])
            for off in (0.33, 0.67):
                q = path(e + off * math.tau / n)
                u = W.unit(q)
                g = W.unit(path(e + off * math.tau / n + 0.01) - q)
                g = W.unit(g - u * (g @ u))
                z = np.cross(u, g)
                w.part = "chair"
                w.rod([q - u * 9, q - u * 50], 7, 7, 40, W.TEAMS[2], normal=lambda _c, z=z: z)
                w.plate(q - u * 82 + g * 9, u, z, (24, 7, 54), W.TEAMS[0])
                w.plate(q - u * 66 - g * 6, g, z, (25, 7, 54), W.TEAMS[0])
            c = W.unit(d + t * (0.17 if i % 2 else -0.17))
            w.sow(c * (G0 + 3), c, (W.BED, W.CLIMB, W.WATER)[(i + (s > 0)) % 3])


def valley(w):
    """Snowfields below, ruled with the long bends that skiers leave."""
    w.part = "field"
    tops = [W.unit(t) for t in TOPS]
    rows = 30
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 450 * math.sin(t) / 56))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            p = at(e, math.pi / 2 - t)
            if max(p @ q for q in tops) > math.cos(0.27):
                continue
            w.plate(p * 449, p, np.cross(H[:, 2], p), (41, 6, math.tau * 450 * math.sin(t) / m * 0.92), W.BLUE)
    w.part = "track"
    for k in range(6):
        for g in (-1, 1):
            pts = []
            e0, la0, _h = PEAK[k]
            for q in np.linspace(0, 1, 120):
                la = la0 + g * (0.46 + 0.30 * q)
                pts.append(at(e0 + 0.16 * math.sin(9.5 * q + k), la) * (G0 + 5))
            for x in (-1, 1):
                side = np.array([np.cross(W.unit(p), W.unit(pts[min(i + 1, 119)] - pts[max(i - 1, 0)])) for i, p in enumerate(pts)])
                w.rod(np.array(pts) + side * x * 8, 7, 5, 30, W.TEAMS[(k + (g > 0)) % 3], normal=lambda c: c, fill=0.86)


def build(w):
    for k, (e, la, h) in enumerate(PEAK):
        mountain(w, at(e, la), h, 0.36, k)
        station(w, k)
    lines(w)
    chairs(w)
    valley(w)
    land.first(w, "bullwheel", "hanger", "cabin", "cable", "station", "chair", "tower", "chairline", "track")


def by(k, q, off, up, q2, up2=-60, fov=90):
    p, t = rope(k, q, 0), rope(k, q2, 0)
    d = W.unit(p)
    s = W.unit(np.cross(d, W.unit(t)))
    return {"pos": (p + s * off + d * up).tolist(), "target": (t + W.unit(t) * up2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 80, "elevation": 4, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "line": by(0, 0.14, 260, 90, 0.75),
    "cabin": by(2, 0.12, -190, 0, 0.38, -130, 74),
    "station": by(3, 0.60, 30, 40, 0.99, -60, 80),
    "chairs": {"pos": (at(1.0, 0.72) * 660).tolist(), "target": (at(1.75, 0.98) * 580).tolist(), "fov": 90, "up": at(1.0, 0.72).tolist()},
}
PARTS = {"nucleus": "Druse", "membrane": "Skimountain", "cytoplasm": ("Onthestoop", "streams"), "sky": "Fillherup"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Space", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Hummingbird", "Charge", 4), ("Firefly", "Charge", 4), ("Crane", "Time", 3))]
HIVES = []
