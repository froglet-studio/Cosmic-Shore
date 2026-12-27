"""Where a giant fell, its children stand in a row: a line of young spruces on every log, astride it on long bent roots.

A seed that lands on the forest floor drowns in moss. One that lands on a fallen trunk has light and a dry seat, so they
all come up there, and send their roots down round the log to the ground. Then the log rots, and leaves a colonnade.
Here some logs are whole, some hollow, and one or two are gone, with only the arches left to say where they lay.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "nurselogs"
SEED = 547
NAME = "Nurse Logs"
DESCRIPTION = "Young trees stand in rows on the giants that fell before them, astride on arched roots. Fly down a hollow log, or along a colonnade where the log has rotted away."
ORIGIN = {
    "maker": "living trees raised on a dead one, and the damp that took the dead one away",
    "today": "Logjam lies where the flood left it; nothing grows out of a fallen thing",
    "needs": "seeds that take only on a body or a wreck, so whatever dies here is a garden later",
}
LOGS = T.spread(9, 167, jitter=0.35)
STATE = ["whole", "hollow", "gone", "whole", "hollow", "gone", "whole", "hollow", "gone"]
DOMS = T.share([{"whole": 1.25, "hollow": 1.15, "gone": 0.95}[s] + 0.002 * k for k, s in enumerate(STATE)])


def spruce(w, foot, up, H, dom, k):
    """A young one: a pole and tiers of short boughs, each a flat spray."""
    w.part = "pole"
    w.rod([foot + up * H * t for t in np.linspace(0, 1, 9)], 14, 14, 36, T.after(dom), normal=T.round_about(up, 1.0), fill=0.94, taper=lambda t: 1.2 - 0.9 * t)
    tiers = max(4, round(H / 44))
    for i in range(tiers):
        t = 0.24 + 0.74 * i / tiers
        L = (30 + 0.25 * H) * (1.10 - t) + 8
        n = 6 if i < tiers - 2 else 4
        for j in range(n):
            o = T.round_about(up, j * math.tau / n + i * 0.52 + k)
            g = W.unit(o - up * 0.30)
            s = np.cross(up, o)
            c = foot + up * H * t
            w.part = "bough"
            w.plate(c + g * (8 + L * 0.5), up + g * 0.3, g, (6, 5, L * 0.92), dom)
            w.part = "spray"
            for q in (-1, 1):
                h = W.unit(s * q + g * 0.85)
                w.plate(c + g * L * 0.62 + h * L * 0.27, up + s * q * 0.2, h, (L * 0.21, 3.5, L * 0.50), W.BLUE if (i * 5 + j + q + k) % 37 == 0 else dom)
    w.plate(foot + up * (H + 15), T.round_about(up, 1.0), up, (7, 7, 28), dom)


def row(w, d, k, state, dom):
    o = T.round_about(d, k * 2.2)
    s = np.cross(d, o)
    R = 62 + 7 * math.sin(k * 1.7)
    half = 372
    base = T.FLOOR + R + 34
    axis = lambda x: d * base + o * x + s * 14 * math.sin(x / 130 + k)
    bark = T.after(dom, 2)
    if state != "gone":
        w.part = "log"
        n = 13
        T.stem(w, [axis(x) for x in np.linspace(-half, half, 26)], lambda t: R * (1.08 - 0.20 * t), n, 46, bark, thick=8, stagger=0.5,
               skip=lambda t, a, j, i: state == "hollow" and (i * 5 + j * 3) % 17 in (0, 1, 2) or (i * 7 + j * 11) % 41 == 0)
        if state == "whole":                                    # rings at the sawn-off end
            w.part = "end"
            for q in (-1, 1):
                for r in (16, 34, 50):
                    w.ring(axis(q * (half + 4)), o, r, 10, 7, max(8, round(r / 2.6)), bark, face="axis")
        w.part = "stub"
        for i in range(5):
            x = -half + 100 + i * 140
            g = T.round_about(o, i * 2.4 + k)
            if g @ d > 0.3:
                g = -g
            w.rod([axis(x) + g * (R + 4), axis(x) + g * (R + 40)], 16, 14, 40, bark, normal=o)
    m = 6
    for i in range(m):
        x = -half + 62 + (2 * half - 124) * i / (m - 1)
        c = axis(x) + d * (R + 17)
        up = W.unit(W.unit(c) + d * 0.5)
        H = 300 + 110 * math.sin(i * 2.1 + k) + (60 if state == "gone" else 0)
        H = min(H, 1120 - np.linalg.norm(c))
        spruce(w, c + up * 8, up, H, dom, i + k)
        w.part = "root"                                         # astride: three a side, over the log's shoulder and down
        for q in (-1, 1):
            for z in (-1, 0, 1):
                pts = []
                for t in np.linspace(0.06, 1, 11):
                    a = t * 1.75
                    p = axis(x + z * 30 * t) + d * (R + 13) * math.cos(a) + s * q * (R + 15) * math.sin(a) * (1 + 0.16 * t)
                    if t > 0.78:
                        e = axis(x + z * 44) + s * q * (R + 58)
                        e = W.unit(e) * (T.FLOOR + 8)
                        p = p + (e - p) * ((t - 0.78) / 0.22)
                    pts.append(p)
                w.rod(pts, 13, 12, 29, T.after(dom), normal=o, fill=0.94, taper=lambda t: 1.2 - 0.5 * t)
        if i % 2:
            b = W.unit(axis(x) + s * (R + 130) * (1 if i % 4 == 1 else -1)) * (T.FLOOR + 2)
            w.sow(b, b, W.BED)
    if state != "gone":
        for i in range(4):
            x = -half + 130 + 160 * i
            g = W.unit(s * (1 if i % 2 else -1) + d * 0.35)
            w.sow(axis(x) + g * (R + 6), g, W.CLIMB)


def build(w):
    for k, d in enumerate(LOGS):
        row(w, d, k, STATE[k], DOMS[k])
    gaps = [d for d in T.spread(90, 27, jitter=0.5) if (LOGS @ d).max() < math.cos(0.47)][:12]
    for k, d in enumerate(gaps):                                # a few that made it on their own
        spruce(w, d * (T.FLOOR + 6), d, 330 + 90 * math.sin(k * 2.2), W.TEAMS[k % 3], k)
        b = T.ground(d, T.round_about(d, k), 90, 2)
        w.sow(b, b, W.BED)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, log=W.TEAMS[2], end=W.TEAMS[2], stub=W.TEAMS[2], root=W.TEAMS[1], pole=W.TEAMS[1], spray=W.TEAMS[0], bough=W.TEAMS[0])


def look(k, x, h, y, tx, th, fov):
    d, o = LOGS[k], T.round_about(LOGS[k], k * 2.2)
    s = np.cross(d, o)
    return {"pos": (d * h + o * x + s * y).tolist(), "target": (d * th + o * tx).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "row": look(0, -120, 640, 430, 0, 620, 92),
    "inside": look(1, -520, 540, 10, 300, 522, 88),
    "arches": look(2, -560, 560, 14, 200, 520, 88),
}
PARTS = {"nucleus": "Logrollers", "membrane": "Toadstools", "cytoplasm": ("Needles", "layers"), "sky": "Notcomingdown"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 20, "cap": 28, "sites": W.BED, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
    {"species": "ShelfStair", "element": "Mass", "count": 10, "cap": 15, "sites": W.CLIMB, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Porcupine", "Time"), ("Porcupine", "Mass"), ("StagBeetle", "Time"), ("BarnOwl", "Charge"), ("Ladybird", "Time"), ("Ant", "Space"), ("SugarGlider", "Time"))]
HIVES = [("Bee Hive", "Time")]
