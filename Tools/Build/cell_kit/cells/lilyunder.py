"""Under the giant lilies: the pond's roof, seen by a fish.

From above a pad is a plate. From below it is a building: ribs as deep as a man thrown out from one point, forking and
forking again, cross walls between them that hold air, and thorns on every edge against anything that would eat it. Each
rides on one long rope of a stalk, so the whole roof can turn. New leaves come up between them rolled in a fist.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "lilyunder"
SEED = 631
NAME = "Under the Lilies"
DESCRIPTION = "The roof of a pond from below. Lily pads wide enough to land on, ribbed underneath like vaults and hung on long curved ropes. Weave the ropes, or run along the ribs."
ORIGIN = {
    "maker": "living water lilies, which build a floor for the air and a ceiling for the water",
    "today": "every surface in the sea has two sides alike",
    "needs": "a leaf that floats on the wall of the cell and drifts when a wake pushes its rope",
}
N = 25
SKY = 1112.0


def pad(w, d, R, dom, wallc, k):
    """d: up from the core, where the pad lies. Ribs hang below it, toward the core."""
    x = T.round_about(d, k * 2.1)
    y = np.cross(d, x)
    H = SKY - 12 * (k % 3)
    at = lambda r, a, h=0.0: W.unit(d * H + (x * math.cos(a) + y * math.sin(a)) * r) * (H + h)
    n = 12
    f1, f2 = 0.36, 0.70
    w.part = "rib"

    def rib(r0, a0, r1, a1, deep):
        m = max(1, int(round((r1 - r0) / 60)))
        for z in range(m):
            t0, t1 = z / m, (z + 1) / m
            p, q = at(r0 + (r1 - r0) * t0, a0 + (a1 - a0) * t0), at(r0 + (r1 - r0) * t1, a0 + (a1 - a0) * t1)
            h = deep * (1 - 0.72 * (r0 + (r1 - r0) * (t0 + t1) / 2) / R)
            c = (p + q) / 2 - d * (h / 2 + 4)
            w.add(c, W.frame(q - p, np.cross(q - p, d)), (h, 6, np.linalg.norm(q - p) * 0.95), dom)
    deep = R * 0.25
    for i in range(n):
        a = i * math.tau / n
        g = math.tau / n
        rib(R * 0.07, a, R * f1, a, deep)
        for q in (-1, 1):
            rib(R * f1 + 3, a + 0.02 * q, R * f2, a + q * g * 0.25, deep)
            for z in (-1, 1):
                rib(R * f2 + 3, a + q * g * 0.25 + 0.012 * z, R * 0.965, a + q * g * 0.25 + z * g * 0.125, deep)
    w.part = "cross"
    g = math.tau / n
    for r in (0.23, 0.47, 0.62, 0.82):               # walls from each rib to the next, wherever the ribs are by then
        t = min(1, max(0, (r - f1) / (f2 - f1))) if r > f1 else 0
        z = max(0, (r - f2) / (0.965 - f2))
        off = [0.0] if r < f1 else [q * g * 0.25 * t for q in (-1, 1)] if r < f2 else [q * g * 0.25 + e * g * 0.125 * z for q in (-1, 1) for e in (-1, 1)]
        ribs = sorted(i * g + o for i in range(n) for o in off)
        for i, a0 in enumerate(ribs):
            a1 = ribs[(i + 1) % len(ribs)] + (math.tau if i + 1 == len(ribs) else 0)
            wide = (a1 - a0) * R * r - 10
            if wide < 9:
                continue
            a, h = (a0 + a1) / 2, deep * (1 - 0.72 * r) * 0.55
            c = at(R * r, a)
            o = W.unit(at(R * r + 1, a) - at(R * r - 1, a))
            w.plate(c - d * (h / 2 + 4), o, d, (wide, 5, h), wallc)
    w.part = "leaf"                                            # the blade itself, closed over the ribs, with one split to its middle
    m, ring = 5, R / 5.2
    for q in range(m):
        k_ = max(5, int(round(math.tau * (q + 0.5) * ring / 84)))
        for i in range(k_):
            a = (i + 0.5 + 0.5 * (q % 2)) * math.tau / k_
            if q and abs((a + math.pi) % math.tau - math.pi) < 9 / ((q + 0.5) * ring):
                continue
            c = at((q + 0.5) * ring, a, 9)
            w.plate(c, W.unit(c), W.unit(at((q + 1) * ring, a) - at(q * ring, a)), (math.tau * (q + 0.5) * ring / k_ * 0.93, 6, ring * 0.93), dom)
    w.part = "rim"
    m = n * 2
    for i in range(m):                                          # the turned up edge, with one notch to drain the rain
        a = (i + 0.5) * math.tau / m
        if i == 0:
            continue
        o = W.unit(at(R, a) - at(0, 0))
        w.plate(at(R * 1.0, a, 10), W.unit(o - d * 0.2), np.cross(o, d), (38, 6, R * math.tau / m * 0.92), dom)
    w.part = "thorn"
    for i in range(n):
        a = i * math.tau / n
        for r in (0.17, 0.30):
            w.plate(at(R * r, a) - d * (deep * (1 - 0.72 * r) + 15), np.cross(d, x), d, (6, 6, 17), W.BLUE if i % 4 == 0 else wallc)
    return at(0, 0) - d * deep * 0.5


def build(w):
    crowns = T.spread(7, 632, jitter=0.2)
    pads = T.spread(N, 631, jitter=0.35)
    use = [0] * len(crowns)
    for k, d in enumerate(pads):
        R = 236 + 24 * math.sin(k * 2.4)
        near = min(math.acos(np.clip(d @ e, -1, 1)) for j, e in enumerate(pads) if j != k)
        R = min(R, near * SKY * 0.485)
        dom = W.TEAMS[k % 3]
        c = pad(w, d, R, dom, T.after(dom, 1 + (k // 3) % 2), k)
        j = max(range(len(crowns)), key=lambda j: float(d @ crowns[j]) - 0.05 * use[j])
        use[j] += 1
        f = crowns[j]
        o = W.unit(d - f * (d @ f) + 1e-6)
        a = T.ground(f, o, 30, 12)
        s = np.cross(f, o)
        # up, leaning out, and then straight into the middle of the pad
        path = W.resample([(1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * (a + f * 260 + o * 40 + s * 80 * math.sin(k)) + 3 * (1 - t) * t * t * (c - d * 280 + s * 60 * math.sin(k * 2)) + t ** 3 * c for t in np.linspace(0, 1, 60)], 32)
        w.part = "rope"
        T.stem(w, path, lambda t: 12.5 + 5 * abs(2 * t - 1) ** 3, 5, 50, dom, thick=5, stagger=0.5, twist=2.0)
        w.part = "thorn"
        p, g, x, y = T.frames(path)
        for z in range(2, len(p) - 2):
            for q in range(2):
                b = z * 2.4 + q * math.pi
                v = x[z] * math.cos(b) + y[z] * math.sin(b)
                w.plate(p[z] + v * 27, g[z], v, (5, 5, 18), dom)
    for j, f in enumerate(crowns):
        dom = W.TEAMS[j % 3]
        x = T.round_about(f, j)
        w.part = "crown"                                        # the rootstock, and old leaf scars in spirals on it
        for z in range(44):
            a, r = z * 2.39996, 11 * math.sqrt(z + 0.6)
            v = T.round_about(f, a)
            w.plate(T.ground(f, v, r, 26 - 0.24 * r), f, v, (15, 22 - 0.12 * r, 13), dom)
        for z in range(3):                                      # fists: new leaves on their way up
            v = T.round_about(f, z * math.tau / 3 + j * 1.2)
            H = 170 + 100 * z
            arm = [T.ground(f, v, 40, 14) + f * H * t + v * 95 * math.sin(1.4 * t) for t in np.linspace(0, 1, 10)]
            w.part = "rope"
            T.stem(w, arm, lambda t: 9, 5, 32, dom, thick=5, stagger=0.5)
            g = W.unit(arm[-1] - arm[-2])
            w.part = "fist"
            R = 52 - 6 * z
            T.stem(w, [arm[-1] + g * t for t in np.linspace(4, R * 2, 7)], lambda t: R * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.8, 9, R * 0.33, T.after(dom, 1 + z % 2), thick=6, stagger=0.5, twist=0.7)
            for b in range(16):
                v2 = T.round_about(g, b * 2.39996)
                t = (b + 1.5) / 18
                w.part = "thorn"
                w.plate(arm[-1] + g * (4 + (2 * R - 4) * t) + v2 * (R * math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.8 + 14), g, v2, (6, 6, 18), dom)
        for z in range(5):
            b = T.ground(f, T.round_about(f, z * math.tau / 5 + j), 150, 2)
            w.sow(b, b, W.BED)


PADS = T.spread(N, 631, jitter=0.35)
D0 = PADS[8]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "roof": {"pos": (D0 * 680 + X0 * 130).tolist(), "target": (D0 * 1100).tolist(), "fov": 96},
    "ropes": {"pos": (D0 * 640 - Y0 * 60).tolist(), "target": (D0 * 780 + X0 * 500).tolist(), "fov": 94},
    "ribs": {"pos": (D0 * 960 + Y0 * 250).tolist(), "target": (D0 * 1070 - Y0 * 60).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Koipond", "membrane": "Oneumbrella", "cytoplasm": ("Reef", "clumps"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Reed", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Frogspawn", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Mass"), ("Koi", "Time"), ("Tadpole", "Time"), ("Turtle", "Mass"), ("WaterStrider", "Space"), ("Crayfish", "Charge"), ("Copepod", "Space"))]
HIVES = []
