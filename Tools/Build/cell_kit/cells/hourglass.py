"""Six hourglasses turned over at different times, so each has run a different way through its hour.

The glass is a few hoops and ribs on one curve, open enough to fly in anywhere, with a turned post at each corner of the frame. The sand is
real sand: a cone with a pit in it above, a thread through the neck, and a dune that has slid to its own slope below.
"""
import math

import numpy as np

import detail
import world as W

KEY = "hourglass"
SEED = 499
NAME = "Hourglasses"
DESCRIPTION = "Six great hourglasses stand round the world, each at a different minute of its hour. Fly in through the ribs, drop down the neck with the sand, and skim the dune that is growing underneath."
ORIGIN = {
    "maker": "a colony that lives by one slow fall, and turns itself over when the fall runs out",
    "today": "everything in a cell starts at once and nothing keeps time for the rest (ECOSYSTEM 41.3.3)",
    "needs": "a store that empties at one rate, and a creature that notices when it stops",
}
rng0 = np.random.default_rng(SEED)
SPOTS = [W.unit(d + 0.05 * rng0.normal(size=3)) for d in W.fibonacci(6)]
RUN = [0.12, 0.30, 0.48, 0.62, 0.78, 0.92]                       # how much of the hour has gone
LOW, NECK, HIGH = 492.0, 772.0, 1052.0
BULB = 158.0


def prof(h):
    """Radius of the glass at a height from 0 to 1, foot to head."""
    u = abs(2 * h - 1)
    return 21 + (BULB - 21) * math.sin(min(1.0, u * 1.16) * math.pi / 2) ** 1.25 * (1 - 0.32 * max(0, (u - 0.74) / 0.26) ** 2)


def ring(w, c, d, a, r, m, wide, thick, team, tilt=0.0, phase=0.5, k=0.94):
    b = np.cross(d, a)
    for i in range(m):
        e = math.tau * (i + phase) / m
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r, W.unit(o * math.cos(tilt) + d * math.sin(tilt)), np.cross(d, o), (wide, thick, 2 * r * math.tan(math.pi / m) * k), team(i) if callable(team) else team)


def cone(w, d, a, z0, r0, z1, r1, team, thick=7):
    """One course of sand between two rings."""
    b = np.cross(d, a)
    m = max(7, round(math.tau * (r0 + r1) / 2 / 34))
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        t = b * math.cos(e) - a * math.sin(e)
        go = o * (r1 - r0) + d * (z1 - z0)
        w.plate(d * (z0 + z1) / 2 + o * (r0 + r1) / 2, np.cross(t, go), go, ((r0 + r1) * math.tan(math.pi / m) * 0.93, thick, np.linalg.norm(go) * 0.94), team)


def glass(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    sand, wood, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    H = HIGH - LOW
    w.part = "glass"
    for i in range(8):
        e = math.tau * i / 8
        o = a * math.cos(e) + b * math.sin(e)
        t = b * math.cos(e) - a * math.sin(e)
        n = 18
        for q in range(n):
            h0, h1 = q / n, (q + 1) / n
            p0, p1 = d * (LOW + H * h0) + o * prof(h0), d * (LOW + H * h1) + o * prof(h1)
            w.plate((p0 + p1) / 2, np.cross(t, p1 - p0), p1 - p0, (9, 6, np.linalg.norm(p1 - p0) * 0.95), W.BLUE)
    for h in (0.14, 0.34, 0.5, 0.66, 0.86):
        r = prof(h) + 7
        ring(w, d * (LOW + H * h), d, a, r, max(8, round(math.tau * r / 40)), 9, 7, W.BLUE if h != 0.5 else trim, 0.0)
    w.part = "plate"                                             # the frame: two turned plates and four posts
    for z, s in ((LOW - 14, -1), (HIGH + 14, 1)):
        for q, r in enumerate((168, 200)):
            ring(w, d * (z + s * 4 * q), d, a, r, 20 + 4 * q, 29, 9, wood if q else trim, math.pi / 2)
        ring(w, d * (z + s * 14), d, a, 218, 26, 24, 9, wood, 0.25)
    w.part = "post"
    for i in range(4):
        e = math.tau * (i + 0.5) / 4
        o = a * math.cos(e) + b * math.sin(e)
        c = o * 198
        rows = 15
        for q in range(rows):
            z = LOW - 6 + (H + 12) * (q + 0.5) / rows
            r = 11 + 6 * (q % 3 == 1) + 8 * (q == 7)
            for g in range(5):
                f = math.tau * g / 5 + 0.3 * q
                v = a * math.cos(f) + b * math.sin(f)
                w.plate(c + d * z + v * r, v, d, (r * 1.22, 6, (H + 12) / rows * 0.92), trim if q % 3 == 1 else wood)
    w.part = "sand"
    gone = RUN[k]
    # above: what is left, with a pit in its top
    left = 0.5 + 0.40 * (1 - gone) ** 0.42
    n = max(2, round((left - 0.52) * H / 32))
    for q in range(n):
        h0, h1 = 0.52 + (left - 0.52) * q / n, 0.52 + (left - 0.52) * (q + 1) / n
        cone(w, d, a, LOW + H * h0, max(9, prof(h0) - 13), LOW + H * h1, prof(h1) - 13, sand)
    top, rt = LOW + H * left, prof(left) - 16
    m = max(1, round(rt / 34))
    for q in range(m):
        r0, r1 = rt * (1 - q / m), max(8, rt * (1 - (q + 1) / m))
        cone(w, d, a, top - (rt - r0) * 0.62, r0, top - (rt - r1) * 0.62, r1, sand if q % 2 == 0 else trim)
    # below: the dune, at the slope sand will hold
    fill = 0.05 + 0.27 * gone ** 0.55
    rb = prof(fill) - 15
    hb = LOW + H * fill
    m = max(2, round(rb / 32))
    peak = hb + rb * 0.62
    for q in range(m):
        r0, r1 = rb * (1 - q / m), max(4, rb * (1 - (q + 1) / m))
        cone(w, d, a, hb + (rb - r0) * 0.62, r0, hb + (rb - r1) * 0.62, r1, sand if q % 2 == 0 else trim)
    n = max(1, round((fill - 0.02) * H / 32))
    for q in range(n):
        h0, h1 = 0.02 + (fill - 0.02) * q / n, 0.02 + (fill - 0.02) * (q + 1) / n
        cone(w, d, a, LOW + H * h0, prof(h0) - 13, LOW + H * h1, prof(h1) - 13, sand)
    w.part = "thread"                                            # the fall: three strands through the neck
    z0, z1 = top - rt * 0.62 + 6, peak + 6
    n = round((z0 - z1) / 34)
    for s in range(3):
        pts = [d * (z0 + (z1 - z0) * i / n) + (a * math.cos(math.tau * s / 3 + 0.35 * i) + b * math.sin(math.tau * s / 3 + 0.35 * i)) * (6.5 + 3 * i / n) for i in range(n + 1)]
        for i in range(n):
            t = pts[i + 1] - pts[i]
            v = (pts[i] + pts[i + 1]) / 2
            w.plate(v, v - d * (v @ d), t, (8, 5, np.linalg.norm(t) * 0.92), sand)
    w.part = "spray"
    for i in range(10):
        e = math.tau * i / 10
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (peak + 11) + o * 24, W.unit(d - o * 0.4), W.unit(o + d * 0.7), (7, 5, 20), sand)
    for i in range(2):
        e = math.tau * i / 2 + 0.2
        o = a * math.cos(e) + b * math.sin(e)
        w.sow(d * 458 + o * 285, d, (W.BED, W.WATER)[i])
    w.sow(d * (HIGH + 32) + a * 200, d, W.BASKET)
    w.sow(d * (LOW + 30) + a * 226, a, W.LEDGE)
    w.sow(d * (NECK) + W.unit(a + b) * 226, W.unit(a + b), W.CLIMB)


def ground(w):
    """Dunes between them, combed by one wind, and a sundial's hours let into the sand round each foot."""
    S = np.array(SPOTS)
    F = W.frame([0.3, 0.86, 0.42], [0.92, -0.2, -0.3])
    w.part = "dune"
    for i, p in enumerate(W.fibonacci(900)):
        g = math.acos(np.clip(max(S @ p), -1, 1))
        if g < 0.52:
            continue
        lat = math.asin(np.clip(p @ F[:, 1], -1, 1))
        lon = math.atan2(p @ F[:, 2], p @ F[:, 0])
        u = 17 * lat + 1.3 * math.sin(3 * lon) + 0.7 * math.sin(5 * lon + 1)
        f = (u / math.tau) % 1
        lift = 40 * (f / 0.68 if f < 0.68 else (1 - f) / 0.32)
        north = W.unit(F[:, 1] - p * (F[:, 1] @ p))
        east = np.cross(north, p)
        n = W.unit(p + north * (-0.30 if f < 0.68 else 0.62))
        w.plate(p * (456 + lift), n, W.unit(east - n * (east @ n)), (27 if f < 0.68 else 20, 6, 44), W.TEAMS[2] if f > 0.68 else W.BLUE)
    w.part = "hour"
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        for i in range(12):
            e = math.tau * i / 12
            o = a * math.cos(e) + b * math.sin(e)
            c = W.unit(d + o * 0.46)
            v = W.unit(o - c * (o @ c))
            w.plate(c * 462, c, v, (17 if i % 3 else 30, 7, 46), W.TEAMS[(k + 1) % 3] if i % 3 == 0 else W.BLUE)


def build(w):
    for k in range(6):
        glass(w, k)
    ground(w)


def shot(k, out, z, tz, e=0.3, fov=86):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    o = a * math.cos(e) + b * math.sin(e)
    return {"pos": (d * z + o * out).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "half": shot(2, 520, 800, 770, 0.4, 72),
    "above": shot(1, 90, 1020, 800, 1.2, 100),
    "below": shot(3, 118, 660, 700, 0.6, 104),
    "early": shot(0, 460, 760, 770, 2.0, 76),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Veins", "cytoplasm": ("Grain", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Lithops", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Scarab", "Mass", 5), ("Fennec", "Charge", 4), ("Jerboa", "Time", 5), ("Silkmoth", "Space", 4))]
HIVES = []
