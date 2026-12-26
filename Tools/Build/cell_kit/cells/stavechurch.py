"""Built of standing trees, by people who had been boatbuilders the week before.

No nail in it. The sills lie on stone, so the wet cannot climb, and it has stood eight hundred winters.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "stavechurch"
SEED = 1367
NAME = "The Stave House"
DESCRIPTION = "A house of roofs, each standing on the shoulders of the one below, tarred black and scaled like a fish. Dragons look out from the gables to keep off whatever dragons are afraid of. The core burns in the hall. Go in by the carved door, up through the dark between the posts, and out under the eaves."
ORIGIN = {
    "maker": "shipwrights, a long way from the sea",
    "today": "a flora falls when it dies, however straight it grew",
    "needs": "a dead flora that dries where it stands, so what is built from it is as sound as what was alive",
}
U = W.unit(np.array([0.03, 0.99, 0.12]))
G = W.unit(np.array([0.5, 0.0, 0.86]) - U * (np.array([0.5, 0.0, 0.86]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



SIDES = [(G, S), (S, -G), (-G, -S), (-S, G)]                     # (outward, along)


def fir(w, foot, H, R, dom, tiers=6, n=9, snow=None):
    """A dark tree in tiers of hanging boughs."""
    for j in range(tiers):
        r = R * (1 - 0.86 * j / tiers)
        c = foot + U * H * (0.20 + 0.72 * j / tiers)
        for q in range(n if j < tiers - 2 else n - 3):
            o = T.round_about(U, q * math.tau / (n if j < tiers - 2 else n - 3) + j * 0.35)
            h = W.unit(o - U * 0.62)
            w.plate(c + h * r * 0.70, np.cross(np.cross(U, o), h), h, (max(15, r * 0.30), 12, r * 0.72), snow if snow is not None and (q + j) % 4 == 0 else dom)
    w.rod([foot + U * H * t for t in np.linspace(0, 0.9, 12)], 15, 15, H * 0.08, dom)
    w.plate(foot + U * H * 0.96, G, U, (13, 13, H * 0.13), dom)


def hip(w, h0, v0, h1, v1, rows, dom, edge, wide=52, skip=None):
    """A four-sided roof from eave (half width h0 at v0) up to h1 at v1, in lapped shingles with pointed ends."""
    for m, (o, x) in enumerate(SIDES):
        slope = W.unit(o * (h1 - h0) + U * (v1 - v0))
        n = W.unit(np.cross(x, slope))
        n = n if n @ o > 0 else -n
        L = math.hypot(h1 - h0, v1 - v0) / rows
        for r in range(rows):
            t = (r + 0.5) / rows
            half = h0 + (h1 - h0) * t
            k = max(1, int(2 * half / wide))
            for q in range(k + r % 2 * (1 if half > wide else 0)):
                s = -half + (q + (0.5 if r % 2 == 0 else 0.0)) * 2 * half / k
                if abs(s) > half - 12 or skip and skip(m, s, r):
                    continue
                c = o * half + x * s + U * (v0 + (v1 - v0) * t)
                w.plate(c + n * (5 if q % 2 else 0), n, slope, (2 * half / k * 0.93, 12, L * 0.96), dom)
        # the hip rolls and the eave board
        a, b = o * h0 + x * h0 + U * v0, o * h1 + x * h1 + U * v1
        w.rod([a + (b - a) * t + W.unit(o + x) * 15 for t in np.linspace(0, 1, 12)], 26, 20, 48, edge)
        w.rod([o * (h0 + 12) + x * s + U * (v0 - 12) for s in np.linspace(-h0, h0, 14)], 18, 30, 50, edge, normal=lambda p: o)


def dragon(w, at, go, L, dom, tongue):
    """A head on a long neck, leaning out from a gable: a curl, a crest, an open mouth."""
    f = lambda t: at + go * L * (0.95 * t - 0.25 * math.sin(math.pi * t)) + U * L * (0.95 * math.sin(math.pi * 0.62 * t) - 0.18 * t * t)
    pts = W.resample([f(t) for t in np.linspace(0, 1, 24)], L * 0.10)
    w.rod(pts, 34, 24, L * 0.10, dom, taper=lambda t: 1.3 - 0.45 * t)
    x = np.cross(U, go)
    for k in range(2, len(pts) - 1):
        d = W.unit(pts[k + 1] - pts[k - 1])
        n = W.unit(U - d * (U @ d))
        h = W.unit(n - d * 0.5)
        w.plate(pts[k] + h * 34, x, h, (11, 10, 40), tongue)
    e, d = pts[-1], W.unit(go + U * 0.12)
    for z, a in ((1, 0.34), (-1, -0.42)):
        h = W.unit(d + U * a)
        w.plate(e + h * L * 0.20, W.unit(U - h * (U @ h)), h, (30, 17, L * 0.36), dom)
    w.plate(e + d * L * 0.24, U, d, (9, 9, L * 0.34), tongue)
    for z in (-1, 1):
        w.plate(e + U * L * 0.10 - d * L * 0.05 + x * z * 14, x, W.unit(U - d * 0.8), (12, 10, L * 0.22), tongue)


def build(w):
    fir_, tar, pine = W.TEAMS
    w.part = "roof"
    hip(w, 700, -290, 486, 10, 6, tar, pine, skip=lambda m, s, r: m in (0, 2) and abs(s) < 150 and r < 5)
    hip(w, 610, 90, 330, 420, 7, tar, pine)
    # the gable over each door
    w.part = "porch"
    for o, x in (SIDES[0], SIDES[2]):
        for z in (-1, 1):
            a = lambda u, t: o * (520 + 260 * t) + x * z * 190 * u + U * (-60 - 300 * u)
            T.sheet(w, a, np.linspace(0, 1, 6), np.linspace(0, 1, 6), tar, thick=12)
            w.rod([o * 792 + x * z * 200 * u + U * (-54 - 305 * u) for u in np.linspace(0, 1, 9)], 24, 34, 42, pine)
        dragon(w, o * 770 - U * 44, o, 190, pine, tar)
    # the ground floor: a gallery of posts and arches, and the wall behind of upright staves
    w.part = "post"
    for o, x in SIDES:
        for k in range(9):
            s = -600 + 150 * k
            if abs(s) < 100 and o @ S == 0:
                continue
            b = o * 610 + x * s
            w.rod([b + U * v for v in np.linspace(-650, -350, 7)], 38, 38, 50, pine)
            if k < 8:
                pts = [b + x * (75 - 75 * math.cos(a)) + U * (-350 + 66 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
                w.rod(pts, 24, 26, 30, pine)
    w.part = "stave"
    for m, (o, x) in enumerate(SIDES):
        for k in range(18):
            s = -455 + 910 * (k + 0.5) / 18
            if m in (0, 2) and abs(s) < 128 or m in (1, 3) and abs(abs(s) - 230) < 62:
                rng = np.linspace(-190, 10, 5) if m in (0, 2) else np.linspace(-640, -480, 4)
            else:
                rng = np.linspace(-640, 10, 13)
            w.rod([o * (472 if k % 2 else 480) + x * s + U * v for v in rng], 46, 13, 54, pine if k % 6 else tar, normal=lambda p: o)
        for k in range(20):                                     # the short wall between the first roof and the second
            s = -470 + 940 * (k + 0.5) / 20
            if k % 4 == 2:
                continue
            w.plate(o * 486 + x * s + U * 62, o, U, (42, 13, 84), pine)
    # carving round the doors: two worms, each biting the other
    w.part = "carving"
    for o, x in (SIDES[0], SIDES[2]):
        for z in (-1, 1):
            for q in (0, math.pi):
                pts = [o * (500 + 8 * math.cos(3 * t + q)) + x * z * (165 + 26 * math.sin(3.1 * t + q)) + U * (-640 + 66 * t) for t in np.linspace(0, 6.6, 60)]
                w.rod(W.resample(pts, 32), 15, 11, 32, tar if q else pine, normal=lambda p: o)
        w.rod([o * 500 + x * 150 * math.cos(a) + U * (-215 + 110 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], 30, 20, 34, tar)
    # the upper hall, its saddle roof and gables
    w.part = "upper"
    for o, x in SIDES:
        for k in range(10):
            s = -285 + 57 * (k + 0.5)
            if k in (2, 4, 5, 7):
                continue
            w.plate(o * 292 + x * s + U * 470, o, U, (50, 13, 118), pine)
    for z in (-1, 1):
        f = lambda g, t: S * z * (390 - 390 * t) + G * g + U * (500 + 300 * t ** 0.92)
        T.sheet(w, f, np.linspace(-420, 420, 17), np.linspace(0, 1, 7), tar, thick=12, fill=0.95)
        for e in (-1, 1):
            w.rod([S * z * (396 - 396 * t) + G * e * 432 + U * (500 + 306 * t ** 0.92) for t in np.linspace(0, 1, 12)], 26, 36, 46, pine)
            for k in range(6):
                s = 30 + 50 * k
                h = 270 * (1 - s / 372)
                w.plate(G * e * 385 + S * z * s + U * (512 + h / 2), G, U, (45, 13, h), pine)
    w.rod([G * g + U * 818 for g in np.linspace(-430, 430, 18)], 26, 30, 50, pine)
    for e in (-1, 1):
        dragon(w, G * e * 410 + U * 800, G * e, 230, pine, tar)
    # the turret, three roofs and a spike
    w.part = "turret"
    for h, v, H in ((120, 800, 70), (84, 925, 50)):
        for o, x in SIDES:
            for k in range(3):
                w.plate(o * h * 0.8 + x * (k - 1) * h * 0.52 + U * (v + H / 2), o, U, (h * 0.48, 12, H), pine)
        hip(w, h * 1.35, v + H - 6, h * 0.55, v + H + 66, 3, tar, pine, wide=38)
    hip(w, 56, 1010, 10, 1110, 2, tar, pine, wide=40)
    # stone sills and steps
    w.part = "stone"
    for o, x in SIDES:
        for k in range(12):
            w.plate(o * 625 + x * (-610 + 111 * k) - U * 690, U, x, (96, 40, 98), fir_ if k % 3 else tar)
    for k in range(4):
        for o, x in (SIDES[0], SIDES[2]):
            for q in range(-2, 3):
                w.plate(o * (680 + 60 * k) + x * 74 * q - U * (676 + 34 * k), U, x, (56, 26, 68), fir_ if (k + q) % 3 else tar)
    # firs, close on three sides, and grass on the slope
    w.part = "fir"
    for k in range(34):
        a = k * W.GOLDEN
        r = 800 + 130 * ((k * 0.7549) % 1)
        p = P(r * math.cos(a), 0, r * math.sin(a))
        if p @ G > 300 and abs(p @ S) < 620 or p @ G < -600 and abs(p @ S) < 260 or p @ S > 200 and p @ G > 0 or any(np.linalg.norm(p - U * 480 - np.array(s["pos"])) < 330 for s in SHOTS.values()):
            continue
        low = -math.sqrt(max(0, 1130 ** 2 - (r + 60) ** 2))
        foot = p + U * max(low, -760)
        H = min(520 + 170 * math.sin(k * 1.7), 2 * math.sqrt(max(0, 1090 ** 2 - r * r)))
        fir(w, foot, H, 150, fir_, 7, 9)
        if k % 3 == 0:
            w.sow(foot * 0.93, U, W.BED)
    w.part = "slope"
    for k in range(240):
        a = k * W.GOLDEN
        r = 760 * math.sqrt((k + 0.5) / 240)
        p = P(r * math.cos(a), -790 + 30 * math.sin(k * 0.9) * 0.6, r * math.sin(a))
        if np.linalg.norm(p) > 1120:
            continue
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.3 * math.sin(k)), T.round_about(U, 2 * a), (60, 16, 70), fir_)
    w.part = "crow"
    for k in range(4):
        a = 1.0 + 1.5 * k
        c = P(620 * math.cos(a), 800 + 40 * math.sin(k), 620 * math.sin(a))
        if any(np.linalg.norm(c - np.array(s["pos"])) < 420 for s in SHOTS.values()):
            continue
        go = W.unit(np.cross(U, c))
        bird(w, c, go, W.unit(U + W.unit(-c) * 0.4 - go * (go @ (U - W.unit(c) * 0.4))), 130, tar, tar, 0.45)
    for d in T.spread(14, 103, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(620, -290, 910).tolist(), "target": P(0, 90, 0).tolist(), "fov": 116},
    "door": {"pos": P(60, -500, 1040).tolist(), "target": P(0, -300, 300).tolist(), "fov": 96},
    "dragons": {"pos": P(560, 800, 640).tolist(), "target": P(0, 560, 60).tolist(), "fov": 100},
    "gallery": {"pos": P(1010, -480, -330).tolist(), "target": P(400, -340, 0).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Castle", "membrane": "Tracery", "cytoplasm": ("Vespers", "pillars"), "sky": "Leadlight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Heron", "Mass"), ("LeafInsect", "Space"))]
HIVES = []
